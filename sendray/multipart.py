"""Constant-memory streaming parser for multipart/form-data uploads."""

from dataclasses import dataclass
import email.parser
import email.policy
from email.message import Message
import os
import tempfile
from typing import BinaryIO

from .config import CHUNK_SIZE
from .utils import resolve_unique_path, sanitize_filename

MAX_HEADER_BYTES = 64 * 1024
MAX_FIELD_BYTES = 64 * 1024


class MultipartError(Exception):
    """Base exception for multipart upload errors."""


class MalformedMultipartError(MultipartError):
    """Raised when the request body or headers are invalid multipart/form-data."""


class PayloadTooLargeError(MultipartError):
    """Raised when an upload exceeds the configured size limit."""


@dataclass
class UploadedFile:
    """Metadata describing a successfully saved uploaded file."""

    filename: str
    original_filename: str
    path: str
    size: int


@dataclass
class MultipartResult:
    """Result of parsing a multipart/form-data request."""

    files: list[UploadedFile]
    fields: dict[str, str]
    skipped: list[str]


def parse_content_type_boundary(content_type: str | None) -> bytes | None:
    """Extract the multipart boundary bytes from a Content-Type header."""
    if not content_type:
        return None
    msg = Message()
    msg["Content-Type"] = content_type
    if msg.get_content_type() != "multipart/form-data":
        return None
    boundary = msg.get_param("boundary")
    if not boundary or not isinstance(boundary, str):
        return None
    boundary = boundary.strip()
    if not boundary:
        return None
    return boundary.encode("latin-1", errors="strict")


