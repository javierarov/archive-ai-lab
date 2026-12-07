
from pydantic import BaseModel, Field


class Salud(BaseModel):
    estado: str = Field(
        description="Estado de disponibilidad del servicio.",
        examples=["ok"],
    )


class Consulta(BaseModel):
    pregunta: str = Field(
        description="Pregunta sobre el corpus documental.",
        examples=[
            "¿Qué metadatos permiten identificar un documento?"
        ],
    )


class Fuente(BaseModel):
    numero: int = Field(
        description="Número de cita dentro de la respuesta.",
        examples=[1],
    )
    id: str = Field(
        description="Identificador del fragmento documental.",
        examples=["RAG-001"],
    )
    titulo: str = Field(
        description="Título de la fuente documental.",
        examples=["Descripcion archivistica"],
    )


class Respuesta(BaseModel):
    estado: str = Field(
        description="Estado de ejecución de la consulta.",
        examples=["completado"],
    )
    respuesta: str = Field(
        description="Respuesta documental o mensaje de abstención.",
    )
    fuentes: list[Fuente] = Field(
        description="Listado de fuentes citadas por el RAG.",
    )
