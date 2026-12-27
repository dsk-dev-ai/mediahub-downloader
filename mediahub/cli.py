"""MediaHub Downloader command line interface.

mediahub <url> [options]        # shorthand for ``mediahub download <url>``
mediahub download <url> ...     # download MP4 or MP3
mediahub analyze <url>          # inspect available formats
mediahub serve [--port 8000]    # start the local web platform
mediahub gui                    # open the desktop (PyQt) app
mediahub launch                 # pick desktop app or web platform
mediahub history <list|clear|stats>
mediahub config <show|set|reset>
mediahub version | help
"""

from __future__ import annotations

import argparse
import json
import os
import sys

COMMANDS = {
    "download",
    "analyze",
    "serve",
    "gui",
    "launch",
    "history",
    "config",
    "version",
    "help",
}

BANNER = r"""
  __  __          _ _      _   _       _
 |  \/  |___ __ _(_) |__ _| | | |_  __| |__
 | |\/| / -_) _` | | / _` | |_| | || / _` / _|
 |_|  |_\___\__,_|_|_\__,_|\___/ \_,_\__,_\___|
 MediaHub Downloader - free, fast, open source
"""

HELP_TEXT = f"""{BANNER}
USAGE
  mediahub <url> [options]           Shorthand for `mediahub download`
  mediahub <command> [options]

COMMANDS
  download <url>    Download media as MP4 video or MP3 audio
  analyze  <url>    Show title, uploader and available formats
  serve             Start the local web platform (browser UI)
  gui               Launch the desktop application
  launch            Ask which mode to run (desktop vs web)
  history           list | clear | stats  - manage download history
  config            show | set <key> <value> | reset
  version           Print version
  help              Show this help menu

DOWNLOAD OPTIONS
  -o, --output DIR       Save to a folder (default: ~/Downloads/MediaHub)
  -q, --quality QUALITY  MP4: best|2160|1440|1080|720|480|360
                         MP3: 320|192|128
  --mp4                  Force MP4 video (default)
  --mp3, --audio-only    Extract MP3 audio
  -f, --format-id ID     Use an exact yt-dlp format id
  --list-formats         List formats and exit
  --api URL              Use a running MediaHub server instead of local engine

SERVE OPTIONS
  --host HOST            Bind address (default: 127.0.0.1)
  --port PORT            Port (default: 8000)
  --self-destruct SECS   Auto-shutdown after N seconds (0 = off, Render uses 120)
  --extendable           Allow the UI to extend the session
  --download-dir DIR     Where downloads are written
  --open                 Open the browser once the server is ready

EXAMPLES
  mediahub "https://youtu.be/dQw4w9WgXcQ" --mp3 -q 320
  mediahub download "https://youtube.com/watch?v=..." --mp4 -q 1080 -o ~/Videos
  mediahub serve --port 8000 --open
  mediahub analyze "https://vimeo.com/..."
  mediahub download "https://..." --api http://localhost:8000

ENVIRONMENT
  MEDIAHUB_API               Default server URL for --api
  MEDIAHUB_DOWNLOAD_DIR      Default output directory
  MEDIAHUB_PORT              Server port
  MEDIAHUB_SELF_DESTRUCT_SECONDS   Server lifetime (0 disables)
"""


