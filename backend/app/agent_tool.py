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

    A function that runs longer than POC_ANSWER_WAIT_SECONDS ends the answer
    with an error, because no event of the answer comes while it runs.

    An error that the function raises is logged, and the model gets a fixed
    text. This does not hold for a validator of the class of the arguments: the
    text of an error that it raises can reach the model, and nothing is logged.
    So such a text must hold nothing that the model must not see.
    """

    name: str
    # The model reads this text to decide when to ask for the tool.
    description: str
    arguments: type[Arguments]
    function: Callable[[Arguments], Awaitable[str]]
