# Tests of the judge that the settings give. No request is sent.
import secrets

import pytest

from runner.config import EvaluationSettings
from runner.judge import make_judge


@pytest.fixture(autouse=True)
def judge_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EVALUATION_JUDGE_API_KEY", secrets.token_urlsafe(24))


def test_the_judge_holds_the_limits_of_the_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # None of these is a default.
    monkeypatch.setenv("EVALUATION_JUDGE_MAX_OUTPUT_TOKENS", "4321")
    monkeypatch.setenv("EVALUATION_JUDGE_MAX_RETRIES", "7")
    monkeypatch.setenv("EVALUATION_JUDGE_TRY_TIME_LIMIT_SECONDS", "65")
    monkeypatch.setenv("EVALUATION_JUDGE_MAX_CONNECTIONS", "2")

    config = make_judge(EvaluationSettings()).config

    assert config.max_tokens == 4321
    assert config.max_retries == 7
    assert config.attempt_timeout == 65
    assert config.max_connections == 2
    # The replies that Inspect would keep, and the prompts that the provider
    # would keep. "None" would leave the second one on.
    assert config.cache is False
    assert config.cache_prompt is False


def test_each_call_makes_a_judge_of_its_own() -> None:
    settings = EvaluationSettings()

    assert make_judge(settings) is not make_judge(settings)
