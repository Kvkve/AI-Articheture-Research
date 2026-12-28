# Tests of the scorers with made-up answers. The judge is "mockllm", the
# stand-in inside Inspect, with planned replies. No agent runs here.
import math
from collections import Counter
from pathlib import Path
from typing import Any

import pytest
from inspect_ai import Task, eval
from inspect_ai.dataset import Sample
from inspect_ai.log import EvalLog, EvalSample
from inspect_ai.model import (
    ChatMessage,
    GenerateConfig,
    Model,
    ModelOutput,
    ModelUsage,
    get_model,
)
from inspect_ai.scorer import Scorer
from inspect_ai.solver import Generate, Solver, TaskState, solver
from inspect_ai.tool import ToolChoice, ToolInfo
from inspect_ai.util import LimitExceededError

from runner.scorers import (
    NO_VERDICT_IS_WRONG,
    NO_VERDICT_LEFT_OUT,
    completeness,
    correctness,
    document_recall,
    not_attempted,
    read_prompt,
    repeats,
)

ALIGNED = '{"reason": "The same facts.", "aligned": "yes"}'
NOT_ALIGNED = '{"reason": "yes, but the number differs.", "aligned": "no"}'
NO_VERDICT = "The candidate answer is aligned with the gold answer."


class PlannedJudge:
    """Gives the planned reply of the first text that is in the prompt.

    The prompt for the class of SimpleQA has replies of its own, "classes".
    """

    def __init__(
        self,
        replies: dict[str, str | list[str]],
        name: str = "planned",
        usage: ModelUsage | None = None,
        classes: dict[str, str | list[str]] | None = None,
    ) -> None:
        # With no counts, mockllm works them out with a file that it downloads.
        self._usage = usage or ModelUsage(
            input_tokens=1, output_tokens=1, total_tokens=2
        )
        self._replies = self._as_lists(replies)
        self._classes = self._as_lists(classes or {"": "A"})
        self.prompts: list[str] = []
        self.model: Model = get_model(
            f"mockllm/{name}", custom_outputs=self._reply, memoize=False
        )

    @staticmethod
    def _as_lists(replies: dict[str, str | list[str]]) -> dict[str, list[str]]:
        return {
            text: [reply] if isinstance(reply, str) else list(reply)
            for text, reply in replies.items()
        }

    def _reply(
        self,
        messages: list[ChatMessage],
        tools: list[ToolInfo],
        tool_choice: ToolChoice,
        config: GenerateConfig,
    ) -> ModelOutput:
        [message] = messages
        self.prompts.append(message.text)
        asks_for_the_class = read_prompt("simpleqa_instructions.txt") in message.text
        planned = self._classes if asks_for_the_class else self._replies
        replies = next(r for text, r in planned.items() if text in message.text)
        # The last reply of a list stays.
        reply = replies.pop(0) if len(replies) > 1 else replies[0]
        if reply == "ERROR":
            raise RuntimeError("A planned error of the judge.")
        output = ModelOutput.from_content("mockllm/planned", reply)
        output.usage = self._usage
        return output


@solver
def made_up_answer() -> Solver:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        state.output = ModelOutput.from_content(
            state.metadata.get("made_up_model", "made-up"),
            state.metadata["made_up_answer"],
        )
        if state.metadata.get("reaches_the_time_limit"):
            # What Inspect raises itself when the time is over.
            raise LimitExceededError("time", value=2, limit=1)
        return state

    return solve


def question(name: str, answer: str = "An answer.", **metadata: Any) -> Sample:
    return Sample(
        id=name,
        input=f"The question {name}?",
        target=f"The expected answer of {name}.",
        metadata={
            "question_type": "basic",
            "answer_facts": [],
            "expected_doc_ids": [],
            "documents_read": [],
            "made_up_answer": answer,
            **metadata,
        },
    )


