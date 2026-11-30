from litestar import get

from server.schemas import Health


@get("/health", response_description="The service health badge.", summary="Get the health badge", sync_to_thread=False)
def health() -> Health:
    """
    Summary
    -------
    the `/health` route will return a shields.io endpoint badge response
    """
    return Health()
