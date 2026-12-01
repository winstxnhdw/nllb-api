from asyncio import TaskGroup, sleep
from types import TracebackType

from litestar import Litestar
from litestar.stores.memory import MemoryStore


class CacheEvictionJob:
    """
    Summary
    -------
    periodically remove expired response cache entries
    """

    def __init__(self, app: Litestar) -> None:
        self.app = app
        self.tasks = TaskGroup()

    async def evict(self, store: MemoryStore) -> None:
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

        if isinstance(store := self.app.response_cache_config.get_store_from_app(self.app), MemoryStore):
            self.tasks.create_task(self.evict(store))

    async def __aexit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.tasks.cancel()
        await self.tasks.__aexit__(exception_type, exception, traceback)
