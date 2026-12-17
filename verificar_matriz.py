"""Bloque 42: seis comprobaciones de matriz, trazabilidad y registro.

Uso: python verificar_matriz.py [--matriz matriz_pruebas]
"""
import re
import sys
from pathlib import Path

from ejecutar_matriz import CLASIFICACIONES, abrir_cliente, cargar, ejecutar, huella, registro_de, valor

TIPOS = {"valido", "invalido", "borde"}
CAMPOS = {"id", "tipo", "escenario", "peticion", "esperado", "cubre"}
CODIGO = re.compile(r"\b(?:RF|RNF|CA)-\d{2}\b")
FICHA = Path("docs/ficha_diseno_funcional.md")


def estructura(matriz):
    ids = [x.get("id") for x in matriz]
    faltantes = [x.get("id", "?") for x in matriz if not CAMPOS.issubset(x)]
    tipos = {x.get("tipo") for x in matriz}
    pasa = len(matriz) >= 4 and len(ids) == len(set(ids)) and not faltantes and TIPOS.issubset(tipos)
    return pasa, f"{len(matriz)} escenarios; tipos={sorted(tipos)}; incompletos={faltantes}"


def esperado_claro(matriz):
    malos = [x.get("id", "?") for x in matriz if "estado" not in x.get("esperado", {}) or
             not (x["esperado"].get("contiene") or "fuentes" in x["esperado"])]
    return not malos, f"esperados verificables; incompletos={malos}"


def trazabilidad(matriz):
    if not FICHA.is_file():
        return False, f"no existe {FICHA}"
    ficha = FICHA.read_text(encoding="utf-8")
    declarados = set(CODIGO.findall(ficha))
    linea = re.search(r"^Imprescindible:\s*(.+)$", ficha, re.M)
    if not linea:
        return False, "ficha sin línea Imprescindible"
    imprescindibles = set(CODIGO.findall(linea.group(1)))
    usados = {c for caso in matriz for c in caso.get("cubre", [])}
    invalidos = sorted(usados - declarados)
    faltantes = sorted(imprescindibles - usados)
    vacios = [x.get("id", "?") for x in matriz if not x.get("cubre")]
    return not (invalidos or faltantes or vacios), f"requisitos inválidos={invalidos}; imprescindibles sin cobertura={faltantes}; casos sin requisito={vacios}"


def vigente(matriz, ruta):
    if not ruta.exists():
        return False, f"no existe {ruta}"
    texto = ruta.read_text(encoding="utf-8")
    m = re.search(r"Huella de la matriz:\s*([0-9a-f]{12})", texto)
    suma = re.search(r"Escenarios:\s*(\d+) de (\d+) cumplidos", texto)
    filas = re.findall(r"^\| (MP-\d+) \|[^\n]+\| (PASA|FALLA) \|[^\n]+\|$", texto, re.M)
    if not m or not suma:
        return False, "falta huella o suma"
    aprobado = sum(estado == "PASA" for _, estado in filas)
    ok = (m.group(1) == huella(matriz) and len(filas) == len(matriz)
          and int(suma.group(2)) == len(matriz) and aprobado == int(suma.group(1)))
    return ok, f"huella={m.group(1)}; {aprobado}/{len(filas)} filas; suma={suma.group(1)}/{suma.group(2)}"


def clasificadas(resultados):
    malas = []
    for r in resultados:
        if r["resultado"] == "PASA":
            continue
        h = r.get("hallazgo") or {}
        if h.get("clasificacion") != "limitacion" or len(h.get("decision", "")) < 20:
            malas.append(r["id"])
    return not malas, f"fallas abiertas o sin decisión: {malas}"


def sin_5xx(resultados):
    malas = [r["id"] for r in resultados if r["estado"] >= 500]
    return not malas, f"escenarios con HTTP 5xx: {malas}"


def main(args=None):
    args = sys.argv[1:] if args is None else args
    nombre = valor(args, "--matriz", "matriz_pruebas")
    matriz = cargar(nombre)
    cliente = abrir_cliente()
    try:
        resultados = ejecutar(cliente, matriz)
    finally:
        cliente.close()
        if hasattr(cliente, "_b42_carpeta"):
            cliente._b42_carpeta.cleanup()
    pruebas = [
        ("MAT-1", "estructura", estructura(matriz)),
        ("MAT-2", "esperado claro", esperado_claro(matriz)),
        ("MAT-3", "trazabilidad", trazabilidad(matriz)),
        ("MAT-4", "registro vigente", vigente(matriz, registro_de(nombre))),
        ("MAT-5", "fallas clasificadas", clasificadas(resultados)),
        ("MAT-6", "sin errores 5xx", sin_5xx(resultados)),
    ]
    for codigo, titulo, (ok, detalle) in pruebas:
        print(f"{'PASA' if ok else 'FALLA'} {codigo}: {titulo} -> {detalle}")
    total = sum(ok for _, _, (ok, _) in pruebas)
    print(f"\n{total} de 6 comprobaciones cumplidas")
    return 0 if total == 6 else 1

if __name__ == "__main__":
    raise SystemExit(main())
