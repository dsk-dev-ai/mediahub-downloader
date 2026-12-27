FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MEDIAHUB_HOSTED=true \
    MEDIAHUB_SELF_DESTRUCT_SECONDS=120 \
    MEDIAHUB_SELF_DESTRUCT_EXTENDABLE=true

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

COPY . .

RUN adduser --disabled-password --gecos "" mediahub && \
    chown -R mediahub:mediahub /app

USER mediahub

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')" || exit 1

LABEL org.opencontainers.image.title="MediaHub Downloader" \
      org.opencontainers.image.description="Free, fast, open-source media downloader" \
      org.opencontainers.image.version="3.0.0" \
      org.opencontainers.image.authors="Darshan Kachare" \
      org.opencontainers.image.url="https://github.com/dsk-dev-ai/mediahub-downloader" \
      org.opencontainers.image.licenses="MIT"

ENTRYPOINT ["python", "-m", "mediahub"]
CMD ["serve", "--host", "0.0.0.0", "--port", "8000", "--self-destruct", "120", "--extendable"]
