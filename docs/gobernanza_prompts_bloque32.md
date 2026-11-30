
@'
# Bloque 32: Gobernanza de prompts y gestion de riesgos

## Proyecto
Archive AI Lab

## Objetivo
Implementar mecanismos basicos de gobernanza para
un sistema de inteligencia artificial aplicado a
la gestion documental y archivistica.

## 1. Registro y versionado de prompts

Archivo: registro_prompts.py

Se implemento un registro de versiones que permite:

- Registrar instrucciones y sus metadatos.
- Generar huellas SHA-256 abreviadas.
- Consultar la ultima version registrada.
- Comparar textos utilizando difflib.
- Extraer prompts reales desde archivos Python
  mediante analisis estatico con ast.

Versiones evaluadas:

- v1: a7f4293561b9
  Prompt original del RAG del Bloque 28.

- v2: c8cdae9d0c04
  Instrucciones de sistema del Bloque 31.

Las versiones corresponden a etapas distintas de
la arquitectura RAG, por lo que la comparacion
no constituye una evaluacion de rendimiento.

Limitacion: el registro se mantiene en memoria
durante la ejecucion y no es todavia persistente.

## 2. Supervision humana

Archivo: grafo_supervision.py

Se implemento un flujo con LangGraph que incluye:

1. Propuesta de una nueva version.
2. Interrupcion para supervision.
3. Recepcion de una decision.
4. Aplicacion del resultado simulado.

Tecnologias utilizadas:

- StateGraph
- interrupt()
- Command(resume=...)
- InMemorySaver
- thread_id

Resultados verificados:

- Aprobacion: aprobado_en_simulacion.
- Rechazo: rechazado_en_simulacion.
- Ambos caminos finalizaron correctamente.
- Las solicitudes conservaron estados separados.

Limitaciones:

- La decision humana se simula mediante codigo.
- No existe una interfaz de aprobacion real.
- El checkpoint no es persistente.
- No existe un despliegue real protegido por
  este flujo.

## 3. Matriz de riesgos

Archivo: matriz_riesgos.py

Se identificaron siete riesgos del proyecto:

- R01: Inyeccion indirecta de prompts.
- R02: Exposicion de datos en logs.
- R03: Clasificacion documental incorrecta.
- R04: Activacion de prompts sin autorizacion.
- R05: Falsos positivos de seguridad.
- R06: Dataset poco representativo.
- R07: Incompatibilidad de embeddings.

Evaluacion:

- Riesgos criticos: 3.
- Riesgos altos: 3.
- Riesgos medios: 1.

Escala:

- BAJO: 1-3.
- MEDIO: 4-8.
- ALTO: 9-14.
- CRITICO: 15-25.

Los valores de probabilidad e impacto son
estimaciones iniciales y no frecuencias medidas.

Todos los riesgos altos y criticos tienen un
punto de supervision documentado.

Se distingue entre controles probados en
laboratorio, simulaciones y medidas pendientes.

El programa genera un reporte JSON local en:

resultados/matriz_riesgos_bloque32.json

## 4. Validacion automatizada

Archivo: tests/test_gobernanza_bloque32.py

Comandos ejecutados:

python -m pytest tests/test_gobernanza_bloque32.py -v
python -m pytest -q

Resultados:

- Bloque 32: 38 pruebas aprobadas.
- Repositorio completo: 251 pruebas aprobadas.
- Pruebas fallidas: 0.
- Advertencias totales: 17.

Las advertencias observadas corresponden
principalmente a dependencias obsoletas.

## 5. Integracion con bloques anteriores

Bloque 28:
Sistema de consulta archivistica RAG.

Bloque 29:
Construccion y validacion de datos documentales.

Bloque 30:
Evaluacion de modelos locales y prompting.

Bloque 31:
Trazabilidad, filtrado de documentos y seguridad.

Bloque 32:
Versionado, supervision humana y evaluacion
estructurada de riesgos.

## 6. Limitaciones y mejoras futuras

- Persistir el historial de versiones de prompts.
- Registrar identidad y fecha del aprobador.
- Incorporar autenticacion y autorizacion.
- Vincular aprobaciones con despliegues reales.
- Implementar revisiones humanas documentadas.
- Calibrar riesgos con evidencia empirica.
- Revisar retencion y privacidad de los logs.
- Ampliar pruebas de seguridad y regresion.
- Sustituir dependencias obsoletas cuando
  exista una ruta de migracion validada.

## Conclusion

El Bloque 32 demuestra una implementacion
educativa y verificable de tres componentes
fundamentales para la gobernanza de sistemas
de IA: versionado de instrucciones, supervision
humana y gestion de riesgos.

No constituye todavia un sistema de
gobernanza listo para produccion.
'@ | Set-Content -Path docs/gobernanza_prompts_bloque32.md -Encoding UTF8
