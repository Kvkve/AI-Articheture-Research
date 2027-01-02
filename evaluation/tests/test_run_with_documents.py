# Tests of a run whose agent has an index of documents. The agent runs against
# the stand-in for the model provider, over a few documents of the tests.
import asyncio
import json
from pathlib import Path

import pytest
from index_for_tests import build_index_of
from inspect_ai.log import EvalLog, EvalSample
from model_stand_in import ModelStandIn
from test_agent_solver import TIME_LIMIT_SECONDS, ask
from test_run_questions import kept_log, run

from app.config import Settings
from app.knowledge_tools import product_tools
from runner.config import EvaluationSettings
from runner.product_agent import make_agent
from runner.run_questions import Choice, main

# Words that stand in the documents only, so that a search of the log for them
# finds a result that got into it.
TEXT_OF_D1 = "The walnut bridge is closed."
TITLE_OF_D1 = "Notes on the pelican"


@pytest.fixture
def index_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    index_file = build_index_of(
        tmp_path,
        {
            "wiki/d1__a.txt": f"{TITLE_OF_D1}\n{TEXT_OF_D1}",
            "wiki/d2__b.txt": "Second\nThe bridge is far from here, on another road.",
            "wiki/d3__c.txt": "Third\nThe river is high.",
        },
    )
    monkeypatch.setenv("POC_DOCUMENT_INDEX_FILE", str(index_file))
    return index_file


