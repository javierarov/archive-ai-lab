"""Bloque 45: plantilla de OBSERVACIONES REALES de una persona ajena al desarrollo.

NO llenar con ejemplos inventados. Ejecutar la sesión antes de cambiar el estado.
La reproducción automatizada del Bloque 44 NO equivale a una prueba con un par.
"""
PRUEBA_REALIZADA = False
PERSONA = ""                 # Nombre, alias o rol aprobado por el participante
FECHA = ""                   # AAAA-MM-DD; día de la sesión real
PASADAS = [
    # Ejemplo de estructura, NO de resultados:
    # {"id": "P-01", "minutos": 0, "preguntas": 0, "primera_respuesta": False,
    #  "nota": "Lo que efectivamente ocurrió durante el intento"},
]
OBSERVACIONES = [
    # Cada observación real es:
    # {"id":"T-01", "pasada":"P-01", "paso":"instalacion",
    #  "observacion":"Hecho concreto observado", "causa":"documentacion|entorno|producto",
    #  "decision":"Corrección o limitación que corresponde",
    #  "estado":"resuelta|declarada", "ref":"LIM-xx o ruta existente"},
]
