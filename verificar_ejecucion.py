"""Bloque 40: 5 verificaciones reproducibles de la ejecución integral."""
import re
import sys
from pathlib import Path

import httpx2
import ejecutar_escenarios as ee
from escenarios import ESCENARIOS

BITACORA = Path("docs/bitacora_ajustes.md")
COLUMNAS = ["Iteración", "Qué falló", "Palanca", "Cambio", "Antes", "Después", "Decisión"]
CIFRA = re.compile(r"^(\d+) de (\d+)$")


def comprobar_escenarios():
    ids = [e["id"] for e in ESCENARIOS]
    categorias = {e["categoria"] for e in ESCENARIOS}
    faltan = {"fuera de alcance", "error esperado", "control"} - categorias
    motivos = []
    if len(ESCENARIOS) < 10:
        motivos.append("menos de 10 escenarios")
    if len(categorias) < 4:
        motivos.append("menos de 4 categorías")
    if len(set(ids)) != len(ids):
        motivos.append("IDs repetidos")
    if faltan:
        motivos.append("faltan categorías " + str(sorted(faltan)))
    if any(e.get("destino") not in ee.DESTINOS for e in ESCENARIOS):
        motivos.append("destinos no definidos")
    return not motivos, "; ".join(motivos) if motivos else f"{len(ids)} escenarios, {len(categorias)} categorías"


def filas_bitacora():
    if not BITACORA.is_file():
        return []
    filas = []
    for linea in BITACORA.read_text(encoding="utf-8-sig").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) != len(COLUMNAS) or celdas[0] in {"Iteración", "---"}:
            continue
        if set(celdas[0]) <= set("-: "):
            continue
        filas.append(dict(zip(COLUMNAS, celdas)))
    return filas


def comprobar_bitacora():
    filas = filas_bitacora()
    if len(filas) < 2:
        return False, f"{len(filas)} iteraciones; mínimo 2"
    problemas, mejoras = [], 0
    for f in filas:
        if any(not f[c] for c in COLUMNAS):
            problemas.append(f"Iteración {f['Iteración']} contiene valores vacíos")
            continue
        antes, despues = CIFRA.fullmatch(f["Antes"]), CIFRA.fullmatch(f["Después"])
        if not antes or not despues:
            problemas.append(f"Iteración {f['Iteración']} sin formato N de M")
            continue
        if int(antes[2]) != int(despues[2]):
            problemas.append(f"Iteración {f['Iteración']} cambió el denominador")
        if f["Decisión"] not in {"conservar", "descartar"}:
            problemas.append(f"Iteración {f['Iteración']} tiene decisión inválida")
        if f["Decisión"] == "conservar" and int(despues[1]) > int(antes[1]):
            mejoras += 1
    if mejoras == 0:
        problemas.append("no hay mejora conservada")
    return not problemas, "; ".join(problemas) if problemas else f"{len(filas)} iteraciones, {mejoras} mejora(s) conservada(s)"


def comprobar_servicios():
    problemas = []
    for nombre, url in ee.DESTINOS.items():
        try:
            respuesta = httpx2.get(url + "/salud", timeout=6)
            if respuesta.status_code != 200:
                problemas.append(f"{nombre}: HTTP {respuesta.status_code}")
            elif respuesta.json().get("estado") != "ok":
                problemas.append(f"{nombre}: salud no OK")
        except (httpx2.HTTPError, ValueError):
            problemas.append(f"{nombre}: sin respuesta válida")
    return not problemas, "; ".join(problemas) if problemas else "API e interfaz responden /salud"


def comprobar_casos():
    resultados = ee.correr()
    fallan = [r["id"] for r in resultados if r["motivos"]]
    return not fallan, f"{len(resultados)-len(fallan)} de {len(resultados)}; fallan {fallan}" if fallan else f"{len(resultados)} de {len(resultados)} escenarios"


def comprobar_repetibilidad():
    a, b = ee.correr(), ee.correr()
    if ee.firma(a) != ee.firma(b):
        return False, "dos ejecuciones no coinciden"
    conservadas = [f for f in filas_bitacora() if f.get("Decisión") == "conservar"]
    if not conservadas:
        return False, "sin iteración conservada en bitácora"
    ultima = CIFRA.fullmatch(conservadas[-1].get("Después", ""))
    if not ultima:
        return False, "cifra final inválida en bitácora"
    real = (sum(not x["motivos"] for x in a), len(a))
    anotado = (int(ultima[1]), int(ultima[2]))
    if anotado != real:
        return False, f"bitácora {anotado[0]} de {anotado[1]}, real {real[0]} de {real[1]}"
    return True, f"dos corridas iguales; {real[0]} de {real[1]} como bitácora"


COMPROBACIONES = [
    ("EJE-1", "escenarios completos", comprobar_escenarios),
    ("EJE-2", "bitácora de ajustes", comprobar_bitacora),
    ("EJE-3", "API e interfaz saludables", comprobar_servicios),
    ("EJE-4", "escenarios E2E", comprobar_casos),
    ("EJE-5", "repetibilidad y coherencia", comprobar_repetibilidad),
]


def main():
    total = 0
    for codigo, nombre, funcion in COMPROBACIONES:
        try:
            ok, detalle = funcion()
        except Exception as exc:
            ok, detalle = False, f"{type(exc).__name__}: {exc}"
        print(f"{'PASA' if ok else 'FALLA'} {codigo}: {nombre} -> {detalle}")
        total += int(ok)
        if codigo == "EJE-3" and not ok:
            break
    print(f"\n{total} de 5 comprobaciones cumplidas")
    return 0 if total == 5 else 1


if __name__ == "__main__":
    sys.exit(main())
