
@'
# Bloque 31: Observabilidad y seguridad del flujo RAG

## 1. Objetivo

Incorporar trazabilidad, logging estructurado, registro de
consumo y mitigacion de inyeccion indirecta de prompts
al ecosistema experimental Archive AI Lab.

## 2. Componentes implementados

- src/observabilidad_bloque31.py
  Registros JSON, trace_id, ContextVars y consumo de tokens.

- src/seguridad_prompts_bloque31.py
  Deteccion de patrones sospechosos y filtrado documental.

- src/laboratorio_seguridad_bloque31.py
  Demostracion integrada con datos simulados.

- src/integracion_rag_bloque31.py
  Adaptador para resultados ChromaDB, conservacion de citas
  y separacion de instrucciones mediante roles.

- src/flujo_auditable_bloque31.py
  Orquestacion con recuperador y generador inyectables,
  gestion de errores y auditoria persistente en JSONL.

## 3. Evidencia experimental

La demostracion del flujo auditable registro:

- 6 eventos correlacionados mediante un mismo trace_id.
- 3 documentos recuperados.
- 2 documentos conservados.
- 1 documento sospechoso descartado.
- 210 tokens simulados.
- 0 llamadas a APIs externas.

El archivo operacional utilizado fue:
resultados/auditoria_rag_bloque31.jsonl

Este archivo no debe publicarse automaticamente porque
futuros registros podrian contener metadatos sensibles.

## 4. Pruebas automatizadas

Pruebas nuevas del Bloque 31: 24.
Total de pruebas aprobadas en el repositorio: 213.

Comandos:

python -m pytest tests/test_observabilidad_seguridad_bloque31.py -v
python -m pytest tests/test_flujo_auditable_bloque31.py -v
python -m pytest -q

## 5. Controles de seguridad

- Inspeccion del contenido y de metadatos documentales.
- Descarte de documentos con patrones sospechosos.
- Registro del motivo del descarte.
- Separacion entre instrucciones y contexto recuperado.
- Ausencia de generacion cuando no queda contexto aceptado.
- Restauracion del contexto de trazabilidad ante excepciones.

## 6. Limitaciones

Las pruebas utilizaron datos y componentes simulados.

El detector basado en expresiones regulares puede producir
falsos positivos y falsos negativos. No garantiza proteccion
completa frente a prompt injection.

El flujo todavia no ha sido validado mediante consultas
reales al modelo generativo.

Antes de utilizarlo en produccion se requeriran controles
adicionales de acceso, retencion, concurrencia y proteccion
de registros operacionales.

## 7. Proximos pasos

- Evaluar integracion opcional con el flujo RAG real.
- Ampliar pruebas de seguridad.
- Definir versionado de prompts.
- Incorporar supervision humana.
- Elaborar una matriz de riesgos de IA generativa.

Estas ultimas actividades corresponden al Bloque 32
de la Unidad 2.7.
'@ | Set-Content `
  -Path "docs/observabilidad_seguridad_bloque31.md" `
  -Encoding utf8
