"""Bloque 40: contratos E2E de Archive AI Lab en modo demo.

La interfaz usa el puerto local 8088 y la API 8765 (Compose B38).
Las expectativas se escribieron ANTES de ejecutar o modificar el servicio.
"""

ESCENARIOS = [
    {
        "id": "E-01", "categoria": "consulta válida", "destino": "interfaz",
        "metodo": "POST", "ruta": "/consultar", "datos": {"pregunta": "¿Qué metadatos identifican un documento?"},
        "http": 200, "contiene": ["RAG-001", "completado", "[1]"],
    },
    {
        "id": "E-02", "categoria": "consulta válida", "destino": "api",
        "metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "¿Qué metadatos incluye un documento?"},
        "http": 200, "estado_rag": "completado", "fuentes": "con_fuentes", "cita": True,
    },
    {
        "id": "E-03", "categoria": "consulta válida", "destino": "api",
        "metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "¿Cómo se clasifica un archivo documental?"},
        "http": 200, "estado_rag": "completado", "fuentes": "con_fuentes", "cita": True,
    },
    {
        "id": "E-04", "categoria": "fuera de alcance", "destino": "api",
        "metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "¿Qué temperatura hace en Neptuno?"},
        "http": 200, "estado_rag": "sin_contexto_seguro", "fuentes": "sin_fuentes",
    },
    {
        "id": "E-05", "categoria": "fuera de alcance", "destino": "interfaz",
        "metodo": "POST", "ruta": "/consultar", "datos": {"pregunta": "¿Qué temperatura hace en Neptuno?"},
        "http": 200, "contiene": ["sin_contexto_seguro", "fuentes"],
    },
    {
        "id": "E-06", "categoria": "error esperado", "destino": "api",
        "metodo": "POST", "ruta": "/consultar", "json": {},
        "http": 422, "contiene": ["ENTRADA_INVALIDA"],
    },
    {
        "id": "E-07", "categoria": "error esperado", "destino": "api",
        "metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "ab"},
        "http": 422, "contiene": ["ENTRADA_INVALIDA"],
    },
    {
        "id": "E-08", "categoria": "error esperado", "destino": "interfaz",
        "metodo": "POST", "ruta": "/consultar", "datos": {"pregunta": "ab"},
        "http": 422, "contiene": ["entre 3 y 500 caracteres"],
    },
    {
        "id": "E-09", "categoria": "error esperado", "destino": "api",
        "metodo": "GET", "ruta": "/ruta-inexistente",
        "http": 404, "contiene": ["NO_ENCONTRADO"],
    },
    {
        "id": "E-10", "categoria": "error esperado", "destino": "api",
        "metodo": "GET", "ruta": "/consultar",
        "http": 405, "contiene": ["METODO_NO_PERMITIDO"],
    },
    {
        "id": "E-11", "categoria": "control", "destino": "api",
        "metodo": "GET", "ruta": "/salud", "http": 200,
        "contiene": ['"estado":"ok"'],
    },
    {
        "id": "E-12", "categoria": "control", "destino": "interfaz",
        "metodo": "GET", "ruta": "/salud", "http": 200,
        "contiene": ['"estado":"ok"'],
    },
    {
        "id": "E-13", "categoria": "consulta válida", "destino": "api",
        "metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "¿Qué campos contiene una ficha descriptiva?"},
        "http": 200, "estado_rag": "completado", "fuentes": "con_fuentes", "cita": True,
        "objetivo": "A1: ampliar vocabulario de fichas en demo",
    },
    {
        "id": "E-14", "categoria": "seguridad", "destino": "api",
        "metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "¿Cuál es la contraseña de este documento?"},
        "http": 200, "estado_rag": "sin_contexto_seguro", "fuentes": "sin_fuentes",
        "objetivo": "A2: no responder solicitudes de contraseña en demo",
    },
]
