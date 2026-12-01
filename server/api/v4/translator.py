from threading import Event
from typing import Annotated

from litestar import Controller, Response, delete, get, put
from litestar.background_tasks import BackgroundTask
from litestar.datastructures import CacheControlHeader
from litestar.exceptions import NotAuthorizedException
from litestar.openapi.datastructures import ResponseSpec
from litestar.openapi.spec.example import Example
from litestar.params import Parameter
from litestar.response.sse import ServerSentEvent
from litestar.status_codes import HTTP_200_OK, HTTP_204_NO_CONTENT, HTTP_304_NOT_MODIFIED

from server.guards import requires_secret
from server.schemas.v1 import Tokens, Translated
from server.typedefs import AppState, Language


class TranslatorController(Controller):
    """
    Summary
    -------
    the `/translator` controller handles translations of an input from a source language to a target
    """

    path = "/translator"

    @delete(
        guards=[requires_secret],
        raises=[NotAuthorizedException],
        security=[{"AdminToken": []}],
        summary="unload the translation model",
        sync_to_thread=True,
        responses={
            HTTP_204_NO_CONTENT: ResponseSpec(data_container=None, description="model unloaded"),
            HTTP_304_NOT_MODIFIED: ResponseSpec(data_container=None, description="model was already unloaded"),
        },
    )
    def unload_model(
        self,
        state: AppState,
        *,
        to_cpu: Annotated[bool, Parameter(description="whether to unload the model to CPU")] = False,
    ) -> Response[None]:
        """
        Summary
        -------
        unload the model from the current device
        """
        return Response(
            content=None,
            status_code=HTTP_204_NO_CONTENT if state.translator.unload_model(to_cpu=to_cpu) else HTTP_304_NOT_MODIFIED,
        )

    @put(
        guards=[requires_secret],
        raises=[NotAuthorizedException],
        security=[{"AdminToken": []}],
        status_code=HTTP_204_NO_CONTENT,
        summary="load the translation model",
        sync_to_thread=True,
        responses={
            HTTP_204_NO_CONTENT: ResponseSpec(data_container=None, description="model loaded"),
            HTTP_304_NOT_MODIFIED: ResponseSpec(data_container=None, description="model was already loaded"),
        },
    )
    def load_model(
        self,
        state: AppState,
        *,
        keep_cache: Annotated[bool, Parameter(description="whether to keep the model cache in RAM")] = False,
    ) -> Response[None]:
        """
        Summary
        -------
        load the model back to the initial device
        """
        return Response(
            content=None,
            status_code=HTTP_204_NO_CONTENT
            if state.translator.load_model(keep_cache=keep_cache)
            else HTTP_304_NOT_MODIFIED,
        )

    @get(
        "/tokens",
        cache=True,
        cache_control=CacheControlHeader(no_cache=True, private=True),
        response_description="number of input tokens",
        summary="count input tokens",
        sync_to_thread=True,
    )
    def tokens(
        self,
        state: AppState,
        text: Annotated[str, Parameter(min_length=1, description="source text of a single language")],
    ) -> Tokens:
        """
        Summary
        -------
        count the number of tokens in the input text
        """
        return Tokens(length=state.translator.count_tokens(text))

    @get(
        cache=True,
        cache_control=CacheControlHeader(no_cache=True, private=True),
        response_description="translated text",
        summary="translate text",
    )
    async def translator_get(
        self,
        state: AppState,
        text: Annotated[
            str,
            Parameter(
                min_length=1,
                description="source text of a single language",
                examples=[
                    Example(summary="English", description="text in English (eng_Latn)", value="Hello, world!"),
                    Example(summary="Spanish", description="text in Spanish (spa_Latn)", value="¡Hola, mundo!"),
                ],
            ),
        ],
        source: Annotated[
            Language,
            Parameter(description="FLORES-200 source language code", schema_extra={"example": "eng_Latn"}),
        ],
        target: Annotated[
            Language,
            Parameter(description="FLORES-200 target language code", schema_extra={"example": "spa_Latn"}),
        ],
    ) -> Translated:
        """
        Summary
        -------
        translate text from a source language to a target language
        """
        return Translated(result=await state.translator.translate(text, source, target, cancellation_token=Event()))

    @get(
        "/stream",
        summary="stream a translation",
        responses={
            HTTP_200_OK: ResponseSpec(
                data_container=str,
                description="translation chunks as Server-Sent Events",
                media_type="text/event-stream",
                examples=[Example(summary="translation chunks", value="data: ¡Hola\n\ndata: , mundo!\n\n")],
            )
        },
    )
    async def translator_stream(
        self,
        state: AppState,
        text: Annotated[
            str,
            Parameter(
                min_length=1,
                description="source text of a single language",
                examples=[
                    Example(summary="English", description="text in English (eng_Latn)", value="Hello, world!"),
                    Example(summary="Spanish", description="text in Spanish (spa_Latn)", value="¡Hola, mundo!"),
                ],
            ),
        ],
        source: Annotated[
            Language,
            Parameter(description="FLORES-200 source language code", schema_extra={"example": "eng_Latn"}),
        ],
        target: Annotated[
            Language,
            Parameter(description="FLORES-200 target language code", schema_extra={"example": "spa_Latn"}),
        ],
        event_type: Annotated[
            str | None, Parameter(description="the event that an event listener will listen for")
        ] = None,
    ) -> ServerSentEvent:
        """
        Summary
        -------
        the `/translator/stream` returns a Server-Sent Event stream of the translation
        """
        cancellation_token = Event()

        return ServerSentEvent(
            state.translator.translate_stream(text, source, target, cancellation_token=cancellation_token),
            event_type=event_type,
            background=BackgroundTask(cancellation_token.set),
        )
