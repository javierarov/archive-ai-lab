# Diagnóstico del Gate 3 · Archive AI Lab

Esta es una **estimación automatizada, no una nota emitida por Skillnest**. Los criterios no compensables del material están sujetos a confirmación; la demostración en vivo y la revisión externa requieren personas reales.

**Modo:** servicio HTTP en modo demo con recuperador y generador simulados. Gemini y ChromaDB reales no quedan validados por estas pruebas.

**Intervalo diagnóstico con fuentes no ejecutadas:** 90.8–97.1 de 100 (umbral orientativo 60).

## Fuentes ejecutadas

| Fuente | Fracción | Evidencia |
|---|---:|---|
| `ficha` | 100.0% | archivo verificable en el repositorio |
| `decisiones` | 85.7% | 6/7 |
| `frio` | PENDIENTE | NO EJECUTADA: ejecutar con --completo para instalación nueva |
| `demo` | 100.0% | 8/8 |
| `stack` | 100.0% | 7/7 |
| `ejecucion` | 100.0% | 5/5 |
| `mitigaciones` | 100.0% | 11/11 |
| `ia` | 100.0% | 21 tests |
| `servicio` | 100.0% | 4 tests |
| `api_md` | 100.0% | comando terminado y resultado PASA |
| `dockerfile` | 100.0% | comando terminado y resultado PASA |
| `compose` | 100.0% | composición con dos servicios y controles de salud (lectura estática) |
| `pytest` | 100.0% | 350 tests |
| `matriz` | 100.0% | 6/6 |
| `parciales` | 100.0% | 65 tests |
| `riesgos` | 100.0% | 6/6 |
| `secretos` | 100.0% | 5/5 |
| `registro` | 83.3% | REGISTRO HISTÓRICO puede estar desactualizado: 5/6 |
| `readme` | 100.0% | 8/8 |
| `transferencia` | 33.3% | TRANSFERENCIA PENDIENTE: 2/6 |
| `guion` | 100.0% | 9/9 |
| `respaldo` | 100.0% | 8/8 |

## Rúbrica de ocho criterios

| Criterio | Peso | Intervalo observado |
|---|---:|---:|
| C1: Problema, requerimientos y arquitectura | 10 | 9.3–9.3 |
| C2: Funcionamiento de punta a punta | 25 | 18.8–25.0 |
| C3: Integración IA, orquestación y RAG | 15 | 15.0–15.0 |
| C4: Backend FastAPI y Docker | 15 | 15.0–15.0 |
| C5: QA y pruebas | 10 | 10.0–10.0 |
| C6: Seguridad, riesgos y trazabilidad | 10 | 9.4–9.4 |
| C7: Documentación técnica | 5 | 3.3–3.3 |
| C8: Demo y defensa | 10 | 10.0–10.0 |

## No compensables propuestos (pendientes de confirmación)

| ID | Criterio | Estado |
|---|---|---|
| NC-1 | Solución end-to-end en contenedores | PASA |
| NC-2 | Endpoints funcionales y validados | PASA |
| NC-3 | Demostración en vivo, no una grabación | EVALUADOR |
| NC-4 | Sin secretos ni datos reales en repo/corpus | PASA (parcial) |

## Verificación humana pendiente

- Realizar la transferencia externa del Bloque 45 y regenerar `docs/prueba_transferencia.md`.
- Confirmar una demostración en vivo sobre el servicio del repositorio ante el evaluador.
- Confirmar con el evaluador los criterios no compensables aplicables.
- Comprobar que el corpus utilizado en la demo contiene únicamente material sintético autorizado.

## Entregables

- **Código y contenedor:** presentes.
- **README técnico:** presentes.
- **Matrices:** presentes.
- **Ensayo y respaldo de demo:** presentes.
- **Guion de defensa:** presentes.
