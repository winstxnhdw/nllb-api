from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from litestar import Litestar

from server.features.detector.ensemble import get_language_detector


class LanguageDetectorLifespan:
    """
    Summary
    -------
    the language detector lifespan factory
    """

    __slots__ = ("stub",)

    def __init__(self, *, stub: bool) -> None:
        self.stub = stub

    @asynccontextmanager
    async def __call__(self, app: Litestar) -> AsyncGenerator[None]:
        app.state.language_detector = get_language_detector(stub=self.stub)

        try:
            yield

        finally:
            del app.state.language_detector
