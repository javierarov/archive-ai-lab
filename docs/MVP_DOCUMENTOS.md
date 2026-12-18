# Pregúntale a tus documentos · MVP experimental

Esta versión añade una tarea comprensible para cualquier persona: **consultar documentos cotidianos**. Mantiene el nombre Archive AI Lab y no sustituye ni altera el endpoint histórico `POST /consultar`, que sigue siendo parte de la evidencia del Gate 3.

## Recorrido definitivo para Skillnest

1. Actualiza la rama `feature/gate3-preguntale-documentos` y ejecuta `docker compose up -d --build --wait --wait-timeout 180`.
2. Abre **http://127.0.0.1:8088/**. Esta es la pantalla principal: carga un archivo PDF propio o elige uno de los ejemplos.
3. Al finalizar la carga, la interfaz cambia automáticamente a **/explorar** y muestra ese mismo documento en el visor. Se conserva temporalmente en la memoria del backend para permitir la navegación; la sesión se identifica por un UUID guardado en `sessionStorage` y **no equivale a autenticación**.
4. Selecciona **Qwen local** (Ollama) y pregunta «¿De qué trata este documento?». En PDF breves, el motor recibe todos los fragmentos disponibles, incluso cuando la pregunta no coincide literalmente con sus términos.
5. Revisa que el modelo haya respondido, que exista al menos una fuente numerada y que el fragmento corresponda a la página indicada. Haz clic en una fuente para desplazarte a esa página del PDF.
6. Para cargar un segundo documento, pulsa **Inicio** o **Cambiar o cargar PDF**. Puedes consultar documentos ya presentes en la sesión.
7. La interfaz clásica del curso sigue en **/clasico**; el endpoint `POST /consultar` se mantiene.

**Demo:** priorizar un documento público, verificable, de preferencia de una o dos páginas. Los tres ejemplos actuales son ficticios y provisionales hasta recibir los PDF definitivos de la demostración.

PDF admitidos: 10 MB y hasta 15 páginas. Tesseract OCR se ejecuta localmente en páginas sin texto suficiente. Ollama se ejecuta en Windows y el contenedor accede a `http://host.docker.internal:11434`. Gemini es alternativo y puede enviar texto al proveedor: usar únicamente documentos públicos o anonimizados.

## Tres documentos visuales verificables

El MVP incorpora tres ejemplos ficticios producidos a partir de un mismo origen de texto, que alimenta tanto la recuperación como la generación PDF:

| Ejemplo | Consulta sencilla | Dato verificable |
|---|---|---|
| Bases de un taller creativo | ¿Cuánto cuesta la inscripción? | $12.000 por persona |
| Reglamento de biblioteca comunitaria | ¿Cuántos libros puedo pedir? | 3 libros; préstamo de 7 días |
| Programa de feria barrial de oficios | ¿Cuándo es la feria? | 24 de enero de 2027 |

Los PDF de ejemplo son **PDF vectoriales con texto real**, no escaneos; se generan cuando se abre la vista. El archivo `servicio/documentos_visuales.py` reúne todo el texto para evitar contradicciones entre lo visible y lo consultado. Se conserva el ejemplo de «Garantía de una cafetera» del MVP anterior para compatibilidad, pero la pantalla principal presenta estos tres.

**Prueba de carga real:** el script `python verificar_pdf_mvp.py`, con Docker Compose activo, genera cada PDF a través de la API, comprueba que su texto sea extraíble, lo sube como documento nuevo por HTTP, hace una pregunta y confirma que su vista previa está accesible desde el navegador (**12 comprobaciones**). Esta prueba no necesita Gemini ni OCR.

Se pueden probar PDF externos tanto digitales como escaneados. El visor muestra el PDF original, pero la capa de texto de OCR se conserva para las consultas, no se incrusta en el archivo visualizado.

## Tres modos de consulta

- **Extractivo, sin clave**: compara palabras y temas de la pregunta con párrafos de los documentos; muestra citas textuales ordenadas por pertinencia. No utiliza Gemini, embeddings ni generación de texto. No intenta disfrazarse de IA.
- **Qwen local (Ollama)**: genera respuestas con evidencia del documento seleccionado sin conexión a Gemini. Para documentos breves utiliza el texto completo; para documentos extensos selecciona fragmentos y puede perder información. Las citas requieren revisión humana.
- **Gemini, opcional si está configurado**: envía la pregunta y los fragmentos seleccionados a Gemini; devuelve una respuesta redactada con citas que se validan, con controles limitados sobre años y porcentajes. Requiere `GEMINI_API_KEY` válida y conectividad. **No se ha validado aún con una cuenta real.** Los documentos enviados pueden salir del equipo: usar solo material público o ficticio.

La recuperación de esta función nueva es **léxica y local**, no usa ChromaDB. El flujo anterior ChromaDB + Gemini de las unidades del curso permanece separado.

## Alcance y seguridad

- Máximo tres documentos por sesión y **10 MB por archivo**.
- PDF de hasta quince páginas. Páginas sin texto suficiente pasan por OCR local (Tesseract español/inglés). Los resultados pueden degradarse por baja resolución, escritura manuscrita o mala calidad de imagen.
- Los archivos y, para PDF propios, sus bytes originales quedan temporalmente **en memoria de la API**. Desaparecen al limpiar la sesión o reiniciar el contenedor. No son persistidos en Git, disco ni índice ChromaDB.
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
- `POST /documentos/preguntar`: JSON `{"sesion":"<UUID>","documento":"nombre exacto del documento activo","pregunta":"¿Cuánto cuesta?","proveedor":"local"}`.
- `GET /documentos/archivo-pdf?sesion=<UUID>&nombre=archivo.pdf`: devuelve el PDF original de esa sesión para el visor web.
- `GET /documentos/configuracion`: informa si Gemini está disponible (sin exponer credenciales) y si OCR local está habilitado.

