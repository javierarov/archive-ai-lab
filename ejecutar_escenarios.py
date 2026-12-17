"""Ejecutor E2E: entrada HTTP real por API o interfaz, sin atajos al RAG.

Uso: python ejecutar_escenarios.py [--dos-veces]
"""
import argparse
import json
import os
import time
from pathlib import Path

import httpx2
from escenarios import ESCENARIOS

DESTINOS = {
    "api": os.getenv("B40_API_URL", "http://127.0.0.1:8765").rstrip("/"),
    "interfaz": os.getenv("B40_INTERFAZ_URL", "http://127.0.0.1:8088").rstrip("/"),
}
RUTA_EVIDENCIA = Path("resultados/ejecucion_bloque40.json")


def correr():
    """Recorre todos los escenarios, devolviendo resultados comprobables."""
    resultados = []
    with httpx2.Client(timeout=20.0, follow_redirects=False) as cliente:
        for escenario in ESCENARIOS:
            inicio = time.perf_counter()
            motivos = []
            obtenido = None
            try:
                opciones = {}
                if "json" in escenario:
                    opciones["json"] = escenario["json"]
                if "datos" in escenario:
                    opciones["data"] = escenario["datos"]
                respuesta = cliente.request(
                    escenario["metodo"],
                    DESTINOS[escenario["destino"]] + escenario["ruta"],
                    **opciones,
                )
                obtenido = respuesta.status_code
                if obtenido != escenario["http"]:
                    motivos.append(f"HTTP {obtenido}; esperado {escenario['http']}")
                for fragmento in escenario.get("contiene", []):
                    if fragmento not in respuesta.text:
                        motivos.append(f"no contiene {fragmento!r}")
                if "estado_rag" in escenario or "fuentes" in escenario or escenario.get("cita"):
                    try:
                        datos = respuesta.json()
                    except (ValueError, TypeError):
                        motivos.append("respuesta JSON inválida")
                        datos = {}
                    if escenario.get("estado_rag") and datos.get("estado") != escenario["estado_rag"]:
                        motivos.append(f"estado RAG {datos.get('estado')!r}; esperado {escenario['estado_rag']!r}")
                    if "fuentes" in escenario:
                        fuentes = datos.get("fuentes")
                        if not isinstance(fuentes, list):
                            motivos.append("fuentes no es una lista")
                        elif escenario["fuentes"] == "con_fuentes" and not fuentes:
                            motivos.append("faltan fuentes documentales")
                        elif escenario["fuentes"] == "sin_fuentes" and fuentes:
                            motivos.append("se devolvieron fuentes fuera de alcance")
                    if escenario.get("cita") and "[1]" not in str(datos.get("respuesta", "")):
                        motivos.append("falta cita [1] en respuesta")
            except httpx2.HTTPError as exc:
                motivos.append(f"falló transporte: {type(exc).__name__}")
            resultados.append({
                "id": escenario["id"],
                "categoria": escenario["categoria"],
                "destino": escenario["destino"],
                "http": obtenido,
                "milisegundos": round((time.perf_counter() - inicio) * 1000, 1),
                "motivos": motivos,
            })
    return resultados


def firma(resultados):
    """Comparación estable; excluye tiempos y textos dinámicos del RAG."""
    return [(r["id"], r["http"], tuple(r["motivos"])) for r in resultados]


def imprimir(resultados):
    for r in resultados:
        estado = "PASA" if not r["motivos"] else "FALLA"
        print(f"{estado} {r['id']} [{r['categoria']}] {r['destino']} HTTP {r['http']} ({r['milisegundos']} ms)")
        for motivo in r["motivos"]:
            print("   ->", motivo)
    aprobados = sum(not r["motivos"] for r in resultados)
    print(f"\n{aprobados} de {len(resultados)} escenarios cumplidos")
    return aprobados


def guardar(resultados, segunda=None):
    RUTA_EVIDENCIA.parent.mkdir(parents=True, exist_ok=True)
    evidencia = {
        "modo": "demo (sin llamadas a Gemini)",
        "escenarios": resultados,
        "cumplidos": sum(not r["motivos"] for r in resultados),
        "total": len(resultados),
        "repetible": None if segunda is None else firma(resultados) == firma(segunda),
    }
    RUTA_EVIDENCIA.write_text(json.dumps(evidencia, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Evidencia local:", RUTA_EVIDENCIA)
    return evidencia


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dos-veces", action="store_true")
    args = parser.parse_args()
    primera = correr()
    bien = imprimir(primera)
    segunda = correr() if args.dos_veces else None
    if segunda is not None:
        iguales = firma(primera) == firma(segunda)
        print("Repetibilidad:", "PASA" if iguales else "FALLA")
    guardar(primera, segunda)
    return 0 if bien == len(primera) and (segunda is None or firma(primera) == firma(segunda)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
