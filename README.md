# Archive AI Lab

**Miniaplicación Python de extracción de metadatos documentales mediante inteligencia artificial generativa.**

Proyecto desarrollado durante la Especialización en IA Avanzada para Roles Emergentes de Skillnest y Accenture.

## 1. Descripción

Archive AI Lab es una miniaplicación desarrollada en Python que utiliza la API de Google Gemini para analizar textos y extraer información documental estructurada.

Actualmente identifica dos campos:

- `institucion`: nombre de la institución mencionada explícitamente.
- `ciudad`: ciudad mencionada explícitamente.

Cuando alguno de estos datos no aparece en el texto, la aplicación solicita que se represente mediante `null`.

El objetivo es explorar la aplicación de modelos generativos a procesos de descripción documental, manteniendo validaciones y controles básicos.

## 2. Funcionalidades

- Consumo de la API de Gemini mediante solicitudes HTTP.
- Uso de instrucciones de sistema.
- Generación de respuestas JSON estructuradas.
- Validación de entradas y respuestas.
- Manejo de errores HTTP, conexión y tiempo de espera.
- Medición de latencia.
- Registro de tokens utilizados.
- Consulta de tokens de razonamiento.
- Estimación de costos mediante tarifas configurables.
- Protección de credenciales mediante variables de entorno.

## 3. Tecnologías utilizadas

- Python 3.
- Google Gemini API.
- Biblioteca `requests`.
- Biblioteca `python-dotenv`.
- Git y GitHub.
- Visual Studio Code.

## 4. Instalación

### 4.1. Clonar el repositorio

Abrir una terminal y ejecutar:

```bash
git clone https://github.com/javierarov/archive-ai-lab.git
cd archive-ai-lab
```

### 4.2. Crear un entorno virtual

En Windows:

```powershell
python -m venv .venv
```

Activar el entorno:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4.3. Instalar las dependencias

```powershell
python -m pip install -r requirements.txt
```

## 5. Configuración de credenciales

La aplicación requiere una clave de API válida de Google Gemini.

Crear un archivo `.env` en la raíz del proyecto utilizando `.env.example` como referencia.

En Windows:

```powershell
Copy-Item .env.example .env
```

Editar el archivo `.env` y configurar:

```env
GEMINI_API_KEY=TU_CLAVE_API
```

**Importante:** nunca publicar credenciales reales en GitHub.

El archivo `.env` está excluido del control de versiones mediante `.gitignore`.

## 6. Ejecución

Con el entorno virtual activado, ejecutar desde la carpeta principal:

```powershell
python src/consumir_gemini.py
```

La aplicación enviará un texto de ejemplo a Gemini y mostrará el resultado del análisis junto con métricas de ejecución.

## 7. Ejemplo de funcionamiento

Texto de entrada:

> El Museo de Historia Natural inauguró una exposición en Santiago de Chile.

Respuesta esperada:

```json
{
    "institucion": "Museo de Historia Natural",
    "ciudad": "Santiago de Chile"
}
```

Si el texto no menciona una ciudad:

```json
{
    "institucion": "Museo de Historia Natural",
    "ciudad": null
}
```

La respuesta es generada por el modelo y debe revisarse antes de utilizarse como metadato definitivo.

## 8. Validaciones y manejo de errores

La aplicación contempla:

- Validación de textos vacíos o inválidos.
- Comprobación de existencia de la clave de API.
- Control de errores HTTP.
- Control de errores de conexión.
- Control de tiempos de espera.
- Validación del formato JSON.
- Comprobación de campos y tipos de datos.

Estas medidas permiten controlar errores frecuentes sin exponer credenciales.

## 9. Métricas y costos

La aplicación registra:

- Tokens de entrada.
- Tokens de salida.
- Tokens de razonamiento, cuando están disponibles.
- Tokens totales.
- Latencia de la solicitud.

También dispone de una función para estimar costos mediante tarifas configurables.

Las estimaciones no necesariamente representan el importe efectivamente facturado por el proveedor.

## 10. Documentación técnica

La carpeta `docs/` contiene las evidencias del desarrollo.

