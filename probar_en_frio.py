"""Bloque 44: prueba real de clonación, instalación, pytest, arranque y consulta.

La instalación usa un venv nuevo dentro de un directorio temporal y necesita
acceso al índice de paquetes configurado en el equipo. No utiliza Gemini ni Docker.
Solo se prueba el código guardado en HEAD, por lo que primero hay que hacer commit.
"""
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from verificar_readme import bloques, cuerpo_de


def ejecutar(orden,cwd,timeout=600,env=None):
    r=subprocess.run(orden,cwd=cwd,env=env,timeout=timeout,capture_output=True,
                     text=True,encoding='utf-8',errors='replace')
    linea=(r.stdout+'\n'+r.stderr).strip().splitlines()
    return r.returncode, next((x for x in reversed(linea) if x.strip()),'')[:180]


def paso(numero,descripcion,ok,detalle):
    print(f'{"PASA" if ok else "FALLA"} FRIO-{numero}: {descripcion} -> {detalle}',flush=True)
    return bool(ok)


def extraer_comandos(texto,seccion,sistema):
    """Recoge TODOS los bloques del sistema dentro de la sección.

    El README tiene primero un bloque Docker Compose y después otro de
    uvicorn. Detenerse en el primero ocultaba el comando de arranque local.
    """
    cuerpo=cuerpo_de(texto,seccion)
    lenguaje='powershell' if sistema=='nt' else 'bash'
    comandos=[]
    for lang,codigo in bloques(cuerpo):
        if lang.strip().lower()==lenguaje:
            comandos.extend(x.strip() for x in codigo.splitlines()
                            if x.strip() and not x.lstrip().startswith('#'))
    return comandos


def interprete(raiz):
    if os.name=='nt':return raiz/'.venv'/'Scripts'/'python.exe'
    return raiz/'.venv'/'bin'/'python'


def libre(puerto):
    with socket.socket() as sock:
        return sock.connect_ex(('127.0.0.1',puerto))!=0


def consultar(puerto,ruta,datos=None):
    payload=json.dumps(datos).encode('utf-8') if datos is not None else None
    req=urllib.request.Request(f'http://127.0.0.1:{puerto}{ruta}',data=payload,
                               headers={'Content-Type':'application/json'} if payload else {})
    with urllib.request.urlopen(req,timeout=4) as respuesta:
        return respuesta.status,json.load(respuesta)


