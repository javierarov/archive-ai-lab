"""Diagnóstico auditable del Gate 3, sin declarar logros que no se midieron.

python verificar_gate3.py                       # sin Docker ni red
python verificar_gate3.py --con-docker          # con Docker Compose saludable
python verificar_gate3.py --con-docker --completo --escribir

El ensayo en frío instala dependencias de forma aislada: solo con --completo.
La transferencia humana y la demo real ante el evaluador no se simulan.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from rubrica_gate3 import (CRITERIOS, ENTREGABLES, NO_COMPENSABLES_PROPUESTOS,
                           UMBRAL)

PYTHON = sys.executable
RUTA = Path('docs/gate3.md')
# origen, comando; requiere Docker; instalación nueva costosa
FUENTES = {
    'ficha': ('fichero', 'docs/ficha_diseno_funcional.md', False, False),
    'decisiones': ('comando', ['verificar_decisiones.py'], False, False),
    'frio': ('comando', ['probar_en_frio.py'], False, True),
    'demo': ('comando', ['ensayo_demo.py'], True, False),
    'stack': ('comando', ['verificar_stack.py'], True, False),
    'ejecucion': ('comando', ['verificar_ejecucion.py'], True, False),
    'mitigaciones': ('comando', ['verificar_mitigaciones_b43.py'], False, False),
    'ia': ('comando', ['-m','pytest','tests/test_gate2.py','tests/parciales/test_fundamentacion_b43.py','-q'], False, False),
    'servicio': ('comando', ['-m','pytest','tests/parciales/test_consulta_b39.py','-q'], False, False),
    'api_md': ('comando', ['generar_api_md.py','--comprobar'], False, False),
    'dockerfile': ('comando', ['verificar_dockerfile.py'], False, False),
    'compose': ('compose', 'compose.yaml', False, False),
    'pytest': ('comando', ['-m','pytest','-q'], False, False),
    'matriz': ('comando', ['verificar_matriz.py'], False, False),
    'parciales': ('comando', ['-m','pytest','tests/parciales','-q'], False, False),
    'riesgos': ('comando', ['verificar_riesgos.py'], False, False),
    'secretos': ('comando', ['buscar_secretos.py'], False, False),
    'registro': ('comando', ['verificar_registro.py'], False, False),
    'readme': ('comando', ['verificar_readme.py'], False, False),
    'transferencia': ('comando', ['verificar_transferencia.py'], False, False),
    'guion': ('comando', ['medir_guion.py'], False, False),
    'respaldo': ('comando', ['ensayo_demo.py','--comprobar'], True, False),
}
PATRON_RATIO = re.compile(r'(\d+)\s+de\s+(\d+)\s+(?:comprobaciones|pasos)\b',re.I)
PATRON_PYTEST = re.compile(r'(?<!\d)(\d+)\s+passed\b',re.I)


def leer_resultado(texto, retorno):
    """Devuelve fracción real de aprobación, o 0 ante error no cuantificado."""
    lista=PATRON_RATIO.findall(texto)
    if lista:
        a,b=map(int,lista[-1])
        return a/b if b else 0.0, f'{a}/{b}'
    ps=PATRON_PYTEST.findall(texto)
    if ps:
        n=int(ps[-1])
        return (1.0 if retorno==0 else 0.0), f'{n} tests' + ('' if retorno==0 else ' (con error)')
    if retorno==0 and ('PASA' in texto or 'superad' in texto.lower()):
        return 1.0,'comando terminado y resultado PASA'
    return (0.0, 'salida no verificable' if retorno==0 else f'error {retorno}')


def ejecutar_fuente(nombre, con_docker=False, completo=False):
    tipo,meta,requerir_docker,requerir_completo=FUENTES[nombre]
    if requerir_docker and not con_docker:
        return None,'NO EJECUTADA: requiere --con-docker'
    if requerir_completo and not completo:
        return None,'NO EJECUTADA: ejecutar con --completo para instalación nueva'
    if tipo=='fichero':
        ok=Path(meta).is_file() and Path(meta).stat().st_size>100
        return float(ok), 'archivo verificable en el repositorio' if ok else 'faltante o vacío'
    if tipo=='compose':
        ruta=Path(meta)
        contenido=ruta.read_text(encoding='utf-8') if ruta.is_file() else ''
        ok=(bool(re.search(r'^\s{2}api:', contenido, re.M)) and
            bool(re.search(r'^\s{2}interfaz:', contenido, re.M)) and
            'healthcheck:' in contenido and 'dockerfile:' in contenido)
        return float(ok), 'composición con dos servicios y controles de salud (lectura estática)' if ok else 'compose.yaml incompleto'
    comando=[PYTHON,*meta]
    try:
        r=subprocess.run(comando,capture_output=True,text=True,encoding='utf-8',errors='replace',
                         timeout=300 if requerir_completo else 120)
    except (OSError,subprocess.TimeoutExpired) as err:
        return 0.0,f'{type(err).__name__}: {err}'
    texto=(r.stdout+'\n'+r.stderr).strip()
    factor,detalle=leer_resultado(texto,r.returncode)
    if nombre=='transferencia' and factor!=1.0:
        detalle='TRANSFERENCIA PENDIENTE: '+detalle
    if nombre=='registro' and factor!=1.0:
        detalle='REGISTRO HISTÓRICO puede estar desactualizado: '+detalle
    return factor,detalle


def evaluar_criterios(resultados):
    filas=[]
    inferior=0.0; superior=0.0
    for c in CRITERIOS:
        v=[resultados.get(k,(None,''))[0] for k in c['fuentes']]
        n=len(v)
        puntos_min=c['peso']*sum(x for x in v if x is not None)/n
        puntos_max=c['peso']*sum((1.0 if x is None else x) for x in v)/n
        inferior+=puntos_min; superior+=puntos_max
        filas.append((c,puntos_min,puntos_max))
    return filas, inferior, superior


def no_compensables(resultados):
    filas=[]
    for c in NO_COMPENSABLES_PROPUESTOS:
        fuentes=c.get('fuentes', [])
        if not fuentes:
            estado='EVALUADOR'
        else:
            vals=[resultados.get(f,(None,''))[0] for f in fuentes]
            if any(v is None for v in vals): estado='PENDIENTE'
            elif all(v==1.0 for v in vals): estado='PASA (parcial)' if c.get('evaluador') else 'PASA'
            else: estado='FALLA'
        filas.append((c,estado))
    return filas


def informe(resultados,criterios,inferior,superior,nc):
    lineas=['# Diagnóstico del Gate 3 · Archive AI Lab','',
        'Esta es una **estimación automatizada, no una nota emitida por Skillnest**. '
        'Los criterios no compensables del material están sujetos a confirmación; '
        'la demostración en vivo y la revisión externa requieren personas reales.', '',
        '**Modo:** servicio HTTP en modo demo con recuperador y generador simulados. '
        'Gemini y ChromaDB reales no quedan validados por estas pruebas.', '',
        f'**Intervalo diagnóstico con fuentes no ejecutadas:** {inferior:.1f}–{superior:.1f} de 100 (umbral orientativo {UMBRAL}).', '',
        '## Fuentes ejecutadas', '', '| Fuente | Fracción | Evidencia |', '|---|---:|---|']
    for nombre,(valor,detalle) in resultados.items():
        display='PENDIENTE' if valor is None else f'{valor*100:.1f}%'
        lineas.append(f'| `{nombre}` | {display} | {detalle.replace("|","/")} |')
    lineas += ['','## Rúbrica de ocho criterios', '', '| Criterio | Peso | Intervalo observado |', '|---|---:|---:|']
    for c,mini,maxi in criterios:
        lineas.append(f"| {c['id']}: {c['nombre']} | {c['peso']} | {mini:.1f}–{maxi:.1f} |")
    lineas += ['','## No compensables propuestos (pendientes de confirmación)', '',
               '| ID | Criterio | Estado |', '|---|---|---|']
    for c,estado in nc:
        lineas.append(f"| {c['id']} | {c['nombre']} | {estado} |")
    lineas += ['', '## Verificación humana pendiente', '',
        '- Realizar la transferencia externa del Bloque 45 y regenerar `docs/prueba_transferencia.md`.',
        '- Confirmar una demostración en vivo sobre el servicio del repositorio ante el evaluador.',
        '- Confirmar con el evaluador los criterios no compensables aplicables.',
        '- Comprobar que el corpus utilizado en la demo contiene únicamente material sintético autorizado.',
        '', '## Entregables', '']
    for titulo,archivos in ENTREGABLES:
        faltan=[p for p in archivos if not Path(p).is_file()]
        lineas.append(f"- **{titulo}:** {'presentes' if not faltan else 'faltan '+', '.join(faltan)}.")
    lineas.append('')
    return '\n'.join(lineas)


def main(args=None):
    args=sys.argv[1:] if args is None else args
    con_docker='--con-docker' in args
    completo='--completo' in args
    resultados={}
    for nombre in FUENTES:
        valor,detalle=ejecutar_fuente(nombre,con_docker,completo)
        resultados[nombre]=(valor,detalle)
        marca='OMITE' if valor is None else 'PASA' if valor==1 else 'PARCIAL' if valor>0 else 'FALLA'
        print(f'{marca:7} {nombre:15} -> {detalle}')
    criterios,mini,maxi=evaluar_criterios(resultados)
    nc=no_compensables(resultados)
    print(f'\nPuntaje diagnóstico en rango: {mini:.1f}–{maxi:.1f} de 100; NO es nota oficial')
    for c,estado in nc:
        print(f"{estado:15} {c['id']}: {c['nombre']}")
    faltan=['transferencia','demo','respaldo']
    faltantes=[f for f in faltan if resultados[f][0]!=1]
    print('ESTADO: PROVISIONAL' if faltantes or any(c.get('evaluador') for c,_ in nc)
          else 'ESTADO: REQUIERE CONFIRMACIÓN DEL EVALUADOR')
    if '--escribir' in args:
        RUTA.parent.mkdir(parents=True,exist_ok=True)
        RUTA.write_text(informe(resultados,criterios,mini,maxi,nc),encoding='utf-8')
        print(f'Informe generado: {RUTA}')
    # Un dato pendiente no debe confundirse con excepción de Python.
    return 0

if __name__=='__main__':
    sys.exit(main())
