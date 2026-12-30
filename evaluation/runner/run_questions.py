"""Run a chosen part of the test questions through the agent of the product.

Start it from the folder evaluation/, for example for the first five questions:

    PYTHONPATH=../backend uv run --no-sync python -m runner.run_questions --number 5

It calls the model that the settings of the product name, and then a judge, the
model that scores the answers. So with real keys and the real addresses it costs
money. The argument --no-judge leaves the scores of the judge out.
"""

import argparse
import asyncio
import os
import secrets
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from typing import Any

from inspect_ai import Task, eval_async, task
from inspect_ai.dataset import Dataset, FieldSpec, json_dataset
from inspect_ai.log import EvalLog, EvalScore
from inspect_ai.model import Model

from app.agent import Agent
from app.agent_tool import AgentTool
from app.config import Settings, get_settings
from app.document_index import DocumentIndexError, check_index, count_documents
from app.knowledge_tools import product_tools
from runner.agent_solver import ask_the_agent
from runner.config import EvaluationSettings
from runner.judge import NoJudgeKeyError, make_judge, print_judge
from runner.product_agent import make_agent
from runner.scorers import (
    completeness,
    correctness,
    document_recall,
    not_attempted,
    repeats,
)
from runner.verdicts import (
    HOW_IT_COUNTS,
    has_a_finished_answer,
    print_missing_verdicts,
)

# The settings that say how the agent answers. They are named one by one, so
# that a new setting that holds a secret cannot come into the log by itself.
LOGGED_SETTINGS = {
    "model_name",
    "model_provider_type",
    "model_provider_address",
    "system_prompt",
    "answer_wait_seconds",
    "most_tool_calls_per_answer",
    "longest_tool_result_characters",
    "document_index_file",
    "most_search_results",
    "search_excerpt_words",
    "most_search_words",
    "longest_search_query_characters",
}

# The same for the settings of the judge. Its key is not among them.
LOGGED_JUDGE_SETTINGS = {
    "judge_model_name",
    "judge_provider_address",
    "judge_max_output_tokens",
    "judge_max_retries",
    "judge_try_time_limit_seconds",
    "judge_max_connections",
}

# python-dateutil is the one package that has another version here than in the
# product. See scripts/compare_lock_files.py.
LOGGED_PACKAGES = ("microsoft-copilot-sdk", "python-dateutil", "anthropic")


# The name of the set in a run with no knowledge.
NO_DOCUMENT_SET = "none"

# What a shell gives for a program that was stopped with Ctrl-C.
STOPPED_EXIT_CODE = 130


class WrongChoiceError(Exception):
    """The questions that were asked for are not in the file."""


@dataclass(frozen=True)
class Choice:
    """Which questions to run. One of the three is set."""

    number: int | None = None
    ids: list[str] | None = None
    question_types: list[str] | None = None


def read_questions(questions_file: Path) -> Dataset:
    return json_dataset(
        str(questions_file),
        FieldSpec(
            input="question",
            target="gold_answer",
            id="question_id",
            metadata=[
                "question_type",
                "source_types",
                "expected_doc_ids",
                "answer_facts",
                "project",
            ],
        ),
    )


def refuse_unknown(kind: str, wanted: list[str], known: set[str]) -> None:
    # Inspect only warns about an unknown id. The run would then be smaller
    # than the person asked for.
    unknown = [name for name in wanted if name not in known]
    if unknown:
        raise WrongChoiceError(f"No question has the {kind}: {', '.join(unknown)}")


def count_chosen(questions: Dataset, choice: Choice) -> int:
    if choice.number is not None:
        return min(choice.number, len(questions))
    if choice.ids is not None:
        refuse_unknown("id", choice.ids, {str(question.id) for question in questions})
        return len(set(choice.ids))
    return len(questions)


@task
def answer_questions(
    agent: Agent,
    model_name: str,
    questions_file: str,
    question_types: list[str] | None = None,
    judge: Model | None = None,
    number_of_repeats: int = 1,
) -> Task:
    questions = read_questions(Path(questions_file))
    if question_types is not None:
        # Inspect has options for a number and for ids, and none for this.
        known = {(question.metadata or {})["question_type"] for question in questions}
        refuse_unknown("category", question_types, known)
        questions = questions.filter(
            lambda question: (
                (question.metadata or {})["question_type"] in question_types
            )
        )
    # The score that needs no judge comes first, so that it is kept when a
    # request to the judge fails.
    scorers = [document_recall()]
    if judge is not None:
        scorers += [correctness(judge), completeness(judge), not_attempted(judge)]
    return Task(
        dataset=questions,
        solver=ask_the_agent(agent, model_name),
        scorer=scorers,
        epochs=repeats(number_of_repeats),
    )


