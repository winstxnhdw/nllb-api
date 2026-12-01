from asyncio import AbstractEventLoop, create_subprocess_exec, sleep
from collections.abc import AsyncIterator, Callable
from contextlib import suppress
from os import environ
from socket import create_connection
from sys import executable
from typing import Literal

from litestar import Litestar
from litestar.testing import AsyncTestClient
from nllb import AsyncTranslatorClient, TranslatorClient
from pytest import fixture
from uvloop import new_event_loop

from server.app import app
from server.config import Config


def client_factory(config: Config, *, no_lifespans: bool) -> AsyncTestClient[Litestar]:
    litestar = app(config)

    if no_lifespans:
        litestar._lifespan_managers.clear()

    return AsyncTestClient(app=litestar, backend_options={"loop_factory": new_event_loop})


@fixture(scope="session")
def auth_token() -> str:
    return "test_token"


@fixture(scope="session", autouse=True)
def anyio_backend() -> tuple[Literal["asyncio", "trio"], dict[str, Callable[[], AbstractEventLoop]]]:
    return "asyncio", {"loop_factory": new_event_loop}


@fixture
async def client(auth_token: str) -> AsyncIterator[AsyncTestClient[Litestar]]:
    config = Config(auth_token=auth_token)

    async with AsyncTestClient(app=app(config), backend_options={"loop_factory": new_event_loop}) as client:
        yield client


@fixture
async def client_factory_without_lifespans() -> Callable[[Config], AsyncTestClient[Litestar]]:
    return lambda config: client_factory(config, no_lifespans=True)


@fixture(scope="session")
async def session_client(auth_token: str) -> AsyncIterator[AsyncTestClient[Litestar]]:
    config = Config(auth_token=auth_token)

    async with AsyncTestClient(app=app(config), backend_options={"loop_factory": new_event_loop}) as client:
        yield client


@fixture(scope="session")
async def app_url() -> AsyncIterator[str]:
    config = Config()
    url = f"http://localhost:{config.server_port}"
    process = await create_subprocess_exec(
        executable,
        "-c",
        "from server import main; main()",
        env=environ.copy(),
    )

    try:
        while True:
            with suppress(ConnectionRefusedError), create_connection(("localhost", config.server_port)):
                break

            await sleep(1)

        yield url

    finally:
        process.terminate()
        await process.wait()


@fixture(scope="session")
def subprocess_client(app_url: str) -> TranslatorClient:
    return TranslatorClient(base_url=app_url)


@fixture(scope="session")
def subprocess_async_client(app_url: str) -> AsyncTranslatorClient:
    return AsyncTranslatorClient(base_url=app_url)


@fixture
def subprocess_client_with_auth(app_url: str, auth_token: str) -> TranslatorClient:
    return TranslatorClient(base_url=app_url, auth_token=auth_token)


@fixture
def subprocess_async_client_with_auth(app_url: str, auth_token: str) -> AsyncTranslatorClient:
    return AsyncTranslatorClient(base_url=app_url, auth_token=auth_token)
