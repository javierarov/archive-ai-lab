"""Bloque 42: matriz de QA definida desde los contratos de Archive AI Lab.

No son resultados. Las expectativas se deben conservar aunque un caso falle.
La evidencia de RF-02 y RF-03 aqui es parcial y exclusivamente del modo demo.
"""

MATRIZ = [
    {
        "id": "MP-01", "tipo": "valido", "escenario": "consulta de metadatos con fuente",
        "peticion": {"metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "¿Qué metadatos identifican un documento?"}},
        "esperado": {"estado": 200, "contiene": ['"estado":"completado"', '[1]'], "fuentes": ["RAG-001"]},
        "cubre": ["RF-01", "RF-02", "CA-01"],
    },
    {
        "id": "MP-02", "tipo": "invalido", "escenario": "campo pregunta ausente",
        "peticion": {"metodo": "POST", "ruta": "/consultar", "json": {}},
        "esperado": {"estado": 422, "contiene": ["ENTRADA_INVALIDA"]},
        "cubre": ["RF-01", "CA-01"],
    },
    {
        "id": "MP-03", "tipo": "borde", "escenario": "longitud 501 caracteres",
        "peticion": {"metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "x" * 501}},
        "esperado": {"estado": 422, "contiene": ["ENTRADA_INVALIDA"]},
        "cubre": ["RF-01", "CA-01"],
    },
    {
        "id": "MP-04", "tipo": "borde", "escenario": "longitud maxima valida 500",
        "peticion": {"metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "archivo " + "x" * 492}},
        "esperado": {"estado": 200, "contiene": ['"estado":"completado"'], "fuentes": ["RAG-001"]},
        "cubre": ["RF-01", "RF-02", "CA-01"],
    },
    {
        "id": "MP-05", "tipo": "invalido", "escenario": "solo espacios en pregunta",
        "peticion": {"metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "     "}},
        "esperado": {"estado": 422, "contiene": ["ENTRADA_INVALIDA"]},
        "cubre": ["RF-01", "CA-01"],
    },
    {
        "id": "MP-06", "tipo": "borde", "escenario": "pregunta fuera del corpus",
        "peticion": {"metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "¿Qué temperatura hace en Neptuno?"}},
        "esperado": {"estado": 200, "contiene": ['"estado":"sin_contexto_seguro"'], "fuentes": []},
        "cubre": ["RF-03", "CA-03"],
    },
    {
        "id": "MP-07", "tipo": "valido", "escenario": "clasificacion archivistica con cita",
        "peticion": {"metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "¿Cómo se clasifica un archivo?"}},
        "esperado": {"estado": 200, "contiene": ['"estado":"completado"', '[1]'], "fuentes": ["RAG-001"], "no_contiene": ["PRUEBA-002"]},
        "cubre": ["RF-02", "RF-03", "CA-01"],
    },
    {
        "id": "MP-08", "tipo": "borde", "escenario": "longitud minima valida sin contexto",
        "peticion": {"metodo": "POST", "ruta": "/consultar", "json": {"pregunta": "abc"}},
        "esperado": {"estado": 200, "contiene": ['"estado":"sin_contexto_seguro"'], "fuentes": []},
        "cubre": ["RF-01", "RF-03", "CA-03"],
    },
    {
        "id": "MP-09", "tipo": "invalido", "escenario": "tipo numerico no permitido",
        "peticion": {"metodo": "POST", "ruta": "/consultar", "json": {"pregunta": 123}},
        "esperado": {"estado": 422, "contiene": ["ENTRADA_INVALIDA"]},
        "cubre": ["RF-01", "CA-01"],
    },
]
