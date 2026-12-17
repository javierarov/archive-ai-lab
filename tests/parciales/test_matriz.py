"""Pruebas aisladas de la herramienta de comparación B42."""
from types import SimpleNamespace
from ejecutar_matriz import huella, motivos_de_falla


def respuesta(estado, texto, datos=None):
    def json():
        if datos is None:
            raise ValueError("no es JSON")
        return datos
    return SimpleNamespace(status_code=estado, text=texto, json=json)


def test_estado_y_contenido_correctos():
    assert motivos_de_falla({"estado": 200, "contiene": ["ok"]}, respuesta(200, "ok")) == []


def test_detecta_estado_distinto():
    assert "estado 200, se esperaba 422" in motivos_de_falla(
        {"estado": 422, "contiene": ["error"]}, respuesta(200, "error"))


def test_detecta_contenido_faltante_y_prohibido():
    motivos = motivos_de_falla({"estado": 200, "contiene": ["a"], "no_contiene": ["b"]}, respuesta(200, "b"))
    assert "falta 'a'" in motivos and "no debia aparecer 'b'" in motivos


def test_detecta_fuente_faltante():
    motivos = motivos_de_falla({"estado": 200, "fuentes": ["RAG-001"]}, respuesta(200, "", {"fuentes": []}))
    assert any("fuentes" in m for m in motivos)


def test_detecta_fuente_sobrante():
    motivos = motivos_de_falla({"estado": 200, "fuentes": []}, respuesta(200, "", {"fuentes": [{"id": "SOBRANTE"}]}))
    assert any("se esperaba []" in m for m in motivos)


def test_motivos_son_lista_de_cadenas():
    motivos = motivos_de_falla({"estado": 200, "contiene": ["x"], "fuentes": []}, respuesta(500, ""))
    assert isinstance(motivos, list) and all(isinstance(m, str) for m in motivos)


def test_huella_cambia_ante_modificacion():
    a = [{"id": "MP-01", "esperado": {"estado": 200}}]
    b = [{"id": "MP-01", "esperado": {"estado": 201}}]
    assert huella(a) == huella(list(a))
    assert huella(a) != huella(b)
