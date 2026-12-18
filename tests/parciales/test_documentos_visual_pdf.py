"""Pruebas reales de PDF con texto seleccionable; no dependen de Gemini."""
from io import BytesIO
from uuid import uuid4

import pytest
from pypdf import PdfReader

from servicio import documentos_mvp as motor
from servicio.documentos_visuales import VISUALES, pdf_ejemplo, texto_ejemplo


@pytest.fixture(autouse=True)
def borrar_memoria():
    motor.SESIONES.clear()
    yield
    motor.SESIONES.clear()


@pytest.mark.parametrize("tipo", ["taller_visual", "biblioteca_visual", "feria_visual"])
def test_tres_documentos_tienen_pdf_con_texto(tipo):
    titulo, texto = texto_ejemplo(tipo)
    pdf = pdf_ejemplo(tipo)
    assert pdf.startswith(b"%PDF-")
    assert len(pdf) < 3 * 1024 * 1024
    lector = PdfReader(BytesIO(pdf))
    assert 1 <= len(lector.pages) <= 15
    extraido = "\n".join(p.extract_text() or "" for p in lector.pages)
    assert " ".join(titulo.split()) in " ".join(extraido.split())
    assert "ficticio" in extraido.lower()
    assert len(extraido) > 250
    assert texto


@pytest.mark.parametrize(
    ("tipo", "pregunta", "dato"),
    [
        ("taller_visual", "¿Cuánto cuesta la inscripción?", "12.000"),
        ("biblioteca_visual", "¿Cuántos libros se pueden pedir?", "3 libros"),
        ("feria_visual", "¿Cuándo es la feria?", "24 de enero de 2027"),
    ],
)
def test_pdf_generado_pasa_por_carga_real_y_responde(tipo, pregunta, dato):
    sesion = str(uuid4())
    pdf = pdf_ejemplo(tipo)
    info = motor.cargar_archivo(sesion, f"{tipo}.pdf", pdf)
    assert info["paginas"] >= 1
    assert info["fragmentos"] >= 1
    resultado = motor.preguntar(sesion, pregunta)
    assert resultado["estado"] == "completado"
    assert dato in resultado["respuesta"]
    assert resultado["fuentes"]


def test_corpus_visual_y_pdf_contienen_el_mismo_precio():
    sesion = str(uuid4())
    motor.cargar_ejemplo(sesion, "taller_visual")
    resultado = motor.preguntar(sesion, "¿Cuál es el valor de inscripción?")
    assert "12.000" in resultado["respuesta"]
    assert "12.000" in PdfReader(BytesIO(pdf_ejemplo("taller_visual"))).pages[0].extract_text()


def test_un_pdf_fuera_de_alcance_no_genera_una_respuesta_inventada():
    sesion = str(uuid4())
    motor.cargar_archivo(sesion, "taller.pdf", pdf_ejemplo("taller_visual"))
    resultado = motor.preguntar(sesion, "¿Cuál es la temperatura de Saturno?")
    assert resultado["estado"] == "sin_contexto_seguro"
    assert resultado["fuentes"] == []


def test_limpiar_sesion_permite_cargar_pdf_nuevo():
    sesion = str(uuid4())
    for tipo in VISUALES:
        motor.cargar_ejemplo(sesion, tipo)
    assert len(motor.listar(sesion)) == 3
    motor.limpiar(sesion)
    assert not motor.listar(sesion)
    info = motor.cargar_archivo(sesion, "nuevo.pdf", pdf_ejemplo("taller_visual"))
    assert info["fragmentos"] > 0
    assert len(motor.listar(sesion)) == 1


def test_las_tres_opciones_son_distintas_y_no_sustituyen_legacy():
    for tipo in VISUALES:
        assert tipo in motor.EJEMPLOS
    for legado in ("taller", "biblioteca", "garantia"):
        assert legado in motor.EJEMPLOS


def test_la_busqueda_solo_consulta_el_documento_seleccionado():
    sesion = str(uuid4())
    motor.cargar_ejemplo(sesion, "taller_visual")
    motor.cargar_ejemplo(sesion, "biblioteca_visual")
    documentos = motor.listar(sesion)
    taller = next(d["nombre"] for d in documentos if "taller" in d["nombre"].lower())
    biblioteca = next(d["nombre"] for d in documentos if "biblioteca" in d["nombre"].lower())

    precio = motor.preguntar(sesion, "¿Cuánto cuesta la inscripción?", documento=taller)
    assert precio["estado"] == "completado"
    assert "12.000" in precio["respuesta"]
    assert all(f["titulo"] == taller for f in precio["fuentes"])

    prestamo = motor.preguntar(sesion, "¿Cuánto dura el préstamo?", documento=biblioteca)
    assert prestamo["estado"] == "completado"
    assert all(f["titulo"] == biblioteca for f in prestamo["fuentes"])
    assert "12.000" not in prestamo["respuesta"]


