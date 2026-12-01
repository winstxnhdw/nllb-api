from typing import override

from litestar.datastructures import ETag
from litestar.enums import ScopeType
from litestar.handlers import HTTPRouteHandler
from litestar.middleware import ASGIMiddleware
from litestar.status_codes import HTTP_304_NOT_MODIFIED
from litestar.types import ASGIApp, HTTPResponseBodyEvent, HTTPResponseStartEvent, HTTPScope, Receive, Scope, Send


class ETagValidator(ASGIMiddleware):
    """
    Summary
    -------
    validate browser caches before the server cache
    """

    __slots__ = ("etags", "response_body", "response_start")

    def __init__(self, *, etag: ETag) -> None:
        etag_header = etag.to_header().encode()

        self.etags = {
            etag_header,
            b"W/" + etag_header,
        }

        self.response_start: HTTPResponseStartEvent = {
            "type": "http.response.start",
            "status": HTTP_304_NOT_MODIFIED,
            "headers": ((b"etag", etag_header), (b"cache-control", b"no-cache, private")),
        }

        self.response_body: HTTPResponseBodyEvent = {
            "type": "http.response.body",
            "body": b"",
            "more_body": False,
        }

    def matches(self, scope: HTTPScope) -> bool:
        """
        Summary
        -------
        check whether a request contains the current entity tag

        Parameters
        ----------
        scope (HTTPScope)
            the request scope

        Returns
        -------
        matches (bool)
            whether the browser cache is valid
        """
        return any(
            value == b"*" or not self.etags.isdisjoint(map(bytes.strip, value.split(b",")))
            for name, value in scope["headers"]
            if name == b"if-none-match"
        )

    @override
    async def handle(self, scope: Scope, receive: Receive, send: Send, next_app: ASGIApp) -> None:
        """
        Summary
        -------
        return not modified when the browser cache is valid

        Parameters
        ----------
        scope (Scope)
            the request scope

        receive (Receive)
            the ASGI receive callable

        send (Send)
            the ASGI send callable

        next_app (ASGIApp)
            the next ASGI application
        """
        handler = scope.get("route_handler")

        if (
            scope["type"] != ScopeType.HTTP
            or scope["method"] != "GET"
            or not isinstance(handler, HTTPRouteHandler)
            or not handler.cache
        ):
            await next_app(scope, receive, send)
            return

        if self.matches(scope):
            await send(self.response_start)
            await send(self.response_body)
            return

        await next_app(scope, receive, send)
