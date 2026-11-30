# Gate 2 - Evidencia de consulta RAG real

## Proyecto
Archive AI Lab

## Fecha
30 de noviembre de 2026

## Entorno
- Modo: real
- Modelo generativo: gemini-3.5-flash-lite
- Indice: ChromaDB persistente, Bloque 24
- Vectores disponibles: 10
- Recuperacion: k=3

## Resultado

- Estado: completado
- Trace ID: trace-82aa854b83b3
- Documentos recuperados: 3
- Documentos conservados: 3
- Documentos descartados: 0
- Latencia total: 2374.86 ms

## Tokens reportados

- Entrada: 297
- Salida: 48
- Total: 345

## Costo estimado de generacion

- Tarifa de referencia de entrada: USD 0.30 / 1M tokens
- Tarifa de referencia de salida: USD 2.50 / 1M tokens
- Costo calculado: USD 0.0002091

La estimacion no equivale al importe facturado.
No incluye el embedding de la consulta.

Referencia tarifaria:
https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-3-5-Flash-Lite-Model-Card.pdf

## Respuesta documental

La respuesta identifico cuatro metadatos:
titulo, fecha, productor y alcance del contenido.

Todas las afirmaciones incluyeron la cita [1].

Fuente asociada:
- ID: RAG-001
- Titulo: Descripcion archivistica

## Validacion automatizada

- Pruebas especificas Gate 2: 12 aprobadas
- Pruebas totales: 263 aprobadas
- Pruebas fallidas: 0
- Advertencias: 17

## Observabilidad

La consulta produjo eventos correlacionados con
el mismo trace_id.

No se incorporo el contenido completo de la
consulta ni de los documentos a los logs propios.

## Limitaciones

- La validacion automatica confirma existencia
  y correspondencia numerica de las citas.
- No comprueba exhaustivamente el respaldo
  semantico de cada afirmacion.
- Falta integrar una accion real del servicio
  con el mecanismo de supervision humana.
- Falta completar el checklist de despliegue
  y la documentacion de reproducibilidad.

## Ensayo adicional: consulta real supervisada

Fecha: 30 de noviembre de 2026

Comando:
python gate2_supervision_servicio.py --modo real

### Supervision humana

- El grafo se detuvo antes de ejecutar el RAG.
- Decision introducida: aprobar (s).
- Estado final del grafo: ejecutado.
- Grafo finalizado: True.

### Ejecucion real

- Trace ID: trace-bd0ac0cf2686
- Estado del servicio: completado.
- Documentos recuperados: 3.
- Documentos conservados: 3.
- Documentos descartados: 0.
- Latencia total: 3425.04 ms.

### Consumo reportado

- Tokens de entrada: 297.
- Tokens de salida: 42.
- Tokens totales: 339.

### Respuesta y citas

La respuesta identifico titulo, fecha,
productor y alcance del contenido.

Todas las afirmaciones utilizaron la cita [1].

Fuente:
RAG-001 | Descripcion archivistica.

### Validacion complementaria

- 267 pruebas automatizadas aprobadas.
- Pruebas de pausa, rechazo y aprobacion.
- Verificacion mediante contadores de que
  el rechazo no ejecuta el recuperador
  ni el generador.

### Alcance

La supervision funciona a traves de
gate2_supervision_servicio.py.

Las aprobaciones no son persistentes
y el servicio directo no exige autorizacion.
