"""Tres documentos de demostración, con un origen único para PDF y búsqueda.

Todo el contenido es FICTICIO. Los PDF se crean como texto seleccionable.
El diseño toma como referencia las tres propuestas visuales del taller,
la biblioteca y la feria barrial.
"""
from __future__ import annotations

from io import BytesIO

VISUALES = {
    "taller_visual": {
        "institucion": "Centro Cultural Los Alerces",
        "encabezado": "Centro Cultural Los Alerces · Enero 2027",
        "titulo": "Bases de un taller creativo",
        "color": "#09665F",
        "etiqueta": "Documento ficticio para demostración",
        "secciones": [
            ("Objetivo", [
                "Invitar a vecinas y vecinos a participar en un taller práctico de ilustración y collage.",
            ]),
            ("Información general", [
                "Fecha de inicio: 18 de enero de 2027.",
                "Duración: 3 sesiones de 2 horas.",
                "Lugar: Biblioteca Cultural Los Alerces, sala 2.",
                "Cupos: 15 participantes.",
            ]),
            ("Inscripción", [
                "Valor de inscripción: $12.000 por persona.",
                "Incluye materiales básicos.",
                "Cierre de inscripción: 15 de enero de 2027.",
            ]),
            ("Requisitos", [
                "Ser mayor de 15 años.",
                "Llevar delantal o ropa que se pueda manchar.",
            ]),
            ("Contacto", ["Correo ficticio: talleres@losalerces.cl."]),
        ],
    },
    "biblioteca_visual": {
        "institucion": "Biblioteca Comunitaria San Gabriel",
        "encabezado": "Biblioteca Comunitaria San Gabriel · Versión 2027",
        "titulo": "Reglamento de préstamo de biblioteca comunitaria",
        "color": "#0A7285",
        "etiqueta": "Documento ficticio para demostración",
        "secciones": [
            ("Préstamo", [
                "Cada persona puede pedir hasta 3 libros al mismo tiempo.",
                "Plazo de préstamo: 7 días corridos.",
                "La renovación puede hacerse una vez si el libro no está reservado.",
            ]),
            ("Materiales especiales", [
                "Revistas: préstamo por 3 días.",
                "Material de consulta en sala: no sale del recinto.",
            ]),
            ("Atrasos y multas", [
                "Multa por atraso: $500 por día y por libro.",
                "Con 5 días de atraso se suspende temporalmente el préstamo.",
            ]),
            ("Horario de atención", [
                "Lunes a viernes: 10:00 a 18:00.",
                "Sábados: 10:00 a 13:00.",
            ]),
            ("Contacto", ["Correo ficticio: biblioteca@sangabriel.cl."]),
        ],
    },
    "feria_visual": {
        "institucion": "Municipalidad de Barrio Norte",
        "encabezado": "Municipalidad de Barrio Norte · Enero 2027",
        "titulo": "Programa de feria barrial de oficios",
        "color": "#17639B",
        "etiqueta": "Documento ficticio para demostración",
        "secciones": [
            ("Datos del evento", [
                "Fecha: 24 de enero de 2027.",
                "Horario: 10:00 a 18:00.",
                "Lugar: Plaza Pedro Aguirre.",
                "Entrada gratuita.",
            ]),
            ("Actividades", [
                "10:30: apertura de stands.",
                "12:00: taller de encuadernación artesanal.",
                "15:00: demostración de cerámica en frío.",
                "17:00: cierre musical comunitario.",
            ]),
            ("Participación", [
                "Las personas expositoras deben llegar a las 9:00.",
                "Cada stand contará con una mesa y dos sillas.",
                "No se permite venta de alimentos sin autorización.",
            ]),
            ("Consultas", ["Correo ficticio: feriadeoficios@barrionorte.cl."]),
        ],
    },
}


