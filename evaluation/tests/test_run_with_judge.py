# Tests of the command with a judge. The agent runs against the stand-in of the
# backend's tests, and the judge against a stand-in of its own, through the
# provider class of Inspect that a real run uses.
import gzip
import json
import os
import subprocess
from pathlib import Path

import pytest
from conftest import PREFIXES_OF_SETTINGS
from inspect_ai.log import EvalLog, read_eval_log
from judge_stand_in import JudgeStandIn
from model_stand_in import ModelStandIn
from test_scorers import ALIGNED, PlannedJudge, question, score_all

from runner import run_questions
from runner.config import EVALUATION_FOLDER, EvaluationSettings
from runner.run_questions import main
from runner.score_again import main as score_again
from runner.scorers import correctness, read_prompt
from runner.verdicts import CLASS_NOT_ATTEMPTED

# Each question has one fact, so it takes three requests to the judge. The second
# one lists no document.
QUESTIONS = ["--ids", "qst_0011", "qst_0485"]

# A run of three questions takes a few seconds. Only reached when it hangs.
COMMAND_WAIT_SECONDS = 120


def kept_log(tmp_path: Path) -> EvalLog:
    [log_file] = (tmp_path / "logs").glob("*.eval")
    return read_eval_log(str(log_file))


@pytest.mark.usefixtures("model_key")
def test_the_command_scores_with_the_judge_of_the_settings(
    judge: JudgeStandIn,
    judge_key: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capfd: pytest.CaptureFixture[str],
) -> None:
    # Either of these would change what the judge is sent, if it were read.
    monkeypatch.setenv("ANTHROPIC_AUTH_TOKEN", "another-token")
    monkeypatch.setenv("ANTHROPIC_CUSTOM_HEADERS", "x-another: header")

    assert main([*QUESTIONS, "--repeats", "2"]) == 0

    printed = capfd.readouterr()
    settings = EvaluationSettings()
    assert (
        "Questions: 2\n"
        "Runs of each question: 2\n"
        f"Judge: {settings.judge_model_name}\n"
        f"Address of the judge's provider: {judge.address}\n"
    ) in printed.out
    for way in ("mean", "at_least_1", "at_least_2"):
        assert (
            f"document_recall, {way}: 0.000 (1 with a score, 1 with no score)\n"
        ) in printed.out

    log = kept_log(tmp_path)
    judge_name = settings.judge_model_name.split("/")[1]
    assert log.samples is not None
    assert len(log.samples) == 4
    for sample in log.samples:
        assert sample.error is None
        assert sample.scores is not None
        assert set(sample.scores) == {
            "document_recall",
            f"correctness_{judge_name}",
            f"completeness_{judge_name}",
            f"not_attempted_{judge_name}",
        }
    assert log.eval.metadata is not None
    assert log.eval.metadata["judge_settings"] == {
        "judge_model_name": settings.judge_model_name,
        "judge_provider_address": judge.address,
        "judge_max_output_tokens": settings.judge_max_output_tokens,
        "judge_max_retries": settings.judge_max_retries,
        "judge_try_time_limit_seconds": settings.judge_try_time_limit_seconds,
        "judge_max_connections": settings.judge_max_connections,
    }

    # Two questions, two runs of each, and three requests for each run.
    assert len(judge.requests) == 12
    for request in judge.requests:
        assert request.headers["authorization"] == f"Bearer {judge_key}"
        assert "x-another" not in request.headers
        assert request.body["model"] == judge_name
        assert request.body["max_tokens"] == settings.judge_max_output_tokens
        assert request.body["thinking"]["type"] == "adaptive"
        assert "cache_control" not in request.all_text()

    assert judge_key not in log.model_dump_json()
    assert judge_key not in printed.out + printed.err


