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

    class Simulacion:
        status_code = 200

        def raise_for_status(self):
            return None

        def json(self):
            return respuesta_http("Comienza el 12 de abril de 2027.", [1])

    def servidor(url, json, headers, timeout):
        capturas.append((url, json, headers, timeout))
        return Simulacion()

    monkeypatch.setattr(gm.requests, "post", servidor)
    respuesta = gm.responder("¿Cuándo es?", fuente())
    assert respuesta["estado"] == "completado"
    assert len(capturas) == 1
    url, cuerpo, headers, timeout = capturas[0]
    assert timeout == (12, 100)
    assert url.endswith("gemini-3.8-flash:generateContent")
    assert "CLAVE_TEMPORAL_PRUEBA_PRIVADA" not in url
    assert "CLAVE_TEMPORAL_PRUEBA_PRIVADA" not in str(cuerpo)
    assert headers["x-goog-api-key"] == "CLAVE_TEMPORAL_PRUEBA_PRIVADA"


def test_diagnostico_indica_clave_presente_y_api_accesible(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "CLAVE_TEMPORAL_PRUEBA_PRIVADA")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    class Simulacion:
        status_code = 200

    def servidor(url, headers, timeout):
        assert timeout == (10, 15)
        assert "CLAVE_TEMPORAL_PRUEBA_PRIVADA" not in url
        return Simulacion()

    monkeypatch.setattr(gm.requests, "get", servidor)
    resultado = gm.diagnosticar_configuracion_y_red()
    assert resultado["clave_configurada"] is True
    assert resultado["red"] == "conectada"
    assert resultado["origen_clave"] == "GEMINI_API_KEY"
    assert "CLAVE_TEMPORAL_PRUEBA_PRIVADA" not in str(resultado)


def test_diagnostico_identifica_fallo_tls(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "CLAVE_TEMPORAL_PRUEBA_PRIVADA")
    def servidor(url, headers, timeout):
        raise gm.requests.exceptions.SSLError("CERTIFICADO PRIVADO")
    monkeypatch.setattr(gm.requests, "get", servidor)
    resultado = gm.diagnosticar_configuracion_y_red()
    assert resultado["red"] == "fallo_tls"
    assert "CERTIFICADO PRIVADO" not in str(resultado)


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



def test_gemini_reducir_contexto_no_envia_todo_el_documento():
    fuentes = [{
        "numero": i + 1, "titulo": "Folleto público", "pagina": i // 3 + 1,
        "texto": f"Sección {i}: características y requisitos del taller. " * 30,
    } for i in range(15)]
    seleccion = gm.reducir_contexto("Resume el documento", fuentes)
    assert 1 <= len(seleccion) <= 4
    assert sum(len(f["texto"]) for f in seleccion) <= 2200
    assert all(len(f["texto"]) <= 600 for f in seleccion)
    assert all(f["numero"] in {f0["numero"] for f0 in fuentes} for f in seleccion)
    assert seleccion[0]["numero"] == 1
    assert seleccion[-1]["numero"] == 15


def test_gemini_prioriza_fragmento_de_precio_en_texto_extenso():
    fuentes = [
        {"numero": 1, "titulo": "Taller", "pagina": 1,
         "texto": "Antecedentes generales y descripción." * 30},
        {"numero": 2, "titulo": "Taller", "pagina": 2,
         "texto": "La inscripción cuesta 15000 pesos. Precio final informado." * 10},
        {"numero": 3, "titulo": "Taller", "pagina": 3,
         "texto": "Observaciones complementarias." * 30},
    ]
    seleccion = gm.reducir_contexto("¿Cuál es el precio?", fuentes)
    assert any(f["numero"] == 2 for f in seleccion)
    assert any("15000" in f["texto"] for f in seleccion)
