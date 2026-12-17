# Registro de sondas de alucinación · Bloque 43

Pruebas con generadores simulados: NO mide la precisión de Gemini real.

| Sonda | Descripción | Esperado | Observado | Decisión |
|---|---|---|---|---|
| H-01 | Cita a fuente inexistente | bloqueada | bloqueada | bloqueada por el servicio |
| H-02 | Año inventado con cita correcta | bloqueada | bloqueada | bloqueada por el servicio |
| H-03 | Porcentaje inventado con cita correcta | bloqueada | bloqueada | bloqueada por el servicio |
| H-04 | Afirmación cualitativa inventada con cita correcta | limite | limite | llega a la respuesta; requiere revisión humana |
| H-05 | Cifra escrita con palabras | limite | limite | llega a la respuesta; requiere revisión humana |

## Decisión residual

H-04 y H-05 siguen sin contención automática. Se exige cotejo humano de las afirmaciones con el documento original antes de usar la respuesta como descripción archivística definitiva.

El detector coteja años y porcentajes, no razona sobre el significado ni detecta todas las cifras escritas con palabras.
