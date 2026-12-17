"""Bloque 39: elección del modo demo/real sin ejecutar generadores."""

import pytest
import servicio.logica as logica


def configurar_dobles(monkeypatch):
    demo_recuperar = lambda pregunta, k: []
    demo_generar = lambda mensajes: None
    real_recuperar = lambda pregunta, k: []
    real_generar = lambda mensajes: None
    monkeypatch.setattr(logica, "recuperar_demo", demo_recuperar)
    monkeypatch.setattr(logica, "generar_demo", demo_generar)
    monkeypatch.setattr(logica, "recuperar_real", real_recuperar)
    monkeypatch.setattr(logica, "generar_real", real_generar)
    capturado = {}

    def consulta_falsa(pregunta, recuperar, generar, k):
        capturado.update(pregunta=pregunta, recuperar=recuperar, generar=generar, k=k)
        return {"estado": "simulado", "fuentes": []}

    monkeypatch.setattr(logica, "consultar", consulta_falsa)
    return capturado, (demo_recuperar, demo_generar), (real_recuperar, real_generar)


def test_contrato_modo_demo_selecciona_dobles(monkeypatch):
    capturado, demo, _ = configurar_dobles(monkeypatch)
    monkeypatch.setenv("ARCHIVE_AI_MODO", "demo")
    respuesta = logica.responder("Consulta documental")
    assert respuesta["estado"] == "simulado"
    assert capturado["recuperar"] is demo[0]
    assert capturado["generar"] is demo[1]
    assert capturado["k"] == 3


def test_modo_real_selecciona_implementaciones_reales_sin_invocarlas(monkeypatch):
    capturado, _, real = configurar_dobles(monkeypatch)
    monkeypatch.setenv("ARCHIVE_AI_MODO", "real")
    logica.responder("Consulta documental")
    assert capturado["recuperar"] is real[0]
    assert capturado["generar"] is real[1]


def test_modo_invalido_falla_en_forma_explicita(monkeypatch):
    configurar_dobles(monkeypatch)
    monkeypatch.setenv("ARCHIVE_AI_MODO", "otro")
    with pytest.raises(ValueError, match="ARCHIVE_AI_MODO"):
        logica.responder("Consulta documental")
