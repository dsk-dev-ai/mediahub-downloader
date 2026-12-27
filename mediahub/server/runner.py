"""Process runner: serves the Flask app with waitress (preferred) or Flask."""

from __future__ import annotations

from .app import create_app
from .config import ServerConfig


def run_server(
    config: ServerConfig | None = None,
    host: str | None = None,
    port: int | None = None,
    debug: bool | None = None,
) -> None:
    config = config or ServerConfig()
    if host is not None:
        config.host = host
    if port is not None:
        config.port = port
    if debug is not None:
        config.debug = debug

    app = create_app(config)

    banner = [
        "",
        "  MediaHub Downloader - web backend",
        f"  Listening on http://{config.host}:{config.port}",
        f"  Download dir: {config.download_dir}",
    ]
    if config.self_destruct_seconds > 0:
        banner.append(
            f"  Self-destruct: ON ({config.self_destruct_seconds}s, "
            f"extendable={config.extendable})"
        )
    banner.append("")
    print("\n".join(banner))

    try:
        from waitress import serve

        serve(app, host=config.host, port=config.port, threads=8)
    except ImportError:  # pragma: no cover
        app.run(host=config.host, port=config.port, debug=config.debug, threaded=True)


if __name__ == "__main__":  # pragma: no cover
    run_server()
