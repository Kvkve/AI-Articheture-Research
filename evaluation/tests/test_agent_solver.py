# Tests of the solver inside Inspect. They run the real agent module, the real
# SDK and its runtime against the stand-in for the model provider.
import asyncio
from collections.abc import Callable
from pathlib import Path

import pytest
from inspect_ai import Task, eval_async
from inspect_ai.dataset import Sample
from inspect_ai.log import EvalSample
from model_stand_in import ModelStandIn, Usage
from note_tool import NOTE_TOOL

from app.agent import Agent, AgentError, AnswerPiece, HistoryMessage
from app.config import Settings
from runner.agent_solver import AnswerText, ask_the_agent
from runner.product_agent import make_agent

# Far more than the runtime needs to send a request and get the first piece, so
# that a slow machine passes too.
TIME_LIMIT_SECONDS = 10

# How long to wait for the stand-in to see that the connection has closed. Only
# reached when the test fails.
STAND_IN_WAIT_SECONDS = 10.0


async def ask(agent: Agent, *questions: str, time_limit: int = 60) -> list[EvalSample]:
    dataset = [Sample(id=question, input=question) for question in questions]
    [log] = await eval_async(
        Task(dataset=dataset, solver=ask_the_agent(agent, "a-model")),
        model=None,
        max_samples=1,
        fail_on_error=False,
        time_limit=time_limit,
        ctl_server=False,
        log_realtime=False,
    )
    assert log.status == "success"
    assert log.samples is not None
    return log.samples


def ask_new_agent(
    settings: Settings, folder: Path, *questions: str, time_limit: int = 60
) -> list[EvalSample]:
    async def steps() -> list[EvalSample]:
        agent = make_agent(settings, folder, [NOTE_TOOL])
        await agent.start()
        try:
            return await ask(agent, *questions, time_limit=time_limit)
        finally:
            await agent.stop()

    return asyncio.run(steps())


@pytest.fixture(autouse=True)
def log_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("INSPECT_LOG_DIR", str(tmp_path / "logs"))


def test_the_log_holds_what_an_answer_with_a_tool_call_used(
    stand_in: ModelStandIn, settings: Settings, tmp_path: Path
) -> None:
    stand_in.ask_for_tool(
        "read_note",
        {"name": "trees"},
        text="Let me look. ",
        usage=Usage(input_tokens=1000, output_tokens=20, cache_read_input_tokens=40),
    )
    stand_in.answer(
        "The word ", "is maple.", usage=Usage(input_tokens=1100, output_tokens=6)
    )

    [sample] = ask_new_agent(settings, tmp_path, "Which word?")

    assert sample.error is None
    assert sample.limit is None
    assert sample.output.completion == "Let me look. The word is maple."
    report = sample.metadata["answer_report"]
    assert report["tool_calls"] == [
        {
            "name": "read_note",
            "arguments": {"name": "trees"},
            "worked": True,
            "outcome": "worked",
            "results_found": None,
            "result_error": None,
        }
    ]
    assert report["model_requests"] == 2
    assert [tokens["input"] for tokens in report["tokens_of_each_request"]] == [
        1040,
        1100,
    ]
    assert report["tokens"]["input"] == 2140
    assert report["tokens"]["output"] == 26
    first_text = sample.metadata["seconds_until_first_text"]
    assert 0 < first_text < sample.metadata["seconds_until_end"]
    assert sample.metadata["attempts_given_up"] == 0
    assert sample.metadata["documents_found"] == []
    assert sample.metadata["documents_read"] == []


def test_an_answer_that_fails_has_its_error_and_the_next_question_runs(
    stand_in: ModelStandIn, settings: Settings, tmp_path: Path
) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text="Let me look.")
    stand_in.fail(400)
    stand_in.answer("Fine.")

    failed, answered = ask_new_agent(settings, tmp_path, "One?", "Two?")

    assert failed.error is not None
    assert "ModelProviderError" in failed.error.message
    # What came before the error is kept.
    assert failed.output.completion == "Let me look."
    assert failed.metadata["answer_report"]["model_requests"] == 2
    assert failed.metadata["seconds_until_end"] > 0
    assert answered.error is None
    assert answered.output.completion == "Fine."


def test_an_answer_that_fails_before_any_text_has_no_time_of_the_first_text(
    stand_in: ModelStandIn, settings: Settings, tmp_path: Path
) -> None:
    stand_in.fail(400)

    [sample] = ask_new_agent(settings, tmp_path, "One?")

    assert sample.error is not None
    assert sample.output.completion == ""
    assert sample.metadata["seconds_until_first_text"] is None


@pytest.mark.parametrize("step", ["start_conversation", "begin_answer"])
def test_a_question_that_fails_before_its_answer_begins_has_the_same_keys(
    stand_in: ModelStandIn,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    step: str,
) -> None:
    stand_in.answer("Fine.")
    real_step = getattr(Agent, step)

    async def fail_one_time(*arguments: object) -> object:
        monkeypatch.setattr(Agent, step, real_step)
        raise AgentError("The answer did not begin.")

    monkeypatch.setattr(Agent, step, fail_one_time)

    failed, answered = ask_new_agent(settings, tmp_path, "One?", "Two?")

    assert failed.error is not None
    assert "The answer did not begin." in failed.error.message
    assert failed.output.completion == ""
    assert failed.metadata == {
        "answer_report": None,
        "seconds_until_first_text": None,
        "seconds_until_end": None,
        "attempts_given_up": 0,
        "documents_found": [],
        "documents_read": [],
        "texts_before_a_tool_call": 0,
    }
    assert answered.output.completion == "Fine."
    assert answered.metadata.keys() == failed.metadata.keys()


