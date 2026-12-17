"""Bloque 45: cruza decisiones, limitaciones, riesgos, README y transferencia real.

Uso: python verificar_decisiones.py
Reglas DEC1-6 deben aprobar con documentos coherentes.
DEC7 queda pendiente hasta realizar una prueba de transferencia real con otra persona.
"""
import re
import sys
from pathlib import Path

import riesgos
import transferencia
from registrar_alucinaciones_b43 import PRUEBAS

D = Path('docs/decisiones.md')
L = Path('docs/limitaciones.md')
R = Path('README.md')
CAMPOS = ('Estado','Contexto','Decisión','Alternativas descartadas','Costo')


def leer_decisiones(texto=None):
    texto = D.read_text(encoding='utf-8') if texto is None else texto
    partes=re.split(r'^## (D-\d{2})[^\n]*$',texto,flags=re.M)
    resultado={}
    for i in range(1,len(partes),2):
        campos={}
        for linea in partes[i+1].splitlines():
            m=re.match(r'- \*\*(.+?):\*\*\s*(.+)',linea)
            if m: campos[m.group(1)]=m.group(2).strip()
        resultado[partes[i]]=campos
    return resultado


def leer_limitaciones(texto=None):
    texto=L.read_text(encoding='utf-8') if texto is None else texto
    resultado={}
    for linea in texto.splitlines():
        c=[p.strip() for p in linea.strip().strip('|').split('|')]
        if len(c)==6 and re.fullmatch(r'LIM-\d{2}',c[0]):
            resultado[c[0]]=dict(que=c[1],origen=c[2],riesgo=c[3],efecto=c[4],decision=c[5])
    return resultado


def origenes_de_codigo():
    origenes={f'alucinaciones:{codigo}' for codigo,_,_,estado in PRUEBAS if estado=='limite'}
    origenes |= {f'mitigaciones:L-{n:02d}' for n in range(1,5)}
    for r in riesgos.RIESGOS:
        for limite in r.get('limites',[]):
            if limite in {'LEGADO','ALCANCE','GEMINI'}:
                origenes.add(f"riesgos:{r['id']}:{limite}")
    return origenes


def comprobar():
    d=leer_decisiones(); l=leer_limitaciones(); readme=R.read_text(encoding='utf-8')
    resultados=[]
    completos=len(d)>=5 and all(all(c in v and v[c] for c in CAMPOS) and v['Estado'] in ('vigente','reemplazada') for v in d.values())
    resultados.append(('DEC-1','decisiones',completos,f'{len(d)} decisiones; cinco campos y estado'))
    costos=bool(d) and all(len(v.get('Costo',''))>=30 and len(v.get('Alternativas descartadas',''))>=30 for v in d.values())
    resultados.append(('DEC-2','costos y alternativas',costos,'alternativas y costos desarrollados'))
    citadas=set(re.findall(r'\bD-\d{2}\b',readme)); vigentes={i for i,v in d.items() if v.get('Estado')=='vigente'}
    cita=vigentes<=citadas and citadas<=set(d) and all(p in readme for p in ('docs/decisiones.md','docs/limitaciones.md'))
    resultados.append(('DEC-3','trazabilidad del README',cita,f'citadas={sorted(citadas)}; faltan={sorted(vigentes-citadas)}'))
    origenes={o.strip() for v in l.values() for o in v['origen'].split(',')}
    esperados=origenes_de_codigo()
    coherencia=esperados==origenes
    resultados.append(('DEC-4','orígenes de límites',coherencia,f'faltan={sorted(esperados-origenes)}; sobran={sorted(origenes-esperados)}'))
    riesgos_por_id={r['id']:r for r in riesgos.RIESGOS}
    problemas=[]
    for id_,f in l.items():
        r=riesgos_por_id.get(f['riesgo'])
        if not r: problemas.append(f'{id_}: riesgo inexistente');continue
        if r['estado'] not in ('parcial','aceptada'): problemas.append(f'{id_}: riesgo declarado verificado')
        if not (len(f['efecto'])>=30 and len(f['decision'])>=30): problemas.append(f'{id_}: detalle insuficiente')
        codigos=[o.rsplit(':',1)[-1] for o in f['origen'].split(',')]
        if not set(codigos)&set(r.get('limites',[])): problemas.append(f'{id_}: código no aparece en límites de {r["id"]}')
    resultados.append(('DEC-5','riesgos residuales vinculados',not problemas,f'{len(l)} límites; inconsistencias={problemas}'))
    no_citados=sorted(set(l)-set(re.findall(r'\bLIM-\d{2}\b',readme)))
    resultados.append(('DEC-6','README declara los límites',not no_citados,'sin citar='+str(no_citados)))
    # Una prueba automatizada NO sustituye una persona externa. No pasar en vacío.
    try:
        from verificar_transferencia import comprobaciones
        externa = all(ok for _,_,ok,_ in comprobaciones())
    except Exception:
        externa=False
    resultados.append(('DEC-7','transferencia real verificable',externa,'prueba realizada por persona ajena al desarrollo' if externa else 'pendiente prueba cruzada real; no se simula'))
    return resultados


def main():
    filas=comprobar()
    for id_,titulo,ok,detalle in filas:
        print(f"{'PASA' if ok else 'FALLA'} {id_}: {titulo} -> {detalle}")
    print(f'\n{sum(ok for _,_,ok,_ in filas)} de {len(filas)} comprobaciones cumplidas')
    return int(not all(ok for _,_,ok,_ in filas))

if __name__=='__main__':
    sys.exit(main())
