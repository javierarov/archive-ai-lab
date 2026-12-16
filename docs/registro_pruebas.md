# Registro de pruebas de Archive AI Lab

**Fecha:** 2026-12-07 16:16:39 -0300
**Servicio probado:** `http://127.0.0.1:8765`
**Cliente:** httpx2
**Modo:** demostración, sin llamadas reales a Gemini
**Resultado:** 13 de 13 casos aprobados

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | Consulta documental válida | `POST /consultar {"pregunta": "¿Qué metadatos identifican un documento?"}` | 200 | 200 | PASA |
| V-02 | Segunda consulta documental válida | `POST /consultar {"pregunta": "¿Qué información describe un archivo?"}` | 200 | 200 | PASA |
| V-03 | Comprobación de salud | `GET /salud` | 200 | 200 | PASA |
| V-04 | Consulta fuera del corpus sin resultados | `POST /consultar {"pregunta": "¿Qué temperatura hace en Neptuno?"}` | 200 | 200 | PASA |
| I-01 | Falta el campo obligatorio | `POST /consultar {}` | 422 | 422 | PASA |
| I-02 | Pregunta vacía | `POST /consultar {"pregunta": ""}` | 422 | 422 | PASA |
| I-03 | Pregunta solo con espacios | `POST /consultar {"pregunta": "   "}` | 422 | 422 | PASA |
| I-04 | Pregunta demasiado corta | `POST /consultar {"pregunta": "ab"}` | 422 | 422 | PASA |
| I-05 | Pregunta demasiado larga | `POST /consultar {"pregunta": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx...` | 422 | 422 | PASA |
| I-06 | Tipo incorrecto | `POST /consultar {"pregunta": 123}` | 422 | 422 | PASA |
| I-07 | JSON mal formado | `POST /consultar {"pregunta": "sin cerrar"` | 422 | 422 | PASA |
| I-08 | Ruta inexistente | `GET /ruta-inexistente` | 404 | 404 | PASA |
| I-09 | Método HTTP no permitido | `GET /consultar` | 405 | 405 | PASA |

## Alcance

Se ejecutaron solicitudes HTTP reales contra el servicio FastAPI local utilizando una tabla compartida con la suite interna de pytest.
La ejecución utiliza adaptadores simulados del RAG y no constituye una evaluación de calidad semántica del modelo Gemini.
