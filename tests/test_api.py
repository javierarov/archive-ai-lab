
"""Pruebas HTTP internas del Bloque 36."""

import pytest
from fastapi.testclient import TestClient

import servicio_rag
from casos import CASOS, ejecutar_caso
from servicio.main import app
import servicio.logica as logica


@pytest.fixture
def cliente(monkeypatch, tmp_path):
    monkeypatch.setenv("ARCHIVE_AI_MODO", "demo")
    monkeypatch.setattr(
        servicio_rag,
        "RUTA_AUDITORIA",
        tmp_path / "auditoria_http.jsonl",
    )

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as cliente_http:
        yield cliente_http


@pytest.mark.parametrize(
    "caso",
    CASOS,
    ids=[caso["id"] for caso in CASOS],
)
def test_caso_http(cliente, caso):
    correcto, estado, cuerpo = ejecutar_caso(
        cliente,
        caso,
    )

    assert correcto, (
        f"{caso['id']}: {caso['descripcion']}. "
        f"Esperado HTTP {caso['estado']} "
        f"con {caso['contiene']!r}; "
        f"obtenido HTTP {estado}: {cuerpo[:200]}"
    )


def test_error_interno_no_revela_detalles(cliente, monkeypatch):
    """Un fallo interno debe responder 500 sin filtrar detalles."""

    def provocar_error(_pregunta):
        raise RuntimeError("MARCADOR_INTERNO_PRIVADO")

    monkeypatch.setattr(
        logica,
        "responder",
        provocar_error,
    )

    respuesta = cliente.post(
        "/consultar",
        json={
            "pregunta": "Prueba de manejo de error interno"
        },
    )

    assert respuesta.status_code == 500
    assert respuesta.json() == {
        "codigo": "ERROR_INTERNO",
        "mensaje": "No se pudo completar la operación.",
    }
    assert "MARCADOR_INTERNO_PRIVADO" not in respuesta.text


def test_consulta_sin_contexto_no_inventa_fuentes(
    cliente, monkeypatch
):
    """La API debe abstenerse sin invocar el generador."""

    def generacion_prohibida(_mensajes):
        raise AssertionError(
            "No debe generarse texto sin contexto documental."
        )

    monkeypatch.setattr(
        logica,
        "generar_demo",
        generacion_prohibida,
    )

    respuesta = cliente.post(
        "/consultar",
        json={
            "pregunta": "¿Qué temperatura hace en Neptuno?"
        },
    )

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["estado"] == "sin_contexto_seguro"
    assert datos["fuentes"] == []
    assert "No tengo informacion documental" in datos["respuesta"]