def texto_ejemplo(tipo: str) -> tuple[str, str]:
    doc = VISUALES.get(tipo)
    if not doc:
        raise ValueError("No existe el documento de ejemplo.")
    partes = [doc["titulo"], doc["etiqueta"]]
    for titulo, filas in doc["secciones"]:
        partes.append("\n".join([titulo, *filas]))
    return doc["titulo"], "\n\n".join(partes)


def pdf_ejemplo(tipo: str) -> bytes:
    """PDF vectorial con texto seleccionable, generado sin imágenes escaneadas."""
    if tipo not in VISUALES:
        raise ValueError("No existe el documento de ejemplo.")
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfbase.pdfmetrics import stringWidth
    from reportlab.platypus import Paragraph
    from reportlab.pdfgen import canvas

    doc = VISUALES[tipo]
    buffer = BytesIO()
    pagina_ancho, pagina_alto = A4
    pdf = canvas.Canvas(buffer, pagesize=A4, pageCompression=1)
    pdf.setTitle(doc["titulo"] + " · Ejemplo ficticio")
    pdf.setAuthor("Archive AI Lab · Datos sintéticos")
    principal = colors.HexColor(doc["color"])
    claro = colors.HexColor("#E1F1F1" if tipo == "taller_visual" else "#E5F1FA")
    margen = 45
    ancho = pagina_ancho - 2 * margen

    pdf.setFillColor(principal)
    pdf.rect(0, pagina_alto - 105, pagina_ancho, 105, stroke=0, fill=1)
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 15)
    pdf.drawString(margen, pagina_alto - 56, doc["institucion"])
    pdf.setFont("Helvetica", 10)
    pdf.drawString(margen, pagina_alto - 79, doc["encabezado"].split(" · ")[-1])
    y = pagina_alto - 139

    def pagina_nueva():
        nonlocal y
        pdf.setFont("Helvetica", 9)
        pdf.setFillColor(colors.HexColor("#637284"))
        pdf.drawRightString(pagina_ancho - margen, 34, "Archive AI Lab · Uso demostrativo · Datos ficticios")
        pdf.showPage()
        y = pagina_alto - 60

    titulo_style = ParagraphStyle(
        "titulo", fontName="Helvetica-Bold", fontSize=22, leading=27,
        textColor=colors.HexColor("#111827"), alignment=TA_LEFT,
    )
    p = Paragraph(doc["titulo"], titulo_style)
    _, altura = p.wrap(ancho, 80)
    p.drawOn(pdf, margen, y - altura)
    y -= altura + 12
    pdf.setFont("Helvetica-Oblique", 11)
    pdf.setFillColor(colors.HexColor("#596779"))
    pdf.drawString(margen, y, doc["etiqueta"])
    y -= 36

    estilos = ParagraphStyle(
        "fila", fontName="Helvetica", fontSize=11.1, leading=17,
        textColor=colors.HexColor("#212936"), spaceAfter=5
    )
    for seccion, filas in doc["secciones"]:
        if y < 115:
            pagina_nueva()
        pdf.setFillColor(claro)
        pdf.roundRect(margen, y - 29, ancho, 32, 4, fill=1, stroke=0)
        pdf.setFillColor(principal)
        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(margen + 13, y - 20, seccion)
        y -= 44
        for texto in filas:
            parrafo = Paragraph("&#8226; " + texto.replace("&", "&amp;"), estilos)
            _, alto = parrafo.wrap(ancho - 18, 140)
            if y - alto < 55:
                pagina_nueva()
            parrafo.drawOn(pdf, margen + 13, y - alto)
            y -= alto + 7
        y -= 11

    pdf.setFillColor(principal)
    pdf.rect(margen, 60, ancho, 1, stroke=0, fill=1)
    pdf.setFont("Helvetica-Oblique", 9)
    pdf.setFillColor(colors.HexColor("#637284"))
    pdf.drawRightString(pagina_ancho - margen, 43, "Ejemplo ficticio · Uso demostrativo")
    pdf.save()
    return buffer.getvalue()
