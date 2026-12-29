"""Score the answers of a kept log again, with the same judge or another one.

Start it from the folder evaluation/:

    PYTHONPATH=../backend uv run --no-sync python -m runner.score_again \\
        logs/<name of the log>.eval --judge anthropic/claude-haiku-5-5

It calls no agent: the answers are those of the log. It calls the judge, so with
a real key and the real address it costs money. The new scores go into the same
file, next to the old ones.
"""

import argparse
import sys
from pathlib import Path

from inspect_ai import score
from inspect_ai.log import EvalLog, EvalSample, read_eval_log, write_eval_log
from inspect_ai.model import Model
from inspect_ai.scorer import Scorer

from runner.config import EvaluationSettings
from runner.judge import NoJudgeKeyError, make_judge, print_judge
from runner.run_controls import CONTROLS_TASK
from runner.run_questions import (
    STOPPED_EXIT_CODE,
    keep_local_variables_out_of_the_log,
    print_figures,
)
from runner.scorers import (
    COMPLETENESS,
    CORRECTNESS,
    NOT_ATTEMPTED,
    completeness,
    correctness,
    not_attempted,
    score_name,
)
from runner.verdicts import print_missing_verdicts


class WrongLogError(Exception):
    """The answers of this log cannot be scored again."""


class ScoringFailedError(Exception):
    """Not every answer got its scores, or they could not be written."""


def read_log(log_file: Path) -> EvalLog:
    # Inspect has no error of its own for a file that is no log. What it raises
    # depends on what the file holds.
    try:
        return read_eval_log(log_file)
    except Exception as error:
        raise WrongLogError(
            f"Inspect cannot read this file as a log: {log_file} "
            f"({type(error).__name__})"
        ) from error


def finished_answers(log: EvalLog) -> list[EvalSample]:
    if log.eval.task == CONTROLS_TASK:
        raise WrongLogError(
            "This is a log of the controls. Start runner.run_controls again instead."
        )
    if log.status != "success":
        # Inspect works the figures of such a log out anew, from the new scores
        # only.
        raise WrongLogError(f"The run of this log did not finish: {log.status}.")
    # An answer that ended with an error has no score at all. One whose judge
    # failed has its document recall, which is scored first, so it is scored here.
    answers = [sample for sample in log.samples or [] if sample.scores]
    if not answers:
        raise WrongLogError("This log has no finished answer.")
    return answers


def name_scorers(log: EvalLog, judge: Model) -> dict[str, Scorer]:
    # The first scoring by a judge has the names that a run gives. A later one by
    # the same judge has its number behind them, such as "_scoring_2".
    used = {score.scorer for score in log.results.scores} if log.results else set()
    number = 1
    behind = ""
    while score_name(CORRECTNESS, judge) + behind in used:
        number += 1
        behind = f"_scoring_{number}"
    return {
        score_name(CORRECTNESS, judge) + behind: correctness(judge),
        score_name(COMPLETENESS, judge) + behind: completeness(judge),
        score_name(NOT_ATTEMPTED, judge) + behind: not_attempted(judge),
    }


def score_again(
    log: EvalLog, answers: list[EvalSample], scorers: dict[str, Scorer]
) -> EvalLog:
    # Inspect scores every sample that the log holds, also one with no finished
    # answer. So it gets only the answers. With "copy=False" it writes the scores
    # into these same objects, and the whole list goes back afterwards.
    all_samples = log.samples
    log.samples = answers
    # Inspect keeps the name of each score in the log, with the judge that gave it
    # and the settings of the judge, but not its key.
    scored = score(log, scorers, action="append", copy=False)
    scored.samples = all_samples
    return scored


def score_and_write(
    log: EvalLog, answers: list[EvalSample], scorers: dict[str, Scorer], log_file: Path
) -> EvalLog:
    # Inspect has no way to go on past one answer whose request to the judge
    # failed for good. The file is written only when every answer has its scores,
    # and Inspect puts the new file in the place of the old one in one step. So
    # whatever fails here leaves the kept log as it was.
    try:
        scored = score_again(log, answers, scorers)
        write_eval_log(scored, log_file)
    except Exception as error:
        # The error of Inspect holds the whole request. Its cause is what the
        # provider said.
        reason = error.__cause__ or error
        raise ScoringFailedError(
            "The scoring failed. The log is unchanged. "
            f"{type(reason).__name__}: {reason}"
        ) from error
    return scored


def read_arguments(arguments: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="runner.score_again",
        description="Score the answers of a kept log again with a judge.",
    )
    parser.add_argument("log_file", type=Path, help="the log of a run")
    parser.add_argument(
        "--judge",
        help="the model that scores, with its provider in front; "
        "by default the one of the settings",
    )
    values = parser.parse_args(arguments)
    if not values.log_file.is_file():
        parser.error(f"there is no file {values.log_file}")
    return values


def main(arguments: list[str]) -> int:
    values = read_arguments(arguments)
    keep_local_variables_out_of_the_log()
    settings = EvaluationSettings()
    if values.judge is not None:
        settings = settings.model_copy(update={"judge_model_name": values.judge})
    try:
        judge = make_judge(settings)
        log = read_log(values.log_file)
        answers = finished_answers(log)
    except (NoJudgeKeyError, WrongLogError) as error:
        print(error, file=sys.stderr)
        return 1
    scorers = name_scorers(log, judge)
    print(f"Answers to score: {len(answers)}")
    print(f"Left out, with no finished answer: {len(log.samples or []) - len(answers)}")
    print(f"Names of the scores: {', '.join(scorers)}")
    print_judge(settings)
    try:
        scored = score_and_write(log, answers, scorers, values.log_file)
    except KeyboardInterrupt:
        print("The scoring was stopped. The log is unchanged.", file=sys.stderr)
        return STOPPED_EXIT_CODE
    except ScoringFailedError as error:
        print(error, file=sys.stderr)
        return 1
    new_scores = scored.results.scores if scored.results else []
    print_figures([score for score in new_scores if score.scorer in scorers])
    # Let go at once, so that the lines on the error output come below it, also in a
    # file or a pipe.
    print(f"Log: {values.log_file}", flush=True)
    # The verdicts of the other scores are paid for, so the scores stay in the log.
    every_score_has_a_verdict = print_missing_verdicts(
        scored, scorers, note="The new scores are in the log."
    )
    return 0 if every_score_has_a_verdict else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
