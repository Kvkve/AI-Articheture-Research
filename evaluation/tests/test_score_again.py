# Tests of the command that scores a kept log again. The logs are made up: no
# agent runs here. The first judge is "mockllm", and the second one is asked
# through the provider class of Inspect, against the stand-in.
import os
import subprocess
import sys
from pathlib import Path
from typing import Any
from zipfile import ZipFile

import pytest
from conftest import PREFIXES_OF_SETTINGS
from inspect_ai.log import EvalLog, read_eval_log, write_eval_log
from inspect_ai.model import get_model
from inspect_ai.util import registry_info
from judge_stand_in import JudgeStandIn
from model_stand_in import ModelStandIn
from test_scorers import (
    ALIGNED,
    NO_VERDICT,
    NOT_ALIGNED,
    PlannedJudge,
    question,
    sample_of,
    score_all,
)

from app.agent import Agent
from app.config import Settings
from runner.config import EVALUATION_FOLDER, EvaluationSettings
from runner.judge import make_judge
from runner.product_agent import make_agent
from runner.run_controls import CONTROLS_TASK
from runner.run_questions import answer_questions
from runner.score_again import main
from runner.scorers import completeness, correctness, document_recall

SONNET = "claude-sonnet-5-6"
HAIKU = "claude-haiku-5-5"

COMMAND = "uv run --no-sync python -m runner.score_again"

# The scoring of one answer takes a few seconds. Only reached when it hangs.
COMMAND_WAIT_SECONDS = 60


@pytest.fixture
def kept_log(tmp_path: Path) -> Path:
    # Two answers, which the first judge both refused. One question has a fact.
    first_judge = PlannedJudge({"": NOT_ALIGNED})
    log = score_all(
        tmp_path / "made_up_logs",
        [
            document_recall(),
            correctness(first_judge.model),
            completeness(first_judge.model),
        ],
        question("one", answer="The first answer.", answer_facts=["Maple is a tree."]),
        question("two", answer="The second answer."),
    )
    return Path(log.location)


def judge_of(log: EvalLog, score_name: str) -> Any:
    # Inspect keeps the judge of each scoring, with its settings.
    [scorer] = [s for s in log.eval.scorers or [] if s.score_name == score_name]
    return (scorer.options or {})["judge"]


def test_each_scoring_stands_next_to_the_ones_before(
    kept_log: Path,
    judge: JudgeStandIn,
    judge_key: str,
    stand_in: ModelStandIn,
    model_key: str,
    monkeypatch: pytest.MonkeyPatch,
    capfd: pytest.CaptureFixture[str],
) -> None:
    async def refuse(agent: Agent) -> None:
        raise AssertionError("The agent was started.")

    monkeypatch.setattr(Agent, "start", refuse)
    before = read_eval_log(kept_log)

    for _ in range(3):
        assert main([str(kept_log)]) == 0

    printed = capfd.readouterr()
    settings = EvaluationSettings()
    assert (
        "Answers to score: 2\n"
        "Left out, with no finished answer: 0\n"
        f"Names of the scores: correctness_{SONNET}_scoring_2, "
        f"completeness_{SONNET}_scoring_2, "
        f"not_attempted_{SONNET}_scoring_2\n"
        f"Judge: {settings.judge_model_name}\n"
        f"Address of the judge's provider: {judge.address}\n"
        # Only the figures of this scoring.
        f"correctness_{SONNET}_scoring_2: 1.000 (2 with a score, 0 with no score)\n"
        "completeness_no_verdict_is_wrong: 1.000 (1 with a score, 1 with no score)\n"
        "completeness_no_verdict_left_out: 1.000 (1 with a score, 1 with no score)\n"
        f"not_attempted_{SONNET}_scoring_2: 1.000 (2 with a score, 0 with no score)\n"
        f"Log: {kept_log}\n"
    ) in printed.out

    after = read_eval_log(kept_log)
    new_names = [
        f"{score}_{SONNET}{number}"
        for number in ("", "_scoring_2", "_scoring_3")
        for score in ("correctness", "completeness", "not_attempted")
    ]
    for name in ("one", "two"):
        old_scores = sample_of(before, name).scores
        new_scores = sample_of(after, name).scores
        assert old_scores is not None
        assert new_scores is not None
        assert list(new_scores) == [*old_scores, *new_names]
        for score_name, old_score in old_scores.items():
            assert new_scores[score_name].model_dump_json() == (
                old_score.model_dump_json()
            )
        assert new_scores["correctness_planned"].value == "no"
        for number in ("", "_scoring_2", "_scoring_3"):
            assert new_scores[f"correctness_{SONNET}{number}"].value == "yes"
    assert before.results is not None
    assert after.results is not None
    old_figures = [score.model_dump_json() for score in before.results.scores]
    all_figures = [score.model_dump_json() for score in after.results.scores]
    assert all_figures[: len(old_figures)] == old_figures

    for score_name in new_names:
        kept_judge = judge_of(after, score_name)
        assert kept_judge["model"] == settings.judge_model_name
        assert kept_judge["base_url"] == judge.address
        config = kept_judge["config"]
        assert config["max_tokens"] == settings.judge_max_output_tokens
        assert config["max_retries"] == settings.judge_max_retries
        assert config["attempt_timeout"] == settings.judge_try_time_limit_seconds
        assert config["max_connections"] == settings.judge_max_connections

    # Two answers, each asked about two times, and one fact, three times. The answers
    # are those of the log.
    prompts = [request.body["messages"][0]["content"] for request in judge.requests]
    assert len(prompts) == 15
    assert sum("The first answer." in prompt for prompt in prompts) == 9
    assert sum("The second answer." in prompt for prompt in prompts) == 6
    assert stand_in.message_requests() == []
    for text in (after.model_dump_json(), printed.out, printed.err):
        assert judge_key not in text
        assert model_key not in text


