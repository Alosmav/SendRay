"""Configuration and constants for SendRay."""

from dataclasses import dataclass, field
import os

DEFAULT_PORT = 8000
DEFAULT_HOST = "0.0.0.0"
SERVER_TITLE = "SendRay"
STATIC_PREFIX = "/_sharetik/assets/"
CHUNK_SIZE = 64 * 1024  # 64 KiB
DEFAULT_MAX_UPLOAD_BYTES = 2 * 1024 * 1024 * 1024  # 2 GiB

DEFAULT_ASSETS_DIR = os.path.realpath(
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
)

IMAGE_PREVIEW_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"})
VIDEO_EXTENSIONS = frozenset({".mp4", ".mkv", ".mov", ".avi", ".webm", ".wmv", ".m4v"})
AUDIO_EXTENSIONS = frozenset({".mp3", ".wav", ".ogg", ".m4a", ".flac", ".aac"})
TEXT_PREVIEW_EXTENSIONS = frozenset({
    ".txt", ".md", ".log", ".json", ".csv", ".xml", ".yaml", ".yml",
    ".py", ".js", ".ts", ".html", ".css", ".ini", ".cfg", ".conf",
})

FILE_ICON_BY_EXTENSION = {
    ".pdf": "pdf.svg",
    ".doc": "word.svg", ".docx": "word.svg", ".docm": "word.svg", ".odt": "word.svg",
    ".ppt": "powerpoint.svg", ".pptx": "powerpoint.svg", ".pps": "powerpoint.svg", ".ppsx": "powerpoint.svg", ".odp": "powerpoint.svg",
    ".xls": "excel.svg", ".xlsx": "excel.svg", ".xlsm": "excel.svg", ".csv": "excel.svg", ".ods": "excel.svg",
    ".zip": "zip.svg", ".rar": "zip.svg", ".7z": "zip.svg", ".tar": "zip.svg", ".gz": "zip.svg", ".bz2": "zip.svg", ".xz": "zip.svg",
    ".mp4": "video.svg", ".mkv": "video.svg", ".mov": "video.svg", ".avi": "video.svg",
    ".webm": "video.svg", ".wmv": "video.svg", ".m4v": "video.svg", ".flv": "video.svg",
    ".mp3": "audio.svg", ".wav": "audio.svg", ".ogg": "audio.svg", ".m4a": "audio.svg",
    ".flac": "audio.svg", ".aac": "audio.svg", ".opus": "audio.svg",
    ".jpg": "image.svg", ".jpeg": "image.svg", ".png": "image.svg", ".gif": "image.svg",
    ".webp": "image.svg", ".bmp": "image.svg", ".svg": "image.svg", ".ico": "image.svg", ".heic": "image.svg",
    ".txt": "text.svg", ".md": "text.svg", ".rtf": "text.svg", ".log": "text.svg",
    ".json": "config.svg", ".yaml": "config.svg", ".yml": "config.svg", ".xml": "config.svg",
    ".toml": "config.svg", ".ini": "config.svg", ".cfg": "config.svg", ".conf": "config.svg", ".env": "config.svg",
    ".py": "code.svg", ".js": "code.svg", ".ts": "code.svg", ".jsx": "code.svg", ".tsx": "code.svg",
    ".html": "code.svg", ".htm": "code.svg", ".css": "code.svg", ".scss": "code.svg",
    ".java": "code.svg", ".c": "code.svg", ".cpp": "code.svg", ".h": "code.svg", ".hpp": "code.svg",
    ".cs": "code.svg", ".go": "code.svg", ".rs": "code.svg", ".php": "code.svg", ".rb": "code.svg",
    ".sh": "code.svg", ".bat": "code.svg", ".ps1": "code.svg", ".sql": "code.svg", ".vue": "code.svg",
    ".exe": "app.svg", ".msi": "app.svg", ".apk": "app.svg", ".dmg": "app.svg",
    ".deb": "app.svg", ".rpm": "app.svg", ".appimage": "app.svg",
    ".iso": "disc.svg", ".img": "disc.svg", ".bin": "disc.svg",
}


@dataclass
class ServerConfig:
    """Runtime configuration for the ShareTik HTTP server."""

    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    directory: str = "."
    read_only: bool = False
    pin: str | None = None
    max_upload_bytes: int = DEFAULT_MAX_UPLOAD_BYTES
    allow_overwrite: bool = False
    show_hidden: bool = False
    title: str = SERVER_TITLE
    assets_dir: str = DEFAULT_ASSETS_DIR
    protected_paths: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        self.directory = os.path.realpath(os.path.abspath(self.directory))
        self.assets_dir = os.path.realpath(os.path.abspath(self.assets_dir))
        self.protected_paths = tuple(
            os.path.normcase(os.path.realpath(p)) for p in self.protected_paths
        )
