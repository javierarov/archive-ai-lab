"""Bloque 39: cinco verificaciones de pruebas parciales (PAR-1 a PAR-5)."""

import re
import subprocess
import sys
from pathlib import Path

PLAN = Path("docs/pruebas_parciales.md")
COLUMNAS = ["Componente", "Entrada", "Salida", "Doble", "Archivo", "Defecto introducido", "Detectado"]
MINIMO_COMPONENTES = 4
MINIMO_PRUEBAS = 3
PROHIBIDO = {
    r"^\s*(?:import|from)\s+(?:httpx|requests|socket|urllib|subprocess)\b": "usa red o procesos",
    r"^\s*(?:import|from)\s+docker\b": "usa Docker",
    r"\bTestClient\b": "usa cliente HTTP",
    r"\bservicio\.main\b|from servicio import .*\bmain\b": "importa aplicación completa",
    r"\bos\.environ\b|\bos\.getenv\b|dotenv": "lee entorno real",
}


def filas_del_plan():
    if not PLAN.is_file():
        return []
    filas = []
    for linea in PLAN.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) != len(COLUMNAS) or celdas[0] == "Componente":
            continue
        if re.fullmatch(r"[-: ]+", celdas[0]):
            continue
        filas.append(dict(zip(COLUMNAS, celdas)))
    return filas


def plan_completo(filas):
    if len(filas) < MINIMO_COMPONENTES:
        return False, f"solo {len(filas)} componentes (mínimo {MINIMO_COMPONENTES})"
    errores = []
    for f in filas:
        if any(not f[c] for c in COLUMNAS[:5]):
            errores.append(f"{f['Componente']}: campos incompletos")
        elif not Path(f["Archivo"]).is_file():
            errores.append(f"{f['Componente']}: archivo de prueba inexistente")
    if len({f['Archivo'] for f in filas}) != len(filas):
        errores.append("archivos repetidos")
    return not errores, "; ".join(errores) if errores else f"{len(filas)} componentes completos"


def pruebas_suficientes(filas):
    errores = []
    for f in filas:
        ruta = Path(f["Archivo"])
        if not ruta.is_file():
            errores.append(f"{ruta}: falta")
            continue
        funciones = re.findall(r"^def (test_\w+)\s*\(", ruta.read_text(encoding="utf-8"), re.M)
        if len(funciones) < MINIMO_PRUEBAS:
            errores.append(f"{ruta.name}: {len(funciones)} pruebas")
        elif not any(x.startswith("test_contrato") for x in funciones):
            errores.append(f"{ruta.name}: falta test_contrato")
    return not errores, "; ".join(errores) if errores else "3+ pruebas y contrato por componente"


def pruebas_aisladas(filas):
    errores = []
    for f in filas:
        ruta = Path(f["Archivo"])
        if not ruta.is_file():
            continue
        for n, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
            for patron, motivo in PROHIBIDO.items():
                if re.search(patron, linea):
                    errores.append(f"{ruta.name}:{n}: {motivo}")
    return not errores, "; ".join(errores) if errores else "sin red, Docker ni API completa"


def pruebas_pasan(filas):
    errores = []
    total = 0
    for f in filas:
        ruta = Path(f["Archivo"])
        if not ruta.is_file():
            continue
        r = subprocess.run([sys.executable, "-m", "pytest", str(ruta), "-q", "--tb=short"],
                           capture_output=True, text=True, timeout=120)
        if r.returncode:
            errores.append(f"{ruta.name}: {(r.stdout + r.stderr)[-650:]}")
        else:
            m = re.search(r"(\d+) passed", r.stdout)
            total += int(m.group(1)) if m else 0
    return not errores, "; ".join(errores) if errores else f"{total} pruebas aprobadas"


def defectos_detectados(filas):
    pendientes = [f['Componente'] for f in filas if not f['Defecto introducido']
                  or f['Detectado'].lower() not in ("si", "sí")]
    return not pendientes, "; ".join(pendientes) if pendientes else f"{len(filas)} defectos detectados"


def main():
    filas = filas_del_plan()
    checks = [
        ("PAR-1", "Plan con componentes y archivos", lambda: plan_completo(filas)),
        ("PAR-2", "Tres pruebas y contrato por componente", lambda: pruebas_suficientes(filas)),
        ("PAR-3", "Pruebas aisladas", lambda: pruebas_aisladas(filas)),
        ("PAR-4", "Pruebas pasan", lambda: pruebas_pasan(filas)),
        ("PAR-5", "Defectos detectados y registrados", lambda: defectos_detectados(filas)),
    ]
    aprobados = 0
    for codigo, titulo, prueba in checks:
        try:
            ok, descripcion = prueba()
        except Exception as error:
            ok, descripcion = False, f"{type(error).__name__}: {error}"
        aprobados += bool(ok)
        print(f"{'PASA' if ok else 'FALLA'} {codigo}: {titulo} -> {descripcion}", flush=True)
    print(f"\n{aprobados} de {len(checks)} comprobaciones cumplidas")
    return 0 if aprobados == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