@pytest.mark.usefixtures("judge_key")
def test_another_judge_can_be_named(kept_log: Path, judge: JudgeStandIn) -> None:
    assert main([str(kept_log)]) == 0
    assert main([str(kept_log), "--judge", f"anthropic/{HAIKU}"]) == 0

    log = read_eval_log(kept_log)
    assert set(sample_of(log, "one").scores or {}) == {
        "document_recall",
        "correctness_planned",
        "completeness_planned",
        f"correctness_{SONNET}",
        f"completeness_{SONNET}",
        f"not_attempted_{SONNET}",
        f"correctness_{HAIKU}",
        f"completeness_{HAIKU}",
        f"not_attempted_{HAIKU}",
    }
    assert judge_of(log, f"correctness_{HAIKU}")["model"] == f"anthropic/{HAIKU}"
    models = [request.body["model"] for request in judge.requests]
    assert models == [SONNET] * 5 + [HAIKU] * 5


@pytest.mark.usefixtures("judge_key")
def test_repeated_runs_are_scored_again_in_the_same_three_ways(tmp_path: Path) -> None:
    first_judge = PlannedJudge({"": NOT_ALIGNED})
    log = score_all(
        tmp_path,
        correctness(first_judge.model),
        question("one"),
        question("two"),
        runs=2,
    )

    assert main([log.location]) == 0

    scored = read_eval_log(log.location)
    assert len(scored.samples or []) == 4
    assert scored.results is not None
    assert [
        (score.name, score.reducer)
        for score in scored.results.scores
        if score.scorer == f"correctness_{SONNET}"
    ] == [
        (f"correctness_{SONNET}", way) for way in ("mean", "at_least_1", "at_least_2")
    ]


@pytest.mark.usefixtures("judge_key")
def test_only_finished_answers_are_scored(
    tmp_path: Path, judge: JudgeStandIn, capsys: pytest.CaptureFixture[str]
) -> None:
    # The first question fails before it has an answer. The second has an answer,
    # and the first judge failed on it.
    no_answer = question("no answer")
    assert no_answer.metadata is not None
    del no_answer.metadata["made_up_answer"]
    first_judge = PlannedJudge({"question judge failed": "ERROR", "": ALIGNED})
    log = score_all(
        tmp_path,
        [document_recall(), correctness(first_judge.model)],
        no_answer,
        question("judge failed"),
        question("good"),
    )

    assert main([log.location]) == 0

    printed = capsys.readouterr().out
    assert "Answers to score: 2\nLeft out, with no finished answer: 1\n" in printed
    scored = read_eval_log(log.location)
    assert {sample.id for sample in scored.samples or []} == {
        "no answer",
        "judge failed",
        "good",
    }
    assert not sample_of(scored, "no answer").scores
    for name in ("judge failed", "good"):
        scores = sample_of(scored, name).scores or {}
        assert scores[f"correctness_{SONNET}"].value == "yes"
    assert len(judge.requests) == 4


