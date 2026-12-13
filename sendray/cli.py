"""Command-line interface for launching the ShareTik server."""

import argparse
import ctypes
import os
import signal
import sys

from . import __version__
from .config import DEFAULT_HOST, DEFAULT_PORT, DEFAULT_ASSETS_DIR, SERVER_TITLE, ServerConfig
from .qrcode_gen import encode_qr
from .server import ShareTikHTTPServer, ShareTikRequestHandler
from .utils import format_size, get_local_ips, parse_size_spec, setup_logging


def _enable_windows_vt_mode() -> bool:
    """Enable ANSI escape sequences on Windows 10+ consoles when stdout is a TTY."""
    if os.name != "nt" or not sys.stdout.isatty():
        return sys.stdout.isatty()
    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            # ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
            if kernel32.SetConsoleMode(handle, mode.value | 0x0004):
                return True
    except Exception:
        pass
    return False


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sendray",
        description="SendRay — Serveur local rapide de partage et téléversement de fichiers.",
    )
    parser.add_argument(
        "positional_port",
        nargs="?",
        type=int,
        help=f"Optional port number for backward compatibility (default: {DEFAULT_PORT}).",
    )
    parser.add_argument(
        "-p", "--port",
        type=int,
        default=None,
        help=f"Port to listen on (default: {DEFAULT_PORT}).",
    )
    parser.add_argument(
        "-H", "--host",
        default=DEFAULT_HOST,
        help=f"Host/interface to bind (default: {DEFAULT_HOST}; use 127.0.0.1 for local only).",
    )
    parser.add_argument(
        "-d", "--dir",
        default=".",
        help="Directory to serve and receive uploads in (default: current directory).",
    )
    parser.add_argument(
        "--read-only",
        action="store_true",
        help="Disable file uploads and folder creation.",
    )
    parser.add_argument(
        "--pin",
        default=None,
        help="Require a PIN code to browse or upload files.",
    )
    parser.add_argument(
        "--max-size",
        default="2GB",
        help="Maximum upload request size, e.g. 500MB, 2GB, or 0 for unlimited (default: 2GB).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing files instead of auto-renaming collisions.",
    )
    parser.add_argument(
        "--show-hidden",
        action="store_true",
        help="Include dotfiles and hidden directories in listings.",
    )
    parser.add_argument(
        "--title",
        default=SERVER_TITLE,
        help=f"Nom affiché dans l'interface (défaut : {SERVER_TITLE}).",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable debug logging.",
    )
    parser.add_argument(
        "--no-qr",
        action="store_true",
        help="Do not print the QR code in the terminal on startup.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def _default_protected_paths(repo_root: str) -> tuple[str, ...]:
    candidates = [
        os.path.join(repo_root, "shareTik.py"),
        os.path.join(repo_root, "sendray"),
        os.path.join(repo_root, "tests"),
        os.path.join(repo_root, "assets"),
        os.path.join(repo_root, "pyproject.toml"),
        os.path.join(repo_root, "README.md"),
    ]
    return tuple(p for p in candidates if os.path.exists(p))


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logger = setup_logging(verbose=args.verbose)

    port = args.port if args.port is not None else (
        args.positional_port if args.positional_port is not None else DEFAULT_PORT
    )
    if not (0 <= port <= 65535):
        parser.error("Port must be between 0 and 65535.")

    target_dir = os.path.realpath(os.path.abspath(args.dir))
    if not os.path.isdir(target_dir):
        logger.error("Directory does not exist: %s", target_dir)
        return 1

    try:
        max_upload_bytes = parse_size_spec(args.max_size)
    except ValueError:
        parser.error(f"Invalid --max-size value: {args.max_size}")
        return 2

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config = ServerConfig(
        host=args.host,
        port=port,
        directory=target_dir,
        read_only=args.read_only,
        pin=args.pin,
        max_upload_bytes=max_upload_bytes,
        allow_overwrite=args.overwrite,
        show_hidden=args.show_hidden,
        title=args.title,
        assets_dir=DEFAULT_ASSETS_DIR,
        protected_paths=_default_protected_paths(repo_root),
    )

    with ShareTikHTTPServer((config.host, config.port), ShareTikRequestHandler, config) as httpd:
        bound_port = httpd.server_address[1]
        lan_urls = (
            [f"http://{ip}:{bound_port}" for ip in get_local_ips()]
            if config.host in {"0.0.0.0", ""}
            else []
        )
        local_url = f"http://127.0.0.1:{bound_port}" if config.host in {"0.0.0.0", ""} else f"http://{config.host}:{bound_port}"
        primary_url = lan_urls[0] if lan_urls else local_url

        logger.info("%s v%s démarré", config.title, __version__)
        logger.info("URL locale : %s", local_url)
        for url in lan_urls:
            logger.info("URL réseau : %s", url)
        logger.info("Dossier    : %s", config.directory)
        logger.info(
            "Mode       : %s | Accès : %s | Taille max : %s",
            "Lecture seule" if config.read_only else "Lecture/Écriture",
            "Code PIN actif" if config.pin else "Ouvert",
            "Illimitée" if config.max_upload_bytes == 0 else format_size(config.max_upload_bytes),
        )

        if not args.no_qr:
            ansi_ok = _enable_windows_vt_mode() or os.name != "nt"
            try:
                qr = encode_qr(primary_url)
                print(f"\nScannez ce code QR pour accéder directement à {primary_url} :\n")
                for line in qr.to_terminal_lines(ansi=ansi_ok):
                    print(f"  {line}")
                print()
            except Exception as exc:
                logger.debug("Impossible d'afficher le code QR : %s", exc)

        logger.info("Appuyez sur Ctrl+C pour arrêter le serveur.")

        def _handle_sigterm(signum, frame):
            raise KeyboardInterrupt

        if hasattr(signal, "SIGTERM"):
            signal.signal(signal.SIGTERM, _handle_sigterm)

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            logger.info("Arrêt du serveur...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
