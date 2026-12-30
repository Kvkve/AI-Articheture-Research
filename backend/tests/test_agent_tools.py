# Tests of the tools that backend/app/agent.py gives to the model. Like the
# tests in backend/tests/test_agent.py, they run the real SDK and its runtime
# against the stand-in for the model provider. The stand-in asks for a tool
# because a test says so, so these tests do not show when a real model would.
import asyncio
import logging
from collections.abc import AsyncIterator, Sequence
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import pytest
from conftest import STAND_IN_WAIT_SECONDS, wait_until_free
from model_stand_in import ModelStandIn, ToolResult
from pydantic import BaseModel

from app.agent import (
    TOOL_FAILED_TEXT,
    Agent,
    AnswerPiece,
    HistoryMessage,
    ReportedToolCall,
)
from app.agent_tool import AgentTool
from app.config import Settings


class NoteArguments(BaseModel):
    name: str
    lines: int = 10


class NoteTool:
    """A tool that gives back a short text and keeps the arguments it got."""

    def __init__(self, name: str = "read_note") -> None:
        self.calls: list[NoteArguments] = []
        self.tool = AgentTool(
            name=name,
            description="Gives back one note by its name.",
            arguments=NoteArguments,
            function=self.run,
        )

    async def run(self, arguments: NoteArguments) -> str:
        self.calls.append(arguments)
        return f"The note {arguments.name} says: maple."


class HeldTool(NoteTool):
    """A tool that runs until the test lets it go or the answer is stopped."""

    def __init__(self) -> None:
        super().__init__()
        self.started = asyncio.Event()
        self.let_go = asyncio.Event()
        self.cancelled = asyncio.Event()

    async def run(self, arguments: NoteArguments) -> str:
        self.started.set()
        try:
            await self.let_go.wait()
        except asyncio.CancelledError:
            self.cancelled.set()
            raise
        return await super().run(arguments)


@asynccontextmanager
async def started_agent(tools: Sequence[AgentTool[Any]]) -> AsyncIterator[Agent]:
    agent = Agent(Settings(), tools)
    await agent.start()
    try:
        yield agent
    finally:
        await agent.stop()


async def send(agent: Agent, conversation_id: str, text: str) -> str:
    # Returns the text of the whole answer.
    answer = await agent.begin_answer(conversation_id, text)
    pieces = [piece async for piece in answer]
    # No model of these tests writes a text before it asks for a tool, so the
    # pieces that announce the further calls come first.
    kinds = [piece.kind for piece in pieces]
    further_calls = answer.report.model_requests - 1
    assert kinds[:further_calls] == ["further_model_call"] * further_calls
    assert set(kinds[further_calls:]) == {"text"}
    return "".join(piece.text for piece in pieces)


async def wait_for(event: asyncio.Event) -> None:
    await asyncio.wait_for(event.wait(), STAND_IN_WAIT_SECONDS)


@pytest.mark.usefixtures("model_key")
def test_a_tool_runs_and_the_model_answers_with_its_result(
    stand_in: ModelStandIn,
) -> None:
    note = NoteTool()
    asked = stand_in.ask_for_tool("read_note", {"name": "trees", "lines": 3})
    stand_in.answer("The word ", "is maple.")

    async def steps() -> str:
        async with started_agent([note.tool]) as agent:
            conversation_id = await agent.start_conversation()
            return await send(agent, conversation_id, "Which word?")

    assert asyncio.run(steps()) == "The word is maple."
    assert note.calls == [NoteArguments(name="trees", lines=3)]
    first, second = stand_in.message_requests()
    assert first.tool_results() == []
    assert asked.tool_call is not None
    assert second.tool_results() == [
        ToolResult(asked.tool_call.call_id, "The note trees says: maple.")
    ]


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize(
    "names", [[], ["read_note"], ["read_note", "read_plan"]], ids=["none", "one", "two"]
)
def test_the_model_is_offered_exactly_the_tools_of_the_list(
    stand_in: ModelStandIn, names: list[str]
) -> None:
    # The first message, a later one, and one after a restart of the backend.
    tools = [NoteTool(name).tool for name in names]

    async def first_run() -> str:
        async with started_agent(tools) as agent:
            conversation_id = await agent.start_conversation()
            await send(agent, conversation_id, "One")
            await send(agent, conversation_id, "Two")
            return conversation_id

    async def second_run(conversation_id: str) -> None:
        async with started_agent(tools) as agent:
            await send(agent, conversation_id, "Three")

    conversation_id = asyncio.run(first_run())
    asyncio.run(second_run(conversation_id))

    offered = [request.offered_tools() for request in stand_in.message_requests()]
    assert offered == [names, names, names]