def _inject_default_command(argv: list[str]) -> list[str]:
    if not argv:
        return ["launch"]
    first = argv[0]
    if first in COMMANDS or first in ("-h", "--help", "-v", "--version"):
        return argv
    if first.startswith("-"):
        return argv
    return ["download", *argv]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mediahub",
        description="MediaHub Downloader - free, fast, open-source media downloader",
        add_help=False,
    )
    parser.add_argument("-h", "--help", action="store_true", dest="show_help")

    sub = parser.add_subparsers(dest="command")

    dl = sub.add_parser("download", help="Download media")
    dl.add_argument("url")
    dl.add_argument("-o", "--output")
    dl.add_argument("-q", "--quality")
    dl.add_argument("--mp4", action="store_true")
    dl.add_argument("--mp3", "--audio-only", action="store_true", dest="mp3")
    dl.add_argument("-f", "--format-id")
    dl.add_argument("--list-formats", action="store_true")
    dl.add_argument("--api")

    an = sub.add_parser("analyze", help="Analyze a URL")
    an.add_argument("url")
    an.add_argument("--api")

    sv = sub.add_parser("serve", help="Start the local web platform")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=int(os.getenv("MEDIAHUB_PORT", "8000")))
    sv.add_argument(
        "--self-destruct",
        type=int,
        default=int(os.getenv("MEDIAHUB_SELF_DESTRUCT_SECONDS", "0")),
    )
    sv.add_argument("--extendable", action="store_true")
    sv.add_argument("--download-dir")
    sv.add_argument("--open", action="store_true")

    sub.add_parser("gui", help="Launch the desktop application")
    sub.add_parser("launch", help="Pick desktop app or web platform")
    sub.add_parser("version", help="Print version")
    sub.add_parser("help", help="Show help menu")

    hist = sub.add_parser("history", help="Manage download history")
    hist.add_argument(
        "action", nargs="?", default="list", choices=["list", "clear", "stats"]
    )

    cfg = sub.add_parser("config", help="Manage configuration")
    cfg.add_argument(
        "action", nargs="?", default="show", choices=["show", "set", "reset"]
    )
    cfg.add_argument("key", nargs="?")
    cfg.add_argument("value", nargs="?")

    return parser


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "--server":
        argv = ["serve", *argv[1:]]
    argv = _inject_default_command(argv)

    parser = build_parser()
    args = parser.parse_args(argv)

    if getattr(args, "show_help", False):
        print(HELP_TEXT)
        return 0

    command = args.command or "help"

    try:
        if command == "help":
            print(HELP_TEXT)
            return 0
        if command == "version":
            return cmd_version()
        if command == "download":
            return cmd_download(args)
        if command == "analyze":
            return cmd_analyze(args)
        if command == "serve":
            return cmd_serve(args)
        if command == "gui":
            return cmd_gui()
        if command == "launch":
            from mediahub.launcher import run_launcher

            return run_launcher()
        if command == "history":
            return cmd_history(args)
        if command == "config":
            return cmd_config(args)
    except KeyboardInterrupt:
        print("\nInterrupted.")
        return 130
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    parser.print_help()
    return 1


def cmd_version() -> int:
    from mediahub import __version__

    print(f"MediaHub Downloader v{__version__}")
    return 0


def _resolve_api(args) -> str | None:
    return getattr(args, "api", None) or os.getenv("MEDIAHUB_API")


def cmd_analyze(args) -> int:
    api_url = _resolve_api(args)
    if api_url:
        from mediahub.client import MediaHubClient

        info = MediaHubClient(api_url).analyze(args.url)
        print(_format_info(info))
        return 0

    from mediahub.core.downloader import MediaDownloader
    from mediahub.ffmpeg.manager import FFmpegManager

    downloader = MediaDownloader(ffmpeg_path=FFmpegManager().find())
    info = downloader.extract_info(args.url)
    print(f"Title:    {info.title}")
    print(f"Uploader: {info.uploader or 'Unknown'}")
    print(f"Duration: {info.duration_str}")
    print(f"Views:    {info.views if info.views is not None else 'N/A'}")
    print("\nFormats:")
    for fmt in info.formats[:40]:
        print(
            f"  {fmt.format_id:>10}  {fmt.ext:<5} {fmt.resolution or 'audio':<12} {fmt.note or ''}"
        )
    return 0


def _format_info(info: dict) -> str:
    lines = [
        f"Title:    {info.get('title', '')}",
        f"Uploader: {info.get('uploader') or 'Unknown'}",
        f"Duration: {info.get('duration_str', 'N/A')}",
        f"Views:    {info.get('views') if info.get('views') is not None else 'N/A'}",
        "",
        "Formats:",
    ]
    for fmt in info.get("formats", [])[:40]:
        lines.append(
            f"  {fmt.get('format_id', ''):>10}  {fmt.get('ext', ''):<5} {fmt.get('resolution', ''):<12} {fmt.get('note') or ''}"
        )
    return "\n".join(lines)


def cmd_download(args) -> int:
    api_url = _resolve_api(args)
    media_type = "mp3" if args.mp3 else "mp4"
    default_quality = "192" if media_type == "mp3" else "best"
    quality = args.quality or default_quality
    output = args.output or os.getenv("MEDIAHUB_DOWNLOAD_DIR")

    if api_url:
        return _download_remote(args, api_url, media_type, quality, output)
    return _download_local(args, media_type, quality, output)


