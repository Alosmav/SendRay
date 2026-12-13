"""Automated unit and integration tests for ShareTik / SendRay."""

import http.client
import io
import json
import os
import tempfile
import threading
import unittest
import urllib.parse
import zipfile

from sendray.config import DEFAULT_ASSETS_DIR, FILE_ICON_BY_EXTENSION, ServerConfig
from sendray.multipart import (
    MalformedMultipartError,
    PayloadTooLargeError,
    parse_multipart_stream,
)
from sendray.qrcode_gen import _bch_format_info, _bch_version_info, encode_qr
from sendray.server import ShareTikHTTPServer, ShareTikRequestHandler
from sendray.utils import (
    parse_size_spec,
    resolve_safe_subpath,
    resolve_unique_path,
    sanitize_filename,
)


def _build_multipart_body(boundary: str, parts: list[tuple[str, str | None, bytes]]) -> bytes:
    buf = bytearray()
    b_bytes = boundary.encode("ascii")
    for field_name, filename, content in parts:
        buf.extend(b"--" + b_bytes + b"\r\n")
        if filename is None:
            buf.extend(
                f'Content-Disposition: form-data; name="{field_name}"\r\n\r\n'.encode("utf-8")
            )
        else:
            buf.extend(
                f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'
                "Content-Type: application/octet-stream\r\n\r\n"
                .encode("utf-8")
            )
        buf.extend(content)
        buf.extend(b"\r\n")
    buf.extend(b"--" + b_bytes + b"--\r\n")
    return bytes(buf)


class UtilsTests(unittest.TestCase):
    def test_sanitize_filename(self):
        self.assertEqual(sanitize_filename(r"C:\fakepath\report.pdf"), "report.pdf")
        self.assertEqual(sanitize_filename("../../etc/passwd"), "passwd")
        self.assertEqual(sanitize_filename("bad<name>:file?.txt "), "badnamefile.txt")
        self.assertEqual(sanitize_filename("CON.txt"), "_CON.txt")
        self.assertIsNone(sanitize_filename(".."))
        self.assertIsNone(sanitize_filename("... "))

    def test_resolve_safe_subpath_blocks_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            sub = os.path.join(tmp, "docs")
            os.makedirs(sub)
            self.assertEqual(resolve_safe_subpath(tmp, "docs"), os.path.realpath(sub))
            self.assertIsNone(resolve_safe_subpath(tmp, "../secret"))
            self.assertIsNone(resolve_safe_subpath(tmp, "docs/../../secret"))

    def test_resolve_unique_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = resolve_unique_path(tmp, "notes.txt")
            self.assertEqual(os.path.basename(first), "notes.txt")
            with open(first, "wb") as f:
                f.write(b"1")
            second = resolve_unique_path(tmp, "notes.txt")
            self.assertEqual(os.path.basename(second), "notes (1).txt")
            with open(second, "wb") as f:
                f.write(b"2")
            third = resolve_unique_path(tmp, "notes.txt")
            self.assertEqual(os.path.basename(third), "notes (2).txt")
            overwritten = resolve_unique_path(tmp, "notes.txt", allow_overwrite=True)
            self.assertEqual(os.path.basename(overwritten), "notes.txt")

    def test_parse_size_spec(self):
        self.assertEqual(parse_size_spec("0"), 0)
        self.assertEqual(parse_size_spec("512B"), 512)
        self.assertEqual(parse_size_spec("2KB"), 2048)
        self.assertEqual(parse_size_spec("10MB"), 10 * 1024 * 1024)
        self.assertEqual(parse_size_spec("2GB"), 2 * 1024 ** 3)


