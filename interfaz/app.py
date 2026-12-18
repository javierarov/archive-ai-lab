"""Interfaz mínima del laboratorio documental. No almacena preguntas."""
import html
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs
from urllib.request import Request as URLRequest, urlopen

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response, JSONResponse
from pathlib import Path

app = FastAPI(title="Archive AI Lab · Interfaz", version="0.1.0")
API_URL = os.getenv("API_URL", "http://api:8000").rstrip("/")


def pagina(pregunta="", resultado="", error=""):
    pregunta = html.escape(pregunta, quote=True)
    resultado = html.escape(resultado)
    error = html.escape(error)
    fragmento = f"<section class='resultado'><h2>Respuesta documental</h2><pre>{resultado}</pre></section>" if resultado else ""
    mensaje = f"<p class='error' role='alert'>{error}</p>" if error else ""
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Archive AI Lab · Consulta documental</title>
<style>
:root{{color-scheme:dark;font-family:system-ui,Segoe UI,sans-serif}}
body{{margin:0;background:#111624;color:#e8eaf7;min-height:100vh;display:grid;place-items:center}}
main{{box-sizing:border-box;width:min(760px,94vw);padding:36px;background:#1a2134;border:1px solid #35415d;border-radius:20px}}
h1{{color:#b9a6ff;font-size:2rem;margin:0 0 6px}}
.lema{{color:#aab4c9;line-height:1.5;margin:0 0 28px}}
label{{display:block;font-weight:600;margin-bottom:12px}}
textarea{{width:100%;box-sizing:border-box;min-height:110px;padding:15px;font:inherit;color:#eff2ff;background:#0e1424;border:1px solid #53627e;border-radius:10px}}
button{{margin-top:16px;background:#ad92ff;color:#111624;padding:12px 23px;border:0;border-radius:10px;font:inherit;font-weight:700;cursor:pointer}}
.resultado{{margin-top:28px;padding:18px;background:#101827;border-radius:12px;border:1px solid #475477}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:.91rem;line-height:1.6}}
.error{{color:#ffbdaf}}small{{color:#aab4c9;display:block;margin-top:19px}}
.volver{{display:inline-block;margin:0 0 20px;padding:9px 13px;border-radius:10px;background:#293650;color:#d8cdfc;border:1px solid #58658c;text-decoration:none;font-size:.85rem}}
.volver:hover{{background:#3c4b70}}
.sugerencias{{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0 0}}
.sugerencias button{{margin:0;padding:8px 11px;font-size:.79rem;background:#293650;color:#e7e3ff;border:1px solid #536489;border-radius:20px;font-weight:500}}
.sugerencias button:hover{{background:#3d4b72}}
</style></head><body><main><a class="volver" href="/">← Volver a Inicio</a><h1>Archive AI Lab</h1>
<p class="lema">Consulta archivística con trazabilidad, fuentes y control de contexto.</p>
<form method="post" action="/consultar"><label for="pregunta">Pregunta documental</label>
<textarea id="pregunta" name="pregunta" minlength="3" maxlength="500" required>{pregunta}</textarea>
<div class="sugerencias" aria-label="Preguntas sugeridas">
<button type="button" data-pregunta="¿Qué metadatos identifican un documento?">Metadatos documentales</button>
<button type="button" data-pregunta="¿Cómo se clasifica un documento de archivo?">Clasificación documental</button>
<button type="button" data-pregunta="¿Qué información incluye una ficha descriptiva?">Ficha descriptiva</button>
</div>
<button type="submit">Consultar el archivo</button></form>{mensaje}{fragmento}
<script>
document.querySelectorAll('[data-pregunta]').forEach((boton) => {{
 boton.addEventListener('click', () => {{
  const campo=document.getElementById('pregunta');
  campo.value=boton.dataset.pregunta;
  campo.focus();
 }});
}});
</script>
<small>Laboratorio educativo. En modo demo, los documentos y respuestas son simulados.</small>
</main></body></html>"""


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.get("/", response_class=HTMLResponse)
def inicio():
    """Portada documental para cargar un archivo y pasar a Explorar."""
    return HTMLResponse(
        Path(__file__).with_name("inicio.html").read_text(encoding="utf-8")
    )


@app.get("/clasico", response_class=HTMLResponse)
def clasico():
    """Mantiene la interfaz previa del Gate 3 sin alterar /consultar."""
    return pagina()


@app.post("/consultar", response_class=HTMLResponse)
async def consultar(request: Request):
    datos = await request.body()
    if len(datos) > 4096:
        return HTMLResponse(pagina(error="La solicitud es demasiado extensa."), status_code=413)
    pregunta = parse_qs(datos.decode("utf-8", errors="replace")).get("pregunta", [""])[0].strip()
    if not (3 <= len(pregunta) <= 500):
        return HTMLResponse(pagina(pregunta, error="La pregunta debe tener entre 3 y 500 caracteres."), status_code=422)
    payload = json.dumps({"pregunta": pregunta}).encode("utf-8")
    peticion = URLRequest(API_URL + "/consultar", data=payload,
                          headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(peticion, timeout=20) as respuesta:
            cuerpo = json.load(respuesta)
        salida = json.dumps(cuerpo, indent=2, ensure_ascii=False)
        return HTMLResponse(pagina(pregunta, resultado=salida))
    except HTTPError as error:
        return HTMLResponse(pagina(pregunta, error=f"La API respondió HTTP {error.code}."), status_code=502)
    except (URLError, TimeoutError):
        return HTMLResponse(pagina(pregunta, error="El servicio documental no está disponible."), status_code=503)
    except (ValueError, json.JSONDecodeError):
        return HTMLResponse(pagina(pregunta, error="La API devolvió una respuesta no válida."), status_code=502)


# Nueva experiencia para usuarios: sin alterar /consultar ni las pruebas previas.
@app.get("/explorar", response_class=HTMLResponse)
def explorar():
    return HTMLResponse(
        Path(__file__).with_name("explorar.html").read_text(encoding="utf-8")
    )


@app.api_route("/explorar-api/{accion}", methods=["GET", "POST"])
async def explorar_proxy(accion: str, request: Request):
    """Proxy local hacia la API; evita CORS y no guarda archivos."""
    rutas = {
        "lista": "GET",
        "configuracion": "GET",
        "modelo-local": "GET",
        "diagnostico-gemini": "GET",
        "probar-ia": "POST",
        "ejemplo": "POST",
        "archivo": "POST",
        "preguntar": "POST",
        "limpiar": "POST",
    }
    if accion not in rutas or rutas[accion] != request.method:
        return JSONResponse({"error": "Operación no admitida."}, status_code=404)
    cuerpo = await request.body() if request.method == "POST" else None
    if cuerpo is not None and len(cuerpo) > 10 * 1024 * 1024:
        return JSONResponse({"error": "El archivo supera 10 MB."}, status_code=413)
    destino = API_URL + "/documentos/" + accion
    if request.url.query:
        destino += "?" + request.url.query
    peticion = URLRequest(
        destino,
        data=cuerpo,
        method=request.method,
        headers={"Content-Type": request.headers.get("content-type", "application/json")},
    )
    try:
        with urlopen(peticion, timeout=210) as resultado:
            return Response(
                content=resultado.read(),
                status_code=resultado.status,
                media_type="application/json",
            )
    except HTTPError as exc:
        return Response(
            content=exc.read(),
            status_code=exc.code,
            media_type="application/json",
        )
    except (URLError, TimeoutError):
        return JSONResponse(
            {"error": "La API documental no está disponible."},
            status_code=503,
        )


@app.get("/explorar-documento-cargado")
def documento_cargado(sesion: str, nombre: str):
    """Visor para PDF subidos desde Inicio o Explorar; no guarda en disco."""
    from urllib.parse import urlencode
    destino = API_URL + "/documentos/archivo-pdf?" + urlencode({"sesion": sesion, "nombre": nombre})
    try:
        with urlopen(destino, timeout=30) as resultado:
            return Response(
                content=resultado.read(),
                media_type="application/pdf",
                headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
            )
    except HTTPError:
        return JSONResponse({"error": "El PDF no está disponible en esta sesión."}, status_code=404)
    except (URLError, TimeoutError):
        return JSONResponse({"error": "La API documental no está disponible."}, status_code=503)


@app.get("/explorar-documento/{tipo}")
def explorar_documento(tipo: str):
    """Previsualiza el PDF vectorial generado por la API, sin almacenar datos."""
    if tipo not in {"taller_visual", "biblioteca_visual", "feria_visual"}:
        return JSONResponse({"error": "Documento de ejemplo desconocido."}, status_code=404)
    try:
        with urlopen(API_URL + "/documentos/ejemplo-pdf/" + tipo, timeout=20) as resultado:
            return Response(
                content=resultado.read(),
                media_type="application/pdf",
                headers={"Content-Disposition": f'inline; filename="{tipo}.pdf"'},
            )
    except (HTTPError, URLError, TimeoutError):
        return JSONResponse({"error": "No se pudo generar la vista previa."}, status_code=502)
