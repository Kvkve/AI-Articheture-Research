# Tests of the two tables that read what the agent did: what it did with its tools,
# and where the answers that are judged wrong went wrong. But for one, the logs are
# made up: the reports come from the test and the judges are "mockllm".
from pathlib import Path
from typing import Any

import pytest
from inspect_ai.dataset import Sample
from inspect_ai.log import EvalError, write_eval_log
from model_stand_in import ModelStandIn
from test_scorers import (
    ALIGNED,
    NO_VERDICT,
    NOT_ALIGNED,
    PlannedJudge,
    question,
    score_all,
)
from test_show_tables import Replies, make_log, printed_by
from test_tool_calls_in_the_log import ask_agent_with_tools

from app.agent import TooManyTurnsError
from runner.config import EvaluationSettings
from runner.run_controls import run_controls
from runner.score_again import read_log
from runner.scorers import correctness, document_recall

NOTHING_FOUND = {"name": "search", "results_found": 0}
SEARCH_THAT_FOUND = {"name": "search", "results_found": 2}
READ = {"name": "read_document"}
REFUSED = {"name": "search", "worked": False, "outcome": "refused_at_the_limit"}
FAILED = {"name": "search", "worked": False, "outcome": "function_failed"}
ALL_WRONG: Replies = {"": NOT_ALIGNED}


def with_error(tool: str, error: str) -> dict[str, Any]:
    return {"name": tool, "result_error": error}


def answered(
    name: str,
    *calls: dict[str, Any],
    texts: int = 0,
    listed: str = "",
    found: str = "",
    read: str = "",
    in_set: str | None = "first",
    **metadata: Any,
) -> Sample:
    """A question with what the solver keeps. The documents are given as words."""
    usual = {
        "arguments": {"name": "trees"},
        "worked": True,
        "outcome": "worked",
        "results_found": None,
        "result_error": None,
    }
    return question(
        name,
        **{
            "answer_report": {"tool_calls": [{**usual, **call} for call in calls]},
            "texts_before_a_tool_call": texts,
            "expected_doc_ids": listed.split(),
            "documents_found": found.split(),
            "documents_read": read.split(),
            "project": None if in_set is None else {"set": in_set},
            **metadata,
        },
    )


def without_an_answer(sample: Sample) -> Sample:
    # The solver of the tests fails for it, so no judge is asked about it.
    assert sample.metadata is not None
    del sample.metadata["made_up_answer"]
    return sample


def not_begun(name: str, **metadata: Any) -> Sample:
    return without_an_answer(answered(name, answer_report=None, **metadata))


def without_the_new_fields(sample: Sample) -> Sample:
    """The question as a log from before these fields holds it."""
    assert sample.metadata is not None
    del sample.metadata["texts_before_a_tool_call"]
    for call in (sample.metadata["answer_report"] or {"tool_calls": []})["tool_calls"]:
        for field in ("outcome", "results_found", "result_error"):
            del call[field]
    return sample


def log_of(tmp_path: Path, *questions: Sample, runs: int = 1) -> Path:
    log = score_all(tmp_path, document_recall(), *questions, runs=runs)
    return Path(log.location)


def table_of_tools(log_file: Path, capsys: pytest.CaptureFixture[str]) -> str:
    printed = printed_by(log_file, capsys)
    return printed.split("== What the agent did with its tools\n")[1].split("\n== ")[0]


def split(log_file: Path, capsys: pytest.CaptureFixture[str]) -> str:
    return printed_by(log_file, capsys).split("went wrong\n")[1]