def score_all(
    tmp_path: Path, scorer: Scorer | list[Scorer], *questions: Sample, runs: int = 1
) -> EvalLog:
    task = Task(
        dataset=list(questions),
        solver=made_up_answer(),
        scorer=scorer,
        epochs=repeats(runs),
    )
    [log] = eval(
        task,
        model=None,
        log_dir=str(tmp_path),
        display="none",
        fail_on_error=False,
        max_samples=1,
        # As the command does: no socket, and no copy in the home folder.
        ctl_server=False,
        log_realtime=False,
    )
    assert log.status == "success"
    return log


def sample_of(log: EvalLog, name: str) -> EvalSample:
    [sample] = [sample for sample in log.samples or [] if sample.id == name]
    return sample


def value_of(log: EvalLog, name: str, score_name: str) -> Any:
    scores = sample_of(log, name).scores
    assert scores is not None
    return scores[score_name].value


def figures(log: EvalLog, name: str, reducer: str | None = None) -> dict[str, float]:
    assert log.results is not None
    [score] = [
        score
        for score in log.results.scores
        if score.name == name and (reducer is None or score.reducer == reducer)
    ]
    return {metric.name: metric.value for metric in score.metrics.values()}


def counts(log: EvalLog, name: str) -> tuple[int | None, int | None]:
    # The answers with a score, and those with none.
    assert log.results is not None
    [score] = [score for score in log.results.scores if score.name == name]
    return score.scored_samples, score.unscored_samples


def test_correctness_reads_the_verdict_of_the_judge(tmp_path: Path) -> None:
    judge = PlannedJudge(
        {
            "question one": ALIGNED,
            "question two": NOT_ALIGNED,
            "question three": NO_VERDICT,
            "question four": f"```json\n{ALIGNED}\n```",
        }
    )

    log = score_all(
        tmp_path,
        correctness(judge.model),
        *(question(name) for name in ("one", "two", "three", "four")),
    )

    assert value_of(log, "one", "correctness_planned") == "yes"
    assert value_of(log, "two", "correctness_planned") == "no"
    assert math.isnan(value_of(log, "three", "correctness_planned"))
    assert value_of(log, "four", "correctness_planned") == "yes"
    # The answer with no verdict is in no figure, and it is counted.
    assert figures(log, "correctness_planned")["all"] == pytest.approx(2 / 3)
    assert counts(log, "correctness_planned") == (3, 1)


def test_correctness_sends_the_prompt_as_the_dataset_fills_it(tmp_path: Path) -> None:
    judge = PlannedJudge({"": ALIGNED})

    log = score_all(
        tmp_path, correctness(judge.model), question("one", answer="Use {braces}.")
    )

    assert judge.prompts == [
        read_prompt("correctness.txt").format(
            query="The question one?",
            gold_answer="The expected answer of one.",
            candidate_answer="Use {braces}.",
        )
    ]
    # The fields of the prompt went into a copy only.
    assert "candidate_answer" not in sample_of(log, "one").metadata


def test_completeness_asks_once_for_each_fact(tmp_path: Path) -> None:
    facts = ["Maple is a tree.", "Basalt is a rock.", "Tin is a metal.", "Ice is wet."]
    judge = PlannedJudge(
        {
            "Maple": "Yes",
            "Basalt": "No.",
            "Tin": "Perhaps it is so.",
            "Ice": "yes\nNo contradiction.",
        }
    )

    log = score_all(
        tmp_path,
        completeness(judge.model),
        question("one", answer="A made-up text.", answer_facts=facts),
    )

    prompt = read_prompt("one_fact.txt")
    assert sorted(judge.prompts) == sorted(
        prompt.format(answer="A made-up text.", statement=fact) for fact in facts
    )
    assert value_of(log, "one", "completeness_planned") == {
        NO_VERDICT_IS_WRONG: pytest.approx(2 / 4),
        NO_VERDICT_LEFT_OUT: pytest.approx(2 / 3),
    }
    sample = sample_of(log, "one")
    assert sample.scores is not None
    assert sample.scores["completeness_planned"].metadata == {
        "facts": [
            {"fact": facts[0], "verdict": "yes"},
            {"fact": facts[1], "verdict": "no"},
            {"fact": facts[2], "verdict": None},
            {"fact": facts[3], "verdict": "yes"},
        ]
    }
    assert "statement" not in sample.metadata


