# Gate 3 · Video de demostración de «Pregúntale a tus documentos»

**Estado:** guion propuesto, sujeto a la ejecución y revisión real de esta rama. Las evidencias históricas del laboratorio clásico no prueban por sí solas la función nueva.

## 1. Introducción y propósito (15–25 s)

«Soy la desarrolladora de Archive AI Lab. El problema es sencillo: muchas personas tienen un PDF, unas bases o un manual y necesitan encontrar una fecha, un requisito o una condición sin buscar párrafo por párrafo. Por eso añadí Pregúntale a tus documentos, un espacio para cargar información y consultar sus fragmentos con fuentes.»

Mostrar el enlace `http://127.0.0.1:8088/explorar`.

## 2. Puesta en marcha (20–30 s)

En PowerShell y desde el repositorio:

```powershell
docker compose up -d --build --wait --wait-timeout 120
docker compose ps
```

Mostrar API e interfaz saludables. El nuevo módulo usa los mismos dos contenedores que el Gate 3 anterior.

## 3. Camino feliz y utilidad cotidiana (35–45 s)

1. Abrir la nueva interfaz: el ejemplo visual de «Bases de un taller creativo» se carga automáticamente, con el PDF visible en pantalla.
2. Preguntar «¿Cuánto cuesta la inscripción?». Mostrar la respuesta extractiva y el párrafo del PDF que dice `$12.000`.
3. Preguntar «¿Cuándo es el taller?». Mostrar el fragmento que menciona el 18 de enero de 2027.
4. Utilizar «Limpiar sesión y cargar otro PDF», subir un PDF de prueba con texto seleccionable y volver a preguntar. Confirmar antes la prueba HTTP real con `python verificar_pdf_mvp.py`.

Decir claramente: **«En el modo sin clave, el sistema busca y enseña fragmentos; no genera texto con IA. Gemini es opcional y debe probarse con credenciales válidas antes de mostrarlo como funcional.»**

Si Gemini realmente responde con una cuenta configurada, mostrar la casilla activada y una respuesta con cita. No atribuirlo a ChromaDB; la recuperación de este MVP es léxica.

## 4. Casos límite y fallos documentados (25–35 s)

1. Preguntar «¿Cuál es la masa de Júpiter?» sobre el documento de taller: debe abstenerse si no encuentra contexto relacionado.
2. Probar un archivo DOCX (formato no admitido) o un PDF escaneado sin texto seleccionable; mostrar el mensaje controlado.
3. Explicar que las preguntas con sinónimos complejos todavía pueden fallar, y que cualquier respuesta generada con Gemini requiere cotejar las fuentes.

## 5. Evidencia y cierre (15–25 s)

Mostrar las pruebas específicas:

```powershell
& $py -m pytest tests/parciales/test_documentos_mvp.py -q
& $py -m pytest -q
```

«El valor de esta mejora es que la persona no necesita saber archivística: puede preguntar sobre documentos cotidianos. Archive AI Lab conserva una arquitectura auditable y reconoce sus límites: recuperación léxica, archivos temporales en memoria, PDF sin OCR, generación Gemini optativa y ninguna recomendación de usar datos sensibles.»

## Antes de entregar el video

- Verificar realmente carga de PDF/TXT, preguntas y abstenciones en esta rama.
- Confirmar el modo usado; nunca etiquetar fragmentos extractivos como «respuestas de Gemini».
- Registrar los resultados nuevos del Gate 3, no copiar cifras históricas como si fueran actuales.
- Si el profesor exige una demostración en vivo adicional, el video grabado no la sustituye automáticamente.
