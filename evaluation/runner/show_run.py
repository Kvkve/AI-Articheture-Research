"""Print how each question of a run went, and what the run cost.

Start it from the folder evaluation/, with a log of a run or of the controls:

    PYTHONPATH=../backend uv run --no-sync python -m runner.show_run \\
        logs/<name of the log>.eval

It only reads the log. It calls no model, needs no key and opens no connection.
It writes the tables next to the log, as files that a spreadsheet can open.
"""

import argparse
import json
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import genai_prices
import pandas as pd
from inspect_ai.analysis import EventColumn, SampleColumn, events_df, samples_df
from inspect_ai.log import EvalLog
from inspect_ai.model import ModelName

from runner.config import EvaluationSettings
from runner.prices import COUNTS, add_prices, has_too_much_cache, models_without_price
from runner.run_controls import CONTROLS_TASK
from runner.score_again import WrongLogError, read_log

# One row of a table is one run of one question.
ITEM = ["id", "run"]

AGENT_TOKENS = [f"agent_{count}" for count in COUNTS]
JUDGES_TOKENS = [f"judges_{count}" for count in COUNTS]
TIMES = ["seconds_until_first_text", "seconds_until_end"]
# How many requests there were, and how many of them have no count of tokens. Those
# are not in the price of the row.
AGENT_REQUESTS = ["agent_requests", "agent_requests_without_counts"]
JUDGES_REQUESTS = ["judges_requests", "judges_requests_without_counts"]
WHOLE_NUMBERS = [*AGENT_REQUESTS, *AGENT_TOKENS, *JUDGES_REQUESTS, *JUDGES_TOKENS]

MEASURES = [
    *AGENT_REQUESTS,
    *AGENT_TOKENS,
    "agent_price",
    *TIMES,
    *JUDGES_REQUESTS,
    *JUDGES_TOKENS,
    "judges_price",
]

# The name that Inspect gives to the figure over all categories.
ALL_QUESTIONS = "all"

# So that the text of a long error does not push the table apart. The file has
# the whole text. It is above the length of the longest name of a score.
LONGEST_CELL = 120


@dataclass(frozen=True)
class RunTables:
    # What a reader must know next to the tables, one line each.
    lines: list[str]
    questions: pd.DataFrame
    # One row for each category, and one for all questions. The scores are those
    # of the log.
    sums: pd.DataFrame
    scores: pd.DataFrame
    judges: pd.DataFrame


def name_scores(scores: Any) -> dict[str, Any]:
    # Completeness has two figures in one score. Each gets a column of its own.
    named: dict[str, Any] = {}
    for name, score in scores.items():
        value = score["value"]
        if isinstance(value, dict):
            named |= {f"{name}/{part}": figure for part, figure in value.items()}
        else:
            named[name] = value
    return named


def read_samples(log: EvalLog) -> pd.DataFrame:
    if not log.samples:
        raise WrongLogError("This log holds no question.")
    report = "metadata.answer_report"
    return samples_df(
        log,
        columns=[
            SampleColumn("id", path="id", required=True, type=str),
            SampleColumn("run", path="epoch", required=True),
            SampleColumn("question_type", path="metadata.question_type"),
            SampleColumn("score_*", path="scores", value=name_scores),
            SampleColumn("agent_model", path="output.model"),
            SampleColumn("agent_requests", path=f"{report}.model_requests"),
            SampleColumn("tokens", path=f"{report}.tokens_of_each_request"),
            *(SampleColumn(name, path=f"metadata.{name}") for name in TIMES),
            SampleColumn("error", path="error"),
            SampleColumn("limit", path="limit"),
        ],
        # Without this, Inspect leaves out a report with many requests.
        full=True,
        quiet=True,
    )


def list_agent_requests(samples: pd.DataFrame, log: EvalLog) -> pd.DataFrame:
    # The report has no time for each request, so all get the time of the run.
    time = datetime.fromisoformat(log.eval.created)
    rows = [
        {
            "id": sample.id,
            "run": sample.run,
            "model": sample.agent_model,
            "time": time,
            "input": tokens["input"],
            "cache_read": tokens["read_from_cache"],
            "cache_write": tokens["written_to_cache"],
            "output": tokens["output"],
        }
        for sample in samples.dropna(subset="tokens").itertuples()
        for tokens in json.loads(sample.tokens)
    ]
    return pd.DataFrame(rows, columns=[*ITEM, "model", "time", *COUNTS])


