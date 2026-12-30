# Tests of the command. Every run goes against the stand-in for the model
# provider.
import asyncio
import os
import subprocess
from pathlib import Path

import pytest
from inspect_ai.log import EvalLog, read_eval_log
from model_stand_in import ModelStandIn
from note_tool import NOTE_TOOL

from app.agent import Agent
from app.config import Settings
from runner.config import EVALUATION_FOLDER, EvaluationSettings
from runner.run_questions import (
    Choice,
    WrongChoiceError,
    ask_runtime_version,
    main,
    read_questions,
    run_questions,
)

NUMBER_OF_QUESTIONS = 42

# A run of two questions takes a few seconds. Only reached when it hangs.
COMMAND_WAIT_SECONDS = 120

# How long to wait for the stand-in to see something. Only reached when a test
# fails.
STAND_IN_WAIT_SECONDS = 10.0


def kept_log(tmp_path: Path) -> EvalLog:
    # Read back from the disk, so that a test sees what the file holds.
    [log_file] = (tmp_path / "logs").glob("*.eval")
    return read_eval_log(str(log_file))


def ids_of(log: EvalLog) -> list[str]:
    return [str(sample.id) for sample in log.samples or []]


def run(
    settings: Settings, evaluation_settings: EvaluationSettings, choice: Choice
) -> None:
    asyncio.run(
        run_questions(settings, evaluation_settings, choice, "none", [NOTE_TOOL])
    )


def test_a_run_of_all_the_questions_of_the_file(
    stand_in: ModelStandIn,
    settings: Settings,
    evaluation_settings: EvaluationSettings,
    tmp_path: Path,
) -> None:
    run(settings, evaluation_settings, Choice(number=NUMBER_OF_QUESTIONS))

    log = kept_log(tmp_path)
    assert log.status == "success"
    questions = read_questions(evaluation_settings.questions_file)
    assert len(questions) == NUMBER_OF_QUESTIONS
    assert ids_of(log) == [question.id for question in questions]
    assert len(stand_in.message_requests()) == NUMBER_OF_QUESTIONS
    for sample in log.samples or []:
        assert sample.error is None
        assert sample.output.completion == "(no plan)"
        assert sample.metadata["answer_report"]["model_requests"] == 1


@pytest.mark.usefixtures("stand_in")
@pytest.mark.parametrize(
    ("choice", "ids"),
    [
        (Choice(number=2), ["qst_0011", "qst_0012"]),
        (Choice(ids=["qst_0021", "qst_0011"]), ["qst_0011", "qst_0021"]),
        (
            Choice(question_types=["info_not_found"]),
            ["qst_0485", "qst_0491", "qst_0498"],
        ),
    ],
    ids=["number", "ids", "category"],
)
def test_a_part_is_chosen(
    settings: Settings,
    evaluation_settings: EvaluationSettings,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    choice: Choice,
    ids: list[str],
) -> None:
    run(settings, evaluation_settings, choice)

    assert ids_of(kept_log(tmp_path)) == ids
    assert f"Questions: {len(ids)}\n" in capsys.readouterr().out


@pytest.mark.parametrize(
    "choice", [Choice(ids=["qst_0011", "no_id"]), Choice(question_types=["no_type"])]
)
def test_an_unknown_id_or_category_is_refused(
    stand_in: ModelStandIn,
    settings: Settings,
    evaluation_settings: EvaluationSettings,
    tmp_path: Path,
    choice: Choice,
) -> None:
    with pytest.raises(WrongChoiceError, match="no_"):
        run(settings, evaluation_settings, choice)

    assert stand_in.message_requests() == []
    assert not (tmp_path / "runs").exists()


@pytest.mark.usefixtures("stand_in")
def test_the_files_of_the_conversations_are_in_a_folder_of_the_run(
    settings: Settings, evaluation_settings: EvaluationSettings, tmp_path: Path
) -> None:
    run(settings, evaluation_settings, Choice(number=1))
    run(settings, evaluation_settings, Choice(number=1))

    run_folders = list((tmp_path / "runs").iterdir())
    assert len(run_folders) == 2
    for folder in run_folders:
        assert any(path.is_file() for path in (folder / "sessions").rglob("*"))
    assert not settings.session_directory.exists()


@pytest.mark.usefixtures("stand_in")
def test_the_log_says_what_was_measured(
    settings: Settings, evaluation_settings: EvaluationSettings, tmp_path: Path
) -> None:
    run(settings, evaluation_settings, Choice(number=1))

    log = kept_log(tmp_path)
    assert log.eval.created
    metadata = log.eval.metadata
    assert metadata is not None
    assert metadata["document_set"] == "none"
    assert metadata["package_versions"]["microsoft-copilot-sdk"] == "2.0.16"
    assert metadata["runtime_version"]
    assert metadata["settings"] == {
        "model_name": settings.model_name,
        "model_provider_type": settings.model_provider_type,
        "model_provider_address": settings.model_provider_address,
        "system_prompt": settings.system_prompt,
        "answer_wait_seconds": settings.answer_wait_seconds,
        "most_tool_calls_per_answer": settings.most_tool_calls_per_answer,
        "longest_tool_result_characters": settings.longest_tool_result_characters,
        "document_index_file": None,
        "most_search_results": settings.most_search_results,
        "search_excerpt_words": settings.search_excerpt_words,
        "most_search_words": settings.most_search_words,
        "longest_search_query_characters": settings.longest_search_query_characters,
    }


