from typing import override

from litestar.datastructures import ETag
from litestar.handlers import HTTPRouteHandler
from litestar.middleware import ASGIMiddleware
from litestar.status_codes import HTTP_304_NOT_MODIFIED
from litestar.types import ASGIApp, HTTPScope, Receive, Scope, Send


class ETagValidator(ASGIMiddleware):
    """
    Summary
    -------
    validate browser caches before the server cache
    """

    __slots__ = ("etag",)

    def __init__(self, *, etag: ETag) -> None:
        self.etag = etag.to_header().encode()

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
            value.strip() == b"*" or any(tag.strip().removeprefix(b"W/") == self.etag for tag in value.split(b","))
            for name, value in scope["headers"]
            if name.lower() == b"if-none-match"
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
            scope["type"] != "http"
            or scope["method"] != "GET"
            or not isinstance(handler, HTTPRouteHandler)
            or not handler.cache
        ):
            await next_app(scope, receive, send)
            return

        if self.matches(scope):
            headers = [(b"etag", self.etag), (b"cache-control", b"no-cache, private")]
            await send({"type": "http.response.start", "status": HTTP_304_NOT_MODIFIED, "headers": headers})
            await send({"type": "http.response.body", "body": b"", "more_body": False})
            return

        await next_app(scope, receive, send)
