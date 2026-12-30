# Tests of the limits on tools: how many calls one answer may make, how many
# requests to the model it may send, and how long a result may be. Like the
# tests in backend/tests/test_agent_tools.py, they run the real SDK and its
# runtime against the stand-in for the model provider.
import asyncio
import re
from collections.abc import Callable, Iterator, Sequence
from typing import Any

import pytest
from conftest import SavedUser, start_conversation
from fastapi.testclient import TestClient
from model_stand_in import ModelStandIn
from test_agent_tools import NoteArguments, NoteTool, started_agent
from test_agent_tools import send as send_to_agent
from test_send_message import END, text
from test_send_message import send as send_to_api

from app.agent import (
    RESULT_CUT_TEXT,
    TOOL_CALL_REFUSED_TEXT,
    Agent,
    AnswerPiece,
    ReportedToolCall,
    TooManyTurnsError,
)
from app.agent_errors import ANSWER_FAILED_TEXT, TOO_MANY_TURNS_TEXT
from app.agent_tool import AgentTool
from app.config import Settings
from app.main import app

# The SDK acts on a result that is larger than this, in bytes of UTF-8.
LARGEST_RESULT_FOR_THE_SDK = 20_480


def limit_calls(monkeypatch: pytest.MonkeyPatch, calls: int) -> None:
    monkeypatch.setenv("POC_MOST_TOOL_CALLS_PER_ANSWER", str(calls))


def limit_results(monkeypatch: pytest.MonkeyPatch, characters: int) -> None:
    monkeypatch.setenv("POC_LONGEST_TOOL_RESULT_CHARACTERS", str(characters))


def ask_for_notes(stand_in: ModelStandIn, *names: str) -> None:
    # One call in each request.
    for name in names:
        stand_in.ask_for_tool("read_note", {"name": name})


def results_of_the_last_request(stand_in: ModelStandIn) -> list[str]:
    return [r.content for r in stand_in.message_requests()[-1].tool_results()]


def answers_to(tools: Sequence[AgentTool[Any]], *messages: str) -> list[str]:
    # Sends the messages to one new conversation and returns the answers.
    async def steps() -> list[str]:
        async with started_agent(tools) as agent:
            conversation_id = await agent.start_conversation()
            return [await send_to_agent(agent, conversation_id, m) for m in messages]

    return asyncio.run(steps())


