from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import login, protected
from app.agent import Agent
from app.agent_errors import add_agent_error_handlers
from app.config import get_settings
from app.database import open_connection, prepare_tables


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Runs once when the application starts. With the SQLite file, CREATE
    # TABLE IF NOT EXISTS makes the tables on the first start and leaves the
    # data alone on later starts. With SQL Server, the application only
    # checks that the tables are there, and stops with a message that names
    # the script when they are not.
    settings = get_settings()
    connection = open_connection(settings)
    try:
        prepare_tables(connection)
    finally:
        connection.close()
    # One agent object serves the whole process. Starting it starts the SDK's
    # runtime inside this process. Endpoints reach it through get_agent in
    # backend/app/dependencies.py.
    agent = Agent(settings)
    await agent.start()
    app.state.agent = agent
    try:
        yield
    finally:
        await agent.stop()


app = FastAPI(title="AI Agent Platform", lifespan=lifespan)
# An error of the agent module that an endpoint lets rise becomes an answer
# with a status code here.
add_agent_error_handlers(app)

# Open endpoints: /health and the sign-in endpoint. FastAPI also adds the
# pages of the generated API documentation, which are open too.
app.include_router(login.router)
# Every endpoint on this router needs a token.
app.include_router(protected.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
