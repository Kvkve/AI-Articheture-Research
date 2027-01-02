# The verdicts of the judges in a kept log, as tables of pandas, and the lines about
# those that are missing. The tables of show_tables.py and the end of the two
# commands that score answers use the same count. Inspect counts otherwise: with
# repeated runs it counts a question and not a run, and it does not count the
# single facts.
import json
import sys
from collections.abc import Collection

import pandas as pd
from inspect_ai.analysis import SampleColumn, SampleScores, samples_df
from inspect_ai.log import EvalLog

from runner.scorers import COMPLETENESS, CORRECTNESS, NOT_ATTEMPTED

# Completeness is looked at in two ways: for a whole answer, which passes when
# every fact was found in it, and for each fact on its own.
SINGLE_FACTS = "single facts"

# The answer to one question about an answer: did the grader of SimpleQA give it
# this class? So a yes is no praise here, and a no can be a wrong answer.
CLASS_NOT_ATTEMPTED = "the class 'not attempted'"

# One verdict belongs to one run of one question, and to one of its facts. A
# verdict on a whole answer has the number 0 in the place of the fact.
ITEM = ["id", "epoch", "fact"]

HOW_IT_COUNTS = "Each run of a question is counted on its own."


def read_samples(log: EvalLog) -> pd.DataFrame:
    return samples_df(
        log,
        columns=[
            SampleColumn("id", path="id", required=True, type=str),
            SampleColumn("epoch", path="epoch", required=True),
            SampleColumn("error", path="error"),
            SampleColumn("question_set", path="metadata.project.set"),
            SampleColumn("metadata_*", path="metadata"),
            *SampleScores,
        ],
        # Without this, Inspect leaves out a list of facts that is long.
        full=True,
        quiet=True,
    )


def leave_out_failed_answers(samples: pd.DataFrame) -> pd.DataFrame:
    # An answer that the agent did not finish has no score of any kind, and no
    # judge was asked about it. The error of a sample does not say this: an answer
    # whose first judge failed keeps that error when it is scored again.
    scores = samples.filter(regex="^score_")
    return samples[scores.notna().any(axis="columns")]


def has_a_finished_answer(log: EvalLog) -> bool:
    if not log.samples:
        return False
    return len(leave_out_failed_answers(read_samples(log))) > 0


def column_of(score_name: str) -> str:
    # The name that Inspect gives to the column of a score.
    return f"score_{score_name}"


def list_scorings(log: EvalLog) -> pd.DataFrame:
    # Inspect keeps the scorers in the order in which they ran, each with its
    # judge. The tables of Inspect do not have them.
    rows = [
        {
            "score": score,
            "judge": scorer.options["judge"]["model"],
            "column": column_of(scorer.score_name or scorer.name),
        }
        for scorer in log.eval.scorers or []
        for score in (CORRECTNESS, COMPLETENESS, NOT_ATTEMPTED)
        if scorer.name.startswith(f"{score}_") and scorer.options
    ]
    scorings = pd.DataFrame(rows, columns=["score", "judge", "column"])
    number = scorings.groupby(["score", "judge"]).cumcount() + 1
    return scorings.assign(scoring=number)


def verdicts_on_answers(samples: pd.DataFrame, column: str) -> pd.DataFrame:
    # A scoring without one single verdict can be missing as a column.
    values = samples.reindex(columns=["id", "epoch", column])
    return values.rename(columns={column: "verdict"}).assign(
        fact=0,
        verdict=lambda table: table["verdict"].astype("string").str.lower(),
    )


def verdicts_on_the_class(samples: pd.DataFrame, column: str) -> pd.DataFrame:
    values = samples.reindex(columns=["id", "epoch", column])
    return values.rename(columns={column: "verdict"}).assign(
        fact=0,
        verdict=lambda table: (
            table["verdict"].map({1: "yes", 0: "no"}).astype("string")
        ),
    )


