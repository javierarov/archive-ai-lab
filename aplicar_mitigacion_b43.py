"""Aplica una sola integracion, con precondiciones y respaldo local.

No ejecuta el servicio, no borra archivos y no sobrescribe cambios previos.
"""
from pathlib import Path
import sys

RUTA = Path("servicio_rag.py")
RES = Path("resultados/respaldo_servicio_rag_antes_b43.py")
IMPORT = "from src.fundamentacion_b43 import cifras_no_respaldadas\n"
OBJETIVO = "                fuentes_citadas = [\n"
INJERTO = '''                # Bloque 43: cotejo acotado de cifras tras validar citas.\n                no_respaldadas = cifras_no_respaldadas(\n                    contenido, preparacion["contexto"]\n                )\n                if no_respaldadas:\n                    registrar_evento(\n                        "error_consulta",\n                        nivel="WARNING",\n                        motivo="cifra_sin_respaldo",\n                    )\n                    return resultado(\n                        "sin_citas_verificables",\n                        RESPUESTA_SIN_CITAS,\n                        [],\n                    )\n\n'''


def aplicar():
    if not RUTA.is_file():
        raise SystemExit("Falta servicio_rag.py en la raiz del proyecto")
    original = RUTA.read_text(encoding="utf-8")
    if IMPORT in original or "# Bloque 43: cotejo acotado" in original:
        print("La mitigacion B43 ya parece aplicada; no se modifica el archivo")
        return 0
    if original.count(OBJETIVO) != 1:
        raise SystemExit("La estructura de servicio_rag.py cambio; no se modifica el archivo")
    if original.count("import json\n") != 1:
        raise SystemExit("No se encontro punto seguro para importar")
    if RES.exists():
        raise SystemExit(f"Ya existe {RES}; no se sobrescribe el respaldo")
    nuevo = original.replace("import json\n", "import json\n" + IMPORT, 1)
    nuevo = nuevo.replace(OBJETIVO, INJERTO + OBJETIVO, 1)
    compile(nuevo, str(RUTA), "exec")
    RES.parent.mkdir(parents=True, exist_ok=True)
    RES.write_text(original, encoding="utf-8")
    RUTA.write_text(nuevo, encoding="utf-8")
    print("Mitigacion B43 aplicada, con respaldo local en resultados/")
    print("Limitacion: solo coteja anos y porcentajes con el contexto; no verifica todo el significado")
    return 0


if __name__ == "__main__":
    sys.exit(aplicar())
