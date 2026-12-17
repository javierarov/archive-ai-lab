# Matriz de riesgos del Gate 2

**Proyecto:** Archive AI Lab

**Fuente:** `matriz_riesgos.py` (Bloque 32).

## Criterios de evaluaci├│n

Probabilidad e impacto se estiman en una escala de 1 a 5. El puntaje es su producto.

Los valores son estimaciones iniciales, no frecuencias observadas.

Niveles: BAJO (1-3), MEDIO (4-8), ALTO (9-14) y CRITICO (15-25).

## Riesgos identificados

| ID | Riesgo | Probabilidad | Impacto | Puntaje | Nivel | Evidencia | Mitigaci├│n | Supervisi├│n humana | Estado de mitigaci├│n | Estado de supervisi├│n |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R01 | Inyeccion indirecta de prompt mediante un documento recuperado. | 4 | 4 | 16 | CRITICO | Bloque 31: se construyeron y detectaron ejemplos de instrucciones inyectadas en documentos y metadatos. | Bloque 31: filtrado de patrones en src/seguridad_prompts_bloque31.py y separacion de roles en src/integracion_rag_bloque31.py. | Revision humana del documento marcado antes de autorizar su uso como contexto documental. | probada_en_laboratorio | pendiente |
| R03 | Clasificacion incorrecta de tipologias documentales. | 4 | 4 | 16 | CRITICO | Bloque 30: el modelo local obtuvo 65 por ciento de accuracy y no identifico ninguna de las cuatro actas de la muestra evaluada. | Bloque 30: benchmark, matrices de confusion y metricas individuales por tipologia. No se ha autorizado catalogacion automatica. | Validacion archivistica humana de la tipologia antes de aceptar una descripcion para catalogacion. | parcial | pendiente |
| R02 | Exposicion de consultas o informacion sensible en registros. | 3 | 5 | 15 | CRITICO | Bloques 23 y 28: los registros anteriores pueden conservar entradas y contenido textual. | Bloque 31: lista de campos permitidos, longitud y huella en src/observabilidad_bloque31.py. La migracion de registros antiguos sigue pendiente. | Revision humana de los campos registrados y su politica de retencion antes de habilitar auditoria con datos institucionales. | parcial | pendiente |
| R04 | Activacion de un prompt modificado sin aprobacion humana. | 3 | 4 | 12 | ALTO | Bloque 32: se registraron dos versiones distintas y se verifico un flujo de aprobacion y rechazo. | Bloque 32: registro_prompts.py y grafo_supervision.py con interrupt y Command(resume). | Nodo supervisar de grafo_supervision.py antes de autorizar la version propuesta. | probada_en_simulacion | simulado |
| R05 | Descarte de documentos archivisticos legitimos por un falso positivo. | 3 | 3 | 9 | ALTO | Bloque 31: el filtro utiliza expresiones regulares; un documento puede citar instrucciones sospechosas sin intentar ejecutarlas. | Bloque 31: registro de documentos descartados y motivos mediante src/seguridad_prompts_bloque31.py. | Revision documental humana de los casos marcados antes de descartar definitivamente el material de una coleccion. | parcial | pendiente |
| R06 | Dataset de entrenamiento poco representativo del archivo real. | 3 | 3 | 9 | ALTO | Bloque 29: corpus balanceado de 50 ejemplos sinteticos. No representa necesariamente documentacion institucional real. | Bloque 29: validaciones de clases, balance y contaminacion mediante src/validar_dataset_bloque29.py. | Revision archivistica de una muestra etiquetada antes de aprobar cualquier entrenamiento. | parcial | pendiente |
| R07 | Incompatibilidad o deprecacion del modelo de embeddings. | 2 | 4 | 8 | MEDIO | Bloque 28: el RAG depende de un modelo de embeddings y de servicios externos. | Bloque 28: identificacion de modelos y pruebas de configuracion en tests/test_registro_rag_bloque28.py. Falta una politica de migracion. | Revision tecnica antes de cambiar el modelo o reconstruir el indice. | parcial | pendiente |

## Alcance de los controles

Los estados distinguen mitigaciones probadas en laboratorio, simuladas, parciales y acciones pendientes.

Los puntos de supervisi├│n documentados no implican que todos est├®n desplegados en un entorno productivo.
