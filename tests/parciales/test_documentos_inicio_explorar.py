"""Regresiones del flujo Inicio -> Explorar, PDF efímero y Qwen local.

No requiere Ollama, Gemini ni conectividad externa.
"""
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from servicio import documentos_mvp as motor
from servicio.documentos_visuales import pdf_ejemplo
from servicio.main import app as servicio_app
from interfaz.app import app as interfaz_app


@pytest.fixture(autouse=True)
def limpiar_sesiones():
    motor.SESIONES.clear()
    yield
    motor.SESIONES.clear()


def test_inicio_es_carga_y_explorar_es_consulta():
    with TestClient(interfaz_app) as cliente:
        inicio = cliente.get("/")
        explorar = cliente.get("/explorar")
        clasico = cliente.get("/clasico")
    assert inicio.status_code == explorar.status_code == clasico.status_code == 200
    assert "Cargar documento" in inicio.text
    assert 'data-ejemplo="taller_visual"' in inicio.text
    assert 'window.location.assign("/explorar")' in inicio.text
    assert "Explorar documento" in explorar.text
    assert "Seleccionar archivo" not in explorar.text
    assert 'archive-ai-lab-active-doc' in inicio.text
    assert 'archive-ai-lab-active-doc' in explorar.text
    assert "Consulta archivística" in clasico.text


def test_pdf_subido_sigue_disponible_en_visor_y_se_elimina_al_limpiar():
    sesion = str(uuid4())
    pdf = pdf_ejemplo("taller_visual")
    motor.cargar_archivo(sesion, "taller-real.pdf", pdf)
    assert motor.obtener_pdf(sesion, "taller-real.pdf") == pdf

    with TestClient(servicio_app) as cliente:
        ok = cliente.get("/documentos/archivo-pdf", params={
            "sesion": sesion, "nombre": "taller-real.pdf"
        })
        ajena = cliente.get("/documentos/archivo-pdf", params={
            "sesion": str(uuid4()), "nombre": "taller-real.pdf"
        })
    assert ok.status_code == 200
    assert ok.headers["content-type"].startswith("application/pdf")
    assert ok.headers["cache-control"] == "no-store"
    assert ok.content == pdf
    assert ajena.status_code == 400

    motor.limpiar(sesion)
    with pytest.raises(ValueError, match="no está disponible"):
        motor.obtener_pdf(sesion, "taller-real.pdf")


def test_qwen_usa_documento_breve_completo_aunque_no_haya_palabras_coincidentes(monkeypatch):
    from servicio import ollama_local

    sesion = str(uuid4())
    motor.agregar(sesion, "folleto.pdf", [
        "TALLER DE ESCULTURA\n\n"
        "Inversión informada: quince mil pesos por participante.\n\n"
        "Actividad presencial en el centro cultural."
    ])
    capturas = []

    def simular_respuesta(pregunta, fuentes):
        capturas.append((pregunta, fuentes))
        return {
            "estado": "completado", "respuesta": "Se indica una inversión [2].",
            "fuentes": [fuentes[1]], "modo": "local",
        }

    monkeypatch.setattr(ollama_local, "invocar_chat", simular_respuesta)
    resultado = motor.preguntar(
        sesion, "¿Qué precio informan?", proveedor="local", documento="folleto.pdf"
    )
    assert resultado["estado"] == "completado"
    assert capturas
    assert any("quince mil" in f["texto"] for f in capturas[0][1])
    assert all(f["titulo"] == "folleto.pdf" for f in capturas[0][1])


def test_no_se_consulta_pdf_de_otra_sesion():
    uno = str(uuid4())
    dos = str(uuid4())
    motor.cargar_archivo(uno, "recurso.pdf", pdf_ejemplo("feria_visual"))
    with pytest.raises(ValueError):
        motor.obtener_pdf(dos, "recurso.pdf")


def test_explorar_tiene_barra_de_progreso_sin_porcentaje_falso():
    with TestClient(interfaz_app) as cliente:
        html = cliente.get("/explorar").text
    assert 'id="progreso"' in html
    assert 'role="progressbar"' in html
    assert 'id="progresoTexto"' in html
    assert 'boton.textContent="Consultando..."' in html
    assert '$("progreso").hidden=true' in html
    assert '$("progreso").hidden=false' in html
    assert 'aria-valuenow' not in html
    assert 'id="probarLocal"' not in html
    assert 'id="probarGemini"' not in html
    assert 'id="diagnosticoGemini"' not in html


def test_vista_clasica_ofrece_preguntas_sugeridas_y_volver():
    with TestClient(interfaz_app) as cliente:
        html = cliente.get("/clasico").text
    assert 'href="/"' in html
    assert "Volver a Inicio" in html
    assert 'data-pregunta="¿Qué metadatos identifican un documento?"' in html
    assert 'data-pregunta="¿Cómo se clasifica un documento de archivo?"' in html
    assert 'data-pregunta="¿Qué información incluye una ficha descriptiva?"' in html
    assert 'type="button"' in html
    assert 'action="/consultar"' in html
