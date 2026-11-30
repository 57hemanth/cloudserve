FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 API_HOST=0.0.0.0 API_PORT=8000 DENSE_RETRIEVAL_ENABLED=false LLM_PROVIDER=extractive
WORKDIR /app
COPY requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock
COPY src/ src/
COPY scripts/ scripts/
COPY evaluation/ evaluation/
COPY data/ data/
COPY prompts/ prompts/
COPY config/ config/
COPY static/ static/
RUN useradd --create-home --uid 10001 app && mkdir -p storage docs && chown -R app:app /app
USER app
RUN python -m src.bootstrap --no-dense
VOLUME ["/app/storage"]
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"
CMD ["python", "-m", "src.api"]
