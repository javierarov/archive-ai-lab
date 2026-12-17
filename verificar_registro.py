"""Bloque 41: verifica seis propiedades del registro de ejecución completo."""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys

from escenarios import ESCENARIOS

RUTA = Path('docs/registro_ejecucion.md')
INICIO, FIN = '<!-- AUTO:INICIO -->', '<!-- AUTO:FIN -->'
SECCIONES = ('Qué se observó', 'Qué no se probó', 'Siguiente paso')


def git(*args):
    r = subprocess.run(('git', *args), capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, r.stdout.strip()


def seccion(texto, titulo):
    m = re.search(rf'^## {re.escape(titulo)}\s*\n(.*?)(?=^## |\Z)', texto, flags=re.M | re.S)
    return m.group(1).strip() if m else None


def estructura(texto):
    bien = texto.count(INICIO) == 1 and texto.count(FIN) == 1 and texto.index(INICIO) < texto.index(FIN) and all(seccion(texto, s) is not None for s in SECCIONES)
    return bien, 'marcas automáticas y tres secciones manuales' if bien else 'faltan marcas o secciones'


def manual(texto):
    errores = [s for s in SECCIONES if not (v := seccion(texto, s)) or len(v) < 40 or '[COMPLETAR]' in v]
    return not errores, 'completas' if not errores else 'incompletas: ' + ', '.join(errores)


def commit(texto):
    m = re.search(r'\| Commit del código \| ([0-9a-f]{7,40}) \(([^)]+)\) \|', texto)
    if not m:
        return False, 'sin hash y estado del código'
    sha, estado = m.groups()
    if estado != 'sin cambios':
        return False, 'el registro se generó con cambios sin confirmar'
    c, _ = git('cat-file', '-e', sha+'^{commit}')
    if c:
        return False, 'el commit registrado no está disponible'
    c, cambios = git('diff', '--name-only', sha, 'HEAD')
    if c:
        return False, 'no se pudo comparar contra el commit registrado'
    codigo = [x for x in cambios.splitlines() if not x.startswith('docs/')]
    if codigo:
        return False, 'cambió código tras el registro: ' + repr(codigo[:4])
    c, estado_local = git('status', '--porcelain', '--untracked-files=all')
    if c:
        return False, 'Git no pudo confirmar el estado local'
    pendientes = [linea for linea in estado_local.splitlines() if not linea[3:].endswith('docs/registro_ejecucion.md')]
    if pendientes:
        return False, 'existen cambios locales sin confirmar: ' + repr(pendientes[:4])
    return True, f'commit {sha} vigente; solo se permiten cambios documentales posteriores'


def cifras(texto):
    a = re.search(r'Escenarios: (\d+) de (\d+) cumplidos', texto)
    b = re.search(r'Pruebas automáticas: (\d+) pasan, (\d+) fallan', texto)
    r = re.search(r'Repetibilidad: (PASA|FALLA)', texto)
    filas = re.findall(r'^\| (E-\d+) \| [^|]+ \| (?:api|interfaz) \| (pasa|falla) \|$', texto, re.M)
    if not (a and b and r):
        return False, 'faltan métricas'
    pasaron = sum(x == 'pasa' for _, x in filas)
    ids = [x for x, _ in filas]
    bien = (int(a[2]) == len(ESCENARIOS) == len(filas)
            and len(set(ids)) == len(ids)
            and pasaron == int(a[1])
            and int(a[1]) == int(a[2])
            and int(b[1]) > 0 and int(b[2]) == 0
            and r[1] == 'PASA')
    return bien, f'{pasaron}/{len(filas)} escenarios, {b[1]} pruebas aprobadas, repetible={r[1]}'


def respaldos(texto):
    encontrados = re.findall(r'^\| ([^|]+) \| respaldo \|', texto, re.M)
    faltan = [n for n in encontrados if n.lower() not in (seccion(texto, 'Qué no se probó') or '').lower()]
    if encontrados and 'respaldo' not in (seccion(texto, 'Qué no se probó') or '').lower():
        faltan.append('palabra respaldo')
    return not faltan, 'declarados' if not faltan else 'faltan: '+', '.join(faltan)


def secretos(texto):
    if re.search(r'AIza[0-9A-Za-z_-]{30,}', texto) or re.search(r'(?i)\b(?:GEMINI_API_KEY|GOOGLE_API_KEY|\w*_TOKEN|\w*_SECRET)\s*=\s*[^\s]{8,}', texto):
        return False, 'posible secreto en el registro'
    c, tracked = git('ls-files', '--cached', '--', '.env', 'interfaz/.env')
    return c == 0 and not tracked, 'no hay claves con patrón conocido ni .env versionado'


def main():
    if not RUTA.is_file():
        print('FALLA REG-1: no existe el registro')
        return 1
    texto = RUTA.read_text(encoding='utf-8-sig')
    checks = [('REG-1', 'estructura del registro', estructura),
              ('REG-2', 'secciones manuales escritas', manual),
              ('REG-3', 'commit vigente', commit),
              ('REG-4', 'cifras coherentes', cifras),
              ('REG-5', 'respaldos declarados', respaldos),
              ('REG-6', 'sin secretos', secretos)]
    n = 0
    for codigo, titulo, funcion in checks:
        try:
            pasa, detalle = funcion(texto)
        except Exception as error:
            pasa, detalle = False, f'error {type(error).__name__}'
        print(f'{"PASA" if pasa else "FALLA"} {codigo}: {titulo} -> {detalle}')
        n += int(pasa)
    print(f'\n{n} de 6 comprobaciones cumplidas')
    return int(n != 6)

if __name__ == '__main__':
    raise SystemExit(main())
