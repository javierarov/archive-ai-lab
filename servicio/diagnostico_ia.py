"""Clasificación segura de fallos Gemini, sin exponer claves, documentos o prompts."""
from __future__ import annotations

import os
import re
import random
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def clave_configurada() -> bool:
    clave = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
    return bool(clave) and clave.lower() not in {"tu_clave_aqui", "tu_clave_api", "changeme"}


def codigo_error(exc: Exception) -> int | None:
    """Obtiene el código HTTP sin exponer mensajes potencialmente sensibles."""
    codigo = getattr(exc, "status_code", None) or getattr(exc, "code", None)
    respuesta = getattr(exc, "response", None)
    if codigo is None and respuesta is not None:
        codigo = getattr(respuesta, "status_code", None)
    bruto = str(exc)
    if codigo is None:
        coincidencia = re.search(r"(?<!\\d)(400|401|403|404|408|429|500|502|503|504)(?!\\d)", bruto)
        if coincidencia:
            codigo = int(coincidencia.group(1))
    if codigo is None:
        etiquetas = {
            "RESOURCE_EXHAUSTED": 429, "PERMISSION_DENIED": 403,
            "NOT_FOUND": 404, "UNAVAILABLE": 503,
            "INVALID_ARGUMENT": 400, "UNAUTHENTICATED": 401,
            "DEADLINE_EXCEEDED": 504, "INTERNAL": 500,
        }
        codigo = next((valor for nombre, valor in etiquetas.items() if nombre in bruto.upper()), None)
    try:
        return int(codigo) if codigo is not None else None
    except (ValueError, TypeError):
        return None


def invocar_con_reintentos(
    operacion: Callable[[], T],
    *,
    reintentos: int = 2,
    dormir: Callable[[float], None] | None = None,
) -> T:
    """Reintenta solo fallos transitorios con límite y espera exponencial.

    No reintenta 400/401/403/404 (requieren intervención), ni 429
    (podría ser cuota diaria agotada). No registra prompts ni respuestas.
    """
    if not 0 <= reintentos <= 2:
        raise ValueError("Se permiten como máximo dos reintentos.")
    pausa = dormir if dormir is not None else time.sleep
    for intento in range(reintentos + 1):
        try:
            return operacion()
        except Exception as exc:
            if codigo_error(exc) not in {408, 500, 502, 503, 504} or intento >= reintentos:
                raise
            pausa((2 ** intento) + random.uniform(0, 0.3))
    raise AssertionError("No se alcanzó ninguna respuesta de Gemini.")


def clasificar_error(exc: Exception) -> str:
    """Comunica solo código y recomendación. Nunca muestra el error original."""
    codigo = codigo_error(exc)
    motivos = {
        400: "La solicitud fue rechazada. Revisa el modelo y la configuración.",
        401: "La autenticación falló. Revisa que GEMINI_API_KEY sea válida.",
        403: "La clave no tiene permiso para acceder al modelo o servicio.",
        404: "El modelo indicado no está disponible para esta clave o versión de API.",
        408: "La solicitud excedió el tiempo de espera.",
        429: "Se agotó la cuota o el límite de solicitudes de Gemini.",
        500: "El proveedor devolvió un error interno.",
        502: "El proveedor devolvió una respuesta de pasarela inválida.",
        503: "Gemini está temporalmente saturado o no disponible.",
        504: "El proveedor excedió el tiempo de espera.",
    }
    if codigo in motivos:
        return f"Gemini HTTP {codigo}: {motivos[codigo]}"
    return "No se pudo completar la llamada a Gemini. Revisa conectividad, modelo y estado del proveedor."


def probar_conexion() -> dict:
    """Petición mínima sin datos del usuario para comprobar acceso real."""
    if not clave_configurada():
        raise RuntimeError("Gemini no está configurado. Agrega GEMINI_API_KEY en .env.")
    modelo = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(model=modelo, temperature=0, max_retries=0)
        resultado = invocar_con_reintentos(lambda: llm.invoke("Responde solo OK."))
        if not str(resultado.content).strip():
            raise RuntimeError("Gemini devolvió una respuesta vacía.")
    except Exception as exc:
        raise RuntimeError(clasificar_error(exc)) from None
    return {"estado": "conectado", "modelo": modelo, "mensaje": "Gemini respondió correctamente a la prueba sin documentos."}