async def ask_runtime_version(agent: Agent, wait_seconds: float) -> str:
    try:
        async with asyncio.timeout(wait_seconds):
            return await agent.runtime_version()
    except TimeoutError:
        raise TimeoutError(
            f"The runtime did not tell its version within {wait_seconds:g} seconds."
        ) from None


def name_run_folder(runs_directory: Path) -> Path:
    # Only the name. The agent makes the folder when it starts, so a choice that
    # is refused before that leaves no empty folder. The random part keeps two
    # runs of the same second apart.
    started_at = datetime.now(UTC).strftime("%Y-%m-%dT%H-%M-%SZ")
    return runs_directory / f"{started_at}-{secrets.token_hex(4)}"


async def run_questions(
    settings: Settings,
    evaluation_settings: EvaluationSettings,
    choice: Choice,
    document_set: str,
    tools: Sequence[AgentTool[Any]],
    judge: Model | None = None,
    number_of_repeats: int = 1,
) -> EvalLog | None:
    # Gives back the log, or None when a person stopped the run. With no judge,
    # the answers get the one score that needs none.
    run_folder = name_run_folder(evaluation_settings.runs_directory)
    agent = make_agent(settings, run_folder / "sessions", tools)
    questions = answer_questions(
        agent,
        settings.model_name,
        str(evaluation_settings.questions_file),
        choice.question_types,
        judge,
        number_of_repeats,
    )
    number_of_questions = count_chosen(questions.dataset, choice)
    index_file = settings.document_index_file
    number_of_documents = None if index_file is None else count_documents(index_file)
    await agent.start()
    try:
        runtime_version = await ask_runtime_version(
            agent, evaluation_settings.runtime_version_wait_seconds
        )
        print(f"Model: {settings.model_name}")
        print(f"Address of the provider: {settings.model_provider_address}")
        print(f"Questions: {number_of_questions}")
        print(f"Runs of each question: {number_of_repeats}")
        if judge is None:
            print("Judge: none", flush=True)
        else:
            print_judge(evaluation_settings)
        # The form of eval() for code that runs on an event loop already. The
        # agent serves the whole run, so it must live on the loop of the run,
        # and eval() makes a loop of its own.
        logs = await eval_async(
            questions,
            # The agent calls its model itself. Inspect calls only the judge,
            # which the scorers hold.
            model=None,
            limit=choice.number,
            sample_id=choice.ids,
            log_dir=str(evaluation_settings.log_directory),
            log_format="eval",
            metadata={
                "document_set": document_set,
                "documents_in_the_index": number_of_documents,
                "runtime_version": runtime_version,
                "package_versions": {name: version(name) for name in LOGGED_PACKAGES},
                "settings": settings.model_dump(mode="json", include=LOGGED_SETTINGS),
                "judge_settings": None
                if judge is None
                else evaluation_settings.model_dump(
                    mode="json", include=LOGGED_JUDGE_SETTINGS
                ),
            },
            # One question at a time, so that the times of one answer do not
            # depend on another one.
            max_samples=1,
            # An error in one question must not stop the others.
            fail_on_error=False,
            time_limit=evaluation_settings.question_time_limit_seconds,
            # Both are for watching a run from another program. The first opens
            # a socket, and the second keeps a copy of the run in the home
            # folder while it goes on.
            ctl_server=False,
            log_realtime=False,
        )
    finally:
        await agent.stop()
    # After a stop, Inspect has written the log of what was done until then, but
    # it gives no log back.
    return logs[0] if logs else None


def print_figures(scores: list[EvalScore]) -> None:
    # The table of Inspect on the screen names neither the way in which repeated
    # runs were put together nor the number of answers with no score, which
    # Inspect leaves out of its figures. With repeated runs, it counts a question
    # as one with no score only when none of its runs has one. A question with an
    # error counts only for the scores that were done before the error, so the two
    # numbers of a score can be fewer than the questions. Inspect prints a warning
    # with the number of errors.
    for score in scores:
        way = f", {score.reducer}" if score.reducer else ""
        [all_questions] = [
            metric.value for metric in score.metrics.values() if metric.name == "all"
        ]
        print(
            f"{score.name}{way}: {all_questions:.3f} "
            f"({score.scored_samples} with a score, "
            f"{score.unscored_samples} with no score)"
        )


