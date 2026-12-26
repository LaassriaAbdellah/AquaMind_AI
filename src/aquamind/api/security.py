"""V09-04: basic protections for a local API. Not a substitute for a real gateway."""

from collections import deque
import os
import secrets
import time

from fastapi import Request
from fastapi.responses import JSONResponse

ALLOWED_HOSTS = ["127.0.0.1", "localhost", "testserver"]
MAX_BODY_BYTES = 64 * 1024
KEY_VARIABLE = "AQUAMIND_API_KEY"
RATE_VARIABLE = "AQUAMIND_API_RATE"
DEFAULT_RATE = 300  # requests per minute and per client address


class RateLimiter:
    """Sliding one-minute window, in memory: it resets when the process restarts."""

    def __init__(self, window=60.0, clock=time.monotonic):
        self.window, self.clock, self.calls = window, clock, {}

    def allow(self, client, limit):
        now = self.clock()
        recent = self.calls.setdefault(client, deque())
        while recent and now - recent[0] >= self.window:
            recent.popleft()
        if len(recent) >= limit:
            return False
        recent.append(now)
        return True

    def reset(self):
        self.calls.clear()


limiter = RateLimiter()


def refusal(request: Request):
    """A response when the request must be refused, otherwise None."""
    if not request.url.path.startswith("/api/"):
        return None
    limit = int(os.environ.get(RATE_VARIABLE, DEFAULT_RATE))
    client = request.client.host if request.client else "unknown"
    if not limiter.allow(client, limit):
        return JSONResponse({"detail": "too many requests"}, 429, {"Retry-After": "60"})
    if key := os.environ.get(KEY_VARIABLE):
        given = request.headers.get("x-api-key", "")
        if not secrets.compare_digest(given.encode(), key.encode()):
            return JSONResponse({"detail": "missing or wrong API key"}, 401)
    if request.method == "POST":
        length = request.headers.get("content-length", "")
        if not length.isdigit():
            return JSONResponse({"detail": "Content-Length required"}, 411)
        if int(length) > MAX_BODY_BYTES:
            return JSONResponse({"detail": "request body too large"}, 413)
    return None
