
"""
Genera la matriz de riesgos del Gate 2 en Markdown.

Utiliza los siete riesgos definidos en matriz_riesgos.py.
No modifica la matriz original ni realiza llamadas externas.
"""

from pathlib import Path

from matriz_riesgos import construir_matriz, validar_matriz


RAIZ = Path(__file__).resolve().parent
DESTINO = RAIZ / "docs" / "matriz_riesgos.md"


def limpiar_celda(valor):
    texto = str(valor).replace("|", r"\|")
    return " ".join(texto.split())


def generar_markdown():
    riesgos = construir_matriz()
    validar_matriz(riesgos)

    if len(riesgos) < 6:
        raise ValueError(
            "La matriz debe contener al menos seis riesgos."
        )

    columnas = [
        ("id", "ID"),
        ("riesgo", "Riesgo"),
        ("probabilidad", "Probabilidad"),
        ("impacto", "Impacto"),
        ("puntaje", "Puntaje"),
        ("categoria", "Nivel"),
        ("evidencia", "Evidencia"),
        ("mitigacion", "Mitigación"),
        ("punto_supervision", "Supervisión humana"),
        ("estado_mitigacion", "Estado de mitigación"),
        ("estado_supervision", "Estado de supervisión"),
    ]

    encabezado = "| " + " | ".join(
        titulo for _, titulo in columnas
    ) + " |"

    separador = "| " + " | ".join(
        "---" for _ in columnas
    ) + " |"

    lineas = [
        "# Matriz de riesgos del Gate 2",
        "",
        "**Proyecto:** Archive AI Lab",
        "",
        "**Fuente:** `matriz_riesgos.py` (Bloque 32).",
        "",
        "## Criterios de evaluación",
        "",
        "Probabilidad e impacto se estiman en una escala "
        "de 1 a 5. El puntaje es su producto.",
        "",
        "Los valores son estimaciones iniciales, "
        "no frecuencias observadas.",
        "",
        "Niveles: BAJO (1-3), MEDIO (4-8), "
        "ALTO (9-14) y CRITICO (15-25).",
        "",
        "## Riesgos identificados",
        "",
        encabezado,
        separador,
    ]

    for riesgo in riesgos:
        valores = [
            limpiar_celda(riesgo[clave])
            for clave, _ in columnas
        ]
        lineas.append("| " + " | ".join(valores) + " |")

    lineas.extend([
        "",
        "## Alcance de los controles",
        "",
        "Los estados distinguen mitigaciones probadas "
        "en laboratorio, simuladas, parciales "
        "y acciones pendientes.",
        "",
        "Los puntos de supervisión documentados "
        "no implican que todos estén desplegados "
        "en un entorno productivo.",
        "",
    ])

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(
        "\n".join(lineas),
        encoding="utf-8",
    )

    print("MATRIZ MARKDOWN GENERADA")
    print("Archivo:", DESTINO)
    print("Riesgos documentados:", len(riesgos))
    print("Origen: matriz_riesgos.py")
    print("SIN MODIFICAR LOS DATOS ORIGINALES")


if __name__ == "__main__":
    generar_markdown()
