FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libdbus-1-3 \
    libxkbcommon0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-randr0 \
    libxcb-render-util0 \
    libxcb-shape0 \
    libxcb-xinerama0 \
    libxcb-xfixes0 \
    libxcb-xkb1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxrender1 \
    fontconfig \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    QT_QPA_PLATFORM=xcb \
    QT_AUTO_SCREEN_SCALE_FACTOR=1 \
    QT_ENABLE_HIGHDPI_SCALING=1 \
    DISPLAY=:0

RUN pip install --no-cache-dir mediahub-downloader

RUN adduser --disabled-password --gecos "" mediahub
USER mediahub

ENTRYPOINT ["python", "-m", "mediahub"]
CMD []