def test_no_se_pueden_consultar_documentos_ajenos_a_la_sesion():
    sesion = str(uuid4())
    motor.cargar_ejemplo(sesion, "biblioteca_visual")
    with pytest.raises(ValueError, match="no pertenece"):
        motor.preguntar(sesion, "¿Cuánto dura el préstamo?", documento="Otro PDF")


def test_pregunta_de_prestamo_no_inventa_contenido_del_taller():
    sesion = str(uuid4())
    motor.cargar_ejemplo(sesion, "taller_visual")
    taller = motor.listar(sesion)[0]["nombre"]
    resultado = motor.preguntar(
        sesion, "¿Cuánto dura el préstamo?", documento=taller
    )
    assert resultado["estado"] == "sin_contexto_seguro"
    assert resultado["fuentes"] == []


def test_pdf_escaneado_activa_ocr_local_y_conserva_paginas(monkeypatch):
    from reportlab.pdfgen import canvas
    from servicio import ocr_local

    destino = BytesIO()
    pdf = canvas.Canvas(destino)
    pdf.rect(10, 10, 200, 100, stroke=1, fill=0)
    pdf.showPage()
    pdf.save()
    llamadas = []

    def ocr_controlado(datos_pdf, numero_pagina):
        assert datos_pdf.startswith(b"%PDF-")
        llamadas.append(numero_pagina)
        return "Acta documental 2026. Reunión archivística realizada el lunes. Número de cajas: cinco."

    monkeypatch.setattr(ocr_local, "extraer_pagina", ocr_controlado)
    sesion = str(uuid4())
    resultado = motor.cargar_archivo(sesion, "escaneo.pdf", destino.getvalue())
    assert resultado["paginas"] == 1
    assert resultado["paginas_ocr"] == 1
    assert resultado["tipo_lectura"] == "ocr_local"
    assert llamadas == [0]
    consulta = motor.preguntar(sesion, "¿Cuántas cajas?", documento="escaneo.pdf")
    assert consulta["estado"] == "completado"
    assert "cinco" in consulta["respuesta"]


def test_pdf_con_texto_seleccionable_no_invoca_ocr(monkeypatch):
    from servicio import ocr_local

    def no_debe_ejecutarse(*_args):
        raise AssertionError("OCR innecesario para PDF con texto suficiente.")

    monkeypatch.setattr(ocr_local, "extraer_pagina", no_debe_ejecutarse)
    sesion = str(uuid4())
    info = motor.cargar_archivo(sesion, "taller.pdf", pdf_ejemplo("taller_visual"))
    assert info["paginas_ocr"] == 0
    assert info["tipo_lectura"] == "texto"


def test_resumen_abarca_el_cuerpo_y_no_solo_encabezados():
    sesion = str(uuid4())
    parrafos = [
        "UNIVERSIDAD DOCUMENTAL", "CERTIFICADO", "AÑO 2026",
        *[
            f"Sección {n}: el cuerpo contiene antecedentes de una investigación histórica "
            f"y evidencia documentada del capítulo {n}."
            for n in range(1, 22)
        ]
    ]
    motor.agregar(sesion, "Documento académico público", ["\n\n".join(parrafos)])
    resultado = motor.preguntar(
        sesion, "Resume el documento", documento="Documento académico público"
    )
    assert resultado["estado"] == "completado"
    assert len(resultado["fuentes"]) > 3
    assert any("Sección 20" in f["texto"] or "Sección 21" in f["texto"]
               for f in resultado["fuentes"])
    assert "No puedo redactar un resumen sin IA" in resultado["respuesta"]


def test_diagnostico_gemini_no_revela_secreto():
    from servicio.diagnostico_ia import clasificar_error

    error = RuntimeError(
        "429 RESOURCE_EXHAUSTED; token=secreto-de-prueba; prompt=texto-privado"
    )
    mensaje = clasificar_error(error)
    assert "429" in mensaje
    assert "cuota" in mensaje
    assert "secreto-de-prueba" not in mensaje
    assert "texto-privado" not in mensaje


def test_consulta_global_no_incluye_otro_documento():
    sesion = str(uuid4())
    motor.agregar(sesion, "Documento A", ["Contenido detallado y extenso de documento A. " * 10])
    motor.agregar(sesion, "Documento B", ["Antecedentes distintos de documento B. " * 10])
    resultado = motor.preguntar(sesion, "Resume el documento", documento="Documento B")
    assert resultado["fuentes"]
    assert all(f["titulo"] == "Documento B" for f in resultado["fuentes"])


