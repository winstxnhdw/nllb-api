from collections.abc import AsyncGenerator
from contextlib import AbstractContextManager
from threading import Event
from typing import Protocol

from ctranslate2 import Translator as CTranslator

from server.typedefs import Language


class TranslatorProtocol(AbstractContextManager["TranslatorProtocol"], Protocol):
    """
    Summary
    -------
    the translator protocol

    Methods
    -------
    get_translator() -> CTranslator
        get the underlying CTranslate2 translator

    translate(text: str, source_language: Language, target_language: Language, *, cancellation_token: Event) -> str
        translate the input from the source language to the target language

    translate_stream(
        text: str, source_language: Language, target_language: Language, *, cancellation_token: Event
    ) -> AsyncIterator[str]
        streams the translation input from the source language to the target language

    unload_model(to_cpu: bool) -> bool
        unload the model from the current device

    load_model(keep_cache: bool) -> bool
        load the model back to the initial device

    count_tokens(text: str) -> int
        count the number of tokens in the input text
    """

    def get_translator(self) -> CTranslator:
        """
        Summary
        -------
        gets the underlying CTranslate2 translator

        Returns
        -------
        translator (CTranslator)
            the underlying CTranslate2 translator
        """
        ...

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
        ...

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
        ...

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
        ...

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
            the translated text
        """
        ...

    def translate_stream(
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
            the translated text
        """
        ...
