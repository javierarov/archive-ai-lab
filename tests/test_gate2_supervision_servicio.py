
"""Pruebas del servicio RAG supervisado - Gate 2."""

from uuid import uuid4

import pytest

from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langgraph.types import Command

import servicio_rag

from gate2_supervision_servicio import (
    construir_grafo_supervisado,
)


def preparar_escenario(tmp_path, monkeypatch):
    """Crea un RAG de prueba con contadores."""

    ruta = tmp_path / "auditoria_test.jsonl"

    monkeypatch.setattr(
        servicio_rag,
        "RUTA_AUDITORIA",
        ruta,
    )

    llamadas = {
        "recuperar": 0,
        "generar": 0,
    }

    def recuperar(pregunta, k):

        llamadas["recuperar"] += 1

        return [
            Document(
                page_content=(
                    "Los metadatos descriptivos "
                    "incluyen titulo y fecha."
                ),
                metadata={
                    "id": "RAG-001",
                    "titulo": "Descripcion archivistica",
                },
            )
        ]

    def generar(mensajes):

        llamadas["generar"] += 1

        return AIMessage(
            content=(
                "Los metadatos descriptivos "
                "incluyen titulo y fecha [1]."
            ),
            usage_metadata={
                "input_tokens": 30,
                "output_tokens": 12,
                "total_tokens": 42,
            },
        )

    grafo = construir_grafo_supervisado(
        recuperar,
        generar,
    )

    return grafo, llamadas, ruta


def configuracion_nueva():

    return {
        "configurable": {
            "thread_id": str(uuid4()),
        }
    }


def iniciar_consulta(grafo, configuracion):

    return grafo.invoke(
        {
            "pregunta": (
                "Que metadatos descriptivos "
                "incluye un documento?"
            ),
            "k": 3,
            "aprobado": False,
            "estado": "pendiente",
        },
        config=configuracion,
    )


# ==========================================
# PRUEBA 1: INTERRUPCION REAL
# ==========================================


def test_pausa_antes_de_ejecutar(
    tmp_path,
    monkeypatch,
):

    grafo, llamadas, ruta = preparar_escenario(
        tmp_path,
        monkeypatch,
    )

    config = configuracion_nueva()

    inicial = iniciar_consulta(grafo, config)

    assert "__interrupt__" in inicial

    assert "supervisar" in grafo.get_state(
        config
    ).next

    assert llamadas["recuperar"] == 0
    assert llamadas["generar"] == 0

    assert not ruta.exists()


# ==========================================
# PRUEBA 2: RECHAZO
# ==========================================


def test_rechazo_bloquea_rag(
    tmp_path,
    monkeypatch,
):

    grafo, llamadas, ruta = preparar_escenario(
        tmp_path,
        monkeypatch,
    )

    config = configuracion_nueva()

    iniciar_consulta(grafo, config)

    final = grafo.invoke(
        Command(resume=False),
        config=config,
    )

    assert final["estado"] == "rechazado"

    assert (
        final["resultado"]["estado"]
        == "rechazado_por_supervisor"
    )

    assert llamadas["recuperar"] == 0
    assert llamadas["generar"] == 0

    assert not ruta.exists()

    assert grafo.get_state(config).next == ()


# ==========================================
# PRUEBA 3: APROBACION
# ==========================================


def test_aprobacion_ejecuta_rag(
    tmp_path,
    monkeypatch,
):

    grafo, llamadas, ruta = preparar_escenario(
        tmp_path,
        monkeypatch,
    )

    config = configuracion_nueva()

    iniciar_consulta(grafo, config)

    assert llamadas["recuperar"] == 0
    assert llamadas["generar"] == 0

    final = grafo.invoke(
        Command(resume=True),
        config=config,
    )

    assert final["estado"] == "ejecutado"

    resultado = final["resultado"]

    assert resultado["estado"] == "completado"
    assert "[1]" in resultado["respuesta"]

    assert resultado["fuentes"][0]["id"] == "RAG-001"

    assert llamadas["recuperar"] == 1
    assert llamadas["generar"] == 1

    assert ruta.exists()

    assert grafo.get_state(config).next == ()


# ==========================================
# PRUEBA 4: AISLAMIENTO DE SOLICITUDES
# ==========================================


def test_aprobaciones_independientes(
    tmp_path,
    monkeypatch,
):

    grafo, llamadas, ruta = preparar_escenario(
        tmp_path,
        monkeypatch,
    )

    primera = configuracion_nueva()
    segunda = configuracion_nueva()

    iniciar_consulta(grafo, primera)
    iniciar_consulta(grafo, segunda)

    assert llamadas["recuperar"] == 0
    assert llamadas["generar"] == 0

    aprobado = grafo.invoke(
        Command(resume=True),
        config=primera,
    )

    assert aprobado["estado"] == "ejecutado"

    assert llamadas["recuperar"] == 1
    assert llamadas["generar"] == 1

    # La segunda solicitud sigue esperando.
    assert "supervisar" in grafo.get_state(
        segunda
    ).next

    rechazado = grafo.invoke(
        Command(resume=False),
        config=segunda,
    )

    assert rechazado["estado"] == "rechazado"

    # Rechazar la segunda no produce
    # llamadas adicionales.
    assert llamadas["recuperar"] == 1
    assert llamadas["generar"] == 1

