import json
import os
import secrets
from collections.abc import Iterator
from pathlib import Path

import pytest
from judge_stand_in import JudgeStandIn, running_judge
from model_stand_in import ModelStandIn, running_stand_in

from app.config import Settings, get_settings
from runner.config import EvaluationSettings

# The settings of the product, of the evaluation and of Inspect. Those of the
# machine that runs the tests are removed, so they cannot change a result, and
# no test can use a real model key.
PREFIXES_OF_SETTINGS = ("POC_", "EVALUATION_", "INSPECT_")

# The runtime honours these. The tests must reach the stand-in directly.
PROXY_VARIABLES = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY")


@pytest.fixture(autouse=True)
def clean_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[None]:
    for name in list(os.environ):
        if name.startswith(PREFIXES_OF_SETTINGS) or name.upper() in PROXY_VARIABLES:
            monkeypatch.delenv(name)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    # Inspect loads a file ".env" from the working folder or a folder above it.
    # Its values would stay in this process for all later tests.
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    # The folders of the product. A test can look whether a run left them alone.
    monkeypatch.setenv("POC_SESSION_DIRECTORY", str(tmp_path / "product" / "sessions"))
    monkeypatch.setenv("EVALUATION_LOG_DIRECTORY", str(tmp_path / "logs"))
    monkeypatch.setenv("EVALUATION_RUNS_DIRECTORY", str(tmp_path / "runs"))
    # The application keeps one settings object for each process.
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def stand_in() -> Iterator[ModelStandIn]:
    with running_stand_in() as server:
        yield server


@pytest.fixture
def model_key(monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn) -> str:
    # A key made at run time, for the stand-in.
    key = secrets.token_urlsafe(24)
    monkeypatch.setenv("POC_MODEL_API_KEY", key)
    monkeypatch.setenv("POC_MODEL_PROVIDER_ADDRESS", stand_in.address)
    return key


@pytest.fixture
def settings(model_key: str) -> Settings:
    return Settings()


@pytest.fixture
def evaluation_settings() -> EvaluationSettings:
    return EvaluationSettings()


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


@pytest.fixture
def three_questions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Two questions with an answer and one with none, in a file of their own.
    lines = [
        json.dumps(
            {
                "question_id": name,
                "question": f"The question {name}?",
                "gold_answer": f"The expected answer of {name}.",
                "question_type": question_type,
                "source_types": [],
                "expected_doc_ids": [],
                "answer_facts": [f"The fact of {name}."],
                "project": None,
            }
        )
        for name, question_type in (
            ("one", "basic"),
            ("none", "info_not_found"),
            ("two", "broad"),
        )
    ]
    file = tmp_path / "questions.jsonl"
    file.write_text("\n".join(lines), encoding="utf-8")
    monkeypatch.setenv("EVALUATION_QUESTIONS_FILE", str(file))
