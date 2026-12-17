"""Ejecuta la matriz B42 con FastAPI TestClient, sin Docker ni Gemini.

Uso:
  python ejecutar_matriz.py
  python ejecutar_matriz.py --escribir
  python ejecutar_matriz.py --matriz matriz_pruebas
  python ejecutar_matriz.py --url http://127.0.0.1:8765
"""
from __future__ import annotations

import hashlib
import importlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

CLASIFICACIONES = {"defecto", "expectativa", "limitacion", "entorno"}


def valor(argumentos, opcion, predeterminado=None):
    if opcion not in argumentos:
        return predeterminado
    pos = argumentos.index(opcion)
    if pos + 1 >= len(argumentos):
        raise ValueError(f"{opcion} requiere un valor")
    return argumentos[pos + 1]


def cargar(nombre="matriz_pruebas"):
    if not re.fullmatch(r"[a-zA-Z][a-zA-Z_0-9]*", nombre):
        raise ValueError("Nombre de matriz no valido")
    return importlib.import_module(nombre).MATRIZ


def huella(matriz):
    datos = json.dumps(matriz, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(datos.encode("utf-8")).hexdigest()[:12]


def registro_de(nombre="matriz_pruebas"):
    if nombre == "matriz_pruebas":
        return Path("docs/matriz_pruebas.md")
    return Path("docs") / f"{nombre}.md"


def abrir_cliente(url=None):
    if url:
        import httpx2
        return httpx2.Client(base_url=url, timeout=15)
    os.environ["ARCHIVE_AI_MODO"] = "demo"
    from fastapi.testclient import TestClient
    from servicio.main import app
    import servicio_rag
    # Reubica la auditoria de las pruebas sin modificar los datos de produccion.
    carpeta = tempfile.TemporaryDirectory(prefix="b42_auditoria_")
    servicio_rag.RUTA_AUDITORIA = Path(carpeta.name) / "auditoria.jsonl"
    cliente = TestClient(app, raise_server_exceptions=False)
    cliente._b42_carpeta = carpeta
    return cliente


def motivos_de_falla(esperado, respuesta):
    motivos = []
    estado = respuesta.status_code
    if estado != esperado["estado"]:
        motivos.append(f"estado {estado}, se esperaba {esperado['estado']}")
    cuerpo = respuesta.text
    texto_normalizado = re.sub(r"\s+", "", cuerpo)
    for palabra in esperado.get("contiene", []):
        if re.sub(r"\s+", "", palabra) not in texto_normalizado:
            motivos.append(f"falta {palabra!r}")
    for palabra in esperado.get("no_contiene", []):
        if re.sub(r"\s+", "", palabra) in texto_normalizado:
            motivos.append(f"no debia aparecer {palabra!r}")
    if "fuentes" in esperado:
        try:
            datos = respuesta.json()
            fuentes = datos["fuentes"]
            ids = [x["id"] if isinstance(x, dict) else x for x in fuentes]
            requeridas = esperado["fuentes"]
            if not isinstance(requeridas, list) or not all(x in ids for x in requeridas):
                motivos.append(f"fuentes {ids!r}, faltan {requeridas!r}")
            if not requeridas and ids:
                motivos.append(f"fuentes {ids!r}, se esperaba []")
        except (ValueError, KeyError, TypeError):
            motivos.append("fuentes no disponibles en JSON")
    return motivos


def ejecutar(cliente, matriz):
    resultados = []
    for caso in matriz:
        peticion = caso["peticion"]
        try:
            res = cliente.request(peticion["metodo"], peticion["ruta"],
                                  **({"json": peticion["json"]} if "json" in peticion else {}))
            motivos = motivos_de_falla(caso["esperado"], res)
            estado = res.status_code
        except Exception as exc:
            motivos = [f"excepcion {type(exc).__name__}"]
            estado = 599
        hallazgo = caso.get("hallazgo") if motivos else None
        resultados.append({"id": caso["id"], "tipo": caso["tipo"],
                           "resultado": "FALLA" if motivos else "PASA", "motivos": motivos,
                           "estado": estado, "hallazgo": hallazgo})
    return resultados


def registrar(matriz, resultados, nombre="matriz_pruebas"):
    ruta = registro_de(nombre)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    total = sum(r["resultado"] == "PASA" for r in resultados)
    lineas = ["# Matriz de Pruebas · Archive AI Lab (Bloque 42)", "",
              f"Fecha (UTC): {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S}",
              f"Huella de la matriz: {huella(matriz)}",
              f"Escenarios: {total} de {len(matriz)} cumplidos", "",
              "| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |",
              "|---|---|---|---|---|---|---|---|"]
    for caso, r in zip(matriz, resultados):
        pet = caso["peticion"]
        resumen = f"{pet['metodo']} {pet['ruta']} " + json.dumps(pet.get("json", {}), ensure_ascii=False)
        exp = json.dumps(caso["esperado"], ensure_ascii=False)
        hall = ("; ".join(r["motivos"]) + "; " + json.dumps(r["hallazgo"], ensure_ascii=False)) if r["motivos"] else "sin hallazgos"
        elementos = [caso["id"], caso["tipo"], caso["escenario"], f"`{resumen}`",
                     f"`{exp}`", ", ".join(caso["cubre"]), r["resultado"], hall]
        lineas.append("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in elementos) + " |")
    lineas += ["", "## Alcance y limitaciones", "",
               "Ejecucion con FastAPI TestClient y `ARCHIVE_AI_MODO=demo`, sin proveedor LLM ni indice vectorial real.",
               "La matriz da evidencia de contratos HTTP y RAG simulado; no acredita por si sola los umbrales",
               "10/10, 8/10 o 3/3 de RF-01, RF-02 y RF-03 de la ficha ni la calidad del modelo real.",
               "Ante fallas se debe registrar la clasificacion y la decision, sin alterar expectativas para que pasen.", ""]
    ruta.write_text("\n".join(lineas), encoding="utf-8")
    return ruta


def main(args=None):
    args = sys.argv[1:] if args is None else args
    nombre = valor(args, "--matriz", "matriz_pruebas")
    url = valor(args, "--url")
    matriz = cargar(nombre)
    cliente = abrir_cliente(url)
    try:
        resultados = ejecutar(cliente, matriz)
    finally:
        cliente.close()
        if hasattr(cliente, "_b42_carpeta"):
            cliente._b42_carpeta.cleanup()
    for r in resultados:
        print(f"{r['resultado']} {r['id']} {r['tipo']} HTTP {r['estado']}")
        for motivo in r["motivos"]:
            print("  ->", motivo)
    aprobados = sum(r["resultado"] == "PASA" for r in resultados)
    print(f"\nEscenarios: {aprobados} de {len(resultados)} cumplidos")
    if "--escribir" in args:
        print("Registro escrito:", registrar(matriz, resultados, nombre))
    return 0 if aprobados == len(resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())