def parse_multipart_stream(
    rfile: BinaryIO,
    content_type: str | None,
    content_length: int,
    target_dir: str,
    *,
    max_upload_bytes: int = 0,
    allow_overwrite: bool = False,
    chunk_size: int = CHUNK_SIZE,
) -> MultipartResult:
    """Stream multipart/form-data from rfile directly to disk in target_dir.

    Uses temporary files in target_dir and atomically renames each completed part
    so aborted uploads never leave partial destination files behind.
    """
    boundary = parse_content_type_boundary(content_type)
    if boundary is None:
        raise MalformedMultipartError("Invalid or missing multipart boundary")

    if content_length < 0:
        raise MalformedMultipartError("Negative Content-Length")

    if max_upload_bytes > 0 and content_length > max_upload_bytes:
        raise PayloadTooLargeError(
            f"Upload size ({content_length} bytes) exceeds limit ({max_upload_bytes} bytes)"
        )

    delimiter = b"--" + boundary
    crlf_delimiter = b"\r\n" + delimiter
    remaining = content_length
    buf = b""

    def read_chunk() -> bytes:
        nonlocal remaining
        if remaining <= 0:
            return b""
        to_read = min(chunk_size, remaining)
        data = rfile.read(to_read)
        if not data:
            return b""
        remaining -= len(data)
        return data

    def ensure_bytes(min_len: int) -> bool:
        nonlocal buf
        while len(buf) < min_len:
            chunk = read_chunk()
            if not chunk:
                return False
            buf += chunk
        return True

    # 1. Locate initial boundary
    while True:
        if buf.startswith(delimiter):
            buf = buf[len(delimiter):]
            break
        idx = buf.find(crlf_delimiter)
        if idx != -1:
            buf = buf[idx + len(crlf_delimiter):]
            break
        # Keep only enough tail bytes in case crlf_delimiter spans chunks
        if len(buf) > len(crlf_delimiter):
            buf = buf[-len(crlf_delimiter):]
        chunk = read_chunk()
        if not chunk:
            raise MalformedMultipartError("Missing initial multipart boundary")
        buf += chunk

    if not ensure_bytes(2):
        raise MalformedMultipartError("Unexpected EOF after initial boundary")

    if buf.startswith(b"--"):
        return MultipartResult(files=[], fields={}, skipped=[])
    if buf.startswith(b"\r\n"):
        buf = buf[2:]
    elif buf.startswith(b"\n"):
        buf = buf[1:]
    else:
        raise MalformedMultipartError("Invalid initial boundary line ending")

    header_parser = email.parser.BytesParser(policy=email.policy.default)
    uploaded: list[UploadedFile] = []
    fields: dict[str, str] = {}
    skipped: list[str] = []
    total_written = 0

    # 2. Stream each part
    while True:
        # Read part headers until \r\n\r\n
        while True:
            hdr_end = buf.find(b"\r\n\r\n")
            if hdr_end != -1:
                break
            if len(buf) > MAX_HEADER_BYTES:
                raise MalformedMultipartError("Part headers exceed maximum allowed size")
            chunk = read_chunk()
            if not chunk:
                raise MalformedMultipartError("Unexpected EOF while reading part headers")
            buf += chunk

        header_bytes = buf[:hdr_end]
        buf = buf[hdr_end + 4:]

        part_msg = header_parser.parsebytes(header_bytes)
        field_name = part_msg.get_param("name", header="content-disposition")
        raw_filename = part_msg.get_filename()

        if raw_filename is not None:
            safe_name = sanitize_filename(raw_filename) if raw_filename else None
            if safe_name is None:
                if raw_filename:
                    skipped.append(raw_filename)
                buf = _discard_until_boundary(buf, crlf_delimiter, read_chunk)
            else:
                tmp_path: str | None = None
                tmp_file: BinaryIO | None = None
                part_size = 0
                try:
                    tmp_fd, tmp_path = tempfile.mkstemp(
                        prefix=".sendray_tmp_",
                        suffix=".part",
                        dir=target_dir,
                    )
                    tmp_file = os.fdopen(tmp_fd, "wb")

                    while True:
                        idx = buf.find(crlf_delimiter)
                        if idx != -1:
                            piece = buf[:idx]
                            if piece:
                                total_written += len(piece)
                                if max_upload_bytes > 0 and total_written > max_upload_bytes:
                                    raise PayloadTooLargeError("Upload exceeds maximum size limit")
                                tmp_file.write(piece)
                                part_size += len(piece)
                            buf = buf[idx + len(crlf_delimiter):]
                            break

                        keep = len(crlf_delimiter)
                        if len(buf) > keep:
                            flush = buf[:-keep]
                            total_written += len(flush)
                            if max_upload_bytes > 0 and total_written > max_upload_bytes:
                                raise PayloadTooLargeError("Upload exceeds maximum size limit")
                            tmp_file.write(flush)
                            part_size += len(flush)
                            buf = buf[-keep:]

                        chunk = read_chunk()
                        if not chunk:
                            raise MalformedMultipartError("Unexpected EOF in file part body")
                        buf += chunk

                    tmp_file.close()
                    tmp_file = None

                    final_path = resolve_unique_path(
                        target_dir, safe_name, allow_overwrite=allow_overwrite
                    )
                    os.replace(tmp_path, final_path)
                    tmp_path = None

                    uploaded.append(
                        UploadedFile(
                            filename=os.path.basename(final_path),
                            original_filename=raw_filename,
                            path=final_path,
                            size=part_size,
                        )
                    )
                finally:
                    if tmp_file is not None:
                        try:
                            tmp_file.close()
                        except OSError:
                            pass
                    if tmp_path is not None and os.path.exists(tmp_path):
                        try:
                            os.unlink(tmp_path)
                        except OSError:
                            pass
        else:
            # Non-file form field: collect up to MAX_FIELD_BYTES
            field_buf = bytearray()
            while True:
                idx = buf.find(crlf_delimiter)
                if idx != -1:
                    if len(field_buf) < MAX_FIELD_BYTES:
                        take = min(idx, MAX_FIELD_BYTES - len(field_buf))
                        field_buf.extend(buf[:take])
                    buf = buf[idx + len(crlf_delimiter):]
                    break

                keep = len(crlf_delimiter)
                if len(buf) > keep:
                    flush = buf[:-keep]
                    if len(field_buf) < MAX_FIELD_BYTES:
                        take = min(len(flush), MAX_FIELD_BYTES - len(field_buf))
                        field_buf.extend(flush[:take])
                    buf = buf[-keep:]

                chunk = read_chunk()
                if not chunk:
                    raise MalformedMultipartError("Unexpected EOF in form field body")
                buf += chunk

            if isinstance(field_name, str) and field_name:
                fields[field_name] = field_buf.decode("utf-8", errors="replace")

        if not ensure_bytes(2):
            raise MalformedMultipartError("Unexpected EOF after boundary")

        if buf.startswith(b"--"):
            break
        if buf.startswith(b"\r\n"):
            buf = buf[2:]
        elif buf.startswith(b"\n"):
            buf = buf[1:]
        else:
            raise MalformedMultipartError("Invalid boundary suffix")

    return MultipartResult(files=uploaded, fields=fields, skipped=skipped)


def _discard_until_boundary(buf: bytes, crlf_delimiter: bytes, read_chunk) -> bytes:
    """Advance stream buffer to right after the next crlf_delimiter."""
    while True:
        idx = buf.find(crlf_delimiter)
        if idx != -1:
            return buf[idx + len(crlf_delimiter):]
        keep = len(crlf_delimiter)
        if len(buf) > keep:
            buf = buf[-keep:]
        chunk = read_chunk()
        if not chunk:
            raise MalformedMultipartError("Unexpected EOF while skipping part")
        buf += chunk
