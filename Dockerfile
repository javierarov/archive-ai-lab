
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# OCR sin envío de imágenes a proveedores externos.
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr tesseract-ocr-spa tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*


# Instalar dependencias antes de copiar el código.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar únicamente los módulos necesarios para la API.
COPY servicio/ servicio/
COPY src/ src/
COPY servicio_rag.py registro_rag.py ./

# Crear un usuario sin privilegios y preparar auditorías.
RUN useradd --create-home --uid 10001 app \
    && mkdir -p /app/resultados \
    && chown -R app:app /app/resultados

USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/salud', timeout=2)" || exit 1

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
