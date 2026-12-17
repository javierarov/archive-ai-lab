"""Bloque 38: cinco comprobaciones de higiene de secretos (estáticas)."""
import re
import subprocess
import sys
from pathlib import Path


def comprobar():
    ruta = Path.cwd()
    raiz = (ruta / "Dockerfile").read_text(encoding="utf-8")
    interfaz = (ruta / "interfaz/Dockerfile").read_text(encoding="utf-8")
    ignorar = (ruta / ".dockerignore").read_text(encoding="utf-8")
    ignore_interfaz = (ruta / "interfaz/.dockerignore").read_text(encoding="utf-8")
    ejemplo = (ruta / ".env.example").read_text(encoding="utf-8")
    tracked = subprocess.run(["git", "ls-files", "--cached", "--", ".env", "interfaz/.env"], capture_output=True, text=True)
    clave = re.compile(r"AIza[0-9A-Za-z_-]{30,}")
    clave_en_entregables = any(clave.search(contenido) for contenido in (
        raiz, interfaz, ejemplo,
        (ruta / "compose.yaml").read_text(encoding="utf-8"),
        (ruta / "interfaz/app.py").read_text(encoding="utf-8"),
    ))
    checks = [
        ("SEC-1", "No se versiona .env", tracked.returncode == 0 and not tracked.stdout.strip()),
        ("SEC-2", "Credenciales reales no incluidas en plantillas", not clave_en_entregables),
        ("SEC-3", "No hay secretos incrustados en Dockerfiles", all(
            not re.search(r"^\s*(ENV|ARG)\s+(GEMINI_API_KEY|GOOGLE_API_KEY|.*PASSWORD|.*TOKEN)\s*(=|\s+)[^\s]+", txt, re.I | re.M)
            and not re.search(r"^\s*COPY\s+.*\.env", txt, re.I | re.M)
            for txt in (raiz, interfaz))),
        ("SEC-4", "Contextos excluyen .env y .git", all(".env" in x and ".git" in x for x in (ignorar, ignore_interfaz))),
        ("SEC-5", "La muestra de entorno no contiene clave real", "GEMINI_API_KEY=" in ejemplo and not clave.search(ejemplo)),
    ]
    for codigo, titulo, pasa in checks:
        print(f"{'PASA' if pasa else 'FALLA'} {codigo}: {titulo}")
    print(f"\n{sum(ok for _, _, ok in checks)} de 5 comprobaciones cumplidas")
    return int(not all(ok for _, _, ok in checks))


if __name__ == "__main__":
    sys.exit(comprobar())