@pytest.fixture
def question_on_d1(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # One question that names two documents.
    question = {
        "question_id": "one",
        "question": "Is it closed?",
        "gold_answer": "Yes.",
        "question_type": "basic",
        "source_types": ["wiki"],
        "expected_doc_ids": ["d1", "d3"],
        "answer_facts": ["It is closed."],
        "project": None,
    }
    file = tmp_path / "questions.jsonl"
    file.write_text(json.dumps(question), encoding="utf-8")
    monkeypatch.setenv("EVALUATION_QUESTIONS_FILE", str(file))


def the_sample(log: EvalLog) -> EvalSample:
    assert log.samples is not None
    [sample] = log.samples
    return sample


@pytest.mark.usefixtures("question_on_d1", "model_key")
def test_a_run_records_the_documents_and_no_text_of_a_result(
    stand_in: ModelStandIn, index_file: Path, tmp_path: Path
) -> None:
    stand_in.ask_for_tool("search", {"query": "bridge"})
    stand_in.ask_for_tool("read_document", {"id": "none"})
    stand_in.ask_for_tool("read_document", {"id": "d1"})
    stand_in.ask_for_tool("search", {"query": "river bridge"})
    stand_in.ask_for_tool("read_document", {"id": "d1"})
    stand_in.answer("Yes, it is.")

    assert main(["--number", "1", "--no-judge", "--document-set", "few"]) == 0

    # The agent got the texts, so the test looks for the right words below.
    assert "walnut" in stand_in.message_requests()[-1].all_text()
    log = kept_log(tmp_path)
    sample = the_sample(log)
    assert sample.metadata["documents_found"][:2] == ["d1", "d2"]
    assert sorted(sample.metadata["documents_found"]) == ["d1", "d2", "d3"]
    assert sample.metadata["documents_read"] == ["d1"]
    assert sample.scores is not None
    assert sample.scores["document_recall"].value == 0.5
    assert sample.metadata["answer_report"]["tool_calls"][:2] == [
        {
            "name": "search",
            "arguments": {"query": "bridge"},
            "worked": True,
            "outcome": "worked",
            "results_found": 2,
            "result_error": None,
        },
        {
            "name": "read_document",
            "arguments": {"id": "none"},
            "worked": True,
            "outcome": "worked",
            "results_found": None,
            "result_error": "unknown_id",
        },
    ]
    whole_log = log.model_dump_json()
    for word in ("walnut", "pelican", "next_start_index", "No document has this id"):
        assert word not in whole_log

    assert log.eval.metadata is not None
    assert log.eval.metadata["document_set"] == "few"
    assert log.eval.metadata["documents_in_the_index"] == 3
    logged = log.eval.metadata["settings"]
    assert logged["document_index_file"] == str(index_file)
    assert logged["most_search_results"] == 10
    assert logged["search_excerpt_words"] == 64
    assert logged["most_search_words"] == 32
    assert logged["longest_search_query_characters"] == 1_000
    # The prompt that the agent really got.
    first_request = stand_in.message_requests()[0]
    assert logged["system_prompt"] == first_request.system_prompt()
    assert "`read_document`" in logged["system_prompt"]
    assert first_request.offered_tools() == ["search", "read_document"]


@pytest.mark.usefixtures("stand_in")
def test_with_no_index_the_log_gives_no_number_of_documents(
    settings: Settings, evaluation_settings: EvaluationSettings, tmp_path: Path
) -> None:
    run(settings, evaluation_settings, Choice(number=1))

    metadata = kept_log(tmp_path).eval.metadata
    assert metadata is not None
    assert metadata["documents_in_the_index"] is None


@pytest.mark.usefixtures("index_file", "model_key")
@pytest.mark.parametrize("end", ["failed", "stopped"])
def test_an_answer_that_did_not_finish_keeps_its_documents(
    stand_in: ModelStandIn,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    end: str,
) -> None:
    monkeypatch.setenv("INSPECT_LOG_DIR", str(tmp_path / "logs"))
    stand_in.ask_for_tool("search", {"query": "river"})
    stand_in.ask_for_tool("read_document", {"id": "d3"})
    if end == "failed":
        stand_in.fail(400)
    else:
        stand_in.answer_and_hold("Half of ", "it.", hold_after=1)

    async def steps() -> list[EvalSample]:
        settings = Settings()
        agent = make_agent(settings, tmp_path / "sessions", product_tools(settings))
        await agent.start()
        try:
            return await ask(agent, "One?", time_limit=TIME_LIMIT_SECONDS)
        finally:
            await agent.stop()

    [sample] = asyncio.run(steps())

    assert (sample.error is not None) == (end == "failed")
    assert (sample.limit is not None) == (end == "stopped")
    assert sample.metadata["documents_found"] == ["d3"]
    assert sample.metadata["documents_read"] == ["d3"]


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("no file", "but no file is there"),
        ("no index", "which is no index of documents"),
        ("too small a limit", "POC_LONGEST_TOOL_RESULT_CHARACTERS must be at least"),
    ],
)
def test_an_index_that_cannot_work_ends_the_command(
    stand_in: ModelStandIn,
    index_file: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    case: str,
    reason: str,
) -> None:
    if case == "too small a limit":
        monkeypatch.setenv("POC_LONGEST_TOOL_RESULT_CHARACTERS", "20")
    else:
        index_file.unlink()
        if case == "no index":
            index_file.write_text("")

    assert main(["--number", "1", "--no-judge", "--document-set", "few"]) == 1

    assert reason in capsys.readouterr().err
    assert stand_in.message_requests() == []
    assert not (tmp_path / "logs").exists()
    assert not (tmp_path / "runs").exists()


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize(
    ("index_is_named", "document_set", "reason"),
    [
        (True, [], "A run with no knowledge must have no index"),
        (
            True,
            ["--document-set", "none"],
            "A run with no knowledge must have no index",
        ),
        (False, ["--document-set", "few"], "needs the index of that set"),
    ],
    ids=["an index and no set", "an index and none", "a set and no index"],
)
def test_a_set_and_an_index_that_do_not_go_together_end_the_command(
    stand_in: ModelStandIn,
    index_file: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    index_is_named: bool,
    document_set: list[str],
    reason: str,
) -> None:
    # The index itself is good, so only the guard can end the command.
    if not index_is_named:
        monkeypatch.delenv("POC_DOCUMENT_INDEX_FILE")

    assert main(["--number", "1", "--no-judge", *document_set]) == 1

    [line] = capsys.readouterr().err.splitlines()
    assert reason in line
    assert "--document-set" in line
    assert "POC_DOCUMENT_INDEX_FILE" in line
    assert stand_in.message_requests() == []
    assert not (tmp_path / "logs").exists()
    assert not (tmp_path / "runs").exists()
