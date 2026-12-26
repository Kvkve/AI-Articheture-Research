# Tests of what depends on when a tool runs: two conversations that use tools at
# the same time, and a tool that runs for too long. Like the tests in
# backend/tests/test_agent_tools.py, they run the real SDK and its runtime
# against the stand-in for the model provider.
import asyncio

import pytest
from model_stand_in import ModelStandIn
from test_agent_tools import HeldTool, NoteArguments, send, started_agent, wait_for
from test_tool_limits import ask_for_notes, limit_calls

from app.agent import AnswerTimedOutError
from app.agent_tool import AgentTool


@pytest.mark.usefixtures("model_key")
def test_two_conversations_at_the_same_time_have_a_count_each(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    limit_calls(monkeypatch, 2)
    # The stand-in serves its plans in this order, whichever conversation asks.
    # The steps below hold the first note of each conversation, so that the
    # order of the requests is always the same.
    ask_for_notes(stand_in, "trees", "birds")
    ask_for_notes(stand_in, "fish")
    stand_in.answer("The first answer.")
    ask_for_notes(stand_in, "stones")
    stand_in.answer("The second answer.")

    async def steps() -> tuple[list[str], list[str]]:
        notes_that_ran: list[str] = []
        started = {"trees": asyncio.Event(), "birds": asyncio.Event()}
        let_go = {"trees": asyncio.Event(), "birds": asyncio.Event()}

        async def read_note(arguments: NoteArguments) -> str:
            notes_that_ran.append(arguments.name)
            if arguments.name in started:
                started[arguments.name].set()
                await let_go[arguments.name].wait()
            return "Maple."

        tool = AgentTool("read_note", "Gives back one note.", NoteArguments, read_note)
        async with started_agent([tool]) as agent:
            first = await agent.start_conversation()
            second = await agent.start_conversation()
            first_answer = asyncio.create_task(send(agent, first, "One?"))
            await wait_for(started["trees"])
            second_answer = asyncio.create_task(send(agent, second, "Two?"))
            await wait_for(started["birds"])
            # Both answers are open now, and each has made one call.
            let_go["trees"].set()
            answers = [await first_answer]
            let_go["birds"].set()
            answers.append(await second_answer)
            return answers, notes_that_ran

    answers, notes_that_ran = asyncio.run(steps())
    assert answers == ["The first answer.", "The second answer."]
    # With one count for both, the last of these four calls would be refused.
    assert notes_that_ran == ["trees", "birds", "fish", "stones"]


@pytest.mark.usefixtures("model_key")
def test_a_tool_that_runs_longer_than_the_wait_setting_ends_the_answer(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    monkeypatch.setenv("POC_ANSWER_WAIT_SECONDS", "1")
    stand_in.ask_for_tool("read_note", {"name": "trees"})

    async def steps() -> None:
        # The test never lets this tool go.
        held = HeldTool()
        async with started_agent([held.tool]) as agent:
            conversation_id = await agent.start_conversation()
            answer = await agent.begin_answer(conversation_id, "Which word?")
            with pytest.raises(AnswerTimedOutError, match="a tool did not end"):
                await anext(answer)
            assert held.started.is_set()
            await wait_for(held.cancelled)

    asyncio.run(steps())
    assert len(stand_in.message_requests()) == 1
