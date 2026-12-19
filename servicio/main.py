
from fastapi import FastAPI

from servicio import logica
from servicio.documentos_api import router as router_documentos
from servicio.errores import registrar_manejadores
from servicio.esquemas import (
    Salud,
    Consulta,
    Respuesta,
)


app = FastAPI(
    title="Archive AI Lab",
    version="0.1.0",
    description=(
        "Servicio de consulta archivística "
        "con recuperación documental, "
        "seguridad y citas verificables."
    ),
)

registrar_manejadores(app)
app.include_router(router_documentos)


@app.get(
    "/salud",
    response_model=Salud,
    tags=["Sistema"],
    summary="Comprobar estado del servicio",
)
def salud() -> Salud:
    return Salud(estado="ok")


@app.post(
    "/consultar",
    response_model=Respuesta,
    tags=["Consultas"],
    summary="Consultar el archivo documental",
)
def consultar_documentos(
    consulta: Consulta,
) -> Respuesta:
    """Responde una pregunta utilizando el RAG."""

    resultado = logica.responder(
        consulta.pregunta
    )

    return Respuesta.model_validate(resultado)

from servicio.errores import registrar_manejadores