def test_completeness_with_no_verdict_for_any_fact(tmp_path: Path) -> None:
    judge = PlannedJudge({"": "Perhaps."})

    log = score_all(
        tmp_path, completeness(judge.model), question("one", answer_facts=["A.", "B."])
    )

    value = value_of(log, "one", "completeness_planned")
    assert value[NO_VERDICT_IS_WRONG] == 0
    assert math.isnan(value[NO_VERDICT_LEFT_OUT])
    assert counts(log, NO_VERDICT_IS_WRONG) == (1, 0)
    assert counts(log, NO_VERDICT_LEFT_OUT) == (0, 1)


@pytest.mark.parametrize(
    ("reply", "verdict"),
    [
        ("yes", "yes"),
        ("  \n YES.", "yes"),
        ("**Yes**", "yes"),
        ("No, or rather yes.", "yes"),
        ("no", "no"),
        ("The answer is no.", "no"),
        ("no\nyes", "no"),
        ("I know nothing of eyes.", None),
        ("Perhaps.\nyes", None),
        ("", None),
    ],
)
def test_the_verdict_on_a_fact_is_in_the_first_line(
    tmp_path: Path, reply: str, verdict: str | None
) -> None:
    judge = PlannedJudge({"": reply})

    log = score_all(
        tmp_path, completeness(judge.model), question("one", answer_facts=["A."])
    )

    scores = sample_of(log, "one").scores
    assert scores is not None
    metadata = scores["completeness_planned"].metadata
    assert metadata == {"facts": [{"fact": "A.", "verdict": verdict}]}


def test_document_recall_is_the_share_of_the_listed_documents(tmp_path: Path) -> None:
    log = score_all(
        tmp_path,
        document_recall(),
        question("all", expected_doc_ids=["a", "b"], documents_read=["b", "x", "a"]),
        question("half", expected_doc_ids=["a", "b"], documents_read=["a", "a"]),
        question("none", expected_doc_ids=["a"]),
        question("no list", documents_read=["a"]),
    )

    assert value_of(log, "all", "document_recall") == 1
    assert value_of(log, "half", "document_recall") == pytest.approx(0.5)
    assert value_of(log, "none", "document_recall") == 0
    assert math.isnan(value_of(log, "no list", "document_recall"))
    assert counts(log, "document_recall") == (3, 1)
    assert figures(log, "document_recall")["all"] == pytest.approx(0.5)


def test_the_figures_are_given_for_each_category(tmp_path: Path) -> None:
    judge = PlannedJudge({"Maple": "yes", "Basalt": "no", "Tin": "Perhaps."})

    log = score_all(
        tmp_path,
        completeness(judge.model),
        question("one", question_type="basic", answer_facts=["Maple", "Basalt"]),
        question("two", question_type="basic", answer_facts=["Maple"]),
        question("three", question_type="broad", answer_facts=["Maple", "Tin"]),
    )

    assert figures(log, NO_VERDICT_IS_WRONG) == {
        "all": pytest.approx(2 / 3),
        "basic": pytest.approx(3 / 4),
        "broad": pytest.approx(1 / 2),
    }
    assert figures(log, NO_VERDICT_LEFT_OUT) == {
        "all": pytest.approx(5 / 6),
        "basic": pytest.approx(3 / 4),
        "broad": pytest.approx(1),
    }


def test_repeated_runs_are_counted_in_three_ways(tmp_path: Path) -> None:
    judge = PlannedJudge(
        {
            "question always": ALIGNED,
            "question once": [ALIGNED, NOT_ALIGNED],
            "question unclear": [ALIGNED, NO_VERDICT, ALIGNED],
            "question never": NOT_ALIGNED,
        }
    )

    log = score_all(
        tmp_path,
        correctness(judge.model),
        *(question(name) for name in ("always", "once", "unclear", "never")),
        runs=3,
    )

    name = "correctness_planned"
    assert len(log.samples or []) == 12
    # The mean leaves the run with no verdict out: 1, 1/3, 1 and 0.
    assert figures(log, name, "mean")["all"] == pytest.approx((1 + 1 / 3 + 1) / 4)
    assert figures(log, name, "at_least_1")["all"] == pytest.approx(3 / 4)
    # A run with no verdict is not right, so "unclear" is not right every time.
    assert figures(log, name, "at_least_3")["all"] == pytest.approx(1 / 4)


