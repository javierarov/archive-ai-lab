"""Seis reglas de la prueba externa. Deliberadamente FALLA mientras no se haga."""
import sys
from pathlib import Path
import transferencia as t
from registrar_transferencia import contenido,REGISTRO

CAUSAS={'documentacion','entorno','producto'}
ESTADOS={'resuelta','declarada'}


def comprobaciones():
    resultados=[]
    def registrar(codigo, titulo, pasa,detalle):
        resultados.append((codigo,titulo,pasa,detalle))
    ok=bool(t.PRUEBA_REALIZADA and t.PERSONA.strip() and t.FECHA and t.PASADAS)
    registrar('TRA-1','sesión externa identificada',ok,'sesión real registrada' if ok else 'pendiente una persona y una sesión real')
    ids=[p.get('id') for p in t.PASADAS]
    validas=bool(ids and len(ids)==len(set(ids)) and all(p.get('minutos',-1)>=0 and p.get('preguntas',-1)>=0 and isinstance(p.get('primera_respuesta'),bool) for p in t.PASADAS))
    registrar('TRA-2','pasadas medidas',validas,f'{len(ids)} pasada(s) medibles' if validas else 'faltan mediciones reales')
    exito=any(p.get('primera_respuesta') and p.get('minutos',999)<=30 and p.get('preguntas',999)==0 for p in t.PASADAS)
    registrar('TRA-3','objetivo de transferencia',exito,'primera respuesta en 30 minutos sin ayuda' if exito else 'no consta una pasada exitosa sin ayuda')
    fallas=[o.get('id','?') for o in t.OBSERVACIONES if not all(o.get(k) for k in ('id','pasada','paso','observacion','causa','decision','estado','ref')) or o.get('causa') not in CAUSAS or o.get('estado') not in ESTADOS or o.get('pasada') not in ids]
    registrar('TRA-4','observaciones clasificadas',not fallas, f'observaciones={len(t.OBSERVACIONES)}, incompletas={fallas}')
    filas=Path('docs/limitaciones.md').read_text(encoding='utf-8') if Path('docs/limitaciones.md').exists() else ''
    sin_ref=[o.get('id','?') for o in t.OBSERVACIONES if o.get('causa')=='producto' and not (o.get('ref','').startswith('LIM-') and o['ref'] in filas)]
    registrar('TRA-5','límites del producto declarados',not sin_ref,'sin límites sin documentar: '+str(sin_ref))
    try: actualizado=bool(REGISTRO.exists() and REGISTRO.read_text(encoding='utf-8')==contenido())
    except (ValueError,KeyError): actualizado=False
    registrar('TRA-6','registro vigente',actualizado,'registro corresponde a la sesión' if actualizado else 'no hay registro real vigente')
    return resultados


def main():
    filas=comprobaciones()
    for codigo,nombre,pasa,detalle in filas:
        print(f"{'PASA' if pasa else 'FALLA'} {codigo}: {nombre} -> {detalle}")
    print(f'\n{sum(p for _,_,p,_ in filas)} de {len(filas)} comprobaciones cumplidas')
    return int(not all(p for _,_,p,_ in filas))

if __name__=='__main__':
    sys.exit(main())
