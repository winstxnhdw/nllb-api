from asyncio import Queue, Semaphore, get_running_loop
from collections.abc import AsyncGenerator, AsyncIterator
from pathlib import Path
from threading import Event
from typing import Self

from ctranslate2 import GenerationStepResult
from ctranslate2 import Translator as CTranslator
from tokenizers import Tokenizer
from tokenizers.decoders import DecodeStream

from server.features.translator.protocol import TranslatorProtocol
from server.features.translator.stub import TranslatorStub
from server.typedefs import Language
from server.utils import huggingface_download


class TranslatorCallback:
    """
    Summary
    -------
    a callback that queues translation steps on the event loop and checks for cancellation

    Parameters
    ----------
    queue (Queue[GenerationStepResult])
        the queue to receive translation steps

    event (Event)
        the event used to signal cancellation
    """

    __slots__ = ("event", "loop", "queue")

    def __init__(self, *, queue: Queue[int | None], event: Event) -> None:
        self.event = event
        self.queue = queue
        self.loop = get_running_loop()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_) -> None:
        self.event.set()

    def __call__(self, step: GenerationStepResult) -> bool:
        """
        Summary
        -------
        queue the translation step on the event loop unless translation has been cancelled

        Parameters
        ----------
        step (GenerationStepResult)
            the current translation step

        Returns
        -------
        should_stop (bool)
            whether translation should stop due to cancellation
        """
        if self.event.is_set():
            self.loop.call_soon_threadsafe(self.queue.put_nowait, None)
            return True

        self.loop.call_soon_threadsafe(self.queue.put_nowait, None if step.is_last else step.token_id)
        return False


class Translator(TranslatorProtocol):
    """
    Summary
    -------
    a class for the NLLB translator

    Methods
    -------
    get_translator() -> CTranslator
        get the underlying CTranslate2 translator

    translate_generator(
        text: str,
        source_language: Language,
        target_language: Language,
        *,
        cancellation_token: Event,
    ) -> AsyncGenerator[int]
        translate the input from the source language to the target language tokens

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

    __slots__ = ("semaphore", "tokeniser", "translator", "use_cuda")

    def __init__(self, translator: CTranslator, tokeniser: Tokenizer, *, use_cuda: bool) -> None:
        self.tokeniser = tokeniser
        self.translator = translator
        self.use_cuda = use_cuda
        self.semaphore = Semaphore(translator.num_translators)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_) -> None:
        del self.tokeniser
        del self.translator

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
        return self.translator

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
        if not self.translator.model_is_loaded:
            return False

        self.translator.unload_model(to_cpu=self.use_cuda and to_cpu)
        return True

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
        if self.translator.model_is_loaded:
            return False

        self.translator.load_model(keep_cache=self.use_cuda and keep_cache)
        return True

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
        return len(self.tokeniser.encode(text)) + 1

    async def translate_generator(
        self,
        text: str,
        source_language: Language,
        target_language: Language,
        *,
        cancellation_token: Event,
    ) -> AsyncGenerator[int]:
        """
        Summary
        -------
        translate the input from the source language to the target language tokens

        Parameters
        ----------
        text (str)
            the input to translate

        source_language (Languages)
            the source language

        target_language (Languages)
            the target languages

        cancellation_token (Event)
            the event used to signal cancellation

        Returns
        -------
        token_indices (AsyncGenerator[int]) : the translated tokens indices
        """
        queue: Queue[int | None] = Queue()
        target_prefix = (target_language,)
        source = (source_language, *self.tokeniser.encode(text).tokens)

        async with self.semaphore:
            with TranslatorCallback(queue=queue, event=cancellation_token) as callback:
                self.translator.translate_batch(
                    (source,),
                    (target_prefix,),
                    beam_size=1,
                    max_decoding_length=1024,
                    sampling_temperature=0,
                    no_repeat_ngram_size=3,
                    suppress_sequences=(target_prefix,),
                    callback=callback,
                    asynchronous=True,
                )

                while (result := await queue.get()) is not None:
                    yield result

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
        generator = self.translate_generator(
            text,
            source_language,
            target_language,
            cancellation_token=cancellation_token,
        )

        return self.tokeniser.decode([token async for token in generator])

    async def translate_stream(
        self,
        text: str,
        source_language: Language,
        target_language: Language,
        *,
        cancellation_token: Event,
    ) -> AsyncIterator[str]:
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
        decoder = DecodeStream(skip_special_tokens=True)
        generator = self.translate_generator(
            text,
            source_language,
            target_language,
            cancellation_token=cancellation_token,
        )

        return (chunk async for token in generator if (chunk := decoder.step(self.tokeniser, token)) is not None)


def get_translator(
    repository: str,
    *,
    translator_threads: int,
    stub: bool,
    testing: bool,
    use_cuda: bool,
) -> TranslatorProtocol:
    """
    Summary
    -------
    get the translator object

    Parameters
    ----------
    repository (str)
        the repository to download the model from

    translator_threads (int)
        the number of threads to use for the translator

    stub (bool)
        whether to return a stub translator for testing

    testing (bool)
        whether the application is running in integration testing mode

    use_cuda (bool)
        whether to use CUDA for inference

    Returns
    -------
    translator (TranslatorProtocol)
        the translator
    """
    if stub:
        return TranslatorStub()

    model_path = huggingface_download(repository)
    tokeniser = Tokenizer.from_file(str(Path(model_path) / "tokenizer.json"))
    translator = CTranslator(
        model_path,
        "cuda" if use_cuda else "cpu",
        compute_type="default" if testing else "auto",
        inter_threads=translator_threads,
        max_queued_batches=-1,
    )

    return Translator(translator, tokeniser, use_cuda=use_cuda)