@pytest.mark.usefixtures("model_key")
def test_a_tool_runs_at_a_later_message_and_after_a_restart(
    stand_in: ModelStandIn,
) -> None:
    note = NoteTool()
    stand_in.answer("Hello.")
    for name in ("trees", "birds"):
        stand_in.ask_for_tool("read_note", {"name": name})
        stand_in.answer(f"Read {name}.")

    async def first_run() -> str:
        async with started_agent([note.tool]) as agent:
            conversation_id = await agent.start_conversation()
            await send(agent, conversation_id, "Hello")
            assert await send(agent, conversation_id, "Trees?") == "Read trees."
            return conversation_id

    async def second_run(conversation_id: str) -> str:
        async with started_agent([note.tool]) as agent:
            return await send(agent, conversation_id, "Birds?")

    conversation_id = asyncio.run(first_run())
    assert asyncio.run(second_run(conversation_id)) == "Read birds."
    assert [call.name for call in note.calls] == ["trees", "birds"]
    results = stand_in.message_requests()[-1].tool_results()
    assert [result.content for result in results] == [
        "The note trees says: maple.",
        "The note birds says: maple.",
    ]


@pytest.mark.usefixtures("model_key")
def test_a_tool_that_is_not_in_the_list_does_not_run(stand_in: ModelStandIn) -> None:
    # The runtime itself answers such a call. It asks for no permission.
    note = NoteTool()
    stand_in.ask_for_tool("read_plan", {"name": "trees"})
    stand_in.answer("I cannot do that.")

    async def steps() -> str:
        async with started_agent([note.tool]) as agent:
            conversation_id = await agent.start_conversation()
            return await send(agent, conversation_id, "Read the plan.")

    assert asyncio.run(steps()) == "I cannot do that."
    assert note.calls == []
    [result] = stand_in.message_requests()[-1].tool_results()
    assert "Tool 'read_plan' does not exist." in result.content


@pytest.mark.usefixtures("model_key")
def test_a_permission_request_for_anything_else_is_refused(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, stand_in: ModelStandIn
) -> None:
    # With its own list the module offers nothing that could ask for another
    # permission. So the test makes the sessions offer more than the agent
    # knows: a second tool of the application, and "view", a tool of the
    # runtime that reads a file. The handler is then the only guard left.
    known, unknown = NoteTool("read_note"), NoteTool("read_plan")
    secret_file = tmp_path / "secret.txt"
    secret_file.write_text("The word is walnut.")
    stand_in.ask_for_tool("read_plan", {"name": "trees"})
    stand_in.ask_for_tool("view", {"path": str(secret_file)})
    stand_in.answer("Both were refused.")

    async def steps() -> str:
        wider_tools = Agent(Settings(), [known.tool, unknown.tool])._tools()
        wider_tools["available_tools"] = [
            "custom:read_note",
            "custom:read_plan",
            "builtin:view",
        ]
        async with started_agent([known.tool]) as agent:
            monkeypatch.setattr(agent, "_tools", lambda: wider_tools)
            conversation_id = await agent.start_conversation()
            return await send(agent, conversation_id, "Read all.")

    assert asyncio.run(steps()) == "Both were refused."
    last_request = stand_in.message_requests()[-1]
    assert set(last_request.offered_tools()) == {"read_note", "read_plan", "view"}
    assert unknown.calls == []
    results = last_request.tool_results()
    assert len(results) == 2
    for result in results:
        assert "This application does not allow it." in result.content
    assert "walnut" not in last_request.all_text()


