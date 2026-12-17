"""Comprueba forma, tiempo, cifras, decisiones, riesgos y demo de Gate 3.

No depende de servicios externos. python medir_guion.py
"""
import re
import sys
import unicodedata
from pathlib import Path

GUION = Path('docs/defensa.md')
TIEMPO = {'problema':1, 'arquitectura':2, 'riesgos':2, 'demo':2, 'cierre':1}
VELOCIDAD = 130
MAX_DIAPOSITIVAS = 8
NUMERO = re.compile(r'\b(\d+)\s+(riesgos|decisiones|limitaciones|ejemplos|pruebas)\b', re.I)
IDS = re.compile(r'\b(?:R|D|LIM)-\d{2}\b')


def normal(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c)).lower()


def secciones(texto):
    patron = re.compile(r'^## (\d+)\. (.+?) \((\d+) min\)\s*$\n(.*?)(?=^## |\Z)', re.M|re.S)
    resultado=[]
    for numero, titulo, minutos, cuerpo in patron.findall(texto):
        clave = normal(titulo).split()[0]
        resultado.append((int(numero), clave, int(minutos), cuerpo))
    return resultado


def hablado(cuerpo):
    return ' '.join(l.strip() for l in cuerpo.splitlines()
                    if l.strip() and not l.lstrip().startswith(('- ', '|', '```', '#')))


def comprobar(texto):
    import riesgos
    from ejemplos_api import EJEMPLOS
    from ensayo_demo import PASOS
    partes=secciones(texto)
    filas=[]
    def agregar(codigo, nombre, bien, detalle):
        filas.append((codigo,nombre,bool(bien),detalle))

    claves=[clave for _,clave,_,_ in partes]
    nombres=list(TIEMPO)
    estructura = (claves==nombres and [n for n,_,_,_ in partes]==list(range(1,6))
                  and [m for _,_,m,_ in partes]==list(TIEMPO.values()))
    agregar('GUION-1','estructura y duración',estructura,
            f'partes={claves}; minutos={sum(x[2] for x in partes)}/8')

    conteos=[]; exceso=[]
    for _, clave, minutos, cuerpo in partes:
        if clave=='demo': continue
        n=len(hablado(cuerpo).split()); tope=minutos*VELOCIDAD
        conteos.append(f'{clave} {n}/{tope}')
        if n==0 or n>tope: exceso.append(clave)
    agregar('GUION-2','extensión de texto',len(conteos)==4 and not exceso,
            '; '.join(conteos)+(f'; revisar {exceso}' if exceso else ''))

    decision_ids=set(re.findall(r'^## (D-\d{2})\b',Path('docs/decisiones.md').read_text(encoding='utf-8'),re.M))
    limit_ids=set(re.findall(r'\| (LIM-\d{2}) \|',Path('docs/limitaciones.md').read_text(encoding='utf-8')))
    riesgo_ids={r['id'] for r in riesgos.RIESGOS}
    citados=set(IDS.findall(texto))
    existentes=decision_ids|limit_ids|riesgo_ids
    corp={c: cuerpo for _,c,_,cuerpo in partes}
    ok_ids=(not (citados-existentes) and
            bool(re.search(r'\bD-\d{2}\b',corp.get('arquitectura',''))) and
            bool(re.search(r'\bR-\d{2}\b',corp.get('riesgos',''))) and
            bool(re.search(r'\bLIM-\d{2}\b',corp.get('riesgos',''))))
    agregar('GUION-3','identificadores rastreables',ok_ids,
            f'citados={len(citados)}; inexistentes={sorted(citados-existentes)}')

    maximo=max(riesgos.residual(r) for r in riesgos.RIESGOS)
    debidos={r['id'] for r in riesgos.RIESGOS if riesgos.residual(r)==maximo}
    en_riesgos=set(IDS.findall(corp.get('riesgos','')))
    agregar('GUION-4','principales riesgos residuales',debidos<=en_riesgos,
            f'residual={maximo}; citados={sorted(debidos&en_riesgos)}; faltan={sorted(debidos-en_riesgos)}')

    datos={'riesgos':len(riesgo_ids),'decisiones':len(decision_ids),
           'limitaciones':len(limit_ids),'ejemplos':len(EJEMPLOS)}
    cifras=NUMERO.findall(texto)
    errores=[]
    for cifra,unidad in cifras:
        unidad=unidad.lower()
        if unidad=='pruebas':
            errores.append('Evita fijar el número variable de pruebas en el guion')
        elif int(cifra)!=datos[unidad]:
            errores.append(f'{cifra} {unidad}, valor vigente {datos[unidad]}')
    agregar('GUION-5','cifras verificables',bool(cifras) and not errores,
            f'{len(cifras)} cifras; diferencias={errores}')

    API=Path('servicio/main.py').is_file()
    compose=Path('compose.yaml').is_file()
    texto_arch=Path('compose.yaml').read_text(encoding='utf-8') if compose else ''
    agregar('GUION-6','tecnologías implementadas',API and 'api:' in texto_arch and 'interfaz:' in texto_arch,
            'FastAPI, servicios API/interfaz y Compose presentes' if API and compose else 'faltan rutas')

    slide=re.findall(r'^\|\s*(\d+)\s*\|\s*(.+?)\s*\|',texto,re.M)
    categorias={normal(s) for _,s in slide}
    ok_slides=(1<=len(slide)<=MAX_DIAPOSITIVAS and
               all(any(c in titulo for titulo in categorias) for c in nombres))
    agregar('GUION-7','diapositivas',ok_slides,f'{len(slide)} diapositivas; secciones={sorted(categorias)}')

    pasos=re.findall(r'^- (PASO-\d+) (.+?)\s*$',corp.get('demo',''),re.M)
    reales=[(p['id'],p['titulo']) for p in PASOS]
    ok_demo=len(pasos)==len(reales) and all(a==c and normal(b)==normal(d)
        for (a,b),(c,d) in zip(pasos,reales))
    agregar('GUION-8','plan de demo consistente',ok_demo,
            f'{len(pasos)} listados y {len(reales)} programados')

    prohibidos=bool(re.search(r'\[COMPLETAR\]|\bTODO\b|AIza[A-Za-z0-9_-]{30,}',texto,re.I))
    secretos=bool(re.search(r'GEMINI_API_KEY\s*=\s*[^\s`]+',texto))
    agregar('GUION-9','sin pendientes ni secretos',not (prohibidos or secretos),
            'sin marcadores vacíos ni claves aparentes')
    return filas


def main():
    try:
        texto=GUION.read_text(encoding='utf-8')
        filas=comprobar(texto)
    except (OSError,ValueError,KeyError,ImportError) as e:
        print(f'FALLA GUION: {type(e).__name__}: {e}')
        return 1
    for id_,nombre,ok,detalle in filas:
        print(f"{'PASA' if ok else 'FALLA'} {id_}: {nombre} -> {detalle}")
    n=sum(ok for _,_,ok,_ in filas)
    print(f'\n{n} de {len(filas)} comprobaciones cumplidas')
    return int(n!=len(filas))

if __name__=='__main__':
    sys.exit(main())