def list_judge_requests(log: EvalLog) -> pd.DataFrame:
    # Inspect calls no model but the judges, so every model event is a request to
    # one, also those of a later scoring.
    usage = "output.usage"
    events = events_df(
        log,
        columns=[
            # The column "sample_id" that Inspect adds is an id of its own.
            SampleColumn("id", path="id", required=True, type=str),
            SampleColumn("run", path="epoch", required=True),
            EventColumn("judge", path="model"),
            EventColumn("time", path="timestamp", type=datetime),
            EventColumn("not_from_cache", path=f"{usage}.input_tokens"),
            EventColumn("cache_read", path=f"{usage}.input_tokens_cache_read"),
            EventColumn("cache_write", path=f"{usage}.input_tokens_cache_write"),
            EventColumn("output", path=f"{usage}.output_tokens"),
        ],
        filter=lambda event: event.event == "model",
        quiet=True,
    )
    columns = [*ITEM, "judge", "time", "not_from_cache", *COUNTS[1:]]
    requests = events.reindex(columns=columns).astype(
        dict.fromkeys(["not_from_cache", *COUNTS[1:]], "float64")
    )
    # Inspect leaves a count of the cache out when the provider gave none.
    cached = requests[["cache_read", "cache_write"]].fillna(0)
    return requests.assign(
        # Inspect puts the name of its provider in front.
        model=requests["judge"].map(lambda judge: ModelName(judge).name),
        cache_read=cached["cache_read"],
        cache_write=cached["cache_write"],
        # Inspect counts the tokens of the cache apart, and the price needs all.
        input=requests["not_from_cache"] + cached.sum(axis="columns"),
    )


