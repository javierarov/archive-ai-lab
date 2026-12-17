# Archive AI Lab

**Laboratorio educativo de consulta documental asistida por IA**, con FastAPI, recuperación RAG, referencias verificables, filtros de contexto y una interfaz web. Desarrollado para la Especialización en IA Avanzada para Roles Emergentes de Skillnest y Accenture.

## Nueva experiencia: Pregúntale a tus documentos (MVP experimental)

**¿Tienes un PDF, incluso escaneado, y quieres consultarlo con IA?** Abre **http://127.0.0.1:8088/explorar** después de levantar Docker Compose.

La pantalla prioriza **PDF reales de hasta 10 MB y 15 páginas**, además de TXT/MD. El sistema recupera texto directamente o usa **OCR local Tesseract** en páginas escaneadas, y mantiene el PDF visible junto a las preguntas. Si configuras `GEMINI_API_KEY` en tu `.env` local y reconstruyes Docker, **Gemini queda activado** para responder con citas del documento seleccionado. Sin clave se muestran extractos textuales, no respuestas de IA. Los ejemplos ficticios siguen disponibles, pero no se cargan automáticamente. La calidad real del OCR y de Gemini **requiere comprobación humana**, y los fragmentos usados por Gemini se envían al proveedor. No uses documentos sensibles.

Para verificar que la carga funciona con PDF reales, ejecuta `python verificar_pdf_mvp.py` después de iniciar los dos contenedores; comprobará 12 operaciones reales sobre tres PDF generados a partir del mismo contenido. La interfaz permite limpiar la sesión antes de cargar un documento propio. Para OCR, usa la ruta de prueba manual con un escaneo sin información personal.

Esta pantalla nueva es independiente del laboratorio clásico de abajo. **Guía, endpoints, límites y pruebas:** [MVP_DOCUMENTOS](docs/MVP_DOCUMENTOS.md).

## Descripción

El servicio permite formular preguntas sobre un conjunto documental y recibir una respuesta con fuentes, o una abstención cuando el contexto no es suficiente. Ofrece:

- `GET /salud`: comprueba que la API está disponible; devuelve `{"estado":"ok"}`.
- `POST /consultar`: recibe una pregunta documental JSON y devuelve `estado`, `respuesta` y `fuentes`.
- Interfaz web: formulario para consultas, que reenvía la solicitud a la API.

Ejemplo de petición: `{"pregunta":"¿Qué metadatos identifican un documento?"}`. El campo `pregunta` es obligatorio, de tipo texto y de **3 a 500 caracteres**. La API distingue respuestas documentadas (`completado`), abstenciones (`sin_contexto_seguro`, `sin_citas_verificables`) y errores HTTP. El modo demo usa documentos y respuestas simulados.

## Requisitos

- Git y Docker Desktop con Docker Compose para la ejecución integrada.
- Puertos locales **8765** (API) y **8088** (interfaz) disponibles. Ambos se exponen únicamente en `127.0.0.1`.
- **Python 3.11 o superior** para desarrollo y pruebas. La imagen de la API utiliza **Python 3.11**.
- Archivo `requirements-dev.txt` para las dependencias de pruebas. No hace falta una clave Gemini para el modo demo.

## Instalación

Desde una terminal, clona el repositorio con `git clone https://github.com/javierarov/archive-ai-lab.git` y entra a su raíz con `cd archive-ai-lab`. Los comandos siguientes se ejecutan desde la raíz donde están `compose.yaml` y `requirements-dev.txt`.

En **Windows PowerShell**:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

