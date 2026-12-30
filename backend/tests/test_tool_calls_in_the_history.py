# Tests that the history of a conversation gives the tool calls of each answer,
# from backend/app/agent.py, as the report of that answer gave them. Like the
# tests in backend/tests/test_answer_report.py, they run the real SDK and its
# runtime against the stand-in for the model provider.
import asyncio

import pytest
from conftest import wait_until_free
from model_stand_in import ModelStandIn
from test_agent_tools import (
    HeldTool,
    NoteArguments,
    NoteTool,
    started_agent,
    wait_for,
)
from test_answer_report import TREES, report_of

from app.agent import (
    TOOL_CALL_REFUSED_TEXT,
    TOOL_FAILED_TEXT,
    HistoryMessage,
    ReportedToolCall,
    TooManyTurnsError,
)
from app.agent_tool import AgentTool

# The message that report_of sends.
QUESTION = HistoryMessage(role="user", text="Which word?")


async def fail(arguments: NoteArguments) -> str:
    raise RuntimeError(f"The shelf of {arguments.name} is locked.")


LOCKED_TOOL = AgentTool("read_plan", "Gives back one plan.", NoteArguments, fail)


def call_that_worked(name: str) -> ReportedToolCall:
    result = f"The note {name} says: maple."
    return ReportedToolCall("read_note", {"name": name}, worked=True, result=result)


@pytest.mark.usefixtures("model_key")
def test_the_history_gives_the_calls_of_the_report_with_the_last_text(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    monkeypatch.setenv("POC_MOST_TOOL_CALLS_PER_ANSWER", "2")
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text="Let me look.")
    stand_in.ask_for_tool("read_plan", {"name": "birds"})
    stand_in.ask_for_tool("read_note", {"name": "fish"})
    stand_in.answer("Maple.")
    calls = [
        ReportedToolCall("read_note", {"name": "trees"}, worked=True, result=TREES),
        ReportedToolCall(
            "read_plan", {"name": "birds"}, worked=False, result=TOOL_FAILED_TEXT
        ),
        ReportedToolCall(
            "read_note",
            {"name": "fish"},
            worked=False,
            result=f"Denied by preToolUse hook: {TOOL_CALL_REFUSED_TEXT}",
        ),
    ]

    async def first_run() -> tuple[str, list[ReportedToolCall], list[HistoryMessage]]:
        async with started_agent([NoteTool().tool, LOCKED_TOOL]) as agent:
            conversation_id = await agent.start_conversation()
            report = await report_of(agent, conversation_id)
            history = await agent.read_history(conversation_id)
            return conversation_id, report.tool_calls, history

    async def read_by_a_new_agent(conversation_id: str) -> list[HistoryMessage]:
        async with started_agent([]) as agent:
            return await agent.read_history(conversation_id)

    conversation_id, reported_calls, history = asyncio.run(first_run())
    history_read_later = asyncio.run(read_by_a_new_agent(conversation_id))

    expected = [
        QUESTION,
        HistoryMessage(role="assistant", text="Let me look.", tool_calls=[]),
        HistoryMessage(role="assistant", text="Maple.", tool_calls=calls),
    ]
    assert reported_calls == calls
    assert history == expected
    assert history_read_later == expected


@pytest.mark.usefixtures("model_key")
def test_calls_asked_for_at_once_come_in_the_order_in_which_they_started(
    stand_in: ModelStandIn,
) -> None:
    second_call_ended = asyncio.Event()

    async def end_last(arguments: NoteArguments) -> str:
        await wait_for(second_call_ended)
        return "The plan says: maple."

    async def end_first(arguments: NoteArguments) -> str:
        second_call_ended.set()
        return TREES

    tools = [
        AgentTool("read_plan", "Gives back one plan.", NoteArguments, end_last),
        AgentTool("read_note", "Gives back one note.", NoteArguments, end_first),
    ]
    stand_in.ask_for_tools(
        ("read_plan", {"name": "birds"}), ("read_note", {"name": "trees"})
    )
    stand_in.answer("Maple.")

    async def steps() -> tuple[list[ReportedToolCall], list[HistoryMessage]]:
        async with started_agent(tools) as agent:
            conversation_id = await agent.start_conversation()
            report = await report_of(agent, conversation_id)
            return report.tool_calls, await agent.read_history(conversation_id)

    reported_calls, history = asyncio.run(steps())

    assert [call.name for call in reported_calls] == ["read_plan", "read_note"]
    assert history[-1].tool_calls == reported_calls


@pytest.mark.usefixtures("model_key")
def test_the_calls_of_an_answer_with_no_text_are_given_nowhere(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    monkeypatch.setenv("POC_MOST_TOOL_CALLS_PER_ANSWER", "1")
    # The first answer uses up its turns before it wrote a text.
    for name in ("trees", "birds", "fish"):
        stand_in.ask_for_tool("read_note", {"name": name})
    stand_in.ask_for_tool("read_note", {"name": "stones"})
    stand_in.answer("Maple.")

    async def steps() -> list[HistoryMessage]:
        async with started_agent([NoteTool().tool]) as agent:
            conversation_id = await agent.start_conversation()
            with pytest.raises(TooManyTurnsError):
                await report_of(agent, conversation_id)
            await report_of(agent, conversation_id)
            return await agent.read_history(conversation_id)

    assert asyncio.run(steps()) == [
        QUESTION,
        QUESTION,
        HistoryMessage(
            role="assistant", text="Maple.", tool_calls=[call_that_worked("stones")]
        ),
    ]


@pytest.mark.usefixtures("model_key")
def test_a_call_that_a_stop_cut_short_has_no_result_in_the_history(
    stand_in: ModelStandIn,
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text="Let me look.")

    async def steps() -> tuple[list[ReportedToolCall], list[HistoryMessage]]:
        held = HeldTool()
        async with started_agent([held.tool]) as agent:
            conversation_id = await agent.start_conversation()
            answer = await agent.begin_answer(conversation_id, "Which word?")
            await anext(answer)
            await wait_for(held.started)
            await answer.aclose()
            await wait_until_free(agent, conversation_id)
            history = await agent.read_history(conversation_id)
            return answer.report.tool_calls, history

    reported_calls, history = asyncio.run(steps())

    cut_short = ReportedToolCall(
        "read_note", {"name": "trees"}, worked=None, result=None
    )
    assert reported_calls == [cut_short]
    assert history == [
        QUESTION,
        HistoryMessage(role="assistant", text="Let me look.", tool_calls=[cut_short]),
    ]