def keep_local_variables_out_of_the_log() -> None:
    # With the first variable on 1, Inspect writes the local variables of all
    # code that was running into the log when a question fails. In the agent
    # module and in the SDK, the model key can be in one of them, and in the
    # package that asks the judge, the key of the judge. Inspect also loads a
    # file ".env" when a run begins, and in a terminal of VS Code its values win
    # over those set here. The second variable switches that off.
    os.environ["INSPECT_TRACEBACK_LOCALS"] = "0"
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"


def why_set_and_index_do_not_fit(document_set: str, index_file: Path | None) -> str:
    # The settings come from the shell, so an index that is still named there
    # would give the agent documents in a run that is meant to have none. Gives
    # an empty text when the two fit.
    if document_set == NO_DOCUMENT_SET and index_file is not None:
        return (
            "A run with no knowledge must have no index: --document-set is "
            f"{NO_DOCUMENT_SET}, but POC_DOCUMENT_INDEX_FILE names {index_file}."
        )
    if document_set != NO_DOCUMENT_SET and index_file is None:
        return (
            f"A run with --document-set {document_set} needs the index of that set "
            "in POC_DOCUMENT_INDEX_FILE, which is not set."
        )
    return ""


def read_arguments(arguments: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="runner.run_questions",
        description="Run a part of the test questions through the agent.",
    )
    part = parser.add_mutually_exclusive_group(required=True)
    part.add_argument(
        "--number", type=int, help="run this many questions, from the start of the file"
    )
    part.add_argument("--ids", nargs="+", help="run the questions with these ids")
    part.add_argument(
        "--question-types", nargs="+", help="run the questions of these categories"
    )
    parser.add_argument(
        "--document-set",
        default=NO_DOCUMENT_SET,
        help="the name of the set of documents, for the log; "
        f"'{NO_DOCUMENT_SET}' is a run with no knowledge, and any other name needs "
        "the index of the set in POC_DOCUMENT_INDEX_FILE",
    )
    parser.add_argument(
        "--repeats",
        type=int,
        default=1,
        help="run each question this many times, 1 by default",
    )
    parser.add_argument(
        "--no-judge",
        action="store_true",
        help="leave out the scores that ask a judge: correctness, completeness "
        "and not_attempted",
    )
    values = parser.parse_args(arguments)
    if values.number is not None and values.number < 1:
        parser.error("--number must be at least 1")
    if values.repeats < 1:
        parser.error("--repeats must be at least 1")
    return values


def main(arguments: list[str]) -> int:
    values = read_arguments(arguments)
    settings = get_settings()
    if settings.model_api_key is None:
        # Every question would fail with the same error.
        print("No model key is set. Set POC_MODEL_API_KEY.", file=sys.stderr)
        return 1
    wrong_index = why_set_and_index_do_not_fit(
        values.document_set, settings.document_index_file
    )
    if wrong_index:
        print(wrong_index, file=sys.stderr)
        return 1
    try:
        # As at the start of the backend.
        if settings.document_index_file is not None:
            check_index(settings.document_index_file)
        tools = product_tools(settings)
    except DocumentIndexError as error:
        print(error, file=sys.stderr)
        return 1
    keep_local_variables_out_of_the_log()
    evaluation_settings = EvaluationSettings()
    choice = Choice(values.number, values.ids, values.question_types)
    try:
        judge = None if values.no_judge else make_judge(evaluation_settings)
        log = asyncio.run(
            run_questions(
                settings,
                evaluation_settings,
                choice,
                values.document_set,
                tools,
                judge,
                values.repeats,
            )
        )
    except NoJudgeKeyError as error:
        print(
            f"{error} Or leave the scores of the judge out with --no-judge.",
            file=sys.stderr,
        )
        return 1
    except WrongChoiceError as error:
        print(error, file=sys.stderr)
        return 1
    if log is None:
        print("The run was stopped. The log holds what was done until then.")
        return STOPPED_EXIT_CODE
    print_figures(log.results.scores if log.results else [])
    # Inspect prints the path too, but cuts it at the width of the terminal.
    print(f"Log: {log.location}")
    # Let go at once, so that a reason on the error output comes below it, also in a
    # file or a pipe.
    print(f"Status: {log.status}", flush=True)
    # Inspect calls a run a success when nothing in it was scored, because an error
    # in a question does not stop the others.
    if not has_a_finished_answer(log):
        print(
            "No question of this run has a finished answer: "
            f"0 of {len(log.samples or [])}. {HOW_IT_COUNTS}",
            file=sys.stderr,
        )
        return 1
    every_score_has_a_verdict = print_missing_verdicts(log)
    return 0 if log.status == "success" and every_score_has_a_verdict else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
