"""Documentación reproducible de endpoints del laboratorio (Bloque 45).

Uso: python generar_api_md.py [--comprobar]
- --comprobar falla si docs/api.md no representa el código y los ejemplos actuales.
- No usa red, Docker ni Gemini; fuerza ARCHIVE_AI_MODO=demo temporalmente.
"""
import contextlib
import hashlib
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient
from ejemplos_api import EJEMPLOS
from servicio.main import app
import servicio_rag as rag

RUTA = Path("docs/api.md")


def huella():
    datos = {"openapi": app.openapi(), "ejemplos": EJEMPLOS}
    return hashlib.sha256(json.dumps(datos, sort_keys=True, ensure_ascii=True).encode()).hexdigest()[:12]


@contextlib.contextmanager
def modo_demo():
    previo = os.environ.get("ARCHIVE_AI_MODO")
    os.environ["ARCHIVE_AI_MODO"] = "demo"
    try:
        yield
    finally:
        if previo is None:
            os.environ.pop("ARCHIVE_AI_MODO", None)
        else:
            os.environ["ARCHIVE_AI_MODO"] = previo


def ejecutar_ejemplos():
    vistos = set()
    filas = []
    anterior = rag.RUTA_AUDITORIA
    try:
      with TemporaryDirectory() as tmp, modo_demo(), TestClient(app, raise_server_exceptions=False) as cliente:
        rag.RUTA_AUDITORIA = Path(tmp) / "auditoria_api_b45.jsonl"
        for e in EJEMPLOS:
            if e['id'] in vistos:
                raise ValueError('ID de ejemplo duplicado: ' + e['id'])
            vistos.add(e['id'])
            kw = {'json': e['json']} if 'json' in e else {}
            respuesta = cliente.request(e['metodo'], e['ruta'], **kw)
            if respuesta.status_code != e['esperado']:
                raise AssertionError(f"{e['id']} HTTP {respuesta.status_code}; esperado {e['esperado']}")
            try:
                cuerpo = respuesta.json()
            except ValueError as error:
                raise AssertionError(f"{e['id']} no devolvió JSON") from error
            filas.append((e, respuesta.status_code, cuerpo))
    finally:
        rag.RUTA_AUDITORIA = anterior
    return filas


def render():
    especificacion = app.openapi()
    filas = ejecutar_ejemplos()
    lineas = ["# Referencia de la API · Archive AI Lab", "",
        "Esta página se genera a partir de OpenAPI y de peticiones ejecutadas en memoria con el modo **demo**. No mide Gemini ni ChromaDB reales.",
        "", f"Huella del contrato y ejemplos: `{huella()}`", "",
        "## Contrato OpenAPI", "",
        "FastAPI expone el contrato interactivo en `http://127.0.0.1:8765/docs` cuando Docker Compose está activo.",
        "", "| Método | Ruta | Propósito | Respuestas declaradas por OpenAPI |",
        "|---|---|---|---|" ]
    for ruta, metodos in especificacion['paths'].items():
        for metodo, operacion in metodos.items():
            codigos = ", ".join(sorted(operacion.get('responses', {})))
            proposito = (operacion.get('summary') or operacion.get('description') or '').replace('|','/')
            lineas.append(f"| {metodo.upper()} | `{ruta}` | {proposito} | {codigos} |")
    lineas += ["", "## Esquemas y reglas", "",
        "- `POST /consultar`: JSON con `pregunta` obligatoria, texto de entre 3 y 500 caracteres, sin espacios iniciales o finales.",
        "- Respuesta de consulta: `estado`, `respuesta` y `fuentes`, con `numero`, `id` y `titulo` por fuente.",
        "- `GET /salud`: cuerpo JSON con `estado` igual a `ok` cuando el servicio está disponible.",
        "- Código 200 con `sin_contexto_seguro` o `sin_citas_verificables` es abstención, no un error HTTP.",
        "- Los errores 422, 404 y 405 usan el contrato uniforme de `servicio/errores.py`. Los cuerpos de abajo se obtuvieron realmente.",
        "", "## Ejemplos ejecutados en modo demo", ""]
    for e,estado,cuerpo in filas:
        entrada = {"metodo":e['metodo'], "ruta":e['ruta']}
        if 'json' in e: entrada['json'] = e['json']
        lineas += [f"### {e['id']}: {e['titulo']}", "",
            "**Petición**", "", "```json", json.dumps(entrada,ensure_ascii=False,indent=2), "```", "",
            f"**Respuesta HTTP {estado}**", "", "```json", json.dumps(cuerpo,ensure_ascii=False,indent=2), "```", ""]
    lineas += ["## Seguridad y límites", "",
        "- Todas las peticiones de esta referencia se ejecutan contra dobles simulados, sin credenciales reales.",
        "- Las citas existentes pueden no demostrar la verdad de una afirmación; revisa `docs/registro_alucinaciones.md`.",
        "- El servicio expuesto no exige autenticación ni revisión humana obligatoria; es un laboratorio educativo.",
        "- Para regenerar: `python generar_api_md.py`. Para verificar vigencia: `python generar_api_md.py --comprobar`.", ""]
    return '\n'.join(lineas)


def main(argumentos):
    contenido = render()
    if '--comprobar' in argumentos:
        if not RUTA.exists() or RUTA.read_text(encoding='utf-8') != contenido:
            print('FALLA API-DOC: docs/api.md ausente o no coincide con contrato y ejemplos actuales')
            return 1
        print(f'PASA API-DOC: referencia vigente, {len(EJEMPLOS)} ejemplos HTTP reales del modo demo')
        return 0
    RUTA.parent.mkdir(parents=True,exist_ok=True)
    RUTA.write_text(contenido,encoding='utf-8')
    print(f'Referencia generada: {RUTA} ({len(EJEMPLOS)} ejemplos ejecutados)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
