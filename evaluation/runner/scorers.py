# The scores of an answer, by the definitions and with the judge prompts of the
# dataset, EnterpriseRAG-Bench. One more score has the grader of SimpleQA, for
# the answers that it classes as "not attempted". Inspect calls each scorer after
# the solver.
# See docs/sources.md for what each part follows.
from copy import copy
from pathlib import Path

from inspect_ai import Epochs
from inspect_ai.model import Model
from inspect_ai.scorer import (
    Metric,
    Score,
    Scorer,
    Target,
    at_least,
    grouped,
    mean,
    mean_score,
    model_graded_fact,
    model_graded_qa,
    scorer,
)
from inspect_ai.solver import TaskState
from inspect_ai.util import collect

# The prompts of the dataset and of SimpleQA, unchanged. A test holds their check
# sums.
PROMPTS_FOLDER = Path(__file__).resolve().parent.parent / "judge_prompts"

# The prompt for correctness asks for a JSON object. Only its field "aligned"
# counts, so a yes or a no inside the reason does not. The dataset parses the
# JSON, takes a "yes" anywhere in that field, asks up to three times, and counts
# a failure as wrong. Here the field must be exactly "yes" or "no", the first one
# counts when it is there twice, and anything else gives no verdict.
CORRECTNESS_VERDICT = r'(?is)"aligned"\s*:\s*"(yes|no)"'

# The rule of the dataset: a "yes" anywhere in the first line is a yes, also
# next to a "no". There, everything else is a no. Here, a first line with
# neither word matches nothing, so that such a reply can be seen. And here only
# a line feed ends the first line. The dataset ends it also at rarer marks, such
# as a carriage return alone, so "no\ryes" is a no there and a yes here.
FACT_VERDICT = r"(?i)\A\s*(?:.*?\b(?=yes\b)|(?!.*\byes\b).*?\b(?=no\b))(yes|no)"

# The grader of SimpleQA asks for a bare letter, so only a bare letter counts, and
# any other reply gives no verdict. The two published readers do not do this. That
# of openai/simple-evals takes the first A, B or C anywhere, so "CORRECT" becomes
# "not attempted". Both also take a reply with no such letter as "not attempted",
# which would hide a judge that gives no verdict. The plain reader of inspect_evals
# looks for \b([ABC])\b, which reads "C." too, but takes "A or C" for an A.
SIMPLEQA_VERDICT = r"\A\s*([ABC])\s*\Z"

CLASSED_AS_NOT_ATTEMPTED = "not attempted"

SIMPLEQA_CLASSES = {
    "A": "correct",
    "B": "incorrect",
    "C": CLASSED_AS_NOT_ATTEMPTED,
}

# The two shares of completeness: a fact with no verdict counted as wrong, which
# is the way of the dataset, and left out, which is the way of Inspect.
NO_VERDICT_IS_WRONG = "completeness_no_verdict_is_wrong"
NO_VERDICT_LEFT_OUT = "completeness_no_verdict_left_out"

# One figure for all questions, and one for each category.
FIGURES = [grouped(mean(), "question_type")]

CORRECTNESS = "correctness"
COMPLETENESS = "completeness"
NOT_ATTEMPTED = "not_attempted"


def score_name(score: str, judge: Model) -> str:
    # The name of the judge is in the name of the score, so that a second judge
    # can write its scores next to these.
    return f"{score}_{judge.name}"


def read_prompt(file_name: str) -> str:
    return (PROMPTS_FOLDER / file_name).read_text(encoding="utf-8")


def with_fields(state: TaskState, **fields: str) -> TaskState:
    # The prompts of the dataset have names of their own for their fields, and a
    # grader of Inspect fills such names from the metadata. The fields go into a
    # copy, because the facts of one answer are asked about at the same time.
    own_state = copy(state)
    own_state.metadata = {**state.metadata, **fields}
    return own_state


def correctness(judge: Model, figures: list[Metric] = FIGURES) -> Scorer:
    named = scorer(metrics=figures, name=score_name(CORRECTNESS, judge))
    return named(score_correctness)(judge)


