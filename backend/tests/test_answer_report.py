# Tests of the report of what an answer used, from backend/app/agent.py. Like
# the tests in backend/tests/test_agent_tools.py, they run the real SDK and its
# runtime against the stand-in for the model provider.
import asyncio

import pytest
from conftest import wait_until_free
from model_stand_in import ModelStandIn, Usage
from test_agent_tools import (
    HeldTool,
    NoteArguments,
    NoteTool,
    started_agent,
    wait_for,
)

from app.agent import (
    TOOL_FAILED_TEXT,
    Agent,
    AnswerPiece,
    AnswerReport,
    ModelProviderError,
    ReportedToolCall,
    TokenCounts,
)
from app.agent_tool import AgentTool

# What the model gets from the tool of these tests, and from the runtime for a
# tool that is not in the list.
TREES = "The note trees says: maple."
BIRDS = "The note birds says: maple."
NO_SUCH_TOOL = (
    "Tool 'read_plan' does not exist. Available tools that can be called are read_note."
)


async def report_of(agent: Agent, conversation_id: str) -> AnswerReport:
    # Sends a message, reads the whole answer and returns its report.
    answer = await agent.begin_answer(conversation_id, "Which word?")
    async for _ in answer:
        pass
    return answer.report


def report_of_one_answer(tool: AgentTool[NoteArguments]) -> AnswerReport:
    async def steps() -> AnswerReport:
        async with started_agent([tool]) as agent:
            return await report_of(agent, await agent.start_conversation())

    return asyncio.run(steps())


@pytest.mark.usefixtures("model_key")
def test_the_report_lists_the_tool_calls_in_order(stand_in: ModelStandIn) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees", "lines": 3})
    # The tool has a default for "lines". The report shows what was sent.
    stand_in.ask_for_tool("read_note", {"name": "birds"})
    stand_in.answer("Maple.")

    assert report_of_one_answer(NoteTool().tool).tool_calls == [
        ReportedToolCall(
            "read_note", {"name": "trees", "lines": 3}, worked=True, result=TREES
        ),
        ReportedToolCall("read_note", {"name": "birds"}, worked=True, result=BIRDS),
    ]


@pytest.mark.usefixtures("model_key")
def test_a_call_whose_function_raises_an_error_did_not_work(
    stand_in: ModelStandIn,
) -> None:
    async def fail(arguments: NoteArguments) -> str:
        raise RuntimeError(f"The shelf of {arguments.name} is locked.")

    tool = AgentTool("read_note", "Gives back one note.", NoteArguments, fail)
    stand_in.ask_for_tool("read_note", {"name": "trees"})
    stand_in.answer("I could not read it.")

    assert report_of_one_answer(tool).tool_calls == [
        ReportedToolCall(
            "read_note", {"name": "trees"}, worked=False, result=TOOL_FAILED_TEXT
        )
    ]


@pytest.mark.usefixtures("model_key")
def test_a_call_of_a_tool_that_is_not_in_the_list_did_not_work(
    stand_in: ModelStandIn,
) -> None:
    stand_in.ask_for_tool("read_plan", {"name": "trees"})
    stand_in.answer("I cannot do that.")

    assert report_of_one_answer(NoteTool().tool).tool_calls == [
        ReportedToolCall(
            "read_plan", {"name": "trees"}, worked=False, result=NO_SUCH_TOOL
        )
    ]


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize("way", ["cancel the reader", "close the answer"])
def test_a_call_that_a_stop_cut_short_has_no_result(
    stand_in: ModelStandIn, way: str
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text="Let me look.")

    async def steps() -> AnswerReport:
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
                # The reader has not seen the events of the tool call then.
                await wait_for(held.started)
                await answer.aclose()
            await wait_until_free(agent, conversation_id)
            return answer.report

    assert asyncio.run(steps()).tool_calls == [
        ReportedToolCall("read_note", {"name": "trees"}, worked=None, result=None)
    ]


@pytest.mark.usefixtures("model_key")
def test_the_tokens_are_summed_over_the_requests(stand_in: ModelStandIn) -> None:
    stand_in.ask_for_tool(
        "read_note",
        {"name": "trees"},
        usage=Usage(
            input_tokens=1000,
            output_tokens=20,
            cache_creation_input_tokens=300,
            cache_read_input_tokens=40,
        ),
    )
    stand_in.answer("Maple.", usage=Usage(input_tokens=5, output_tokens=6))

    # The provider counts the tokens of the cache apart from its input tokens,
    # and the SDK adds them in.
    assert report_of_one_answer(NoteTool().tool).tokens == TokenCounts(
        input=1000 + 300 + 40 + 5,
        read_from_cache=40,
        written_to_cache=300,
        output=20 + 6,
        reasoning=0,
    )


