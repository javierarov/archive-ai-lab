"""Genera un registro únicamente cuando existen datos reales de una prueba con otra persona."""
from datetime import date
from pathlib import Path
import hashlib
import json
import sys
import transferencia as t

REGISTRO = Path('docs/prueba_transferencia.md')


def huella():
    return hashlib.sha256(json.dumps({"persona":t.PERSONA,"fecha":t.FECHA,
        "pasadas":t.PASADAS,"observaciones":t.OBSERVACIONES},
        sort_keys=True,ensure_ascii=True).encode()).hexdigest()[:12]


def contenido():
    if not (t.PRUEBA_REALIZADA and t.PERSONA.strip() and t.FECHA and t.PASADAS):
        raise ValueError('La sesión de transferencia real sigue pendiente; no se puede generar evidencia.')
    lineas=['# Prueba cruzada de transferencia · Archive AI Lab','',
      'Participante: '+t.PERSONA, 'Fecha: '+t.FECHA,
      'Huella de la sesión: '+huella(), '',
      '**Método:** otra persona utiliza únicamente README.md y docs/api.md.', '',
      '| Pasada | Minutos hasta primera respuesta | Preguntas al autor | Primera respuesta | Nota |',
      '|---|---:|---:|---|---|']
    for p in t.PASADAS:
        lineas.append('| {id} | {minutos} | {preguntas} | {primera_respuesta} | {nota} |'.format(**p))
    lineas += ['', '| Observación | Pasada | Paso | Hecho observado | Causa | Decisión | Estado | Referencia |',
              '|---|---|---|---|---|---|---|---|']
    for o in t.OBSERVACIONES:
        lineas.append('| {id} | {pasada} | {paso} | {observacion} | {causa} | {decision} | {estado} | {ref} |'.format(**o))
    lineas += ['', 'Las conclusiones corresponden solo a la sesión registrada y no representan una evaluación estadística.', '']
    return '\n'.join(lineas)


def main(args):
    try: salida=contenido()
    except (ValueError, KeyError) as e:
        print('PENDIENTE TRANSFERENCIA:',e)
        return 1
    if '--comprobar' in args:
        ok=REGISTRO.exists() and REGISTRO.read_text(encoding='utf-8') == salida
        print('PASA transferencia vigente' if ok else 'FALLA: registro ausente o desactualizado')
        return int(not ok)
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text(salida,encoding='utf-8')
    print('Registro real generado:',REGISTRO)
    return 0

if __name__=='__main__':
    raise SystemExit(main(sys.argv[1:]))
