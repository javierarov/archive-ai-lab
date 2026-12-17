"""Bloque 44: el propio verificador también debe detectar fallos."""
from contar_friccion import normal, secciones
from verificar_readme import (
    secciones_presentes, variables, puertos, sin_secretos,
    version_de_python, bloques, cuerpo_de,
)


def test_normalizacion_de_encabezados():
    assert normal('Configuración')=='configuracion'
    assert 'instalacion' in secciones('## Instalación\nPasos\n')


def test_omite_seccion_y_detecta_fallo():
    ok,detalle=secciones_presentes('## Requisitos\nTexto\n')
    assert not ok and 'Instalación' in detalle


def test_detecta_variable_faltante():
    txt='## Configuración\n| `API_PORT` | (configuracion) | puerto |'
    ok,detalle=variables(txt,env_texto='API_PORT=8765\nGEMINI_API_KEY=\n',compose_texto='${API_PORT:-8765}${GEMINI_API_KEY:-}')
    assert not ok and 'GEMINI_API_KEY' in detalle


def test_detecta_puerto_desactualizado():
    ok,detalle=puertos('http://127.0.0.1:8765',compose_texto='127.0.0.1:${API_PORT:-8765}:8000\n127.0.0.1:${INTERFAZ_PORT:-8088}:8080')
    assert not ok and '8088' in detalle


def test_detecta_forma_de_secreto_sintetica():
    ok,detalle=sin_secretos('AIza'+'x'*35)
    assert not ok and 'clave' in detalle


def test_detecta_desfase_python():
    ok,detalle=version_de_python('Se necesita Python 3.10', docker_texto='FROM python:3.11-slim')
    assert not ok and '3.11' in detalle


def test_extrae_comandos_del_readme():
    fuente='## Instalación\n```powershell\npython -m venv .venv\n```\n'
    assert bloques(cuerpo_de(fuente,'instalacion'))==[('powershell','python -m venv .venv\n')]



def test_arranque_extrae_comando_local_del_segundo_bloque():
    from probar_en_frio import extraer_comandos
    readme = ("## Cómo arrancar\n"
              "```powershell\ndocker compose up -d\n```\n"
              "```powershell\n$env:ARCHIVE_AI_MODO=\"demo\"\n"
              ".\\.venv\\Scripts\\python.exe -m uvicorn servicio.main:app "
              "--host 127.0.0.1 --port 9876\n```\n"
              "```bash\nARCHIVE_AI_MODO=demo ./.venv/bin/python -m uvicorn "
              "servicio.main:app --host 127.0.0.1 --port 9876\n```\n")
    windows = extraer_comandos(readme, 'arrancar', 'nt')
    linux = extraer_comandos(readme, 'arrancar', 'posix')
    assert len(windows) == 3
    assert windows[0] == 'docker compose up -d'
    assert '-m uvicorn servicio.main:app' in windows[-1]
    assert len(linux) == 1
    assert '-m uvicorn servicio.main:app' in linux[0]
