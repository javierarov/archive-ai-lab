"""Verificación cruzada del README de Archive AI Lab (Bloque 44).

Uso desde la raíz: python verificar_readme.py
No requiere Docker, red ni credenciales; README-8 ejecuta pytest local.
"""
import re
import subprocess
import sys
from pathlib import Path

from contar_friccion import SECCIONES, normal, secciones

README=Path('README.md')
ENV=Path('.env.example')
COMPOSE=Path('compose.yaml')
DOCKER=Path('Dockerfile')
CLAVE_GOOGLE=re.compile(r'AIza[A-Za-z0-9_-]{30,}')
ASIGNACION=re.compile(r'\b(?:[A-Z_]*(?:KEY|TOKEN|PASSWORD|SECRET)[A-Z_]*)\s*=\s*(?!\s|\*|\.|<|\$|TU_|tu_)[A-Za-z0-9_-]{12,}', re.I)


def cuerpo_de(texto, clave):
    for titulo,cuerpo in secciones(texto).items():
        if normal(clave) in titulo: return cuerpo
    return ''


def secciones_presentes(texto):
    titulos=secciones(texto)
    faltan=[n for n in SECCIONES if not any(normal(n) in t for t in titulos)]
    return (not faltan, '11 secciones presentes' if not faltan else 'faltan: '+', '.join(faltan))


def variables(texto, env_texto=None, compose_texto=None):
    env_texto=ENV.read_text(encoding='utf-8') if env_texto is None else env_texto
    compose_texto=COMPOSE.read_text(encoding='utf-8') if compose_texto is None else compose_texto
    declaradas=set(re.findall(r'(?m)^([A-Z][A-Z0-9_]*)\s*=',env_texto))
    requeridas=set(re.findall(r'\$\{([A-Z][A-Z0-9_]*)[:-]',compose_texto))
    cuerpo=cuerpo_de(texto,'configuracion')
    problemas=[]
    for var in sorted(declaradas | requeridas):
        if var not in declaradas: problemas.append(var+' falta en .env.example')
        lineas=[l for l in cuerpo.splitlines() if f'`{var}`' in l]
        if not lineas: problemas.append(var+' no documentada')
        elif not any(re.search(r'\((?:secreto|configuracion)\)',normal(l)) for l in lineas):
            problemas.append(var+' no tiene etiqueta')
    for var in sorted(declaradas - requeridas):
        if var not in cuerpo: problemas.append(var+' no figura en configuración')
    return (not problemas, f'{len(declaradas)} variables documentadas' if not problemas else '; '.join(problemas))


def bloques(texto):
    """Lee pares (etiqueta de lenguaje, código) de los bloques Markdown."""
    return re.findall(r'```([^\n]*)\n(.*?)```',texto,re.S)


def comandos_validos(texto):
    vistos=0; problemas=[]
    for lenguaje,codigo in bloques(texto):
        if normal(lenguaje.strip()) not in ('powershell','bash','sh'): continue
        for linea in codigo.splitlines():
            l=linea.strip()
            if not l or l.startswith('#'): continue
            m=re.search(r'-m\s+pip\s+install\s+-r\s+([\w.-]+)',l)
            if m:
                vistos+=1
                if not Path(m.group(1)).is_file(): problemas.append('no existe '+m.group(1))
            m=re.search(r'(?<![\w/])(?:python|python3|[\\/]python(?:\.exe)?)\s+([\w./\\-]+\.py)(?:\s|$)',l)
            if m:
                vistos+=1
                if not Path(m.group(1)).is_file(): problemas.append('no existe '+m.group(1))
            if re.search(r'-m\s+(?:venv|uvicorn|pytest)\b',l): vistos+=1
    if vistos<5: problemas.append(f'solo {vistos} comandos verificables')
    return (not problemas, f'{vistos} comandos verificables' if not problemas else '; '.join(problemas))