@pytest.mark.usefixtures("model_key")
def test_the_tokens_of_an_attempt_that_was_given_up_are_missing(
    stand_in: ModelStandIn,
) -> None:
    stand_in.answer_and_break_off(
        "The ", "word ", "is", break_after=2, usage=Usage(1000, 20, 300, 40)
    )
    stand_in.answer("Maple.", usage=Usage(5, 6))

    assert report_of_one_answer(NoteTool().tool).tokens == TokenCounts(
        input=5, read_from_cache=0, written_to_cache=0, output=6, reasoning=0
    )


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize(
    ("case", "requests"),
    [
        ("a plain answer", 1),
        ("a tool call", 2),
        ("the status 500", 2),
        ("a stream that breaks off", 2),
    ],
)
def test_the_report_counts_the_requests_that_the_provider_got(
    stand_in: ModelStandIn, case: str, requests: int
) -> None:
    if case == "a tool call":
        stand_in.ask_for_tool("read_note", {"name": "trees"})
    elif case == "the status 500":
        stand_in.fail(500)
    elif case == "a stream that breaks off":
        stand_in.answer_and_break_off("The ", "word ", "is", break_after=2)
    stand_in.answer("Maple.")

    report = report_of_one_answer(NoteTool().tool)
    assert len(stand_in.message_requests()) == requests
    assert report.model_requests == requests


@pytest.mark.usefixtures("model_key")
def test_a_call_that_broke_off_and_came_again_is_one_call(
    stand_in: ModelStandIn,
) -> None:
    note = NoteTool()
    stand_in.ask_for_tool_and_break_off("read_note", {"name": "trees"})
    stand_in.ask_for_tool("read_note", {"name": "trees"})
    stand_in.answer("Maple.")

    report = report_of_one_answer(note.tool)
    assert note.calls == [NoteArguments(name="trees")]
    assert report.tool_calls == [
        ReportedToolCall("read_note", {"name": "trees"}, worked=True, result=TREES)
    ]
    assert report.model_requests == len(stand_in.message_requests()) == 3


@pytest.mark.usefixtures("model_key")
def test_the_report_of_a_stopped_answer_holds_what_was_seen(
    stand_in: ModelStandIn,
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, usage=Usage(100, 20))
    stand_in.answer_and_hold("The ", "word.", hold_after=1)

    async def steps() -> AnswerReport:
        async with started_agent([NoteTool().tool]) as agent:
            conversation_id = await agent.start_conversation()
            answer = await agent.begin_answer(conversation_id, "Which word?")
            # Reads past the piece that announces the second call of the model.
            assert await anext(answer) == AnswerPiece(
                kind="further_model_call", text=""
            )
            assert await anext(answer) == AnswerPiece(kind="text", text="The ")
            await answer.aclose()
            return answer.report

    assert asyncio.run(steps()) == AnswerReport(
        tool_calls=[
            ReportedToolCall("read_note", {"name": "trees"}, worked=True, result=TREES)
        ],
        tokens=TokenCounts(
            input=100, read_from_cache=0, written_to_cache=0, output=20, reasoning=0
        ),
        tokens_of_each_request=[
            TokenCounts(
                input=100, read_from_cache=0, written_to_cache=0, output=20, reasoning=0
            )
        ],
        # The SDK says nothing of the second request, which the stop cut short.
        model_requests=1,
    )
    assert len(stand_in.message_requests()) == 2


@pytest.mark.usefixtures("model_key")
def test_the_report_of_an_answer_that_failed_holds_what_was_seen(
    stand_in: ModelStandIn,
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, usage=Usage(100, 20))
    stand_in.fail(400)

    async def steps() -> AnswerReport:
        async with started_agent([NoteTool().tool]) as agent:
            conversation_id = await agent.start_conversation()
            answer = await agent.begin_answer(conversation_id, "Which word?")
            # Reads past the piece that announces the second call of the model.
            assert await anext(answer) == AnswerPiece(
                kind="further_model_call", text=""
            )
            with pytest.raises(ModelProviderError):
                await anext(answer)
            return answer.report

    assert asyncio.run(steps()) == AnswerReport(
        tool_calls=[
            ReportedToolCall("read_note", {"name": "trees"}, worked=True, result=TREES)
        ],
        tokens=TokenCounts(
            input=100, read_from_cache=0, written_to_cache=0, output=20, reasoning=0
        ),
        tokens_of_each_request=[
            TokenCounts(
                input=100, read_from_cache=0, written_to_cache=0, output=20, reasoning=0
            )
        ],
        model_requests=2,
    )
    assert len(stand_in.message_requests()) == 2