def test_a_question_that_reaches_the_time_limit_keeps_what_it_has(
    stand_in: ModelStandIn, settings: Settings, tmp_path: Path
) -> None:
    held = stand_in.answer_and_hold("Half of ", "it.", hold_after=1)
    stand_in.answer("Fine.")

    stopped, answered = ask_new_agent(
        settings, tmp_path, "One?", "Two?", time_limit=TIME_LIMIT_SECONDS
    )

    assert stopped.limit is not None
    assert stopped.limit.type == "time"
    assert stopped.error is None
    assert stopped.output.completion == "Half of "
    assert stopped.metadata["answer_report"]["tool_calls"] == []
    assert stopped.metadata["seconds_until_first_text"] < TIME_LIMIT_SECONDS
    # The limit also counts the time before the answer begins, and this value
    # does not. So it is a little less than the limit.
    assert stopped.metadata["seconds_until_end"] >= TIME_LIMIT_SECONDS / 2
    # The agent module has stopped the model.
    assert held.connection_closed_early.wait(STAND_IN_WAIT_SECONDS)
    assert answered.limit is None
    assert answered.output.completion == "Fine."


def test_each_question_has_a_conversation_of_its_own(
    stand_in: ModelStandIn, settings: Settings, tmp_path: Path
) -> None:
    stand_in.answer("A.")
    stand_in.answer("B.")
    stand_in.answer("C.")

    samples = ask_new_agent(settings, tmp_path, "First?", "Second?", "Third?")

    assert [sample.output.completion for sample in samples] == ["A.", "B.", "C."]
    requests = stand_in.message_requests()
    for request, question in zip(
        requests, ["First?", "Second?", "Third?"], strict=True
    ):
        [(role, text)] = request.message_texts()
        assert role == "user"
        assert question in text


class AgentThatRemembers(Agent):
    """Keeps the id of its last conversation, so that a test can read it back."""

    async def start_conversation(self) -> str:
        self.last_conversation_id = await super().start_conversation()
        return self.last_conversation_id


def plan_a_text_before_a_tool_call(stand_in: ModelStandIn) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text="Let me look. ")
    stand_in.answer("The word ", "is maple.")


def plan_a_first_call_that_is_tried_again(stand_in: ModelStandIn) -> None:
    stand_in.answer_and_break_off("The sky ", "is ", "never sent", break_after=2)
    stand_in.answer("The sea ", "is blue.")


def plan_a_later_call_that_is_tried_again(stand_in: ModelStandIn) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text="Let me look. ")
    stand_in.answer_and_break_off("The word ", "never sent", break_after=1)
    stand_in.answer("It is ", "maple.")


def plan_a_call_that_is_cut_at_the_token_limit(stand_in: ModelStandIn) -> None:
    stand_in.answer_cut_at_the_token_limit("The word ")
    stand_in.answer("is maple.")


@pytest.mark.parametrize(
    ("plan", "attempts_given_up"),
    [
        (plan_a_text_before_a_tool_call, 0),
        (plan_a_first_call_that_is_tried_again, 1),
        (plan_a_later_call_that_is_tried_again, 1),
        (plan_a_call_that_is_cut_at_the_token_limit, 0),
    ],
)
def test_the_text_of_an_answer_is_that_of_the_history(
    stand_in: ModelStandIn,
    settings: Settings,
    plan: Callable[[ModelStandIn], None],
    attempts_given_up: int,
) -> None:
    plan(stand_in)

    async def steps() -> tuple[EvalSample, list[HistoryMessage]]:
        agent = AgentThatRemembers(settings, [NOTE_TOOL])
        await agent.start()
        try:
            [sample] = await ask(agent, "Which word?")
            return sample, await agent.read_history(agent.last_conversation_id)
        finally:
            await agent.stop()

    sample, history = asyncio.run(steps())

    # The history has one message for each call of the model that has text.
    answers = [message.text for message in history if message.role == "assistant"]
    assert answers
    assert sample.output.completion == "".join(answers)
    assert sample.metadata["attempts_given_up"] == attempts_given_up


def test_a_given_up_attempt_voids_only_the_pieces_of_its_call() -> None:
    text = AnswerText()
    for piece in [
        AnswerPiece(kind="reasoning", text="Hm."),
        AnswerPiece(kind="text", text="Kept. "),
        AnswerPiece(kind="further_model_call", text=""),
        AnswerPiece(kind="text", text="Void."),
        AnswerPiece(kind="attempt_given_up", text=""),
        AnswerPiece(kind="text", text="New."),
    ]:
        text.take(piece)

    assert text.joined() == "Kept. New."
