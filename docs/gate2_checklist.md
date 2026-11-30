
@'
# Gate 2 - Checklist de integracion y orquestacion

## Proyecto

Archive AI Lab
Especializacion en IA Avanzada para Roles Emergentes

## 1. Pipeline RAG

Estado: verificado en ejecucion real.

- Indice persistente ChromaDB.
- Diez vectores disponibles.
- Recuperacion semantica con embeddings Gemini.
- Filtrado documental previo a la generacion.
- Generacion de respuestas mediante Gemini.
- Control de citas numericas.

Evidencia:
docs/gate2_ensayo_real.md

## 2. Calidad de recuperacion y citacion

- Metricas desarrolladas en Bloque 27.
- Recuperacion de documentos reales del indice.
- Respuesta final con referencias verificables.
- Caso sin contexto seguro controlado.

Limitacion:
La comprobacion automatica de referencias
no sustituye una evaluacion humana de
correspondencia semantica.

## 3. Costos y latencia

Ensayo real documentado:

- Latencia: 2374.86 ms
- Tokens entrada: 297
- Tokens salida: 48
- Tokens totales: 345
- Costo estimado de generacion: USD 0.0002091

No incluye el costo de embeddings.
El costo no representa una factura real.

## 4. Personalizacion

Bloque 30:
Comparacion de estrategias de prompting y
personalizacion utilizando un modelo local.

Decision:
Priorizar optimizacion de prompting antes
de considerar fine-tuning o PEFT.

Evidencia:
Documentacion y benchmarks del Bloque 30.

## 5. Observabilidad

- Logs estructurados en JSON.
- Identificador trace_id por consulta.
- Registro de documentos recuperados.
- Registro de documentos descartados.
- Consumo de tokens.
- Latencia.
- Manejo de errores sin registrar su mensaje.

## 6. Seguridad

- Filtrado de patrones sospechosos.
- Separacion de instrucciones y contexto.
- Respuesta de abstencion si no hay
  contexto seguro.
- Pruebas de ausencia de contenido
  sensible en los registros propios.

Limitacion:
Los filtros de patrones no garantizan
deteccion completa de prompt injection.

## 7. Supervision humana

- Pausa mediante LangGraph interrupt().
- Reanudacion mediante Command(resume).
- Caminos de aprobacion y rechazo.
- Pruebas con contadores de invocaciones.
- Solicitudes aisladas por thread_id.

Limitaciones:
- Checkpoint en memoria.
- Sin autenticacion de aprobadores.
- El servicio RAG directo puede invocarse
  sin pasar por el flujo supervisado.
- No representa un mecanismo de
  autorizacion listo para produccion.

## 8. Matriz de riesgos

Bloque 32:
- Siete riesgos documentados.
- Tres criticos.
- Tres altos.
- Uno medio.
- Mitigaciones y puntos de supervision.

## 9. Pruebas automatizadas

Resultado de la bateria completa:

267 pruebas aprobadas.
0 pruebas fallidas.
17 advertencias de dependencias.

Incluye pruebas del Gate 2 y de la
integracion con supervision humana.

## 10. Pendientes para una version productiva

- Persistencia de aprobaciones.
- Autenticacion y autorizacion.
- Proteccion de todos los puntos de entrada.
- Politica de retencion de auditorias.
- Evaluacion semantica de las citas.
- Mayor cobertura de pruebas de seguridad.
- Validacion continua de dependencias.

## Conclusion

El proyecto integra componentes RAG reales
con controles de observabilidad, seguridad
y supervision humana en un entorno educativo.

La aprobacion formal corresponde a la
evaluacion de Skillnest.
'@ | Set-Content -Path docs/gate2_checklist.md -Encoding UTF8