@pytest.mark.usefixtures("model_key")
def test_the_model_gets_a_fixed_text_when_a_tool_fails(
    stand_in: ModelStandIn, caplog: pytest.LogCaptureFixture
) -> None:
    async def fail(arguments: NoteArguments) -> str:
        raise RuntimeError(f"The shelf of {arguments.name} is locked.")

    tool = AgentTool(
        name="read_note",
        description="Gives back one note by its name.",
        arguments=NoteArguments,
        function=fail,
    )
    stand_in.ask_for_tool("read_note", {"name": "trees"})
    stand_in.answer("I could not ", "read the note.")

    async def steps() -> str:
        async with started_agent([tool]) as agent:
            conversation_id = await agent.start_conversation()
            return await send(agent, conversation_id, "Which word?")

    with caplog.at_level(logging.ERROR, logger="app.agent"):
        assert asyncio.run(steps()) == "I could not read the note."

    second_request = stand_in.message_requests()[1]
    assert [r.content for r in second_request.tool_results()] == [TOOL_FAILED_TEXT]
    assert "locked" not in second_request.all_text()
    [record] = [r for r in caplog.records if r.name == "app.agent"]
    assert "read_note" in record.getMessage()
    assert record.exc_info is not None
    assert str(record.exc_info[1]) == "The shelf of trees is locked."


@pytest.mark.usefixtures("model_key")
def test_the_history_of_a_conversation_with_a_tool_call_has_only_the_messages(
    stand_in: ModelStandIn,
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"})
    stand_in.answer("The word ", "is maple.")

    async def steps() -> list[HistoryMessage]:
        async with started_agent([NoteTool().tool]) as agent:
            conversation_id = await agent.start_conversation()
            await send(agent, conversation_id, "Which word?")
            return await agent.read_history(conversation_id)

    assert asyncio.run(steps()) == [
        HistoryMessage(role="user", text="Which word?"),
        HistoryMessage(
            role="assistant",
            text="The word is maple.",
            tool_calls=[
                ReportedToolCall(
                    "read_note",
                    {"name": "trees"},
                    worked=True,
                    result="The note trees says: maple.",
                )
            ],
        ),
    ]


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize("way", ["cancel the reader", "close the answer"])
def test_a_stop_while_a_tool_runs_ends_the_answer(
    stand_in: ModelStandIn, way: str
) -> None:
    # A browser that leaves cancels the task that reads the answer, which
    # waits for a piece then. aclose() is for a reader that is not waiting.
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text="Let me look.")
    stand_in.answer("A new answer.")

    async def steps() -> str:
        held = HeldTool()
        async with started_agent([held.tool]) as agent:
            conversation_id = await agent.start_conversation()
            answer = await agent.begin_answer(conversation_id, "Which word?")
            assert await anext(answer) == AnswerPiece(kind="text", text="Let me look.")
            if way == "cancel the reader":
                reading = asyncio.ensure_future(anext(answer))
                await wait_for(held.started)
                reading.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await reading
            else:
                await wait_for(held.started)
                await answer.aclose()
            await wait_for(held.cancelled)
            await wait_until_free(agent, conversation_id)
            with pytest.raises(StopAsyncIteration):
                await anext(answer)
            # The stopped answer has asked the model nothing more.
            assert len(stand_in.message_requests()) == 1
            next_answer = await send(agent, conversation_id, "Something else.")
            assert held.calls == []
            return next_answer

    assert asyncio.run(steps()) == "A new answer."
