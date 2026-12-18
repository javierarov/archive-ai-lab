"""Pruebas aisladas del motor Gemini con formato JSON, sin llamadas externas."""
from io import BytesIO
import json
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from servicio import gemini_documental as gm
from servicio import documentos_mvp as motor
from servicio.main import app


@pytest.fixture(autouse=True)
def limpiar_sesiones():
    motor.SESIONES.clear()
    yield
    motor.SESIONES.clear()


def fuente():
    return [{
        "numero": 1, "titulo": "Taller público", "pagina": 1,
        "texto": "El taller comienza el 12 de abril de 2027."
    }]


def respuesta_http(texto, citas, razon="STOP"):
    return {
        "candidates": [{
            "finishReason": razon,
            "content": {"parts": [{
                "text": json.dumps({
                    "respuesta": texto, "citas": citas,
                }, ensure_ascii=False),
            }]},
        }],
    }


def test_solicitud_gemini_usa_esquema_y_nivel_de_pensamiento_bajo():
    payload = gm.construir_solicitud("¿Cuándo es?", fuente())
    config = payload["generationConfig"]
    assert config["responseMimeType"] == "application/json"
    assert config["responseSchema"]["required"] == ["respuesta", "citas"]
    assert config["thinkingConfig"] == {"thinkingLevel": "LOW"}
    assert "12 de abril de 2027" in payload["contents"][0]["parts"][0]["text"]


def test_gemini_regresa_texto_y_referencias_validadas():
    r = gm.interpretar(
        respuesta_http("Comienza el 12 de abril de 2027.", [1]),
        fuente(), "gemini-3.8-flash"
    )
    assert r["estado"] == "completado"
    assert r["respuesta"] == "Comienza el 12 de abril de 2027. [1]"
    assert len(r["fuentes"]) == 1
    assert r["modelo"] == "gemini-3.8-flash"


@pytest.mark.parametrize("texto,citas", [
    ("Comienza el 12 de abril de 2027.", []),
    ("Comienza el 12 de abril de 2027.", [999]),
    ("Comienza en 2034.", [1]),
])
def test_gemini_bloquea_citas_o_fechas_no_validas(texto, citas):
    r = gm.interpretar(
        respuesta_http(texto, citas), fuente(), "gemini-3.8-flash"
    )
    assert r["estado"] == "sin_citas_verificables"
    assert not r["fuentes"]


def test_gemini_abstiene_sin_datos():
    r = gm.interpretar(respuesta_http("", []), fuente(), "gemini-3.8-flash")
    assert r["estado"] == "sin_contexto_seguro"


def test_gemini_informa_respuesta_truncada():
    datos = respuesta_http("", [], "MAX_TOKENS")
    r = gm.interpretar(datos, fuente(), "gemini-3.8-flash")
    assert r["estado"] == "sin_citas_verificables"
    assert "MAX_TOKENS" in r["respuesta"]


def test_gemini_consulta_la_api_sin_exponer_clave(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "CLAVE_TEMPORAL_PRUEBA_PRIVADA")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.8-flash")
    capturas = []

    def servidor(request, timeout):
        capturas.append((request, timeout))
        return BytesIO(json.dumps(
            respuesta_http("Comienza el 12 de abril de 2027.", [1])
        ).encode())

    monkeypatch.setattr(gm, "urlopen", servidor)
    respuesta = gm.responder("¿Cuándo es?", fuente())
    assert respuesta["estado"] == "completado"
    assert len(capturas) == 1
    peticion, timeout = capturas[0]
    assert timeout == 75
    assert peticion.full_url.endswith("gemini-3.8-flash:generateContent")
    assert "CLAVE_TEMPORAL_PRUEBA_PRIVADA" not in peticion.full_url
    assert "CLAVE_TEMPORAL_PRUEBA_PRIVADA" not in peticion.data.decode()
    assert peticion.get_method() == "POST"


def test_gemini_usa_texto_completo_si_pdf_es_breve(monkeypatch):
    capturas = []

    def generador(pregunta, fuentes):
        capturas.append((pregunta, fuentes))
        return gm.interpretar(
            respuesta_http("La actividad inicia el 12 de abril de 2027.", [1]),
            fuentes, "gemini-3.8-flash"
        )

    monkeypatch.setattr(gm, "responder", generador)
    sesion = str(uuid4())
    motor.agregar(sesion, "material.pdf", [
        "La actividad inicia el 12 de abril de 2027. "
        "El documento explica el calendario de la actividad."
    ])
    r = motor.preguntar(
        sesion, "¿En qué fecha comienza?", documento="material.pdf",
        proveedor="gemini"
    )
    assert r["estado"] == "completado"
    assert capturas and "12 de abril" in capturas[0][1][0]["texto"]


def test_api_probar_gemini_no_usa_documento_de_sesion(monkeypatch):
    import servicio.documentos_api as api

    prueba = {
        "estado": "conectado",
        "modelo": "gemini-3.8-flash",
        "mensaje": "Gemini respondió usando un documento sintético.",
    }
    monkeypatch.setattr(api, "prueba_documental", lambda: prueba)
    with TestClient(app) as client:
        respuesta = client.post("/documentos/probar-ia", json={})
    assert respuesta.status_code == 200
    assert respuesta.json() == prueba
