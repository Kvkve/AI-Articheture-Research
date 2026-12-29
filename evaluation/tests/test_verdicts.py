# Tests of the lines on missing verdicts, with a judge that is "mockllm". Those of
# the two commands that print them are in test_run_with_judge.py and
# test_score_again.py.
from pathlib import Path

import pytest
from test_scorers import ALIGNED, NO_VERDICT, PlannedJudge, question, score_all

from runner.scorers import completeness, correctness
from runner.verdicts import print_missing_verdicts


def test_each_run_of_a_question_is_counted_on_its_own(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The judge gives a verdict on the first run of the question only.
    judge = PlannedJudge({"": [ALIGNED, NO_VERDICT]})
    log = score_all(tmp_path, correctness(judge.model), question("a"), runs=2)
    capsys.readouterr()

    assert print_missing_verdicts(log)

    # Inspect counts the question, and it has a score.
    assert log.results is not None
    assert {score.unscored_samples for score in log.results.scores} == {0}
    assert capsys.readouterr().err == (
        "WARNING: verdicts for correctness by mockllm/planned: 1 of the 2 that were "
        "wanted are missing. Each run of a question is counted on its own.\n"
    )


def test_a_single_fact_with_no_verdict_gives_a_warning(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The fact Tin was not found, so the whole answer has a verdict.
    judge = PlannedJudge({"Maple": "Perhaps.", "Tin": "no"})
    log = score_all(
        tmp_path,
        completeness(judge.model),
        question("a", answer_facts=["Maple", "Tin"]),
    )
    capsys.readouterr()

    assert print_missing_verdicts(log)

    assert capsys.readouterr().err == (
        "WARNING: verdicts for single facts by mockllm/planned: 1 of the 2 that were "
        "wanted are missing. Each run of a question is counted on its own.\n"
    )
