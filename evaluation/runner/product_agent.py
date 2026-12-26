# Builds the agent that a run measures, in the way of backend/app/main.py.
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from app.agent import Agent
from app.agent_tool import AgentTool
from app.config import Settings

# The tools that the product gives to its agent. The product writes its list
# inside the start-up of backend/app/main.py, where nothing else can read it, so
# this is a second list, and both are empty today. A tool that is added to one
# only would make a run measure another agent than the product has. One place
# for both lists is a point of task 6 of the second milestone in docs/tasks.md.
PRODUCT_TOOLS: Sequence[AgentTool[Any]] = ()


def make_agent(
    settings: Settings, session_directory: Path, tools: Sequence[AgentTool[Any]]
) -> Agent:
    # Only the folder of the session files differs from the product.
    return Agent(
        settings.model_copy(update={"session_directory": session_directory}), tools
    )