class MultipartStreamTests(unittest.TestCase):
    def test_streaming_tiny_chunks_and_quoted_boundary(self):
        boundary = "----TestBoundary123"
        payload = _build_multipart_body(
            boundary,
            [
                ("note", None, b"hello"),
                ("file", "alpha.bin", bytes(range(256)) * 4),
                ("file", "résumé.txt", "Bonjour éàü!".encode("utf-8")),
            ],
        )
        with tempfile.TemporaryDirectory() as tmp:
            # Force boundary splits across chunk boundaries using chunk_size=7
            result = parse_multipart_stream(
                io.BytesIO(payload),
                f'multipart/form-data; boundary="{boundary}"; charset=utf-8',
                len(payload),
                tmp,
                chunk_size=7,
            )
            self.assertEqual(result.fields.get("note"), "hello")
            self.assertEqual(len(result.files), 2)
            self.assertEqual(result.files[0].filename, "alpha.bin")
            self.assertEqual(result.files[0].size, 1024)
            with open(result.files[0].path, "rb") as f:
                self.assertEqual(f.read(), bytes(range(256)) * 4)
            self.assertEqual(result.files[1].filename, "résumé.txt")
            with open(result.files[1].path, "rb") as f:
                self.assertEqual(f.read(), "Bonjour éàü!".encode("utf-8"))

    def test_payload_too_large_and_aborted_leaves_no_temp_files(self):
        boundary = "----LimitBoundary"
        payload = _build_multipart_body(boundary, [("file", "big.bin", b"A" * 1000)])
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(PayloadTooLargeError):
                parse_multipart_stream(
                    io.BytesIO(payload),
                    f"multipart/form-data; boundary={boundary}",
                    len(payload),
                    tmp,
                    max_upload_bytes=100,
                )
            self.assertEqual(os.listdir(tmp), [])

            truncated = payload[:-15]
            with self.assertRaises(MalformedMultipartError):
                parse_multipart_stream(
                    io.BytesIO(truncated),
                    f"multipart/form-data; boundary={boundary}",
                    len(truncated),
                    tmp,
                )
            self.assertEqual(os.listdir(tmp), [])


