
"""Bloque 34: leer la ficha como datos estructurados."""

import re
from pathlib import Path

from verificar_ficha import RUTA, leer_secciones


def cargar(ruta=RUTA):
    texto = Path(ruta).read_text(encoding="utf-8")
    secciones = leer_secciones(texto)

    requisitos = secciones[2][1]
    criterios_texto = secciones[4][1]
    plan = secciones[5][1]

    rf = dict(
        re.findall(
            r"(?m)^- (RF-\d{2}): (.+)$",
            requisitos,
        )
    )

    rnf = dict(
        re.findall(
            r"(?m)^- (RNF-\d{2}): (.+)$",
            requisitos,
        )
    )

    cajones = {}

    for nombre in (
        "Imprescindible",
        "Deseable",
        "Fuera de alcance",
    ):
        coincidencia = re.search(
            rf"(?m)^{nombre}:\s*(.*)$",
            requisitos,
        )

        cajones[nombre] = (
            re.findall(
                r"RF-\d{2}",
                coincidencia.group(1),
            )
            if coincidencia
            else []
        )

    criterios = []

    for identificador, cubre, descripcion in re.findall(
        r"(?m)^- (CA-\d{2}) "
        r"\((RF-\d{2}|RNF-\d{2})\): (.+)$",
        criterios_texto,
    ):
        criterios.append({
            "id": identificador,
            "cubre": cubre,
            "texto": descripcion,
        })

    hitos = []

    for identificador, horas, descripcion in re.findall(
        r"(?m)^- (H\d+) "
        r"\((\d+(?:[.,]\d+)?) h\): (.+)$",
        plan,
    ):
        hitos.append({
            "id": identificador,
            "horas": float(horas.replace(",", ".")),
            "texto": descripcion,
            "cubre": re.findall(
                r"(?:RF|RNF)-\d{2}",
                descripcion.split(
                    "Se comprueba con:"
                )[0],
            ),
            "criterios": re.findall(
                r"CA-\d{2}",
                descripcion.split(
                    "Se comprueba con:"
                )[-1],
            ),
        })

    def obtener_horas(nombre):
        coincidencia = re.search(
            rf"(?m)^{nombre}:\s*"
            r"(\d+(?:[.,]\d+)?)\s*h",
            plan,
        )
        if not coincidencia:
            raise ValueError(
                f"Falta el dato: {nombre}"
            )
        return float(
            coincidencia.group(1).replace(",", ".")
        )

    return {
        "rf": rf,
        "rnf": rnf,
        "cajones": cajones,
        "criterios": criterios,
        "hitos": hitos,
        "disponibles": obtener_horas(
            "Horas disponibles"
        ),
        "margen": obtener_horas(
            "Margen de imprevistos"
        ),
    }

