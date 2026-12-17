# Bitácora de ajustes · Bloque 40

Las cifras de esta tabla se registrarán **únicamente** después de ejecutar realmente los escenarios E2E.
No editar los resultados para hacerlos coincidir con un objetivo previsto.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|

## Método

- Línea base: el script ejecuta `escenarios.py` por HTTP real contra Docker Compose.
- A1: amplía únicamente el vocabulario del recuperador **simulado** para fichas descriptivas.
- A2: impide que el recuperador **simulado** devuelva fuentes ante solicitudes de contraseña.
- Tras cada cambio se reconstruyen ambos servicios, se ejecutan exactamente los mismos escenarios y se registran los resultados.
- Se revierte cualquier ajuste que no mejore los escenarios, degrade controles o reduzca la repetibilidad.
- Modo demo no equivale a recuperación semántica real ni valida Gemini.
| 1 | E-13: ficha descriptiva sin contexto | configuración | añadir ficha al vocabulario del recuperador demo | 12 de 14 | 13 de 14 | conservar |
| 2 | E-14: contraseña generaba una respuesta no pertinente | configuración | abstenerse ante contraseña en modo demo | 13 de 14 | 14 de 14 | conservar |
