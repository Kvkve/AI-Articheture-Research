# Tests of what the log of a run keeps of each tool call, and of the count of texts
# before a tool call. But for those of the short form alone, they run the real agent
# module, the real SDK and its runtime against the stand-in for the model provider,
# with the two tools of the product over a few documents of the tests.
import asyncio
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from index_for_tests import build_index_of
from inspect_ai.log import EvalSample
from model_stand_in import ModelStandIn
from note_tool import NOTE_TOOL, NoteArguments
from test_agent_solver import TIME_LIMIT_SECONDS, ask
from test_run_questions import kept_log

from app.agent import (
    TOOL_CALL_REFUSED_TEXT,
    TOOL_FAILED_TEXT,
    Agent,
    AgentError,
    ReportedToolCall,
)
from app.agent_tool import AgentTool
from app.config import Settings
from app.knowledge_tools import (
    ERROR_TEXTS,
    READ_DOCUMENT,
    SEARCH,
    UNKNOWN_ID,
    DocumentPart,
    SearchResults,
    ToolError,
    as_json,
    product_tools,
)
from runner.agent_solver import ERROR_NAMES, short_form_of
from runner.product_agent import make_agent


async def fail(arguments: NoteArguments) -> str:
    raise RuntimeError(f"The shelf of {arguments.name} is locked.")


async def never_end(arguments: NoteArguments) -> str:
    await asyncio.Event().wait()
    return "Never given."


FAILING_TOOL = AgentTool("fail", "Always fails.", NoteArguments, fail)
ENDLESS_TOOL = AgentTool("wait", "Never ends.", NoteArguments, never_end)


