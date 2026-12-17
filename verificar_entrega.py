"""Bloque 38: siete criterios de entrega. Requiere revisión real documentada."""
import json
import re
import subprocess
import sys
from pathlib import Path


def ejecutar(*args):
    return subprocess.run(args, capture_output=True, text=True, timeout=90)


def revisar():
    archivos = ["compose.yaml", "Dockerfile", "interfaz/Dockerfile", "interfaz/app.py",
                "interfaz/.dockerignore", ".dockerignore", ".env.example", "README.md",
                "buscar_secretos.py", "verificar_stack.py", "docs/verificacion_cruzada.md"]
    checks = []
    def agregar(n, descripcion, ok):
        checks.append(ok)
        print(f"{'PASA' if ok else 'FALLA'} ENT-{n}: {descripcion}")
    agregar(1, "Archivos obligatorios presentes", all(Path(p).is_file() for p in archivos))
    agregar(2, "Configuración de Compose válida", ejecutar("docker", "compose", "config", "-q").returncode == 0)

    def servicios():
        r = ejecutar("docker", "compose", "config", "--format", "json")
        if r.returncode != 0: return False
        data = json.loads(r.stdout)
        sv = data.get("services", {})
        return (set(sv) == {"api", "interfaz"}
                and sv["interfaz"].get("depends_on", {}).get("api", {}).get("condition") == "service_healthy")
    agregar(3, "Dos servicios con dependencia declarada", servicios())
    readme = Path("README.md").read_text(encoding="utf-8")
    agregar(4, "README explica arranque, pruebas y apagado", all(
        item in readme for item in ("docker compose up -d --build", "docker compose down", "verificar_stack.py")))
    r = ejecutar(sys.executable, "buscar_secretos.py")
    agregar(5, "Verificador de secretos 5/5", r.returncode == 0)
    if r.returncode: print(r.stdout[-1000:])
    r = ejecutar(sys.executable, "verificar_stack.py")
    agregar(6, "Verificador de pila 7/7", r.returncode == 0)
    if r.returncode: print(r.stdout[-1000:])

    registro = Path("docs/verificacion_cruzada.md").read_text(encoding="utf-8")
    filas = re.findall(r"^\| VC-[1-6]:[^|]+\|\s*(PASA|FALLA)\s*\|\s*([^|]+)\|", registro, re.M)
    completos = (len(filas) == 6 and "**Revisor:** PENDIENTE" not in registro
                 and "**Fecha:** PENDIENTE" not in registro and "**Commit revisado:** PENDIENTE" not in registro
                 and all(e.strip() and e.strip() != "PENDIENTE" for _, e in filas)
                 and all(estado == "PASA" for estado, _ in filas))
    agregar(7, "Revisión cruzada real, documentada y aprobada", completos)
    total = sum(checks)
    print(f"\n{total} de 7 comprobaciones cumplidas")
    return int(total != 7)


if __name__ == "__main__":
    sys.exit(revisar())
