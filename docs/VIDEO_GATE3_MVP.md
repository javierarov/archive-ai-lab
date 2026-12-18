# Gate 3 · Guion breve para video de Archive AI Lab

**Estado:** pendiente de grabación. **No hay enlace de video publicado en esta entrega.**  
**Repositorio presentado:** https://github.com/javierarov/archive-ai-lab/tree/feature/gate3-preguntale-documentos

## Video de 60 a 90 segundos (propuesta)

**1. Presentación (10–15 s).**  
Mostrar la página `http://127.0.0.1:8088/`. Explicar: «Archive AI Lab es un prototipo para consultar documentos PDF mediante inteligencia artificial y recuperar la evidencia de sus respuestas».

**2. Carga real (15–20 s).**  
Desde Inicio, cargar un PDF público de una o dos páginas. Mostrar la transición automática a Explorar y el mismo archivo en el visor.

**3. Consulta con Gemini o Qwen (30–35 s).**  
Sobre una **infografía pública de SERNATUR**, se observó una respuesta real de Gemini con citas. Para grabar, selecciona **Gemini** y pregunta «¿De qué trata este documento?», siempre que esa prueba funcione nuevamente. Mostrar la barra animada de consulta, la respuesta y sus fuentes. Si Gemini falla por red o latencia, usar **Qwen local** con una pregunta previamente verificada. **Nunca presentar una simulación como respuesta real de IA.**

**4. Arquitectura y límites (15–20 s).**  
Explicar brevemente: interfaz web, FastAPI, Docker, extracción PDF/OCR local y Qwen3.5 mediante Ollama. Reconocer brevemente: «Es un MVP; se validó una consulta real de Gemini, aunque las respuestas, citas y tiempos todavía deben revisarse».

**5. Cierre (5–10 s).**  
Mostrar el repositorio GitHub y resumir: «El prototipo permite pasar del documento a una consulta con IA y revisar las fuentes que sustentan la respuesta».

## Preparación antes de grabar

- Elegir un PDF **público o anonimizado**, nunca certificados personales o información institucional restringida.
- Verificar que Ollama responda desde Docker y que el documento esté cargado.
- Ensayar una pregunta con una respuesta correcta y citas presentes.
- Comprobar que la página mostrada en el visor coincida con la evidencia.
- Evitar desplegar claves, rutas con datos personales o ventanas de trabajo ajenas al video.
- Mantener claridad sobre los modos: **Qwen local** genera, **Sin IA** solo muestra extractos, **Gemini** genera con proveedor externo.
- La barra de consulta es **indeterminada**, no un porcentaje real de inferencia. No afirmar que representa el avance exacto de un modelo.

## Entrega

El enlace del repositorio se encuentra en [ENTREGA_GATE3_SKILLNEST.md](../ENTREGA_GATE3_SKILLNEST.md). El video será evidencia complementaria **solo cuando esté grabado y la plataforma permita adjuntarlo o actualizar la entrega**. No se afirma que exista un video ni que Skillnest lo haya recibido.

La documentación histórica de Gate 3 registra pruebas en modo demo clásico; no deben presentarse como evaluación de exactitud del modelo local.
