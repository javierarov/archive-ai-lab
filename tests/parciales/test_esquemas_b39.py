"""Bloque 39: contratos de entrada y salida del servicio."""

import pytest
from pydantic import ValidationError

from servicio.esquemas import Consulta, Fuente, Respuesta, Salud


def test_contrato_consulta_exige_minimo_tres_caracteres():
    consulta = Consulta(pregunta="  ¿Qué documentos hay?  ")
    assert consulta.pregunta == "¿Qué documentos hay?"
    with pytest.raises(ValidationError):
        Consulta(pregunta="ab")


def test_consulta_rechaza_tipo_incorrecto():
    with pytest.raises(ValidationError):
        Consulta(pregunta=12345)


def test_consulta_rechaza_mas_de_quinientos_caracteres():
    with pytest.raises(ValidationError):
        Consulta(pregunta="A" * 501)


def test_respuesta_serializa_fuentes_y_salud():
    respuesta = Respuesta(estado="completado", respuesta="Documento encontrado [1].",
                         fuentes=[Fuente(numero=1, id="ARC-01", titulo="Acta")])
    assert respuesta.model_dump()["fuentes"][0]["id"] == "ARC-01"
    assert Salud(estado="ok").estado == "ok"
