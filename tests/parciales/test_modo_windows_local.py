"""Pruebas de la entrada ligera Windows, sin Docker ni llamadas a proveedores."""
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest

from servicio.local_app import app
from servicio import documentos_mvp as motor
from servicio.documentos_visuales import pdf_ejemplo


@pytest.fixture(autouse=True)
def limpiar():
    motor.SESIONES.clear()
    yield
    motor.SESIONES.clear()


def test_local_arranca_sin_indice_historico():
    assert app.title == "Archive AI Lab · Windows local"
    with TestClient(app) as client:
        r = client.get("/salud")
        assert r.status_code == 200
        assert r.json() == {"estado": "ok"}


def test_local_clasico_permite_preguntas_sugeridas():
    with TestClient(app) as client:
        preguntas = [
            ("¿Qué metadatos identifican un documento?", "metadatos"),
            ("¿Cómo se clasifica un documento de archivo?", "clasificación"),
            ("¿Qué información incluye una ficha descriptiva?", "metadatos"),
        ]
        for pregunta, contiene in preguntas:
            r = client.post("/consultar", json={"pregunta": pregunta})
            assert r.status_code == 200
            dato = r.json()
            assert dato["estado"] == "completado"
            assert contiene in dato["respuesta"].lower()
            assert dato["fuentes"][0]["numero"] == 1


def test_local_documento_real_usa_mismo_endpoint():
    sesion = str(uuid4())
    motor.cargar_archivo(sesion, "taller-publico.pdf", pdf_ejemplo("taller_visual"))
    with TestClient(app) as client:
        lista = client.get("/documentos/lista", params={"sesion": sesion})
        assert lista.status_code == 200
        assert lista.json()["documentos"][0]["nombre"] == "taller-publico.pdf"
        pdf = client.get("/documentos/archivo-pdf", params={
            "sesion": sesion, "nombre": "taller-publico.pdf",
        })
        assert pdf.status_code == 200
        assert pdf.content.startswith(b"%PDF-")
        resultado = client.post("/documentos/preguntar", json={
            "sesion": sesion,
            "documento": "taller-publico.pdf",
            "pregunta": "¿De qué trata el documento?",
            "proveedor": "extractivo",
        })
        assert resultado.status_code == 200
        assert resultado.json()["estado"] == "completado"
        assert resultado.json()["fuentes"]


def test_local_no_requiere_gemini_ni_ollama_para_consulta_extractiva(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    sesion = str(uuid4())
    motor.agregar(sesion, "biblioteca.txt", [
        "Las fichas contienen título, productor y fecha. "
        "La clasificación documental ordena registros por funciones."
    ])
    with TestClient(app) as client:
        r = client.post("/documentos/preguntar", json={
            "sesion": sesion, "documento": "biblioteca.txt",
            "pregunta": "¿Qué metadatos contiene la ficha?",
            "proveedor": "extractivo",
        })
    assert r.status_code == 200
    assert r.json()["fuentes"]