En **Linux/macOS**:

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements-dev.txt
```

Si Windows no reconoce `python`, comprueba los intérpretes con `py -0p`. No es necesario activar el entorno si usas la ruta explícita a su Python.

## Configuración

Copia `.env.example` a `.env` únicamente si necesitas cambiar valores predeterminados. En PowerShell: `Copy-Item .env.example .env`. No publiques `.env` ni claves.

| Variable | Naturaleza | Uso |
|---|---|---|
| `ARCHIVE_AI_MODO` | (configuracion) | `demo` usa recuperación y generación simuladas; `real` usa ChromaDB y Gemini. Compose inicia en demo por defecto. |
| `API_PORT` | (configuracion) | Puerto local de la API, por defecto 8765. |
| `INTERFAZ_PORT` | (configuracion) | Puerto local de la interfaz, por defecto 8088. |
| `GEMINI_MODEL` | (configuracion) | Identificador del modelo real; la demostración no lo consulta. |
| `GEMINI_API_KEY` | (secreto) | Clave necesaria para invocar Gemini en modo real; déjala sin configurar en la demostración. |

**Modo real del endpoint histórico `/consultar`, optativo**: además de credenciales, requiere un índice ChromaDB compatible en `vectorstore/bloque24`, que no se incluye en Git. La creación o reconstrucción de embeddings puede consumir cuota; no la ejecutes salvo que sea necesario. El modo demo **no necesita clave ni índice**. El directorio `vectorstore/` se monta en lectura en el contenedor. **Para `/explorar` no hace falta crear ningún índice ChromaDB**: basta con una clave Gemini válida para habilitar respuestas con IA; el OCR funciona sin ella.

## Cómo arrancar

**Opción recomendada: integración con Docker Compose.** En la raíz del repositorio:

```powershell
docker compose up -d --build --wait --wait-timeout 120
```

El arranque pone en marcha la API y la interfaz. Para detenerlos, utiliza `docker compose down`. Evita `down -v` si quieres conservar el volumen de auditoría.

**Opción local sin Docker, solo API en modo demo**, para comprobar un clon limpio. En **Windows PowerShell**:

```powershell
$env:ARCHIVE_AI_MODO="demo"
.\.venv\Scripts\python.exe -m uvicorn servicio.main:app --host 127.0.0.1 --port 9876
```

En **Linux/macOS**:

```bash
ARCHIVE_AI_MODO=demo ./.venv/bin/python -m uvicorn servicio.main:app --host 127.0.0.1 --port 9876
```

La API local se expone en `http://127.0.0.1:9876`; este puerto es **solo para desarrollo**, no pertenece a Compose.

## Cómo comprobar

Con Compose activo, abre la interfaz en http://127.0.0.1:8088/ y la documentación de la API en http://127.0.0.1:8765/docs. La salud de la API está en http://127.0.0.1:8765/salud.

```powershell
docker compose ps
```

Ambos contenedores deben aparecer como `healthy`. Realiza una consulta desde el formulario web con «¿Qué metadatos identifican un documento?». En modo demo deberías recibir el estado `completado` con una referencia documental `RAG-001` y cita `[1]`. Una consulta fuera de alcance debe abstenerse.

También puedes validar toda la composición con el script incluido:

```powershell
python verificar_stack.py
```

Ese script comprueba la pila en los puertos configurados. Para comprobar la API local sin Docker, utiliza http://127.0.0.1:9876/salud y http://127.0.0.1:9876/docs.

## Pruebas

Las pruebas automatizadas usan simulaciones y dobles; **no garantizan la calidad real de Gemini**. Desde un entorno con `requirements-dev.txt` instalado:

```powershell
python -m pytest -q
python verificar_ejecucion.py
python verificar_matriz.py
python verificar_mitigaciones_b43.py
python verificar_riesgos.py
```

`verificar_ejecucion.py` requiere **ambos contenedores activos**; los otros verificadores citados pueden ejecutarse con servicios simulados. Se han incluido pruebas de integración, límites de entrada, ataques documentales, fundamentación y riesgos residuales. Los resultados históricos se guardan en `docs/registro_ejecucion.md`, `docs/matriz_pruebas.md`, `docs/registro_alucinaciones.md` y `docs/matriz_riesgos.md`.

## Decisiones

