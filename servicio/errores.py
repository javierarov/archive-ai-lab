
"""Manejo uniforme de errores HTTP para Archive AI Lab."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


logger = logging.getLogger(__name__)


def registrar_manejadores(app: FastAPI) -> None:
    """Registra los manejadores de errores del servicio."""

    @app.exception_handler(RequestValidationError)
    async def error_validacion(
        request: Request,
        exc: RequestValidationError,
    ):
        return JSONResponse(
            status_code=422,
            content={
                "codigo": "ENTRADA_INVALIDA",
                "mensaje": "La solicitud contiene datos inválidos.",
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def error_http(
        request: Request,
        exc: StarletteHTTPException,
    ):
        mensajes = {
            404: (
                "NO_ENCONTRADO",
                "El recurso solicitado no existe.",
            ),
            405: (
                "METODO_NO_PERMITIDO",
                "El método HTTP no está permitido.",
            ),
        }

        codigo, mensaje = mensajes.get(
            exc.status_code,
            ("ERROR_HTTP", "No se pudo procesar la solicitud."),
        )

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "codigo": codigo,
                "mensaje": mensaje,
            },
            headers=exc.headers,
        )

    @app.exception_handler(Exception)
    async def error_interno(
        request: Request,
        exc: Exception,
    ):
        logger.exception(
            "Error interno no controlado en Archive AI Lab."
        )

        return JSONResponse(
            status_code=500,
            content={
                "codigo": "ERROR_INTERNO",
                "mensaje": "No se pudo completar la operación.",
            },
        )
