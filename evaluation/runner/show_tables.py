"""Print how far the judges of a kept log can be trusted, and what the agent did.

Start it from the folder evaluation/, with a log of a run or of the controls:

    PYTHONPATH=../backend uv run --no-sync python -m runner.show_tables \\
        logs/<name of the log>.eval

It only reads the log. It calls no model, needs no key and changes no file.
"""

import argparse
import sys
from itertools import combinations
from pathlib import Path

import pandas as pd
from inspect_ai.log import EvalLog
from nltk.metrics.agreement import AnnotationTask

from runner.run_controls import CONTROLS_TASK
from runner.score_again import WrongLogError, read_log
from runner.scorers import COMPLETENESS, CORRECTNESS
from runner.tool_tables import print_split, print_tools
from runner.verdicts import (
    CLASS_NOT_ATTEMPTED,
    ITEM,
    SINGLE_FACTS,
    count_missing,
    leave_out_failed_answers,
    list_scorings,
    list_verdicts,
    read_samples,
)

WHAT_THE_SHARE_IS_OVER = (
    "The share is over the answers with a verdict, each run of a question on its own.\n"
    "The figure in the log takes the average of the runs of each question first."
)

WHAT_YES_AND_NO_MEAN = (
    f'For {CLASS_NOT_ATTEMPTED}, yes is "not attempted" and no is another class.\n'
    'So "correct" and "incorrect" count as the same there.'
)

VERDICTS = ["yes", "no"]

NOT_DEFINED = "not defined"


def add_kinds(verdicts: pd.DataFrame, samples: pd.DataFrame) -> pd.DataFrame:
    kinds = samples[
        ["id", "metadata_kind_and_expected_verdict", "metadata_expected_verdict"]
    ].rename(columns={"metadata_kind_and_expected_verdict": "kind"})
    return verdicts.merge(kinds, on="id")


def count_controls(samples: pd.DataFrame, verdicts: pd.DataFrame) -> pd.DataFrame:
    # No control has an expected class of SimpleQA.
    with_expectation = verdicts["score"].isin([CORRECTNESS, COMPLETENESS])
    controls = add_kinds(verdicts[with_expectation], samples)
    as_expected = controls["verdict"].eq(controls["metadata_expected_verdict"])
    outcome = (
        as_expected.map({True: "as expected", False: "other verdict"})
        .astype("string")
        .fillna("no verdict or error")
    )
    counts = pd.crosstab([controls["score"], controls["kind"]], outcome).reindex(
        columns=["as expected", "other verdict", "no verdict or error"], fill_value=0
    )
    counts.insert(0, "controls", counts.sum(axis="columns"))
    return counts


