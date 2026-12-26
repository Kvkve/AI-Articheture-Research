# Tests of the stream of an answer in which the model is called several times,
# because it asked for a tool. When the runtime tries one of these calls again,
# a reader must drop only what that call gave, so the stream says where each
# call after the first begins. The tests run the whole application with the
# real agent module and the real runtime against the stand-in for the model
# provider.
from collections.abc import Callable, Iterator, Sequence
from typing import Any

import pytest
from conftest import SavedUser, start_conversation
from fastapi.testclient import TestClient
from model_stand_in import ModelStandIn
from test_agent_tools import NoteTool
from test_send_message import END, reasoning, send, text

from app.agent import Agent
from app.agent_tool import AgentTool
from app.config import Settings
from app.main import app

START_STEP = {"type": "start-step"}
RESET_STEP = {"type": "reset-step"}


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch, model_key: str) -> Iterator[TestClient]:
    # Takes the place of the client of conftest.py. The product gives its agent
    # no tool, so here the start-up of the application makes one with a tool.
    def agent_with_a_tool(settings: Settings, tools: Sequence[AgentTool[Any]]) -> Agent:
        return Agent(settings, [*tools, NoteTool().tool])

    monkeypatch.setattr("app.main.Agent", agent_with_a_tool)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def stream_of_one_answer(
    client: TestClient,
    add_user: Callable[[str], SavedUser],
    sign_in: Callable[[SavedUser], str],
) -> Callable[[], list[dict[str, Any]]]:
    # The test plans the answers of the model first and then calls this.
    def ask() -> list[dict[str, Any]]:
        token = sign_in(add_user("alice"))
        conversation_id = start_conversation(client, token)["id"]
        return send(client, token, conversation_id, "Which word?")

    return ask


def ask_for_a_note(stand_in: ModelStandIn, first_text: str) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text=first_text)


def test_a_start_step_comes_between_two_calls_and_not_before_the_first(
    stand_in: ModelStandIn, stream_of_one_answer: Callable[[], list[dict[str, Any]]]
) -> None:
    ask_for_a_note(stand_in, "Let me look. ")
    stand_in.answer("The word ", "is maple.", reasoning=["The note ", "says it."])

    assert stream_of_one_answer() == [
        text("Let me look. "),
        START_STEP,
        reasoning("The note "),
        reasoning("says it."),
        text("The word "),
        text("is maple."),
        END,
    ]


def test_a_second_call_that_breaks_off_is_reset_with_no_start_step_of_its_own(
    stand_in: ModelStandIn, stream_of_one_answer: Callable[[], list[dict[str, Any]]]
) -> None:
    ask_for_a_note(stand_in, "Let me look. ")
    stand_in.answer_and_break_off("A word ", "is ", "never sent", break_after=2)
    stand_in.answer("The word ", "is maple.")

    assert stream_of_one_answer() == [
        text("Let me look. "),
        START_STEP,
        text("A word "),
        text("is "),
        RESET_STEP,
        text("The word "),
        text("is maple."),
        END,
    ]


@pytest.mark.parametrize("status", [500, 429])
def test_a_second_call_that_fails_before_any_piece_is_reset_after_its_start_step(
    stand_in: ModelStandIn,
    stream_of_one_answer: Callable[[], list[dict[str, Any]]],
    status: int,
) -> None:
    ask_for_a_note(stand_in, "Let me look. ")
    stand_in.fail(status)
    stand_in.answer("The word ", "is maple.")

    # The start-step comes first, so the reset leaves the first text alone.
    assert stream_of_one_answer() == [
        text("Let me look. "),
        START_STEP,
        RESET_STEP,
        text("The word "),
        text("is maple."),
        END,
    ]


def test_three_calls_give_two_start_steps(
    stand_in: ModelStandIn, stream_of_one_answer: Callable[[], list[dict[str, Any]]]
) -> None:
    ask_for_a_note(stand_in, "Let me look. ")
    ask_for_a_note(stand_in, "Once more. ")
    stand_in.answer("Maple.")

    assert stream_of_one_answer() == [
        text("Let me look. "),
        START_STEP,
        text("Once more. "),
        START_STEP,
        text("Maple."),
        END,
    ]


@pytest.mark.parametrize("tried_again", [False, True], ids=["at once", "tried again"])
def test_an_answer_with_one_call_of_the_model_has_no_start_step(
    stand_in: ModelStandIn,
    stream_of_one_answer: Callable[[], list[dict[str, Any]]],
    tried_again: bool,
) -> None:
    if tried_again:
        stand_in.answer_and_break_off("A word ", "never sent", break_after=1)
    stand_in.answer("Maple.")

    given_up = [text("A word "), RESET_STEP] if tried_again else []
    assert stream_of_one_answer() == [*given_up, text("Maple."), END]