La interfaz sirve de proxy a estos endpoints y evita configuraciones de CORS para el usuario local.


## Ajustes de diagnóstico para documentos reales

- Una clave configurada no implica una conexión válida. Usa la prueba neutra de conectividad antes de enviar información documental a Gemini.
- Una respuesta extractiva sin IA **no es un resumen**. El sistema toma hasta 14 fragmentos distribuidos por el contenido para consultas generales, en lugar de devolver únicamente encabezados de la primera página.
- El OCR se aplica si una página tiene texto extraíble insuficiente (menos de 160 caracteres), incluso si conserva algunos encabezados. El umbral es heurístico y debe validarse con PDF híbridos.
- Los errores de Gemini se clasifican por código seguro (por ejemplo, 403 permisos, 404 modelo, 429 cuota, 503 servicio). El mensaje de error original nunca se devuelve a la interfaz porque puede incluir información sensible.
- **Privacidad**: evita usar certificados personales, credenciales, fichas privadas o documentos institucionales restringidos con Gemini. Usa copias anonimizadas para pruebas de IA. «Limpiar sesión» borra los documentos guardados en memoria de ese servicio. Esto no revoca transmisiones previas al proveedor.


## Consultas Gemini con reintentos acotados

Las consultas y la prueba neutra de conexión incorporan un máximo de dos reintentos
automáticos ante HTTP 408, 500, 502, 503 y 504, con espera exponencial y leve
variación aleatoria. No se reintentan 400, 401, 403, 404 ni 429, para evitar
repetir solicitudes que requieren configuración o podrían agotar la cuota.
Si persiste el HTTP 503, se informa como indisponibilidad temporal y no se
presentan extractos locales como si fueran una respuesta de IA.
El sistema no almacena prompts ni documentos durante los reintentos.
Una prueba de conexión exitosa con una frase breve no demuestra disponibilidad
permanente ni calidad de respuestas en documentos más extensos.

## Demostración Skillnest: Qwen local (sin cuota externa)

**Ruta recomendada:** Ollama instalado en Windows con el modelo `qwen3.5:4b-q4_K_M`, Docker Desktop y un PDF real no confidencial. La API de Qwen funciona en el propio computador, por lo que ni la consulta ni los fragmentos se envían a Gemini en este modo.

Desde PowerShell, comprueba Ollama:

```powershell
ollama --version
ollama list
Invoke-RestMethod http://localhost:11434/api/tags
```

Actualiza el proyecto y reconstruye:

```powershell
git pull --ff-only origin feature/gate3-preguntale-documentos
docker compose up -d --build --wait --wait-timeout 180
```

El contenedor API utiliza `http://host.docker.internal:11434` (no `localhost` interno).
**Comprobación imprescindible desde Docker:**

```powershell
docker compose exec api python -c "import urllib.request; print(urllib.request.urlopen('http://host.docker.internal:11434/api/tags', timeout=5).status)"
```

Debe imprimir `200`. Si se produce un error de conexión, no significa que falte instalar Qwen: Ollama puede estar escuchando únicamente en el loopback del host y Docker puede no alcanzarlo. Revisa la configuración de red de Ollama y el firewall de Windows; no abras el servicio a Internet ni a redes no confiables.

En [http://127.0.0.1:8088/explorar](http://127.0.0.1:8088/explorar) selecciona **Qwen local (Ollama)**, usa **Comprobar Qwen local** y carga un PDF público de hasta 15 páginas/10 MB. Pregunta «¿De qué trata este documento?» o «Resume el documento». Verifica que se muestre **Respuesta de Qwen local con citas**, la página y los fragmentos empleados.

Los modos disponibles son:
- **Qwen local**: redacción con LLM local, fragmentos y citas seleccionadas por el modelo, con validación básica de referencias.
- **Solo fragmentos**: lectura literal sin redacción de IA.
- **Gemini nube**: opcional, envía fragmentos a un proveedor externo. No lo uses con documentos sensibles.

Las citas verifican que los números corresponden a fragmentos del PDF seleccionado; **no garantizan exactitud semántica total**. La demostración se debe grabar con un documento real revisado y una pregunta cuya respuesta pueda corroborarse visualmente. Un modelo local pequeño puede tardar durante su primera carga y puede equivocarse. El funcionamiento real desde Docker debe probarse en el equipo antes de grabar.



## Diagnóstico de red y variables de entorno (Gemini)

Desde la pantalla Explorar, usar **Diagnosticar Gemini** antes de **Probar Gemini**. El primer botón evalúa la configuración efectiva del contenedor y la conectividad HTTPS usando un GET a la lista de modelos; no transmite PDF ni mensajes de usuario. El segundo realiza una consulta generativa con una fuente sintética y verifica la cita.

El cliente Gemini ahora emplea `requests` para aprovechar `certifi` y la gestión habitual de proxies. Se distinguen problemas de TLS, proxy, conexión, lectura agotada, autenticación y errores HTTP del proveedor. El diagnóstico no devuelve la clave y no debe tratarse como verificación de precisión documental.

Configurar `GEMINI_API_KEY` y `GEMINI_MODEL` en `.env` junto a `compose.yaml`; reconstruir/recrear Docker tras editarlo. Evitar publicar resultados de `docker compose config` porque puede mostrar secretos. El OCR es anterior a la consulta: Gemini recibe texto, no capturas del PDF.
