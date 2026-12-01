from asyncio import TaskGroup, sleep
from types import TracebackType
from typing import Never

from litestar import Litestar
from litestar.stores.memory import MemoryStore


class CacheEvictionJob:
    """
    Summary
    -------
    periodically remove expired response cache entries
    """

    __slots__ = ("store", "tasks")

    def __init__(self, app: Litestar) -> None:
        if isinstance(store := app.response_cache_config.get_store_from_app(app), MemoryStore):
            self.store = store

        self.tasks = TaskGroup()

    async def evict(self, store: MemoryStore) -> Never:
        """
        Summary
        -------
        remove expired cache entries every minute

        Parameters
        ----------
        store (MemoryStore)
            the response cache store
        """
        while True:
            await sleep(60)
            await store.delete_expired()

    async def __aenter__(self) -> None:
        await self.tasks.__aenter__()
        self.tasks.create_task(self.evict(self.store))

    async def __aexit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.tasks.cancel()
        await self.tasks.__aexit__(exception_type, exception, traceback)