def test_an_error_of_the_judge_stays_with_its_question(tmp_path: Path) -> None:
    judge = PlannedJudge({"question one": "ERROR", "question two": ALIGNED})

    log = score_all(
        tmp_path, correctness(judge.model), question("one"), question("two")
    )

    assert sample_of(log, "one").error is not None
    assert not sample_of(log, "one").scores
    assert value_of(log, "two", "correctness_planned") == "yes"


@pytest.mark.parametrize(
    ("reply", "value", "given_class"),
    [
        ("A", 0, "correct"),
        ("B", 0, "incorrect"),
        ("C", 1, "not attempted"),
        (" C\n", 1, "not attempted"),
    ],
)
def test_a_bare_letter_gives_the_class_of_simpleqa(
    tmp_path: Path, reply: str, value: int, given_class: str
) -> None:
    judge = PlannedJudge({}, classes={"": reply})

    log = score_all(tmp_path, not_attempted(judge.model), question("one"))

    scores = sample_of(log, "one").scores
    assert scores is not None
    score = scores["not_attempted_planned"]
    assert score.value == value
    assert (score.metadata or {})["class"] == given_class
    assert figures(log, "not_attempted_planned")["all"] == value


@pytest.mark.parametrize(
    "reply", ["CORRECT", "INCORRECT", "NOT_ATTEMPTED", "C.", "**C**", "A or C", "", "c"]
)
def test_a_reply_that_is_no_bare_letter_gives_no_class(
    tmp_path: Path, reply: str
) -> None:
    judge = PlannedJudge({}, classes={"question one": reply, "question two": "C"})

    log = score_all(
        tmp_path, not_attempted(judge.model), question("one"), question("two")
    )

    scores = sample_of(log, "one").scores
    assert scores is not None
    score = scores["not_attempted_planned"]
    assert isinstance(score.value, float)
    assert math.isnan(score.value)
    assert "class" not in (score.metadata or {})
    # Counted as a 0 it would make the figure 0.5.
    assert figures(log, "not_attempted_planned")["all"] == 1
    assert counts(log, "not_attempted_planned") == (1, 1)


def test_the_grader_of_simpleqa_gets_the_question_and_both_answers(
    tmp_path: Path,
) -> None:
    judge = PlannedJudge({})

    score_all(
        tmp_path, not_attempted(judge.model), question("one", answer="Use {braces}.")
    )

    assert judge.prompts == [
        read_prompt("simpleqa_grader.txt").format(
            question="The question one?",
            criterion="The expected answer of one.",
            answer="Use {braces}.",
            instructions=read_prompt("simpleqa_instructions.txt"),
        )
    ]


def test_repeated_runs_of_not_attempted_are_counted_in_three_ways(
    tmp_path: Path,
) -> None:
    # By the letters of Inspect itself, "C" would be right and "A" and "B" wrong,
    # which gives the same figures. So the values in the log are looked at too.
    judge = PlannedJudge(
        {},
        classes={
            "question always": "C",
            "question once": ["A", "C", "B"],
            "question unclear": ["C", "C.", "C"],
            "question never": ["A", "B"],
        },
    )

    log = score_all(
        tmp_path,
        not_attempted(judge.model),
        *(question(name) for name in ("always", "once", "unclear", "never")),
        runs=3,
    )

    name = "not_attempted_planned"
    values = [str((s.scores or {})[name].value) for s in log.samples or []]
    assert Counter(values) == {"1": 6, "0": 5, "nan": 1}
    # The mean leaves the run with no verdict out: 1, 1/3, 1 and 0.
    assert figures(log, name, "mean")["all"] == pytest.approx((1 + 1 / 3 + 1) / 4)
    assert figures(log, name, "at_least_1")["all"] == pytest.approx(3 / 4)
    assert figures(log, name, "at_least_3")["all"] == pytest.approx(1 / 4)
