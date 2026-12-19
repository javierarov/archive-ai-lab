"""Entrada ligera de Archive AI Lab para Windows sin Docker.

Conserva los endpoints documentales reales de Inicio/Explorar (PDF, OCR,
Qwen local, Gemini) y expone una demostración clásica estática aislada.
No importa el índice ChromaDB ni inicializa proveedores remotos al arrancar.
"""
from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI

# Las claves siguen siendo locales, excluidas de Git; nunca se imprimen.
load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)

from servicio.documentos_api import router as documentos_router  # noqa: E402
from servicio.errores import registrar_manejadores  # noqa: E402
from servicio.esquemas import Consulta, Respuesta  # noqa: E402

app = FastAPI(
    title="Archive AI Lab · Windows local",
    version="0.1.0",
    description="API documental local sin Docker, con Qwen y Gemini opcionales.",
)
registrar_manejadores(app)
app.include_router(documentos_router)


@app.get("/salud")
def salud() -> dict:
    return {"estado": "ok"}


@app.post("/consultar", response_model=Respuesta)
def consulta_clasica(consulta: Consulta) -> dict:
    """Muestra el corpus SIMULADO del Gate 3 en la pestaña clásica.

    El flujo real para PDF cargados es /documentos/preguntar. No se afirma
    que esta demostración estática sea un RAG sobre archivos del usuario.
    """
    pregunta = consulta.pregunta.casefold()
    if "contraseña" in pregunta:
        return {
            "estado": "sin_contexto_seguro",
            "respuesta": "No tengo información documental segura suficiente para responder.",
            "fuentes": [],
        }
    metadatos = any(x in pregunta for x in ("metadato", "ficha", "descript", "identific", "catalog"))
    clasificacion = any(x in pregunta for x in ("clasific", "organiza", "archivo", "document"))
    if not metadatos and not clasificacion:
        return {
            "estado": "sin_contexto_seguro",
            "respuesta": "No tengo información documental segura suficiente para responder.",
            "fuentes": [],
        }
    if metadatos:
        return {
            "estado": "completado",
            "respuesta": "Los metadatos descriptivos incluyen título, fecha y productor [1].",
            "fuentes": [{"numero": 1, "id": "RAG-001", "titulo": "Descripción archivística (demo)"}],
        }
    return {
        "estado": "completado",
        "respuesta": "La clasificación documental organiza los registros según sus funciones [1].",
        "fuentes": [{"numero": 1, "id": "RAG-004", "titulo": "Clasificación documental (demo)"}],
    }
