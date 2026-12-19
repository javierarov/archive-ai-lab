"""Prueba HTTP real de creación, carga y consulta de tres PDF del MVP.

Ejecutar con Docker Compose saludable desde la raíz:
    python verificar_pdf_mvp.py

No usa claves, Gemini ni archivos personales. No escribe datos en Git.
"""
from __future__ import annotations

import io
import json
from uuid import uuid4
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from pypdf import PdfReader


API = "http://127.0.0.1:8765"
WEB = "http://127.0.0.1:8088"

CASOS = [
    ("taller_visual", "¿Cuánto cuesta la inscripción?", "12.000"),
    ("biblioteca_visual", "¿Cuántos libros puedo pedir?", "3 libros"),
    ("feria_visual", "¿Cuándo es la feria?", "24 de enero de 2027"),
]


def pedir(url, datos=None, content_type="application/json"):
    solicitud = Request(
        url,
        data=datos,
        headers={"Content-Type": content_type} if datos is not None else {},
        method="POST" if datos is not None else "GET",
    )
    with urlopen(solicitud, timeout=30) as resp:
        return resp.status, resp.read(), resp.headers.get("content-type", "")


def post_json(url, datos):
    estado, cuerpo, _ = pedir(url, json.dumps(datos).encode("utf-8"))
    return estado, json.loads(cuerpo)


def main():
    total = 0
    for tipo, pregunta, esperado in CASOS:
        sesion = str(uuid4())
        try:
            estado, pdf, mime = pedir(f"{API}/documentos/ejemplo-pdf/{tipo}")
            assert estado == 200 and mime.startswith("application/pdf") and pdf.startswith(b"%PDF-")
            texto = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)
            assert esperado in texto, "PDF visual no contiene la información esperada."
            assert len(texto) > 250, "PDF parece una imagen sin texto seleccionable."
            total += 1
            print(f"PASA PDF-{total}: {tipo} -> PDF visual con texto seleccionable")

            params = urlencode({"sesion": sesion, "nombre": tipo + ".pdf"})
            estado, info, _ = pedir(
                f"{API}/documentos/archivo?{params}", pdf, "application/pdf"
            )
            datos = json.loads(info)
            assert estado == 200 and datos["documento"]["fragmentos"] > 0
            total += 1
            print(f"PASA PDF-{total}: carga HTTP -> {tipo}, {datos['documento']['fragmentos']} fragmentos")

            estado, resultado = post_json(
                f"{API}/documentos/preguntar",
                {"sesion": sesion, "pregunta": pregunta, "usar_gemini": False},
            )
            assert estado == 200 and resultado["estado"] == "completado"
            assert esperado in resultado["respuesta"] and resultado["fuentes"]
            total += 1
            print(f"PASA PDF-{total}: pregunta -> {esperado}, con cita documental")

            estado, vista, mime = pedir(f"{WEB}/explorar-documento/{tipo}")
            assert estado == 200 and mime.startswith("application/pdf") and vista.startswith(b"%PDF-")
            total += 1
            print(f"PASA PDF-{total}: vista web -> PDF de {tipo} accesible")
        except Exception as error:
            print(f"FALLA PDF: {tipo} -> {type(error).__name__}: {error}")
            return 1
    print(f"\n{total} de {len(CASOS) * 4} verificaciones PDF realizadas y aprobadas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
