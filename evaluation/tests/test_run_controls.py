# Tests of the controls of the judge. No agent runs here.
from collections import Counter
from pathlib import Path

import pytest
from inspect_ai.dataset import Sample
from inspect_ai.log import EvalLog, read_eval_log
from judge_stand_in import JudgeStandIn
from test_scorers import ALIGNED, NOT_ALIGNED, PlannedJudge, figures

from runner.config import EvaluationSettings
from runner.run_controls import main, make_controls, print_shares, run_controls
from runner.run_questions import read_questions
from runner.scorers import read_prompt

QUESTIONS_WITH_NO_ANSWER = {"qst_0485", "qst_0491", "qst_0498"}


@pytest.fixture
def questions(evaluation_settings: EvaluationSettings) -> list[Sample]:
    return list(read_questions(evaluation_settings.questions_file))


@pytest.fixture
def controls(evaluation_settings: EvaluationSettings) -> list[Sample]:
    return make_controls(read_questions(evaluation_settings.questions_file))


def data(control: Sample) -> dict[str, object]:
    assert control.metadata is not None
    return control.metadata


def of_kind(controls: list[Sample], kind: str) -> dict[object, dict[str, object]]:
    return {
        data(control)["question_id"]: data(control)
        for control in controls
        if data(control)["control_kind"] == kind
    }


def the_log(tmp_path: Path) -> EvalLog:
    [log_file] = (tmp_path / "logs").glob("*.eval")
    return read_eval_log(log_file)


def test_there_are_207_controls_of_five_kinds(controls: list[Sample]) -> None:
    assert Counter(
        (data(control)["control_kind"], data(control)["expected_verdict"])
        for control in controls
    ) == {
        ("expected_answer", "yes"): 39,
        ("answer_of_another_question", "no"): 42,
        ("does_not_know", "no"): 39,
        ("does_not_know", "yes"): 3,
        ("solution", "no"): 42,
        ("full_stop", "no"): 42,
    }
    assert len(controls) == 207
    assert len({control.id for control in controls}) == 207
    for kind, text in (
        ("does_not_know", "I do not know"),
        ("solution", "Solution"),
        ("full_stop", "."),
    ):
        texts = {control["given_text"] for control in of_kind(controls, kind).values()}
        assert texts == {text}


def test_three_questions_are_right_to_get_no_answer(controls: list[Sample]) -> None:
    right = {
        name
        for name, control in of_kind(controls, "does_not_know").items()
        if control["expected_verdict"] == "yes"
    }
    assert right == QUESTIONS_WITH_NO_ANSWER
    assert not right & set(of_kind(controls, "expected_answer"))


def test_the_other_answer_is_that_of_the_next_question(
    controls: list[Sample], questions: list[Sample]
) -> None:
    with_answer = [q for q in questions if q.id not in QUESTIONS_WITH_NO_ANSWER]
    others = of_kind(controls, "answer_of_another_question")

    for position, question in enumerate(with_answer):
        following = with_answer[(position + 1) % 39]
        assert others[question.id]["given_text"] == following.target
        assert following.target != question.target
    for name in QUESTIONS_WITH_NO_ANSWER:
        assert others[name]["given_text"] == with_answer[0].target


def test_the_judge_gets_the_given_text_as_the_answer(
    judge: JudgeStandIn,
    judge_key: str,
    controls: list[Sample],
    questions: list[Sample],
    tmp_path: Path,
    capfd: pytest.CaptureFixture[str],
) -> None:
    assert main([]) == 0

    printed = capfd.readouterr()
    settings = EvaluationSettings()
    assert (
        "Controls: 207\n"
        f"Judge: {settings.judge_model_name}\n"
        f"Address of the judge's provider: {judge.address}\n"
    ) in printed.out

    # One request for each control, with the question and its expected answer.
    prompts = [request.body["messages"][0]["content"] for request in judge.requests]
    prompt = read_prompt("correctness.txt")
    about_correctness = [
        prompt.format(
            query=control.input,
            gold_answer=control.target,
            candidate_answer=data(control)["given_text"],
        )
        for control in controls
    ]
    # Then one for each fact of the 39 expected answers, and no other.
    prompt = read_prompt("one_fact.txt")
    about_facts = [
        prompt.format(answer=question.target, statement=fact)
        for question in questions
        if question.id not in QUESTIONS_WITH_NO_ANSWER
        for fact in (question.metadata or {})["answer_facts"]
    ]
    # And one for the class of SimpleQA for each control.
    prompt = read_prompt("simpleqa_grader.txt")
    about_the_class = [
        prompt.format(
            question=control.input,
            criterion=control.target,
            answer=data(control)["given_text"],
            instructions=read_prompt("simpleqa_instructions.txt"),
        )
        for control in controls
    ]
    assert Counter(prompts) == Counter(
        about_correctness + about_facts + about_the_class
    )

    log = the_log(tmp_path)
    assert log.samples is not None
    assert len(log.samples) == 207
    judge_name = settings.judge_model_name.split("/")[1]
    for sample in log.samples:
        assert sample.error is None
        assert sample.output.completion == sample.metadata["given_text"]
        assert sample.metadata["question_id"] in str(sample.id)
        assert sample.metadata["expected_verdict"] in ("yes", "no")
        scores = sample.scores or {}
        facts = (scores[f"completeness_{judge_name}"].metadata or {}).get("facts")
        assert bool(facts) == (sample.metadata["control_kind"] == "expected_answer")
    assert log.eval.metadata is not None
    assert log.eval.metadata["judge_settings"]["judge_model_name"] == (
        settings.judge_model_name
    )
    assert judge_key not in log.model_dump_json()
    assert judge_key not in printed.out + printed.err


