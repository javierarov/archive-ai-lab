
"""Bloque 35: comprobaciones del servicio Archive AI Lab."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

import servicio.logica as logica
import servicio_rag
from servicio.main import app


cliente = TestClient(app, raise_server_exceptions=False)


def documentacion():
    respuesta = cliente.get("/docs")
    esquema = cliente.get("/openapi.json")

    rutas = esquema.json()["paths"]

    correcto = (
        respuesta.status_code == 200
        and esquema.status_code == 200
        and "/salud" in rutas
        and "/consultar" in rutas
    )

    return correcto, f"rutas: {list(rutas)}"


def campos_documentados():
    esquema = cliente.get("/openapi.json").json()
    modelos = esquema["components"]["schemas"]

    sin_descripcion = []

    for nombre in ("Salud", "Consulta", "Fuente", "Respuesta"):
        propiedades = modelos[nombre]["properties"]

        for campo, datos in propiedades.items():
            if not datos.get("description"):
                sin_descripcion.append(f"{nombre}.{campo}")

    return (
        len(sin_descripcion) == 0,
        f"campos sin descripción: {sin_descripcion}",
    )


def salud():
    respuesta = cliente.get("/salud")

    correcto = (
        respuesta.status_code == 200
        and respuesta.json() == {"estado": "ok"}
    )

    return correcto, f"estado HTTP: {respuesta.status_code}"


def ca_01():
    """Diez solicitudes HTTP con contrato JSON válido."""
    preguntas = [
        f"¿Qué metadatos identifican un documento? Prueba {n}"
        for n in range(1, 11)
    ]

    aprobadas = 0

    for pregunta in preguntas:
        respuesta = cliente.post(
            "/consultar",
            json={"pregunta": pregunta},
        )

        if respuesta.status_code != 200:
            continue

        datos = respuesta.json()

        if (
            set(datos) == {"estado", "respuesta", "fuentes"}
            and isinstance(datos["respuesta"], str)
            and isinstance(datos["fuentes"], list)
        ):
            aprobadas += 1

    return aprobadas == 10, f"{aprobadas}/10 respuestas válidas"


def citas_demo():
    respuesta = cliente.post(
        "/consultar",
        json={
            "pregunta": (
                "¿Qué metadatos descriptivos "
                "permiten identificar un documento?"
            )
        },
    )

    if respuesta.status_code != 200:
        return False, f"HTTP {respuesta.status_code}"

    datos = respuesta.json()
    fuentes = datos["fuentes"]

    correcto = (
        datos["estado"] == "completado"
        and "[1]" in datos["respuesta"]
        and len(fuentes) >= 1
        and fuentes[0]["id"] == "RAG-001"
    )

    return correcto, f"fuentes recibidas: {len(fuentes)}"


def ca_03():
    """Tres consultas sin contexto; el generador no debe ejecutarse."""

    with (
        patch.object(logica, "recuperar_demo", return_value=[]),
        patch.object(
            logica,
            "generar_demo",
            side_effect=AssertionError(
                "No debe invocarse el generador sin contexto."
            ),
        ) as generador,
    ):
        aprobadas = 0

        for numero in range(1, 4):
            respuesta = cliente.post(
                "/consultar",
                json={
                    "pregunta": (
                        f"Consulta sin contexto seguro {numero}"
                    )
                },
            )

            if respuesta.status_code != 200:
                continue

            datos = respuesta.json()

            if (
                datos["estado"] == "sin_contexto_seguro"
                and datos["fuentes"] == []
            ):
                aprobadas += 1

        correcto = (
            aprobadas == 3
            and generador.call_count == 0
        )

    return correcto, (
        f"{aprobadas}/3 abstenciones; "
        f"llamadas al generador: {generador.call_count}"
    )


COMPROBACIONES = [
    ("DOC-01", "documentación accesible", documentacion),
    ("DOC-02", "campos documentados", campos_documentados),
    ("SALUD", "endpoint de salud", salud),
    ("CA-01", "contrato JSON en 10 consultas", ca_01),
    ("CITAS", "cita y fuente en modo demo", citas_demo),
    ("CA-03", "abstención sin contexto", ca_03),
]


def main():
    cumplidas = 0

    with TemporaryDirectory() as carpeta:
        ruta_auditoria = Path(carpeta) / "auditoria.jsonl"

        with (
            patch.dict(os.environ, {"ARCHIVE_AI_MODO": "demo"}),
            patch.object(
                servicio_rag,
                "RUTA_AUDITORIA",
                ruta_auditoria,
            ),
        ):
            for codigo, nombre, prueba in COMPROBACIONES:
                try:
                    correcto, evidencia = prueba()
                except Exception as error:
                    correcto = False
                    evidencia = type(error).__name__

                estado = "PASA" if correcto else "FALLA"

                print(
                    f"{estado} {codigo}: {nombre} -> {evidencia}"
                )

                cumplidas += int(correcto)

    print(
        f"\n{cumplidas} de {len(COMPROBACIONES)} "
        "comprobaciones cumplidas"
    )

    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
