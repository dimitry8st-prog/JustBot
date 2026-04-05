# syntax=docker/dockerfile:1
# Multi-stage: сборка зависимостей в venv → тонкий рантайм (non-root).
FROM python:3.11-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY pyproject.toml README.md ./
COPY bot ./bot
COPY config.py ./
COPY db ./db
COPY docxgen ./docxgen
COPY legislation ./legislation
COPY ocr ./ocr
COPY rag ./rag
COPY utils ./utils
COPY templates ./templates
COPY scripts ./scripts

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir --upgrade pip setuptools wheel \
    && pip install --no-cache-dir ".[ocr,rag]"

# --- Runtime ---
FROM python:3.11-slim AS runtime

# PaddleOCR / OpenCV: системные библиотеки (в slim bookworm пакет libgl1 заменяет libgl1-mesa-glx)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    fonts-noto-cjk \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 appuser

COPY --from=builder /opt/venv /opt/venv
WORKDIR /app
COPY --from=builder /build/bot ./bot
COPY --from=builder /build/config.py ./
COPY --from=builder /build/db ./db
COPY --from=builder /build/docxgen ./docxgen
COPY --from=builder /build/legislation ./legislation
COPY --from=builder /build/ocr ./ocr
COPY --from=builder /build/rag ./rag
COPY --from=builder /build/utils ./utils
COPY --from=builder /build/templates ./templates
COPY --from=builder /build/scripts ./scripts
COPY --from=builder /build/pyproject.toml ./

ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONPATH=/app
ENV CHROMA_PATH=/data/chroma

RUN mkdir -p /data/chroma && chown -R appuser:appuser /data

USER appuser

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=4)" || exit 1

CMD ["python", "bot/main.py"]