class HTTPServerIntegrationTests(unittest.TestCase):
    def _start_server(self, root_dir: str, **config_kwargs):
        cfg = ServerConfig(
            host="127.0.0.1",
            port=0,
            directory=root_dir,
            assets_dir=DEFAULT_ASSETS_DIR,
            **config_kwargs,
        )
        server = ShareTikHTTPServer(("127.0.0.1", 0), ShareTikRequestHandler, cfg)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        return server, server.server_address[1]

    def test_browse_range_zip_upload_and_mkdir(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "sample.txt"), "wb") as f:
                f.write(b"0123456789ABCDEF")
            with open(os.path.join(tmp, ".secret"), "wb") as f:
                f.write(b"hidden")
            os.makedirs(os.path.join(tmp, "assets"))
            with open(os.path.join(tmp, "assets", "user.txt"), "wb") as f:
                f.write(b"user-asset")
            os.makedirs(os.path.join(tmp, "sub"))

            server, port = self._start_server(tmp)
            try:
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)

                # 1. Listing hides dotfile, includes SendRay branding, French UI, multi-select, no ZIP button
                conn.request("GET", "/")
                resp = conn.getresponse()
                body = resp.read().decode("utf-8")
                self.assertEqual(resp.status, 200)
                self.assertIn("SendRay", body)
                self.assertIn('id="sendray-splash"', body)
                self.assertIn('class="splash-char"', body)
                self.assertIn(f"sendray_splash_{server.boot_id}", body)
                self.assertIn("cursor: pointer;", body)
                self.assertIn("--radius-lg:", body)
                self.assertIn("#0067c0", body)
                self.assertIn("sample.txt", body)
                self.assertIn("assets", body)
                self.assertNotIn(".secret", body)
                self.assertIn("Téléverser", body)
                self.assertNotIn("Code QR &amp; URL", body)
                self.assertLess(body.index("<span>Accueil</span>"), body.index("<span>QR</span>"))
                self.assertLess(body.index("<span>QR</span>"), body.index("<span>Téléverser</span>"))
                self.assertIn("Tout sélectionner", body)
                self.assertIn("dl-folder-btn", body)
                self.assertIn('href="/about"', body)
                self.assertIn("delete-one-btn", body)
                self.assertIn("btn-delete-selected", body)
                self.assertIn("Imprimer", body)
                self.assertNotIn("Download .zip", body)
                self.assertNotIn('href="/?zip=1"', body)

                # 2. User's own assets/ directory isn't shadowed by static prefix
                conn.request("GET", "/assets/user.txt")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.read(), b"user-asset")

                # 3. Built-in SVG icon served from /_sharetik/assets/ and QR endpoint
                conn.request("GET", "/_sharetik/assets/folder.svg")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                self.assertIn("image/svg+xml", resp.getheader("Content-Type", ""))
                resp.read()

                conn.request("GET", "/_sharetik/qr.svg")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                self.assertIn("image/svg+xml", resp.getheader("Content-Type", ""))
                qr_svg = resp.read().decode("utf-8")
                self.assertIn("<svg", qr_svg)
                self.assertIn("<rect", qr_svg)

                # 4. Range requests (206 & 416)
                conn.request("GET", "/sample.txt", headers={"Range": "bytes=2-5"})
                resp = conn.getresponse()
                self.assertEqual(resp.status, 206)
                self.assertEqual(resp.getheader("Content-Range"), "bytes 2-5/16")
                self.assertEqual(resp.read(), b"2345")

                conn.request("GET", "/sample.txt", headers={"Range": "bytes=100-200"})
                resp = conn.getresponse()
                self.assertEqual(resp.status, 416)
                resp.read()

                # 5. Force download header
                conn.request("GET", "/sample.txt?download=1")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                self.assertIn("attachment;", resp.getheader("Content-Disposition", ""))
                resp.read()

                # 6. Directory ZIP download excludes dotfiles
                conn.request("GET", "/?zip=1")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                zip_bytes = resp.read()
                with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
                    names = zf.namelist()
                    self.assertIn("sample.txt", names)
                    self.assertNotIn(".secret", names)

                # 7. Upload page renders animated success/error banners & auto-redirect; upload into subfolder + collision rename
                conn.request("GET", "/upload?dir=sub")
                resp = conn.getresponse()
                upload_html = resp.read().decode("utf-8")
                self.assertEqual(resp.status, 200)
                self.assertIn("result-icon-ok", upload_html)
                self.assertIn("result-icon-err", upload_html)
                self.assertIn("window.location.href = '/'", upload_html)

                boundary = "----SubUpload"
                mp = _build_multipart_body(boundary, [("file", "doc.txt", b"first")])
                conn.request(
                    "POST",
                    "/upload?dir=sub",
                    body=mp,
                    headers={
                        "Content-Type": f"multipart/form-data; boundary={boundary}",
                        "Content-Length": str(len(mp)),
                    },
                )
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                data = json.loads(resp.read().decode("utf-8"))
                self.assertTrue(data["ok"])
                self.assertEqual(data["uploaded"][0]["filename"], "doc.txt")

                mp2 = _build_multipart_body(boundary, [("file", "doc.txt", b"second")])
                conn.request(
                    "POST",
                    "/upload?dir=sub",
                    body=mp2,
                    headers={
                        "Content-Type": f"multipart/form-data; boundary={boundary}",
                        "Content-Length": str(len(mp2)),
                    },
                )
                resp = conn.getresponse()
                data2 = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(data2["uploaded"][0]["filename"], "doc (1).txt")
                self.assertTrue(os.path.isfile(os.path.join(tmp, "sub", "doc (1).txt")))

                # 8. Create folder
                mkdir_body = json.dumps({"dir": "sub", "name": "photos"}).encode("utf-8")
                conn.request(
                    "POST",
                    "/mkdir",
                    body=mkdir_body,
                    headers={
                        "Content-Type": "application/json",
                        "Content-Length": str(len(mkdir_body)),
                    },
                )
                resp = conn.getresponse()
                self.assertEqual(resp.status, 201)
                resp.read()
                self.assertTrue(os.path.isdir(os.path.join(tmp, "sub", "photos")))

                # 9. Folder list endpoint and move file into created folder
                conn.request("GET", "/_sharetik/folders")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                folders_data = json.loads(resp.read().decode("utf-8"))
                folder_paths = [f["path"] for f in folders_data["folders"]]
                self.assertIn("sub/photos", folder_paths)

                move_body = json.dumps({
                    "dir": "sub",
                    "items": ["doc.txt"],
                    "destination": "sub/photos",
                }).encode("utf-8")
                conn.request(
                    "POST",
                    "/move",
                    body=move_body,
                    headers={
                        "Content-Type": "application/json",
                        "Content-Length": str(len(move_body)),
                    },
                )
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                move_data = json.loads(resp.read().decode("utf-8"))
                self.assertTrue(move_data["ok"])
                self.assertFalse(os.path.exists(os.path.join(tmp, "sub", "doc.txt")))
                self.assertTrue(os.path.isfile(os.path.join(tmp, "sub", "photos", "doc.txt")))

                # Cannot move a folder into itself
                bad_move = json.dumps({
                    "dir": "",
                    "items": ["sub"],
                    "destination": "sub/photos",
                }).encode("utf-8")
                conn.request(
                    "POST",
                    "/move",
                    body=bad_move,
                    headers={
                        "Content-Type": "application/json",
                        "Content-Length": str(len(bad_move)),
                    },
                )
                resp = conn.getresponse()
                self.assertEqual(resp.status, 400)
                resp.read()

                # 9b. Folder tree endpoint for directory-picker download
                conn.request("GET", "/_sharetik/tree?dir=sub")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                tree_data = json.loads(resp.read().decode("utf-8"))
                self.assertTrue(tree_data["ok"])
                self.assertEqual(tree_data["folder_name"], "sub")
                self.assertIn("photos", tree_data["dirs"])
                self.assertIn("photos/doc.txt", [f["rel_path"] for f in tree_data["files"]])

                # Download the moved file from its new folder
                conn.request("GET", "/sub/photos/doc.txt?download=1")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.read(), b"first")

                # 10. Delete a file and a folder, and reject traversal
                del_file = json.dumps({"dir": "sub/photos", "items": ["doc.txt"]}).encode("utf-8")
                conn.request(
                    "POST",
                    "/delete",
                    body=del_file,
                    headers={
                        "Content-Type": "application/json",
                        "Content-Length": str(len(del_file)),
                    },
                )
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                self.assertTrue(json.loads(resp.read().decode("utf-8"))["ok"])
                self.assertFalse(os.path.exists(os.path.join(tmp, "sub", "photos", "doc.txt")))

                del_dir = json.dumps({"dir": "sub", "items": ["photos"]}).encode("utf-8")
                conn.request(
                    "POST",
                    "/delete",
                    body=del_dir,
                    headers={
                        "Content-Type": "application/json",
                        "Content-Length": str(len(del_dir)),
                    },
                )
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                resp.read()
                self.assertFalse(os.path.exists(os.path.join(tmp, "sub", "photos")))

                bad_del = json.dumps({"dir": "", "items": ["../secret"]}).encode("utf-8")
                conn.request(
                    "POST",
                    "/delete",
                    body=bad_del,
                    headers={
                        "Content-Type": "application/json",
                        "Content-Length": str(len(bad_del)),
                    },
                )
                resp = conn.getresponse()
                self.assertEqual(resp.status, 400)
                resp.read()

                # 11. About page content and back link
                conn.request("GET", "/about")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                about_html = resp.read().decode("utf-8")
                self.assertIn("Techno Space", about_html)
                self.assertIn("Université Joseph Kasa-Vubu", about_html)
                self.assertIn("Raymond MATIDUKA", about_html)
                self.assertIn("https://wa.me/243896706412", about_html)
                self.assertIn("0896706412", about_html)
                self.assertIn("Retour", about_html)

                conn.close()
            finally:
                server.shutdown()
                server.server_close()

    def test_read_only_and_pin_auth(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "hello.txt"), "wb") as f:
                f.write(b"hi")

            server, port = self._start_server(tmp, read_only=True, pin="4321")
            try:
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)

                # Unauthenticated GET redirects to /login
                conn.request("GET", "/")
                resp = conn.getresponse()
                self.assertEqual(resp.status, 302)
                self.assertIn("/login", resp.getheader("Location", ""))
                resp.read()

                # Login with wrong PIN fails
                bad_form = urllib.parse.urlencode({"pin": "0000", "next": "/"}).encode("utf-8")
                conn.request(
                    "POST",
                    "/login",
                    body=bad_form,
                    headers={
                        "Content-Type": "application/x-www-form-urlencoded",
                        "Content-Length": str(len(bad_form)),
                    },
                )
                resp = conn.getresponse()
                self.assertEqual(resp.status, 401)
                resp.read()

                # Login with valid PIN sets cookie
                good_form = urllib.parse.urlencode({"pin": "4321", "next": "/"}).encode("utf-8")
                conn.request(
                    "POST",
                    "/login",
                    body=good_form,
                    headers={
                        "Content-Type": "application/x-www-form-urlencoded",
                        "Content-Length": str(len(good_form)),
                    },
                )
                resp = conn.getresponse()
                self.assertEqual(resp.status, 302)
                cookie = resp.getheader("Set-Cookie", "").split(";", 1)[0]
                resp.read()

                # Cookie grants access to / (including multi-file selection in read-only mode)
                conn.request("GET", "/", headers={"Cookie": cookie})
                resp = conn.getresponse()
                self.assertEqual(resp.status, 200)
                ro_body = resp.read().decode("utf-8")
                self.assertIn("hello.txt", ro_body)
                self.assertIn("Tout sélectionner", ro_body)
                self.assertIn("data-dl=", ro_body)

                # Read-only blocks /upload and /delete even when authenticated
                conn.request("GET", "/upload", headers={"Cookie": cookie})
                resp = conn.getresponse()
                self.assertEqual(resp.status, 403)
                resp.read()

                ro_del = json.dumps({"dir": "", "items": ["hello.txt"]}).encode("utf-8")
                conn.request(
                    "POST",
                    "/delete",
                    body=ro_del,
                    headers={
                        "Cookie": cookie,
                        "Content-Type": "application/json",
                        "Content-Length": str(len(ro_del)),
                    },
                )
                resp = conn.getresponse()
                self.assertEqual(resp.status, 403)
                resp.read()
                self.assertTrue(os.path.isfile(os.path.join(tmp, "hello.txt")))

                conn.close()
            finally:
                server.shutdown()
                server.server_close()


