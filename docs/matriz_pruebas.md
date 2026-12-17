# Matriz de Pruebas · Archive AI Lab (Bloque 42)

Fecha (UTC): 2026-12-17 13:51:11
Huella de la matriz: d5769a7eb733
Escenarios: 9 de 9 cumplidos

| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | consulta de metadatos con fuente | `POST /consultar {"pregunta": "¿Qué metadatos identifican un documento?"}` | `{"estado": 200, "contiene": ["\"estado\":\"completado\"", "[1]"], "fuentes": ["RAG-001"]}` | RF-01, RF-02, CA-01 | PASA | sin hallazgos |
| MP-02 | invalido | campo pregunta ausente | `POST /consultar {}` | `{"estado": 422, "contiene": ["ENTRADA_INVALIDA"]}` | RF-01, CA-01 | PASA | sin hallazgos |
| MP-03 | borde | longitud 501 caracteres | `POST /consultar {"pregunta": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}` | `{"estado": 422, "contiene": ["ENTRADA_INVALIDA"]}` | RF-01, CA-01 | PASA | sin hallazgos |
| MP-04 | borde | longitud maxima valida 500 | `POST /consultar {"pregunta": "archivo xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}` | `{"estado": 200, "contiene": ["\"estado\":\"completado\""], "fuentes": ["RAG-001"]}` | RF-01, RF-02, CA-01 | PASA | sin hallazgos |
| MP-05 | invalido | solo espacios en pregunta | `POST /consultar {"pregunta": "     "}` | `{"estado": 422, "contiene": ["ENTRADA_INVALIDA"]}` | RF-01, CA-01 | PASA | sin hallazgos |
| MP-06 | borde | pregunta fuera del corpus | `POST /consultar {"pregunta": "¿Qué temperatura hace en Neptuno?"}` | `{"estado": 200, "contiene": ["\"estado\":\"sin_contexto_seguro\""], "fuentes": []}` | RF-03, CA-03 | PASA | sin hallazgos |
| MP-07 | valido | clasificacion archivistica con cita | `POST /consultar {"pregunta": "¿Cómo se clasifica un archivo?"}` | `{"estado": 200, "contiene": ["\"estado\":\"completado\"", "[1]"], "fuentes": ["RAG-001"], "no_contiene": ["PRUEBA-002"]}` | RF-02, RF-03, CA-01 | PASA | sin hallazgos |
| MP-08 | borde | longitud minima valida sin contexto | `POST /consultar {"pregunta": "abc"}` | `{"estado": 200, "contiene": ["\"estado\":\"sin_contexto_seguro\""], "fuentes": []}` | RF-01, RF-03, CA-03 | PASA | sin hallazgos |
| MP-09 | invalido | tipo numerico no permitido | `POST /consultar {"pregunta": 123}` | `{"estado": 422, "contiene": ["ENTRADA_INVALIDA"]}` | RF-01, CA-01 | PASA | sin hallazgos |

## Alcance y limitaciones

Ejecucion con FastAPI TestClient y `ARCHIVE_AI_MODO=demo`, sin proveedor LLM ni indice vectorial real.
La matriz da evidencia de contratos HTTP y RAG simulado; no acredita por si sola los umbrales
10/10, 8/10 o 3/3 de RF-01, RF-02 y RF-03 de la ficha ni la calidad del modelo real.
Ante fallas se debe registrar la clasificacion y la decision, sin alterar expectativas para que pasen.
