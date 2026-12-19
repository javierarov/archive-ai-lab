"""OCR local y acotado para páginas PDF sin texto seleccionable.

El PDF original permanece en la solicitud HTTP; solo devuelve texto extraído.
Requiere Tesseract instalado en el contenedor de la API.
"""
from __future__ import annotations

import io
import os
import shutil


def extraer_pagina(datos_pdf: bytes, numero_pagina: int) -> str:
    """Convierte una página PDF en imagen y hace OCR local en español/inglés."""
    try:
        import fitz
        from PIL import Image
        import pytesseract
    except ImportError as exc:
        raise RuntimeError("OCR local no está instalado en el servidor.") from exc

    # Instalaciones habituales en Windows no siempre agregan Tesseract al PATH.
    if not shutil.which("tesseract") and os.name == "nt":
        for ruta in (
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ):
            if os.path.isfile(ruta):
                pytesseract.pytesseract.tesseract_cmd = ruta
                break

    try:
        with fitz.open(stream=datos_pdf, filetype="pdf") as pdf:
            pagina = pdf.load_page(numero_pagina)
            # Limitar escala reduce el uso de RAM en originales grandes.
            pixeles = pagina.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False)
            if pixeles.width * pixeles.height > 14_000_000:
                raise ValueError("La página escaneada es demasiado grande para procesar.")
            imagen = Image.frombytes("RGB", (pixeles.width, pixeles.height), pixeles.samples)
            return pytesseract.image_to_string(
                imagen, lang="spa+eng", config="--psm 3", timeout=22
            ).strip()
    except ValueError:
        raise
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError("Tesseract no está disponible en el servidor.") from exc
    except RuntimeError:
        raise
    except Exception as exc:
        raise ValueError(
            "No se pudo aplicar OCR a la página escaneada. "
            "Revisa que el PDF no esté dañado ni protegido."
        ) from exc
