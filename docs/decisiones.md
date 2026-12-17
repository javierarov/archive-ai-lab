# Decisiones de arquitectura · Archive AI Lab

Cada decisión indica qué se eligió, qué alternativa se descartó y cuál es el costo. No representa una certificación de seguridad o precisión de la IA real.

## D-01 Modo demo explícito para pruebas reproducibles

- **Estado:** vigente
- **Contexto:** La conexión a Gemini y al índice ChromaDB no puede ser una condición para ejecutar pruebas repetibles y documentadas.
- **Decisión:** Docker Compose usa modo demo por defecto, con recuperador y generador simulados. La ejecución real se identifica por separado.
- **Alternativas descartadas:** Pedir credenciales en todas las pruebas o activar un respaldo invisible cuando falla el modelo real. Ambas opciones dificultan la verificación y ocultan lo probado.
- **Costo:** Las cifras del modo demo no prueban precisión semántica, disponibilidad de Gemini ni funcionamiento de un repositorio institucional real.

## D-02 Separar API e interfaz

- **Estado:** vigente
- **Contexto:** La interfaz de consulta debe permitir probar un flujo HTTP real sin incorporar credenciales ni lógica de recuperación documental.
- **Decisión:** Mantener dos contenedores, una API FastAPI con `POST /consultar` y una interfaz web independiente.
- **Alternativas descartadas:** Un único servicio monolítico o una interfaz que invoque directamente a Gemini. Se descartaron por acoplamiento y por exposición de responsabilidades.
- **Costo:** Aumenta la configuración del entorno y obliga a comprobar la salud y comunicación de ambos servicios.

## D-03 Validar citas, filtrar contexto y controlar cifras

- **Estado:** vigente
- **Contexto:** Las fuentes recuperadas pueden contener instrucciones maliciosas, y una cita existente no garantiza que la respuesta sea verdadera.
- **Decisión:** Filtrar patrones sospechosos, rechazar identificadores de citas inexistentes y bloquear ciertos años y porcentajes ausentes del contexto.
- **Alternativas descartadas:** Confiar solo en el prompt del modelo o asumir que cualquier respuesta con referencia está fundamentada. No son controles suficientes.
- **Costo:** La regla puede descartar documentos legítimos y no detecta todas las afirmaciones cualitativas, cifras en palabras ni inyecciones ofuscadas.

## D-04 Minimización de datos en la auditoría

- **Estado:** vigente
- **Contexto:** Las preguntas y los documentos pueden contener información privada, mientras que la trazabilidad exige saber qué ocurrió en cada ejecución.
- **Decisión:** Registrar identificadores de trazas, estados, latencias y conteos en vez de copiar los textos completos de la consulta o del documento.
- **Alternativas descartadas:** Registrar preguntas y fragmentos íntegros para facilitar el diagnóstico. Se descartó por los riesgos de confidencialidad y retención.
- **Costo:** La depuración exige reproducir algunos errores; además, los registros históricos requieren su propia auditoría y política de retención.

## D-05 Mantener la supervisión humana separada de la API pública del laboratorio

- **Estado:** vigente
- **Contexto:** El flujo del Gate 2 incorporó aprobación humana, pero el endpoint general de la API no obliga a pasar por ese punto de control.
- **Decisión:** Declarar explícitamente esa separación y limitar el uso directo de la API al laboratorio educativo sin datos institucionales sensibles.
- **Alternativas descartadas:** Afirmar que toda consulta pasa por aprobación humana o bloquear la API para reproducir únicamente el flujo de Gate 2.
- **Costo:** La API directa permite consultas sin autorización previa; antes de un despliegue institucional es necesario integrar controles de acceso y supervisión.

## D-06 Documentar la API mediante ejemplos ejecutados

- **Estado:** vigente
- **Contexto:** Los ejemplos manuales pueden desactualizarse cuando cambian la validación, los mensajes de error o el contrato HTTP.
- **Decisión:** Generar `docs/api.md` usando OpenAPI y peticiones reales en memoria contra el modo demo; comprobar la vigencia mediante una comparación reproducible.
- **Alternativas descartadas:** Escribir respuestas de muestra a mano o depender únicamente de Swagger. Ninguna opción conserva ejemplos narrados y verificados a la vez.
- **Costo:** Cada modificación del contrato obliga a regenerar el documento y revisar que los ejemplos sigan siendo representativos.
