from collections.abc import Iterable, Mapping

from litestar._kwargs.parameter_definition import ParameterDefinition
from litestar.config.response_cache import ResponseCacheConfig, default_do_cache_predicate
from litestar.connection.request import Request
from litestar.datastructures import State
from litestar.handlers import HTTPRouteHandler
from litestar.types import HTTPScope


class FastCacheKeyBuilder[T](ResponseCacheConfig):
    """
    Summary
    -------
    a response cache configuration keyed by route query parameters
    """

    __slots__ = ("allowlist",)

    def __init__(self, *, allowlist: Mapping[tuple[str, str], Iterable[ParameterDefinition]]) -> None:
        super().__init__(key_builder=self.build_key, cache_response_filter=self.should_cache_response)
        self.allowlist = allowlist

    def should_cache_response(self, scope: HTTPScope, status_code: int) -> bool:
        """
        Summary
        -------
        work around a Litestar bug that caches responses from uncached handlers

        Parameters
        ----------
        scope (HTTPScope)
            the request scope

        status_code (int)
            the response status code

        Returns
        -------
        should_cache (bool)
            whether the response should be cached
        """
        handler: HTTPRouteHandler = scope["route_handler"]  # ty: ignore[invalid-assignment]
        return bool(handler.cache) and default_do_cache_predicate(scope, status_code)

    def build_key(self, request: Request[object, object, State]) -> str:
        """
        Summary
        -------
        build a response cache key from the route's query parameters

        Parameters
        ----------
        request (Request[object, object, State])
            the request being cached

        Returns
        -------
        key (str)
            the cache key for the request
        """
        path = request.url.path
        params = request.query_params
        query_parameters = tuple(
            params.getall(parameter.field_alias, (None,))[-1]
            if not parameter.is_sequence
            else params.getall(parameter.field_alias, ())
            for parameter in self.allowlist[(request.scope.get("path_template", path), request.method)]
        )

        return repr((request.method, path, query_parameters))
