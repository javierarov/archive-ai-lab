
"""Bloque 36: tabla de casos HTTP de Archive AI Lab."""


CASOS = [
    {
        "id": "V-01",
        "descripcion": "Consulta documental válida",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {
            "pregunta": "¿Qué metadatos identifican un documento?"
        },
        "estado": 200,
        "contiene": "RAG-001",
    },
    {
        "id": "V-02",
        "descripcion": "Segunda consulta documental válida",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {
            "pregunta": "¿Qué información describe un archivo?"
        },
        "estado": 200,
        "contiene": "completado",
    },
    {
        "id": "V-03",
        "descripcion": "Comprobación de salud",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": '"estado":"ok"',
    },

    {
        "id": "V-04",
        "descripcion": "Consulta fuera del corpus sin resultados",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {
            "pregunta": "¿Qué temperatura hace en Neptuno?"
        },
        "estado": 200,
        "contiene": '"estado":"sin_contexto_seguro"',
    },

    {
        "id": "I-01",
        "descripcion": "Falta el campo obligatorio",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {},
        "estado": 422,
        "contiene": "ENTRADA_INVALIDA",
    },
    {
        "id": "I-02",
        "descripcion": "Pregunta vacía",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {"pregunta": ""},
        "estado": 422,
        "contiene": "ENTRADA_INVALIDA",
    },
    {
        "id": "I-03",
        "descripcion": "Pregunta solo con espacios",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {"pregunta": "   "},
        "estado": 422,
        "contiene": "ENTRADA_INVALIDA",
    },
    {
        "id": "I-04",
        "descripcion": "Pregunta demasiado corta",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {"pregunta": "ab"},
        "estado": 422,
        "contiene": "ENTRADA_INVALIDA",
    },
    {
        "id": "I-05",
        "descripcion": "Pregunta demasiado larga",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {"pregunta": "x" * 501},
        "estado": 422,
        "contiene": "ENTRADA_INVALIDA",
    },
    {
        "id": "I-06",
        "descripcion": "Tipo incorrecto",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {"pregunta": 123},
        "estado": 422,
        "contiene": "ENTRADA_INVALIDA",
    },
    {
        "id": "I-07",
        "descripcion": "JSON mal formado",
        "metodo": "POST",
        "ruta": "/consultar",
        "contenido": '{"pregunta": "sin cerrar"',
        "estado": 422,
        "contiene": "ENTRADA_INVALIDA",
    },
    {
        "id": "I-08",
        "descripcion": "Ruta inexistente",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "estado": 404,
        "contiene": "NO_ENCONTRADO",
    },
    {
        "id": "I-09",
        "descripcion": "Método HTTP no permitido",
        "metodo": "GET",
        "ruta": "/consultar",
        "estado": 405,
        "contiene": "METODO_NO_PERMITIDO",
    },
]


def ejecutar_caso(cliente, caso):
    """Ejecuta un caso usando TestClient o httpx.Client."""

    opciones = {}

    if "contenido" in caso:
        opciones["content"] = caso["contenido"]
        opciones["headers"] = {
            "Content-Type": "application/json"
        }
    elif "json" in caso:
        opciones["json"] = caso["json"]

    respuesta = cliente.request(
        caso["metodo"],
        caso["ruta"],
        **opciones,
    )

    estado = respuesta.status_code
    cuerpo = respuesta.text

    correcto = (
        estado == caso["estado"]
        and caso["contiene"] in cuerpo
    )

    return correcto, estado, cuerpo
