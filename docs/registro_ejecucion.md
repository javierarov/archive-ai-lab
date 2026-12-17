# Registro de ejecución completa · Archive AI Lab

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha | 2026-12-17 13:37:19 UTC |
| Commit del código | f7fc97bb0a16 (sin cambios) |
| Python | 3.14.7 |
| Arranque reproducible | `docker compose up -d --build --wait --wait-timeout 120` |
| Imágenes saludables | api: archive-ai-lab/api:b38 (healthy); interfaz: sha256:34a3a86e2303c97236a4a5c0e38c7c63d5a7754d0476ed5ad64ed795513376dd (healthy) |
| Modo de la API | demo |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | Contenedor FastAPI de interfaz y formulario HTTP. |
| API documental | real | Contenedor FastAPI `/consultar` y `/salud`. |
| Recuperación | simulado | `recuperar_demo`; documentos predefinidos, sin búsqueda ChromaDB. |
| Generación | simulado | `generar_demo`; respuesta y uso de tokens de ejemplo, sin Gemini. |
| Control de citas y contexto | real | Comprobación de referencias y filtrado de documentos. |
| Datos de prueba | simulado | Documentos y preguntas del laboratorio educativo. |

## Resultados

- Escenarios: 14 de 14 cumplidos.
- Repetibilidad: PASA; dos ejecuciones con resultados equivalentes (se excluye la latencia).
- Pruebas automáticas: 307 pasan, 0 fallan (código pytest 0).
- Ajustes: 2 iteraciones, 2 conservadas (ver `docs/bitacora_ajustes.md`).

| Escenario | Categoría | Destino | Resultado |
|---|---|---|---|
| E-01 | consulta válida | interfaz | pasa |
| E-02 | consulta válida | api | pasa |
| E-03 | consulta válida | api | pasa |
| E-04 | fuera de alcance | api | pasa |
| E-05 | fuera de alcance | interfaz | pasa |
| E-06 | error esperado | api | pasa |
| E-07 | error esperado | api | pasa |
| E-08 | error esperado | interfaz | pasa |
| E-09 | error esperado | api | pasa |
| E-10 | error esperado | api | pasa |
| E-11 | control | api | pasa |
| E-12 | control | interfaz | pasa |
| E-13 | consulta válida | api | pasa |
| E-14 | seguridad | api | pasa |

<!-- AUTO:FIN -->

## Qué se observó

La interfaz y la API respondieron a las consultas documentales y a los casos de error mediante rutas HTTP reales. Se midió el comportamiento del sistema completo con datos simulados, sin invocar Gemini.

## Qué no se probó

No se validó la recuperación semántica real del índice ChromaDB ni la calidad factual de respuestas de Gemini. Los documentos, las respuestas y los tokens del modo demo son simulados y no equivalen a resultados de un modelo real.

## Siguiente paso

Añadir y documentar casos de borde, de entradas inválidas y de inyección de instrucciones, manteniendo un registro verificable de riesgos y mitigaciones para el Gate 3.