@pytest.mark.usefixtures("model_key")
def test_a_second_answer_reports_only_what_it_used_itself(
    stand_in: ModelStandIn,
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, usage=Usage(100, 20))
    stand_in.answer("Maple.", usage=Usage(200, 30))
    stand_in.answer("Maple again.", usage=Usage(5, 6))

    async def steps() -> tuple[AnswerReport, AnswerReport]:
        async with started_agent([NoteTool().tool]) as agent:
            conversation_id = await agent.start_conversation()
            first = await report_of(agent, conversation_id)
            return first, await report_of(agent, conversation_id)

    first, second = asyncio.run(steps())
    assert (first.tokens.input, first.model_requests) == (300, 2)
    assert second == AnswerReport(
        tool_calls=[],
        tokens=TokenCounts(
            input=5, read_from_cache=0, written_to_cache=0, output=6, reasoning=0
        ),
        tokens_of_each_request=[
            TokenCounts(
                input=5, read_from_cache=0, written_to_cache=0, output=6, reasoning=0
            )
        ],
        model_requests=1,
    )


@pytest.mark.usefixtures("model_key")
def test_the_reasoning_tokens_are_summed_over_the_requests(
    stand_in: ModelStandIn,
) -> None:
    stand_in.ask_for_tool(
        "read_note", {"name": "trees"}, usage=Usage(100, 20, thinking_tokens=15)
    )
    stand_in.answer("Maple.", usage=Usage(5, 6))

    # The reasoning is a part of the output, so it is not added to it.
    assert report_of_one_answer(NoteTool().tool).tokens == TokenCounts(
        input=105, read_from_cache=0, written_to_cache=0, output=26, reasoning=15
    )


# Two different usages, and what the report makes of each. The provider counts
# the tokens of the cache apart from its input tokens, and the SDK adds them in.
FIRST_USAGE = Usage(
    input_tokens=1000,
    output_tokens=20,
    cache_creation_input_tokens=300,
    cache_read_input_tokens=40,
    thinking_tokens=15,
)
FIRST_COUNTS = TokenCounts(
    input=1340, read_from_cache=40, written_to_cache=300, output=20, reasoning=15
)
SECOND_USAGE = Usage(
    input_tokens=5,
    output_tokens=6,
    cache_creation_input_tokens=70,
    cache_read_input_tokens=800,
    thinking_tokens=2,
)
SECOND_COUNTS = TokenCounts(
    input=875, read_from_cache=800, written_to_cache=70, output=6, reasoning=2
)
SUM_OF_BOTH = TokenCounts(
    input=1340 + 875,
    read_from_cache=40 + 800,
    written_to_cache=300 + 70,
    output=20 + 6,
    reasoning=15 + 2,
)


@pytest.mark.usefixtures("model_key")
def test_the_report_gives_the_tokens_of_each_request_in_order(
    stand_in: ModelStandIn,
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, usage=FIRST_USAGE)
    stand_in.answer("Maple.", usage=SECOND_USAGE)

    report = report_of_one_answer(NoteTool().tool)
    assert report.tokens_of_each_request == [FIRST_COUNTS, SECOND_COUNTS]
    assert report.tokens == SUM_OF_BOTH


@pytest.mark.usefixtures("model_key")
def test_a_request_that_failed_has_no_tokens_of_its_own(
    stand_in: ModelStandIn,
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, usage=FIRST_USAGE)
    stand_in.fail(500)
    stand_in.answer("Maple.", usage=SECOND_USAGE)

    report = report_of_one_answer(NoteTool().tool)
    assert report.tokens_of_each_request == [FIRST_COUNTS, SECOND_COUNTS]
    assert report.tokens == SUM_OF_BOTH
    assert report.model_requests == len(stand_in.message_requests()) == 3


@pytest.mark.usefixtures("model_key")
def test_a_request_that_a_stop_cut_short_has_no_tokens_of_its_own(
    stand_in: ModelStandIn,
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, usage=FIRST_USAGE)
    stand_in.ask_for_tool("read_note", {"name": "birds"}, usage=SECOND_USAGE)
    stand_in.answer_and_hold("The ", "word.", hold_after=1)

    async def steps() -> AnswerReport:
        async with started_agent([NoteTool().tool]) as agent:
            conversation_id = await agent.start_conversation()
            answer = await agent.begin_answer(conversation_id, "Which word?")
            # The first piece of text comes while the third request is open.
            async for piece in answer:
                if piece.kind == "text":
                    break
            await answer.aclose()
            return answer.report

    report = asyncio.run(steps())
    assert len(stand_in.message_requests()) == 3
    assert report.tokens_of_each_request == [FIRST_COUNTS, SECOND_COUNTS]
    assert report.tokens == SUM_OF_BOTH
    assert report.model_requests == 2
