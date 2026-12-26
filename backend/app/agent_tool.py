# The type of a tool that the application gives to the agent. It is the
# project's own, so a module that holds a tool does not import the Copilot
# SDK. backend/app/agent.py turns it into a tool of the SDK.
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from pydantic import BaseModel


@dataclass(frozen=True)
class AgentTool[Arguments: BaseModel]:
    """One tool that the model may ask for during an answer.

    The function gets the arguments that the model sent, already checked
    against the class of the arguments, and returns the text for the model.
    It runs on the event loop of the backend, so it must not block. It can run
    twice at the same time, and it is cancelled when the answer is stopped.
    """

    name: str
    # The model reads this text to decide when to ask for the tool.
    description: str
    arguments: type[Arguments]
    function: Callable[[Arguments], Awaitable[str]]