class QRCodeAndIconsTests(unittest.TestCase):
    def test_qr_code_structure_and_svg(self):
        # ISO 18004 known format/version BCH constants
        self.assertEqual(_bch_format_info(0), 0x5412)
        self.assertEqual(_bch_version_info(7), 0x07C94)

        qr = encode_qr("http://192.168.1.42:8000")
        self.assertEqual(qr.size, 17 + 4 * qr.version)
        # Top-left finder corners and center must be dark
        self.assertTrue(qr.modules[0][0])
        self.assertTrue(qr.modules[3][3])
        self.assertFalse(qr.modules[1][1])
        # Dark module at (size - 8, 8)
        self.assertTrue(qr.modules[qr.size - 8][8])

        svg = qr.to_svg()
        self.assertIn("<svg", svg)
        self.assertIn("viewBox=", svg)

        lines_ansi = qr.to_terminal_lines(ansi=True)
        lines_plain = qr.to_terminal_lines(ansi=False)
        self.assertTrue(len(lines_ansi) > 10)
        self.assertEqual(len(lines_ansi), len(lines_plain))

    def test_all_mapped_icons_exist_and_are_valid_svg(self):
        icon_files = set(FILE_ICON_BY_EXTENSION.values()) | {"folder.svg", "document.svg"}
        for fname in icon_files:
            path = os.path.join(DEFAULT_ASSETS_DIR, fname)
            self.assertTrue(os.path.isfile(path), f"Missing icon: {fname}")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            self.assertIn("<svg", content)
            self.assertIn("</svg>", content)


if __name__ == "__main__":
    unittest.main()