@pytest.fixture(autouse=True)
def documents(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    index_file = build_index_of(
        tmp_path,
        {
            "wiki/d1__a.txt": "Notes on the pelican\nThe walnut bridge is closed.",
            "wiki/d2__b.txt": "Second\nThe bridge is far from here.",
        },
    )
    monkeypatch.setenv("POC_DOCUMENT_INDEX_FILE", str(index_file))
    monkeypatch.setenv("INSPECT_LOG_DIR", str(tmp_path / "logs"))


def ask_agent_with_tools(
    tmp_path: Path, *questions: str, time_limit: int = 60
) -> list[EvalSample]:
    async def steps() -> list[EvalSample]:
        settings = Settings()
        tools: list[AgentTool[Any]] = [*product_tools(settings), NOTE_TOOL]
        tools += [FAILING_TOOL, ENDLESS_TOOL]
        agent = make_agent(settings, tmp_path / "sessions", tools)
        await agent.start()
        try:
            return await ask(agent, *questions, time_limit=time_limit)
        finally:
            await agent.stop()

    return asyncio.run(steps())


def logged(
    name: str,
    arguments: dict[str, Any],
    worked: bool | None,
    outcome: str,
    results_found: int | None = None,
    result_error: str | None = None,
) -> dict[str, Any]:
    return {
        "name": name,
        "arguments": arguments,
        "worked": worked,
        "outcome": outcome,
        "results_found": results_found,
        "result_error": result_error,
    }


@pytest.mark.usefixtures("model_key")
def test_the_log_has_a_short_form_of_each_result_and_no_text_of_it(
    stand_in: ModelStandIn, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("POC_MOST_TOOL_CALLS_PER_ANSWER", "7")
    calls: list[tuple[str, dict[str, Any]]] = [
        ("search", {"query": "bridge"}),
        ("search", {"query": "zebra"}),
        ("read_document", {"id": "none"}),
        ("read_document", {"id": "d1"}),
        ("fail", {"name": "trees"}),
        ("read_document", {"id": "d1", "start_index": -1}),
        ("read_plan", {"name": "trees"}),
        ("search", {"query": "pier"}),
    ]
    for name, arguments in calls:
        stand_in.ask_for_tool(name, arguments)
    stand_in.answer("It is closed.")

    [sample] = ask_agent_with_tools(tmp_path, "Is it closed?")

    assert sample.error is None
    assert sample.output.completion == "It is closed."
    log = kept_log(tmp_path)
    assert log.samples is not None
    assert log.samples[0].metadata["answer_report"]["tool_calls"] == [
        logged(*calls[0], True, "worked", results_found=2),
        logged(*calls[1], True, "worked", results_found=0),
        logged(*calls[2], True, "worked", result_error="unknown_id"),
        logged(*calls[3], True, "worked"),
        logged(*calls[4], False, "function_failed"),
        logged(*calls[5], False, "other_reason"),
        logged(*calls[6], False, "other_reason"),
        logged(*calls[7], False, "refused_at_the_limit"),
    ]
    # The model got each of these texts, and the file holds none of them.
    sent_to_the_model = stand_in.message_requests()[-1].all_text()
    whole_log = log.model_dump_json()
    for text in (
        "walnut",
        "pelican",
        "next_start_index",
        UNKNOWN_ID,
        TOOL_FAILED_TEXT,
        "Invalid tool arguments",
        "does not exist",
        "Denied by preToolUse hook",
        TOOL_CALL_REFUSED_TEXT,
    ):
        assert text in sent_to_the_model
        assert text not in whole_log


@pytest.mark.usefixtures("model_key")
def test_every_end_of_an_answer_leaves_the_same_fields(
    stand_in: ModelStandIn, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    look = {"query": "bridge"}
    stand_in.ask_for_tool("search", look, text="Let me look.")
    stand_in.answer("It is closed.")
    stand_in.ask_for_tool("search", look, text="Let me look.")
    stand_in.fail(400)
    stand_in.ask_for_tool("search", look, text="Let me look.")
    stand_in.ask_for_tool("wait", {"name": "trees"})
    real_begin = Agent.begin_answer

    async def begin(agent: Agent, conversation_id: str, text: str) -> Any:
        if text == "Never begun?":
            raise AgentError("The answer did not begin.")
        return await real_begin(agent, conversation_id, text)

    monkeypatch.setattr(Agent, "begin_answer", begin)

    questions = ("Good?", "Failed?", "Stopped?", "Never begun?")
    samples = ask_agent_with_tools(tmp_path, *questions, time_limit=TIME_LIMIT_SECONDS)
    # Inspect gives them in the order of their ids.
    by_id = {sample.id: sample for sample in samples}
    good, failed, stopped, not_begun = [by_id[question] for question in questions]

    assert good.error is None
    assert failed.error is not None
    assert stopped.limit is not None
    assert not_begun.error is not None
    for sample in (failed, stopped, not_begun):
        assert sample.metadata.keys() == good.metadata.keys()
    search = logged("search", look, True, "worked", results_found=2)
    for sample in (good, failed):
        assert sample.metadata["answer_report"]["tool_calls"] == [search]
    # The call that had not ended when the answer did.
    assert stopped.metadata["answer_report"]["tool_calls"] == [
        search,
        logged("wait", {"name": "trees"}, None, "not_ended"),
    ]
    assert not_begun.metadata["answer_report"] is None
    texts = [
        sample.metadata["texts_before_a_tool_call"]
        for sample in (good, failed, stopped, not_begun)
    ]
    assert texts == [1, 1, 1, 0]


def plan_a_text_and_then_a_tool(stand_in: ModelStandIn) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text="Let me look.")
    stand_in.answer("Maple.")


def plan_a_tool_with_no_text(stand_in: ModelStandIn) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"})
    stand_in.answer("Maple.")


def plan_a_tool_after_white_space(stand_in: ModelStandIn) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text=" \n")
    stand_in.answer("Maple.")


def plan_two_tools_with_a_text_before_each(stand_in: ModelStandIn) -> None:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, text="Let me look.")
    stand_in.ask_for_tool("read_note", {"name": "birds"}, text="And once more.")
    stand_in.answer("Maple.")


def plan_an_attempt_with_a_text_that_is_given_up(stand_in: ModelStandIn) -> None:
    stand_in.ask_for_tool_and_break_off(
        "read_note", {"name": "trees"}, text="Let me look."
    )
    stand_in.ask_for_tool("read_note", {"name": "trees"})
    stand_in.answer("Maple.")