def add_up(requests: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    # One request with no price leaves the sum without one. A part of a price
    # would look like the whole.
    counted = requests.dropna(subset="input").groupby(by)[[*COUNTS, "price"]]
    sums = counted.sum(skipna=False)
    return requests.groupby(by).size().to_frame("requests").join(sums)


def make_questions(
    samples: pd.DataFrame, agent: pd.DataFrame, judge: pd.DataFrame
) -> pd.DataFrame:
    names = [name for name in samples.columns if name.startswith("score_")]
    # A question that lists no fact has no figure for completeness, and its score is
    # one empty value under the plain name. That column says nothing next to the two.
    scores = [
        name for name in names if not any(o.startswith(f"{name}/") for o in names)
    ]
    of_agent = add_up(agent, ITEM).rename(columns={"requests": "with_counts"})
    of_judges = add_up(judge, ITEM)
    of_judges["requests_without_counts"] = (
        judge["input"].isna().groupby([judge[name] for name in ITEM]).sum()
    )
    questions = samples.merge(
        of_agent.add_prefix("agent_").reset_index(), on=ITEM, how="left"
    ).merge(of_judges.add_prefix("judges_").reset_index(), on=ITEM, how="left")
    # The report gives the number of all requests, and tokens only for those that
    # ended well.
    without_counts = questions["agent_requests"].astype("float64") - questions[
        "agent_with_counts"
    ].fillna(0)
    return (
        questions.assign(agent_requests_without_counts=without_counts)
        .astype(dict.fromkeys(MEASURES, "float64"))
        .astype(dict.fromkeys(WHOLE_NUMBERS, "Int64"))
        .reindex(columns=[*ITEM, "question_type", *scores, *MEASURES, "error", "limit"])
    )


def sum_categories(questions: pd.DataFrame) -> pd.DataFrame:
    groups = questions.groupby("question_type")
    sums = groups[MEASURES].sum(min_count=1)
    for who in ("agent", "judges"):
        # As in add_up: a question with tokens and no price hides the sum. One with
        # no tokens at all does not.
        price = questions[f"{who}_price"]
        unpriced = price.isna() & questions[f"{who}_input"].notna()
        hidden = unpriced.groupby(questions["question_type"]).any()
        sums[f"{who}_price"] = sums[f"{who}_price"].mask(hidden)
    medians = groups[[*AGENT_TOKENS, *JUDGES_TOKENS, *TIMES]].median()
    return pd.concat(
        [
            groups["id"].nunique().rename("questions"),
            groups.size().rename("runs"),
            sums.add_suffix("_sum"),
            medians.add_suffix("_median"),
        ],
        axis="columns",
    ).astype({"questions": "Int64", "runs": "Int64"})


def read_category_scores(log: EvalLog) -> pd.DataFrame:
    # Not worked out again from the rows, because the rules for a missing verdict
    # and for repeated runs are those of the scorers.
    figures = {}
    for score in log.results.scores if log.results else []:
        name = score.scorer
        if score.name != score.scorer:
            name += f"/{score.name}"
        if score.reducer:
            name += f", {score.reducer}"
        figures[f"score_{name}"] = {
            metric.name: metric.value for metric in score.metrics.values()
        }
    return pd.DataFrame(figures).rename_axis("question_type")


def describe(
    log: EvalLog,
    samples: pd.DataFrame,
    agent: pd.DataFrame,
    judge: pd.DataFrame,
    provider: str,
) -> list[str]:
    models = ", ".join(sorted(agent["model"].unique())) or "none"
    lines = [
        f"Log: {log.location}",
        f"Status: {log.status}",
        f"Model of the agent: {models}",
    ]
    for model in sorted({*models_without_price(agent), *models_without_price(judge)}):
        lines.append(
            f"No price for the model {model}: the price list has no entry with "
            f"exactly this name for the provider {provider}."
        )
    for who, requests in (("agent", agent), ("judges", judge)):
        number = int(has_too_much_cache(requests).sum())
        if number:
            lines.append(
                f"Requests of the {who} with no price, because they report more "
                f"tokens of the cache than input: {number}"
            )
    without_counts = {
        "agent": int(samples["agent_requests"].astype("float64").sum()) - len(agent),
        "judges": int(judge["input"].isna().sum()),
    }
    for who, number in without_counts.items():
        if number:
            lines.append(
                f"Requests of the {who} with no count of tokens, "
                f"which are not in the price: {number}"
            )
    return lines


def make_tables(log: EvalLog, provider: str) -> RunTables:
    samples = read_samples(log)
    agent = add_prices(list_agent_requests(samples, log), provider)
    judge = add_prices(list_judge_requests(log), provider)
    questions = make_questions(samples, agent, judge)
    all_questions = questions.assign(question_type=ALL_QUESTIONS)
    is_controls = log.eval.task == CONTROLS_TASK
    return RunTables(
        lines=describe(log, samples, agent, judge, provider),
        questions=questions,
        sums=pd.concat([sum_categories(questions), sum_categories(all_questions)]),
        # The controls have figures for each kind of control, and for no category.
        scores=pd.DataFrame() if is_controls else read_category_scores(log),
        judges=add_up(judge, ["judge"]).astype(
            dict.fromkeys(["requests", *COUNTS], "Int64")
        ),
    )


def as_text(column: pd.Series) -> pd.Series:
    # A price can be far below a cent. A missing value is an empty cell. The options
    # of to_string do not do this: "na_rep" leaves the missing values None and <NA>
    # as these words, and "formatters" go by column, so they do not fit a table that
    # is turned.
    digits = 6 if "price" in str(column.name) else 3
    cells = column.astype("object").where(column.notna(), "")
    return cells.map(
        lambda cell: f"{cell:.{digits}f}" if isinstance(cell, float) else cell
    )


def print_table(table: pd.DataFrame) -> None:
    print_cells(table.apply(as_text))


def print_table_turned(table: pd.DataFrame) -> None:
    # For a table with few rows and many columns: a line for each column.
    print_cells(table.apply(as_text).T)


def print_cells(cells: pd.DataFrame) -> None:
    print(
        cells.to_string(
            # Otherwise the second run of a question has no id in its row.
            sparsify=False,
            # A table that is wider than the screen goes on below, and each part
            # begins with the names of the rows.
            line_width=shutil.get_terminal_size().columns,
            max_colwidth=LONGEST_CELL,
        )
    )


def print_price_source(provider: str) -> None:
    print(
        f"Prices: US dollars, by genai-prices {genai_prices.__version__} for the "
        f"provider {provider}. They are an estimate and no invoice."
    )
    print("Tokens: the input holds those read from the cache and written to it.")


def print_tables(tables: RunTables, provider: str) -> None:
    print("\n".join(tables.lines))
    print_price_source(provider)

    print("\n== Each question")
    print_table(tables.questions.set_index(ITEM))

    print("\n== The scores for each category, from the log")
    if tables.scores.empty:
        print("This log has no scores for each category.")
    else:
        print_table_turned(tables.scores)

    print("\n== The sums and the medians for each category")
    print_table_turned(tables.sums)

    print("\n== The price of each judge, with all its scorings")
    if tables.judges.empty:
        print("This log has no request to a judge.")
    else:
        print_table(tables.judges)


def write_table(table: pd.DataFrame, log_file: Path, name: str, provider: str) -> None:
    file = log_file.with_name(f"{log_file.stem}_{name}.csv")
    # In every row, so that a price can be traced when only the file is left.
    table.assign(
        genai_prices_version=genai_prices.__version__, price_list_provider=provider
    ).to_csv(file)
    print(f"Written: {file}")


def write_tables(tables: RunTables, log_file: Path, provider: str) -> None:
    print()
    write_table(tables.questions.set_index(ITEM), log_file, "questions", provider)
    write_table(tables.sums.join(tables.scores), log_file, "sums", provider)
    write_table(tables.judges, log_file, "judges", provider)


def main(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="runner.show_run",
        description="Print how each question of a run went, and what the run cost.",
    )
    parser.add_argument(
        "log_file", type=Path, help="the log of a run or of the controls"
    )
    values = parser.parse_args(arguments)
    if not values.log_file.is_file():
        parser.error(f"there is no file {values.log_file}")
    provider = EvaluationSettings().price_list_provider
    try:
        tables = make_tables(read_log(values.log_file), provider)
    except WrongLogError as error:
        print(error, file=sys.stderr)
        return 1
    print_tables(tables, provider)
    write_tables(tables, values.log_file, provider)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
