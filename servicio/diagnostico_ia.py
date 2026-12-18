"""Clasificación segura de fallos Gemini, sin exponer claves, documentos o prompts."""
from __future__ import annotations

import os
import re


def clave_configurada() -> bool:
    clave = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
    return bool(clave) and clave.lower() not in {"tu_clave_aqui", "tu_clave_api", "changeme"}


def clasificar_error(exc: Exception) -> str:
    """Comunica solo código y recomendación. Nunca muestra el error original."""
    codigo = getattr(exc, "status_code", None) or getattr(exc, "code", None)
    respuesta = getattr(exc, "response", None)
    if codigo is None and respuesta is not None:
        codigo = getattr(respuesta, "status_code", None)
    # El texto bruto se analiza localmente, pero nunca sale en la respuesta HTTP.
    bruto = str(exc)
    if codigo is None:
        coincidencia = re.search(r"(?<!\d)(400|401|403|404|408|429|500|502|503|504)(?!\d)", bruto)
        if coincidencia:
            codigo = int(coincidencia.group(1))
    if codigo is None:
        etiquetas = {
            "RESOURCE_EXHAUSTED": 429, "PERMISSION_DENIED": 403,
            "NOT_FOUND": 404, "UNAVAILABLE": 503,
            "INVALID_ARGUMENT": 400, "UNAUTHENTICATED": 401,
        }
        codigo = next((valor for nombre, valor in etiquetas.items() if nombre in bruto.upper()), None)
    try:
        codigo = int(codigo)
    except (ValueError, TypeError):
        codigo = None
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
    modelo = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(model=modelo, temperature=0, max_retries=0)
        resultado = llm.invoke("Responde solo OK.")
        if not str(resultado.content).strip():
            raise RuntimeError("Gemini devolvió una respuesta vacía.")
    except Exception as exc:
        raise RuntimeError(clasificar_error(exc)) from None
    return {"estado": "conectado", "modelo": modelo, "mensaje": "Gemini respondió correctamente a la prueba sin documentos."}