def test_reintentos_gemini_503_y_recuperacion():
    from servicio.diagnostico_ia import invocar_con_reintentos

    llamados = []
    esperas = []

    def consulta():
        llamados.append("intento")
        if len(llamados) < 3:
            raise RuntimeError("503 UNAVAILABLE")
        return "respuesta correcta"

    resultado = invocar_con_reintentos(consulta, dormir=esperas.append)
    assert resultado == "respuesta correcta"
    assert len(llamados) == 3
    assert len(esperas) == 2
    assert 1 <= esperas[0] <= 1.3
    assert 2 <= esperas[1] <= 2.3


def test_gemini_no_reintenta_autenticacion_ni_cuota():
    from servicio.diagnostico_ia import invocar_con_reintentos

    for codigo in (401, 403, 404, 429):
        llamados = []
        def consulta():
            llamados.append(1)
            raise RuntimeError(f"{codigo} fallo no recuperable")
        with pytest.raises(RuntimeError):
            invocar_con_reintentos(
                consulta, dormir=lambda segundos: pytest.fail("No debe esperar")
            )
        assert len(llamados) == 1


def test_reintentos_gemini_tienen_limite():
    from servicio.diagnostico_ia import invocar_con_reintentos

    llamados = []
    def consulta():
        llamados.append(1)
        raise RuntimeError("503 UNAVAILABLE")

    with pytest.raises(RuntimeError, match="503"):
        invocar_con_reintentos(consulta, dormir=lambda _: None)
    assert len(llamados) == 3


def test_ollama_modelo_instalado_se_detecta_sin_llm(monkeypatch):
    import json
    from servicio import ollama_local

    def servidor(_request, timeout):
        assert timeout == 5
        return BytesIO(json.dumps({
            "models": [{"name": "qwen3.5:4b-q4_K_M"}]
        }).encode())

    monkeypatch.setattr(ollama_local, "urlopen", servidor)
    estado = ollama_local.modelos_disponibles()
    assert estado["disponible"] is True


def test_consulta_local_redacta_y_cita_solo_el_documento_activo(monkeypatch):
    import json
    from servicio import ollama_local

    capturas = []

    def servidor(request, timeout):
        assert timeout == 165
        carga = json.loads(request.data.decode("utf-8"))
        capturas.append(carga)
        return BytesIO(json.dumps({
            "message": {"content": json.dumps({
                "respuesta": "El documento describe un taller de ilustración.",
                "citas": [1],
            })}
        }).encode())

    monkeypatch.setattr(ollama_local, "urlopen", servidor)
    sesion = str(uuid4())
    motor.cargar_ejemplo(sesion, "taller_visual")
    motor.cargar_ejemplo(sesion, "biblioteca_visual")
    taller = next(d["nombre"] for d in motor.listar(sesion) if "taller" in d["nombre"].lower())
    resultado = motor.preguntar(
        sesion, "¿De qué trata este documento?", documento=taller, proveedor="local"
    )
    assert resultado["estado"] == "completado"
    assert resultado["modo"] == "local"
    assert "[1]" in resultado["respuesta"]
    assert all(f["titulo"] == taller for f in resultado["fuentes"])
    assert len(capturas) == 1
    assert capturas[0]["model"] == "qwen3.5:4b-q4_K_M"
    assert capturas[0]["stream"] is False
    assert capturas[0]["think"] is False
    assert capturas[0]["format"]["required"] == ["respuesta", "citas"]
    assert "biblioteca comunitaria" not in capturas[0]["messages"][1]["content"].lower()


def test_modelo_local_rechaza_citas_inexistentes(monkeypatch):
    import json
    from servicio import ollama_local

    def servidor(_request, timeout):
        return BytesIO(json.dumps({
            "message": {"content": json.dumps({
                "respuesta": "Una afirmación no verificada.",
                "citas": [999],
            })}
        }).encode())

    monkeypatch.setattr(ollama_local, "urlopen", servidor)
    sesion = str(uuid4())
    motor.cargar_ejemplo(sesion, "biblioteca_visual")
    nombre = motor.listar(sesion)[0]["nombre"]
    resultado = motor.preguntar(
        sesion, "Resume el documento", documento=nombre, proveedor="local"
    )
    assert resultado["estado"] == "sin_citas_verificables"
    assert resultado["fuentes"] == []


def test_modelo_local_no_selecciona_todos_los_documentos():
    sesion = str(uuid4())
    motor.cargar_ejemplo(sesion, "biblioteca_visual")
    with pytest.raises(ValueError, match="Selecciona un documento"):
        motor.preguntar(sesion, "Resume el documento", proveedor="local")