def test_the_model_key_is_not_in_the_log_when_the_provider_repeats_it(
    stand_in: ModelStandIn,
    settings: Settings,
    evaluation_settings: EvaluationSettings,
    model_key: str,
    tmp_path: Path,
) -> None:
    stand_in.fail(400, echo_key=True)

    run(settings, evaluation_settings, Choice(number=2))

    log = kept_log(tmp_path)
    assert log.samples is not None
    assert log.samples[0].error is not None
    assert "[key removed]" in log.samples[0].error.message
    assert model_key not in log.model_dump_json()
    # The key was in use, so the test looked for the right text.
    assert stand_in.message_requests()[0].headers["x-api-key"] == model_key


@pytest.fixture
def failing_question(monkeypatch: pytest.MonkeyPatch, model_key: str) -> None:
    async def fail_with_the_key_at_hand(agent: Agent) -> str:
        the_key = model_key
        # The log shows the lines of the code too. This text is in no line, so
        # it can only come from the value of the variable.
        a_local_value = "WALNUT".lower()
        raise ValueError(f"No error of the module: {len(the_key + a_local_value)}")

    monkeypatch.setattr(Agent, "start_conversation", fail_with_the_key_at_hand)


def assert_no_local_variables(log: EvalLog, model_key: str) -> None:
    assert log.samples is not None
    error = log.samples[0].error
    assert error is not None
    assert "No error of the module" in error.message
    # The heading that Inspect puts over the local variables of each function.
    # A search for the whole key is not enough, because long values are cut.
    assert "fail_with_the_key_at_hand" in error.traceback_ansi
    assert " locals " not in error.traceback_ansi
    assert "walnut" not in log.model_dump_json()
    assert model_key not in log.model_dump_json()


@pytest.mark.usefixtures("failing_question")
def test_the_model_key_is_not_in_the_log_when_local_variables_are_asked_for(
    monkeypatch: pytest.MonkeyPatch, model_key: str, tmp_path: Path
) -> None:
    monkeypatch.setenv("INSPECT_TRACEBACK_LOCALS", "1")

    # The one question ends with an error.
    assert main(["--number", "1", "--no-judge"]) == 1

    assert_no_local_variables(kept_log(tmp_path), model_key)


@pytest.mark.usefixtures("failing_question")
def test_a_file_env_cannot_ask_for_local_variables(
    monkeypatch: pytest.MonkeyPatch, model_key: str, tmp_path: Path
) -> None:
    (tmp_path / ".env").write_text("INSPECT_TRACEBACK_LOCALS=1\n")
    monkeypatch.chdir(tmp_path)
    # In a terminal of VS Code, Inspect lets the file win over the environment.
    monkeypatch.setenv("TERM_PROGRAM", "vscode")
    # main() must set both itself. Setting the first one here only makes pytest
    # put it back after the test.
    monkeypatch.setenv("INSPECT_TRACEBACK_LOCALS", "0")
    monkeypatch.delenv("PYTHON_DOTENV_DISABLED")

    # The one question ends with an error.
    assert main(["--number", "1", "--no-judge"]) == 1

    assert_no_local_variables(kept_log(tmp_path), model_key)


