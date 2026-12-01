from collections.abc import Callable
from contextlib import AbstractAsyncContextManager
from http import HTTPStatus
from logging import Logger, getLogger
from typing import Literal
from uuid import uuid4

from litestar import Litestar, Response, Router
from litestar._kwargs.parameter_definition import ParameterDefinition
from litestar.config.cors import CORSConfig
from litestar.datastructures import ETag
from litestar.openapi import OpenAPIConfig
from litestar.openapi.spec import Components, Contact, ExternalDocumentation, SecurityScheme, Server
from litestar.plugins import PluginProtocol
from litestar.plugins.opentelemetry import OpenTelemetryConfig, OpenTelemetryPlugin
from litestar.routes import HTTPRoute
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR
from litestar.types import Method

from server.api import health, v4
from server.config import Config
from server.features.detector import LanguageDetectorLifespan
from server.features.translator import TranslatorLifespan
from server.jobs import CacheEvictionJob
from server.middlewares import ETagValidator
from server.plugins import ConsulPlugin
from server.telemetry import TranslatorMetricsPlugin, get_log_handler, get_meter_provider, get_tracer_provider
from server.utils import FastCacheKeyBuilder


class InternalServerErrorHandler:
    """
    Summary
    -------
    Litestar exception handler for Internal Server Errors
    """

    __slots__ = ("logger",)

    def __init__(self, logger: Logger) -> None:
        self.logger = logger

    def __call__(self, _, exception: Exception) -> Response[dict[str, str]]:
        self.logger.error(exception, exc_info=exception)

        return Response(
            content={"detail": HTTPStatus(HTTP_500_INTERNAL_SERVER_ERROR).phrase},
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        )


def extract_cors_values(string: str) -> list[str]:
    """
    Summary
    -------
    split a string by commas

    Parameters
    ----------
    string (str)
        the string to split

    Returns
    -------
    strings (list[str])
        the list of strings
    """
    return list(filter(None, map(str.strip, string.split(","))))


def app(config: Config | None = None) -> Litestar:
    """
    Summary
    -------
    the Litestar application
    """
    config = config or Config.from_os()
    app_name = config.app_name
    instance_id = uuid4().hex
    app_id = f"{app_name}-{instance_id[:4]}"
    etag = ETag(value=instance_id)
    logger = getLogger(app_name)
    plugins: list[PluginProtocol] = []
    description = (
        "A performant high-throughput CPU-based API for Meta's No Language Left Behind (NLLB) using CTranslate2, "
        "hosted on Hugging Face Spaces."
    )

    openapi_config = OpenAPIConfig(
        title=app_name,
        version="4.3.0",
        description=description,
        use_handler_docstrings=True,
        servers=[Server(url=config.server_root_path)],
        contact=Contact(name="Issue tracker", url="https://github.com/winstxnhdw/nllb-api/issues"),
        external_docs=ExternalDocumentation(description="Repository", url="https://github.com/winstxnhdw/nllb-api"),
        components=Components(
            security_schemes={
                "AdminToken": SecurityScheme(
                    type="apiKey",
                    name="Authorization",
                    security_scheme_in="header",
                    description="configured admin token",
                )
            }
        ),
    )

    v4_router = Router(
        "/v4",
        tags=["v4"],
        route_handlers=[v4.language, v4.TranslatorController],
    )

    parameter_allowlist: dict[tuple[str, str], set[ParameterDefinition]] = {
        (route.path_format, method): handler.create_kwargs_model(route.path_parameters).expected_query_params
        for route in v4_router.routes
        if isinstance(route, HTTPRoute)
        for handler in route.route_handlers
        if handler.cache
        for method in handler.http_methods
    }

    allow_methods_dict: dict[Method | Literal["*"], bool] = {
        "GET": config.access_control_allow_method_get,
        "POST": config.access_control_allow_method_post,
        "PUT": config.access_control_allow_method_put,
        "DELETE": config.access_control_allow_method_delete,
        "OPTIONS": config.access_control_allow_method_options,
        "PATCH": config.access_control_allow_method_patch,
        "HEAD": config.access_control_allow_method_head,
        "TRACE": config.access_control_allow_method_trace,
    }

    cors_config = CORSConfig(
        allow_origins=extract_cors_values(config.access_control_allow_origin),
        allow_methods=[method for method, is_allowed in allow_methods_dict.items() if is_allowed],
        allow_credentials=config.access_control_allow_credentials,
        allow_headers=extract_cors_values(config.access_control_allow_headers),
        expose_headers=extract_cors_values(config.access_control_expose_headers),
        max_age=config.access_control_max_age,
    )

    lifespans: tuple[Callable[[Litestar], AbstractAsyncContextManager[None]], ...] = (
        CacheEvictionJob,
        LanguageDetectorLifespan(stub=config.stub_language_detector),
        TranslatorLifespan(
            repository=config.translator_repository,
            threads=config.translator_threads,
            stub=config.stub_translator,
            testing=config.testing,
            use_cuda=config.use_cuda,
        ),
    )

    if config.otel_exporter_otlp_endpoint is not None:
        handler = get_log_handler(otlp_service_name=app_name, otlp_service_instance_id=app_id)
        logger.addHandler(handler)
        getLogger("granian.access").addHandler(handler)

        opentelemetry_config = OpenTelemetryConfig(
            tracer_provider=get_tracer_provider(otlp_service_name=app_name, otlp_service_instance_id=app_id),
            meter_provider=get_meter_provider(otlp_service_name=app_name, otlp_service_instance_id=app_id),
        )

        plugins.append(OpenTelemetryPlugin(opentelemetry_config))
        plugins.append(TranslatorMetricsPlugin(opentelemetry_config))

    if config.consul_http_addr is not None and config.consul_service_address is not None:
        consul_plugin = ConsulPlugin(
            logger,
            app_id=app_id,
            consul_http_addr=config.consul_http_addr,
            consul_service_address=config.consul_service_address,
            consul_service_port=config.consul_service_port,
            consul_service_scheme=config.consul_service_scheme,
            server_root_path=config.server_root_path,
            consul_auth_token=config.consul_auth_token,
        )

        plugins.append(consul_plugin)

    return Litestar(
        openapi_config=openapi_config,
        cors_config=cors_config,
        etag=etag,
        lifespan=lifespans,
        middleware=[ETagValidator(etag=etag)],
        plugins=plugins,
        exception_handlers={HTTP_500_INTERNAL_SERVER_ERROR: InternalServerErrorHandler(logger)},
        route_handlers=[v4_router, health],
        response_cache_config=FastCacheKeyBuilder(logger, allowlist=parameter_allowlist),
        opt={"auth_token": config.auth_token},
    )
