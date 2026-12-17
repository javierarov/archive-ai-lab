"""Pruebas del generador, la cobertura de errores y la huella."""
from ejemplos_api import EJEMPLOS
from generar_api_md import ejecutar_ejemplos, huella, render


def test_ids_unicos_y_tipos_de_error_presentes():
    assert len({e['id'] for e in EJEMPLOS}) == len(EJEMPLOS)
    assert {200, 404, 405, 422} <= {e['esperado'] for e in EJEMPLOS}


def test_ejemplos_ejecutados_en_memoria_con_estados_previstos():
    filas=ejecutar_ejemplos()
    assert len(filas)==len(EJEMPLOS)
    assert all(estado==e['esperado'] for e,estado,_ in filas)


def test_referencia_menciona_endpoints_y_casos_negativos():
    texto=render()
    assert 'POST' in texto and '/consultar' in texto
    assert '/salud' in texto and 'API-04' in texto and 'API-08' in texto
    assert 'modo **demo**' in texto


def test_huella_es_determinista():
    assert huella()==huella()
