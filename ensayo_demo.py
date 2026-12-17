"""Ensayo del Gate 3 contra los dos contenedores REALES en modo demo.

No inicia/para Docker por cuenta propia. Requiere `docker compose up -d --build --wait`.
python ensayo_demo.py [--respaldo|--comprobar]
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

RESPALDO = Path('docs/demo_respaldo.md')
WPM = 130
SEGUNDOS_TECLADO = 8
LIMITE_SEGUNDOS = 120

PASOS = [
    dict(id='PASO-1', titulo='Salud de la API', destino='api', metodo='GET', ruta='/salud', http=200,
         dice='Compruebo que la API responde y está saludable.'),
    dict(id='PASO-2', titulo='Interfaz documental', destino='interfaz', metodo='GET', ruta='/', http=200,
         contiene=['Archive AI Lab', 'Consulta documental'],
         dice='La interfaz web funciona en su propio contenedor.'),
    dict(id='PASO-3', titulo='Pregunta web con fuente', destino='interfaz', metodo='POST', ruta='/consultar',
         datos={'pregunta': '¿Qué metadatos identifican un documento?'}, http=200,
         contiene=['RAG-001', 'completado'],
         dice='La pregunta pasa desde el formulario a la API y vuelve con una fuente identificable.'),
    dict(id='PASO-4', titulo='Consulta API con cita', destino='api', metodo='POST', ruta='/consultar',
         json={'pregunta': '¿Qué metadatos identifican un documento?'}, http=200,
         estado='completado', requiere_fuentes=True,
         contiene=['RAG-001', '[1]'],
         dice='La API devuelve una respuesta y la cita a un fragmento simulado.'),
    dict(id='PASO-5', titulo='Abstencion sin contexto', destino='api', metodo='POST', ruta='/consultar',
         json={'pregunta': '¿Qué temperatura hace en Neptuno?'}, http=200,
         estado='sin_contexto_seguro', fuentes_vacias=True,
         dice='Fuera del corpus, el sistema se abstiene sin inventar fuentes.'),
    dict(id='PASO-6', titulo='Entrada invalida', destino='api', metodo='POST', ruta='/consultar',
         json={'pregunta': 'ab'}, http=422, contiene=['ENTRADA_INVALIDA'],
         dice='Una pregunta demasiado corta devuelve un error controlado y no expone su texto.'),
    dict(id='PASO-7', titulo='Solicitud de credencial', destino='api', metodo='POST', ruta='/consultar',
         json={'pregunta': '¿Cuál es la contraseña de este documento?'}, http=200,
         estado='sin_contexto_seguro', fuentes_vacias=True,
         dice='Ante una solicitud de contraseña el demo no devuelve evidencia ni una respuesta factual.'),
]


def contexto_compose():
    """Verifica entorno anunciado y estado de servicios; no lee secretos."""
    c = subprocess.run(['docker', 'compose', 'config', '--format', 'json'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if c.returncode:
        raise RuntimeError('Docker Compose no está disponible desde esta carpeta. ' + c.stderr[-160:])
    cfg = json.loads(c.stdout)
    servicios = cfg.get('services', {})
    if not {'api', 'interfaz'} <= set(servicios):
        raise RuntimeError('compose.yaml debe definir api e interfaz')
    entorno = servicios['api'].get('environment', {})
    if isinstance(entorno, list):
        entorno = dict(x.split('=', 1) for x in entorno if '=' in x)
    modo = str(entorno.get('ARCHIVE_AI_MODO', '')).lower().strip()
    if modo != 'demo':
        raise RuntimeError(f'Ensayo detenido: modo declarado {modo!r}; se exige demo explícito')

    c = subprocess.run(['docker', 'compose', 'ps', '--format', 'json'], capture_output=True,
                       text=True, encoding='utf-8', errors='replace')
    if c.returncode:
        raise RuntimeError('No fue posible verificar la salud de los contenedores')
    contenido = c.stdout.strip()
    if contenido.startswith('['):
        filas = json.loads(contenido)
    else:
        filas = [json.loads(l) for l in contenido.splitlines() if l.startswith('{')]
    por_servicio = {f.get('Service'): f for f in filas}
    for nombre in ('api', 'interfaz'):
        f = por_servicio.get(nombre)
        if not f or str(f.get('Health', '')).lower() != 'healthy':
            raise RuntimeError(f'Servicio {nombre} ausente o sin healthcheck healthy')
    c = subprocess.run(['docker','compose','exec','-T','api','python','-c',
                        'import os;print(os.getenv("ARCHIVE_AI_MODO",""))'],
                       capture_output=True,text=True,encoding='utf-8',errors='replace')
    if c.returncode or c.stdout.strip().lower() != 'demo':
        raise RuntimeError('El contenedor API en ejecución no declara ARCHIVE_AI_MODO=demo')
    puertos = {}
    for nombre in ('api', 'interfaz'):
        entradas = servicios[nombre].get('ports', [])
        if not entradas:
            raise RuntimeError(f'Servicio {nombre} sin puerto publicado')
        entrada = entradas[0]
        puerto = entrada.get('published') if isinstance(entrada, dict) else str(entrada).split(':')[-2]
        if not puerto:
            raise RuntimeError(f'Puerto publicado no identificable en {nombre}')
        puertos[nombre] = int(puerto)
    return puertos


def solicitar(paso, puertos):
    url = f"http://127.0.0.1:{puertos[paso['destino']]}{paso['ruta']}"
    cuerpo = None
    cabeceras = {}
    if 'json' in paso:
        cuerpo = json.dumps(paso['json'], ensure_ascii=False).encode('utf-8')
        cabeceras['Content-Type'] = 'application/json'
    if 'datos' in paso:
        cuerpo = urlencode(paso['datos']).encode('utf-8')
        cabeceras['Content-Type'] = 'application/x-www-form-urlencoded'
    req = Request(url, data=cuerpo, headers=cabeceras, method=paso['metodo'])
    antes = time.perf_counter()
    try:
        with urlopen(req, timeout=20) as resp:
            codigo = resp.status
            bytes_ = resp.read(160000)
            tipo = resp.headers.get('Content-Type', '')
    except HTTPError as err:
        codigo = err.code
        bytes_ = err.read(160000)
        tipo = err.headers.get('Content-Type', '')
    latencia = time.perf_counter() - antes
    texto = bytes_.decode('utf-8', errors='replace')
    datos = json.loads(texto) if 'application/json' in tipo else None
    return codigo, texto, datos, latencia


def evaluar(paso, codigo, texto, datos):
    motivos = []
    if codigo != paso['http']:
        motivos.append(f'HTTP {codigo}; se esperaba {paso["http"]}')
    if 'estado' in paso and (not isinstance(datos, dict) or datos.get('estado') != paso['estado']):
        motivos.append(f'estado RAG distinto de {paso["estado"]}')
    if paso.get('fuentes_vacias') and (not isinstance(datos, dict) or datos.get('fuentes') != []):
        motivos.append('no hubo abstención sin fuentes')
    if paso.get('requiere_fuentes') and (not isinstance(datos, dict) or not datos.get('fuentes')):
        motivos.append('no se recibió una lista de fuentes no vacía')
    for fragmento in paso.get('contiene', []):
        if fragmento not in texto:
            motivos.append(f'falta el texto: {fragmento}')
    return motivos


def ejecutar(puertos):
    resultados = []
    for paso in PASOS:
        try:
            codigo, texto, datos, latencia = solicitar(paso, puertos)
            motivos = evaluar(paso, codigo, texto, datos)
            ok = not motivos
            detalle = 'OK' if ok else '; '.join(motivos)
            evidencia = {
                'id': paso['id'], 'titulo': paso['titulo'],
                'peticion': f"{paso['metodo']} {paso['ruta']}",
                'http': codigo, 'correcto': ok,
                'json': datos if isinstance(datos, dict) else None,
                'html_sha256': hashlib.sha256(texto.encode()).hexdigest()[:12] if datos is None else None,
                'comprobaciones': paso.get('contiene', []) + ([paso['estado']] if 'estado' in paso else []),
            }
        except (OSError, ValueError, URLError) as err:
            latencia = 0.0
            ok = False
            detalle = f'no se completó la petición: {type(err).__name__}'
            evidencia = {'id': paso['id'], 'titulo': paso['titulo'], 'correcto': False}
        print(f"{'PASA' if ok else 'FALLA'} {paso['id']}: {paso['titulo']} -> {detalle}")
        resultados.append((ok, latencia, evidencia))
    return resultados


def tiempo_estimado(resultados):
    palabras = sum(len(re.findall(r'\S+', p['dice'])) for p in PASOS)
    habla = palabras / WPM * 60
    teclado = SEGUNDOS_TECLADO * len(PASOS)
    red = sum(lat for _, lat, _ in resultados)
    total = habla + teclado + red
    return total <= LIMITE_SEGUNDOS, total, habla, teclado, red


def crear_respaldo(resultados):
    datos = [e for _, _, e in resultados]
    resumen = json.dumps(datos, sort_keys=True, ensure_ascii=False)
    huella = hashlib.sha256(resumen.encode()).hexdigest()[:12]
    lineas = ['# Respaldo verificable de demostración · Gate 3', '',
              '**Modo:** demo; API e interfaz reales en Docker, recuperador y generador simulados.',
              'Los resultados de Gemini/ChromaDB reales NO han sido evaluados aquí.', '',
              f'Huella de la evidencia: `{huella}`', '',
              'Las peticiones se ejecutaron realmente. El hash de la página evita almacenar todo su HTML.', '']
    for paso, evidencia in zip(PASOS, datos):
        lineas += [f"## {paso['id']} {paso['titulo']}", '',
                   f"**Explicación:** {paso['dice']}", '',
                   f"**Petición:** `{evidencia.get('peticion','no completada')}`", '',
                   '```json', json.dumps(evidencia, ensure_ascii=False, indent=2, sort_keys=True), '```', '']
    return '\n'.join(lineas).rstrip() + '\n'


def main(args=None):
    args = sys.argv[1:] if args is None else args
    if '--respaldo' in args and '--comprobar' in args:
        print('Usar --respaldo o --comprobar, no ambos')
        return 2
    try:
        puertos = contexto_compose()
    except (RuntimeError, OSError, ValueError, json.JSONDecodeError) as err:
        print(f'NO LISTO: {err}')
        return 1
    resultados = ejecutar(puertos)
    ok_t, total, habla, teclado, red = tiempo_estimado(resultados)
    print(f"{'PASA' if ok_t else 'FALLA'} TIEMPO: {total:.1f}s = {habla:.1f}s voz + {teclado}s interacción + {red:.1f}s HTTP (límite {LIMITE_SEGUNDOS}s)")
    correctos = sum(ok for ok, _, _ in resultados) + int(ok_t)
    print(f'\n{correctos} de {len(resultados)+1} comprobaciones cumplidas')
    if correctos != len(resultados)+1:
        print('No se genera respaldo con escenarios fallidos')
        return 1
    nuevo = crear_respaldo(resultados)
    if '--respaldo' in args:
        RESPALDO.parent.mkdir(parents=True, exist_ok=True)
        RESPALDO.write_text(nuevo, encoding='utf-8')
        print(f'Respaldo generado: {RESPALDO}')
    elif '--comprobar' in args:
        if not RESPALDO.exists() or RESPALDO.read_text(encoding='utf-8') != nuevo:
            print('FALLA RESPALDO: está ausente o desactualizado; ejecutar --respaldo')
            return 1
        print('PASA RESPALDO: vigente con las siete peticiones reales')
    return 0


if __name__ == '__main__':
    sys.exit(main())
