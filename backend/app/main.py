from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import login, protected
from app.agent import Agent
from app.agent_errors import add_agent_error_handlers
from app.config import get_settings
from app.database import open_connection, prepare_tables
from app.document_index import check_index
from app.knowledge_tools import product_tools


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Runs once when the application starts. The index of the documents is
    # checked first, and the tools are made, so that a start that must fail has
    # changed nothing.
    settings = get_settings()
    if settings.document_index_file is not None:
        check_index(settings.document_index_file)
    tools = product_tools(settings)
    # With the SQLite file, CREATE TABLE IF NOT EXISTS makes the tables on the
    # first start and leaves the data alone on later starts. With SQL Server,
    # the application only checks that the tables are there, and stops with a
    # message that names the script when they are not.
    connection = open_connection(settings)
    try:
        prepare_tables(connection)
    finally:
        connection.close()
    # One agent object serves the whole process. Starting it starts the SDK's
    # runtime inside this process. Endpoints reach it through get_agent in
    # backend/app/dependencies.py.
    agent = Agent(settings, tools)
    await agent.start()
    app.state.agent = agent
    try:
        yield
    finally:
        await agent.stop()


# The title that the generated API documentation shows.
API_TITLE = "AI Agent Platform"


def health() -> dict[str, str]:
    return {"status": "ok"}


def create_api(*, with_documentation: bool) -> FastAPI:
    # Two copies of the same API. The one at import, below, runs alone in
    # development and keeps the pages of the generated API documentation.
    # backend/app/product.py makes the other, without them, for the
    # container: those pages are open with no sign-in, and they load their
    # scripts from another address, which the policy of the product forbids.
    # The three None values follow the guide "Conditional OpenAPI" of
    # FastAPI. See docs/sources.md.
    if with_documentation:
        api = FastAPI(title=API_TITLE, lifespan=lifespan)
    else:
        api = FastAPI(
            title=API_TITLE,
            lifespan=lifespan,
            openapi_url=None,
            docs_url=None,
            redoc_url=None,
        )
    # An error of the agent module that an endpoint lets rise becomes an
    # answer with a status code here.
    add_agent_error_handlers(api)

    # Open endpoints: /health and the sign-in endpoint. With the
    # documentation, FastAPI also adds its pages, which are open too.
    api.include_router(login.router)
    # Every endpoint on this router needs a token.
    api.include_router(protected.router)
    api.add_api_route("/health", health, methods=["GET"])
    return api


app = create_api(with_documentation=True)
