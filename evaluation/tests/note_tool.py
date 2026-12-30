# A tool for the tests. It needs no index of documents, as those of the product do.
from pydantic import BaseModel

from app.agent_tool import AgentTool


class NoteArguments(BaseModel):
    name: str


async def read_note(arguments: NoteArguments) -> str:
    return f"The note {arguments.name} says: maple."


NOTE_TOOL = AgentTool(
    name="read_note",
    description="Gives back one note by its name.",
    arguments=NoteArguments,
    function=read_note,
)
