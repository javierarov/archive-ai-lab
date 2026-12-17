# Diario de fricción documental · Bloque 44

**Método:** revisión estática del README existente antes del Bloque 44, contrastado con los archivos `compose.yaml`, `.env.example`, `Dockerfile`, `servicio/main.py` y los resultados de los bloques 39 a 43. **No es una prueba de usuario externo** ni debe presentarse como tal.

| ID | Fricción observada en la documentación previa | Sección necesaria | Corrección propuesta |
|---|---|---|---|
| F-01 | La portada aún presentaba exclusivamente la extracción de dos metadatos del Gate 1. | Descripción | Presentar API RAG y ejemplos de respuesta actuales. |
| F-02 | Las capacidades de interfaz web no figuraban en la descripción principal. | Descripción | Describir interfaz y API como componentes separados. |
| F-03 | Se afirmaba que una clave Gemini era obligatoria incluso al demostrar el modo demo. | Configuración | Distinguir variables secretas y de configuración. |
| F-04 | Las dependencias de desarrollo no figuraban en la instalación principal. | Instalación | Agregar `requirements-dev.txt` con entorno virtual. |
| F-05 | Las instrucciones de instalación estaban repetidas y mezclaban etapas históricas. | Instalación | Proporcionar secuencia central por sistema operativo. |
| F-06 | Se citaban versiones antiguas de Python en capítulos anteriores. | Requisitos | Concordar Python 3.11 de la imagen y el mínimo local. |
| F-07 | Los puertos Compose estaban al final, sin acceso rápido desde la portada. | Cómo arrancar | Documentar 8765, 8088 y comandos Docker. |
| F-08 | No había explicación principal del contrato actual `POST /consultar`. | Cómo comprobar | Documentar JSON, 3–500 caracteres y salud. |
| F-09 | El README enumeraba pruebas iniciales, pero no las matrices de QA recientes. | Pruebas | Enlazar las evidencias y sus verificadores. |
| F-10 | No se describía la estructura actual de contenedores y módulos. | Estructura | Enumerar carpetas de responsabilidades. |
| F-11 | Faltaba distinguir decisiones técnicas frente a requisitos funcionales. | Decisiones | Explicar modo demo, separación de servicios y citas. |
| F-12 | Faltaban instrucciones de diagnóstico de las abstenciones y fallos de modo real. | Problemas frecuentes | Añadir causas habituales y límites declarados. |

El diario documenta doce puntos detectados revisando artefactos. La claridad real para una persona recién incorporada requiere todavía una lectura independiente.
