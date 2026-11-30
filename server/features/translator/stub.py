from collections.abc import AsyncGenerator
from threading import Event
from typing import Self, override
from unittest.mock import create_autospec

from ctranslate2 import Translator as CTranslator

from server.features.translator.protocol import TranslatorProtocol
from server.typedefs import Language


class TranslatorStub(TranslatorProtocol):
    """
    Summary
    -------
    a stub class for the translator

    Methods
    -------
    get_translator() -> CTranslator
        get the stub CTranslate2 translator

    translate(
        text: str,
        source_language: Language,
        target_language: Language,
        *,
        cancellation_token: Event,
    ) -> str
        translate the input from the source language to the target language

    translate_stream(
        text: str,
        source_language: Language,
        target_language: Language,
        *,
        cancellation_token: Event,
    ) -> AsyncIterator[str]
        streams the translation input from the source language to the target language

    unload_model(to_cpu: bool) -> bool
        unload the model from the current device

    load_model(keep_cache: bool) -> bool
        load the model back to the initial device

    count_tokens(text: str) -> int
        count the number of tokens in the input text
    """

    def __init__(self) -> None:
        self.translator: CTranslator = create_autospec(
            CTranslator,
            instance=True,
            spec_set=True,
            num_active_batches=0,
            num_queued_batches=0,
            num_translators=0,
            model_is_loaded=False,
        )

    @override
    def __enter__(self) -> Self:
        return self

    @override
    def __exit__(self, *_) -> None:
        pass

    @override
    def get_translator(self) -> CTranslator:
        """
        Summary
        -------
        gets the stub CTranslate2 translator

        Returns
        -------
        translator (CTranslator)
            the stub CTranslate2 translator
        """
        return self.translator

    @override
    def unload_model(self, *, to_cpu: bool) -> bool:
        """
        Summary
        -------
        unload the model from the current device

        Parameters
        ----------
        to_cpu (bool)
            whether to unload the model to CPU

        Returns
        -------
        success (bool)
            whether the model unload was executed
        """
        return to_cpu

    @override
    def load_model(self, *, keep_cache: bool) -> bool:
        """
        Summary
        -------
        load the model back to the initial device

        Parameters
        ----------
        keep_cache (bool)
            whether to keep the model cache in RAM

        Returns
        -------
        success (bool)
            whether the model load was executed
        """
        return keep_cache

    @override
    def count_tokens(self, text: str) -> int:
        """
        Summary
        -------
        count the number of tokens in the input text

        Parameters
        ----------
        text (str)
            the input text

        Returns
        -------
        token_count (int)
            the number of tokens that will be sent to the translator
        """
        return len(text.split())

    @override
    async def translate(
        self,
        text: str,
        source_language: Language,
        target_language: Language,
        *,
        cancellation_token: Event,
    ) -> str:
        """
        Summary
        -------
        translate the input from the source language to the target language

        Parameters
        ----------
        text (str)
            the input to translate

        source_language (Languages)
            the source language

        target_language (Languages)
            the target language

        cancellation_token (Event)
            the event used to signal cancellation

        Returns
        -------
        translated_text (str)
            the translated text, or an empty string if cancelled
        """
        if cancellation_token.is_set():
            return ""

        return f"{text} from {source_language} to {target_language}"

    @override
    async def translate_stream(
        self,
        text: str,
        source_language: Language,
        target_language: Language,
        *,
        cancellation_token: Event,
    ) -> AsyncGenerator[str]:
        """
        Summary
        -------
        streams the translation input from the source language to the target language

        Parameters
        ----------
        text (str)
            the input to translate

        source_language (Languages)
            the source language

        target_language (Languages)
            the target language

        cancellation_token (Event)
            the event used to signal cancellation

        Returns
        -------
        translated_text (AsyncIterator[str])
            the translated text until cancellation is signalled
        """
        if cancellation_token.is_set():
            return

        yield text
        yield source_language
        yield target_language
