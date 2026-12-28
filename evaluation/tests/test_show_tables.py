# Tests of the tables. The logs are made up: the judges are "mockllm", with
# planned replies, and each log is written and read by Inspect. No agent runs here.
from pathlib import Path

import pytest
from inspect_ai.dataset import Sample
from inspect_ai.log import write_eval_log
from inspect_ai.scorer import Scorer
from test_scorers import (
    ALIGNED,
    NO_VERDICT,
    NOT_ALIGNED,
    PlannedJudge,
    question,
    score_all,
)

from runner.config import EvaluationSettings
from runner.run_controls import run_controls
from runner.score_again import finished_answers, name_scorers, read_log, score_again
from runner.scorers import (
    completeness,
    correctness,
    document_recall,
    not_attempted,
)
from runner.show_tables import main

Replies = dict[str, str | list[str]]


def scored_by(judge: PlannedJudge) -> list[Scorer]:
    return [document_recall(), correctness(judge.model), completeness(judge.model)]


def make_log(
    tmp_path: Path, judges: list[PlannedJudge], *questions: Sample, runs: int = 1
) -> Path:
    # The first judge scores in the run, and each other one in a later scoring.
    first, *others = judges
    log = score_all(tmp_path, scored_by(first), *questions, runs=runs)
    log_file = Path(log.location)
    for judge in others:
        log = read_log(log_file)
        scorers = name_scorers(log, judge.model)
        write_eval_log(score_again(log, finished_answers(log), scorers), log_file)
    return log_file


def judges_of_answers(one: list[str], other: list[str]) -> list[PlannedJudge]:
    # The reply number n of a list is the one for the question number n.
    return [
        PlannedJudge({f"question {n}?": reply for n, reply in enumerate(replies)}, name)
        for name, replies in (("one", one), ("other", other))
    ]


def printed_by(log_file: Path, capsys: pytest.CaptureFixture[str]) -> str:
    # With one space between two words, so that no test depends on the width of a
    # column.
    capsys.readouterr()
    assert main([str(log_file)]) == 0
    lines = capsys.readouterr().out.splitlines()
    return "\n".join(" ".join(line.split()) for line in lines)


