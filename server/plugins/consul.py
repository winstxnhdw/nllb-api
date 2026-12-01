from asyncio import TaskGroup, sleep
from collections.abc import AsyncGenerator
from contextlib import AbstractAsyncContextManager, AsyncExitStack, asynccontextmanager
from itertools import count
from logging import Logger
from random import uniform
from typing import override

from aiohttp import ClientError, ClientResponse, ClientSession, ClientTimeout
from litestar.config.app import AppConfig
from litestar.plugins import InitPlugin
from yarl import URL

from server.api import health


class MissingAppNameError(Exception): ...


class ConsulPlugin(InitPlugin):
    """
    Summary
    -------
    a Litestar plugin that registers the service with Consul on startup and deregisters it on shutdown

    Parameters
    ----------
    logger (Logger)
        the logger to use for logging

    app_id (str)
        the ID of the application instance

    consul_http_addr (str)
        the address of the Consul HTTP API (e.g. localhost:8500)

    consul_service_address (str)
        the address of the service to register with Consul

    consul_service_port (int)
        the port of the service to register with Consul

    consul_service_scheme (str)
        the scheme of the service to register with Consul (e.g. http or https)

    server_root_path (str)
        the root path of the server

    consul_auth_token (str?)
        an optional auth token for populating the `Authorization` header
    """

    __slots__ = ("app_id", "consul_base_url", "consul_headers", "logger", "payload", "session_parameters")

    def __init__(
        self,
        logger: Logger,
        *,
        app_id: str,
        consul_http_addr: str,
        consul_service_address: str,
        consul_service_port: int,
        consul_service_scheme: str,
        server_root_path: str,
        consul_auth_token: str | None = None,
    ) -> None:
        consul_headers: dict[str, str] = {}
        health_headers: dict[str, tuple[str, ...]] = {}
        health_endpoint = URL.build(
            scheme=consul_service_scheme,
            host=consul_service_address,
            port=consul_service_port,
            path=f"{server_root_path}{next(iter(health.paths))}",
        )

        health_check = {
            "HTTP": str(health_endpoint),
            "Interval": "1m",
            "Timeout": "10s",
            "Header": health_headers,
        }

        metrics = {
            "metrics_port": str(consul_service_port),
            "metrics_path": "/metrics",
        }

        if consul_auth_token is not None:
            consul_headers["Authorization"] = f"Bearer {consul_auth_token}"
            health_headers["Authorization"] = (consul_headers["Authorization"],)

        self.logger = logger
        self.app_id = app_id
        self.consul_base_url = URL(consul_http_addr) / "v1/agent/service/"
        self.consul_headers = consul_headers
        self.session_parameters = {"replace-existing-checks": "true"}
        self.payload = {
            "ID": self.app_id,
            "Tags": ["prometheus"],
            "Address": consul_service_address,
            "Port": consul_service_port,
            "Check": health_check,
            "Meta": metrics,
        }

    def session_factory(self) -> ClientSession:
        return ClientSession(
            base_url=self.consul_base_url,
            headers=self.consul_headers,
            timeout=ClientTimeout(total=10),
        )

    async def request(self, request: AbstractAsyncContextManager[ClientResponse]) -> bool:
        """
        Summary
        -------
        send a request and return whether it succeeded

        Parameters
        ----------
        request (AbstractAsyncContextManager[ClientResponse])
            the request to send

        Returns
        -------
        successful (bool)
            whether the request succeeded
        """
        try:
            async with request as response:
                return response.ok

        except ClientError, TimeoutError:
            return False

    async def register(self, session: ClientSession, max_delay: float) -> None:
        for attempt in count():
            if await self.request(session.put("register", json=self.payload, params=self.session_parameters)):
                return

            delay = uniform(0, min(max_delay, 2 ** min(attempt, 9)))  # noqa: S311
            self.logger.warning("Failed to register service with Consul, retrying in %.2f seconds", delay)
            await sleep(delay)

    async def deregister(self, session: ClientSession) -> None:
        async with session.put(URL("deregister") / self.app_id) as response:
            response.raise_for_status()

    async def maintain_registration(self, session: ClientSession, delay: float) -> None:
        while True:
            await sleep(delay)
            await self.request(session.get(self.app_id)) or await self.register(session, delay)

    @asynccontextmanager
    async def registration_lifespan(self, _) -> AsyncGenerator[None]:
        async with self.session_factory() as session, AsyncExitStack() as defer:
            await self.register(session, 300)
            defer.push_async_callback(self.deregister, session)
            yield

    @asynccontextmanager
    async def maintenance_lifespan(self, _) -> AsyncGenerator[None]:
        async with self.session_factory() as session, TaskGroup() as tasks:
            tasks.create_task(self.maintain_registration(session, 300))
            yield
            tasks.cancel()

    @override
    def on_app_init(self, app_config: AppConfig) -> AppConfig:
        if app_config.openapi_config is None:
            raise MissingAppNameError

        self.payload["Name"] = app_config.openapi_config.title
        app_config.lifespan.append(self.registration_lifespan)
        app_config.lifespan.append(self.maintenance_lifespan)
        return app_config
