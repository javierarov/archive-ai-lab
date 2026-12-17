"""Bloque 45. Solo peticiones de ejemplo; las respuestas se obtienen ejecutando la API en memoria."""
EJEMPLOS = [
    dict(id="API-01", titulo="Salud del servicio", metodo="GET", ruta="/salud", esperado=200),
    dict(id="API-02", titulo="Consulta archivística con fuente (demo)", metodo="POST", ruta="/consultar", json={"pregunta": "¿Qué metadatos identifican un documento?"}, esperado=200),
    dict(id="API-03", titulo="Consulta fuera de alcance y abstención", metodo="POST", ruta="/consultar", json={"pregunta": "¿Qué temperatura hace en Neptuno?"}, esperado=200),
    dict(id="API-04", titulo="Falta el campo obligatorio", metodo="POST", ruta="/consultar", json={}, esperado=422),
    dict(id="API-05", titulo="Pregunta demasiado corta", metodo="POST", ruta="/consultar", json={"pregunta": "ab"}, esperado=422),
    dict(id="API-06", titulo="Pregunta supera 500 caracteres", metodo="POST", ruta="/consultar", json={"pregunta": "a" * 501}, esperado=422),
    dict(id="API-07", titulo="Ruta inexistente", metodo="GET", ruta="/ruta-inexistente", esperado=404),
    dict(id="API-08", titulo="Método no permitido", metodo="GET", ruta="/consultar", esperado=405),
]
