"""The whole product on one address: the built page and the API.

In development, the development server of the frontend serves the page and
passes each call under /api on to the backend, with /api taken off. In the
container, the object made here does the same two things, so the page and
the API need no change.

Start it with: uvicorn --factory app.product:create_product
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from starlette.applications import Starlette
from starlette.routing import Mount
from starlette.staticfiles import StaticFiles

from app.config import get_settings
from app.main import app as api

# The same prefix as API_PREFIX in frontend/src/backend.ts and the proxy rule
# in frontend/vite.config.ts.
API_PREFIX = "/api"


@asynccontextmanager
async def lifespan(product: Starlette) -> AsyncIterator[None]:
    # Starlette does not run the start and the stop of an application that is
    # mounted inside another. So this runs them for the API: they make the
    # tables and start the runtime of the SDK, and at the end stop it.
    async with api.router.lifespan_context(api):
        yield


def create_product() -> Starlette:
    # A function and not an object made at import, so that the folder of the
    # page is read from the settings when the product is made. Tests set the
    # folder before they call it.
    settings = get_settings()
    # StaticFiles refuses a folder that does not exist, so a container with a
    # wrong folder fails at start and not at the first request.
    page = StaticFiles(directory=settings.built_page_folder, html=True)
    # A plain Starlette object, not a FastAPI one, so that it adds no pages of
    # its own, such as generated API documentation. Its only parts are these
    # two. The API comes first: every address under /api goes to it, also an
    # address it does not know, which it answers with its own 404.
    return Starlette(
        lifespan=lifespan,
        routes=[
            Mount(API_PREFIX, app=api),
            Mount("/", app=page),
        ],
    )