**Arquitectura:**
- `docs/arquitectura/diagrama_archive_ai_lab.png`
- `docs/arquitectura/diagrama_archive_ai_lab.drawio`

**Decisión técnica:**
- `docs/arquitectura/decision_modelo.md`

**Validación de prompts:**
- `docs/banco_pruebas_prompts.md`

## 11. Limitaciones

La versión actual utiliza textos de ejemplo definidos en el código y requiere conexión a Internet y una clave válida para la API.

La identificación de entidades se limita a instituciones y ciudades.

Aunque se utilizan instrucciones para evitar inferencias, las respuestas generadas por IA pueden contener errores y deben someterse a revisión humana.

Las pruebas iniciales incluyeron cinco casos breves, por lo que sus resultados no representan una evaluación exhaustiva de precisión.

## 12. Estado del proyecto

Versión funcional desarrollada como parte de la preparación para el Gate 1: Habilitación técnica.

Se prevé continuar incorporando pruebas automatizadas, mejoras de configuración y ampliaciones de las funcionalidades documentales.

## 13. Autora

**Javiera Rojas**

Licenciada en Gestión de Información, Bibliotecología y Archivística.

Proyecto de aprendizaje orientado a la integración de inteligencia artificial generativa en procesos de gestión documental.

## Cliente modular de consumo de APIs

Archive AI Lab incorpora un cliente modular para consumir
la API de Gemini, con mecanismos de recuperación ante
errores temporales.

El módulo se encuentra en `src/cliente.py`.

### Funcionalidades

- Clasificación de errores HTTP.
- Gestión de errores de autenticación.
- Reintentos automáticos ante errores temporales.
- Backoff exponencial.
- Límite máximo de espera entre reintentos.
- Registro de tokens consumidos.
- Cálculo de costos estimados por operación.
- Extracción de metadatos documentales en JSON.

### Funciones principales

| Función | Descripción |
|---|---|
| `enviar_peticion()` | Realiza solicitudes HTTP a Gemini. |
| `con_reintento()` | Gestiona reintentos y backoff exponencial. |
| `registrar_costo()` | Registra tokens y costos estimados. |
| `consultar_modelo()` | Coordina el procesamiento completo. |

### Ejemplo de uso

Desde la raíz del proyecto, con el entorno virtual
activado y GEMINI_API_KEY configurada:

```python
# Ejecutar desde la raíz con PYTHONPATH=src
from cliente import consultar_modelo

resultado = consultar_modelo(
    "El Museo de Historia Natural se encuentra en Santiago de Chile."
)

print(resultado)
```

La función devuelve los metadatos extraídos cuando la
solicitud y la validación se completan correctamente.

### Pruebas automatizadas

Las pruebas se encuentran en:

`tests/test_cliente.py`

Para instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

Para ejecutar todas las pruebas:

```bash
python -m pytest -v
```

La batería inicial contiene 30 casos que comprueban:

- Respuestas HTTP exitosas.
- Errores de autenticación.
- Errores temporales y permanentes.
- Reintentos y agotamiento de intentos.
- Backoff exponencial y límites de espera.
- Registro de tokens y costos.
- Integración de consultas mediante mocks.

Las pruebas utilizan respuestas simuladas y no requieren
realizar solicitudes reales a Gemini.

### Consideraciones

Los costos calculados utilizan tarifas de ejemplo y no
representan necesariamente la facturación del proveedor.

El historial de consumo se conserva en memoria durante
la ejecución del programa.

Los resultados de las pruebas automatizadas no garantizan
la disponibilidad del servicio externo.
## Gate 2 - Integracion y orquestacion RAG

El Gate 2 integra recuperacion documental,
generacion de respuestas con citas, observabilidad,
filtrado de contexto y supervision humana.

### Requisitos

- Python 3.10 o superior.
- Entorno virtual.
- Dependencias de requirements.txt.
- Clave Gemini para consultas reales.
- Indice ChromaDB persistente.

### Instalacion

Desde la raiz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Copiar .env.example a .env y configurar
GEMINI_API_KEY.

