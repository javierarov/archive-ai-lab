"""Rúbrica de trabajo para el Gate 3.

Pesos del curso: 100 puntos, exigencia 60. Los no compensables
son criterios PROPUESTOS en el material y requieren confirmación del evaluador.
El cálculo automático es diagnóstico, no una calificación de Skillnest.
"""
UMBRAL=60
CRITERIOS=[
    dict(id='C1', nombre='Problema, requerimientos y arquitectura', peso=10, fuentes=['ficha','decisiones']),
    dict(id='C2', nombre='Funcionamiento de punta a punta', peso=25, fuentes=['frio','demo','stack','ejecucion']),
    dict(id='C3', nombre='Integración IA, orquestación y RAG', peso=15, fuentes=['mitigaciones','ia']),
    dict(id='C4', nombre='Backend FastAPI y Docker', peso=15, fuentes=['servicio','api_md','dockerfile','compose']),
    dict(id='C5', nombre='QA y pruebas', peso=10, fuentes=['pytest','matriz','parciales']),
    dict(id='C6', nombre='Seguridad, riesgos y trazabilidad', peso=10, fuentes=['riesgos','secretos','registro']),
    dict(id='C7', nombre='Documentación técnica', peso=5, fuentes=['readme','transferencia']),
    dict(id='C8', nombre='Demo y defensa', peso=10, fuentes=['guion','demo','respaldo']),
]
NO_COMPENSABLES_PROPUESTOS=[
    dict(id='NC-1', nombre='Solución end-to-end en contenedores', fuentes=['demo','stack','ejecucion']),
    dict(id='NC-2', nombre='Endpoints funcionales y validados', fuentes=['servicio','api_md']),
    dict(id='NC-3', nombre='Demostración en vivo, no una grabación', evaluador='Debe confirmarlo el evaluador durante la defensa.'),
    dict(id='NC-4', nombre='Sin secretos ni datos reales en repo/corpus', fuentes=['secretos'],
         evaluador='Debe comprobarse también que el corpus es sintético.'),
]
ENTREGABLES=[
    ('Código y contenedor',['Dockerfile','compose.yaml','servicio/main.py']),
    ('README técnico',['README.md']),
    ('Matrices',['docs/matriz_pruebas.md','docs/matriz_riesgos.md']),
    ('Ensayo y respaldo de demo',['ensayo_demo.py','docs/demo_respaldo.md']),
    ('Guion de defensa',['docs/defensa.md']),
]
assert sum(c['peso'] for c in CRITERIOS)==100
