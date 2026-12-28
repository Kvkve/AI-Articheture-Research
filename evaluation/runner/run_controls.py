"""Check the judge with controls: texts whose right verdict is known.

Start it from the folder evaluation/:

    PYTHONPATH=../backend uv run --no-sync python -m runner.run_controls

Each control puts a given text in the place of an answer to a test question. No
agent and no model is asked for an answer. The judge is asked, so with a real key
and the real address it costs money.
"""

import argparse
import sys
from collections import deque
from importlib.metadata import version
from pathlib import Path

from inspect_ai import Task, eval, task
from inspect_ai.dataset import Dataset, MemoryDataset, Sample
from inspect_ai.log import EvalLog, EvalScore
from inspect_ai.model import Model, ModelOutput
from inspect_ai.scorer import grouped, mean
from inspect_ai.solver import Generate, Solver, TaskState, solver

from runner.config import EvaluationSettings
from runner.judge import NoJudgeKeyError, make_judge, print_judge
from runner.run_questions import (
    LOGGED_JUDGE_SETTINGS,
    STOPPED_EXIT_CODE,
    keep_local_variables_out_of_the_log,
    read_questions,
)
from runner.scorers import (
    CORRECTNESS,
    NO_VERDICT_IS_WRONG,
    NO_VERDICT_LEFT_OUT,
    completeness,
    correctness,
    not_attempted,
    score_name,
)

CONTROLS_TASK = "controls"

# The documents hold no answer to the questions of this type. Their expected
# answer only says what an answer must state, so it is no control itself.
NO_ANSWER_TYPE = "info_not_found"

EXPECTED_ANSWER = "expected_answer"
ANSWER_OF_ANOTHER_QUESTION = "answer_of_another_question"
DOES_NOT_KNOW = "does_not_know"

# The kinds whose text is the same for every question.
SHORT_TEXTS = {
    DOES_NOT_KNOW: "I do not know",
    "solution": "Solution",
    "full_stop": ".",
}

# One figure for each kind. A figure over all kinds would say nothing, because
# some must pass and others must fail.
FIGURES_FOR_EACH_KIND = [grouped(mean(), "kind_and_expected_verdict", all=False)]


def make_control(question: Sample, kind: str, given_text: str, passes: bool) -> Sample:
    metadata = question.metadata or {}
    return Sample(
        id=f"{question.id}_{kind}",
        input=question.input,
        target=question.target,
        metadata={
            "question_id": question.id,
            "question_type": metadata["question_type"],
            "control_kind": kind,
            # As the judge says it for correctness.
            "expected_verdict": "yes" if passes else "no",
            # The figures are grouped by this. "I do not know" is right for a few
            # questions, and those must not hide among the others.
            "kind_and_expected_verdict": (
                f"{kind}_must_{'pass' if passes else 'fail'}"
            ),
            "given_text": given_text,
            # Completeness asks the judge once for each fact. Only the expected
            # answer is scored for it, so the other kinds get no fact.
            "answer_facts": (
                metadata["answer_facts"] if kind == EXPECTED_ANSWER else []
            ),
        },
    )


def make_controls(questions: Dataset) -> list[Sample]:
    with_answer: list[Sample] = []
    without_answer: list[Sample] = []
    for question in questions:
        question_type = (question.metadata or {})["question_type"]
        if question_type == NO_ANSWER_TYPE:
            without_answer.append(question)
        else:
            with_answer.append(question)

    controls: list[Sample] = []
    # Each question gets the expected answer of the next one, and the last gets
    # that of the first.
    other_answers = deque(str(question.target) for question in with_answer)
    other_answers.rotate(-1)
    for question, other_answer in zip(with_answer, other_answers, strict=True):
        controls += [
            make_control(question, EXPECTED_ANSWER, str(question.target), True),
            make_control(question, ANSWER_OF_ANOTHER_QUESTION, other_answer, False),
        ]
    first_answer = str(with_answer[0].target)
    controls += [
        make_control(question, ANSWER_OF_ANOTHER_QUESTION, first_answer, False)
        for question in without_answer
    ]
    controls += [
        make_control(
            question,
            kind,
            text,
            passes=kind == DOES_NOT_KNOW and question in without_answer,
        )
        for kind, text in SHORT_TEXTS.items()
        for question in questions
    ]
    return controls


@solver
def give_the_text() -> Solver:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        # "generate" would ask a model for an answer.
        state.output = ModelOutput.from_content(
            CONTROLS_TASK, state.metadata["given_text"]
        )
        return state

    return solve


