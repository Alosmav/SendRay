"""PIN authentication, signed session cookies, and rate limiting."""

import base64
import hashlib
import hmac
from http.cookies import SimpleCookie
import secrets
import threading
import time

AUTH_COOKIE_NAME = "sendray_auth"
COOKIE_TTL_SECONDS = 12 * 3600
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_SECONDS = 30


class PinAuthManager:
    """Manages optional PIN authentication using signed cookies and API headers."""

    def __init__(self, pin: str | None) -> None:
        self.pin = pin
        self._secret = secrets.token_bytes(32)
        self._lock = threading.Lock()
        self._failures: dict[str, tuple[int, float]] = {}

    @property
    def enabled(self) -> bool:
        return bool(self.pin)

    def verify_pin(self, candidate: str | None) -> bool:
        if not self.pin:
            return True
        if not candidate:
            return False
        return hmac.compare_digest(candidate.encode("utf-8"), self.pin.encode("utf-8"))

    def is_rate_limited(self, client_ip: str) -> int:
        """Return remaining lockout seconds for client_ip, or 0 if allowed."""
        now = time.monotonic()
        with self._lock:
            entry = self._failures.get(client_ip)
            if not entry:
                return 0
            count, blocked_until = entry
            if blocked_until > now:
                return int(blocked_until - now) + 1
            if count >= MAX_FAILED_ATTEMPTS and blocked_until <= now:
                del self._failures[client_ip]
            return 0

    def record_failure(self, client_ip: str) -> None:
        now = time.monotonic()
        with self._lock:
            count, _ = self._failures.get(client_ip, (0, 0.0))
            count += 1
            blocked_until = now + LOCKOUT_SECONDS if count >= MAX_FAILED_ATTEMPTS else 0.0
            self._failures[client_ip] = (count, blocked_until)

    def clear_failures(self, client_ip: str) -> None:
        with self._lock:
            self._failures.pop(client_ip, None)

    def create_session_token(self) -> str:
        expires = int(time.time()) + COOKIE_TTL_SECONDS
        payload = f"{expires}".encode("ascii")
        sig = hmac.new(self._secret, payload, hashlib.sha256).hexdigest()
        return f"{expires}.{sig}"

    def verify_session_token(self, token: str | None) -> bool:
        if not self.enabled:
            return True
        if not token or "." not in token:
            return False
        expires_str, sig = token.split(".", 1)
        try:
            expires = int(expires_str)
        except ValueError:
            return False
        if expires < int(time.time()):
            return False
        expected = hmac.new(self._secret, expires_str.encode("ascii"), hashlib.sha256).hexdigest()
        return hmac.compare_digest(sig, expected)

    def is_request_authorized(self, headers) -> bool:
        """Check cookie, Bearer/X-ShareTik-Pin header, or HTTP Basic password."""
        if not self.enabled:
            return True

        # 1. Cookie
        cookie_header = headers.get("Cookie")
        if cookie_header:
            cookie = SimpleCookie()
            try:
                cookie.load(cookie_header)
                morsel = cookie.get(AUTH_COOKIE_NAME)
                if morsel and self.verify_session_token(morsel.value):
                    return True
            except Exception:
                pass

        # 2. Custom header or Bearer token
        header_pin = headers.get("X-SendRay-Pin") or headers.get("X-ShareTik-Pin")
        if header_pin and self.verify_pin(header_pin.strip()):
            return True

        auth_header = headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            if self.verify_pin(auth_header[7:].strip()):
                return True
        elif auth_header.startswith("Basic "):
            try:
                decoded = base64.b64decode(auth_header[6:].strip()).decode("utf-8")
                if ":" in decoded:
                    _, password = decoded.split(":", 1)
                    if self.verify_pin(password):
                        return True
            except Exception:
                pass

        return False
