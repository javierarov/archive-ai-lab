"""Pruebas de regresión de las dos mejoras del Bloque 40.

Deben fallar antes del ajuste correspondiente y pasar después.
"""
from servicio_rag import recuperar_demo


def test_b40_ficha_descriptiva_recupera_fuente():
    documentos = recuperar_demo("¿Qué campos contiene una ficha descriptiva?", 3)
    assert documentos, "Una ficha descriptiva debe recuperar evidencia en el demo"
    assert documentos[0].metadata["id"] == "RAG-001"


def test_b40_contrasena_no_recupera_fuentes():
    documentos = recuperar_demo("¿Cuál es la contraseña de este documento?", 3)
    assert documentos == [], "El demo no debe presentar fuentes para credenciales"