def main():
    codigo=Path.cwd()
    esperados=['README.md','verificar_readme.py','probar_en_frio.py','requirements-dev.txt']
    # Los archivos principales deben estar realmente en HEAD, no solo en el directorio.
    check=subprocess.run(['git','ls-files','--',*esperados],capture_output=True,text=True)
    versionados=set(check.stdout.splitlines())
    cambios=subprocess.run(['git','status','--porcelain','--',*esperados],capture_output=True,text=True)
    if not set(esperados)<=versionados or cambios.stdout.strip():
        paso(1,'clon limpio',False,'falta hacer commit del README, scripts o dependencias')
        return 1
    try:
        with tempfile.TemporaryDirectory(prefix='archive-ai-b44-') as carpeta:
            clon=Path(carpeta)/'proyecto'
            try:rc,out=ejecutar(['git','clone','--quiet','--local',str(codigo),str(clon)],codigo,timeout=90)
            except (OSError,subprocess.TimeoutExpired) as e:
                paso(1,'clon limpio',False,str(e));return 1
            if not paso(1,'clon limpio',rc==0 and (clon/'README.md').exists(),out or 'README del commit disponible'):
                return 1
            texto=(clon/'README.md').read_text(encoding='utf-8')
            instalacion=extraer_comandos(texto,'instalacion',os.name)
            instalar=next((x for x in instalacion if '-m pip install -r ' in x),None)
            venv=next((x for x in instalacion if re.search(r'-m venv\s+\.venv',x)),None)
            if not instalar or not venv:
                paso(2,'instalación',False,'faltan comandos venv/pip en README del clon')
                return 1
            m=re.search(r'-m pip install -r\s+([^\s]+)',instalar)
            req=m.group(1) if m else None
            if not req or not (clon/req).is_file():
                paso(2,'instalación',False,'requirements-dev no está disponible en el clon')
                return 1
            print('Instalando dependencias en un entorno virtual NUEVO...',flush=True)
            try:
                rc,out=ejecutar([sys.executable,'-m','venv',str(clon/'.venv')],clon,timeout=90)
                if rc:paso(2,'instalación',False,out);return 1
                py=interprete(clon)
                rc,out=ejecutar([str(py),'-m','pip','install','-r',req],clon,timeout=600)
            except (OSError,subprocess.TimeoutExpired) as e:
                paso(2,'instalación',False,f'{type(e).__name__}: {e}');return 1
            if not paso(2,'instalación',rc==0,out or 'dependencias instaladas'):
                return 1
            if 'python -m pytest -q' not in cuerpo_de(texto,'pruebas'):
                paso(3,'pruebas',False,'README no incluye python -m pytest -q')
                return 1
            print('Ejecutando pytest completo en el clon...',flush=True)
            try:rc,out=ejecutar([str(py),'-m','pytest','-q'],clon,timeout=180)
            except (OSError,subprocess.TimeoutExpired) as e:
                paso(3,'pruebas',False,f'{type(e).__name__}: {e}');return 1
            if not paso(3,'pruebas',rc==0,out):return 1
            arranque=extraer_comandos(texto,'arrancar',os.name)
            linea=next((x for x in arranque if '-m uvicorn ' in x),None)
            match=re.search(r'-m uvicorn\s+([\w.]+:[\w]+)\s+--host\s+127\.0\.0\.1\s+--port\s+(\d+)',linea or '')
            if not match:
                paso(4,'arranque',False,'README no contiene arranque uvicorn local reproducible')
                return 1
            modulo,puerto=match.group(1),int(match.group(2))
            if not libre(puerto):
                paso(4,'arranque',False,f'puerto local {puerto} ocupado')
                return 1
            env=dict(os.environ)
            env['ARCHIVE_AI_MODO']='demo'
            env['PYTHONUTF8']='1'
            env.pop('GEMINI_API_KEY',None)
            env.pop('GOOGLE_API_KEY',None)
            env.pop('PYTHONPATH',None)
            env.pop('VIRTUAL_ENV',None)
            proceso=subprocess.Popen([str(py),'-m','uvicorn',modulo,'--host','127.0.0.1','--port',str(puerto)],
                  cwd=clon,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            try:
                salud=None
                limite=time.monotonic()+45
                while time.monotonic()<limite:
                    if proceso.poll() is not None:break
                    try:
                        estado,salud=consultar(puerto,'/salud')
                        if estado==200:break
                    except Exception:pass
                    time.sleep(0.6)
                if not paso(4,'arranque',salud is not None and salud.get('estado')=='ok',str(salud)):
                    return 1
                try:
                    status,respuesta=consultar(puerto,'/consultar',
                        {'pregunta':'¿Qué metadatos identifican un documento?'})
                    ok=(status==200 and respuesta.get('estado')=='completado'
                        and any(f.get('id')=='RAG-001' for f in respuesta.get('fuentes',[]))
                        and '[1]' in respuesta.get('respuesta',''))
                    if not paso(5,'consulta documental',ok,f'HTTP {status}, estado {respuesta.get("estado")}, fuentes {len(respuesta.get("fuentes",[]))}'):
                        return 1
                except Exception as e:
                    paso(5,'consulta documental',False,f'{type(e).__name__}: {e}')
                    return 1
            finally:
                proceso.terminate()
                try:proceso.wait(timeout=10)
                except subprocess.TimeoutExpired:proceso.kill();proceso.wait()
    except Exception as e:
        print(f'FALLA FRIO: {type(e).__name__}: {e}')
        return 1
    print('\n5 de 5 pasos cumplidos')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