@pytest.mark.usefixtures("model_key", "judge_key")
def test_no_reply_of_the_judge_is_used_again(
    judge: JudgeStandIn, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Two starts of the command, because the cache of Inspect keeps the replies
    # for the runs of a question within one start apart.
    monkeypatch.setenv("INSPECT_CACHE_DIR", str(tmp_path / "cache"))

    assert main(["--ids", "qst_0011"]) == 0
    first_requests = [request.body for request in judge.requests]
    assert main(["--ids", "qst_0011"]) == 0

    assert len(first_requests) == 3
    assert [request.body for request in judge.requests] == first_requests * 2


@pytest.mark.usefixtures("model_key", "judge_key")
def test_with_no_judge_only_the_document_recall_is_scored(
    judge: JudgeStandIn, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([*QUESTIONS, "--no-judge"]) == 0

    assert "Judge: none\n" in capsys.readouterr().out
    log = kept_log(tmp_path)
    for sample in log.samples or []:
        assert set(sample.scores or {}) == {"document_recall"}
    assert log.eval.metadata is not None
    assert log.eval.metadata["judge_settings"] is None
    assert judge.requests == []


@pytest.mark.usefixtures("model_key")
def test_the_command_stops_when_the_judge_has_no_key(
    stand_in: ModelStandIn, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(QUESTIONS) == 1

    error = capsys.readouterr().err
    assert "EVALUATION_JUDGE_API_KEY" in error
    assert "--no-judge" in error
    assert stand_in.message_requests() == []
    assert not (tmp_path / "logs").exists()


@pytest.mark.usefixtures("model_key")
def test_the_key_of_the_judge_is_nowhere_when_the_provider_repeats_it(
    judge: JudgeStandIn,
    judge_key: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    # A process of its own, because Inspect opens its trace file once for each
    # process.
    monkeypatch.setenv("INSPECT_TRACE_FILE", str(tmp_path / "trace.log"))
    monkeypatch.setenv("EVALUATION_JUDGE_MAX_RETRIES", "1")
    # Only what the command needs, as in the test that starts it as a person does.
    names = ("PATH", "HOME", "XDG_CACHE_HOME", "COPILOT_CLI_EXTRACT_DIR", "NO_PROXY")
    environment = {
        name: value
        for name, value in os.environ.items()
        if name in names or name.startswith(PREFIXES_OF_SETTINGS)
    }
    environment["PYTHONPATH"] = "../backend"
    # One question for each status. Inspect tries only the 500 again.
    for status in (400, 401, 500, 500):
        judge.fail_and_repeat_the_key(status)
    questions = "qst_0011 qst_0012 qst_0021"

    # The command is fixed in this file, never taken from input.
    finished = subprocess.run(  # noqa: S603
        f"uv run --no-sync python -m runner.run_questions --ids {questions}".split(),
        cwd=EVALUATION_FOLDER,
        check=False,
        env=environment,
        capture_output=True,
        text=True,
        timeout=COMMAND_WAIT_SECONDS,
    )

    # No answer has a verdict.
    assert finished.returncode == 1, finished.stderr
    # Four, and not more: the package of the provider has read the header that
    # tells it not to try again, so the headers of the replies have stayed.
    assert len(judge.requests) == 4
    for request in judge.requests:
        assert request.headers["authorization"] == f"Bearer {judge_key}"

    log = kept_log(tmp_path)
    # Inspect packs the trace file when the process ends.
    trace = gzip.decompress((tmp_path / "trace.log.gz").read_bytes()).decode()
    # The screen breaks a long word over two lines.
    screen = "".join((finished.stdout + finished.stderr).split())
    for text in (log.model_dump_json(), trace, screen):
        assert judge_key not in text

    # The reason can still be read, so each place did hold the text of the error.
    assert "[key removed]" in trace
    assert "[keyremoved]" in screen
    assert log.samples is not None
    assert len(log.samples) == 3
    for sample, status in zip(log.samples, (400, 401, 500), strict=True):
        assert sample.error is not None
        assert (
            f"The stand-in answers {status} on purpose. "
            "It got Bearer [key removed] as the key."
        ) in sample.model_dump_json()


@pytest.mark.usefixtures("model_key")
def test_the_key_of_the_judge_in_a_header_is_not_in_the_text_of_the_error(
    judge: JudgeStandIn, judge_key: str, tmp_path: Path
) -> None:
    judge.fail_with_the_key_in_a_header()

    # The one answer has no verdict.
    assert main(["--ids", "qst_0011"]) == 1

    [sample] = kept_log(tmp_path).samples or []
    assert sample.error is not None
    assert "request_id: req_[key removed]" in sample.error.message
    assert judge_key not in sample.error.model_dump_json()
    # One copy stays in the log. Inspect records the ids of the replies itself,
    # before the middleware sees them, in the event of the call. So this test does
    # not say that the log is free of the key.


@pytest.mark.usefixtures("model_key", "judge_key")
def test_the_judge_is_never_asked_for_a_stream(
    judge: JudgeStandIn, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Far enough above the limit from which Inspect streams by itself, 8192.
    monkeypatch.setenv("EVALUATION_JUDGE_MAX_OUTPUT_TOKENS", "9000")

    assert main(["--ids", "qst_0011"]) == 0

    assert len(judge.requests) == 3
    for request in judge.requests:
        assert request.body["max_tokens"] == 9000
        assert not request.body.get("stream")
    [sample] = kept_log(tmp_path).samples or []
    assert sample.error is None


@pytest.mark.usefixtures("model_key", "judge_key", "judge")
def test_a_run_and_a_second_scoring_hold_the_class_of_simpleqa(tmp_path: Path) -> None:
    assert main(["--ids", "qst_0011"]) == 0
    [log_file] = (tmp_path / "logs").glob("*.eval")
    assert score_again([str(log_file)]) == 0

    [sample] = kept_log(tmp_path).samples or []
    judge_name = EvaluationSettings().judge_model_name.split("/")[1]
    for name in (
        f"not_attempted_{judge_name}",
        f"not_attempted_{judge_name}_scoring_2",
    ):
        score = (sample.scores or {})[name]
        assert score.value == 1
        assert (score.metadata or {})["class"] == "not attempted"


def lines_for(kind: str, *scores: tuple[str, int, int]) -> str:
    # The lines for scores that lack verdicts: each score with the number of
    # verdicts that are missing and the number that were wanted.
    judge_name = EvaluationSettings().judge_model_name
    return "".join(
        f"{kind} for {score} by {judge_name}: {missing} of the {wanted} that were "
        "wanted are missing. Each run of a question is counted on its own.\n"
        for score, missing, wanted in scores
    )


@pytest.mark.usefixtures("model_key", "judge_key")
def test_a_judge_that_refuses_every_request_fails_the_run(
    judge: JudgeStandIn, capsys: pytest.CaptureFixture[str]
) -> None:
    judge.fail_when_the_prompt_holds("")

    assert main(QUESTIONS) == 1

    # Only correctness was asked for. The later scores wanted a verdict too.
    assert len(judge.requests) == 2
    assert capsys.readouterr().err == lines_for(
        "No verdict",
        ("completeness", 2, 2),
        ("correctness", 2, 2),
        ("single facts", 2, 2),
        ("the class 'not attempted'", 2, 2),
    )


@pytest.mark.usefixtures("model_key", "judge_key")
@pytest.mark.parametrize(
    ("part_of_the_prompt", "scores"),
    [
        (
            "",
            ["completeness", "correctness", "single facts", CLASS_NOT_ATTEMPTED],
        ),
        ('"aligned"', ["correctness"]),
        ("## Statement", ["completeness", "single facts"]),
        (read_prompt("simpleqa_instructions.txt"), [CLASS_NOT_ATTEMPTED]),
    ],
    ids=["every score", "correctness", "facts", "class"],
)
def test_a_score_with_not_one_verdict_fails_the_run(
    judge: JudgeStandIn,
    capsys: pytest.CaptureFixture[str],
    part_of_the_prompt: str,
    scores: list[str],
) -> None:
    judge.give_no_verdict_when_the_prompt_holds(part_of_the_prompt)

    assert main([*QUESTIONS, "--repeats", "2"]) == 1

    assert capsys.readouterr().err == lines_for(
        "No verdict", *((score, 4, 4) for score in scores)
    )


@pytest.mark.usefixtures("model_key", "judge_key", "three_questions")
def test_a_few_missing_verdicts_give_a_warning(
    judge: JudgeStandIn, capsys: pytest.CaptureFixture[str]
) -> None:
    # The prompt about a fact does not hold the question.
    judge.give_no_verdict_when_the_prompt_holds("The question one?")

    assert main(["--number", "3"]) == 0

    assert capsys.readouterr().err == lines_for(
        "WARNING: verdicts", ("correctness", 1, 3), ("the class 'not attempted'", 1, 3)
    )


@pytest.mark.usefixtures("model_key", "judge_key", "judge")
@pytest.mark.parametrize("more", [[], ["--no-judge"]], ids=["judge", "no judge"])
def test_a_good_run_prints_no_line_about_verdicts(
    capsys: pytest.CaptureFixture[str], more: list[str]
) -> None:
    # This question lists no document, so the document recall has no score.
    assert main(["--ids", "qst_0485", *more]) == 0

    printed = capsys.readouterr()
    assert printed.err == ""
    assert printed.out.endswith("Status: success\n")


@pytest.mark.usefixtures("model_key", "judge_key", "judge")
def test_a_question_with_no_fact_wants_no_verdict_on_facts(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    [line] = [
        line
        for line in EvaluationSettings().questions_file.read_text("utf-8").splitlines()
        if json.loads(line)["question_id"] == "qst_0485"
    ]
    file = tmp_path / "one_question.jsonl"
    file.write_text(json.dumps({**json.loads(line), "answer_facts": []}), "utf-8")
    monkeypatch.setenv("EVALUATION_QUESTIONS_FILE", str(file))

    assert main(["--number", "1"]) == 0

    assert capsys.readouterr().err == ""


@pytest.mark.usefixtures("model_key")
def test_a_run_whose_status_is_not_success_fails_with_every_verdict_there(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The run itself is replaced here, and gives back a prepared log: an error in a
    # question or in a judge does not lead to such a status. The log has the verdict
    # of a judge. "--no-judge" only saves the key of one.
    judge = PlannedJudge({"": ALIGNED})
    log = score_all(tmp_path, correctness(judge.model), question("one"))
    log.status = "error"

    async def give_the_prepared_log(*arguments: object) -> EvalLog:
        return log

    monkeypatch.setattr(run_questions, "run_questions", give_the_prepared_log)
    capsys.readouterr()

    assert main(["--number", "1", "--no-judge"]) == 1

    printed = capsys.readouterr()
    assert printed.out.endswith("Status: error\n")
    # So no missing verdict gave the exit code.
    assert printed.err == ""
