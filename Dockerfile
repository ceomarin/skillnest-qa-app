# Imagen del servicio HTTP del copiloto de QA.
# Arranca sin clave: ningún secreto se copia ni se declara aquí.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Las dependencias van antes del código para reutilizar la caché de capas.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Solo lo que el servicio usa al ejecutarse.
COPY servicio/ servicio/
COPY src/indexar_corpus.py src/logging_rag.py src/recuperar_corpus.py src/
COPY corpus/ corpus/

RUN useradd --create-home --uid 10001 app
USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