def plan_a_text_that_is_cut_at_the_token_limit(stand_in: ModelStandIn) -> None:
    stand_in.answer_cut_at_the_token_limit("The word ")
    stand_in.answer("is maple.")


def plan_more_calls_than_the_turns_allow(stand_in: ModelStandIn) -> None:
    # With a limit of one tool call, an answer has three turns.
    for text in ("One.", "Two.", "Three."):
        stand_in.ask_for_tool("read_note", {"name": "trees"}, text=text)


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize(
    ("plan", "texts"),
    [
        (plan_a_text_and_then_a_tool, 1),
        (plan_a_tool_with_no_text, 0),
        (plan_a_tool_after_white_space, 0),
        (plan_two_tools_with_a_text_before_each, 2),
        (plan_an_attempt_with_a_text_that_is_given_up, 0),
        # A known limit: no tool was asked for here.
        (plan_a_text_that_is_cut_at_the_token_limit, 1),
        # A known limit: no further call followed the third text.
        (plan_more_calls_than_the_turns_allow, 2),
    ],
)
def test_the_texts_before_a_tool_call_are_counted(
    stand_in: ModelStandIn,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    plan: Callable[[ModelStandIn], None],
    texts: int,
) -> None:
    if plan is plan_more_calls_than_the_turns_allow:
        monkeypatch.setenv("POC_MOST_TOOL_CALLS_PER_ANSWER", "1")
    plan(stand_in)

    [sample] = ask_agent_with_tools(tmp_path, "Which word?")

    assert sample.metadata["texts_before_a_tool_call"] == texts


def test_each_error_text_of_the_tools_has_a_name_of_its_own() -> None:
    # Fails when the product gets an error text that has no name here.
    assert set(ERROR_NAMES) == set(ERROR_TEXTS)
    assert len(set(ERROR_NAMES.values())) == len(ERROR_TEXTS)
    for tool in (SEARCH, READ_DOCUMENT):
        for text in ERROR_TEXTS:
            call = ReportedToolCall(tool, {}, True, as_json(ToolError(error=text)))
            assert short_form_of(call) == {
                "outcome": "worked",
                "results_found": None,
                "result_error": ERROR_NAMES[text],
            }


def test_an_error_text_with_no_name_is_logged_by_a_fixed_name() -> None:
    result = as_json(ToolError(error="The walnut bridge is closed."))

    form = short_form_of(ReportedToolCall(SEARCH, {}, True, result))

    assert form["result_error"] == "error_with_no_name"
    assert "error_with_no_name" not in ERROR_NAMES.values()


@pytest.mark.parametrize(
    ("name", "worked", "result", "outcome"),
    [
        ("read_note", True, "The note trees says: maple.", "worked"),
        (SEARCH, True, "No JSON.", "worked"),
        (SEARCH, True, None, "worked"),
        (SEARCH, False, None, "other_reason"),
        (SEARCH, None, None, "not_ended"),
    ],
)
def test_a_result_of_no_known_shape_gives_no_number_and_no_error(
    name: str, worked: bool | None, result: str | None, outcome: str
) -> None:
    assert short_form_of(ReportedToolCall(name, {}, worked, result)) == {
        "outcome": outcome,
        "results_found": None,
        "result_error": None,
    }


def test_a_document_that_holds_the_fixed_texts_is_no_failed_call() -> None:
    text = f"{TOOL_CALL_REFUSED_TEXT} {TOOL_FAILED_TEXT} {UNKNOWN_ID}"
    part = DocumentPart(
        id="d1", title="A", source_type="wiki", text=text, next_start_index=None
    )
    for result in (part, SearchResults(results=[])):
        call = ReportedToolCall(READ_DOCUMENT, {}, True, as_json(result))
        assert short_form_of(call) == {
            "outcome": "worked",
            "results_found": None,
            "result_error": None,
        }
