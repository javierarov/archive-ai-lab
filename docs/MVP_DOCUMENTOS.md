# Pregúntale a tus documentos · MVP experimental

Esta versión añade una tarea comprensible para cualquier persona: **consultar documentos cotidianos**. Mantiene el nombre Archive AI Lab y no sustituye ni altera el endpoint histórico `POST /consultar`, que sigue siendo parte de la evidencia del Gate 3.

## Cómo probarlo

1. Actualiza el repositorio a la rama `feature/gate3-preguntale-documentos`.
2. Ejecuta `docker compose up -d --build --wait --wait-timeout 120`.
3. Abre **http://127.0.0.1:8088/explorar**.
4. El documento ficticio «Bases de un taller creativo» se carga automáticamente al abrir la página. Un visor PDF muestra su apariencia al lado de las preguntas, con texto seleccionable.
5. Pregunta «¿Cuándo es el taller?», «¿Cuánto cuesta?» o «¿Necesito experiencia previa?».
6. Prueba «Reglamento de biblioteca comunitaria» y «Programa de feria barrial de oficios», o carga un PDF con texto seleccionable, TXT o MD. Se pueden abrir y descargar los PDF de ejemplo desde el visor.
7. Para contrastar el caso fuera de alcance, pregunta «¿Cuál es la masa de Júpiter?». Si ya cargaste tres ejemplos, usa «Limpiar sesión y cargar otro PDF» antes de subir tu propio archivo.

## Tres documentos visuales verificables

El MVP incorpora tres ejemplos ficticios producidos a partir de un mismo origen de texto, que alimenta tanto la recuperación como la generación PDF:

| Ejemplo | Consulta sencilla | Dato verificable |
|---|---|---|
| Bases de un taller creativo | ¿Cuánto cuesta la inscripción? | $12.000 por persona |
| Reglamento de biblioteca comunitaria | ¿Cuántos libros puedo pedir? | 3 libros; préstamo de 7 días |
| Programa de feria barrial de oficios | ¿Cuándo es la feria? | 24 de enero de 2027 |

Los PDF de ejemplo son **PDF vectoriales con texto real**, no escaneos; se generan cuando se abre la vista. El archivo `servicio/documentos_visuales.py` reúne todo el texto para evitar contradicciones entre lo visible y lo consultado. Se conserva el ejemplo de «Garantía de una cafetera» del MVP anterior para compatibilidad, pero la pantalla principal presenta estos tres.

**Prueba de carga real:** el script `python verificar_pdf_mvp.py`, con Docker Compose activo, genera cada PDF a través de la API, comprueba que su texto sea extraíble, lo sube como documento nuevo por HTTP, hace una pregunta y confirma que su vista previa está accesible desde el navegador (**12 comprobaciones**). Esta prueba no necesita Gemini ni OCR.

Se pueden probar también PDF externos: su archivo debe contener texto seleccionable (no basta con una imagen).

## Dos modos, sin confundirlos

- **Extractivo, sin clave**: compara palabras y temas de la pregunta con párrafos de los documentos; muestra citas textuales ordenadas por pertinencia. No utiliza Gemini, embeddings ni generación de texto. No intenta disfrazarse de IA.
- **Gemini, opcional**: envía la pregunta y los fragmentos seleccionados a Gemini; devuelve una respuesta redactada con citas que se validan, con controles limitados sobre años y porcentajes. Requiere `GEMINI_API_KEY` válida y conectividad. **No se ha validado aún con una cuenta real.** Los documentos enviados pueden salir del equipo: usar solo material público o ficticio.

La recuperación de esta función nueva es **léxica y local**, no usa ChromaDB. El flujo anterior ChromaDB + Gemini de las unidades del curso permanece separado.

## Alcance y seguridad

- Máximo tres documentos por sesión y **3 MB por archivo**.
- PDF de hasta quince páginas, siempre que el texto pueda seleccionarse. Los escaneos necesitan OCR, que este MVP no incorpora.
- Los archivos quedan temporalmente **en memoria de la API** y desaparecen al reiniciar el contenedor. No son persistidos en Git, disco ni índice ChromaDB.
- La sesión es un identificador aleatorio que guarda el navegador en `sessionStorage`. No es autenticación.
- La aplicación es un laboratorio local, no cuenta con control de acceso institucional y no debe exponerse públicamente ni recibir información confidencial.
- Una respuesta extractiva contiene fragmentos relevantes, no una interpretación garantizada de la pregunta. La coincidencia de palabras puede perder sinónimos o relaciones semánticas y producir falsos positivos.
- Una respuesta Gemini puede equivocarse aunque tenga citas. Se requiere cotejo humano con el texto original.

## Pruebas

Desde la raíz del repositorio, con las dependencias instaladas:

```powershell
& $py -m pytest tests/parciales/test_documentos_mvp.py -q
& $py -m pytest -q
```

En Docker:

```powershell
docker compose up -d --build --wait --wait-timeout 120
docker compose ps
```

No se deben reutilizar resultados históricos de la rama principal como si hubieran sido medidos sobre esta versión. Las matrices, registros y el video del Gate 3 requieren una ejecución nueva para afirmar resultados nuevos.

## Endpoints nuevos (independientes del histórico)

- `GET /documentos/lista?sesion=<UUID>`: lista documentos de una sesión.
- `POST /documentos/ejemplo`: JSON `{"sesion":"<UUID>","ejemplo":"taller"}` (también `garantia` y `biblioteca`).
- `POST /documentos/archivo?sesion=<UUID>&nombre=archivo.pdf`: cuerpo binario PDF, TXT o MD.
- `POST /documentos/preguntar`: JSON `{"sesion":"<UUID>","pregunta":"¿Cuánto cuesta?","usar_gemini":false}`.

La interfaz sirve de proxy a estos endpoints y evita configuraciones de CORS para el usuario local.
