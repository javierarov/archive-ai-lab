# Ficha de Diseño Funcional

Proyecto: Archive AI Lab
Unidad: 3.1
Estado: Diseño inicial

## 1. Problema de negocio

Los responsables de colecciones documentales
necesitan localizar información confiable
en documentos de referencia dispersos.

Actualmente, la búsqueda puede exigir revisar
manualmente varios archivos y verificar de
qué documento procede cada respuesta.

Para dimensionar el problema, se utilizará
un escenario de referencia de 20 consultas
semanales, con una duración estimada de
10 minutos por consulta. Estas cifras son
supuestos iniciales, no mediciones reales.

El objetivo es reducir el tiempo de consulta
y facilitar la identificación de las fuentes,
evaluando el resultado con preguntas de prueba.


## 2. Requerimientos y alcance (MVP)

### Requisitos funcionales

- RF-01: El servicio recibe una pregunta mediante HTTP y devuelve una respuesta JSON válida en 10 de 10 consultas de prueba.

- RF-02: Al menos 8 de 10 respuestas a preguntas cubiertas por el corpus incluyen una cita documental correcta y una fuente identificable.

- RF-03: El sistema se abstiene de generar respuestas sin respaldo cuando no existe contexto seguro o suficiente, superando 3 de 3 pruebas negativas.

- RF-04: El flujo supervisado permite aprobar o rechazar una consulta antes de ejecutarla, superando 2 de 2 pruebas de decisión.

- RF-05: El sistema consulta documentos de un repositorio institucional externo y devuelve una referencia identificable en una prueba de integración.

### Requisitos no funcionales

- RNF-01: Al menos 9 de 10 consultas responden en menos de 15 segundos en un entorno de prueba con condiciones de red y modelo registradas.

- RNF-02: En 10 de 10 consultas de prueba, los registros estructurados no contienen preguntas completas ni contenido documental bruto.

- RNF-03: El servicio se inicia en menos de 10 minutos mediante Docker, siguiendo las instrucciones del README en un equipo de prueba con Docker instalado y el índice documental disponible.



### Alcance

Imprescindible: RF-01, RF-02, RF-03

Deseable: RF-04

Fuera de alcance: RF-05 (requiere acceso a un repositorio institucional externo que no está disponible en el entorno de pruebas).

El MVP incluirá un servicio HTTP mediante FastAPI, recuperación documental con Chroma, generación con Gemini, validación de citas y empaquetado mediante Docker.

La integración de la supervisión humana en la API será una mejora deseable.

No se desarrollarán interfaces web completas, autenticación institucional ni integraciones con repositorios externos reales.



## 3. Arquitectura de la solución

**Diagrama:** `docs/diagrama_arquitectura.png`

**Modelo: Gemini.** Se utilizará mediante API para generar respuestas documentales basadas en los fragmentos recuperados, manteniendo las credenciales fuera del código fuente.

**Vector store: Chroma.** Se reutilizará el índice vectorial persistente del Módulo 2 para recuperar fragmentos documentales relevantes, conservando sus datos mediante un volumen externo.

**Orquestación: Orquestación RAG.** Se reutilizará el flujo desarrollado en Python y LangChain para recuperar documentos, filtrar contenido sospechoso, generar respuestas y verificar citas. La supervisión con LangGraph se mantendrá como una capacidad adicional.

**Exposición: FastAPI.** Se desarrollará un servicio HTTP con el endpoint `POST /consultar`, que recibirá preguntas y devolverá respuestas JSON con referencias documentales.

**Empaquetado: Docker.** El servicio FastAPI y la Orquestación RAG se ejecutarán dentro de un contenedor, con el índice Chroma montado como volumen y las credenciales suministradas mediante variables de entorno.

## 4. Criterios de aceptación

[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos

[PENDIENTE: se completa en el Bloque 34]
