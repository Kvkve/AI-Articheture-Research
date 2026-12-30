# Tests that the events of the SDK hold the text that the model got for a tool
# call. The list of the documents that an answer read rests on this. Like the
# tests in backend/tests/test_answer_report.py, they run the real SDK and its
# runtime against the stand-in for the model provider.
import asyncio
from collections.abc import Sequence
from typing import Any

import pytest
from model_stand_in import ModelStandIn
from test_agent_tools import NoteArguments, started_agent
from test_answer_report import report_of

from app import agent as agent_module
from app.agent import ReportedToolCall
from app.agent_tool import AgentTool

# A quote, a backslash, a line break, a tab and characters of other scripts:
# what a result in JSON can hold.
RESULT = '{"text": "A \\"quote\\",\\n a back\\\\slash,\ta tree 树 and 🌳"}\n end'

LONGEST_RESULT = 20_000


def tool_that_returns(result: str) -> AgentTool[NoteArguments]:
    async def give_back(arguments: NoteArguments) -> str:
        return result

    return AgentTool("read_note", "Gives back one note.", NoteArguments, give_back)


def calls_while_the_answer_runs(
    tools: Sequence[AgentTool[Any]],
) -> tuple[str, list[ReportedToolCall]]:
    # Returns the id of the conversation too, so that it can be read again.
    async def steps() -> tuple[str, list[ReportedToolCall]]:
        async with started_agent(tools) as agent:
            conversation_id = await agent.start_conversation()
            report = await report_of(agent, conversation_id)
            return conversation_id, report.tool_calls

    return asyncio.run(steps())


def calls_read_again_later(
    monkeypatch: pytest.MonkeyPatch, conversation_id: str
) -> list[ReportedToolCall]:
    # The history gives a call only with a text of its answer. The test is about
    # the events alone, so it catches those that read_history gets from the SDK,
    # and reads them as those of an answer.
    caught: list[Any] = []

    def catch(events: list[Any]) -> list[Any]:
        caught.extend(events)
        return []

    monkeypatch.setattr(agent_module, "_history_from", catch)

    async def steps() -> None:
        async with started_agent([]) as agent:
            await agent.read_history(conversation_id)

    asyncio.run(steps())
    return agent_module._report_from(caught).tool_calls


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize(
    "result", [RESULT, "树" * LONGEST_RESULT], ids=["marks", "the longest"]
)
def test_the_events_hold_the_text_that_the_model_got(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn, result: str
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"})
    stand_in.answer("Maple.")
    expected = [
        ReportedToolCall("read_note", {"name": "trees"}, worked=True, result=result)
    ]

    conversation_id, calls = calls_while_the_answer_runs([tool_that_returns(result)])

    [sent] = stand_in.message_requests()[-1].tool_results()
    assert sent.content == result
    assert calls == expected
    assert calls_read_again_later(monkeypatch, conversation_id) == expected