def rutas_validas(texto):
    rutas=set()
    for candidato in re.findall(r'`([^`\n]+)`',texto):
        if ' ' in candidato or '<' in candidato or '*' in candidato: continue
        if candidato.startswith(('http','GET ','POST ','/', './','.\\')): continue
        if re.fullmatch(r'[\w./-]+(?:\.py|\.md|\.txt|\.yaml|\.example|\.json)',candidato):
            rutas.add(candidato)
    fallos=[r for r in sorted(rutas) if not Path(r).exists()]
    if not rutas: return False,'ninguna ruta comprobable'
    return (not fallos,f'{len(rutas)} rutas existentes' if not fallos else 'no existen: '+', '.join(fallos))


def puertos(texto, compose_texto=None):
    compose_texto=COMPOSE.read_text(encoding='utf-8') if compose_texto is None else compose_texto
    defaults=re.findall(r'127\.0\.0\.1:\$\{\w+:-([0-9]+)\}:[0-9]+',compose_texto)
    faltan=[p for p in defaults if f'127.0.0.1:{p}' not in texto]
    if len(defaults)<2: return False,'compose.yaml no declara los dos puertos esperados'
    return (not faltan,'puertos '+', '.join(defaults) if not faltan else 'no documentados: '+', '.join(faltan))


def sin_secretos(texto):
    problemas=[]
    if CLAVE_GOOGLE.search(texto): problemas.append('valor con forma de clave Google')
    if ASIGNACION.search(texto): problemas.append('asignación con forma de secreto')
    proc=subprocess.run(['git','ls-files','--','.env','interfaz/.env'],capture_output=True,text=True)
    if proc.returncode==0 and proc.stdout.strip(): problemas.append('.env versionado')
    return (not problemas,'sin patrones de credenciales ni .env versionado' if not problemas else '; '.join(problemas))


def version_de_python(texto,docker_texto=None):
    docker_texto=DOCKER.read_text(encoding='utf-8') if docker_texto is None else docker_texto
    m=re.search(r'FROM\s+python:(\d+\.\d+)',docker_texto)
    if not m:return False,'versión base no identificada'
    v=m.group(1)
    ok=f'Python {v}' in texto
    return ok, f'Python {v} coincide con imagen' if ok else 'la imagen usa '+v+' y no está declarada'


def pruebas_ejecutan(texto):
    if 'python -m pytest -q' not in texto: return False,'README sin comando de pytest'
    r=subprocess.run([sys.executable,'-m','pytest','-q'],capture_output=True,text=True,encoding='utf-8',errors='replace')
    salida=(r.stdout+r.stderr).strip().splitlines()
    resumen=next((x for x in reversed(salida) if ' passed' in x or ' failed' in x),'sin resumen')
    return (r.returncode==0, resumen[:160])


def main():
    try: texto=README.read_text(encoding='utf-8')
    except OSError as e:
        print(f'FALLA README-1: no existe README.md: {e}');return 1
    checks=[
        ('README-1','secciones',lambda:secciones_presentes(texto)),
        ('README-2','variables',lambda:variables(texto)),
        ('README-3','comandos',lambda:comandos_validos(texto)),
        ('README-4','rutas',lambda:rutas_validas(texto)),
        ('README-5','puertos',lambda:puertos(texto)),
        ('README-6','secretos',lambda:sin_secretos(texto)),
        ('README-7','Python de imagen',lambda:version_de_python(texto)),
        ('README-8','pruebas',lambda:pruebas_ejecutan(texto)),
    ]
    total=0
    for clave,nombre,fn in checks:
        try:ok,detalle=fn()
        except Exception as e:ok,detalle=False,f'error {type(e).__name__}: {e}'
        print(f'{"PASA" if ok else "FALLA"} {clave}: {nombre} -> {detalle}')
        total+=bool(ok)
    print(f'\n{total} de {len(checks)} comprobaciones cumplidas')
    return 0 if total==len(checks) else 1

if __name__=='__main__':
    raise SystemExit(main())
