# Entrega Gate 3 | Archive AI Lab

**Programa:** Especialización en IA Avanzada para Roles Emergentes, Skillnest  
**Entregable:** Aplicación end-to-end / Capstone (Gate 3)  
**Estado:** Repositorio y video demostrativo disponibles para revisión del MVP.

## Enlace de esta entrega

**Rama evaluable:** `feature/gate3-preguntale-documentos`

https://github.com/javierarov/archive-ai-lab/tree/feature/gate3-preguntale-documentos

> Importante: la rama `main` conserva material de etapas anteriores. Evaluar el código y la documentación de la rama enlazada, que contiene la experiencia `Inicio → Explorar`.

## Video de demostración

**[Ver video de Archive AI Lab en YouTube (1 minuto y 26 segundos)](https://youtu.be/322jaygFzk0)**

Video no listado compartido para evaluación. Demuestra consultas con **Gemini mediante API** y **Qwen 3.5 local con Ollama**, junto con el visor PDF y las referencias documentales. Se comparte el enlace, no se almacena el MP4 en el repositorio.

## Qué resuelve

Archive AI Lab permite cargar un documento PDF (digital o escaneado), TXT o MD, leerlo y hacer preguntas en lenguaje natural. La interfaz presenta el documento original junto a una respuesta fundamentada en fragmentos y páginas de ese mismo archivo. El objetivo es facilitar la consulta documental y mostrar el recorrido técnico de una aplicación de IA con controles de evidencia.

## Funcionalidades incorporadas

- **Inicio (ruta `/`)**: carga de documentos y selección de tres ejemplos sintéticos.
- **Explorar (ruta `/explorar`)**: visualizador, preguntas libres y referencias a páginas; continuidad automática desde la carga.
- **API FastAPI** con endpoints documentales, separada de la interfaz y ejecutada en Docker Compose.
- **Extracción PDF** y **OCR local con Tesseract** cuando las páginas no contienen suficiente texto extraíble.
- **Qwen 3.5 4B mediante Ollama local** y **Gemini mediante API** para generar respuestas con citas, con recuperación extractiva sin IA como alternativa. Gemini puede sufrir límites o demoras del proveedor.
- **Aislamiento por sesión y documento seleccionado**, sin persistencia de archivos originales en el repositorio. Archivos y referencias temporales se conservan en memoria de la API hasta reiniciar o limpiar.
- **Pruebas automatizadas y documentación técnica** del proyecto.

## Cómo ejecutarlo

**Requisitos:** Git, Docker Desktop y Ollama en Windows (para respuestas generativas locales). La modalidad sin IA funciona sin Ollama. En un equipo con Ollama instalado:

```powershell
git clone --branch feature/gate3-preguntale-documentos --single-branch https://github.com/javierarov/archive-ai-lab.git
cd archive-ai-lab
ollama pull qwen3.5:4b-q4_K_M
docker compose up -d --build --wait --wait-timeout 180
```

Abrir **http://127.0.0.1:8088/**. Elegir uno de los ejemplos o cargar un archivo propio. El sistema abre `/explorar` con el mismo documento. Seleccionar **Qwen local** y consultar «¿De qué trata este documento?», comprobando la respuesta y las fuentes.

> La API Ollama corre en el computador anfitrión; desde Docker Desktop se conecta mediante `http://host.docker.internal:11434`. Si Ollama no es accesible desde Docker, seleccionar **Sin IA** para comprobar el flujo extractivo. La URL localhost corresponde al computador del evaluador, no a una aplicación publicada en la nube.

## Evidencia y pruebas

Desde el repositorio, con Python y dependencias de `requirements-dev.txt` instaladas:

```powershell
python -m pytest tests/parciales/test_documentos_inicio_explorar.py tests/parciales/test_documentos_mvp.py tests/parciales/test_documentos_visual_pdf.py -q
```

La suite incluye pruebas de navegación, lectura PDF, aislamiento, referencias y uso del motor local mediante simulaciones. **No equivalen a una verificación real de la exactitud del modelo.** El recorrido real con Qwen se ha probado manualmente: existe al menos una respuesta con citas documentales observada en la interfaz.

Documentación relevante:
- [README](README.md) · arranque, componentes y entorno.
- [MVP documental](docs/MVP_DOCUMENTOS.md) · arquitectura funcional, límites y API.
- [Defensa técnica histórica](docs/defensa.md), [riesgos](docs/matriz_riesgos.md), [limitaciones](docs/limitaciones.md) · decisiones y riesgos del Gate 3 anterior; su evidencia en modo demo no demuestra por sí sola la precisión del MVP nuevo.

## Estado real y limitaciones

- **Qwen local:** funcional en algunas consultas reales. Puede abstenerse innecesariamente, perder información o redactar afirmaciones que requieren contraste con la fuente.
- **Gemini:** validado manualmente al menos en una consulta real sobre PDF público con citas, y mostrado en el video de demostración. Puede experimentar saturación, tiempos de espera y respuestas que requieren verificación documental.
- **Recuperación documental:** principalmente léxica, con contexto completo en PDF breves; no es un RAG semántico totalmente evaluado.
- **OCR:** integrado, pero la calidad depende del tipo de escaneo y todavía requiere evaluación con más PDF reales.
- **Citas:** comprueban la referencia de fragmentos; no certifican la verdad semántica de cada frase.
- **Seguridad:** laboratorio local sin autenticación institucional; no utilizar datos personales ni documentos confidenciales.
- **Video:** [demostración publicada en YouTube como no listada](https://youtu.be/322jaygFzk0).

**No se debe interpretar esta entrega como una aplicación lista para producción.** Es un prototipo académico con flujo de punta a punta y limitaciones documentadas.


## Corrección Gemini posterior a la entrega del enlace (18 de diciembre de 2026)

Se incorporó `servicio/gemini_documental.py` como motor de consultas Gemini con generación estructurada JSON (`respuesta` y `citas`), comprobación de números de fuentes, controles de años/porcentajes y mensajes de error sin datos privados. Los PDF breves ahora suministran todo el texto disponible también a Gemini. Durante el diagnóstico se utilizó una consulta con texto **sintético** y cita; posteriormente ese botón se retiró de la interfaz para simplificar la demostración.

**Resultado posterior:** la autora confirmó consultas reales con citas y terminó una demostración con Gemini y Qwen. Esto no equivale a garantía de disponibilidad continua ni a una validación de producción.

Para comprobar esta mejora:

```powershell
& $py -m pytest tests/parciales/test_gemini_documental.py -q
docker compose up -d --build --force-recreate --wait --wait-timeout 180
```

Para repetir la comprobación, cargar un PDF público en `/explorar`, seleccionar Gemini y verificar que las citas correspondan al contenido de ese archivo. Los diagnósticos técnicos siguen disponibles como endpoints de la API.

## Optimización de consultas Gemini para el video

La consulta sobre PDF real se redujo a **un máximo de cuatro fragmentos y 2.200 caracteres** (texto extraído por pypdf o Tesseract). Para preguntas generales se distribuyen extractos a lo largo del documento; en preguntas específicas se priorizan coincidencias del texto con los términos consultados. La respuesta continúa validándose contra los fragmentos realmente enviados.

**Motivo:** la prueba sintética con Gemini 3.8 Flash y cita funcionó, pero una consulta con PDF real agotó el tiempo de lectura de la API. Enviar capturas no se considera una solución a un timeout de generación, ya que cambia el procesamiento a una entrada multimodal con tokens de imagen. El recorte puede sacrificar cobertura documental en PDF extensos. **Se observó una respuesta real con citas después de la optimización**, aunque persisten las limitaciones de cobertura y estabilidad.

Comprobación local:
```powershell
& $py -m pytest tests/parciales/test_gemini_documental.py -q
docker compose up -d --build --force-recreate --wait --wait-timeout 180
```


## Evidencia nueva y pulido para la grabación (18 de diciembre de 2026)

La usuaria observó una **consulta real exitosa con Gemini 3.8 Flash** sobre una infografía pública de turismo interno de SERNATUR, con respuesta en español y fuentes numeradas de la página 1. La captura confirma que se obtuvo una respuesta con citas en esa ejecución concreta. **No implica garantía de fiabilidad continua**; persistieron fallos intermitentes en pruebas anteriores.

Se simplificó la pantalla **Explorar** retirando botones de diagnóstico de Qwen/Gemini y añadiendo una **barra de carga animada e indeterminada** durante la consulta. El indicador solo representa una solicitud en curso, no un porcentaje medido por la API. En **Clásico** se añadieron tres preguntas sugeridas y el enlace «Volver a Inicio», conservando `/consultar`. Los endpoints de diagnóstico continúan disponibles para mantenimiento.

Video final: **[ver demostración (1:26)](https://youtu.be/322jaygFzk0)**.


## Edición nativa para grabar sin escritorio remoto

Se incorporó una opción de ejecución directa en Windows, con el iniciador
`Iniciar_Archive_AI_Local.cmd`, el archivo `requirements-local.txt` y la
API ligera `servicio/local_app.py`. Esta edición evita Docker y las
dependencias históricas de ChromaDB, conserva Inicio/Explorar, la carga de
PDF, la recuperación extractiva y los proveedores Qwen local/Gemini cuando
están configurados en el computador donde se ejecuta.

**Instrucciones:** [ARCHIVE_AI_LOCAL_WINDOWS.md](docs/ARCHIVE_AI_LOCAL_WINDOWS.md).
La versión local está implementada y cuenta con pruebas automatizadas
en el repositorio. La autora confirmó la ejecución y grabación de consultas
con los dos proveedores desde su computador de escritorio. La consulta Clásico es una
demostración estática; no debe confundirse con el flujo real para PDF.
