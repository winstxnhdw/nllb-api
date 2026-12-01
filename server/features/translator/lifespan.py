from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from litestar import Litestar

from server.features.translator.nllb import get_translator


class TranslatorLifespan:
    """
    Summary
    -------
    the translator lifespan factory
    """

    __slots__ = ("stub", "testing", "translator_repository", "translator_threads", "use_cuda")

    def __init__(self, *, repository: str, threads: int, stub: bool, testing: bool, use_cuda: bool) -> None:
        self.translator_repository = repository
        self.translator_threads = threads
        self.stub = stub
        self.testing = testing
        self.use_cuda = use_cuda

    @asynccontextmanager
    async def __call__(self, app: Litestar) -> AsyncGenerator[None]:
        with get_translator(
            self.translator_repository,
            translator_threads=self.translator_threads,
            testing=self.testing,
            stub=self.stub,
            use_cuda=self.use_cuda,
        ) as translator:
            app.state.translator = translator
            yield