def verdicts_on_facts(samples: pd.DataFrame, column: str) -> pd.DataFrame:
    # The facts come from the question, so a fact is here too when the request
    # about it failed and the score is missing.
    rows = []
    kept = samples.reindex(
        columns=["id", "epoch", "metadata_answer_facts", f"{column}_metadata"]
    )
    for name, epoch, facts, score in kept.itertuples(index=False):
        verdicts = (
            [None] * len(json.loads(facts))
            if pd.isna(score)
            else [fact["verdict"] for fact in json.loads(score)["facts"]]
        )
        rows += [
            {"id": name, "epoch": epoch, "fact": number, "verdict": verdict}
            for number, verdict in enumerate(verdicts, start=1)
        ]
    table = pd.DataFrame(rows, columns=[*ITEM, "verdict"])
    return table.astype({"verdict": "string"})


def whole_answers(facts: pd.DataFrame) -> pd.DataFrame:
    # One fact that was not found is enough for a no. With no such fact, one
    # missing verdict leaves the answer without a verdict. This is how "all" of
    # pandas works for a column of the type "boolean" when it skips nothing.
    found = facts.assign(verdict=facts["verdict"].eq("yes").astype("boolean"))
    every_fact = found.groupby(["id", "epoch"], as_index=False)["verdict"].all(
        skipna=False
    )
    return every_fact.assign(
        fact=0, verdict=every_fact["verdict"].map({True: "yes", False: "no"})
    ).astype({"verdict": "string"})


def list_verdicts(samples: pd.DataFrame, scorings: pd.DataFrame) -> pd.DataFrame:
    # One row for each verdict that a run wanted. A missing verdict is a row too,
    # with an empty value, also when no judge was asked for it: a failed request ends
    # the later scores of its answer.
    tables = [pd.DataFrame(columns=["score", "judge", "scoring", *ITEM, "verdict"])]
    for scoring in scorings.itertuples():
        if scoring.score == CORRECTNESS:
            parts = {CORRECTNESS: verdicts_on_answers(samples, scoring.column)}
        elif scoring.score == NOT_ATTEMPTED:
            parts = {
                CLASS_NOT_ATTEMPTED: verdicts_on_the_class(samples, scoring.column)
            }
        else:
            facts = verdicts_on_facts(samples, scoring.column)
            parts = {COMPLETENESS: whole_answers(facts), SINGLE_FACTS: facts}
        tables += [
            table.assign(score=score, judge=scoring.judge, scoring=scoring.scoring)
            for score, table in parts.items()
        ]
    return pd.concat(tables, ignore_index=True)


def count_missing(verdicts: pd.DataFrame) -> pd.DataFrame:
    groups = verdicts.groupby(["score", "judge", "scoring"])["verdict"]
    counts = groups.agg(**{"with a verdict": "count", "all": "size"})
    without = counts.pop("all") - counts["with a verdict"]
    return counts.assign(
        **{
            "with no verdict": without,
            "share with no verdict": without / groups.size(),
        }
    )


def print_missing_verdicts(
    log: EvalLog, only_scores: Collection[str] | None = None, note: str = ""
) -> bool:
    # Prints a line for each score that lacks verdicts. Gives back False when a
    # score has not one of the verdicts that it wanted. "only_scores" are the names
    # of the scores to look at, by default all of the log.
    scorings = list_scorings(log)
    if only_scores is not None:
        # Not by the number of the scoring: in one and the same scoring, it can be
        # the second for one score and the first for another.
        columns = [column_of(name) for name in only_scores]
        scorings = scorings[scorings["column"].isin(columns)]
    answers = leave_out_failed_answers(read_samples(log))
    counts = count_missing(list_verdicts(answers, scorings)).reset_index()
    ending = f"{HOW_IT_COUNTS} {note}".rstrip()
    every_score_has_a_verdict = True
    for row in counts.to_dict("records"):
        missing = row["with no verdict"]
        if missing == 0:
            continue
        start = "WARNING: verdicts"
        if row["with a verdict"] == 0:
            start = "No verdict"
            every_score_has_a_verdict = False
        wanted = row["with a verdict"] + missing
        print(
            f"{start} for {row['score']} by {row['judge']}: {missing} of the "
            f"{wanted} that were wanted are missing. {ending}",
            file=sys.stderr,
        )
    return every_score_has_a_verdict
