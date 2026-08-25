import time

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from .config import settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.requests: dict[str, list[float]] = {}

    async def dispatch(self, request: Request, call_next):
        if not settings.rate_limit_enabled:
            return await call_next(request)

        client_ip = self._get_client_ip(request)
        now = time.monotonic()
        window = settings.rate_limit_window_seconds

        timestamps = self.requests.get(client_ip, [])
        timestamps = [t for t in timestamps if now - t < window]

        if len(timestamps) >= settings.rate_limit_requests:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "rate limit exceeded, try again later"},
                headers={"Retry-After": str(window)},
            )

        timestamps.append(now)
        self.requests[client_ip] = timestamps
        if len(self.requests) > 10_000:
            cutoff = now - window
            self.requests = {
                ip: ts
                for ip, ts in self.requests.items()
                if ts and ts[-1] > cutoff
            }
        return await call_next(request)

    @staticmethod
    def _get_client_ip(request: Request) -> str:
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "unknown"
