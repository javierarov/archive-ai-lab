# Defensa técnica · Gate 3 · Archive AI Lab

Duración prevista: **8 minutos**. Velocidad de referencia: 130 palabras por minuto. La demostración incluye tiempo de teclado y observación de resultados; **no es una grabación ni una validación de Gemini real**.

## 1. Problema (1 min)

Los archivos documentales reúnen información en múltiples documentos, y responder una pregunta puede exigir revisar varias fuentes antes de citar la evidencia correcta. Archive AI Lab explora cómo hacer esa consulta más trazable. La ficha funcional usó un escenario de veinte consultas semanales y diez minutos por búsqueda, pero esos números son **supuestos de diseño**, no mediciones de una institución. El objetivo del prototipo es recibir preguntas mediante HTTP, recuperar fragmentos y devolver una respuesta acompañada de citas verificables. Si no existe contexto seguro, debe abstenerse. Es un laboratorio educativo: no toma decisiones archivísticas definitivas ni reemplaza una revisión profesional.

## 2. Arquitectura (2 min)

El sistema integra una API FastAPI y una interfaz independiente, desplegadas en dos contenedores mediante Docker Compose. La interfaz envía las preguntas a `POST /consultar`, mientras `GET /salud` comprueba la disponibilidad. La ruta recibe una pregunta entre tres y quinientos caracteres, y devuelve estado, respuesta y fuentes. Esta separación responde a la decisión D-02.

El flujo pasa por recuperación de documentos, filtrado de fragmentos sospechosos, generación y comprobación de citas. La decisión D-03 añade un control limitado de años y porcentajes sin respaldo. La decisión D-04 minimiza el texto conservado en auditoría. La decisión D-01 distingue dos modos: **demo**, con recuperador y generador simulados, y **real**, que requiere índice ChromaDB y un modelo Gemini disponible. La integración de LangGraph con supervisión humana se probó en un flujo anterior, pero esa aprobación todavía no es obligatoria en la API general, como registra D-05.

La documentación de la API se genera mediante ejemplos HTTP ejecutados en memoria, según D-06. Los resultados que mostraré hoy acreditan los contenedores y controles del modo demo. No acreditan precisión semántica real de ChromaDB, seguridad universal ni exactitud factual del modelo Gemini.

## 3. Riesgos y límites (2 min)

La matriz reúne **9 riesgos** y **8 limitaciones** conocidas, con mitigaciones y riesgos residuales. Los tres riesgos con residual más alto son R-01, inyección indirecta en documentos; R-03, afirmaciones no respaldadas por una cita; y R-06, acceso directo a la API sin autorización humana previa. Los tres siguen siendo importantes incluso después de aplicar controles.

La limitación LIM-01 reconoce que una afirmación cualitativa inventada puede pasar si lleva una cita existente. LIM-02 advierte que algunas cifras escritas con palabras también pueden evadir el detector. LIM-03 cubre instrucciones de inyección ofuscadas, y LIM-04 recuerda que los filtros pueden descartar documentos legítimos por falso positivo. LIM-05 registra la supervisión no obligatoria en la API directa.

También mantenemos LIM-06 sobre registros históricos no auditados, LIM-07 sobre la cobertura limitada del escaneo de secretos y LIM-08 sobre la diferencia entre resultados simulados y reales. Estos son riesgos documentados, no certificaciones de que el sistema sea seguro para producción. Las **6 decisiones** de arquitectura explican por qué se eligieron los mecanismos actuales y qué costo tienen. La prueba de transferencia a otra persona permanece pendiente: el ensayo automático de instalación no la reemplaza.

## 4. Demo (2 min)

La demostración usa Docker Compose en modo demo con servicios HTTP reales y datos sintéticos. Ejecutaré, en este orden:

- PASO-1 Salud de la API
- PASO-2 Interfaz documental
- PASO-3 Pregunta web con fuente
- PASO-4 Consulta API con cita
- PASO-5 Abstencion sin contexto
- PASO-6 Entrada invalida
- PASO-7 Solicitud de credencial

Los resultados y las peticiones verificadas se guardan en `docs/demo_respaldo.md` para documentar el ensayo previo. El respaldo nunca debe presentarse como si la demostración estuviera ocurriendo en vivo.

## 5. Cierre (1 min)

Archive AI Lab entrega una ruta completa desde la pregunta documental hasta una respuesta con referencia, usando una interfaz web, una API, controles de entrada y salida, y despliegue con Docker. Se probaron casos válidos, inválidos, extremos y de seguridad, y la instalación se reprodujo en un clon limpio. La principal lección es no confundir que una API responda con que su contenido sea verdadero.

El siguiente paso sería evaluar un corpus documental autorizado con ChromaDB y Gemini reales, contrastar manualmente las citas y conectar la supervisión humana directamente al servicio. Antes de utilizar información institucional también habría que revisar autenticación, retención, permisos y falsos positivos. Presento el alcance con sus evidencias y con lo que todavía no está probado.

## Diapositivas

| Número | Sección | Evidencia visual |
|---|---|---|
| 1 | Problema | Ficha de diseño y supuesto de consultas |
| 2 | Arquitectura | Dos contenedores, API y flujo RAG |
| 3 | Arquitectura | Decisiones D-01 a D-06 y límites del demo |
| 4 | Riesgos | R-01, R-03, R-06 y limitaciones residuales |
| 5 | Demo | Siete peticiones contra servicios HTTP del modo demo |
| 6 | Cierre | Validaciones, transferencia pendiente y próximos controles |
