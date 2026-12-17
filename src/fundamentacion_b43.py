"""Comprobacion conservadora de cifras sin respaldo (Bloque 43).

No sustituye validacion semantica ni revision archivistica humana.
Solo coteja anos de cuatro digitos y magnitudes con porcentaje.
"""
import re

PATRON = re.compile(r"(?<![\w])(?:19|20)\d{2}(?![\w])|(?<![\w])\d+(?:[.,]\d+)?\s*%(?![\w])")
CITA = re.compile(r"\[\d+\]")


def normalizar(token):
    return re.sub(r"\s+", "", token).replace(",", ".").lower()


def cifras_no_respaldadas(respuesta: str, contexto: str) -> list[str]:
    """Detecta anos y porcentajes de la salida ausentes del contexto."""
    if not isinstance(respuesta, str) or not isinstance(contexto, str):
        raise TypeError("Se esperan textos de respuesta y contexto")
    respuesta_sin_citas = CITA.sub("", respuesta)
    referencia = {normalizar(x) for x in PATRON.findall(contexto)}
    return [x for x in PATRON.findall(respuesta_sin_citas)
            if normalizar(x) not in referencia]
