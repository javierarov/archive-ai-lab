# Matriz de riesgos · Archive AI Lab · Bloque 43

Fecha: 2026-12-17
Huella de la matriz: 6f5a3939d00f
Riesgos: 9

Los valores representan estimaciones, no frecuencias medidas. Se preserva la matriz del Bloque 32 por separado.

| ID | Riesgo | Inherente | Mitigación | Evidencia | Estado | Residual | Límites y seguimiento |
|---|---|---|---|---|---|---|---|
| R-01 | Inyección indirecta mediante contenido documental y metadatos | 16 CRITICO | Filtrado de patrones en contenido y metadatos recuperados | M-01, M-02 | parcial | 12 ALTO | Las órdenes ofuscadas y otras técnicas no incluidas en los patrones aún podrían pasar. Revisión archivística de documentos sospechosos antes de uso institucional. |
| R-03 | Alucinación o afirmación no respaldada por la fuente citada | 16 CRITICO | Citas verificadas y control adicional de años y porcentajes | M-03, M-04 | parcial | 12 ALTO | La coincidencia de una cita no verifica semánticamente todas las afirmaciones. Cotejo humano de respuestas y fuentes antes de catalogación definitiva. |
| R-06 | Consulta directa a la API evita una revisión humana previa | 12 ALTO | Supervisión solo disponible en el flujo separado de Gate 2 | L-04 | aceptada | 12 ALTO | La API general no obliga a autorizar cada consulta. Aceptado solo en el laboratorio, no en producción. Integrar supervisión y autenticación en API antes de acceso institucional. |
| R-02 | Exposición de consultas y documentos en registros | 15 CRITICO | Observabilidad con campos permitidos y omisión de contenido bruto | M-05 | parcial | 10 ALTO | Los registros anteriores al Bloque 31 no han sido migrados ni auditados en su totalidad. Auditar registros históricos y establecer retención antes de datos reales. |
| R-08 | Exposición accidental de credenciales en archivos de despliegue | 15 CRITICO | Exclusión de .env, Dockerfiles sin claves y revisión estática | M-07 | parcial | 10 ALTO | La búsqueda por patrones no detecta toda credencial ni reemplaza análisis de historial o rotación. Revisión de permisos y escaneo de historial antes del despliegue. |
| R-07 | Descarte de un documento legítimo por falso positivo | 9 ALTO | Registro de descartes y revisión archivística pendiente | L-01 | aceptada | 9 ALTO | Un documento que cita instrucciones puede disparar las reglas del filtro. Examinar falsos positivos y documentar excepciones aprobadas. |
| R-09 | Se confunde respuesta simulada con resultados de Gemini real | 12 ALTO | La interfaz informa el modo demo y la documentación aclara su alcance | L-03 | parcial | 8 MEDIO | Los resultados E2E del modo demo no acreditan precisión generativa real. Etiquetar cada grabación y evidencia como demo o real. |
| R-04 | Cita a un identificador documental inexistente | 12 ALTO | Rechazo de referencias numéricas fuera de las fuentes recuperadas | M-03 | verificada | 4 MEDIO | Mitigación verificada solo para citas inexistentes, no para calidad del texto. |
| R-05 | Error HTTP repite información privada de una petición | 9 ALTO | Errores HTTP uniformes que no reflejan la entrada | M-06 | verificada | 3 BAJO | Se validó un caso 422; no sustituye pruebas de todas las rutas. |

## Alcance

Verificar mitigaciones con: `python verificar_mitigaciones_b43.py`. Las limitaciones L-01 a L-04 se admiten explícitamente sin representar una defensa completa.

Sondas de alucinación: `python registrar_alucinaciones_b43.py`; los casos H-04 y H-05 continúan siendo limitaciones.