def count_not_attempted(classes: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    # An answer with no verdict is in none of the three numbers. Without the type
    # "string", pandas would compare a missing verdict as a no.
    is_not_attempted = classes["verdict"].astype("string").eq("yes")
    groups = classes.assign(is_not_attempted=is_not_attempted).groupby(by)
    counts = groups["is_not_attempted"].agg(
        **{"with a verdict": "count", "not attempted": "sum", "share": "mean"}
    )
    # So that a share with no verdict at all prints as "not defined".
    return counts.astype({"share": "float64"})


def count_changes(verdicts: pd.DataFrame) -> pd.DataFrame:
    # Only the judges that scored more than once.
    scorings = verdicts.groupby(["score", "judge"])["scoring"].transform("nunique")
    repeated = verdicts[scorings > 1].assign(scorings=scorings)
    keys = ["score", "judge", "scorings"]
    items = repeated.groupby([*keys, *ITEM])["verdict"].agg(
        ["count", "size", "nunique"]
    )
    # An item with a missing verdict is counted on its own, also when its other
    # verdicts differ.
    outcome = (
        (items["nunique"] > 1)
        .map({True: "changed", False: "the same"})
        .mask(items["count"] < items["size"], "a verdict is missing")
        .rename("outcome")
        .reset_index()
    )
    return pd.crosstab([outcome[key] for key in keys], outcome["outcome"]).reindex(
        columns=["the same", "changed", "a verdict is missing"], fill_value=0
    )


def cohens_kappa(both: pd.DataFrame) -> str:
    # With one and the same verdict everywhere, the measure is not defined, and
    # nltk gives 1.0. With no row at all, nltk divides by zero.
    if both.stack().nunique() < 2:
        return NOT_DEFINED
    # Each pair of verdicts has an id of its own, the question with its run and its
    # fact. nltk takes rows with one id for one item, and gives a wrong figure.
    rows = [
        (judge, item, verdict)
        for judge in both.columns
        for item, verdict in both[judge].items()
    ]
    return f"{AnnotationTask(rows).kappa():.3f}"


def print_agreement(verdicts: pd.DataFrame) -> None:
    first = verdicts[verdicts["scoring"] == 1]
    scores = [CORRECTNESS, SINGLE_FACTS]
    # A log from before this score has no class.
    if first["score"].eq(CLASS_NOT_ATTEMPTED).any():
        scores.append(CLASS_NOT_ATTEMPTED)
    for one, other in combinations(first["judge"].unique(), 2):
        for score in scores:
            table = first[first["score"] == score].pivot(
                index=ITEM, columns="judge", values="verdict"
            )
            pairs = table.reindex(columns=[one, other])
            # Left in, a missing verdict would count as a third verdict in nltk.
            both = pairs.dropna()
            # crosstab leaves out a verdict that never occurs.
            counts = pd.crosstab(both[one], both[other]).reindex(
                index=VERDICTS, columns=VERDICTS, fill_value=0
            )
            share = f"{both[one].eq(both[other]).mean():.3f}" if len(both) else None
            print(f"\n{score}: {one} (rows) and {other} (columns)")
            print(counts.rename_axis(index=None, columns=None).to_string())
            print(f"Pairs of verdicts: {len(both)}")
            print(f"Left out, a verdict is missing: {len(pairs) - len(both)}")
            print(f"Share with the same verdict: {share or NOT_DEFINED}")
            print(f"Cohen's kappa: {cohens_kappa(both)}")


def print_table(table: pd.DataFrame) -> None:
    print(
        table.reset_index().to_string(
            index=False, float_format="{:.3f}".format, na_rep=NOT_DEFINED
        )
    )


def print_tables(log: EvalLog) -> None:
    if not log.samples:
        raise WrongLogError("This log holds no question.")
    all_samples = read_samples(log)
    samples = all_samples
    is_controls = log.eval.task == CONTROLS_TASK
    print(f"Log: {log.location}")
    print(f"Status: {log.status}")
    if not is_controls:
        answers = leave_out_failed_answers(samples)
        print(f"Answers: {len(answers)}")
        print(f"Left out, with no finished answer: {len(samples) - len(answers)}")
        samples = answers
    verdicts = list_verdicts(samples, list_scorings(log))

    print("\n== The controls: how many got the verdict that was expected")
    if not is_controls:
        print("This is no log of the controls.")
    elif verdicts.empty:
        print("No judge scored this log.")
    else:
        print_table(count_controls(samples, verdicts))

    print('\n== Answers that the grader of SimpleQA classed as "not attempted"')
    classes = verdicts[verdicts["score"] == CLASS_NOT_ATTEMPTED]
    if classes.empty:
        print("No judge was asked for the class of an answer.")
    elif is_controls:
        # A share over all kinds would say nothing, as in run_controls.py.
        by_kind = ["kind", "judge", "scoring"]
        print_table(count_not_attempted(add_kinds(classes, samples), by_kind))
    else:
        print_table(count_not_attempted(classes, ["judge", "scoring"]))
        print(WHAT_THE_SHARE_IS_OVER)

    print("\n== What a judge could not score")
    if samples.empty:
        # The run may have had a judge, which was then never asked.
        print("This log has no finished answer.")
    elif verdicts.empty:
        print("No judge scored this log.")
    else:
        print_table(count_missing(verdicts))

    print("\n== Verdicts that changed between the scorings by one judge")
    if verdicts["scoring"].nunique() < 2:
        print("No judge scored this log more than once.")
    else:
        print_table(count_changes(verdicts))
        if not classes.empty:
            print(WHAT_YES_AND_NO_MEAN)

    print("\n== How far two judges agree, from the first scoring of each")
    if verdicts["judge"].nunique() < 2:
        print("This log has no scorings of two judges.")
    else:
        print_agreement(verdicts)
        if not classes.empty:
            print(f"\n{WHAT_YES_AND_NO_MEAN}")

    # These two also count the answers that ended with an error.
    print_tools(log, all_samples)
    print_split(log, all_samples)


def main(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="runner.show_tables",
        description="Print how far the judges of a kept log can be trusted, and "
        "what the agent did with its tools.",
    )
    parser.add_argument(
        "log_file", type=Path, help="the log of a run or of the controls"
    )
    values = parser.parse_args(arguments)
    if not values.log_file.is_file():
        parser.error(f"there is no file {values.log_file}")
    try:
        print_tables(read_log(values.log_file))
    except WrongLogError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