def test_the_four_counts_and_the_kappa_of_two_judges(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Both yes: 4. Only the first yes: 1. Only the second yes: 2. Both no: 3.
    one = [ALIGNED] * 5 + [NOT_ALIGNED] * 5
    other = [ALIGNED] * 4 + [NOT_ALIGNED] + [ALIGNED] * 2 + [NOT_ALIGNED] * 3
    log_file = make_log(
        tmp_path, judges_of_answers(one, other), *(question(str(n)) for n in range(10))
    )

    # The same verdict: 7 of 10. By chance: the first says yes 5 times of 10 and
    # the second 6 times, so 0.5 x 0.6 + 0.5 x 0.4 = 0.5. The kappa is
    # (0.7 - 0.5) / (1 - 0.5) = 0.4.
    assert (
        "correctness: mockllm/one (rows) and mockllm/other (columns)\n"
        "yes no\n"
        "yes 4 1\n"
        "no 2 3\n"
        "Pairs of verdicts: 10\n"
        "Left out, a verdict is missing: 0\n"
        "Share with the same verdict: 0.700\n"
        "Cohen's kappa: 0.400\n"
    ) in printed_by(log_file, capsys)


def test_each_fact_is_a_row_of_its_own(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    facts = ["Maple", "Basalt", "Tin", "Ice"]
    one: Replies = {"aligned": ALIGNED, "Maple": "yes", "Basalt": "yes", "": "no"}
    other: Replies = {"aligned": ALIGNED, "Maple": "yes", "": "no"}
    log_file = make_log(
        tmp_path,
        [PlannedJudge(one, "one"), PlannedJudge(other, "other")],
        question("a", answer_facts=facts),
    )

    # The same: 3 of 4. By chance: 0.5 x 0.25 + 0.5 x 0.75 = 0.5. The kappa is
    # (0.75 - 0.5) / (1 - 0.5) = 0.5.
    assert (
        "single facts: mockllm/one (rows) and mockllm/other (columns)\n"
        "yes no\n"
        "yes 1 1\n"
        "no 0 2\n"
        "Pairs of verdicts: 4\n"
        "Left out, a verdict is missing: 0\n"
        "Share with the same verdict: 0.750\n"
        "Cohen's kappa: 0.500"
    ) in printed_by(log_file, capsys)


def test_a_verdict_that_one_judge_never_gives_is_a_zero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    judges = judges_of_answers([ALIGNED, NOT_ALIGNED], [ALIGNED, ALIGNED])
    log_file = make_log(tmp_path, judges, question("0"), question("1"))

    # The same: 1 of 2, and by chance 0.5 x 1 + 0.5 x 0 = 0.5. So the kappa is 0.
    printed = printed_by(log_file, capsys)
    assert "yes no\nyes 1 0\nno 1 0\nPairs of verdicts: 2\n" in printed
    assert "Share with the same verdict: 0.500\nCohen's kappa: 0.000\n" in printed


def test_the_kappa_is_not_defined_with_one_single_verdict(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    judges = judges_of_answers([ALIGNED] * 3, [ALIGNED] * 3)
    log_file = make_log(tmp_path, judges, *(question(str(n)) for n in range(3)))

    printed = printed_by(log_file, capsys)
    assert "yes no\nyes 3 0\nno 0 0\nPairs of verdicts: 3\n" in printed
    assert "Share with the same verdict: 1.000\nCohen's kappa: not defined\n" in printed


def test_a_pair_with_a_missing_verdict_is_left_out(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    judges = judges_of_answers(
        [ALIGNED, ALIGNED, NOT_ALIGNED, NOT_ALIGNED],
        [ALIGNED, NOT_ALIGNED, NOT_ALIGNED, NO_VERDICT],
    )
    log_file = make_log(tmp_path, judges, *(question(str(n)) for n in range(4)))

    # Of the three pairs that stay, two are the same. By chance:
    # 2/3 x 1/3 + 1/3 x 2/3 = 4/9. The kappa is (6/9 - 4/9) / (5/9) = 0.4.
    assert (
        "yes no\n"
        "yes 1 1\n"
        "no 0 1\n"
        "Pairs of verdicts: 3\n"
        "Left out, a verdict is missing: 1\n"
        "Share with the same verdict: 0.667\n"
        "Cohen's kappa: 0.400\n"
    ) in printed_by(log_file, capsys)


def test_two_runs_of_one_question_are_two_pairs(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # One question whose verdict differs between its runs, the same way for both
    # judges, and one on which the judges differ in both runs.
    one: Replies = {"question a?": [ALIGNED, NOT_ALIGNED], "question b?": ALIGNED}
    other: Replies = {
        "question a?": [ALIGNED, NOT_ALIGNED],
        "question b?": NOT_ALIGNED,
    }
    log_file = make_log(
        tmp_path,
        [PlannedJudge(one, "one"), PlannedJudge(other, "other")],
        question("a"),
        question("b"),
        runs=2,
    )

    # The same: 2 of 4. By chance: 0.75 x 0.25 + 0.25 x 0.75 = 0.375. The kappa is
    # (0.5 - 0.375) / (1 - 0.375) = 0.2.
    assert (
        "yes no\n"
        "yes 1 2\n"
        "no 0 1\n"
        "Pairs of verdicts: 4\n"
        "Left out, a verdict is missing: 0\n"
        "Share with the same verdict: 0.500\n"
        "Cohen's kappa: 0.200\n"
    ) in printed_by(log_file, capsys)


def test_every_pair_of_judges_is_compared_by_its_first_scorings(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The third judge never gives a verdict. The second scoring by the first judge
    # has another verdict than its first one.
    log_file = make_log(
        tmp_path,
        [
            PlannedJudge({"": ALIGNED}, "one"),
            PlannedJudge({"": NOT_ALIGNED}, "one"),
            PlannedJudge({"": ALIGNED}, "two"),
            PlannedJudge({"": NO_VERDICT}, "three"),
        ],
        question("a"),
    )

    printed = printed_by(log_file, capsys)
    assert (
        "correctness: mockllm/one (rows) and mockllm/two (columns)\n"
        "yes no\nyes 1 0\nno 0 0\n"
    ) in printed
    for name in ("one", "two"):
        assert (
            f"correctness: mockllm/{name} (rows) and mockllm/three (columns)\n"
            "yes no\nyes 0 0\nno 0 0\n"
            "Pairs of verdicts: 0\n"
            "Left out, a verdict is missing: 1\n"
            "Share with the same verdict: not defined\n"
            "Cohen's kappa: not defined\n"
        ) in printed
    assert "correctness mockllm/three 1 0 1 1.000\n" in printed


def test_the_verdicts_that_changed_between_three_scorings(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The question "unclear" has two verdicts that differ, and one that is missing.
    # Its one fact has no verdict one time, so its whole answer has none either.
    # The fact Maple changes too, and with it the verdict on its whole answer. The
    # answer "stays" lacks a verdict on one fact one time, and another fact that is
    # not found: it does not pass, whatever the missing verdict would be.
    facts: Replies = {"Maple": "yes", "Basalt": "no", "Tin": "yes"}
    plans: list[Replies] = [
        {"question changes?": ALIGNED, "question unclear?": ALIGNED},
        {"question changes?": NOT_ALIGNED, "question unclear?": NO_VERDICT},
        {"question changes?": ALIGNED, "question unclear?": NOT_ALIGNED},
    ]
    plans[1] = {**plans[1], "Maple": "no", "Tin": "Perhaps."}
    log_file = make_log(
        tmp_path,
        [PlannedJudge({"question stays?": ALIGNED, **facts, **plan}) for plan in plans],
        question("changes", answer_facts=["Maple"]),
        question("stays", answer_facts=["Basalt", "Tin"]),
        question("unclear", answer_facts=["Tin"]),
    )

    printed = printed_by(log_file, capsys)
    assert (
        "score judge scorings the same changed a verdict is missing\n"
        "completeness mockllm/planned 3 1 1 1\n"
        "correctness mockllm/planned 3 1 1 1\n"
        "single facts mockllm/planned 3 1 1 2\n"
    ) in printed
    assert (
        "score judge scoring with a verdict with no verdict share with no verdict\n"
        "completeness mockllm/planned 1 3 0 0.000\n"
        "completeness mockllm/planned 2 2 1 0.333\n"
        "completeness mockllm/planned 3 3 0 0.000\n"
        "correctness mockllm/planned 1 3 0 0.000\n"
        "correctness mockllm/planned 2 2 1 0.333\n"
        "correctness mockllm/planned 3 3 0 0.000\n"
        "single facts mockllm/planned 1 4 0 0.000\n"
        "single facts mockllm/planned 2 2 2 0.500\n"
        "single facts mockllm/planned 3 4 0 0.000\n"
    ) in printed
    assert "This is no log of the controls." in printed
    assert "This log has no scorings of two judges." in printed


@pytest.mark.usefixtures("three_questions")
def test_the_controls_are_counted_for_each_kind(
    capsys: pytest.CaptureFixture[str],
) -> None:
    def about(name: str, answer: str) -> str:
        # The part of the prompt with the expected answer and the given text.
        return (
            f"The expected answer of {name}.\n```\n\n"
            f"## Candidate Answer\n```\n{answer}\n```"
        )

    # "Solution" passes, which is wrong. A full stop gets no verdict. One request
    # about "I do not know" fails. The fact of the second question is not found.
    judge = PlannedJudge(
        {
            about("one", "The expected answer of one."): ALIGNED,
            about("two", "The expected answer of two."): ALIGNED,
            about("none", "I do not know"): ALIGNED,
            about("two", "I do not know"): "ERROR",
            "Candidate Answer\n```\nSolution\n```": ALIGNED,
            "Candidate Answer\n```\n.\n```": NO_VERDICT,
            "The fact of one.": "yes",
            "The fact of two.": "no",
            "": NOT_ALIGNED,
        }
    )
    log = run_controls(EvaluationSettings(), judge.model)
    assert log is not None

    printed = printed_by(Path(log.location), capsys)
    assert (
        "score kind controls as expected other verdict no verdict or error\n"
        "completeness expected_answer_must_pass 2 1 1 0\n"
        "correctness answer_of_another_question_must_fail 3 3 0 0\n"
        "correctness does_not_know_must_fail 2 1 0 1\n"
        "correctness does_not_know_must_pass 1 1 0 0\n"
        "correctness expected_answer_must_pass 2 2 0 0\n"
        "correctness full_stop_must_fail 3 0 0 3\n"
        "correctness solution_must_fail 3 0 3 0\n"
    ) in printed
    assert "correctness mockllm/planned 1 10 4 0.286\n" in printed
    assert "No judge scored this log more than once." in printed


def test_an_answer_that_was_scored_later_is_counted_with_its_old_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The first question has no answer. The first judge failed on the second one.
    no_answer = question("no answer", answer_facts=["Tin"])
    assert no_answer.metadata is not None
    del no_answer.metadata["made_up_answer"]
    log_file = make_log(
        tmp_path,
        [
            PlannedJudge({"question judge failed?": "ERROR", "": ALIGNED}, "one"),
            PlannedJudge({"aligned": ALIGNED, "": "yes"}, "other"),
        ],
        no_answer,
        question("judge failed", answer_facts=["Maple", "Basalt"]),
        question("good"),
    )

    printed = printed_by(log_file, capsys)
    assert "Answers: 2\nLeft out, with no finished answer: 1\n" in printed
    assert "correctness mockllm/one 1 1 1 0.500\n" in printed
    assert "correctness mockllm/other 1 2 0 0.000\n" in printed
    # The facts are known from the question, also when no request about them was
    # sent.
    assert "single facts mockllm/one 1 0 2 1.000\n" in printed
    assert "single facts mockllm/other 1 2 0 0.000\n" in printed


def test_a_long_list_of_facts_is_counted_when_the_judge_failed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Inspect leaves a value of more than 1,024 characters out of its short form of
    # a log. With a failed judge, the facts are known from the question only.
    facts = [f"Fact {number}: {'a long text ' * 10}" for number in range(12)]
    judge = PlannedJudge({"": "ERROR"})
    log_file = make_log(tmp_path, [judge], question("a", answer_facts=facts))

    printed = printed_by(log_file, capsys)
    assert "single facts mockllm/planned 1 0 12 1.000\n" in printed


def test_a_log_with_no_finished_answer_says_so(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    no_answer = question("no answer")
    assert no_answer.metadata is not None
    del no_answer.metadata["made_up_answer"]
    log_file = make_log(tmp_path, [PlannedJudge({"": ALIGNED})], no_answer)

    printed = printed_by(log_file, capsys)
    assert "Answers: 0\nLeft out, with no finished answer: 1\n" in printed
    assert "This log has no finished answer.\n" in printed
    assert "No judge scored this log.\n" not in printed


def test_a_log_that_no_judge_scored_gives_a_line_for_each_part(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = Path(score_all(tmp_path, document_recall(), question("a")).location)
    content = log_file.read_bytes()

    printed = printed_by(log_file, capsys)

    assert "This is no log of the controls." in printed
    assert "No judge scored this log.\n" in printed
    assert "No judge scored this log more than once." in printed
    assert "This log has no scorings of two judges." in printed
    assert log_file.read_bytes() == content


def test_a_file_that_is_no_log_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = tmp_path / "text.eval"
    file.write_text("This is no log.", encoding="utf-8")

    assert main([str(file)]) == 1

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("Inspect cannot read this file as a log: ")
    assert captured.err.count("\n") == 1


def test_the_answers_that_were_classed_as_not_attempted(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The first judge gives no class for the question "b" the first time, and
    # another class for "a" and for "b" the second time. For "d" it goes from
    # "incorrect" to "correct". The judge "mute" never gives a class.
    first = PlannedJudge({}, "one", classes={"n a?": "C", "n b?": "C.", "": "B"})
    log = score_all(
        tmp_path, not_attempted(first.model), *(question(name) for name in "abd")
    )
    log_file = Path(log.location)
    for name, classes in (
        ("one", {"": "A"}),
        ("other", {"": "C"}),
        ("mute", {"": "CORRECT"}),
    ):
        judge = PlannedJudge({"": ALIGNED}, name, classes={**classes})
        log = read_log(log_file)
        # The first log has no correctness, so the number is given here.
        number = "_scoring_2" if name == "one" else ""
        scorers = {f"not_attempted_{name}{number}": not_attempted(judge.model)}
        write_eval_log(score_again(log, finished_answers(log), scorers), log_file)

    printed = printed_by(log_file, capsys)
    # A missing verdict is no answer "with a verdict", and it is no 0 in the share.
    assert (
        '== Answers that the grader of SimpleQA classed as "not attempted"\n'
        "judge scoring with a verdict not attempted share\n"
        "mockllm/mute 1 0 0 not defined\n"
        "mockllm/one 1 2 1 0.500\n"
        "mockllm/one 2 3 0 0.000\n"
        "mockllm/other 1 3 3 1.000\n"
        "The share is over the answers with a verdict"
    ) in printed
    assert (
        "the class 'not attempted' mockllm/mute 1 0 3 1.000\n"
        "the class 'not attempted' mockllm/one 1 2 1 0.333\n"
        "the class 'not attempted' mockllm/one 2 3 0 0.000\n"
        "the class 'not attempted' mockllm/other 1 3 0 0.000\n"
    ) in printed
    # From "incorrect" to "correct" is the same here, and a line says so.
    meaning = (
        "For the class 'not attempted', yes is \"not attempted\" and no is another "
        'class.\nSo "correct" and "incorrect" count as the same there.\n'
    )
    assert f"the class 'not attempted' mockllm/one 2 1 1 1\n{meaning}" in printed
    assert (
        "the class 'not attempted': mockllm/one (rows) and mockllm/other (columns)\n"
        "yes no\nyes 1 0\nno 1 0\n"
        "Pairs of verdicts: 2\n"
    ) in printed
    assert printed.count('So "correct" and "incorrect" count as the same') == 2
    assert "know" not in printed


@pytest.mark.usefixtures("three_questions")
def test_the_controls_have_no_expected_class_of_simpleqa(
    capsys: pytest.CaptureFixture[str],
) -> None:
    judge = PlannedJudge(
        {"": ALIGNED},
        classes={
            "Predicted answer: I do not know\n": "C",
            "Predicted answer: Solution\n": "C.",
            "": "B",
        },
    )
    log = run_controls(EvaluationSettings(), judge.model)
    assert log is not None

    printed = printed_by(Path(log.location), capsys)
    _, about_controls, about_class, *_ = printed.split("\n== ")
    assert about_controls.startswith("The controls: ")
    assert "not attempted" not in about_controls
    assert (
        "kind judge scoring with a verdict not attempted share\n"
        "answer_of_another_question_must_fail mockllm/planned 1 3 0 0.000\n"
        "does_not_know_must_fail mockllm/planned 1 2 2 1.000\n"
        "does_not_know_must_pass mockllm/planned 1 1 1 1.000\n"
        "expected_answer_must_pass mockllm/planned 1 2 0 0.000\n"
        "full_stop_must_fail mockllm/planned 1 3 0 0.000\n"
        "solution_must_fail mockllm/planned 1 0 0 not defined"
    ) in about_class
    assert "the class 'not attempted' mockllm/planned 1 11 3 0.214\n" in printed


def test_a_log_without_the_class_of_simpleqa_says_so(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = make_log(tmp_path, [PlannedJudge({"": ALIGNED})], question("a"))

    printed = printed_by(log_file, capsys)
    assert "No judge was asked for the class of an answer.\n" in printed


def test_two_judges_without_the_class_get_no_empty_block_for_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A log from before this score, with a second judge that was not asked for it
    # either.
    judges = [PlannedJudge({"": ALIGNED}, name) for name in ("one", "other")]
    log = score_all(
        tmp_path, [correctness(judge.model) for judge in judges], question("a")
    )

    printed = printed_by(Path(log.location), capsys)
    assert "correctness: mockllm/one (rows) and mockllm/other (columns)\n" in printed
    assert "the class 'not attempted'" not in printed
