# Bloque 45 · API, transferencia y decisiones · Archivo AI Lab

## Alcance del paquete

Prepara la referencia de la API, seis decisiones y ocho limitaciones trazables a las pruebas del Bloque 43. **No incluye evidencia falsa de una persona externa.** La actividad de transferencia queda explícitamente pendiente hasta realizarla con otro estudiante, compañero o lector ajeno al desarrollo.

## Primera parte: documentación verificable de la API

En la rama `feature/bloque45-documentacion`, desde la raíz del repositorio, y con el Python que contiene `requirements-dev.txt`:

```
python generar_api_md.py
python generar_api_md.py --comprobar
python -m pytest tests/parciales/test_api_md.py tests/parciales/test_decisiones.py tests/parciales/test_transferencia.py -q
python verificar_readme.py
python verificar_riesgos.py
python verificar_decisiones.py
```

**Resultado parcial legítimo antes de la prueba cruzada:** `DEC-1` a `DEC-6` pueden aprobar, pero `DEC-7` debe mostrar `pendiente prueba cruzada real`. No alterar el script para simular aprobación.

## Segunda parte: prueba de transferencia real

1. Invita a una persona que no haya construido el repositorio. Puedes mostrarle `README.md` y `docs/api.md` y facilitar el enlace del repositorio; no adelantes las soluciones ni comandos que no estén documentados.
2. Pídele que clone, instale y arranque el modo demo, consulte una pregunta con fuente, provoque un error y pruebe una pregunta fuera de alcance. Anota minutos hasta la primera respuesta, cantidad de preguntas al autor y fricciones concretas. Evita compartir claves o datos sensibles.
3. Registra sus observaciones reales en `transferencia.py` y cambia `PRUEBA_REALIZADA` a `True` solo después de la sesión. Cada observación debe tener ID, pasada, paso, hecho, causa, decisión, estado y referencia documental.
4. Si encuentra un defecto de documentación, corrige README o API, vuelve a generar `docs/api.md` y repite la evaluación. Si encuentra una limitación del producto no registrada, agrega un riesgo y su limitación, y vuelve a verificar.
5. Ejecuta `python registrar_transferencia.py` y luego `python verificar_transferencia.py` (meta: seis reglas). Finalmente `python verificar_decisiones.py` (meta: siete reglas).

La prueba en frío automatizada del Bloque 44 es valiosa pero **NO reemplaza** una transferencia real a otro lector. La prueba cruzada no debe presentarse como efectuada antes de realizarla.

## Notas de integración

- Los identificadores `LIM-01` a `LIM-08` derivan de sondas y riesgos existentes, no de observaciones inventadas de transferencia.
- El documento `docs/api.md` no se incluye precomputado: debe surgir de la **ejecución local** para reflejar el contrato actual.
- El modo demo tiene recuperación y generación simuladas. No extrapolar sus resultados a Gemini real.
- No uses `git add -A`: prepara solo los archivos del bloque, revisa el `git diff --cached --check`, y no sobrescribas evidencia histórica.
