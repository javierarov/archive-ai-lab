
import os

from servicio_rag import (
    consultar,
    recuperar_demo,
    generar_demo,
    recuperar_real,
    generar_real,
)


def responder(pregunta: str) -> dict:
    """Ejecuta el RAG sin incluir lógica HTTP."""

    modo = os.getenv(
        "ARCHIVE_AI_MODO", "real"
    ).strip().lower()

    if modo == "demo":
        recuperar = recuperar_demo
        generar = generar_demo
    elif modo == "real":
        recuperar = recuperar_real
        generar = generar_real
    else:
        raise ValueError(
            "ARCHIVE_AI_MODO debe ser 'demo' o 'real'."
        )

    return consultar(
        pregunta=pregunta,
        recuperar=recuperar,
        generar=generar,
        k=3,
    )
