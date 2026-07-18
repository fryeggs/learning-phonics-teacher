# -*- coding: utf-8 -*-
"""Small authentication security primitives with no external infrastructure."""

from collections import defaultdict, deque
from hashlib import sha256
import hmac
from threading import Lock
import time
from typing import Deque, Dict, Optional

from fastapi import Request

from .security_config import SECRET_KEY


MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 100
COMMON_PASSWORDS = {
    "123456789012",
    "admin12345678",
    "password1234",
    "qwerty123456",
    "111111111111",
}


def validate_password_strength(password: str, *, identity: str = "") -> None:
    """Apply one consistent policy to registration and every reset path."""

    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"密码至少需要 {MIN_PASSWORD_LENGTH} 个字符")
    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError(f"密码不能超过 {MAX_PASSWORD_LENGTH} 个字符")
    lowered = password.casefold()
    if lowered in COMMON_PASSWORDS or len(set(password)) < 4:
        raise ValueError("密码过于常见，请使用更长且不易猜测的密码短语")
    normalized_identity = identity.strip().casefold()
    if normalized_identity and normalized_identity in lowered:
        raise ValueError("密码不能包含完整的用户名或邮箱")


def protected_hash(value: str) -> str:
    """Hash identifiers and tokens before persistence or in-memory tracking."""

    return hmac.new(SECRET_KEY.encode("utf-8"), value.encode("utf-8"), sha256).hexdigest()


def client_ip(request: Request) -> str:
    """Read the proxy-provided client address; the backend only binds loopback."""

    real_ip = request.headers.get("x-real-ip", "").strip()
    if real_ip:
        return real_ip[:80]
    forwarded = request.headers.get("x-forwarded-for", "").split(",", 1)[0].strip()
    if forwarded:
        return forwarded[:80]
    return request.client.host[:80] if request.client else "unknown"


class SlidingWindowLimiter:
    """Thread-safe, single-worker rate limiter for this private deployment."""

    def __init__(self) -> None:
        self._events: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def _prune(self, key: str, window_seconds: int, now: float) -> Deque[float]:
        events = self._events[key]
        cutoff = now - window_seconds
        while events and events[0] <= cutoff:
            events.popleft()
        if not events:
            self._events.pop(key, None)
            events = self._events[key]
        return events

    def retry_after(self, key: str, *, limit: int, window_seconds: int) -> Optional[int]:
        now = time.monotonic()
        with self._lock:
            events = self._prune(key, window_seconds, now)
            if len(events) < limit:
                return None
            return max(1, int(window_seconds - (now - events[0])) + 1)

    def record(self, key: str, *, window_seconds: int) -> None:
        now = time.monotonic()
        with self._lock:
            events = self._prune(key, window_seconds, now)
            events.append(now)

    def consume(self, key: str, *, limit: int, window_seconds: int) -> Optional[int]:
        retry = self.retry_after(key, limit=limit, window_seconds=window_seconds)
        if retry is not None:
            return retry
        self.record(key, window_seconds=window_seconds)
        return None

    def clear(self, key: str) -> None:
        with self._lock:
            self._events.pop(key, None)

    def clear_all(self) -> None:
        """Only used by deterministic tests."""

        with self._lock:
            self._events.clear()


login_limiter = SlidingWindowLimiter()
recovery_limiter = SlidingWindowLimiter()
