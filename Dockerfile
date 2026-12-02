FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    MPLCONFIGDIR=/tmp/matplotlib

WORKDIR /app

COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY tests/ ./tests/
COPY Relatorio-Complexidade-Fibonacci.pdf ./
COPY relatorio/conteudo.json ./relatorio/
COPY .streamlit/ ./.streamlit/
RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /app/resultados \
    && chown appuser:appuser /app/resultados

USER appuser

EXPOSE 8501
VOLUME ["/app/resultados"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)"]

CMD ["python", "-m", "streamlit", "run", "src/clients/browser.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true", "--browser.serverAddress=127.0.0.1", "--browser.gatherUsageStats=false", "--", "--saida", "/app/resultados"]
