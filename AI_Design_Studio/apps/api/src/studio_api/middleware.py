import re
import time
from uuid import uuid4

import structlog
from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send
from studio_observability import get_logger
from studio_schemas import Problem

log = get_logger(__name__)
MAX_BODY_BYTES = 64 * 1024
_REQUEST_ID = re.compile(r"[\w-]{8,64}")


class _BodyTooLargeError(Exception):
    pass


class RequestContextMiddleware:
    """Request id, access log, security headers and a hard limit on body size."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        supplied = Headers(scope=scope).get("x-request-id", "")
        request_id = supplied if _REQUEST_ID.fullmatch(supplied) else uuid4().hex
        scope.setdefault("state", {})["request_id"] = request_id
        started = time.monotonic()
        status = 500
        received = 0
        responded = too_large = False

        async def limited_receive() -> Message:
            nonlocal received, too_large
            message = await receive()
            received += len(message.get("body", b""))
            if received > MAX_BODY_BYTES:
                too_large = True
                raise _BodyTooLargeError
            return message

        async def send_with_headers(message: Message) -> None:
            nonlocal status, responded
            if too_large and not responded:
                return  # FastAPI turns the read error into its own 400. Ours is sent below.
            if message["type"] == "http.response.start":
                responded = True
                status = message["status"]
                headers = MutableHeaders(scope=message)
                headers["X-Request-ID"] = request_id
                headers["X-Content-Type-Options"] = "nosniff"
                headers["Cache-Control"] = "no-store"
            await send(message)

        with structlog.contextvars.bound_contextvars(request_id=request_id):
            try:
                try:
                    await self.app(scope, limited_receive, send_with_headers)
                except _BodyTooLargeError:
                    if responded:
                        raise
                if too_large and not responded:
                    body = Problem(
                        title="Request too large",
                        status=413,
                        code="body_too_large",
                        detail=f"The limit is {MAX_BODY_BYTES // 1024} KB",
                        request_id=request_id,
                    )
                    too_large = False
                    await JSONResponse(
                        body.model_dump(), 413, media_type="application/problem+json"
                    )(scope, receive, send_with_headers)
            finally:
                log.info(
                    "http_request",
                    method=scope["method"],
                    path=scope["path"],
                    status=status,
                    duration_ms=round((time.monotonic() - started) * 1000),
                )
