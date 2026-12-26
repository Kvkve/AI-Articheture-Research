# Tests of the command with a judge. The agent runs against the stand-in of the
# backend's tests, and the judge against a stand-in of its own, through the
# provider class of Inspect that a real run uses.
import secrets
from collections.abc import Iterator
from pathlib import Path

import pytest
from inspect_ai.log import EvalLog, read_eval_log
from judge_stand_in import JudgeStandIn, running_judge
from model_stand_in import ModelStandIn

from runner.config import EvaluationSettings
from runner.run_questions import main

# Each question has one fact, so it takes two requests to the judge. The second
# one lists no document.
QUESTIONS = ["--ids", "qst_0011", "qst_0485"]


@pytest.fixture
def judge() -> Iterator[JudgeStandIn]:
    with running_judge() as stand_in:
        yield stand_in


@pytest.fixture
def judge_key(monkeypatch: pytest.MonkeyPatch, judge: JudgeStandIn) -> str:
    # A key made at run time, for the stand-in.
    key = secrets.token_urlsafe(24)
    monkeypatch.setenv("EVALUATION_JUDGE_API_KEY", key)
    monkeypatch.setenv("EVALUATION_JUDGE_PROVIDER_ADDRESS", judge.address)
    return key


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

    # Two questions, two runs of each, and two requests for each run.
    assert len(judge.requests) == 8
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

    assert len(first_requests) == 2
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
