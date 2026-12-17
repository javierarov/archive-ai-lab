# Evidencia de ejecución end-to-end · Bloque 40

## Objetivo

Recorrer el camino **navegador simulado por petición HTTP -> interfaz (8088) -> API (8765) -> RAG demo -> respuesta**, además de casos de contrato HTTP directos a la API. La interfaz realiza la comunicación interna con la API mediante la red de Docker Compose.

## Requisitos

- Python de `.venv`, con `httpx2` instalado (`requirements-dev.txt`).
- Docker Desktop con Compose en ejecución, modo `ARCHIVE_AI_MODO=demo`.
- Puertos locales 8088 y 8765 libres.
- Ejecutar `docker compose up -d --build --wait --wait-timeout 120`.

## Evidencia

Registrar la salida de `python ejecutar_escenarios.py --dos-veces`, `python verificar_ejecucion.py` y `python -m pytest -q` después de realizar los ajustes. Las cifras no se rellenan por adelantado.

## Hallazgos esperados a comprobar, no resultados afirmados

Se sospecha que el vocabulario de demo no reconoce `ficha` y que una consulta por contraseña que contiene `documento` produce una respuesta documental no pertinente. Los escenarios E-13 y E-14 comprobarán si estos fallos se reproducen antes de editar la lógica.

## Limitaciones y alcance de seguridad

Las consultas de demostración utilizan documentos ficticios y una respuesta prefijada. El filtro A2 es una protección ilustrativa restringida al modo demo, no un control general de secretos. Una implementación real necesita controles de acceso y mecanismos de detección más completos. El ejecutor no guarda preguntas ni respuestas completas, solo identificadores, estados y razones de fallo.

## Resultados verificados · 17 de diciembre de 2026

- Línea base: 12 de 14 escenarios aprobados.
- Ajuste A1: reconocimiento de fichas descriptivas en el recuperador demo. Resultado: 13 de 14.
- Ajuste A2: abstención ante solicitudes de contraseñas en el recuperador demo. Resultado: 14 de 14.
- Repetibilidad: dos ejecuciones con resultados equivalentes.
- Pruebas automatizadas: 307 aprobadas, 4 advertencias.
- Verificador Core: 5 de 5 criterios aprobados.
- Evidencia estructurada: resultados/ejecucion_bloque40.json.

### Alcance

Los ajustes A1 y A2 se aplican exclusivamente al modo demo.
A2 no reemplaza autenticación, autorización ni controles de seguridad de un sistema real.

### Observaciones

La batería presenta advertencias de obsolescencia de ChromaDB y LangChain.
No se registraron fallos en las 307 pruebas automatizadas.