Nunca publicar la clave API.

### Indice persistente

El directorio vectorstore/ no se incluye
en GitHub.

Si se instala el proyecto desde cero,
se puede construir el indice con:

```powershell
python -m src.indexar_corpus_bloque24
```

Esta operacion requiere una clave API valida
y puede consumir cuota de embeddings.

Antes de indexar, comprobar si el indice existe.
No reconstruirlo si ya contiene documentos.

### Verificar el indice

```powershell
python -c "from src.recuperacion_bloque26 import verificar_indice; print(verificar_indice())"
```

### Ejecutar el servicio RAG

Modo de demostracion, sin llamadas externas:

```powershell
python servicio_rag.py --modo demo
```

Modo real, con Gemini:

```powershell
python servicio_rag.py --modo real
```

### Ejecutar supervision humana

Modo de demostracion:

```powershell
python gate2_supervision_servicio.py --modo demo
```

Modo real:

```powershell
python gate2_supervision_servicio.py --modo real
```

El flujo se detiene y solicita una decision.
La respuesta s autoriza la consulta.
La respuesta n impide su ejecucion.

### Pruebas

```powershell
python -m pytest tests/test_gate2.py -v
python -m pytest tests/test_gate2_supervision_servicio.py -v
python -m pytest -q
```

### Documentacion

- docs/gate2_ensayo_real.md
- docs/gate2_checklist.md
- docs/gobernanza_prompts_bloque32.md
- docs/observabilidad_seguridad_bloque31.md

### Limitaciones

La supervision del Gate 2 se aplica al
punto de entrada gate2_supervision_servicio.py.

El acceso directo a servicio_rag.py no
requiere aprobacion humana.

El sistema es un laboratorio educativo,
no una implementacion de produccion.


<!-- BLOQUE38_COMPOSE_INICIO -->
## Despliegue integrado: Docker Compose (Bloque 38)

### Requisitos

Docker Desktop con motor Linux activo y Docker Compose. Los puertos locales 8765 y 8088 deben estar libres.
El arranque de demostración no requiere clave Gemini ni llamadas externas al modelo.

### Configuración

Desde la raíz del repositorio, crea el archivo de variables locales:

```powershell
Copy-Item .env.example .env
```

En `.env`, establece `ARCHIVE_AI_MODO=demo` (modo simulado). No publiques ese archivo en Git.
Para el modo real, configura una clave Gemini válida y un índice ChromaDB en `vectorstore/bloque24`;
el índice se monta desde el equipo local en `/app/vectorstore`. No está incluido en GitHub.

### Cómo arrancar

```powershell
docker compose up -d --build --wait --wait-timeout 120
```

### Cómo comprobar el funcionamiento

- API y documentación Swagger: http://127.0.0.1:8765/docs
- Endpoint de salud: http://127.0.0.1:8765/salud
- Interfaz documental: http://127.0.0.1:8088/
- Estado: `docker compose ps` (ambos servicios deberían estar `healthy`).

```powershell
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py
python verificar_stack.py
python verificar_entrega.py
```

`verificar_entrega.py` exige una revisión cruzada real en `docs/verificacion_cruzada.md`;
no puede aprobarse mientras esa evidencia siga pendiente.

### Cómo detener

```powershell
docker compose down
```

No uses `down -v` si deseas conservar los registros de auditoría del volumen Docker.

### Problemas frecuentes

- Si Docker no responde: abre Docker Desktop y confirma que el motor esté activo.
- Si un puerto está ocupado: detén el proceso que lo utiliza antes de iniciar Compose.
- Si no funciona el modo real: confirma primero la clave de Gemini y el índice local.
- Si la interfaz no puede conectarse a la API: revisa `docker compose ps` y `docker compose logs api`.

### Limitaciones

El modo demo utiliza documentos y respuestas simulados. Las pruebas en demo **no acreditan**
la calidad de recuperación semántica ni la disponibilidad de Gemini en modo real.
Los secretos se inyectan al ejecutar los contenedores; no van dentro de las imágenes.
<!-- BLOQUE38_COMPOSE_FIN -->
