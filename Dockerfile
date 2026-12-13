FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY servicio/ servicio/
COPY cliente_gemini/ cliente_gemini/
COPY rag/ rag/
COPY datos_agente_academico.py herramientas_academicas.py agente_academico.py fundamentacion_academica.py ./
RUN mkdir -p /app/rag/almacen /app/rag/estado_local && \
    useradd --create-home --uid 10001 app && \
    chown -R app:app /app/rag/almacen /app/rag/estado_local
USER app

EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud', timeout=2)"
CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]

