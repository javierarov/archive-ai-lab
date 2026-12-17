"""Pruebas del detector y su conexion al RAG (sin Gemini ni Docker)."""
import pytest
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from src.fundamentacion_b43 import cifras_no_respaldadas
import servicio_rag as rag


@pytest.fixture
def auditoria(monkeypatch, tmp_path):
    monkeypatch.setattr(rag, "RUTA_AUDITORIA", tmp_path / "b43.jsonl")


def doc(texto="Se catalogaron 12 fondos documentales en 2024."):
    return Document(page_content=texto, metadata={"id": "ARCH-001", "titulo": "Informe anual"})


def consulta(respuesta, texto="Se catalogaron 12 fondos documentales en 2024."):
    return rag.consultar("¿Qué consta en el informe archivístico?", lambda pregunta, k: [doc(texto)],
                         lambda mensajes: AIMessage(content=respuesta))


def test_anos_inventados_no_aparecen_en_contexto():
    assert cifras_no_respaldadas("En 2025 ocurrió [1]", "En 2024 ocurrió") == ["2025"]


def test_porcentaje_inventado_se_detecta():
    assert cifras_no_respaldadas("El archivo cubre 95 % [1]", "Cobertura de 80%") == ["95 %"]


def test_valores_si_fundamentados_se_aceptan():
    assert cifras_no_respaldadas("En 2024 alcanzó 80% [1]", "En 2024 alcanzó 80 %") == []


def test_cita_no_es_una_cifra_de_la_respuesta():
    assert cifras_no_respaldadas("Documentación [1]", "Documentación") == []


def test_rag_rechaza_ano_fabricado(auditoria):
    r = consulta("Se catalogaron 20 fondos en 2025 [1].")
    assert r["estado"] == "sin_citas_verificables"
    assert r["fuentes"] == []


def test_rag_conserva_respuesta_con_ano_documentado(auditoria):
    r = consulta("En 2024 se catalogaron fondos [1].")
    assert r["estado"] == "completado"
    assert r["fuentes"][0]["id"] == "ARCH-001"


def test_rag_sigue_rechazando_cita_falsa(auditoria):
    r = consulta("En 2024 se catalogaron fondos [99].")
    assert r["estado"] == "sin_citas_verificables"


def test_rag_rechaza_porcentaje_no_documentado(auditoria):
    r = consulta("El 80% de los fondos estaba disponible [1].")
    assert r["estado"] == "sin_citas_verificables"


def test_sin_fuentes_no_invoca_modelo(auditoria):
    def generador(_):
        pytest.fail("No debe generar sin documentos")
    r = rag.consultar("¿Qué fecha consta?", lambda p, k: [], generador)
    assert r["estado"] == "sin_contexto_seguro"