def test_a_run_scores_the_document_recall_first(
    settings: Settings, evaluation_settings: EvaluationSettings, tmp_path: Path
) -> None:
    # By this score the command knows an answer that is finished and whose judge
    # failed. The agent is made here, and never started.
    questions = answer_questions(
        make_agent(settings, tmp_path / "sessions", []),
        settings.model_name,
        str(evaluation_settings.questions_file),
        judge=get_model("mockllm/planned", memoize=False),
    )

    assert questions.scorer is not None
    names = [registry_info(scorer).name for scorer in questions.scorer]
    assert names[0].endswith("document_recall")
    assert len(names) == 4


def test_a_failed_scoring_leaves_the_log_as_it_was(
    kept_log: Path, judge: JudgeStandIn, judge_key: str
) -> None:
    # Started by the line that a person types, and with no keyboard to ask on.
    names = ("PATH", "HOME", "XDG_CACHE_HOME", "NO_PROXY")
    environment = {
        name: value
        for name, value in os.environ.items()
        if name in names or name.startswith(PREFIXES_OF_SETTINGS)
    }
    environment["PYTHONPATH"] = "../backend"
    # One request at a time, so that some answers have their scores already.
    environment["EVALUATION_JUDGE_MAX_CONNECTIONS"] = "1"
    judge.answer_and_then_fail(400)
    content = kept_log.read_bytes()

    # The command is fixed in this file, never taken from input.
    finished = subprocess.run(  # noqa: S603
        [*COMMAND.split(), str(kept_log)],
        cwd=EVALUATION_FOLDER,
        check=False,
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=COMMAND_WAIT_SECONDS,
    )

    assert finished.returncode == 1
    assert len(judge.requests) == 2
    assert (
        "The scoring failed. The log is unchanged. BadRequestError: "
        "400 The stand-in answers 400 on purpose. It got Bearer [key removed]"
    ) in finished.stderr
    assert kept_log.read_bytes() == content
    assert read_eval_log(kept_log).status == "success"
    assert judge_key not in finished.stdout + finished.stderr


