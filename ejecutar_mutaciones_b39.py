"""Bloque 39: seis defectos reproducibles con evidencia de detección real.

Actualiza únicamente las celdas Detectado del plan y nunca altera fuentes del RAG.
"""

import sys
from pathlib import Path

from verificar_defectos import ejecutar_prueba_defecto

CASOS = [
    (
        "preparar_documentos",
        "servicio_rag.py", '"id": identificador,', '"id": "ALTERADO",',
        "tests/parciales/test_documentos_b39.py",
    ),
    (
        "detectar_inyeccion y filtrar_documentos",
        "src/seguridad_prompts_bloque31.py", r'r"nuevo\s+sistema\s*:"',
        r'r"patron_que_no_existe:"', "tests/parciales/test_seguridad_b39.py",
    ),
    (
        "construir_mensajes_seguro",
        "src/integracion_rag_bloque31.py",
        "contexto_seguro = escape(contexto, quote=False)",
        "contexto_seguro = contexto", "tests/parciales/test_prompt_b39.py",
    ),
    (
        "responder",
        "servicio/logica.py", 'if modo == "demo":', 'if modo == "demox":',
        "tests/parciales/test_enrutamiento_b39.py",
    ),
    (
        "Consulta y Respuesta",
        "servicio/esquemas.py", "min_length=3,", "min_length=1,",
        "tests/parciales/test_esquemas_b39.py",
    ),
    (
        "consultar",
        "servicio_rag.py", "if k not in (3, 6):", "if k not in (3, 5, 6):",
        "tests/parciales/test_consulta_b39.py",
    ),
]


def main():
    plan = Path("docs/pruebas_parciales.md")
    contenido = plan.read_text(encoding="utf-8")
    resultados = []
    for nombre, fuente, original, mutado, prueba in CASOS:
        print(f"\nPrueba de mutación: {nombre}", flush=True)
        try:
            correcto, detalle = ejecutar_prueba_defecto(fuente, original, mutado, prueba)
        except Exception as exc:
            correcto, detalle = False, f"{type(exc).__name__}: {exc}"
        resultados.append((nombre, correcto))
        print(("DETECTADO" if correcto else "NO DETECTADO") + ": " + detalle, flush=True)

    nuevas = []
    for linea in contenido.splitlines(keepends=True):
        if linea.startswith("| "):
            celdas = linea.rstrip("\r\n").split("|")
            if len(celdas) == 9:
                nombre = celdas[1].strip()
                for probado, correcto in resultados:
                    if nombre == probado:
                        celdas[7] = " sí " if correcto else " pendiente "
                        salto = "\n" if linea.endswith("\n") else ""
                        linea = "|".join(celdas) + salto
                        break
        nuevas.append(linea)
    plan.write_text("".join(nuevas), encoding="utf-8")
    total = sum(ok for _, ok in resultados)
    print(f"\n{total} de {len(resultados)} defectos detectados y registrados.")
    print("Fuentes de producción intactas. Solo se actualizó el plan.")
    return int(total != len(resultados))


if __name__ == "__main__":
    sys.exit(main())
