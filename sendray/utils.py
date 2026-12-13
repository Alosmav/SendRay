"""Utility helpers for path safety, filename sanitization, networking, and logging."""

from datetime import datetime
import logging
import ntpath
import os
import posixpath
import socket
import sys

from .config import FILE_ICON_BY_EXTENSION, STATIC_PREFIX

WINDOWS_RESERVED_NAMES = frozenset({
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
})
INVALID_FILENAME_CHARS = frozenset('<>:"/\\|?*')


def setup_logging(verbose: bool = False) -> logging.Logger:
    """Configure UTF-8 safe console logging for the sendray package."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

    logger = logging.getLogger("sendray")
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.propagate = False
    return logger


def get_local_ips() -> list[str]:
    """Return non-loopback local IPv4 addresses available on this host."""
    ips: set[str] = set()

    for target in (("8.8.8.8", 80), ("10.255.255.255", 1)):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.settimeout(0.2)
                sock.connect(target)
                ip = sock.getsockname()[0]
                if ip and not ip.startswith(("127.", "169.254.")):
                    ips.add(ip)
        except OSError:
            continue

    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip and not ip.startswith(("127.", "169.254.")):
                ips.add(ip)
    except OSError:
        pass

    return sorted(ips)


def sanitize_filename(raw_name: str) -> str | None:
    """Extract a safe single filename component suitable for Windows and POSIX.

    Returns None when the input cannot yield a valid filename.
    """
    if not raw_name:
        return None

    # Handle clients sending full Windows or POSIX paths (e.g., C:\fakepath\doc.pdf).
    name = posixpath.basename(ntpath.basename(raw_name))
    cleaned = "".join(
        ch for ch in name
        if ord(ch) >= 32 and ch not in INVALID_FILENAME_CHARS
    )
    cleaned = cleaned.strip().rstrip(". ")

    if not cleaned or cleaned in {".", ".."}:
        return None

    stem, ext = os.path.splitext(cleaned)
    if stem.upper() in WINDOWS_RESERVED_NAMES:
        cleaned = f"_{stem}{ext}"

    return cleaned


def resolve_unique_path(target_dir: str, filename: str, allow_overwrite: bool = False) -> str:
    """Return a destination path inside target_dir, adding a numeric suffix on collision."""
    candidate = os.path.join(target_dir, filename)
    if allow_overwrite or not os.path.exists(candidate):
        return candidate

    stem, ext = os.path.splitext(filename)
    counter = 1
    while True:
        numbered = os.path.join(target_dir, f"{stem} ({counter}){ext}")
        if not os.path.exists(numbered):
            return numbered
        counter += 1


def resolve_safe_subpath(root_dir: str, rel_path: str) -> str | None:
    """Resolve rel_path within root_dir, returning None if it escapes root_dir."""
    root_real = os.path.realpath(root_dir)
    stripped = rel_path.replace("\\", "/").lstrip("/")
    if not stripped:
        return root_real

    parts = [part for part in stripped.split("/") if part not in {"", "."}]
    if any(part == ".." for part in parts):
        return None

    candidate = os.path.realpath(os.path.join(root_real, *parts))
    try:
        if os.path.commonpath([root_real, candidate]) != root_real:
            return None
    except ValueError:
        return None
    return candidate


def format_size(size_bytes: int) -> str:
    """Format byte counts into human-readable units."""
    value = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024.0 or unit == "TB":
            if unit == "B":
                return f"{int(value)} B"
            return f"{value:.1f} {unit}"
        value /= 1024.0
    return f"{size_bytes} B"


def format_mtime(timestamp: float) -> str:
    """Format a modification timestamp as YYYY-MM-DD HH:MM."""
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")


ICON_CACHE_VERSION = "2026"


def get_icon_url(name: str, is_dir: bool = False) -> str:
    """Return the static icon URL for a file or directory."""
    if is_dir:
        return f"{STATIC_PREFIX}folder.svg?v={ICON_CACHE_VERSION}"
    ext = os.path.splitext(name)[1].lower()
    icon_name = FILE_ICON_BY_EXTENSION.get(ext, "document.svg")
    return f"{STATIC_PREFIX}{icon_name}?v={ICON_CACHE_VERSION}"


def parse_size_spec(spec: str) -> int:
    """Parse human-readable size strings like '500MB', '2GB', or '0' into bytes."""
    raw = spec.strip().upper()
    if raw == "0":
        return 0

    units = (
        ("TB", 1024 ** 4),
        ("GB", 1024 ** 3),
        ("MB", 1024 ** 2),
        ("KB", 1024),
        ("B", 1),
    )
    for suffix, multiplier in units:
        if raw.endswith(suffix):
            number = raw[: -len(suffix)].strip()
            return int(float(number) * multiplier)
    return int(raw)
