# Bloque 39 · Plan de pruebas parciales de Archive AI Lab

Las pruebas se ejecutan sin red, sin Docker y sin claves de Gemini. Cada componente se prueba aisladamente. **Detectado** comienza en `pendiente`; solo lo actualiza el ejecutor después de observar una prueba fallando ante un defecto introducido en una copia temporal.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| preparar_documentos | Document con metadatos | contexto y fuentes numeradas | documentos en memoria | tests/parciales/test_documentos_b39.py | ID documental sustituido por valor incorrecto | sí |
| detectar_inyeccion y filtrar_documentos | contenido documental | lista de seguros y descartados | documentos de prueba | tests/parciales/test_seguridad_b39.py | patrón de nuevo sistema desactivado | sí |
| construir_mensajes_seguro | pregunta y contexto | mensajes de sistema y usuario escapados | contexto XML de prueba | tests/parciales/test_prompt_b39.py | escape de contexto eliminado | sí |
| responder | pregunta y modo | selección del flujo RAG | monkeypatch de recuperación y generación | tests/parciales/test_enrutamiento_b39.py | modo demo deshabilitado | sí |
| Consulta y Respuesta | datos de solicitud | objetos validados | valores de prueba | tests/parciales/test_esquemas_b39.py | longitud mínima de consulta relajada | sí |
| consultar | pregunta y fuentes | respuesta con citas y auditoría | recuperación y generación simuladas | tests/parciales/test_consulta_b39.py | valor k=5 aceptado indebidamente | sí |

## Procedimiento reproducible

1. `python -m pytest tests/parciales/test_documentos_b39.py tests/parciales/test_seguridad_b39.py tests/parciales/test_prompt_b39.py tests/parciales/test_enrutamiento_b39.py tests/parciales/test_esquemas_b39.py tests/parciales/test_consulta_b39.py -q`
2. `python ejecutar_mutaciones_b39.py` introduce seis defectos sobre copias temporales, sin alterar el repositorio.
3. `python verificar_parciales.py` comprueba cinco criterios PAR-1 a PAR-5.
4. `python -m pytest -q` verifica regresiones del proyecto completo.

## Límites de la evidencia

- Una mutación detectada demuestra que una prueba falla ante ese cambio concreto; no demuestra que el componente carezca de otros defectos.
- Estas pruebas no validan la API real de Gemini ni el rendimiento de ChromaDB.
- El verificador PAR-5 cruza el registro; la evidencia efectiva es la salida de `ejecutar_mutaciones_b39.py`.
