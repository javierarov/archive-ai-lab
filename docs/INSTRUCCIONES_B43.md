# Bloque 43 · Seguridad y riesgos comprobables

Este material adapta la actividad Core al RAG archivístico real de Archive AI Lab.
No sustituye `matriz_riesgos.py` ni inventa pruebas de Gemini.

## Ejecución recomendada

1. `python aplicar_mitigacion_b43.py`
2. `python -m pytest tests/parciales/test_fundamentacion_b43.py -q`
3. `python registrar_alucinaciones_b43.py`
4. `python verificar_mitigaciones_b43.py`
5. `python riesgos.py --escribir`
6. `python verificar_riesgos.py`
7. `python -m pytest -q`

La mitigación añadida es **limitada**: compara años (1900-2099) y porcentajes de la respuesta
con el texto recuperado. Rechaza la respuesta si inventa estos valores, pero puede seguir
aceptando afirmaciones cualitativas falsas y cifras escritas en letras. El verificador
las declara como limitaciones y requiere cotejo humano, no como defensas aprobadas.

La aplicación original ya filtraba inyección indirecta mediante patrones, verificaba citas,
registraba eventos sin texto bruto y tenía validación HTTP. Los controles actuales no evitan
siempre instrucciones en la pregunta; el acceso API tampoco exige aprobación humana.

## Entrega

Solo subir al repositorio los archivos de este paquete, `servicio_rag.py` y los dos
registros generados. **No versionar** `resultados/respaldo_servicio_rag_antes_b43.py`, `.env`
ni archivos históricos. Comparar los cambios antes de confirmar.

No presentar "verificada" como sinónimo de seguridad completa; cada evidencia prueba
únicamente el comportamiento indicado. Esta matriz mide escenarios sintéticos en memoria,
no la eficacia del modo real.