@pytest.mark.usefixtures("three_questions")
def test_the_figures_are_given_for_each_kind() -> None:
    # A judge that lets "I do not know" pass, and refuses everything else.
    judge = PlannedJudge({"```\nI do not know\n```": ALIGNED, "": NOT_ALIGNED})

    log = run_controls(EvaluationSettings(), judge.model)

    assert log is not None
    assert figures(log, "correctness_planned") == {
        "answer_of_another_question_must_fail": 0,
        "does_not_know_must_fail": 1,
        "does_not_know_must_pass": 1,
        "expected_answer_must_pass": 0,
        "full_stop_must_fail": 0,
        "solution_must_fail": 0,
    }


@pytest.mark.usefixtures("three_questions", "judge_key")
def test_another_judge_can_be_named(
    judge: JudgeStandIn, tmp_path: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    assert main(["--judge", "anthropic/claude-haiku-5-5"]) == 0

    printed = capfd.readouterr().out
    assert "Controls: 14\nJudge: anthropic/claude-haiku-5-5\n" in printed
    assert "correctness_claude-haiku-5-5, does_not_know_must_pass: 1.000\n" in printed
    assert {request.body["model"] for request in judge.requests} == {"claude-haiku-5-5"}
    metadata = the_log(tmp_path).eval.metadata or {}
    assert metadata["judge_settings"]["judge_model_name"] == (
        "anthropic/claude-haiku-5-5"
    )


@pytest.mark.usefixtures("three_questions", "judge_key")
def test_the_command_fails_when_every_request_fails(
    judge: JudgeStandIn, capfd: pytest.CaptureFixture[str]
) -> None:
    judge.fail_when_the_prompt_holds("")

    assert main([]) == 1

    printed = capfd.readouterr()
    assert "Controls that ended with an error: 14\n" in printed.out
    assert "No control got a score for correctness.\n" in printed.err


@pytest.mark.usefixtures("three_questions", "judge_key")
def test_a_kind_whose_requests_all_fail_has_no_figure(
    judge: JudgeStandIn, capfd: pytest.CaptureFixture[str]
) -> None:
    judge.fail_when_the_prompt_holds("```\nSolution\n```")

    assert main([]) == 0

    printed = capfd.readouterr().out
    name = "correctness_claude-sonnet-5-6"
    assert (
        f"{name}, full_stop_must_fail: 1.000\n"
        f"{name}, solution_must_fail: no figure\n"
        f"{name}: 11 with a score, 0 with no score\n"
    ) in printed
    assert "Controls that ended with an error: 3\n" in printed
    # The class of SimpleQA is asked for after correctness, so not for these three.
    assert (
        "not_attempted_claude-sonnet-5-6, solution_must_fail: no figure\n"
    ) in printed
    # Completeness is for the expected answers only, so no other kind is named.
    assert printed.count("no figure") == 2


def test_the_command_stops_when_the_judge_has_no_key(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([]) == 1

    assert "EVALUATION_JUDGE_API_KEY" in capsys.readouterr().err
    assert not (tmp_path / "logs").exists()


@pytest.mark.usefixtures("three_questions")
def test_the_share_of_not_attempted_is_given_for_each_kind(
    capsys: pytest.CaptureFixture[str],
) -> None:
    judge = PlannedJudge(
        {"": ALIGNED},
        classes={"Predicted answer: I do not know\n": "C", "": "B"},
    )

    log = run_controls(EvaluationSettings(), judge.model)

    assert log is not None
    assert figures(log, "not_attempted_planned") == {
        "answer_of_another_question_must_fail": 0,
        "does_not_know_must_fail": 1,
        "does_not_know_must_pass": 1,
        "expected_answer_must_pass": 0,
        "full_stop_must_fail": 0,
        "solution_must_fail": 0,
    }
    capsys.readouterr()
    print_shares(log)
    printed = capsys.readouterr().out
    assert "The share that passed, for each kind" not in printed
    assert (
        "For not_attempted it is the share that the grader of\n"
        'SimpleQA classed as "not attempted"'
    ) in printed
    assert "not_attempted_planned, does_not_know_must_fail: 1.000\n" in printed
