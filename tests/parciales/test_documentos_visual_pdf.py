"""Pruebas reales de PDF con texto seleccionable; no dependen de Gemini."""
from io import BytesIO
from uuid import uuid4

import pytest
from pypdf import PdfReader

from servicio import documentos_mvp as motor
from servicio.documentos_visuales import VISUALES, pdf_ejemplo, texto_ejemplo


@pytest.fixture(autouse=True)
def borrar_memoria():
    motor.SESIONES.clear()
    yield
    motor.SESIONES.clear()


@pytest.mark.parametrize("tipo", ["taller_visual", "biblioteca_visual", "feria_visual"])
def test_tres_documentos_tienen_pdf_con_texto(tipo):
    titulo, texto = texto_ejemplo(tipo)
    pdf = pdf_ejemplo(tipo)
    assert pdf.startswith(b"%PDF-")
    assert len(pdf) < 3 * 1024 * 1024
    lector = PdfReader(BytesIO(pdf))
    assert 1 <= len(lector.pages) <= 15
    extraido = "\n".join(p.extract_text() or "" for p in lector.pages)
    assert " ".join(titulo.split()) in " ".join(extraido.split())
    assert "ficticio" in extraido.lower()
    assert len(extraido) > 250
    assert texto


@pytest.mark.parametrize(
    ("tipo", "pregunta", "dato"),
    [
        ("taller_visual", "¿Cuánto cuesta la inscripción?", "12.000"),
        ("biblioteca_visual", "¿Cuántos libros se pueden pedir?", "3 libros"),
        ("feria_visual", "¿Cuándo es la feria?", "24 de enero de 2027"),
    ],
)
def test_pdf_generado_pasa_por_carga_real_y_responde(tipo, pregunta, dato):
    sesion = str(uuid4())
    pdf = pdf_ejemplo(tipo)
    info = motor.cargar_archivo(sesion, f"{tipo}.pdf", pdf)
    assert info["paginas"] >= 1
    assert info["fragmentos"] >= 1
    resultado = motor.preguntar(sesion, pregunta)
    assert resultado["estado"] == "completado"
    assert dato in resultado["respuesta"]
    assert resultado["fuentes"]


def test_corpus_visual_y_pdf_contienen_el_mismo_precio():
    sesion = str(uuid4())
    motor.cargar_ejemplo(sesion, "taller_visual")
    resultado = motor.preguntar(sesion, "¿Cuál es el valor de inscripción?")
    assert "12.000" in resultado["respuesta"]
    assert "12.000" in PdfReader(BytesIO(pdf_ejemplo("taller_visual"))).pages[0].extract_text()


def test_un_pdf_fuera_de_alcance_no_genera_una_respuesta_inventada():
    sesion = str(uuid4())
    motor.cargar_archivo(sesion, "taller.pdf", pdf_ejemplo("taller_visual"))
    resultado = motor.preguntar(sesion, "¿Cuál es la temperatura de Saturno?")
    assert resultado["estado"] == "sin_contexto_seguro"
    assert resultado["fuentes"] == []


def test_limpiar_sesion_permite_cargar_pdf_nuevo():
    sesion = str(uuid4())
    for tipo in VISUALES:
        motor.cargar_ejemplo(sesion, tipo)
    assert len(motor.listar(sesion)) == 3
    motor.limpiar(sesion)
    assert not motor.listar(sesion)
    info = motor.cargar_archivo(sesion, "nuevo.pdf", pdf_ejemplo("taller_visual"))
    assert info["fragmentos"] > 0
    assert len(motor.listar(sesion)) == 1


def test_las_tres_opciones_son_distintas_y_no_sustituyen_legacy():
    for tipo in VISUALES:
        assert tipo in motor.EJEMPLOS
    for legado in ("taller", "biblioteca", "garantia"):
        assert legado in motor.EJEMPLOS