@task(name=CONTROLS_TASK)
def controls(judge: Model, questions_file: str) -> Task:
    questions = read_questions(Path(questions_file))
    return Task(
        dataset=MemoryDataset(make_controls(questions), name=questions.name),
        solver=give_the_text(),
        scorer=[
            correctness(judge, FIGURES_FOR_EACH_KIND),
            completeness(judge, FIGURES_FOR_EACH_KIND),
            not_attempted(judge, FIGURES_FOR_EACH_KIND),
        ],
    )


def run_controls(settings: EvaluationSettings, judge: Model) -> EvalLog | None:
    # Gives back the log, or None when a person stopped the run.
    all_controls = controls(judge, str(settings.questions_file))
    print(f"Controls: {len(all_controls.dataset)}")
    print_judge(settings)
    logs = eval(
        all_controls,
        # Inspect calls only the judge, which the scorers hold.
        model=None,
        log_dir=str(settings.log_directory),
        log_format="eval",
        metadata={
            "package_versions": {"anthropic": version("anthropic")},
            "judge_settings": settings.model_dump(
                mode="json", include=LOGGED_JUDGE_SETTINGS
            ),
        },
        # No more at once than the judge has connections. Otherwise the time that
        # a control waits for a connection would count against its time limit.
        max_samples=settings.judge_max_connections,
        # An error in one control must not stop the others.
        fail_on_error=False,
        time_limit=settings.question_time_limit_seconds,
        # As in run_questions.py: no socket, and no copy in the home folder.
        ctl_server=False,
        log_realtime=False,
    )
    return logs[0] if logs else None


def groups_of(score: EvalScore, log: EvalLog) -> list[str]:
    # Read from the controls and not from the figures, because Inspect leaves a
    # group out when none of its controls has a score.
    only_expected_answers = score.name in (NO_VERDICT_IS_WRONG, NO_VERDICT_LEFT_OUT)
    return sorted(
        {
            control.metadata["kind_and_expected_verdict"]
            for control in log.samples or []
            if not only_expected_answers
            or control.metadata["control_kind"] == EXPECTED_ANSWER
        }
    )


def print_shares(log: EvalLog) -> None:
    # Of the texts that must fail, the best share is 0 for correctness. A control whose request to
    # the judge failed is in neither number of its score. Completeness has a score
    # only for the expected answers.
    print(
        "The share for each kind of control. For correctness and completeness it is\n"
        "the share that passed. For not_attempted it is the share that the grader of\n"
        'SimpleQA classed as "not attempted": there, "must_pass" and "must_fail" in\n'
        "the name of a kind say nothing about the right share."
    )
    for score in log.results.scores if log.results else []:
        shares = {metric.name: metric.value for metric in score.metrics.values()}
        for group in groups_of(score, log):
            share = f"{shares[group]:.3f}" if group in shares else "no figure"
            print(f"{score.name}, {group}: {share}")
        print(
            f"{score.name}: {score.scored_samples} with a score, "
            f"{score.unscored_samples} with no score"
        )
    # The number of finished samples that Inspect gives is missing just when every
    # control failed: the log then has no results. So the errors are read here.
    errors = [control for control in log.samples or [] if control.error]
    print(f"Controls that ended with an error: {len(errors)}")


def has_a_correctness_score(log: EvalLog, judge: Model) -> bool:
    return any(
        score.name == score_name(CORRECTNESS, judge) and score.scored_samples
        for score in (log.results.scores if log.results else [])
    )


def main(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="runner.run_controls",
        description="Let the judge score texts whose right verdict is known.",
    )
    parser.add_argument(
        "--judge",
        help="the model that scores, with its provider in front; "
        "by default the one of the settings",
    )
    values = parser.parse_args(arguments)
    keep_local_variables_out_of_the_log()
    settings = EvaluationSettings()
    if values.judge is not None:
        settings = settings.model_copy(update={"judge_model_name": values.judge})
    try:
        judge = make_judge(settings)
    except NoJudgeKeyError as error:
        print(error, file=sys.stderr)
        return 1
    log = run_controls(settings, judge)
    if log is None:
        print("The run was stopped. The log holds what was done until then.")
        return STOPPED_EXIT_CODE
    print_shares(log)
    print(f"Log: {log.location}")
    print(f"Status: {log.status}")
    if not has_a_correctness_score(log, judge):
        # Inspect calls such a run a success, because an error stops no control.
        print("No control got a score for correctness.", file=sys.stderr)
        return 1
    return 0 if log.status == "success" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
