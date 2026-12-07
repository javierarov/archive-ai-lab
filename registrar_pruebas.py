
"""Bloque 36: generar evidencia Markdown de pruebas HTTP."""

import json
import sys
from datetime import datetime
from pathlib import Path

import httpx2

from casos import CASOS
from cliente_externo import BASE_URL, ejecutar_tabla


RUTA = Path("docs/registro_pruebas.md")


def verificar_cobertura():
    validos = [
        caso for caso in CASOS
        if caso["id"].startswith("V-")
    ]
    invalidos = [
        caso for caso in CASOS
        if caso["id"].startswith("I-")
    ]

    errores = []

    if len(validos) < 3:
        errores.append("Se requieren al menos 3 casos válidos.")

    if len(invalidos) < 5:
        errores.append("Se requieren al menos 5 casos inválidos.")

    estados = {caso["estado"] for caso in invalidos}

    for estado in (404, 405, 422):
        if estado not in estados:
            errores.append(
                f"Falta un caso inválido con HTTP {estado}."
            )

    identificadores = [caso["id"] for caso in CASOS]

    if len(identificadores) != len(set(identificadores)):
        errores.append("Hay identificadores repetidos.")

    return errores


def describir_peticion(caso):
    texto = f"{caso['metodo']} {caso['ruta']}"

    if "json" in caso:
        texto += " " + json.dumps(
            caso["json"],
            ensure_ascii=False,
        )
    elif "contenido" in caso:
        texto += " " + caso["contenido"]

    texto = texto.replace("\r", "\\r").replace("\n", "\\n")

    if len(texto) > 90:
        texto = texto[:87] + "..."

    return texto.replace("|", "/")


def main():
    errores = verificar_cobertura()

    if errores:
        for error in errores:
            print(f"ERROR: {error}")
        return 1

    try:
        resultados = ejecutar_tabla()
    except httpx2.RequestError as error:
        print(
            "No se pudo ejecutar el cliente externo: "
            f"{type(error).__name__}"
        )
        return 1

    aprobados = sum(
        resultado["correcto"]
        for resultado in resultados
    )

    fecha = datetime.now().astimezone().strftime(
        "%Y-%m-%d %H:%M:%S %z"
    )

    lineas = [
        "# Registro de pruebas de Archive AI Lab",
        "",
        f"**Fecha:** {fecha}",
        f"**Servicio probado:** `{BASE_URL}`",
        "**Cliente:** httpx2",
        "**Modo:** demostración, sin llamadas reales a Gemini",
        (
            f"**Resultado:** {aprobados} de "
            f"{len(resultados)} casos aprobados"
        ),
        "",
        "| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |",
        "|---|---|---|---|---|---|",
    ]

    for resultado in resultados:
        caso = resultado["caso"]
        veredicto = (
            "PASA" if resultado["correcto"] else "FALLA"
        )

        descripcion = caso["descripcion"].replace("|", "/")
        peticion = describir_peticion(caso)

        lineas.append(
            f"| {caso['id']} "
            f"| {descripcion} "
            f"| `{peticion}` "
            f"| {caso['estado']} "
            f"| {resultado['estado_obtenido']} "
            f"| {veredicto} |"
        )

    lineas.extend([
        "",
        "## Alcance",
        "",
        (
            "Se ejecutaron solicitudes HTTP reales contra "
            "el servicio FastAPI local utilizando una tabla "
            "compartida con la suite interna de pytest."
        ),
        (
            "La ejecución utiliza adaptadores simulados "
            "del RAG y no constituye una evaluación de "
            "calidad semántica del modelo Gemini."
        ),
        "",
    ])

    RUTA.parent.mkdir(parents=True, exist_ok=True)
    RUTA.write_text(
        "\n".join(lineas),
        encoding="utf-8",
    )

    print(
        f"Registro escrito en {RUTA}: "
        f"{aprobados} de {len(resultados)} casos"
    )

    return 0 if aprobados == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
