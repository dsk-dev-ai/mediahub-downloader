# Developer Documentation

This guide provides in-depth information about the MediaHub Downloader codebase, architecture, and development workflow.

---

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Module Descriptions](#module-descriptions)
- [How to Extend](#how-to-extend)
- [Building and Packaging](#building-and-packaging)
- [Docker Development](#docker-development)
- [Testing Strategy](#testing-strategy)
- [Performance Considerations](#performance-considerations)
- [Cross-platform Notes](#cross-platform-notes)

---

## Architecture Overview

MediaHub Downloader follows a **layered architecture** with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────┐
│                      CLI Layer                          │
│               main.py (argparse entry)                  │
├─────────────────────────────────────────────────────────┤
│                      GUI Layer                          │
│           mediahub/ui/ (PyQt6 application)              │
│  ┌─────────┬──────────────┬──────────┬──────────────┐   │
│  │  Home   │  Downloads   │ History  │  Settings    │   │
│  │  Page   │    Page      │   Page   │    Page      │   │
│  └────┬────┴──────┬───────┴────┬─────┴──────┬───────┘   │
│       │           │            │            │           │
│  ┌────┴───────────┴────────────┴────────────┴───────┐   │
│  │              Widgets Layer                       │   │
│  │  URL Input │ Download Card │ Progress Bar │ ...  │   │
│  └───────────────────────────┬──────────────────────┘   │
├──────────────────────────────┼──────────────────────────┤
│                   Service Layer                         │
│  ┌─────────────┬────────────┬──────────────┬────────┐   │
│  │  Settings   │  History   │   Updater    │ ...    │   │
│  └──────┬──────┴─────┬──────┴──────┬───────┴────────┘   │
├─────────┼────────────┼─────────────┼────────────────────┤
│         │            │             │                    │
│  ┌──────┴────────────┴─────────────┴────────────────┐   │
│  │                Core Layer                        │   │
│  │  Downloader │ Queue Manager │ Models │ ...       │   │
│  └──────────────────────┬───────────────────────────┘   │
│                         │                               │
│  ┌──────────────────────┴───────────────────────────┐   │
│  │         External Dependencies                    │   │
│  │  yt-dlp │ FFmpeg │ SQLite │ File System          │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

### Design Principles

- **Separation of concerns**: Each module has a single responsibility
- **Testability**: Core logic is isolated from UI and I/O
- **Extensibility**: New formats, websites, and UI components can be added with minimal changes
- **Cross-platform**: Platform-specific code is abstracted behind interfaces

---

## Module Descriptions

### Entry Point (`main.py`)

The main entry point handles:

1. **CLI argument parsing**: Uses `argparse` for command-line options
2. **Mode dispatch**: Decides between CLI mode and GUI mode
3. **GUI initialization**: Creates and runs the PyQt6 application
4. **Exception handling**: Global exception handler for crash reporting

```python
# main.py structure
def parse_args(): ...  # argparse setup
def cli_mode(args): ...  # headless download
def gui_mode(): ...  # PyQt6 app launch
def main(): ...  # dispatcher
```

### Core Layer (`mediahub/core/`)

#### downloader.py

The download engine wraps yt-dlp with a clean API:

```python
class Downloader:
    """High-level download controller wrapping yt-dlp."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self._progress_callbacks: list[Callable] = []

    def download(self, url: str, options: DownloadOptions) -> DownloadResult:
        """Download media from URL with specified options."""

    def list_formats(self, url: str) -> list[Format]:
        """List available formats for a URL."""

    def extract_info(self, url: str) -> MediaInfo:
        """Extract metadata without downloading."""

    def cancel(self, download_id: str) -> None:
        """Cancel an active download."""

    def on_progress(self, callback: Callable) -> None:
        """Register progress callback."""
```

Key design decisions:
- Uses yt-dlp's `progress_hooks` for real-time progress reporting
- Emits signals via callbacks (decoupled from UI)
- Supports cancellation via yt-dlp's interrupt mechanism
- Manages FFmpeg integration for post-processing

#### queue.py

Manages concurrent downloads:

```python
class DownloadQueue:
    """Thread-safe queue for managing concurrent downloads."""

    def __init__(self, max_concurrent: int = 3):
        self._queue: deque[DownloadTask] = deque()
        self._active: dict[str, DownloadTask] = {}
        self._max_concurrent = max_concurrent

    def enqueue(self, task: DownloadTask) -> str:
        """Add download to queue. Returns task ID."""

    def pause(self, task_id: str) -> None:
        """Pause a queued or active download."""

    def resume(self, task_id: str) -> None:
        """Resume a paused download."""

    def cancel(self, task_id: str) -> None:
        """Cancel and remove a download."""

    def retry(self, task_id: str) -> None:
        """Retry a failed download."""

    @property
    def status(self) -> QueueStatus:
        """Current queue status summary."""
```

Implementation details:
- Uses `threading.Semaphore` to limit concurrent downloads
- Paused downloads are stored separately from the active queue
- Each download runs in its own thread to keep UI responsive
- Thread safety via `threading.Lock`

#### models.py

Pydantic data models:

```python
from pydantic import BaseModel
from enum import Enum
from typing import Optional


class DownloadStatus(Enum):
    PENDING = "pending"
    DOWNLOADING = "downloading"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class Format(str, Enum):
    MP4 = "mp4"
    MKV = "mkv"
    WEBM = "webm"
    AVI = "avi"
    MOV = "mov"
    MP3 = "mp3"
    AAC = "aac"
    M4A = "m4a"
    FLAC = "flac"
    OGG = "ogg"
    WAV = "wav"


class Quality(str, Enum):
    BEST = "best"
    Q4K = "2160p"
    Q1440P = "1440p"
    Q1080P = "1080p"
    Q720P = "720p"
    Q480P = "480p"
    Q360P = "360p"
    AUDIO = "audio"


class DownloadOptions(BaseModel):
    url: str
    format: Format = Format.MP4
    quality: Quality = Quality.BEST
    output_dir: Optional[str] = None
    filename_template: str = "%(title)s.%(ext)s"
    embed_metadata: bool = True
    embed_thumbnail: bool = True
    download_subtitles: bool = False
    subtitle_languages: list[str] = ["en"]


class DownloadResult(BaseModel):
    task_id: str
    title: str
    url: str
    status: DownloadStatus
    file_path: Optional[str]
    file_size: Optional[int]
    duration: Optional[float]
    error: Optional[str]
    formats_available: list[Format]


class MediaInfo(BaseModel):
    title: str
    url: str
    duration: float
    thumbnail: str
    uploader: str
    formats: list[FormatInfo]
    subtitles: list[str]
```

### FFmpeg Module (`mediahub/ffmpeg/`)

Manages FFmpeg discovery and usage:

```python
class FFmpegManager:
    """Discovers and manages FFmpeg binary."""

    @staticmethod
    def find_or_download() -> Path:
        """Find FFmpeg in PATH or download it."""

    @staticmethod
    def convert(input_path: Path, output_format: str) -> Path:
        """Convert media file using FFmpeg."""

    @staticmethod
    def extract_audio(input_path: Path, output_format: str) -> Path:
        """Extract audio stream from video."""
```

On first run, if FFmpeg is not found in PATH, the manager downloads a pre-built binary from a trusted source and caches it in the app's data directory.

### Services Layer (`mediahub/services/`)

#### settings.py

Persistent settings management:

```python
class Settings(BaseSettings):
    """Application settings stored in ~/.mediahub/config.json."""

    model_config = SettingsConfigDict(json_file="~/.mediahub/config.json")

    theme: str = "dark"
    download_dir: str = "~/Downloads/MediaHub"
    max_concurrent: int = 3
    proxy: Optional[str] = None
    bandwidth_limit: int = 0
    format: Format = Format.MP4
    quality: Quality = Quality.BEST
    embed_metadata: bool = True
    embed_thumbnail: bool = True
    download_subtitles: bool = False
    subtitle_languages: list[str] = ["en"]
    auto_start: bool = False
    minimize_to_tray: bool = True
    notifications: bool = True
    check_updates: bool = True

    def save(self) -> None:
        """Persist settings to disk."""

    @classmethod
    def load(cls) -> "Settings":
        """Load settings from disk or return defaults."""
```

Uses pydantic-settings for JSON file management. Settings are automatically validated on load.

#### history.py

Download history management:

```python
class DownloadHistory:
    """SQLite-backed download history."""

    def __init__(self, db_path: Path = Path.home() / ".mediahub" / "history.db"):
        self._conn = sqlite3.connect(db_path)
        self._init_db()

    def add_entry(self, entry: DownloadEntry) -> None:
        """Add a download to history."""

    def search(self, query: str) -> list[DownloadEntry]:
        """Search history by URL, title, or filename."""

    def filter(
        self,
        status: Optional[DownloadStatus] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
    ) -> list[DownloadEntry]:
        """Filter history by status and date range."""

    def export(self, path: Path, format: str = "csv") -> None:
        """Export history to CSV or JSON."""

    def clear(self) -> None:
        """Clear all history."""

    def delete_entry(self, entry_id: int) -> None:
        """Delete a single history entry."""
```

#### updater.py

Checks for updates:

```python
class Updater:
    """Checks GitHub releases for newer versions."""

    @staticmethod
    def check_version(current: str) -> Optional[str]:
        """Check if a newer version is available. Returns version string or None."""

    @staticmethod
    def get_release_notes(version: str) -> str:
        """Get release notes for a specific version."""
```

### UI Layer (`mediahub/ui/`)

Uses PyQt6 with QML-like styling via Qt Style Sheets (QSS).

#### app.py

Main application window:

```python
class MainWindow(QMainWindow):
    """Main application window with navigation and page stack."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("MediaHub Downloader")
        self.setMinimumSize(1000, 700)
        self._setup_ui()
        self._apply_theme()

    def _setup_ui(self):
        """Create navigation, status bar, and page stack."""
        self.nav_bar = NavigationBar()
        self.stack = QStackedWidget()
        self.stack.addWidget(HomePage())
        self.stack.addWidget(DownloadsPage())
        self.stack.addWidget(HistoryPage())
        self.stack.addWidget(SettingsPage())
```

#### pages/

Each page is a `QWidget` subclass:

- **HomePage**: URL input, format/quality selector, download button
- **DownloadsPage**: Active downloads, queue management
- **HistoryPage**: Searchable, filterable download history
- **SettingsPage**: Application configuration

#### widgets/

Reusable UI components:

- **UrlInput**: QLineEdit with paste detection, validation, and auto-detection
- **DownloadCard**: QFrame showing a single download's progress, speed, ETA
- **ProgressBar**: Custom QProgressBar with animated gradient
- **FormatSelector**: Dropdown/buttons for format and quality selection

#### themes/

Theme definitions using QSS:

```python
class DarkTheme:
    PRIMARY = "#6C5CE7"
    SECONDARY = "#00CEC9"
    BG_PRIMARY = "#1a1a2e"
    BG_SECONDARY = "#16213e"
    BG_CARD = "#1e1e3a"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#a0a0c0"
    TEXT_MUTED = "#666699"
    SUCCESS = "#00b894"
    ERROR = "#e17055"
    WARNING = "#fdcb6e"

    @classmethod
    def to_qss(cls) -> str: ...
```

---

## How to Extend

### Adding a New Output Format

1. **Add the format to the enum** in `mediahub/core/models.py`:
   ```python
   class Format(str, Enum):
       # ... existing formats ...
       NEW_FORMAT = "new_format"
   ```

2. **Add format info** to the format table in `mediahub/core/downloader.py`:
   ```python
   FORMAT_MAP = {
       # ... existing mappings ...
       Format.NEW_FORMAT: {"extension": "newf", "video": True, "audio": True},
   }
   ```

3. **Add FFmpeg conversion** if needed in `mediahub/ffmpeg/manager.py`:
   ```python
   # Add conversion command for new format
   ```

4. **Update the UI** dropdown in `mediahub/ui/widgets/format_selector.py`

5. **Update documentation** in README format table

### Adding a New UI Page

1. **Create the page** in `mediahub/ui/pages/`:
   ```python
   class NewPage(QWidget):
       def __init__(self):
           super().__init__()
           layout = QVBoxLayout()
           # ... add widgets ...
           self.setLayout(layout)
   ```

2. **Register in app.py**:
   ```python
   class MainWindow(QMainWindow):
       def _setup_ui(self):
           self.stack.addWidget(NewPage())
           self.nav_bar.add_button("New Page", ICON_NEW)
   ```

3. **Add navigation** in `mediahub/ui/widgets/navigation.py`:
   ```python
   # Add navigation entry
   ```

### Adding a New Setting

1. **Define in `mediahub/services/settings.py`**:
   ```python
   class Settings(BaseSettings):
       new_setting: str = "default_value"
   ```

2. **Add UI control** in `mediahub/ui/pages/settings.py`:
   ```python
   self.new_setting_input = QLineEdit()
   self.new_setting_input.setText(settings.new_setting)
   ```

3. **Wire up save/load** in settings page logic

### Adding a New Download Source (Website)

MediaHub Downloader uses yt-dlp, so any website supported by yt-dlp works automatically. If you need custom handling:

1. **Add extractor options** in `mediahub/core/downloader.py`:
   ```python
   def _get_extractor_opts(self, url: str) -> dict:
       if "custom-site.com" in url:
           return {"extractor_args": {"custom": []}}
   ```

2. **Add format handling** if the site has specific requirements

---

## Building and Packaging

### Linux Executable (PyInstaller)

```bash
bash deployment/build/build_linux.sh
```

This script:
1. Creates a virtual environment
2. Installs dependencies
3. Runs PyInstaller with the spec file
4. Packages the dist into a single executable

The spec file (`deployment/build/mediahub.spec`) includes:
- Binary and data files
- FFmpeg bundling
- Theme resources
- Icon and metadata

### Debian Package

```bash
bash deployment/linux-deb/build.sh
```

This creates a `.deb` package with:
- Application binary
- Desktop entry (`.desktop` file)
- MIME type registration
- Icon installation
- Man page

### Windows Executable

```batch
deployment\build\build_windows.bat
```

Uses PyInstaller to create a single `.exe` file with:
- Embedded Python runtime
- FFmpeg binary
- Application icon

### Cross-compilation Notes

- **Linux → Windows**: Can cross-compile using `wine` and `cx_Freeze` or by setting up a MinGW cross-compilation toolchain
- **Linux → macOS**: Requires macOS VM or CI service (GitHub Actions macOS runner)
- **Docker**: Recommended for reproducible builds across platforms

---

## Docker Development

### Development with Docker

```bash
# Build the development image
docker build -t mediahub-dev -f Dockerfile.dev .

# Run with source mounted for live development
docker run -it --rm \
  -v $(pwd):/app \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  mediahub-dev
```

### Dockerfile Structure

```dockerfile
# Dockerfile
FROM python:3.11-slim

# Install system deps
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libgl1-mesa-glx \
    libegl1-mesa \
    libxkbcommon0 \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . /app
WORKDIR /app

# Default: run GUI
CMD ["python", "main.py"]
```

### Docker Compose

```yaml
# docker-compose.yml
version: '3.8'
services:
  app:
    build: .
    container_name: mediahub
    environment:
      - DISPLAY=${DISPLAY}
    volumes:
      - ./downloads:/downloads
      - /tmp/.X11-unix:/tmp/.X11-unix:ro
    network_mode: host
```

For headless CLI mode:

```bash
docker compose run --rm app python main.py "https://..." --quality best
```

---

## Testing Strategy

### Test Pyramid

```
        ╱──────╲
       ╱ E2E   ╲         <-- Full app tests (planned)
      ╱──────────╲
     ╱ Integration ╲     <-- Module interaction tests
    ╱────────────────╲
   ╱   Unit Tests     ╲  <-- Individual class/function tests
  ╱──────────────────────╲
```

### Unit Tests

- Test individual classes and functions in isolation
- Mock external dependencies (yt-dlp, network, file system)
- Fast execution (milliseconds per test)
- Located in `tests/` directory matching the module structure

### Integration Tests

- Test interaction between modules (e.g., Downloader + Queue)
- Use temporary directories for file operations
- May use real yt-dlp for a subset of tests (marked with `@pytest.mark.integration`)

### E2E Tests (Future)

- Test the full application with a mock server
- GUI automation using `pytest-qt` or similar
- CLI mode testing with subprocess

### Test Coverage Goals

| Module | Coverage Target | Current |
|---|---|---|
| core/downloader.py | 90% | 85% |
| core/queue.py | 95% | 90% |
| core/models.py | 100% | 100% |
| services/settings.py | 90% | 80% |
| services/history.py | 85% | 75% |
| ui/pages/ | 70% | 50% |
| ui/widgets/ | 60% | 40% |

### Running Tests

```bash
# Unit tests only
pytest tests/ -m "not integration" -v

# Integration tests only
pytest tests/ -m integration -v

# All tests with coverage
pytest tests/ --cov=mediahub -v

# Performance tests
pytest tests/ -m performance --benchmark-only
```

---

## Performance Considerations

### Download Performance

- **Concurrent downloads**: Limited by `max_concurrent` setting (default 3). Each download runs in a separate thread. Too many concurrent downloads can saturate the network interface.
- **Bandwidth limiting**: Implemented at the yt-dlp level using the `--limit-rate` option. The UI allows setting this in KB/s.
- **Buffer management**: yt-dlp manages its own download buffers. We don't add additional buffering.

### UI Performance

- **Progress updates**: Throttled to update the UI at most every 200ms to avoid overwhelming the event loop
- **History table**: Uses pagination (50 entries per page) for large histories
- **Animations**: Use Qt's animation framework with GPU acceleration where available
- **Memory**: Download history is lazily loaded. Only visible entries are kept in memory.

### Database Performance

- **SQLite WAL mode**: Enabled for better concurrent read/write performance
- **Indexes**: Created on `url`, `status`, and `timestamp` columns
- **VACUUM**: Automatic VACUUM when the database grows beyond 10MB

### Profiling

```bash
# Profile the application
python -m cProfile -o profile.stats main.py
python -m pstats profile.stats

# Memory profiling
pip install memory_profiler
python -m memory_profiler main.py
```

---

## Cross-platform Notes

### Windows

- **PyQt6**: Works natively on Windows. No additional DLLs needed.
- **Paths**: Use `pathlib` for path handling. Windows uses backslashes but Python handles this.
- **FFmpeg**: The auto-downloader includes a Windows build
- **Packaging**: PyInstaller creates a single `.exe` that works without Python installed
- **Known issues**: Long paths (>260 chars) — we handle this by using `\\?\` prefix when needed

### Linux

- **PyQt6**: Requires `libxcb` and related X11 libraries. Most distros have these installed.
- **AppImage**: Self-contained executable format. Works on most Linux distributions.
- **Debian package**: Creates proper desktop integration with `.desktop` file and MIME types.
- **Wayland**: Experimental support. Falls back to XWayland if needed.
- **Snap/Flatpak**: Planned for future releases.

### macOS (Future)

- **PyQt6**: Works natively on macOS with Cocoa backend.
- **Notarization**: Apple requires notarization for distributed apps.
- **Bundle**: `.app` bundle created with `py2app` or PyInstaller.
- **ARM/M1**: Native builds for Apple Silicon planned.

### Platform Detection

```python
import platform


class Platform:
    @staticmethod
    def is_windows() -> bool:
        return platform.system() == "Windows"

    @staticmethod
    def is_linux() -> bool:
        return platform.system() == "Linux"

    @staticmethod
    def is_macos() -> bool:
        return platform.system() == "Darwin"

    @staticmethod
    def data_dir() -> Path:
        """Platform-appropriate data directory."""
        if Platform.is_windows():
            return Path(os.environ.get("APPDATA", Path.home() / "AppData"))
        elif Platform.is_macos():
            return Path.home() / "Library" / "Application Support"
        else:
            return Path(
                os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")
            )
```

### Platform-specific Code Patterns

When platform-specific code is needed, encapsulate it behind an interface:

```python
# Good — abstracted
class SystemUtils:
    @staticmethod
    def open_file_manager(path: Path) -> None:
        if Platform.is_windows():
            os.startfile(path)
        elif Platform.is_macos():
            subprocess.run(["open", str(path)])
        else:
            subprocess.run(["xdg-open", str(path)])


# Bad — scattered if/else
# Don't do this in your business logic
```

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `MEDIAHUB_CONFIG_DIR` | Override config directory | `~/.mediahub` |
| `MEDIAHUB_NO_FFMPEG_DOWNLOAD` | Skip FFmpeg auto-download | `false` |
| `MEDIAHUB_FFMPEG_PATH` | Custom FFmpeg binary path | auto-detect |
| `MEDIAHUB_DEBUG` | Enable debug logging | `false` |
| `MEDIAHUB_LOG_FILE` | Log file path | `~/.mediahub/logs/app.log` |
| `PYQT_DEBUG` | PyQt internal debug output | `false` |

---

## Logging

```python
# mediahub/utils/logger.py
import logging


def setup_logging(debug: bool = False) -> None:
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(LOG_PATH),
            logging.StreamHandler(),
        ],
    )


# Usage in any module
logger = logging.getLogger(__name__)
logger.info("Download started: %s", url)
logger.error("Download failed: %s", error)
```

---

## Error Handling

```python
# Custom exceptions
class MediaHubError(Exception):
    """Base exception for all app errors."""


class DownloadError(MediaHubError):
    """Raised when a download fails."""


class FFmpegNotFoundError(MediaHubError):
    """Raised when FFmpeg is required but not found."""


class NetworkError(MediaHubError):
    """Raised on network-related failures."""


class InvalidURLError(MediaHubError):
    """Raised when the URL is invalid or unsupported."""


class SettingsError(MediaHubError):
    """Raised on settings I/O or validation errors."""
```

All unhandled exceptions are caught by the global exception handler in `main.py`, which shows a user-friendly error dialog and logs the full traceback.

---

## Contributing to This Document

If you find something missing or incorrect in this developer guide, please open a pull request! Good developer documentation is as important as good code.

---

**Next steps**: Check out the [Contributing Guide](../CONTRIBUTING.md) to start making changes!
