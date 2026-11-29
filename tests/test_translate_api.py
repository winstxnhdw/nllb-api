from asyncio import TaskGroup
from collections.abc import Awaitable, Callable

from httpx import Response
from hypothesis import given
from hypothesis.strategies import text as hypothesis_text
from litestar import Litestar
from litestar.status_codes import (
    HTTP_200_OK,
    HTTP_204_NO_CONTENT,
    HTTP_304_NOT_MODIFIED,
    HTTP_400_BAD_REQUEST,
    HTTP_401_UNAUTHORIZED,
)
from litestar.testing import AsyncTestClient
from pytest import mark

from server.typedefs.language import Language


async def translate_get(client: AsyncTestClient[Litestar], text: str, source: str, target: str) -> Response:
    return await client.get("/v4/translator", params={"text": text, "source": source, "target": target})


async def translate_stream(client: AsyncTestClient[Litestar], text: str, source: str, target: str) -> Response:
    return await client.get("/v4/translator/stream", params={"text": text, "source": source, "target": target})


async def count_tokens(client: AsyncTestClient[Litestar], text: str) -> Response:
    return await client.get("/v4/translator/tokens", params={"text": text})


async def load_model(client: AsyncTestClient[Litestar], *, auth_token: str, keep_cache: bool) -> Response:
    return await client.put(
        "/v4/translator",
        params={"keep_cache": keep_cache},
        headers={"Authorization": auth_token},
    )


async def unload_model(client: AsyncTestClient[Litestar], *, auth_token: str, to_cpu: bool) -> Response:
    return await client.delete(
        "/v4/translator",
        params={"to_cpu": to_cpu},
        headers={"Authorization": auth_token},
    )


async def test_token_count(session_client: AsyncTestClient[Litestar]) -> None:
    response = await count_tokens(session_client, "Hello, world!")
    assert response.status_code == HTTP_200_OK
    assert response.json() == {"length": 6}


@given(text=hypothesis_text(min_size=1))
async def test_token_count_input(session_client: AsyncTestClient[Litestar], text: str) -> None:
    response = await count_tokens(session_client, text)
    assert response.status_code == HTTP_200_OK
    assert isinstance(response.json().get("length"), int)


async def test_token_count_empty_input(session_client: AsyncTestClient[Litestar]) -> None:
    response = await count_tokens(session_client, "")
    assert response.status_code == HTTP_400_BAD_REQUEST


async def test_model_loading(client: AsyncTestClient[Litestar], auth_token: str) -> None:
    response = await load_model(client, auth_token=auth_token, keep_cache=False)
    assert response.status_code == HTTP_304_NOT_MODIFIED
    response = await unload_model(client, auth_token=auth_token, to_cpu=False)
    assert response.status_code == HTTP_204_NO_CONTENT
    response = await unload_model(client, auth_token=auth_token, to_cpu=False)
    assert response.status_code == HTTP_304_NOT_MODIFIED
    response = await load_model(client, auth_token=auth_token, keep_cache=False)
    assert response.status_code == HTTP_204_NO_CONTENT
    response = await unload_model(client, auth_token=f"{auth_token}+", to_cpu=True)
    assert response.status_code == HTTP_401_UNAUTHORIZED
    response = await load_model(client, auth_token=f"{auth_token}+", keep_cache=True)
    assert response.status_code == HTTP_401_UNAUTHORIZED


@mark.parametrize(
    ("text", "source", "target", "translation"),
    [
        ("Hello, world!", "eng_Latn", "spa_Latn", ["¡Hola, mundo!"]),
        (
            "我是一名软件工程师！",  # noqa: RUF001
            "zho_Hans",
            "spa_Latn",
            {"¡Soy un ingeniero de software!", "¡Soy ingeniero de software!"},
        ),
    ],
)
async def test_translate_api(
    session_client: AsyncTestClient[Litestar],
    text: str,
    source: Language,
    target: Language,
    translation: set[str],
) -> None:
    response = await translate_get(session_client, text, source, target)
    assert response.json().get("result") in translation


@mark.parametrize(
    ("text", "source", "target"),
    [
        ("Hello, world!", "eng_Latn", "spa_Latn"),
        ("See you soon.", "eng_Latn", "jpn_Jpan"),
        ("我是一名软件工程师！", "zho_Hans", "spa_Latn"),  # noqa: RUF001
        ("مرحبا، كيف حالك؟", "arb_Arab", "eng_Latn"),
        ("Please include the emoji 🪼 in your message.", "eng_Latn", "fra_Latn"),
    ],
)
async def test_translate_stream_api(
    session_client: AsyncTestClient[Litestar],
    text: str,
    source: str,
    target: str,
) -> None:
    response = await translate_stream(session_client, text, source, target)
    chunks = (line.removeprefix("data: ") for line in response.text.splitlines() if line.startswith("data: "))
    translated = await translate_get(session_client, text, source, target)

    assert "".join(chunks) == translated.json()["result"]


async def test_translate_stream_api_headers(session_client: AsyncTestClient[Litestar]) -> None:
    response = await translate_stream(session_client, "Hello, world!", "eng_Latn", "spa_Latn")
    assert response.headers["Content-Type"] == "text/event-stream; charset=utf-8"


@mark.parametrize("translate", [translate_get, translate_stream])
@mark.parametrize(
    ("text", "source", "target"),
    [("Hello, world!", "", "spa_Latn"), ("Hello, world!", "eng_Latn", ""), ("", "eng_Latn", "spa_Latn")],
)
async def test_translate_with_empty_fields(
    session_client: AsyncTestClient[Litestar],
    translate: Callable[[AsyncTestClient[Litestar], str, str, str], Awaitable[Response]],
    text: str,
    source: Language,
    target: Language,
) -> None:
    response = await translate(session_client, text, source, target)
    assert response.status_code == HTTP_400_BAD_REQUEST


async def test_parallelism(session_client: AsyncTestClient[Litestar]) -> None:
    async with TaskGroup() as task_group:
        tasks = [
            task_group.create_task(translate_get(session_client, f"Hello, world! {index}", "eng_Latn", "spa_Latn"))
            for index in range(3)
        ]

    assert all(task.result().status_code == HTTP_200_OK for task in tasks)
