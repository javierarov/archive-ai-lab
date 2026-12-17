"""Bloque 38: siete verificaciones reproducibles de Docker Compose."""
import json
import subprocess
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def comando(*args):
    return subprocess.run(args, capture_output=True, text=True, timeout=60)


def http(url, form=None):
    datos = urlencode(form).encode("utf-8") if form is not None else None
    req = Request(url, data=datos, method="POST" if form is not None else "GET")
    with urlopen(req, timeout=12) as r:
        return r.status, r.read(65536).decode("utf-8", errors="replace")


def verificar():
    resultados = []
    def check(codigo, titulo, fn):
        try:
            ok = bool(fn())
        except Exception as exc:
            ok = False
            print(f"  detalle: {type(exc).__name__}")
        resultados.append(ok)
        print(f"{'PASA' if ok else 'FALLA'} {codigo}: {titulo}")

    check("STK-1", "Compose válido", lambda: comando("docker", "compose", "config", "-q").returncode == 0)

    def configuracion():
        cp = comando("docker", "compose", "config", "--format", "json")
        if cp.returncode != 0:
            return False
        cfg = json.loads(cp.stdout)
        sv = cfg.get("services", {})
        return (set(sv) == {"api", "interfaz"}
                and sv["interfaz"].get("depends_on", {}).get("api", {}).get("condition") == "service_healthy")
    check("STK-2", "Dos servicios y dependencia saludable", configuracion)

    def estado(servicio):
        result = comando("docker", "compose", "ps", "-q", servicio)
        cid = result.stdout.strip()
        if result.returncode != 0 or not cid:
            return False
        result = comando("docker", "inspect", "--format", "{{.State.Health.Status}}", cid)
        return result.returncode == 0 and result.stdout.strip() == "healthy"
    check("STK-3", "API saludable", lambda: estado("api") and http("http://127.0.0.1:8765/salud")[0] == 200)
    check("STK-4", "Interfaz saludable", lambda: estado("interfaz") and http("http://127.0.0.1:8088/salud")[0] == 200)
    check("STK-5", "Interfaz publica formulario", lambda: "Archive AI Lab" in http("http://127.0.0.1:8088/")[1])

    def consulta_api():
        body = json.dumps({"pregunta": "Que metadatos describen un documento?"}).encode()
        req = Request("http://127.0.0.1:8765/consultar", data=body,
                      headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(req, timeout=12) as response:
            d = json.load(response)
            return response.status == 200 and d.get("estado") == "completado" and bool(d.get("fuentes"))
    check("STK-6", "API responde con fuentes en modo demo", consulta_api)
    check("STK-7", "Interfaz consulta la API", lambda: "RAG-001" in http(
        "http://127.0.0.1:8088/consultar", {"pregunta": "Que metadatos describen un documento?"})[1])
    total = sum(resultados)
    print(f"\n{total} de 7 comprobaciones cumplidas")
    return int(total != 7)


if __name__ == "__main__":
    sys.exit(verificar())