def _download_remote(args, api_url, media_type, quality, output) -> int:
    from mediahub.client import MediaHubClient

    client = MediaHubClient(api_url)

    if args.list_formats:
        print(_format_info(client.analyze(args.url)))
        return 0

    job = client.create_job(
        args.url, media_type=media_type, quality=quality, output_path=output
    )
    job_id = job["id"]
    print(f"Queued job {job_id} ({media_type.upper()}) on {api_url}")

    def on_progress(j):
        pct = j.get("progress", 0)
        speed = j.get("speed") or ""
        eta = j.get("eta") or ""
        print(
            f"\r  {j.get('status'):<11} {pct:>3}%  {speed:<12} ETA {eta:<8}",
            end="",
            flush=True,
        )

    final = client.wait(job_id, on_progress=on_progress)
    print()
    if final.get("status") == "completed":
        try:
            dest = client.download_file(job_id, output)
            print(f"Saved to {dest}")
        except Exception as exc:  # noqa: BLE001
            print(f"Download finished on server but file fetch failed: {exc}")
        return 0
    print(f"Job {final.get('status')}: {final.get('error') or ''}", file=sys.stderr)
    return 1


def _download_local(args, media_type, quality, output) -> int:
    from pathlib import Path

    from mediahub.core.downloader import MediaDownloader
    from mediahub.core.models import DownloadItem
    from mediahub.ffmpeg.manager import FFmpegManager

    downloader = MediaDownloader(ffmpeg_path=FFmpegManager().find())

    if args.list_formats:
        info = downloader.extract_info(args.url)
        print(f"Title: {info.title}\n")
        for fmt in info.formats[:40]:
            print(
                f"  {fmt.format_id:>10}  {fmt.ext:<5} {fmt.resolution or 'audio':<12} {fmt.note or ''}"
            )
        return 0

    out_dir = (
        Path(output).expanduser() if output else Path.home() / "Downloads" / "MediaHub"
    )
    out_dir.mkdir(parents=True, exist_ok=True)

    title = ""
    try:
        title = downloader.extract_info(args.url).title
    except Exception:
        pass

    item = DownloadItem(
        url=args.url,
        title=title,
        media_type=media_type,
        quality=quality,
        output_path=str(out_dir),
    )
    if args.format_id:
        item.format_id = args.format_id

    def on_progress(pct, speed, eta, downloaded, total, status):
        print(
            f"\r  {status:<11} {pct:>3}%  {speed or '':<12} ETA {eta or '':<8}",
            end="",
            flush=True,
        )

    def on_status(status, error):
        if error:
            print(f"\n  error: {error}")

    print(f"Downloading {args.url} as {media_type.upper()} ({quality}) -> {out_dir}")
    ok = downloader.download(item, on_progress, on_status)
    print()
    if ok:
        print(f"Saved: {item.file_path or out_dir}")
        return 0
    print(f"Download failed: {item.error or 'unknown error'}", file=sys.stderr)
    return 1


def cmd_serve(args) -> int:
    from pathlib import Path

    from mediahub.server import ServerConfig, run_server

    config = ServerConfig(
        host=args.host,
        port=args.port,
        self_destruct_seconds=args.self_destruct,
        extendable=args.extendable,
    )
    if args.download_dir:
        config.download_dir = Path(args.download_dir).expanduser()

    if args.open:
        import threading
        import webbrowser

        threading.Timer(
            1.2, lambda: webbrowser.open(f"http://{args.host}:{args.port}")
        ).start()

    run_server(config)
    return 0


def cmd_gui() -> int:
    try:
        from mediahub.ui.app import MediaHubApp
    except Exception as exc:  # noqa: BLE001
        print(f"Desktop UI unavailable ({exc}). Try: mediahub serve", file=sys.stderr)
        return 1

    app = MediaHubApp(sys.argv)
    return app.run()


def cmd_history(args) -> int:
    from mediahub.services.history import HistoryService

    service = HistoryService()
    if args.action == "clear":
        service.clear()
        print("History cleared.")
        return 0
    if args.action == "stats":
        print(json.dumps(service.get_stats(), indent=2))
        return 0
    entries = service.get_all()
    if not entries:
        print("No history yet.")
        return 0
    for entry in entries:
        print(
            f"[{entry.get('status', '?'):<10}] {entry.get('title') or entry.get('url')}"
        )
    return 0


def cmd_config(args) -> int:
    from mediahub.services.settings import SettingsService

    settings = SettingsService()
    if args.action == "reset":
        settings.reset()
        print("Settings reset to defaults.")
        return 0
    if args.action == "set":
        if not args.key or args.value is None:
            print("Usage: mediahub config set <key> <value>", file=sys.stderr)
            return 1
        value: object = args.value
        if args.value.isdigit():
            value = int(args.value)
        elif args.value.lower() in ("true", "false"):
            value = args.value.lower() == "true"
        settings.set(args.key, value)
        print(f"{args.key} = {value}")
        return 0
    print(json.dumps(settings.get_all(), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