1. **Demo explícita por defecto en Compose.** Garantiza una demostración sin costos de API ni credenciales. Costo: no representa recuperación semántica ni comportamiento generativo real.
2. **API y formulario separados.** La interfaz no conoce la clave ni el motor de búsqueda; permite probar flujos HTTP reales. Costo: dos contenedores y diagnóstico de comunicación entre ellos.
3. **Respuestas vinculadas a fuentes y abstención.** Se rechazan citas inexistentes, documentos sospechosos y algunos años o porcentajes no respaldados. Costo: falsos positivos y limitaciones para detectar afirmaciones cualitativas o cifras en palabras.
4. **Auditoría minimizada.** Se registran eventos, longitudes, conteos y huellas, en vez de copiar preguntas y documentos. Costo: depuración menos detallada; los registros antiguos requieren una evaluación de retención propia.

Las decisiones vigentes **D-01, D-02, D-03, D-04, D-05 y D-06**, con su contexto, alternativas y costo, se desarrollan en `docs/decisiones.md`. La referencia de endpoints generada desde OpenAPI y peticiones ejecutadas está en `docs/api.md`. Para regenerarla: `python generar_api_md.py`; para comprobar vigencia: `python generar_api_md.py --comprobar`.

## Estructura

- `servicio/`: API FastAPI, contrato de entrada/salida y enrutamiento.
- `interfaz/`: interfaz web independiente y su contenedor.
- `src/`: procesamiento documental, integración, observabilidad y controles.
- `servicio_rag.py`: flujo RAG compartido entre demo y modo real.
- `tests/`: pruebas de componentes, HTTP y regresión.
- `docs/`: ficha funcional, arquitectura, registros, matrices de pruebas y riesgos.
- `compose.yaml` y `Dockerfile`: orquestación y construcción de contenedores.
- `escenarios.py` y `matriz_pruebas.py`: casos reproducibles.
- `verificar_readme.py` y `probar_en_frio.py`: comprobación de documentación y clonación limpia del Bloque 44.

## Limitaciones

El modo demo devuelve textos y fuentes predefinidos, y sus tokens son sintéticos. **No se validaron** calidad de embeddings, recuperación ChromaDB, precisión factual de Gemini ni seguridad de un servicio productivo. Los controles por patrones pueden descartar documentos legítimos o no detectar una inyección reformulada. La comprobación de cifras solo cubre patrones limitados; una cita existente no garantiza que una afirmación sea verdadera.

La supervisión humana de Gate 2 está disponible en su entrada específica, pero **no es obligatoria al llamar directamente a la API**. No hay autenticación institucional ni integración con repositorios institucionales externos. El uso con documentos personales o sensibles requiere controles adicionales, revisión humana y definición de retención. Estas limitaciones se documentan en `docs/matriz_riesgos.md`.

Los límites **LIM-01, LIM-02, LIM-03, LIM-04, LIM-05, LIM-06, LIM-07 y LIM-08**, con su origen, riesgo, efecto y decisión de seguimiento, figuran en `docs/limitaciones.md`. Esta documentación no sustituye la prueba de transferencia de otra persona; su registro se genera al realizar el ejercicio.

## Problemas frecuentes

- **No arranca Docker**: confirma que Docker Desktop esté abierto y revisa `docker compose ps`.
- **Puerto ocupado**: libera 8765 o 8088, o configura `API_PORT` y `INTERFAZ_PORT` en el entorno local.
- **La interfaz no responde**: consulta `docker compose logs api` y `docker compose logs interfaz`.
- **Error de paquete Python**: instala `requirements-dev.txt` con el Python del mismo entorno virtual utilizado para las pruebas.
- **No hay contexto o aparece abstención**: en demo, una pregunta fuera del pequeño vocabulario es normal; no implica que ChromaDB haya fallado.
- **El modo real falla**: verifica credenciales e índice local; no cambies a modo real para superar una prueba del demo.
- **Aparecen advertencias de LangChain o ChromaDB**: son deprecaciones observadas en las pruebas, no errores por sí solas.

## Trazabilidad y autoría

Archive AI Lab es un proyecto educativo de aprendizaje progresivo. Para resultados medidos, consulta los registros enlazados en «Pruebas», en vez de asumir que las cifras permanecen constantes después de cada cambio de código. Los datos sintéticos y el modo demo no autorizan catalogación automática sin revisión humana.
