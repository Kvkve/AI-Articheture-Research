# Builds the agent that a run measures, in the way of backend/app/main.py.
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from app.agent import Agent
from app.agent_tool import AgentTool
from app.config import Settings


def make_agent(
    settings: Settings, session_directory: Path, tools: Sequence[AgentTool[Any]]
) -> Agent:
    # Only the folder of the session files differs from the product.
    return Agent(
        settings.model_copy(update={"session_directory": session_directory}), tools
    )
