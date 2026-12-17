"""Bloque 39: orquestación RAG con recuperador y generador simulados."""

import pytest
from langchain_core.documents import Document
from langchain_core.messages import AIMessage

import servicio_rag as rag


@pytest.fixture
def auditoria_aislada(monkeypatch, tmp_path):
    monkeypatch.setattr(rag, "RUTA_AUDITORIA", tmp_path / "traza_b39.jsonl")


def fuente_documental():
    return Document(page_content="Los documentos se organizan mediante un cuadro de clasificación.",
                    metadata={"id": "ARC-039", "titulo": "Clasificación documental"})


def test_contrato_consulta_valida_devuelve_cita(auditoria_aislada):
    resultado = rag.consultar(
        "¿Cómo se organizan los documentos?",
        recuperar=lambda pregunta, k: [fuente_documental()],
        generar=lambda mensajes: AIMessage(content="Se utiliza un cuadro de clasificación [1]."),
    )
    assert resultado["estado"] == "completado"
    assert resultado["fuentes"][0]["id"] == "ARC-039"
    assert "[1]" in resultado["respuesta"]


def test_sin_contexto_no_llama_al_generador(auditoria_aislada):
    def generador_prohibido(mensajes):
        pytest.fail("Se invocó el modelo sin documentos")
    resultado = rag.consultar("¿Dónde está el acta?", lambda p, k: [], generador_prohibido)
    assert resultado["estado"] == "sin_contexto_seguro"
    assert resultado["fuentes"] == []


def test_cita_inexistente_se_rechaza(auditoria_aislada):
    resultado = rag.consultar(
        "¿Qué describe el archivo?",
        recuperar=lambda p, k: [fuente_documental()],
        generar=lambda m: AIMessage(content="Información no respaldada [99]."),
    )
    assert resultado["estado"] == "sin_citas_verificables"
    assert resultado["fuentes"] == []


def test_no_admite_k_fuera_del_contrato(auditoria_aislada):
    with pytest.raises(ValueError, match="k debe ser"):
        rag.consultar("¿Qué contiene el archivo?", lambda p, k: [], lambda m: None, k=5)
