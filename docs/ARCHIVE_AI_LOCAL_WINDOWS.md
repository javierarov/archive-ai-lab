# Archive AI Lab en Windows sin Docker

Esta edición corre completamente en tu PC de escritorio, sin escritorio remoto.
La API y la interfaz utilizan Python directamente. Ideal para grabar Chrome con OBS.

## Preparación

- Windows 11 con Python 3.11 (recomendado; también admite 3.12 y 3.13).
- Internet en la primera ejecución para instalar paquetes Python.
- Si quieres Qwen local: instalar Ollama desde https://ollama.com/download y
  ejecutar en PowerShell: ollama pull qwen3.5:4b-q4_K_M
- Si quieres Gemini: crear un archivo .env privado en la raíz del proyecto
  con GEMINI_API_KEY y mantener GEMINI_MODEL=gemini-3.8-flash.
  La clave del computador remoto NO se publica en GitHub y NO se copia sola.
- Tesseract es opcional para PDF digitales con texto seleccionable. Si quieres
  procesar escaneos, instala Tesseract Windows con idiomas spa y eng:
  https://github.com/tesseract-ocr/tessdoc/blob/main/Installation.md

## Cómo instalar en tu PC de escritorio

1. Descargar la rama de GitHub:
   https://github.com/javierarov/archive-ai-lab/tree/feature/gate3-preguntale-documentos

   Con Git instalado, desde PowerShell:

       git clone --branch feature/gate3-preguntale-documentos --single-branch https://github.com/javierarov/archive-ai-lab.git

   Alternativamente, seleccionar la rama en GitHub y usar Code > Download ZIP.
2. Abrir la carpeta descargada y hacer doble clic en Iniciar_Archive_AI_Local.cmd.
3. La primera vez creará .venv-local e instalará requirements-local.txt.
4. Se abrirán dos servicios locales y Chrome mostrará http://127.0.0.1:8088/
5. Conservar abierta la ventana principal del lanzador durante la grabación.
   Para apagar, pulsa ENTER en la ventana del lanzador.

NO necesitas Docker. Todo se escucha exclusivamente en 127.0.0.1.
API: puerto 8765. Interfaz: puerto 8088.
Ollama Windows: http://127.0.0.1:11434 (no host.docker.internal).

## Gemini en tu computador local

La clave usada en el equipo remoto está excluida de GitHub por seguridad.
Para habilitar Gemini, copia .env.example como .env, edita
GEMINI_API_KEY=tu_clave_aqui y coloca allí tu clave verdadera de manera
privada. No incluyas .env en capturas, videos, commits o mensajes.
Después, reinicia el iniciador. Gemini envía fragmentos de los PDF a Google;
Qwen local no envía contenido a Gemini.

## Funciones y límites

- Inicio -> Explorar, PDF en visor, preguntas, progreso animado, respuesta y citas.
- PDF digital con pypdf, hasta 10 MB y 15 páginas, tres documentos por sesión.
- OCR con Tesseract si los archivos están escaneados y OCR está instalado.
- Qwen mediante Ollama en el mismo computador; Gemini optativo por API.
- Sin IA: lectura extractiva de fragmentos reales.
- Clásico: pequeña demostración estática de metadatos y clasificación.
  Para responder sobre PDF cargados, utiliza Explorar.
- Los documentos se almacenan solo en memoria hasta cerrar la API.
  Los PDF anteriores del computador remoto no se transfieren automáticamente.

## Solucionar problemas

- Python no encontrado: instala 3.11 desde https://www.python.org/downloads/
- Falta Qwen: ejecuta ollama list, instala modelo con ollama pull.
- Gemini deshabilitado: comprueba .env y reinicia.
- Escaneos sin texto: instala Tesseract con paquetes español e inglés.
  La edición intenta detectar Tesseract en la carpeta Program Files.
- No abre el sitio: comprueba puertos 8765 y 8088 y errores en las ventanas.
- OBS: captura directamente la ventana de Chrome local, ya sin compresión remota.

## Pruebas opcionales

Ejecuta desde la carpeta del repositorio con otra ventana PowerShell:

    Invoke-RestMethod http://127.0.0.1:8765/salud
    Invoke-RestMethod http://127.0.0.1:8088/salud

Ambos responden estado: ok.

Pruebas automatizadas del modo local (se instalan dependencias de pruebas aparte):

    .\.venv-local\Scripts\python.exe -m pip install pytest httpx
    .\.venv-local\Scripts\python.exe -m pytest tests/parciales/test_modo_windows_local.py -q
