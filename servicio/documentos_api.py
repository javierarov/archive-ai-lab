"""Endpoints aislados del MVP Preguntale a tus documentos.

La API histórica /consultar no se modifica. Los documentos se mantienen
solo en memoria, por sesión, y no deben contener información sensible.
"""
from __future__ import annotations

import os

from urllib.parse import unquote
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

from servicio import documentos_mvp as motor
from servicio.diagnostico_ia import clave_configurada
from servicio.gemini_documental import prueba_documental, diagnosticar_configuracion_y_red
from servicio.documentos_visuales import pdf_ejemplo, VISUALES
from servicio.ollama_local import modelos_disponibles

router = APIRouter(prefix="/documentos", tags=["Pregúntale a tus documentos"])


class Ejemplo(BaseModel):
    sesion: str
    ejemplo: str


class Pregunta(BaseModel):
    sesion: str
    pregunta: str
    usar_gemini: bool = False
    documento: str | None = None
    proveedor: str | None = None


def error_mvp(exc: Exception):
    codigo = 409 if isinstance(exc, RuntimeError) else 400
    return JSONResponse(status_code=codigo, content={"error": str(exc)})


@router.get("/configuracion")
def configuracion():
    """Solo comunica disponibilidad; nunca devuelve claves."""
    return {"gemini_disponible": clave_configurada(), "ocr_local": True}


@router.get("/diagnostico-gemini")
def diagnostico_gemini():
    """No envía documentos y no divulga ninguna credencial."""
    return diagnosticar_configuracion_y_red()


@router.get("/modelo-local")
def modelo_local():
    """Consulta Ollama en el ordenador del usuario, sin documentos."""
    return modelos_disponibles()


@router.post("/probar-ia")
def probar_ia():
    """Prueba consulta Gemini con citas usando datos SINTÉTICOS, no PDFs subidos."""
    try:
        return prueba_documental()
    except RuntimeError as exc:
        return error_mvp(exc)


@router.get("/lista")
def lista(sesion: str):
    try:
        return {"documentos": motor.listar(sesion)}
    except ValueError as exc:
        return error_mvp(exc)


@router.post("/ejemplo")
def ejemplo(datos: Ejemplo):
    try:
        resultado = motor.cargar_ejemplo(datos.sesion, datos.ejemplo)
        return {"documento": resultado, "documentos": motor.listar(datos.sesion)}
    except ValueError as exc:
        return error_mvp(exc)


@router.get("/archivo-pdf")
def archivo_pdf(sesion: str, nombre: str):
    """Obtiene el PDF de la sesión en memoria. Sin persistir archivos."""
    try:
        contenido = motor.obtener_pdf(sesion, nombre)
        return Response(content=contenido, media_type="application/pdf", headers={
            "Content-Disposition": 'inline; filename="documento.pdf"',
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
        })
    except ValueError as exc:
        return error_mvp(exc)


@router.post("/archivo")
async def archivo(request: Request):
    try:
        sesion = request.query_params.get("sesion", "")
        nombre = unquote(request.query_params.get("nombre", ""))
        if request.headers.get("content-length") and int(request.headers["content-length"]) > motor.MAX_ARCHIVO:
            raise ValueError("El archivo excede el límite de 10 MB.")
        datos = await request.body()
        resultado = motor.cargar_archivo(sesion, nombre, datos)
        return {"documento": resultado, "documentos": motor.listar(sesion)}
    except (ValueError, RuntimeError) as exc:
        return error_mvp(exc)


@router.post("/preguntar")
def preguntar(datos: Pregunta):
    try:
        return motor.preguntar(datos.sesion, datos.pregunta, datos.usar_gemini, documento=datos.documento, proveedor=datos.proveedor)
    except (ValueError, RuntimeError) as exc:
        return error_mvp(exc)


@router.get("/ejemplo-pdf/{tipo}")
def descargar_pdf(tipo: str):
    """Entrega un PDF con texto seleccionable construido desde el mismo corpus."""
    if tipo not in VISUALES:
        return JSONResponse(status_code=404, content={"error": "Documento de ejemplo inexistente."})
    return Response(
        content=pdf_ejemplo(tipo),
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{tipo}.pdf"', "Cache-Control": "no-store"},
    )


class Limpiar(BaseModel):
    sesion: str


@router.post("/limpiar")
def limpiar_documentos(datos: Limpiar):
    try:
        motor.limpiar(datos.sesion)
        return {"documentos": []}
    except ValueError as exc:
        return error_mvp(exc)