@pytest.mark.usefixtures("model_key")
def test_a_call_after_the_limit_is_refused_and_the_model_still_answers(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    limit_calls(monkeypatch, 2)
    note = NoteTool()
    ask_for_notes(stand_in, "trees", "birds", "fish")
    stand_in.answer("Two notes ", "say maple.")

    assert answers_to([note.tool], "Which word?") == ["Two notes say maple."]
    assert [call.name for call in note.calls] == ["trees", "birds"]
    assert len(stand_in.message_requests()) == 4
    first, second, third = results_of_the_last_request(stand_in)
    assert first == "The note trees says: maple."
    assert second == "The note birds says: maple."
    assert TOOL_CALL_REFUSED_TEXT in third


@pytest.mark.usefixtures("model_key")
def test_two_calls_in_one_message_count_as_two(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    limit_calls(monkeypatch, 2)
    note = NoteTool()
    stand_in.ask_for_tools(
        ("read_note", {"name": "trees"}), ("read_note", {"name": "birds"})
    )
    ask_for_notes(stand_in, "fish")
    stand_in.answer("Maple.")

    assert answers_to([note.tool], "Which word?") == ["Maple."]
    assert sorted(call.name for call in note.calls) == ["birds", "trees"]
    results = results_of_the_last_request(stand_in)
    assert len(results) == 3
    assert [TOOL_CALL_REFUSED_TEXT in result for result in results] == [
        False,
        False,
        True,
    ]


@pytest.mark.usefixtures("model_key")
def test_the_count_begins_anew_with_the_next_message(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    limit_calls(monkeypatch, 1)
    note = NoteTool()
    for name in ("trees", "birds"):
        ask_for_notes(stand_in, name)
        stand_in.answer(f"Read {name}.")

    answers = answers_to([note.tool], "Trees?", "Birds?")

    assert answers == ["Read trees.", "Read birds."]
    assert [call.name for call in note.calls] == ["trees", "birds"]
    assert results_of_the_last_request(stand_in) == [
        "The note trees says: maple.",
        "The note birds says: maple.",
    ]


@pytest.mark.usefixtures("model_key")
def test_a_call_in_an_attempt_that_was_given_up_does_not_count(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    limit_calls(monkeypatch, 1)
    note = NoteTool()
    stand_in.ask_for_tool_and_break_off("read_note", {"name": "trees"})
    ask_for_notes(stand_in, "trees")
    stand_in.answer("Maple.")

    async def steps() -> list[tuple[str, str]]:
        async with started_agent([note.tool]) as agent:
            conversation_id = await agent.start_conversation()
            answer = await agent.begin_answer(conversation_id, "Which word?")
            return [(piece.kind, piece.text) async for piece in answer]

    assert asyncio.run(steps()) == [
        ("attempt_given_up", ""),
        ("further_model_call", ""),
        ("text", "Maple."),
    ]
    assert note.calls == [NoteArguments(name="trees")]
    assert results_of_the_last_request(stand_in) == ["The note trees says: maple."]


@pytest.mark.usefixtures("model_key")
def test_an_answer_that_goes_on_asking_is_ended(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    limit_calls(monkeypatch, 2)
    note = NoteTool()
    ask_for_notes(stand_in, "trees", "birds", "fish", "stones")
    stand_in.answer("A new answer.")

    async def steps() -> tuple[list[ReportedToolCall], str]:
        async with started_agent([note.tool]) as agent:
            conversation_id = await agent.start_conversation()
            answer = await agent.begin_answer(conversation_id, "Which word?")
            # Reads past the pieces that announce the calls after the first.
            for _ in range(3):
                assert await anext(answer) == AnswerPiece(
                    kind="further_model_call", text=""
                )
            with pytest.raises(TooManyTurnsError):
                await anext(answer)
            assert len(stand_in.message_requests()) == 4
            next_answer = await send_to_agent(agent, conversation_id, "Go on.")
            return answer.report.tool_calls, next_answer

    calls, next_answer = asyncio.run(steps())
    assert next_answer == "A new answer."
    assert [call.name for call in note.calls] == ["trees", "birds"]
    # The report also has the calls that were refused.
    refused = f"Denied by preToolUse hook: {TOOL_CALL_REFUSED_TEXT}"
    assert calls == [
        ReportedToolCall(
            "read_note",
            {"name": "trees"},
            worked=True,
            result="The note trees says: maple.",
        ),
        ReportedToolCall(
            "read_note",
            {"name": "birds"},
            worked=True,
            result="The note birds says: maple.",
        ),
        ReportedToolCall("read_note", {"name": "fish"}, worked=False, result=refused),
        ReportedToolCall("read_note", {"name": "stones"}, worked=False, result=refused),
    ]


@pytest.fixture
def client_with_a_tool(
    monkeypatch: pytest.MonkeyPatch, model_key: str
) -> Iterator[TestClient]:
    # With no index named, the product gives its agent no tool. Here the start-up of
    # the application makes an agent with one tool, and a limit of one call.
    limit_calls(monkeypatch, 1)

    def agent_with_a_tool(settings: Settings, tools: Sequence[AgentTool[Any]]) -> Agent:
        return Agent(settings, [*tools, NoteTool().tool])

    monkeypatch.setattr("app.main.Agent", agent_with_a_tool)
    with TestClient(app) as test_client:
        yield test_client


def test_the_user_gets_a_text_of_its_own_when_the_answer_is_ended(
    stand_in: ModelStandIn,
    client_with_a_tool: TestClient,
    add_user: Callable[[str], SavedUser],
) -> None:
    ask_for_notes(stand_in, "trees", "birds", "fish")
    stand_in.answer("A new answer.")
    user = add_user("alice")
    signed_in = client_with_a_tool.post(
        "/login/access-token",
        data={"username": user.username, "password": user.password},
    )
    token = signed_in.json()["access_token"]
    conversation_id = start_conversation(client_with_a_tool, token)["id"]

    ended = send_to_api(client_with_a_tool, token, conversation_id, "Which word?")
    after_it = send_to_api(client_with_a_tool, token, conversation_id, "Go on.")

    assert ended == [
        {"type": "start-step"},
        {"type": "start-step"},
        {"type": "error", "message": TOO_MANY_TURNS_TEXT},
    ]
    assert TOO_MANY_TURNS_TEXT != ANSWER_FAILED_TEXT
    assert after_it == [text("A new answer."), END]


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize(("first_limit", "new_limit"), [(1, 3), (3, 1)])
def test_a_new_limit_holds_for_a_conversation_that_exists(
    monkeypatch: pytest.MonkeyPatch,
    stand_in: ModelStandIn,
    first_limit: int,
    new_limit: int,
) -> None:
    note = NoteTool()

    async def first_run() -> str:
        async with started_agent([note.tool]) as agent:
            conversation_id = await agent.start_conversation()
            await send_to_agent(agent, conversation_id, "Hello")
            return conversation_id

    async def second_run(conversation_id: str) -> None:
        async with started_agent([note.tool]) as agent:
            answer = await agent.begin_answer(conversation_id, "Which word?")
            # Reads past the pieces that announce the calls after the first.
            for _ in range(new_limit + 1):
                assert await anext(answer) == AnswerPiece(
                    kind="further_model_call", text=""
                )
            with pytest.raises(TooManyTurnsError):
                await anext(answer)

    stand_in.answer("Hello.")
    limit_calls(monkeypatch, first_limit)
    conversation_id = asyncio.run(first_run())

    # More calls than either limit lets through.
    ask_for_notes(stand_in, *["trees"] * 8)
    limit_calls(monkeypatch, new_limit)
    asyncio.run(second_run(conversation_id))

    assert len(note.calls) == new_limit
    requests_of_the_second_run = len(stand_in.message_requests()) - 1
    assert requests_of_the_second_run == new_limit + 2


def tool_that_returns(result: str) -> AgentTool[NoteArguments]:
    async def give_back(arguments: NoteArguments) -> str:
        return result

    return AgentTool("read_note", "Gives back one note.", NoteArguments, give_back)


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize("letter", ["a", "树"], ids=["one byte", "three bytes"])
@pytest.mark.parametrize("too_many", [0, 1], ids=["at the limit", "over the limit"])
def test_a_result_over_the_limit_is_cut_and_marked(
    monkeypatch: pytest.MonkeyPatch,
    stand_in: ModelStandIn,
    letter: str,
    too_many: int,
) -> None:
    limit_results(monkeypatch, 20)
    ask_for_notes(stand_in, "trees")
    stand_in.answer("Maple.")

    answers_to([tool_that_returns(letter * (20 + too_many))], "Which word?")

    mark = RESULT_CUT_TEXT.format(limit=20) if too_many else ""
    assert results_of_the_last_request(stand_in) == [letter * 20 + mark]


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize("letter", ["a", "树"], ids=["one byte", "three bytes"])
def test_the_sdk_does_not_put_a_large_result_into_a_file(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn, letter: str
) -> None:
    limit_results(monkeypatch, 2 * LARGEST_RESULT_FOR_THE_SDK)
    result = letter * (LARGEST_RESULT_FOR_THE_SDK // len(letter.encode()) + 1)
    ask_for_notes(stand_in, "trees")
    stand_in.answer("Maple.")

    answers_to([tool_that_returns(result)], "Which word?")

    assert results_of_the_last_request(stand_in) == [result]


@pytest.mark.usefixtures("model_key")
def test_with_no_tool_the_limits_change_nothing_in_the_requests(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    def requests_of_two_messages() -> list[str]:
        earlier = len(stand_in.message_requests())
        stand_in.answer("One.")
        stand_in.answer("Two.")
        assert answers_to([], "First", "Second") == ["One.", "Two."]
        # The runtime puts the time into each message of the user.
        return [
            re.sub(r"<current_datetime>.*?</current_datetime>", "", request.all_text())
            for request in stand_in.message_requests()[earlier:]
        ]

    with_the_defaults = requests_of_two_messages()
    limit_calls(monkeypatch, 1)
    limit_results(monkeypatch, 1)
    assert requests_of_two_messages() == with_the_defaults
    assert [r.offered_tools() for r in stand_in.message_requests()] == [[]] * 4
