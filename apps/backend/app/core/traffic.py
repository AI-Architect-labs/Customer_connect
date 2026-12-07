"""Bound request sizes and anonymous writes before multipart parsing or password hashing."""

from collections import OrderedDict, deque
from time import monotonic

from starlette.responses import JSONResponse


class SlidingWindow:
    def __init__(self, limit: int, seconds: int, capacity: int = 4096):
        self.limit = limit
        self.seconds = seconds
        self.capacity = capacity
        self.clients = OrderedDict()

    def allow(self, key: str, now: float) -> bool:
        deadline = now - self.seconds
        while self.clients and next(iter(self.clients.values()))[-1] <= deadline:
            self.clients.popitem(last=False)
        if key not in self.clients and len(self.clients) >= self.capacity:
            return False
        times = self.clients.setdefault(key, deque())
        while times and times[0] <= deadline:
            times.popleft()
        if len(times) >= self.limit:
            return False
        times.append(now)
        self.clients.move_to_end(key)
        return True


class TrafficLimits:
    """Single event-loop worker. Reverse proxy enforces the same upload ceiling."""

    def __init__(self, app, api_prefix):
        self.app = app
        self.windows = {
            api_prefix + path: SlidingWindow(count, seconds)
            for path, count, seconds in [
                ("/auth/login", 20, 300),
                ("/auth/register/vendor", 12, 3600),
                ("/orders", 60, 60),
            ]
        }

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] not in {"POST", "PATCH", "PUT"}:
            return await self.app(scope, receive, send)
        path = scope["path"].rstrip("/")
        window = self.windows.get(path)
        if window and not window.allow(
            (scope.get("client") or ("local",))[0], monotonic()
        ):
            return await JSONResponse(
                {"detail": "Too many requests. Please try again later."},
                status_code=429,
                headers={"Retry-After": str(window.seconds)},
            )(scope, receive, send)
        limit = 6 * 1024 * 1024 if path.endswith("/image") else 64 * 1024
        declared = dict(scope["headers"]).get(b"content-length", b"0")
        if not declared.isdigit() or int(declared) > limit:
            return await JSONResponse(
                {"detail": "Request body too large"}, status_code=413
            )(scope, receive, send)
        # Buffer only to the per-route cap, including requests without Content-Length.
        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            if len(body) + len(chunk) > limit:
                return await JSONResponse(
                    {"detail": "Request body too large"}, status_code=413
                )(scope, receive, send)
            body.extend(chunk)
            if not message.get("more_body"):
                break
        delivered = False

        async def replay():
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        return await self.app(scope, replay, send)