def score_correctness(judge: Model) -> Scorer:
    grade = model_graded_qa(
        template=read_prompt("correctness.txt"),
        grade_pattern=CORRECTNESS_VERDICT,
        model=judge,
    )

    async def score(state: TaskState, target: Target) -> Score | None:
        fields = with_fields(
            state,
            query=state.input_text,
            gold_answer=target.text,
            candidate_answer=state.output.completion,
        )
        return await grade(fields, target)

    return score


def completeness(judge: Model, figures: list[Metric] = FIGURES) -> Scorer:
    named = scorer(
        metrics={NO_VERDICT_IS_WRONG: figures, NO_VERDICT_LEFT_OUT: figures},
        name=score_name(COMPLETENESS, judge),
    )
    return named(score_completeness)(judge)


def score_completeness(judge: Model) -> Scorer:
    grade = model_graded_fact(
        template=read_prompt("one_fact.txt"), grade_pattern=FACT_VERDICT, model=judge
    )

    async def ask_about(fact: str, state: TaskState) -> str | None:
        result = await grade(with_fields(state, statement=fact), Target(fact))
        # With no verdict, the value is "not a number" and not a text.
        if result is None or not isinstance(result.value, str):
            return None
        return result.value.lower()

    async def score(state: TaskState, target: Target) -> Score:
        facts: list[str] = state.metadata["answer_facts"]
        if not facts:
            return Score.unscored(reason="the question lists no fact")
        verdicts = await collect(*(ask_about(fact, state) for fact in facts))
        held = verdicts.count("yes")
        with_verdict = len(facts) - verdicts.count(None)
        return Score(
            value={
                NO_VERDICT_IS_WRONG: held / len(facts),
                # "Not a number" is how Inspect marks a value that is missing.
                NO_VERDICT_LEFT_OUT: held / with_verdict
                if with_verdict
                else float("nan"),
            },
            answer=state.output.completion,
            metadata={
                "facts": [
                    {"fact": fact, "verdict": verdict}
                    for fact, verdict in zip(facts, verdicts, strict=True)
                ]
            },
        )

    return score


def not_attempted(judge: Model, figures: list[Metric] = FIGURES) -> Scorer:
    named = scorer(metrics=figures, name=score_name(NOT_ATTEMPTED, judge))
    return named(score_not_attempted)(judge)


def score_not_attempted(judge: Model) -> Scorer:
    grade = model_graded_qa(
        template=read_prompt("simpleqa_grader.txt"),
        instructions=read_prompt("simpleqa_instructions.txt"),
        grade_pattern=SIMPLEQA_VERDICT,
        model=judge,
    )

    # The letter cannot stay as the value. Inspect reads "C" as "correct", and the
    # ways to put repeated runs together are set for the whole task, so this score
    # cannot have a reading of its own there.
    async def score(state: TaskState, target: Target) -> Score | None:
        result = await grade(state, target)
        # With no verdict, the value is "not a number" and not a text.
        if result is None or not isinstance(result.value, str):
            return result
        given_class = SIMPLEQA_CLASSES[result.value]
        return result.model_copy(
            update={
                "value": int(given_class == CLASSED_AS_NOT_ATTEMPTED),
                "metadata": {**(result.metadata or {}), "class": given_class},
            }
        )

    return score


@scorer(metrics=FIGURES)
def document_recall() -> Scorer:
    # The share of the listed documents that were read. It asks no model.
    async def score(state: TaskState, target: Target) -> Score:
        expected = set(state.metadata["expected_doc_ids"])
        if not expected:
            return Score.unscored(reason="the question lists no document")
        read = expected & set(state.metadata["documents_read"])
        return Score(value=len(read) / len(expected))

    return score


def repeats(number: int) -> Epochs:
    if number == 1:
        # The three figures would be one and the same.
        return Epochs(1)
    # The average, "right at least once" and "right every time". A run with no
    # score counts as not right in the last two, when another run of the question
    # has a score. With no score in any run, the question is in none of the three.
    return Epochs(number, [mean_score(), at_least(1), at_least(number)])