def test_the_figures_of_each_answer(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = log_of(
        tmp_path,
        # A call that failed in another way is no refused call.
        answered("a", FAILED, SEARCH_THAT_FOUND, READ, REFUSED, REFUSED, texts=2),
        answered("b", SEARCH_THAT_FOUND, texts=1),
        answered("c"),
        not_begun("d"),
        without_an_answer(answered("e", READ, READ, REFUSED)),
    )
    log = read_log(log_file)
    assert log.samples is not None
    log.samples[-1].error = EvalError(
        message=repr(TooManyTurnsError("The answer used up its turns.")),
        traceback="",
        traceback_ansi="",
    )
    write_eval_log(log, log_file)

    printed = table_of_tools(log_file, capsys)
    assert printed.startswith(
        "question run tool calls refused calls texts before a tool call turns used up\n"
        "a 1 5 2 2 no\n"
        "b 1 1 0 1 no\n"
        "c 1 0 0 0 no\n"
        "d 1 - - 0 no\n"
        "e 1 3 1 0 yes\n"
        "Answers that began: 4. Left out of the figures on tool calls: 1\n"
        "Tool calls of an answer: median 2, most 5\n"
        "Answers that used up their turns: 1\n"
        "Answers with a refused call: 2\n"
        "Texts before a tool call: 3, in 2 answers\n"
    )


def test_each_run_of_a_question_is_a_row(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = log_of(tmp_path, answered("a", NOTHING_FOUND, READ), runs=2)

    printed = table_of_tools(log_file, capsys)
    assert "a 1 2 0 0 no\na 2 2 0 0 no\n" in printed
    assert "a 1 1 no result a read\na 2 1 no result a read\n" in printed


def test_what_the_next_call_was(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = log_of(
        tmp_path,
        answered("a", NOTHING_FOUND, NOTHING_FOUND, READ),
        # The first call of the next answer does not follow the last one here.
        answered("b", SEARCH_THAT_FOUND, NOTHING_FOUND),
        answered(
            "c",
            with_error("read_document", "unknown_id"),
            SEARCH_THAT_FOUND,
            with_error("read_document", "unknown_id"),
            READ,
            with_error("search", "query_too_long"),
        ),
        # A call that did not work is a next call too.
        answered("d", NOTHING_FOUND, {**REFUSED}),
        answered("e", NOTHING_FOUND, {"name": "read_plan", "worked": False}),
    )

    printed = table_of_tools(log_file, capsys)
    assert (
        "question run call result next call\n"
        "a 1 1 no result a search\n"
        "a 1 2 no result a read\n"
        "b 1 2 no result none\n"
        "c 1 1 unknown_id a search\n"
        "c 1 3 unknown_id a read\n"
        "c 1 5 query_too_long none\n"
        "d 1 1 no result a search\n"
        "e 1 1 no result another tool\n"
    ) in printed
    assert (
        "result a search a read another tool none all\n"
        "no result 2 1 1 1 5\n"
        "query_too_long 0 0 0 1 1\n"
        "unknown_id 1 1 0 0 2\n"
    ) in printed
    assert "asked for several tools in one message" in printed


def test_with_no_such_result_a_line_says_so(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # No answer has a tool call, and one did not begin. This is no older log.
    log_file = log_of(tmp_path, answered("a"), not_begun("b"))

    printed = table_of_tools(log_file, capsys)
    assert "a 1 0 0 0 no\nb 1 - - 0 no\n" in printed
    assert "Tool calls of an answer: median 0, most 0\n" in printed
    assert "Answers with a refused call: 0\n" in printed
    assert "No search was without a result, and no result had an error." in printed
    assert "does not hold" not in printed


def test_a_log_in_which_no_answer_began_has_no_median(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    printed = table_of_tools(log_of(tmp_path, not_begun("a")), capsys)

    assert "Answers that began: 0. " in printed
    assert "Tool calls of an answer: not defined\n" in printed
    assert "does not hold" not in printed


@pytest.mark.parametrize("with_calls", [True, False])
def test_an_older_log_gets_no_zero_for_what_it_does_not_hold(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], with_calls: bool
) -> None:
    calls = [NOTHING_FOUND, {**REFUSED}] if with_calls else []
    log_file = log_of(
        tmp_path,
        without_the_new_fields(answered("a", *calls)),
        without_the_new_fields(not_begun("b")),
    )

    printed = table_of_tools(log_file, capsys)
    number = len(calls)
    assert printed.startswith(
        "question run tool calls turns used up\n"
        f"a 1 {number} no\n"
        "b 1 - no\n"
        "Answers that began: 1. Left out of the figures on tool calls: 1\n"
        f"Tool calls of an answer: median {number}, most {number}\n"
        "Answers that used up their turns: 0\n"
        "This log does not hold"
    )
    for figure in ("Answers with a refused call", "no result", "Texts before"):
        assert figure not in printed


def test_a_log_with_no_report_of_the_agent_says_so(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = make_log(tmp_path, [PlannedJudge(ALL_WRONG)], question("a"))

    assert table_of_tools(log_file, capsys) == (
        "This log does not hold the tool calls of its answers.\n"
    )
    assert split(log_file, capsys) == (
        "This log does not hold which documents its answers found."
    )


@pytest.mark.usefixtures("three_questions")
def test_the_controls_have_neither_table(capsys: pytest.CaptureFixture[str]) -> None:
    log = run_controls(EvaluationSettings(), PlannedJudge({"": ALIGNED}).model)
    assert log is not None

    printed = printed_by(Path(log.location), capsys)
    assert printed.count("This is a log of the controls: no agent ran.") == 2


@pytest.mark.usefixtures("model_key")
def test_the_log_of_a_real_agent_that_used_up_its_turns(
    stand_in: ModelStandIn,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv("INSPECT_LOG_DIR", str(tmp_path / "logs"))
    monkeypatch.setenv("POC_MOST_TOOL_CALLS_PER_ANSWER", "1")
    for _ in range(3):
        stand_in.ask_for_tool("read_note", {"name": "trees"}, text="Once more.")
    ask_agent_with_tools(tmp_path, "one")
    [log_file] = (tmp_path / "logs").glob("*.eval")

    printed = table_of_tools(log_file, capsys)
    assert "one 1 3 2 2 yes\n" in printed
    assert "Answers that used up their turns: 1\n" in printed


COUNTS = (
    "judge scoring set of the question answers judged right no listed document "
    "retrieval failure selection failure synthesis failure no verdict "
    "ended with an error\n"
)
WRONG_ANSWERS = (
    "question run set of the question group listed documents found "
    "listed documents read scorings that judged it wrong scorings with a verdict\n"
)


@pytest.mark.parametrize(
    ("listed", "found", "read", "row"),
    [
        ("", "", "", "no listed document - -"),
        ("", "d9", "d9", "no listed document - -"),
        ("d1", "d9", "", "retrieval failure none none"),
        ("d1", "d1", "d9", "selection failure all none"),
        ("d1", "d9 d1", "d1", "synthesis failure all all"),
        ("d1 d2", "", "", "retrieval failure none none"),
        ("d1 d2", "d1", "", "retrieval failure a part none"),
        # The earliest group holds: d1 was not read, and d2 was not found.
        ("d1 d2", "d1", "d9", "retrieval failure a part none"),
        ("d1 d2", "d2", "d2", "retrieval failure a part a part"),
        # Read by an id that no search gave back.
        ("d1 d2", "d1", "d1 d2", "retrieval failure a part all"),
        ("d1 d2", "d1 d2", "", "selection failure all none"),
        ("d1 d2", "d1 d2", "d2", "selection failure all a part"),
        ("d1 d2", "d1 d2", "d2 d1", "synthesis failure all all"),
    ],
)
def test_the_group_of_a_wrong_answer(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    listed: str,
    found: str,
    read: str,
    row: str,
) -> None:
    sample = answered("a", listed=listed, found=found, read=read)
    log_file = make_log(tmp_path, [PlannedJudge(ALL_WRONG)], sample)

    assert f"{WRONG_ANSWERS}a 1 first {row} 1 1\n" in split(log_file, capsys)


def test_the_split_for_each_judge_each_scoring_and_each_set(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The second scoring by the first judge turns "b" around, and gives no verdict on
    # "c". The second judge finds only "a" wrong.
    one_more: Replies = {
        "question b?": ALIGNED,
        "question c?": NO_VERDICT,
        "": NOT_ALIGNED,
    }
    log_file = make_log(
        tmp_path,
        [
            PlannedJudge({"question d?": ALIGNED, "": NOT_ALIGNED}, "one"),
            PlannedJudge(one_more, "one"),
            PlannedJudge({"question a?": NOT_ALIGNED, "": ALIGNED}, "other"),
        ],
        answered("a", listed="d1", found="d1"),
        answered("b", listed="d1", found="d1", read="d1"),
        answered("c"),
        answered("d", listed="d1", in_set="with-jira"),
        answered("e", listed="d1", in_set=None),
        without_an_answer(answered("f", listed="d1")),
    )

    printed = split(log_file, capsys)
    assert printed.startswith(
        f"{COUNTS}"
        "mockllm/one 1 first 4 0 1 0 1 1 0 1\n"
        "mockllm/one 1 no set named 1 0 0 1 0 0 0 0\n"
        "mockllm/one 1 with-jira 1 1 0 0 0 0 0 0\n"
        "mockllm/one 2 first 4 1 0 0 1 0 1 1\n"
        "mockllm/one 2 no set named 1 0 0 1 0 0 0 0\n"
        "mockllm/one 2 with-jira 1 0 0 1 0 0 0 0\n"
        "mockllm/other 1 first 4 2 0 0 1 0 0 1\n"
        "mockllm/other 1 no set named 1 1 0 0 0 0 0 0\n"
        "mockllm/other 1 with-jira 1 1 0 0 0 0 0 0\n"
    )
    assert (
        f"{WRONG_ANSWERS}"
        "a 1 first selection failure all none 3 3\n"
        "b 1 first synthesis failure all all 1 3\n"
        "c 1 first no listed document - - 1 2\n"
        "d 1 with-jira retrieval failure none none 1 3\n"
        "e 1 no set named retrieval failure none none 2 3\n"
    ) in printed
    assert '"Read" means that the agent got some text' in printed


def test_each_run_of_a_question_is_split_on_its_own(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    judge = PlannedJudge({"": [NOT_ALIGNED, ALIGNED, NOT_ALIGNED]})
    sample = answered("a", listed="d1", found="d1")
    log = score_all(tmp_path, correctness(judge.model), sample, runs=3)

    printed = split(Path(log.location), capsys)
    assert "mockllm/planned 1 first 3 1 0 0 2 0 0 0\n" in printed
    row = "first selection failure all none 1 1\n"
    assert f"a 1 {row}a 3 {row}" in printed


def test_an_answer_that_was_scored_later_is_in_a_group_with_its_old_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The first judge fails, and the sample keeps its error.
    log_file = make_log(
        tmp_path,
        [PlannedJudge({"": "ERROR"}, "one"), PlannedJudge(ALL_WRONG, "other")],
        answered("a", listed="d1"),
    )

    printed = split(log_file, capsys)
    assert "mockllm/one 1 first 1 0 0 0 0 0 1 0\n" in printed
    assert "mockllm/other 1 first 1 0 0 1 0 0 0 0\n" in printed


def test_an_answer_that_the_time_limit_stopped_is_in_a_group(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = answered(
        "a", listed="d1", found="d1", read="d1", reaches_the_time_limit=True
    )
    log_file = make_log(tmp_path, [PlannedJudge(ALL_WRONG)], sample)
    [stopped] = read_log(log_file).samples or []
    assert stopped.limit is not None
    assert stopped.error is None

    printed = split(log_file, capsys)
    # The last number is that of the answers that ended with an error.
    assert printed.startswith(f"{COUNTS}mockllm/planned 1 first 1 0 0 0 0 1 0 0\n")
    assert "a 1 first synthesis failure all all 1 1\n" in printed
    assert "An answer that the time limit stopped is judged like any other" in printed


def test_a_log_with_no_finished_answer_has_no_wrong_one(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = without_an_answer(answered("a", listed="d1"))
    log_file = make_log(tmp_path, [PlannedJudge(ALL_WRONG)], sample)

    printed = split(log_file, capsys)
    assert "mockllm/planned 1 first 1 0 0 0 0 0 0 1\n" in printed
    assert "No answer was judged wrong." in printed


def test_with_no_wrong_answer_a_line_says_so(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    judge = PlannedJudge({"": ALIGNED})
    log_file = make_log(tmp_path, [judge], answered("a", listed="d1"))

    printed = split(log_file, capsys)
    assert "mockllm/planned 1 first 1 1 0 0 0 0 0 0\n" in printed
    assert "No answer was judged wrong." in printed


def test_a_log_with_no_judge_has_no_split(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert split(log_of(tmp_path, answered("a")), capsys) == (
        "No judge was asked whether an answer is correct."
    )
