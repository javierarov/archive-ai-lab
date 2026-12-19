"""Pruebas del MVP sin credenciales ni conexión a Gemini."""
from uuid import uuid4
import pytest
from servicio import documentos_mvp as m


@pytest.fixture(autouse=True)
def limpiar():
    m.SESIONES.clear()
    yield
    m.SESIONES.clear()


def sesion():
    return str(uuid4())


def test_documento_taller_se_carga():
    s = sesion()
    archivo = m.cargar_ejemplo(s, "taller")
    assert archivo["fragmentos"] >= 4
    assert m.listar(s)[0]["nombre"].startswith("Bases ficticias")


def test_pregunta_cotidiana_encuentra_fecha():
    s = sesion()
    m.cargar_ejemplo(s, "taller")
    resultado = m.preguntar(s, "¿Cuándo es el taller?")
    assert resultado["estado"] == "completado"
    assert "abril de 2027" in resultado["respuesta"]
    assert resultado["fuentes"]


def test_pregunta_cotidiana_encuentra_precio():
    s = sesion()
    m.cargar_ejemplo(s, "taller")
    resultado = m.preguntar(s, "¿Cuánto cuesta participar?")
    assert resultado["estado"] == "completado"
    assert "12.000" in resultado["respuesta"]


def test_resumen_es_recuperacion_no_respuesta_fija():
    s = sesion()
    m.cargar_ejemplo(s, "garantia")
    r = m.preguntar(s, "Resúmelo")
    assert r["estado"] == "completado"
    assert "cafetera" in r["respuesta"].lower()
    assert r["modo"] == "extractivo"


def test_cargar_texto_propio_y_preguntar_libre():
    s = sesion()
    m.cargar_archivo(s, "instrucciones.txt", b"El plazo de devolucion es de ocho dias habiles.")
    r = m.preguntar(s, "¿Cuál es el plazo de devolución?")
    assert "ocho dias habiles" in r["respuesta"]
    assert r["fuentes"][0]["titulo"] == "instrucciones.txt"


def test_se_rechaza_pregunta_fuera_del_documento():
    s = sesion()
    m.cargar_ejemplo(s, "taller")
    r = m.preguntar(s, "¿Cuál es la masa de Júpiter?")
    assert r["estado"] == "sin_contexto_seguro"
    assert not r["fuentes"]


def test_las_sesiones_no_comparten_documentos():
    a, b = sesion(), sesion()
    m.cargar_ejemplo(a, "biblioteca")
    assert m.listar(a)
    assert not m.listar(b)
    with pytest.raises(ValueError):
        m.preguntar(b, "¿Cuántos libros puedo llevar?")


def test_archivo_ilegible_y_extension_no_admitida():
    s = sesion()
    with pytest.raises(ValueError):
        m.cargar_archivo(s, "documento.docx", b"no docx")
    with pytest.raises(ValueError):
        m.cargar_archivo(s, "documento.pdf", b"no PDF")


def test_gemini_sin_clave_da_error_explicito(monkeypatch):
    s = sesion()
    m.cargar_ejemplo(s, "taller")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="no está configurado"):
        m.preguntar(s, "¿Cuándo es el taller?", usar_gemini=True)


def test_limite_de_archivos():
    s = sesion()
    for n in ("taller","biblioteca","garantia"):
        m.cargar_ejemplo(s, n)
    with pytest.raises(ValueError, match="tres documentos"):
        m.cargar_archivo(s, "otro.txt", b"Texto de un documento adicional.")
