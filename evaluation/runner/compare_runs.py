"""Put two runs side by side: what changed for each question, and in the sums.

Start it from the folder evaluation/, with the logs of two runs:

    PYTHONPATH=../backend uv run --no-sync python -m runner.compare_runs \\
        logs/<name of the first log>.eval logs/<name of the second log>.eval

It only reads the logs. It calls no model, needs no key and opens no connection.
It writes the comparison next to the second log.
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

from runner.config import EvaluationSettings
from runner.score_again import WrongLogError, read_log
from runner.scorers import NO_VERDICT_IS_WRONG
from runner.show_run import (
    ITEM,
    MEASURES,
    RunTables,
    make_tables,
    print_price_source,
    print_table,
    print_table_turned,
    write_table,
)

# What DataFrame.merge says of a row, in the words of a reader.
WHICH_RUNS = {
    "both": "both",
    "left_only": "only the first",
    "right_only": "only the second",
}


def put_side_by_side(
    first: pd.DataFrame, second: pd.DataFrame, on: list[str]
) -> pd.DataFrame:
    # Two runs can have other scores, by another judge. With the same columns in
    # both tables, every column gets its two forms, "_1" and "_2".
    names = [*dict.fromkeys([*first.columns, *second.columns])]
    merged = first.reindex(columns=names).merge(
        second.reindex(columns=names),
        on=on,
        how="outer",
        suffixes=("_1", "_2"),
        indicator="in_runs",
    )
    pairs = [f"{name}_{run}" for name in names if name not in on for run in (1, 2)]
    return merged.assign(
        in_runs=merged["in_runs"].cat.rename_categories(WHICH_RUNS)
    ).set_index(on)[["in_runs", *pairs]]


def score_columns(tables: RunTables) -> list[str]:
    return [name for name in tables.questions.columns if name.startswith("score_")]


def list_scores(both: pd.DataFrame, names: list[str]) -> pd.DataFrame:
    # One row for each score of each question that both runs have. A verdict is a
    # text and a share is a number, so the columns take any type.
    in_both = both[both["in_runs"] == "both"]
    return pd.concat(
        pd.DataFrame(
            {
                "score": name.removeprefix("score_"),
                "first": in_both[f"{name}_1"].astype("object"),
                "second": in_both[f"{name}_2"].astype("object"),
            }
        )
        for name in names
    )


def print_rows(table: pd.DataFrame) -> None:
    if table.empty:
        print("None.")
    else:
        print_table(table)


def print_scores(both: pd.DataFrame, first: list[str], second: list[str]) -> None:
    shared = [name for name in first if name in second]
    if shared:
        scores = list_scores(both, shared)
        has_first, has_second = scores["first"].notna(), scores["second"].notna()
        differ = scores["first"] != scores["second"]
        print("\n== Scores that differ")
        differing = scores[has_first & has_second & differ]
        print_rows(differing)
        if differing["score"].str.endswith(NO_VERDICT_IS_WRONG).any():
            print(
                f"The figure {NO_VERDICT_IS_WRONG} also differs where a judge gave "
                "no verdict on a fact in one of the runs."
            )
        print("\n== Answers with a score in one run and with no score in the other")
        print_rows(scores[has_first != has_second])
    else:
        print("\n== Scores that differ")
        print("The two runs have no score with the same name.")

    print("\n== Scores that only one run has, for example by another judge")
    for title, names in (("first", first), ("second", second)):
        own = [name.removeprefix("score_") for name in names if name not in shared]
        print(f"Only the {title}: {', '.join(own) or 'none'}")


def main(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="runner.compare_runs", description="Put two runs side by side."
    )
    parser.add_argument("first_log", type=Path, help="the log of the first run")
    parser.add_argument("second_log", type=Path, help="the log of the second run")
    values = parser.parse_args(arguments)
    for log_file in (values.first_log, values.second_log):
        if not log_file.is_file():
            parser.error(f"there is no file {log_file}")
    provider = EvaluationSettings().price_list_provider
    try:
        first = make_tables(read_log(values.first_log), provider)
        second = make_tables(read_log(values.second_log), provider)
    except WrongLogError as error:
        print(error, file=sys.stderr)
        return 1

    questions = put_side_by_side(first.questions, second.questions, ITEM)
    sums = put_side_by_side(
        first.sums.join(first.scores).reset_index(),
        second.sums.join(second.scores).reset_index(),
        ["question_type"],
    )
    for title, tables in (("first", first), ("second", second)):
        print(f"== The {title} run")
        print("\n".join(tables.lines))
        print()
    print_price_source(provider)

    print("\n== Questions that only one run has")
    alone = questions.loc[questions["in_runs"] != "both", ["in_runs"]]
    print_rows(alone)

    print_scores(questions, score_columns(first), score_columns(second))

    print("\n== Each question, with the first run (_1) and the second (_2)")
    shown = [f"{name}_{run}" for name in MEASURES for run in (1, 2)]
    endings = ["error_1", "error_2", "limit_1", "limit_2"]
    print_table(questions[["in_runs", *shown, *endings]])

    print("\n== The sums, the medians and the scores of both runs")
    if len(alone):
        print("The two runs do not hold the same questions, or not the same runs of")
        print("them, so these sums are not over the same answers.")
    print_table_turned(sums)

    print()
    name = f"compared_with_{values.first_log.stem}"
    write_table(questions, values.second_log, f"{name}_questions", provider)
    write_table(sums, values.second_log, f"{name}_sums", provider)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