@pytest.mark.usefixtures("judge_key")
def test_a_log_that_cannot_be_written_stays_as_it_was(
    kept_log: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    content = kept_log.read_bytes()
    # Inspect writes the new file next to the old one first.
    kept_log.parent.chmod(0o500)
    try:
        assert main([str(kept_log)]) == 1
    finally:
        kept_log.parent.chmod(0o700)

    assert "The scoring failed. The log is unchanged." in capsys.readouterr().err
    assert kept_log.read_bytes() == content


def test_the_command_stops_when_the_judge_has_no_key(
    kept_log: Path,
    judge: JudgeStandIn,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv("EVALUATION_JUDGE_PROVIDER_ADDRESS", judge.address)
    content = kept_log.read_bytes()

    assert main([str(kept_log)]) == 1

    assert "EVALUATION_JUDGE_API_KEY" in capsys.readouterr().err
    assert judge.requests == []
    assert kept_log.read_bytes() == content


@pytest.mark.usefixtures("judge_key")
@pytest.mark.parametrize("name", ["text.eval", "text.json", "archive.eval"])
def test_a_file_that_is_no_log_is_refused(
    name: str,
    tmp_path: Path,
    judge: JudgeStandIn,
    capsys: pytest.CaptureFixture[str],
) -> None:
    file = tmp_path / name
    if name == "archive.eval":
        # A log is a zip archive too.
        with ZipFile(file, "w") as archive:
            archive.writestr("note.txt", "This is no log.")
    else:
        file.write_text("This is no log.", encoding="utf-8")
    content = file.read_bytes()

    assert main([str(file)]) == 1

    error = capsys.readouterr().err
    assert f"Inspect cannot read this file as a log: {file} (" in error
    assert error.count("\n") == 1
    assert file.read_bytes() == content
    assert judge.requests == []


@pytest.mark.usefixtures("judge_key")
def test_a_log_that_holds_no_run_of_answers_is_refused(
    kept_log: Path, judge: JudgeStandIn, capsys: pytest.CaptureFixture[str]
) -> None:
    log = read_eval_log(kept_log)
    log.status = "cancelled"
    write_eval_log(log, kept_log)
    assert main([str(kept_log)]) == 1
    assert "did not finish: cancelled" in capsys.readouterr().err

    log.status = "success"
    log.eval.task = CONTROLS_TASK
    write_eval_log(log, kept_log)
    assert main([str(kept_log)]) == 1
    assert "runner.run_controls" in capsys.readouterr().err

    assert judge.requests == []


def lines_for(kind: str, *scores: tuple[str, int, int]) -> str:
    # The lines for scores that lack verdicts: each score with the number of
    # verdicts that are missing and the number that were wanted.
    return "".join(
        f"{kind} for {score} by anthropic/{SONNET}: {missing} of the {wanted} that "
        "were wanted are missing. Each run of a question is counted on its own. "
        "The new scores are in the log.\n"
        for score, missing, wanted in scores
    )


@pytest.mark.usefixtures("judge_key")
def test_a_scoring_with_no_verdict_fails_and_is_kept(
    kept_log: Path, judge: JudgeStandIn, capsys: pytest.CaptureFixture[str]
) -> None:
    judge.give_no_verdict_when_the_prompt_holds("")

    assert main([str(kept_log)]) == 1

    printed = capsys.readouterr()
    assert printed.out.endswith(f"Log: {kept_log}\n")
    # Two answers, and one of them has a fact.
    assert printed.err == lines_for(
        "No verdict",
        ("completeness", 1, 1),
        ("correctness", 2, 2),
        ("single facts", 1, 1),
        ("the class 'not attempted'", 2, 2),
    )
    scores = sample_of(read_eval_log(kept_log), "one").scores or {}
    assert {
        f"correctness_{SONNET}",
        f"completeness_{SONNET}",
        f"not_attempted_{SONNET}",
    } < set(scores)


@pytest.mark.usefixtures("judge_key")
def test_a_scoring_with_a_few_missing_verdicts_gives_a_warning(
    kept_log: Path, judge: JudgeStandIn, capsys: pytest.CaptureFixture[str]
) -> None:
    judge.give_no_verdict_when_the_prompt_holds("The question two?")

    assert main([str(kept_log)]) == 0

    assert capsys.readouterr().err == lines_for(
        "WARNING: verdicts", ("correctness", 1, 2), ("the class 'not attempted'", 1, 2)
    )


@pytest.mark.usefixtures("judge_key", "judge")
def test_the_missing_verdicts_of_an_earlier_scoring_do_not_count(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    first_judge = PlannedJudge({"": NO_VERDICT})
    log = score_all(tmp_path, correctness(first_judge.model), question("one"))

    assert main([log.location]) == 0

    assert capsys.readouterr().err == ""


@pytest.mark.usefixtures("judge_key")
def test_a_second_scoring_that_is_the_first_one_for_the_class(
    tmp_path: Path, judge: JudgeStandIn, capsys: pytest.CaptureFixture[str]
) -> None:
    # A log from before the class, by the same judge. The new scoring is then the
    # second one for correctness and the first one for the class.
    same_judge = make_judge(EvaluationSettings())
    log = score_all(tmp_path, correctness(same_judge), question("one"))
    judge.give_no_verdict_when_the_prompt_holds("")

    assert main([log.location]) == 1

    assert capsys.readouterr().err == lines_for(
        "No verdict", ("correctness", 1, 1), ("the class 'not attempted'", 1, 1)
    )


@pytest.mark.usefixtures("judge_key")
def test_the_lines_on_missing_verdicts_come_last_in_one_file(
    kept_log: Path,
    judge: JudgeStandIn,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    # Both outputs go into one file here, as with "> file 2>&1". As in a real start,
    # Python keeps the usual output back then, and the error output not.
    judge.give_no_verdict_when_the_prompt_holds("")
    file = tmp_path / "screen.txt"
    with (
        file.open("a") as output,
        file.open("a", buffering=1) as error_output,
        monkeypatch.context() as patch,
    ):
        patch.setattr(sys, "stdout", output)
        patch.setattr(sys, "stderr", error_output)
        assert main([str(kept_log)]) == 1

    _, last_lines = file.read_text().split(f"Log: {kept_log}\n")
    assert last_lines.startswith("No verdict for completeness by ")
    assert last_lines.count("No verdict for ") == 4