def test_the_command_stops_when_no_model_key_is_set(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    assert main(["--number", "1"]) == 1

    assert "POC_MODEL_API_KEY" in capsys.readouterr().err
    assert not (tmp_path / "logs").exists()


@pytest.mark.usefixtures("model_key", "judge_key")
@pytest.mark.parametrize("more", [[], ["--no-judge"]], ids=["judge", "no judge"])
def test_a_run_with_no_finished_answer_fails(
    stand_in: ModelStandIn, capsys: pytest.CaptureFixture[str], more: list[str]
) -> None:
    # The runtime tries a refused key three times for each of the two questions.
    for _ in range(6):
        stand_in.fail(401)

    assert main(["--number", "2", *more]) == 1

    printed = capsys.readouterr()
    assert "Status: success\n" in printed.out
    assert printed.err == (
        "No question of this run has a finished answer: 0 of 2. "
        "Each run of a question is counted on its own.\n"
    )
    assert len(stand_in.message_requests()) == 6


@pytest.mark.usefixtures("model_key", "judge_key")
@pytest.mark.parametrize("more", [[], ["--no-judge"]], ids=["judge", "no judge"])
def test_a_run_with_one_finished_answer_does_not_fail(
    stand_in: ModelStandIn, capsys: pytest.CaptureFixture[str], more: list[str]
) -> None:
    # No verdict is wanted for the answer that was not finished.
    for _ in range(3):
        stand_in.fail(401)

    assert main(["--number", "2", *more]) == 0

    assert capsys.readouterr().err == ""


def test_a_runtime_that_does_not_tell_its_version_does_not_hold_the_run(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    async def hang(agent: Agent) -> str:
        await asyncio.Event().wait()
        return "never"

    monkeypatch.setattr(Agent, "runtime_version", hang)

    with pytest.raises(TimeoutError, match="did not tell its version"):
        asyncio.run(ask_runtime_version(Agent(settings), wait_seconds=0.05))


def test_a_run_that_is_stopped_keeps_what_was_done(
    stand_in: ModelStandIn,
    settings: Settings,
    evaluation_settings: EvaluationSettings,
    tmp_path: Path,
) -> None:
    stand_in.answer("Fine.")
    held = stand_in.answer_and_hold("Half of ", "it.", hold_after=1)

    async def steps() -> EvalLog | None:
        # Ctrl-C cancels the task of the run in the same way.
        going = asyncio.create_task(
            run_questions(
                settings, evaluation_settings, Choice(number=3), "none", [NOTE_TOOL]
            )
        )
        assert await asyncio.to_thread(held.arrived.wait, STAND_IN_WAIT_SECONDS)
        going.cancel()
        return await going

    assert asyncio.run(steps()) is None

    log = kept_log(tmp_path)
    assert log.status == "cancelled"
    assert log.samples is not None
    assert log.samples[0].output.completion == "Fine."
    # The agent module has stopped the model, and no further question ran.
    assert held.connection_closed_early.wait(STAND_IN_WAIT_SECONDS)
    assert len(stand_in.message_requests()) == 2


def test_the_command_runs_as_a_person_starts_it(
    stand_in: ModelStandIn, model_key: str, tmp_path: Path
) -> None:
    # The command gets only what it needs, and not the environment of the
    # person who runs the tests. uv and git are found by PATH. The SDK looks
    # for its runtime in a cache folder, which one of the last three names.
    names = ("PATH", "HOME", "XDG_CACHE_HOME", "COPILOT_CLI_EXTRACT_DIR")
    environment = {name: os.environ[name] for name in names if name in os.environ}
    environment |= {
        "PYTHONPATH": "../backend",
        "NO_PROXY": "127.0.0.1",
        "POC_MODEL_API_KEY": model_key,
        "POC_MODEL_PROVIDER_ADDRESS": stand_in.address,
        "EVALUATION_LOG_DIRECTORY": str(tmp_path / "logs"),
        "EVALUATION_RUNS_DIRECTORY": str(tmp_path / "runs"),
    }
    stand_in.answer("Fine.")
    command = "uv run --no-sync python -m runner.run_questions --number 2 --no-judge"

    # The command is fixed in this file, never taken from input.
    finished = subprocess.run(  # noqa: S603
        command.split(),
        cwd=EVALUATION_FOLDER,
        check=False,
        env=environment,
        capture_output=True,
        text=True,
        timeout=COMMAND_WAIT_SECONDS,
    )

    assert finished.returncode == 0, finished.stderr
    assert finished.stdout.startswith(
        "Model: claude-haiku-5-5\n"
        f"Address of the provider: {stand_in.address}\n"
        "Questions: 2\n"
    )
    assert model_key not in finished.stdout + finished.stderr
    log = kept_log(tmp_path)
    assert log.status == "success"
    assert [sample.output.completion for sample in log.samples or []] == [
        "Fine.",
        "(no plan)",
    ]
    # Inspect notes the commit, but not inside pytest.
    assert log.eval.revision is not None
    assert log.eval.revision.commit
    assert model_key not in log.model_dump_json()


def test_the_reason_of_a_failed_run_is_the_last_line_on_the_screen(
    stand_in: ModelStandIn, model_key: str, tmp_path: Path
) -> None:
    # Both outputs go into one pipe here, as with "2>&1 | tee". The usual output
    # is then kept back, and must be let go before the reason is printed.
    names = ("PATH", "HOME", "XDG_CACHE_HOME", "COPILOT_CLI_EXTRACT_DIR")
    environment = {name: os.environ[name] for name in names if name in os.environ}
    environment |= {
        "PYTHONPATH": "../backend",
        "NO_PROXY": "127.0.0.1",
        "POC_MODEL_API_KEY": model_key,
        "POC_MODEL_PROVIDER_ADDRESS": stand_in.address,
        "EVALUATION_LOG_DIRECTORY": str(tmp_path / "logs"),
        "EVALUATION_RUNS_DIRECTORY": str(tmp_path / "runs"),
    }
    for _ in range(3):
        stand_in.fail(401)
    command = "uv run --no-sync python -m runner.run_questions --number 1 --no-judge"

    # The command is fixed in this file, never taken from input.
    finished = subprocess.run(  # noqa: S603
        command.split(),
        cwd=EVALUATION_FOLDER,
        check=False,
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=COMMAND_WAIT_SECONDS,
    )

    assert finished.returncode == 1
    assert finished.stdout.endswith(
        "Status: success\n"
        "No question of this run has a finished answer: 0 of 1. "
        "Each run of a question is counted on its own.\n"
    )
