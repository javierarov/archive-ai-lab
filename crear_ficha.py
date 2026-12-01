
from pathlib import Path

RUTA = Path("docs/ficha_diseno_funcional.md")

FICHA = """# Ficha de Diseño Funcional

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

## 2. Requisitos y alcance (MVP)

### Requisitos funcionales

- RF-01: [COMPLETAR]
- RF-02: [COMPLETAR]
- RF-03: [COMPLETAR]

### Requisitos no funcionales

- RNF-01: [COMPLETAR]
- RNF-02: [COMPLETAR]

### Alcance

Imprescindible:
[COMPLETAR]

Deseable:
[COMPLETAR]

Fuera de alcance:
[COMPLETAR]

## 3. Arquitectura de la solución

Diagrama: docs/diagrama_arquitectura.png

Modelo:
[COMPLETAR]

Vector store:
[COMPLETAR]

Orquestación:
[COMPLETAR]

Exposición:
[COMPLETAR]

Empaquetado:
[COMPLETAR]

## 4. Criterios de aceptación

[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos

[PENDIENTE: se completa en el Bloque 34]
"""

if RUTA.exists():
    raise SystemExit(
        "La ficha ya existe. "
        "No se sobrescribirá."
    )

RUTA.parent.mkdir(
    parents=True,
    exist_ok=True,
)

RUTA.write_text(
    FICHA,
    encoding="utf-8",
)

print("Ficha creada:", RUTA)
