<div align="center">
  <img src="assets/branding/logo.svg" alt="MediaHub Downloader" width="120"/>
  <h1>MediaHub Downloader</h1>
  <p><strong>Free • Fast • Open Source</strong></p>
  <p>A modern, beautiful desktop application for downloading media from YouTube, TikTok, Instagram, Facebook, Twitter, and hundreds of other websites.</p>

  <!-- Badges row -->
  [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
  [![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
  [![PyQt6](https://img.shields.io/badge/PyQt6-6.5+-green.svg)](https://pypi.org/project/PyQt6/)
  [![Downloads](https://img.shields.io/github/downloads/dsk-dev-ai/mediahub-downloader/total)](https://github.com/dsk-dev-ai/mediahub-downloader/releases)
  [![Stars](https://img.shields.io/github/stars/dsk-dev-ai/mediahub-downloader)](https://github.com/dsk-dev-ai/mediahub-downloader/stargazers)
  [![CI](https://github.com/dsk-dev-ai/mediahub-downloader/actions/workflows/ci.yml/badge.svg)](https://github.com/dsk-dev-ai/mediahub-downloader/actions/workflows/ci.yml)
</div>

---

> **The easiest way to download any video or audio from the web — 100% free, no ads, no tracking, no premium nonsense.**

---

## ✨ Features

| | |
|---|---|
| 🎨 **Beautiful UI** | Modern glassmorphism design with Dark & Light modes |
| 🌐 **1000+ Websites** | YouTube, TikTok, Instagram, Facebook, Twitter/X, Vimeo, Twitch, SoundCloud, Reddit, and more |
| 🎞️ **Multiple Formats** | MP4, MKV, WEBM, AVI, MOV, MP3, AAC, M4A, FLAC, OGG, WAV |
| 📺 **Highest Quality** | 4K, 1080p, 720p, 480p, and audio-only |
| 📂 **Playlists & Channels** | Download entire playlists or channels in one click |
| ⏳ **Download Queue** | Pause, resume, retry, and cancel downloads |
| 📊 **Real-time Progress** | Speed, ETA, progress bar for every download |
| 📜 **Download History** | Search, filter, and export your download history |
| ⚙️ **Advanced Settings** | Proxy, bandwidth limiting, concurrent downloads |
| 🏷️ **Metadata & Thumbnails** | Embedded metadata, thumbnails, and chapters |
| 📝 **Subtitles** | Download subtitles in multiple languages |
| 🐳 **Docker Support** | Run in a container with GUI or CLI |
| ⌨️ **CLI Mode** | Headless downloading for power users and automation |
| 💯 **100% Free** | No premium, no subscriptions, no ads, no tracking — forever |

## 📸 Screenshots

```
┌─────────────────────────────────────────────────────────────────┐
│  📸 Screenshots will be added after the first stable build.    │
│  Stay tuned!                                                   │
└─────────────────────────────────────────────────────────────────┘
```

*In the meantime, imagine a gorgeous dark-themed download manager with glass panels, smooth animations, and real-time progress bars. That's what we're building.*

---

## 🚀 Quick Start

### Windows

```powershell
# Download the latest release and run it — no installation needed
# 1. Go to https://github.com/dsk-dev-ai/mediahub-downloader/releases
# 2. Download MediaHub_Downloader_Windows_x64.exe
# 3. Double-click to run
```

### Linux (Debian/Ubuntu)

```bash
sudo dpkg -i mediahub-downloader.deb
mediahub-downloader
```

### Linux (AppImage)

```bash
chmod +x mediahub-downloader-*.AppImage
./mediahub-downloader-*.AppImage
```

### Python (any platform)

```bash
git clone https://github.com/dsk-dev-ai/mediahub-downloader.git
cd mediahub-downloader
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Docker

```bash
docker compose up
# Open http://localhost:3000 (or use GUI with X11 forwarding)
```

### CLI Mode

```bash
# Download best quality
python main.py "https://youtube.com/watch?v=..." --quality best

# Download audio only
python main.py "https://youtube.com/watch?v=..." --audio-only

# List available formats
python main.py "https://youtube.com/watch?v=..." --list-formats

# Download playlist
python main.py "https://youtube.com/playlist?list=..." --playlist
```

---

## 📋 Supported Websites

MediaHub Downloader supports **all websites supported by [yt-dlp](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)** — that's **over 1,000 sites**, including:

<div align="center">

| Platform | Support | Platform | Support |
|---|---|---|---|
| **YouTube** | ✅ Full | **YouTube Shorts** | ✅ Full |
| **YouTube Music** | ✅ Full | **TikTok** | ✅ Full |
| **Instagram** | ✅ Full | **Facebook** | ✅ Full |
| **Twitter / X** | ✅ Full | **Vimeo** | ✅ Full |
| **Twitch** | ✅ Clips & VODs | **SoundCloud** | ✅ Full |
| **Reddit** | ✅ Full | **LinkedIn** | ✅ Videos |
| **Dailymotion** | ✅ Full | **Bilibili** | ✅ Full |
| **Niconico** | ✅ Full | **Bandcamp** | ✅ Full |
| **VK** | ✅ Full | **Rumble** | ✅ Full |
| **Odysee** | ✅ Full | **Patreon** | ✅ Media |

</div>

*...and hundreds more. If yt-dlp supports it, MediaHub Downloader does too.*

---

## 🎞️ Download Formats

| Format | Video | Audio | Best For |
|---|---|---|---|
| **MP4** | ✅ | ✅ | Universal compatibility — works everywhere |
| **MKV** | ✅ | ✅ | Maximum quality, all codecs supported |
| **WEBM** | ✅ | ✅ | Web-optimized, open format |
| **AVI** | ✅ | ❌ | Legacy device compatibility |
| **MOV** | ✅ | ✅ | Apple ecosystem (QuickTime, Final Cut) |
| **MP3** | ❌ | ✅ | Music, podcasts — universal audio |
| **AAC** | ❌ | ✅ | High-quality audio, smaller files |
| **M4A** | ❌ | ✅ | Apple audio (iTunes, Apple Music) |
| **FLAC** | ❌ | ✅ | Lossless audio for audiophiles |
| **OGG** | ❌ | ✅ | Open format audio (Vorbis, Opus) |
| **WAV** | ❌ | ✅ | Uncompressed audio for editing |

## 📺 Download Quality

| Quality | Resolution | Bitrate | Best For |
|---|---|---|---|
| **Best** | Auto | Auto | Always get the highest quality available |
| **4K** | 2160p | — | Ultra HD screens |
| **1440p** | 2560x1440 | — | 2K monitors |
| **1080p** | 1920x1080 | — | Full HD displays |
| **720p** | 1280x720 | — | HD Ready, smaller files |
| **480p** | 854x480 | — | SD quality, small files |
| **360p** | 640x360 | — | Low bandwidth |
| **Audio** | — | 320kbps / 192kbps / 128kbps | Music and podcasts |

---

## 🏗 Architecture

```
mediahub-downloader/
├── main.py                          # Entry point (CLI + GUI)
├── mediahub/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── downloader.py            # yt-dlp wrapper — download engine
│   │   ├── queue.py                 # Download queue manager
│   │   └── models.py                # Pydantic data models
│   ├── ffmpeg/
│   │   ├── __init__.py
│   │   ├── manager.py               # FFmpeg discovery & management
│   │   └── utils.py                 # FFmpeg helpers
│   ├── services/
│   │   ├── __init__.py
│   │   ├── settings.py              # Settings persistence (JSON)
│   │   ├── history.py               # Download history (SQLite)
│   │   └── updater.py               # Version check & update
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── app.py                   # Main application window
│   │   ├── pages/
│   │   │   ├── __init__.py
│   │   │   ├── home.py              # Home / new download page
│   │   │   ├── downloads.py         # Active downloads page
│   │   │   ├── history.py           # Download history page
│   │   │   └── settings.py          # Settings page
│   │   ├── widgets/
│   │   │   ├── __init__.py
│   │   │   ├── url_input.py         # URL input with paste detection
│   │   │   ├── download_card.py     # Individual download item
│   │   │   ├── progress_bar.py      # Animated progress bar
│   │   │   └── format_selector.py   # Format/quality picker
│   │   └── themes/
│   │       ├── __init__.py
│   │       ├── dark.py              # Dark theme palette & styles
│   │       └── light.py             # Light theme palette & styles
│   └── utils/
│       ├── __init__.py
│       ├── system.py                # System info & platform utils
│       └── validators.py            # URL & input validation
├── assets/
│   └── branding/                    # App logos, icons, banners
├── tests/
│   ├── test_downloader.py
│   ├── test_queue.py
│   ├── test_models.py
│   └── test_settings.py
├── deployment/
│   ├── build/
│   │   ├── build_linux.sh           # PyInstaller Linux build
│   │   └── build_windows.bat        # PyInstaller Windows build
│   └── linux-deb/
│       ├── build.sh                 # Debian package builder
│       └── DEBIAN/
│           └── control
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── setup.py
├── pyproject.toml
├── Makefile
└── .github/
    └── workflows/
        └── ci.yml                   # GitHub Actions CI/CD
```

---

## ⚙️ Configuration

Settings are stored in `~/.mediahub/config.json`. You can configure everything via the Settings page in the app, or edit the JSON file directly.

```json
{
  "theme": "dark",
  "download_dir": "~/Downloads/MediaHub",
  "max_concurrent": 3,
  "proxy": null,
  "bandwidth_limit": 0,
  "format": "mp4",
  "quality": "best",
  "embed_metadata": true,
  "embed_thumbnail": true,
  "download_subtitles": false,
  "subtitle_languages": ["en"],
  "auto_start": false,
  "minimize_to_tray": true,
  "notifications": true,
  "check_updates": true
}
```

| Setting | Type | Default | Description |
|---|---|---|---|
| `theme` | string | `"dark"` | `"dark"`, `"light"`, or `"system"` |
| `download_dir` | string | `"~/Downloads/MediaHub"` | Where downloaded files are saved |
| `max_concurrent` | integer | `3` | Number of parallel downloads (1–10) |
| `proxy` | string | `null` | HTTP/SOCKS5 proxy (`http://user:pass@host:port`) |
| `bandwidth_limit` | integer | `0` | Download speed limit in KB/s (0 = unlimited) |
| `format` | string | `"mp4"` | Preferred output format |
| `quality` | string | `"best"` | Preferred quality preset |
| `embed_metadata` | boolean | `true` | Embed metadata in output file |
| `embed_thumbnail` | boolean | `true` | Embed thumbnail in output file |
| `download_subtitles` | boolean | `false` | Download subtitles when available |
| `subtitle_languages` | array | `["en"]` | Subtitle language codes |
| `auto_start` | boolean | `false` | Start downloads immediately on URL paste |
| `minimize_to_tray` | boolean | `true` | Minimize to system tray instead of closing |
| `notifications` | boolean | `true` | Show desktop notifications on completion |
| `check_updates` | boolean | `true` | Automatically check for updates on startup |

---

## 🐳 Docker

```bash
# Clone the repository
git clone https://github.com/dsk-dev-ai/mediahub-downloader.git
cd mediahub-downloader

# Build and run with GUI (requires X11 on Linux)
docker compose up -d

# Run CLI via Docker (no GUI needed)
docker compose exec app python main.py "https://youtu.be/dQw4w9WgXcQ" --quality best

# Run interactive shell in container
docker compose exec app bash

# View logs
docker compose logs -f

# Stop container
docker compose down
```

### Docker Compose Configuration

```yaml
# docker-compose.yml
version: '3.8'
services:
  app:
    build: .
    container_name: mediahub
    environment:
      - DISPLAY=${DISPLAY}
      - PULSE_SERVER=unix:${XDG_RUNTIME_DIR}/pulse/native
    volumes:
      - ./downloads:/downloads
      - /tmp/.X11-unix:/tmp/.X11-unix:ro
      - ${XDG_RUNTIME_DIR}/pulse:${XDG_RUNTIME_DIR}/pulse:ro
    network_mode: host
```

---

## 🔧 Development

### Prerequisites

- **Python 3.9+**
- **FFmpeg** (auto-downloaded on first run, or install manually)
- **Git**
- **Make** (optional, for Makefile targets)

### Setup

```bash
# Clone the repository
git clone https://github.com/dsk-dev-ai/mediahub-downloader.git
cd mediahub-downloader

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install
```

### Run in Development Mode

```bash
python main.py
```

### Useful Makefile Commands

```bash
make run              # Run the application
make test             # Run all tests
make lint             # Run linters (black, flake8, mypy)
make format           # Auto-format code with black
make clean            # Clean build artifacts
make build-linux      # Build Linux executable
make build-deb        # Build Debian package
make docker-build     # Build Docker image
```

### Run Tests

```bash
# Run all tests with coverage
pytest tests/ --cov=mediahub -v

# Run specific test file
pytest tests/test_downloader.py -v

# Run tests matching a pattern
pytest -k "queue" -v

# Run tests with HTML coverage report
pytest tests/ --cov=mediahub --cov-report=html
```

### Code Quality

```bash
# Format code
black mediahub/ tests/ main.py

# Sort imports
isort mediahub/ tests/ main.py

# Lint
flake8 mediahub/ tests/ main.py

# Type check
mypy mediahub/ main.py
```

### Build Executable

```bash
# Linux executable (PyInstaller)
bash deployment/build/build_linux.sh

# Debian package
bash deployment/linux-deb/build.sh

# Windows executable (cross-compile from Linux or run on Windows)
# deployment/build/build_windows.bat
```

---

## 🤝 Contributing

**We welcome all contributions!** Whether you're fixing a typo, adding a feature, or improving the UI, your help is appreciated.

Please read our [Contributing Guide](CONTRIBUTING.md) for full details. Here's a quick overview:

### Ways to Contribute

- 🐛 **Report bugs** — Open an issue with a clear description and steps to reproduce
- 💡 **Suggest features** — Open a feature request issue
- 🎨 **Improve UI/UX** — Help us make the interface more beautiful and intuitive
- 🌐 **Translations** — Add or improve translations for the UI
- 📖 **Documentation** — Improve the README, docs, or docstrings
- ✅ **Tests** — Help us reach better test coverage
- 🐍 **Code** — Pick up an issue and submit a PR

### Quick Start for Contributors

```bash
# 1. Fork the repo
# 2. Clone your fork
git clone https://github.com/your-username/mediahub-downloader.git
cd mediahub-downloader

# 3. Create a branch
git checkout -b feature/my-awesome-feature

# 4. Make your changes and commit
git commit -m "feat: add my awesome feature"

# 5. Push and create a PR
git push origin feature/my-awesome-feature
```

### Commit Conventions

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add new download format selector
fix: resolve crash on empty URL paste
docs: update README with Docker instructions
style: format code with black
refactor: extract format validation logic
test: add tests for URL validation
chore: update dependencies
```

---

## 📜 Download History

MediaHub Downloader keeps a complete history of all your downloads in a local SQLite database (`~/.mediahub/history.db`).

**Features:**
- Search by URL, title, or filename
- Filter by status (completed, failed, cancelled)
- Filter by date range
- Export to CSV or JSON
- Clear history with one click
- Re-download from history

---

## ❤️ Support

**MediaHub Downloader is completely free and always will be.** No premium tiers, no subscriptions, no ads, no tracking, no data collection.

If you find it useful, here are some ways to support the project:

| Way | What to Do |
|---|---|
| ⭐ **Star the repo** | [Star on GitHub](https://github.com/dsk-dev-ai/mediahub-downloader) |
| 📢 **Share it** | Tell your friends and colleagues |
| ☕ **Buy me a coffee** | [ko-fi.com/dskdev](https://ko-fi.com/dskdev) |
| 💖 **Sponsor** | [GitHub Sponsors](https://github.com/sponsors/dsk-dev-ai) |
| 🐛 **Report bugs** | Open an issue on GitHub |
| 🛠️ **Contribute** | Submit a pull request |

Every star, share, and contribution helps keep this project alive and improving. Thank you! 🙏

---

## 📄 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2024 dsk-dev-ai

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🙏 Acknowledgments

- [**yt-dlp**](https://github.com/yt-dlp/yt-dlp) — The incredible download engine that powers everything behind the scenes
- [**FFmpeg**](https://ffmpeg.org/) — The Swiss Army knife of media processing
- [**PyQt6**](https://www.riverbankcomputing.com/software/pyqt/) — Qt6 Python bindings for the beautiful UI
- [**Qt6**](https://www.qt.io/) — The cross-platform GUI framework
- [**All Contributors**](https://github.com/dsk-dev-ai/mediahub-downloader/graphs/contributors) — Everyone who has helped improve this project

---

## 🗺️ Roadmap

### ✅ Done
- [x] Core download engine (yt-dlp wrapper)
- [x] Modern UI with glassmorphism design
- [x] Dark and Light theme support
- [x] Download queue with pause/resume/cancel
- [x] Real-time progress, speed, and ETA
- [x] Download history with search, filter, and export
- [x] Docker support with GUI and CLI modes
- [x] CLI mode for headless downloading
- [x] FFmpeg auto-bundling and management
- [x] Proxy and bandwidth limit settings
- [x] Multiple format support (MP4, MKV, WEBM, MP3, FLAC, etc.)
- [x] Playlist and channel downloads
- [x] Metadata and thumbnail embedding

### 🔜 In Progress
- [ ] Video preview / built-in player
- [ ] Batch URL import (paste multiple URLs at once)
- [ ] Internationalization (i18n) — translations
- [ ] Auto-updater for app updates
- [ ] macOS support

### 🔮 Planned
- [ ] Browser extension (Chrome, Firefox, Edge)
- [ ] ARM Linux builds (Raspberry Pi, etc.)
- [ ] Flatpak and Snap packages
- [ ] Portable mode (USB stick)
- [ ] Web interface (self-hosted)
- [ ] Download scheduling
- [ ] Smart URL detection (clipboard monitoring)
- [ ] Audio spectrum visualizer
- [ ] Theme editor / custom themes
- [ ] Plugin system for custom extractors

---

<div align="center">

**Made with ❤️ and Python**

[⬆ Back to top](#mediahub-downloader)

</div>
