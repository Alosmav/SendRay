"""Threaded HTTP server and request handler for ShareTik."""

import html as html_utils
import http.server
import json
import logging
import os
import secrets
import shutil
import socketserver
import tempfile
import urllib.parse
import zipfile

from .auth import AUTH_COOKIE_NAME, PinAuthManager
from .config import CHUNK_SIZE, IMAGE_PREVIEW_EXTENSIONS, STATIC_PREFIX, ServerConfig
from .multipart import MalformedMultipartError, PayloadTooLargeError, parse_multipart_stream
from .qrcode_gen import encode_qr
from .templates import render_about_page, render_directory_page, render_login_page, render_upload_page
from .utils import (
    format_mtime,
    format_size,
    get_icon_url,
    get_local_ips,
    resolve_safe_subpath,
    resolve_unique_path,
    sanitize_filename,
)

logger = logging.getLogger("sendray")


class ShareTikHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    """Multi-threaded HTTP server with daemon worker threads for clean shutdown."""

    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, server_address, RequestHandlerClass, config: ServerConfig):
        self.config = config
        self.auth = PinAuthManager(config.pin)
        self.boot_id = secrets.token_hex(6)
        super().__init__(server_address, RequestHandlerClass)


class ShareTikRequestHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP request handler supporting browsing, Range streaming, ZIP export, and uploads."""

    server: ShareTikHTTPServer

    def __init__(self, request, client_address, server, **kwargs):
        super().__init__(
            request,
            client_address,
            server,
            directory=server.config.directory,
            **kwargs,
        )

    def log_message(self, format: str, *args) -> None:
        logger.info("%s - %s", self.client_address[0], format % args)

    def log_error(self, format: str, *args) -> None:
        logger.error("%s - %s", self.client_address[0], format % args)

    @property
    def config(self) -> ServerConfig:
        return self.server.config

    @property
    def auth(self) -> PinAuthManager:
        return self.server.auth

    def _get_lan_urls(self) -> list[str]:
        port = self.server.server_address[1]
        ips = get_local_ips()
        urls = [f"http://{ip}:{port}" for ip in ips]
        if not urls:
            urls = [f"http://127.0.0.1:{port}"]
        return urls

    def _is_protected_path(self, real_path: str) -> bool:
        norm = os.path.normcase(os.path.realpath(real_path))
        for prot in self.config.protected_paths:
            try:
                if os.path.commonpath([prot, norm]) == prot:
                    return True
            except ValueError:
                continue

        if not self.config.show_hidden:
            rel = os.path.relpath(norm, os.path.normcase(self.config.directory))
            if rel != ".":
                for part in rel.split(os.sep):
                    if part.startswith("."):
                        return True
        return False

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, status: int, html_text: str, extra_headers: dict[str, str] | None = None) -> None:
        encoded = html_text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(encoded)

    def _redirect(self, location: str, extra_headers: dict[str, str] | None = None) -> None:
        self.send_response(302)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()

    def _require_auth_or_reject(self, *, api_mode: bool = False) -> bool:
        if self.auth.is_request_authorized(self.headers):
            return True
        if api_mode:
            self._send_json(401, {"ok": False, "error": "Authentication required."})
            return False
        next_param = urllib.parse.quote(self.path, safe="/?=&")
        self._redirect(f"/login?next={next_param}")
        return False

    def _safe_next_url(self, candidate: str | None) -> str:
        if not candidate or not candidate.startswith("/") or candidate.startswith("//"):
            return "/"
        return candidate

    def _serve_static_asset(self, req_path: str) -> None:
        asset_name = os.path.basename(urllib.parse.unquote(req_path))
        if not asset_name or asset_name in {".", ".."}:
            self.send_error(404, "Asset not found")
            return
        asset_path = resolve_safe_subpath(self.config.assets_dir, asset_name)
        if not asset_path or not os.path.isfile(asset_path):
            self.send_error(404, "Asset not found")
            return
        ctype = self.guess_type(asset_path)
        if asset_path.lower().endswith(".svg"):
            ctype = "image/svg+xml"
        with open(asset_path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "public, max-age=86400")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _serve_qr_svg(self, parsed: urllib.parse.SplitResult) -> None:
        lan_urls = self._get_lan_urls()
        qs = urllib.parse.parse_qs(parsed.query)
        requested = qs.get("url", [lan_urls[0]])[0]
        target_url = requested if requested in lan_urls else lan_urls[0]
        svg_bytes = encode_qr(target_url).to_svg().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Content-Length", str(len(svg_bytes)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(svg_bytes)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlsplit(self.path)
        req_path = parsed.path

        if req_path.startswith(STATIC_PREFIX):
            self._serve_static_asset(req_path)
            return

        if req_path == "/_sharetik/qr.svg":
            self._serve_qr_svg(parsed)
            return

        if req_path == "/login":
            if not self.auth.enabled or self.auth.is_request_authorized(self.headers):
                self._redirect("/")
                return
            qs = urllib.parse.parse_qs(parsed.query)
            next_url = self._safe_next_url(qs.get("next", ["/"])[0])
            self._send_html(
                200,
                render_login_page(
                    title=self.config.title,
                    next_url=next_url,
                    boot_id=self.server.boot_id,
                ),
            )
            return

        if req_path == "/logout":
            self._redirect(
                "/login",
                extra_headers={
                    "Set-Cookie": f"{AUTH_COOKIE_NAME}=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax"
                },
            )
            return

        if not self._require_auth_or_reject(api_mode=False):
            return

        if req_path == "/_sharetik/folders":
            self._serve_folders_list()
            return

        if req_path == "/_sharetik/tree":
            self._serve_directory_tree(parsed)
            return

        if req_path == "/about":
            page = render_about_page(
                title=self.config.title,
                read_only=self.config.read_only,
                pin_enabled=self.auth.enabled,
                lan_urls=self._get_lan_urls(),
                boot_id=self.server.boot_id,
            )
            self._send_html(200, page)
            return

        if req_path == "/upload":
            if self.config.read_only:
                self.send_error(403, "Serveur en mode lecture seule")
                return
            qs = urllib.parse.parse_qs(parsed.query)
            raw_dir = qs.get("dir", [""])[0]
            target_dir = resolve_safe_subpath(self.config.directory, raw_dir)
            if not target_dir or not os.path.isdir(target_dir) or self._is_protected_path(target_dir):
                self.send_error(404, "Dossier cible introuvable")
                return
            rel = os.path.relpath(target_dir, self.config.directory)
            if rel == ".":
                display_dir = "/ (Racine)"
                dir_param = ""
                back_href = "/"
            else:
                rel_posix = rel.replace(os.sep, "/")
                display_dir = f"/{rel_posix}"
                dir_param = urllib.parse.quote(rel_posix, safe="/")
                back_href = f"/{dir_param}/"

            max_label = (
                "Illimitée" if self.config.max_upload_bytes == 0
                else format_size(self.config.max_upload_bytes)
            )
            page = render_upload_page(
                title=self.config.title,
                target_rel_display=display_dir,
                target_dir_param=dir_param,
                back_href=back_href,
                max_upload_label=max_label,
                read_only=self.config.read_only,
                pin_enabled=self.auth.enabled,
                lan_urls=self._get_lan_urls(),
                boot_id=self.server.boot_id,
            )
            self._send_html(200, page)
            return

        self._handle_file_or_dir(parsed, send_body=True)

    def do_HEAD(self) -> None:
        parsed = urllib.parse.urlsplit(self.path)
        if parsed.path.startswith(STATIC_PREFIX):
            self._serve_static_asset(parsed.path)
            return
        if parsed.path == "/_sharetik/qr.svg":
            self._serve_qr_svg(parsed)
            return
        if parsed.path in {"/login", "/logout"}:
            self.send_response(200)
            self.end_headers()
            return
        if not self._require_auth_or_reject(api_mode=False):
            return
        self._handle_file_or_dir(parsed, send_body=False)

    def _handle_file_or_dir(self, parsed: urllib.parse.SplitResult, *, send_body: bool) -> None:
        unquoted = urllib.parse.unquote(parsed.path)
        fs_path = resolve_safe_subpath(self.config.directory, unquoted)
        if fs_path is None or self._is_protected_path(fs_path) or not os.path.exists(fs_path):
            self.send_error(404, "File or directory not found")
            return

        qs = urllib.parse.parse_qs(parsed.query)
        if os.path.isdir(fs_path):
            if qs.get("zip", ["0"])[0] == "1":
                self._serve_directory_zip(fs_path, send_body=send_body)
                return
            self._serve_directory_listing(fs_path, qs, send_body=send_body)
            return

        force_download = qs.get("download", ["0"])[0] == "1"
        self._serve_file_with_range(fs_path, force_download=force_download, send_body=send_body)

    def _serve_directory_zip(self, dir_path: str, *, send_body: bool) -> None:
        folder_name = os.path.basename(dir_path)
        if os.path.normcase(dir_path) == os.path.normcase(self.config.directory):
            folder_name = "sendray-root"
        safe_zip_name = urllib.parse.quote(f"{folder_name}.zip", safe="")

        with tempfile.SpooledTemporaryFile(max_size=16 * 1024 * 1024) as tmp:
            with zipfile.ZipFile(tmp, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
                for root, dirs, files in os.walk(dir_path):
                    dirs[:] = [
                        d for d in dirs
                        if not self._is_protected_path(os.path.join(root, d))
                        and (self.config.show_hidden or not d.startswith("."))
                    ]
                    for fname in files:
                        if not self.config.show_hidden and fname.startswith("."):
                            continue
                        full = os.path.join(root, fname)
                        if self._is_protected_path(full):
                            continue
                        arcname = os.path.relpath(full, dir_path)
                        zf.write(full, arcname=arcname)

            tmp.seek(0, os.SEEK_END)
            total_size = tmp.tell()
            tmp.seek(0)

            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Length", str(total_size))
            self.send_header(
                "Content-Disposition",
                f"attachment; filename*=UTF-8''{safe_zip_name}",
            )
            self.end_headers()
            if send_body:
                while True:
                    chunk = tmp.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    self.wfile.write(chunk)

    def _serve_file_with_range(
        self, file_path: str, *, force_download: bool, send_body: bool
    ) -> None:
        try:
            st = os.stat(file_path)
            f = open(file_path, "rb")
        except OSError:
            self.send_error(404, "File not found")
            return

        try:
            file_size = st.st_size
            ctype = self.guess_type(file_path)
            range_header = self.headers.get("Range")
            start = 0
            end = file_size - 1
            status = 200

            if range_header and file_size > 0:
                byte_range = _parse_range_header(range_header, file_size)
                if byte_range is None:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{file_size}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                start, end = byte_range
                status = 206

            content_len = 0 if file_size == 0 else (end - start + 1)
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(content_len))
            self.send_header("Last-Modified", self.date_time_string(st.st_mtime))
            if status == 206:
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
            if force_download:
                encoded_name = urllib.parse.quote(os.path.basename(file_path), safe="")
                self.send_header(
                    "Content-Disposition",
                    f"attachment; filename*=UTF-8''{encoded_name}",
                )
            self.end_headers()

            if send_body and content_len > 0:
                f.seek(start)
                remaining = content_len
                while remaining > 0:
                    chunk = f.read(min(CHUNK_SIZE, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        finally:
            f.close()

    def _serve_directory_listing(
        self, dir_path: str, qs: dict[str, list[str]], *, send_body: bool
    ) -> None:
        try:
            raw_entries = os.listdir(dir_path)
        except OSError:
            self.send_error(403, "Cannot access directory")
            return

        sort_by = qs.get("sort", ["name"])[0]
        if sort_by not in {"name", "size", "mtime"}:
            sort_by = "name"
        sort_order = qs.get("order", ["asc"])[0]
        if sort_order not in {"asc", "desc"}:
            sort_order = "asc"
        reverse = sort_order == "desc"

        entries = []
        for name in raw_entries:
            if not self.config.show_hidden and name.startswith("."):
                continue
            full_path = os.path.join(dir_path, name)
            if self._is_protected_path(full_path):
                continue
            try:
                st = os.stat(full_path)
            except OSError:
                continue
            is_dir = os.path.isdir(full_path)
            entries.append({
                "name": name,
                "full_path": full_path,
                "is_dir": is_dir,
                "size": 0 if is_dir else st.st_size,
                "mtime": st.st_mtime,
            })

        if sort_by == "name":
            entries.sort(key=lambda e: e["name"].lower(), reverse=reverse)
        elif sort_by == "size":
            entries.sort(key=lambda e: (e["size"], e["name"].lower()), reverse=reverse)
        else:
            entries.sort(key=lambda e: (e["mtime"], e["name"].lower()), reverse=reverse)
        # Keep folders grouped above files for intuitive browsing
        entries.sort(key=lambda e: not e["is_dir"])

        rel = os.path.relpath(dir_path, self.config.directory)
        if rel == ".":
            current_rel_url = ""
            breadcrumbs_html = '<a href="/">Racine</a>'
            base_url_prefix = "/"
        else:
            parts = rel.split(os.sep)
            current_rel_url = urllib.parse.quote("/".join(parts), safe="/")
            base_url_prefix = "/" + current_rel_url + "/"
            links = []
            acc = ""
            for part in parts:
                acc += "/" + part
                links.append(
                    f'<a href="{urllib.parse.quote(acc, safe="/")}/">{html_utils.escape(part)}</a>'
                )
            breadcrumbs_html = '<a href="/">Racine</a> / ' + " / ".join(links)

        dl_svg = (
            '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">'
            '<path d="M12 3v12m0 0-4-4m4 4 4-4M4 20h16"/>'
            '</svg>'
        )
        move_svg = (
            '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
            '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
            '<path d="m10 13 4 0m-2-2 2 2-2 2"/>'
            '</svg>'
        )
        delete_svg = (
            '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
            '<path d="M3 6h18M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2m2 0v14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V6"/>'
            '<path d="M10 11v6m4-6v6"/>'
            '</svg>'
        )

        if not entries:
            items_html = '<div class="empty-state">Ce dossier est vide.</div>'
        else:
            cards = []
            for entry in entries:
                name = entry["name"]
                is_dir = entry["is_dir"]
                icon_url = get_icon_url(name, is_dir=is_dir)
                safe_name = html_utils.escape(name)
                safe_name_attr = html_utils.escape(name, quote=True)
                url_name = urllib.parse.quote(name, safe="")
                item_href = f"{base_url_prefix}{url_name}/" if is_dir else f"{base_url_prefix}{url_name}"
                safe_href = html_utils.escape(item_href, quote=True)

                ext = os.path.splitext(name)[1].lower()
                if not is_dir and ext in IMAGE_PREVIEW_EXTENSIONS:
                    thumb = (
                        f'<img class="item-preview" src="{safe_href}" alt="{safe_name}" loading="lazy" '
                        f'onerror="this.onerror=null;this.src=\'{icon_url}\';this.className=\'item-icon\';">'
                    )
                else:
                    thumb = f'<img class="item-icon" src="{icon_url}" alt="" loading="lazy">'

                info_label = "Dossier" if is_dir else format_size(entry["size"])
                mtime_label = format_mtime(entry["mtime"])
                actions = []
                if is_dir:
                    dir_rel_param = urllib.parse.quote(
                        os.path.relpath(entry["full_path"], self.config.directory).replace(os.sep, "/"),
                        safe="/",
                    )
                    actions.append(
                        f'<button type="button" class="icon-btn dl-folder-btn" '
                        f'data-dir="{html_utils.escape(dir_rel_param, quote=True)}" '
                        f'data-href="{safe_href}" '
                        f'title="Télécharger ce dossier" aria-label="Télécharger ce dossier">{dl_svg}</button>'
                    )
                else:
                    actions.append(
                        f'<a href="{safe_href}?download=1" class="icon-btn" title="Télécharger ce fichier" aria-label="Télécharger">{dl_svg}</a>'
                    )
                if not self.config.read_only:
                    actions.append(
                        f'<button type="button" class="icon-btn move-one-btn" data-item="{safe_name_attr}" title="Déplacer vers un dossier" aria-label="Déplacer">{move_svg}</button>'
                    )
                    actions.append(
                        f'<button type="button" class="icon-btn icon-btn-danger delete-one-btn" data-item="{safe_name_attr}" title="Supprimer" aria-label="Supprimer">{delete_svg}</button>'
                    )
                dl_attr = f' data-dl="{safe_href}?download=1"' if not is_dir else ""
                checkbox_html = (
                    f'<input type="checkbox" class="item-check" data-item="{safe_name_attr}"{dl_attr} '
                    f'aria-label="Sélectionner {safe_name_attr}">'
                )

                cards.append(
                    f'''<div class="item-card" data-name="{html_utils.escape(name.lower(), quote=True)}">
                        {checkbox_html}
                        <a href="{safe_href}" class="item-main">
                            {thumb}
                            <div class="item-name" title="{safe_name}">{safe_name}</div>
                        </a>
                        <div class="item-meta">
                            <span title="Modifié le {mtime_label}">{info_label}</span>
                            <div class="item-actions">{"".join(actions)}</div>
                        </div>
                    </div>'''
                )
            items_html = f'<div id="items-grid" class="grid">{"".join(cards)}</div>'

        page = render_directory_page(
            title=self.config.title,
            breadcrumbs_html=breadcrumbs_html,
            items_html=items_html,
            current_rel_url=current_rel_url,
            sort_by=sort_by,
            sort_order=sort_order,
            read_only=self.config.read_only,
            pin_enabled=self.auth.enabled,
            lan_urls=self._get_lan_urls(),
            item_count=len(entries),
            boot_id=self.server.boot_id,
        )
        self._send_html(200 if send_body else 200, page)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlsplit(self.path)
        req_path = parsed.path

        if req_path == "/login":
            self._handle_login_post()
            return

        if not self._require_auth_or_reject(api_mode=True):
            return

        if req_path == "/upload":
            self._handle_upload_post(parsed)
            return

        if req_path == "/mkdir":
            self._handle_mkdir_post()
            return

        if req_path == "/move":
            self._handle_move_post()
            return

        if req_path == "/delete":
            self._handle_delete_post()
            return

        self._send_json(404, {"ok": False, "error": "Point de terminaison introuvable."})

    def _handle_login_post(self) -> None:
        client_ip = self.client_address[0]
        wait_sec = self.auth.is_rate_limited(client_ip)
        content_length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(min(content_length, 8192)).decode("utf-8", errors="replace")
        form = urllib.parse.parse_qs(body)
        next_url = self._safe_next_url(form.get("next", ["/"])[0])

        if wait_sec > 0:
            self._send_html(
                429,
                render_login_page(
                    title=self.config.title,
                    next_url=next_url,
                    error=f"Too many failed attempts. Try again in {wait_sec}s.",
                    boot_id=self.server.boot_id,
                ),
            )
            return

        pin_candidate = form.get("pin", [""])[0]
        if self.auth.verify_pin(pin_candidate):
            self.auth.clear_failures(client_ip)
            token = self.auth.create_session_token()
            self._redirect(
                next_url,
                extra_headers={
                    "Set-Cookie": f"{AUTH_COOKIE_NAME}={token}; Path=/; HttpOnly; SameSite=Lax"
                },
            )
            return

        self.auth.record_failure(client_ip)
        logger.warning("Failed PIN login attempt from %s", client_ip)
        self._send_html(
            401,
            render_login_page(
                title=self.config.title,
                next_url=next_url,
                error="Invalid PIN. Please try again.",
                boot_id=self.server.boot_id,
            ),
        )

    def _handle_upload_post(self, parsed: urllib.parse.SplitResult) -> None:
        if self.config.read_only:
            self._send_json(403, {"ok": False, "error": "Server is in read-only mode."})
            return

        qs = urllib.parse.parse_qs(parsed.query)
        raw_dir = urllib.parse.unquote(qs.get("dir", [""])[0])
        target_dir = resolve_safe_subpath(self.config.directory, raw_dir)
        if not target_dir or not os.path.isdir(target_dir) or self._is_protected_path(target_dir):
            self._send_json(400, {"ok": False, "error": "Invalid target directory."})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "-1"))
        except ValueError:
            content_length = -1

        if content_length < 0:
            self._send_json(411, {"ok": False, "error": "Valid Content-Length header is required."})
            return

        try:
            result = parse_multipart_stream(
                self.rfile,
                self.headers.get("Content-Type"),
                content_length,
                target_dir,
                max_upload_bytes=self.config.max_upload_bytes,
                allow_overwrite=self.config.allow_overwrite,
            )
        except PayloadTooLargeError as exc:
            logger.warning("Rejected oversized upload from %s: %s", self.client_address[0], exc)
            self._send_json(413, {"ok": False, "error": str(exc)})
            return
        except MalformedMultipartError as exc:
            logger.warning("Malformed upload from %s: %s", self.client_address[0], exc)
            self._send_json(400, {"ok": False, "error": str(exc)})
            return
        except Exception as exc:
            logger.exception("Unexpected error during upload from %s", self.client_address[0])
            self._send_json(500, {"ok": False, "error": f"Upload failed: {exc}"})
            return

        if not result.files:
            self._send_json(400, {"ok": False, "error": "No valid files were uploaded."})
            return

        for f in result.files:
            logger.info(
                "Uploaded %s (%s) from %s -> %s",
                f.filename,
                format_size(f.size),
                self.client_address[0],
                f.path,
            )

        self._send_json(
            200,
            {
                "ok": True,
                "uploaded": [{"filename": f.filename, "size": f.size} for f in result.files],
                "skipped": result.skipped,
            },
        )

    def _handle_mkdir_post(self) -> None:
        if self.config.read_only:
            self._send_json(403, {"ok": False, "error": "Server is in read-only mode."})
            return

        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            length = 0
        if length <= 0 or length > 16384:
            self._send_json(400, {"ok": False, "error": "Invalid request body."})
            return

        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self._send_json(400, {"ok": False, "error": "Invalid JSON body."})
            return

        raw_dir = urllib.parse.unquote(str(payload.get("dir", "")))
        parent_dir = resolve_safe_subpath(self.config.directory, raw_dir)
        if not parent_dir or not os.path.isdir(parent_dir) or self._is_protected_path(parent_dir):
            self._send_json(400, {"ok": False, "error": "Invalid parent directory."})
            return

        safe_name = sanitize_filename(str(payload.get("name", "")))
        if not safe_name:
            self._send_json(400, {"ok": False, "error": "Invalid folder name."})
            return

        new_dir = os.path.join(parent_dir, safe_name)
        if os.path.exists(new_dir):
            self._send_json(409, {"ok": False, "error": "A file or folder with that name already exists."})
            return

        try:
            os.makedirs(new_dir, exist_ok=False)
        except OSError as exc:
            self._send_json(500, {"ok": False, "error": f"Could not create folder: {exc}"})
            return

        logger.info("Created folder %s from %s", new_dir, self.client_address[0])
        self._send_json(201, {"ok": True, "name": safe_name})

    def _serve_folders_list(self) -> None:
        folders = [{"path": "", "label": "/ (Racine)"}]
        max_folders = 500
        for root, dirs, _ in os.walk(self.config.directory):
            dirs[:] = sorted(
                [
                    d for d in dirs
                    if (self.config.show_hidden or not d.startswith("."))
                    and not self._is_protected_path(os.path.join(root, d))
                ],
                key=str.lower,
            )
            for d in dirs:
                full = os.path.join(root, d)
                rel_posix = os.path.relpath(full, self.config.directory).replace(os.sep, "/")
                folders.append({"path": rel_posix, "label": f"/{rel_posix}"})
                if len(folders) >= max_folders:
                    break
            if len(folders) >= max_folders:
                break
        self._send_json(200, {"ok": True, "folders": folders})

    def _serve_directory_tree(self, parsed: urllib.parse.SplitResult) -> None:
        qs = urllib.parse.parse_qs(parsed.query)
        raw_dir = urllib.parse.unquote(qs.get("dir", [""])[0])
        target_dir = resolve_safe_subpath(self.config.directory, raw_dir)
        if not target_dir or not os.path.isdir(target_dir) or self._is_protected_path(target_dir):
            self._send_json(404, {"ok": False, "error": "Dossier introuvable."})
            return

        folder_name = os.path.basename(target_dir)
        if os.path.normcase(target_dir) == os.path.normcase(self.config.directory):
            folder_name = "SendRay"

        dirs_out: list[str] = []
        files_out: list[dict] = []
        for root, dirs, files in os.walk(target_dir):
            dirs[:] = sorted(
                [
                    d for d in dirs
                    if (self.config.show_hidden or not d.startswith("."))
                    and not self._is_protected_path(os.path.join(root, d))
                ],
                key=str.lower,
            )
            for d in dirs:
                rel_d = os.path.relpath(os.path.join(root, d), target_dir).replace(os.sep, "/")
                dirs_out.append(rel_d)
            for fname in sorted(files, key=str.lower):
                if not self.config.show_hidden and fname.startswith("."):
                    continue
                full = os.path.join(root, fname)
                if self._is_protected_path(full):
                    continue
                rel_to_folder = os.path.relpath(full, target_dir).replace(os.sep, "/")
                rel_to_root = os.path.relpath(full, self.config.directory).replace(os.sep, "/")
                url = "/" + urllib.parse.quote(rel_to_root, safe="/") + "?download=1"
                try:
                    size = os.path.getsize(full)
                except OSError:
                    size = 0
                files_out.append({"rel_path": rel_to_folder, "url": url, "size": size})

        self._send_json(
            200,
            {
                "ok": True,
                "folder_name": folder_name,
                "dirs": dirs_out,
                "files": files_out,
            },
        )

    def _read_json_body(self) -> dict | None:
        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            length = 0
        if length <= 0 or length > 65536:
            self._send_json(400, {"ok": False, "error": "Corps de requête invalide."})
            return None
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self._send_json(400, {"ok": False, "error": "JSON invalide."})
            return None
        if not isinstance(data, dict):
            self._send_json(400, {"ok": False, "error": "JSON invalide."})
            return None
        return data

    def _resolve_direct_child(self, parent_dir: str, item_name: str) -> str | None:
        if not item_name or "/" in item_name or "\\" in item_name or item_name in {".", ".."}:
            self._send_json(400, {"ok": False, "error": f"Nom d'élément invalide : {item_name}"})
            return None
        target_path = os.path.realpath(os.path.join(parent_dir, item_name))
        if (
            os.path.dirname(target_path) != parent_dir
            or self._is_protected_path(target_path)
            or not os.path.exists(target_path)
        ):
            self._send_json(404, {"ok": False, "error": f"Élément introuvable : {item_name}"})
            return None
        return target_path

    def _handle_move_post(self) -> None:
        if self.config.read_only:
            self._send_json(403, {"ok": False, "error": "Serveur en mode lecture seule."})
            return

        payload = self._read_json_body()
        if payload is None:
            return

        raw_src_dir = urllib.parse.unquote(str(payload.get("dir", "")))
        raw_dest_dir = urllib.parse.unquote(str(payload.get("destination", "")))
        src_dir = resolve_safe_subpath(self.config.directory, raw_src_dir)
        dest_dir = resolve_safe_subpath(self.config.directory, raw_dest_dir)

        if not src_dir or not os.path.isdir(src_dir) or self._is_protected_path(src_dir):
            self._send_json(400, {"ok": False, "error": "Dossier source invalide."})
            return
        if not dest_dir or not os.path.isdir(dest_dir) or self._is_protected_path(dest_dir):
            self._send_json(400, {"ok": False, "error": "Dossier de destination invalide."})
            return

        raw_items = payload.get("items", [])
        if isinstance(raw_items, str):
            raw_items = [raw_items]
        if not isinstance(raw_items, list) or not raw_items:
            self._send_json(400, {"ok": False, "error": "Aucun élément sélectionné à déplacer."})
            return

        moved = []
        for item in raw_items:
            name = str(item)
            src_path = self._resolve_direct_child(src_dir, name)
            if src_path is None:
                return

            if os.path.isdir(src_path):
                try:
                    if os.path.commonpath([src_path, dest_dir]) == src_path:
                        self._send_json(
                            400,
                            {"ok": False, "error": f"Impossible de déplacer « {name} » dans lui-même."},
                        )
                        return
                except ValueError:
                    pass

            if os.path.normcase(src_dir) == os.path.normcase(dest_dir):
                continue

            target_path = resolve_unique_path(
                dest_dir, name, allow_overwrite=self.config.allow_overwrite
            )
            shutil.move(src_path, target_path)
            moved.append({"from": name, "to": os.path.basename(target_path)})

        logger.info("Moved %d item(s) to %s from %s", len(moved), dest_dir, self.client_address[0])
        self._send_json(200, {"ok": True, "moved": moved})

    def _handle_delete_post(self) -> None:
        if self.config.read_only:
            self._send_json(403, {"ok": False, "error": "Serveur en mode lecture seule."})
            return

        payload = self._read_json_body()
        if payload is None:
            return

        raw_dir = urllib.parse.unquote(str(payload.get("dir", "")))
        src_dir = resolve_safe_subpath(self.config.directory, raw_dir)
        if not src_dir or not os.path.isdir(src_dir) or self._is_protected_path(src_dir):
            self._send_json(400, {"ok": False, "error": "Dossier invalide."})
            return

        raw_items = payload.get("items", [])
        if isinstance(raw_items, str):
            raw_items = [raw_items]
        if not isinstance(raw_items, list) or not raw_items:
            self._send_json(400, {"ok": False, "error": "Aucun élément sélectionné à supprimer."})
            return

        resolved: list[tuple[str, str]] = []
        for item in raw_items:
            name = str(item)
            target_path = self._resolve_direct_child(src_dir, name)
            if target_path is None:
                return
            resolved.append((name, target_path))

        deleted = []
        for name, target_path in resolved:
            if os.path.isdir(target_path):
                shutil.rmtree(target_path)
            else:
                os.unlink(target_path)
            deleted.append(name)
            logger.info("Deleted %s from %s", target_path, self.client_address[0])

        self._send_json(200, {"ok": True, "deleted": deleted})


def _parse_range_header(header_value: str, file_size: int) -> tuple[int, int] | None:
    """Parse an HTTP Range header ('bytes=start-end'). Returns (start, end) inclusive or None."""
    value = header_value.strip()
    if not value.startswith("bytes="):
        return None
    spec = value[6:].split(",", 1)[0].strip()
    if "-" not in spec:
        return None
    start_str, end_str = spec.split("-", 1)
    try:
        if start_str == "":
            suffix_len = int(end_str)
            if suffix_len <= 0:
                return None
            start = max(0, file_size - suffix_len)
            end = file_size - 1
        else:
            start = int(start_str)
            end = file_size - 1 if end_str == "" else min(int(end_str), file_size - 1)
    except ValueError:
        return None

    if start < 0 or start > end or start >= file_size:
        return None
    return (start, end)
