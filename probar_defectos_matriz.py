"""Prueba dos mutaciones del contrato sobre COPIAS temporales, nunca sobre el repo.

Uso: python probar_defectos_matriz.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
ORIGINAL = RAIZ / "servicio/esquemas.py"
CASOS = [
    ("límite 500 → 501", "max_length=500", "max_length=501", "FALLA MP-03"),
    ("quitar recorte de espacios", "str_strip_whitespace=True", "str_strip_whitespace=False", "FALLA MP-05"),
]


def main():
    original = ORIGINAL.read_text(encoding="utf-8")
    resultados = []
    for nombre, anterior, nuevo, esperado in CASOS:
        print("\nDefecto:", nombre)
        if original.count(anterior) != 1:
            print("NO PROBADO: patrón original no es único", anterior)
            resultados.append(False)
            continue
        with tempfile.TemporaryDirectory(prefix="archive_b42_mut_") as tmp:
            copia = Path(tmp)
            shutil.copytree(RAIZ / "servicio", copia / "servicio")
            fichero = copia / "servicio/esquemas.py"
            fichero.write_text(original.replace(anterior, nuevo, 1), encoding="utf-8")
            entorno = os.environ.copy()
            entorno["PYTHONPATH"] = str(RAIZ) + os.pathsep + entorno.get("PYTHONPATH", "")
            comando = [sys.executable, "-c", "import ejecutar_matriz; raise SystemExit(ejecutar_matriz.main([]))"]
            p = subprocess.run(comando, cwd=copia, env=entorno, capture_output=True, text=True, timeout=60)
            visto = esperado in p.stdout and p.returncode != 0
            print("DETECTADO" if visto else "NO DETECTADO", "->", esperado)
            if not visto:
                print((p.stdout + p.stderr)[-1400:])
            resultados.append(visto)
    print(f"\n{sum(resultados)} de {len(CASOS)} defectos detectados en copias aisladas")
    print("Los archivos de producción no se modificaron.")
    return 0 if all(resultados) else 1

if __name__ == "__main__":
    raise SystemExit(main())
