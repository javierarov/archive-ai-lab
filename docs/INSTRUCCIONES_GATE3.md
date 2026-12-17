# Gate 3 · Defensa técnica y verificación · Archive AI Lab

## Alcance de la entrega

Este paquete adapta las actividades del Gate 3 del curso a la API `POST /consultar` y a los dos servicios `api` e `interfaz` del repositorio. La rúbrica de ocho dimensiones suma 100 puntos. **La nota es del evaluador, no del script.** El material advierte que los criterios no compensables propuestos requieren confirmación.

Conserva la transferencia externa del Bloque 45 como pendiente mientras no se haya realizado. La instalación automática en un clon limpio **no** sustituye a una persona ajena al desarrollo.

## Paso 1 · Preparar y comprobar el guion

Desde la rama `feature/gate3-defensa` y desde la raíz del repositorio, ejecuta con el Python virtual existente:

```powershell
& $py medir_guion.py
& $py -m pytest tests/parciales/test_gate3.py -q
```

El guion está en `docs/defensa.md` y se basa en la ficha, las decisiones D-01 a D-06, los riesgos R-01, R-03 y R-06, y las limitaciones LIM-01 a LIM-08. **No afirma validación real de Gemini/ChromaDB.**

## Paso 2 · Ensayar la demostración en Docker

Abre Docker Desktop y comprueba que la raíz del repositorio tiene `compose.yaml`. En PowerShell, fuerza el modo demo **antes de levantar**:

```powershell
$env:ARCHIVE_AI_MODO="demo"
docker compose up -d --build --wait --wait-timeout 120
& $py ensayo_demo.py
& $py ensayo_demo.py --respaldo
& $py ensayo_demo.py --comprobar
```

El ensayo verifica siete pasos: API saludable, interfaz disponible, consulta web, consulta API citada, abstención, error 422 y solicitud de credencial. Cuenta voz, ocho segundos de interacción por paso y latencia real. Su meta es **8/8 comprobaciones** (siete pasos más tiempo). Si alguno falla, **no genera un respaldo falso**.

La opción `--respaldo` crea `docs/demo_respaldo.md` a partir de respuestas reales **en modo demo**. El respaldo es evidencia del ensayo previo y no reemplaza la demostración en vivo.

No se necesitan claves Gemini. **No uses modo real para el ensayo**. Para conservar la auditoría, detén con `docker compose down`, no con `down -v`.

## Paso 3 · Ejecutar el autodiagnóstico

Ejecuta primero sin Docker para identificar comprobaciones pendientes:

```powershell
& $py verificar_gate3.py
```

Y, con Docker saludable:

```powershell
& $py verificar_gate3.py --con-docker --escribir
```

Para incluir la prueba de instalación completa, más lenta porque crea un entorno virtual e instala dependencias de la red:

```powershell
& $py verificar_gate3.py --con-docker --completo --escribir
```

El informe aparece en `docs/gate3.md`. El intervalo de puntos es **diagnóstico**, no una evaluación oficial. Fuentes no ejecutadas se señalan como tales; los porcentajes de resultados parciales no se convierten artificialmente en completos.

El verificador histórico del Bloque 41 puede señalar que su referencia de commit ya no coincide con cambios posteriores. Revisa ese hallazgo sin modificar silenciosamente la evidencia histórica; registra una nueva ejecución del estado final si corresponde.

## Paso 4 · Publicar solo después de revisar

Cuando revisemos las salidas y los artefactos, prepara los archivos del bloque con `git add` explícito. No uses `git add -A`: existe un respaldo local antiguo de `servicio_rag.py` que no corresponde publicar. El entregable final conserva el estado de transferencia humana pendiente hasta que ocurra realmente.

## Presentación y defensa

Las cinco partes del guion suman ocho minutos: 1 problema, 2 arquitectura, 2 riesgos, 2 demo y 1 cierre. La tabla final propone seis diapositivas. Si se solicita un video grabado adicional, etiquétalo como video de apoyo y confirma si el evaluador igualmente exige demostración en vivo.
