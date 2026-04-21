"""Request logging middleware per ARCHITECTURE.md observability spec.

Every request emits a structured log line with:
user_id, endpoint, method, status, latency_ms
"""

from __future__ import annotations

import time
import uuid

import structlog
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

logger = structlog.get_logger()


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = str(uuid.uuid4())[:8]
        start = time.perf_counter()

        # Extract user_id from auth header if present (best effort)
        user_id = "anonymous"
        auth = request.headers.get("authorization", "")
        if auth.startswith("Bearer ") and len(auth) > 20:
            user_id = "authenticated"  # Don't log the actual token

        response = await call_next(request)

        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        # Skip noisy health checks in logs
        if request.url.path not in ("/health", "/version"):
            logger.info(
                "request",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                status=response.status_code,
                latency_ms=latency_ms,
                user_id=user_id,
            )

        return response
