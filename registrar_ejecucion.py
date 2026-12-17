"""Bloque 41: evidencia reproducible del sistema integrado Archive AI Lab.

Ejecutar desde la raíz, con la rama ya confirmada y Docker Compose saludable.
Solo reemplaza la zona AUTO del registro. No necesita Gemini en modo demo.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import json
import platform
import re
import subprocess
import sys

import ejecutar_escenarios as e2e
from escenarios import ESCENARIOS

RUTA = Path('docs/registro_ejecucion.md')
BITACORA = Path('docs/bitacora_ajustes.md')
INICIO, FIN = '<!-- AUTO:INICIO -->', '<!-- AUTO:FIN -->'

MANUAL = '''## Qué se observó

La interfaz y la API respondieron a las consultas documentales y a los casos de error mediante rutas HTTP reales. Se midió el comportamiento del sistema completo con datos simulados, sin invocar Gemini.

## Qué no se probó

No se validó la recuperación semántica real del índice ChromaDB ni la calidad factual de respuestas de Gemini. Los documentos, las respuestas y los tokens del modo demo son simulados y no equivalen a resultados de un modelo real.

## Siguiente paso

Añadir y documentar casos de borde, de entradas inválidas y de inyección de instrucciones, manteniendo un registro verificable de riesgos y mitigaciones para el Gate 3.
'''


def comando(*args):
    p = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=180)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def estado_git():
    c, sha, _ = comando('git', 'rev-parse', '--short=12', 'HEAD')
    if c:
        raise RuntimeError('No hay un commit Git identificable.')
    c, lista, _ = comando('git', 'status', '--porcelain', '--untracked-files=all')
    if c:
        raise RuntimeError('No se pudo leer el estado de Git.')
    pendientes = [s for s in lista.splitlines() if not s[3:].replace('\\', '/').endswith('docs/registro_ejecucion.md')]
    return sha, 'sin cambios' if not pendientes else 'con cambios sin confirmar', pendientes


def docker_contexto():
    c, cfg, err = comando('docker', 'compose', 'config', '--format', 'json')
    if c:
        raise RuntimeError('No se pudo leer Compose: ' + err[-180:])
    modo = str(json.loads(cfg)['services']['api']['environment'].get('ARCHIVE_AI_MODO', 'real')).lower()
    c, salida, err = comando('docker', 'compose', 'ps', '--format', 'json')
    if c:
        raise RuntimeError('No se pudo leer el estado de los contenedores: ' + err[-180:])
    contenedores = []
    for linea in salida.splitlines():
        o = json.loads(linea)
        if isinstance(o, list):
            contenedores.extend(o)
        else:
            contenedores.append(o)
    filas = {str(o.get('Service')): o for o in contenedores}
    if set(filas) != {'api', 'interfaz'} or any(filas[s].get('Health') != 'healthy' for s in filas):
        raise RuntimeError('Se requieren API e interfaz saludables antes del registro.')
    imagenes = '; '.join(f"{s}: {filas[s].get('Image', 'desconocida')} (healthy)" for s in ('api', 'interfaz'))
    return modo, imagenes


def resumen_pruebas():
    c, salida, stderr = comando(sys.executable, '-m', 'pytest', '-q')
    texto = salida + '\n' + stderr
    pasan = re.search(r'(\d+) passed', texto)
    fallan = re.search(r'(\d+) failed', texto)
    if not pasan:
        raise RuntimeError('Pytest no devolvió un resumen legible: ' + texto[-500:])
    return int(pasan[1]), int(fallan[1]) if fallan else 0, c


def ajustes():
    if not BITACORA.exists():
        return 0, 0
    filas = [l for l in BITACORA.read_text(encoding='utf-8-sig').splitlines() if re.match(r'^\|\s*\d+\s*\|', l)]
    return len(filas), sum(bool(re.search(r'\|\s*conservar\s*\|', l)) for l in filas)


def parte_automatica():
    modo, imagenes = docker_contexto()
    if modo != 'demo':
        raise RuntimeError('Este registro está configurado para pruebas E2E en modo demo; Compose reporta ' + modo)
    corrida_1, corrida_2 = e2e.correr(), e2e.correr()
    if len(corrida_1) != len(ESCENARIOS):
        raise RuntimeError('La ejecución devolvió una cantidad inesperada de escenarios.')
    iguales = e2e.firma(corrida_1) == e2e.firma(corrida_2)
    bien = sum(not r['motivos'] for r in corrida_1)
    pruebas_ok, pruebas_falla, pytest_codigo = resumen_pruebas()
    sha, estado, pendientes = estado_git()
    iteraciones, conservadas = ajustes()
    ahora = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
    lineas = [
        INICIO, '## Ejecución', '', '| Campo | Valor |', '|---|---|',
        f'| Fecha | {ahora} |',
        f'| Commit del código | {sha} ({estado}) |',
        f'| Python | {platform.python_version()} |',
        '| Arranque reproducible | `docker compose up -d --build --wait --wait-timeout 120` |',
        f'| Imágenes saludables | {imagenes} |',
        f'| Modo de la API | {modo} |', '',
        '## Componentes', '',
        '| Componente | Modo | Detalle |', '|---|---|---|',
        '| Interfaz web | real | Contenedor FastAPI de interfaz y formulario HTTP. |',
        '| API documental | real | Contenedor FastAPI `/consultar` y `/salud`. |',
        '| Recuperación | simulado | `recuperar_demo`; documentos predefinidos, sin búsqueda ChromaDB. |',
        '| Generación | simulado | `generar_demo`; respuesta y uso de tokens de ejemplo, sin Gemini. |',
        '| Control de citas y contexto | real | Comprobación de referencias y filtrado de documentos. |',
        '| Datos de prueba | simulado | Documentos y preguntas del laboratorio educativo. |', '',
        '## Resultados', '',
        f'- Escenarios: {bien} de {len(corrida_1)} cumplidos.',
        f'- Repetibilidad: {"PASA" if iguales else "FALLA"}; dos ejecuciones con resultados equivalentes (se excluye la latencia).',
        f'- Pruebas automáticas: {pruebas_ok} pasan, {pruebas_falla} fallan (código pytest {pytest_codigo}).',
        f'- Ajustes: {iteraciones} iteraciones, {conservadas} conservadas (ver `docs/bitacora_ajustes.md`).',
        '', '| Escenario | Categoría | Destino | Resultado |', '|---|---|---|---|',
    ]
    for r in corrida_1:
        resultado = 'pasa' if not r['motivos'] else 'falla'
        lineas.append(f"| {r['id']} | {r['categoria']} | {r['destino']} | {resultado} |")
    lineas.extend(['', FIN])
    bloque = '\n'.join(lineas)
    if re.search(r'AIza[0-9A-Za-z_-]{30,}', bloque) or re.search(r'(?i)\b(?:GEMINI_API_KEY|GOOGLE_API_KEY|\w*_TOKEN|\w*_SECRET)\s*=\s*[^\s]{8,}', bloque):
        raise RuntimeError('El registro parece contener un secreto; no se escribirá.')
    return bloque, bien, len(corrida_1), iguales, estado, pruebas_falla, pendientes


def main():
    bloque, bien, total, iguales, estado, fallan, pendientes = parte_automatica()
    RUTA.parent.mkdir(exist_ok=True, parents=True)
    if RUTA.exists():
        previo = RUTA.read_text(encoding='utf-8-sig')
        if INICIO in previo and FIN in previo:
            anterior = previo.split(FIN, 1)[1].lstrip()
        else:
            raise RuntimeError('El registro existe sin marcadores AUTO. No se sobrescribe.')
    else:
        anterior = MANUAL
    final = '# Registro de ejecución completa · Archive AI Lab\n\n' + bloque + '\n\n' + anterior.rstrip() + '\n'
    if re.search(r'AIza[0-9A-Za-z_-]{30,}', final):
        raise RuntimeError('Se detectó una credencial potencial en las secciones manuales.')
    RUTA.write_text(final, encoding='utf-8')
    print(f'Registro generado: {RUTA}')
    print(f'Escenarios: {bien}/{total}; repetibilidad: {iguales}; pruebas con fallos: {fallan}')
    print('Git:', estado)
    if pendientes:
        print('AVISO: existen cambios no confirmados; REG-3 no aprobará hasta registrar código limpio.')
        for linea in pendientes[:8]:
            print('  ', linea)
    print('Revisa las secciones manuales; el generador no verifica su veracidad.')
    return 0 if bien == total and iguales and not fallan and estado == 'sin cambios' else 1

if __name__ == '__main__':
    raise SystemExit(main())
