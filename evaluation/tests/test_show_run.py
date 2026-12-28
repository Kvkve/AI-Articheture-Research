# Tests of the table for a reader and of the price. The logs are made up: the
# answers and the reports of the agent come from the test, the judges are
# "mockllm" with planned replies and planned counts of tokens, and each log is
# written and read by Inspect. The names of the models are real, so that the price
# list knows them. No agent runs here.
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import pytest
from inspect_ai.dataset import Sample
from inspect_ai.event import ModelEvent
from inspect_ai.log import read_eval_log, write_eval_log
from inspect_ai.model import ModelUsage
from test_scorers import ALIGNED, NOT_ALIGNED, PlannedJudge, question, score_all
from test_show_tables import Replies, make_log

from app.agent import AnswerReport, TokenCounts
from runner.config import EvaluationSettings
from runner.run_controls import run_controls
from runner.scorers import document_recall
from runner.show_run import main

HAIKU = "claude-haiku-5-5"
SONNET = "claude-sonnet-5-6"

# By the price list of genai-prices 0.4.1, in US dollars for a million tokens:
# claude-haiku-5-5   input 0.10, cache read 0.01, cache write 0.125, output 0.50,
#                    and with a prompt over 100,000 tokens 0.50, 0.05, 0.625, 2.50
# claude-sonnet-5-6  input 2, cache read 0.10, cache write 2.50, output 10

# One request to the judge with 1,000 new tokens, 4,000 read from the cache, 2,000
# written to it and 300 of output:
# 1,000 x 2 + 4,000 x 0.10 + 2,000 x 2.50 + 300 x 10 = 10,400, for a million.
USAGE_OF_JUDGE = ModelUsage(
    input_tokens=1000,
    input_tokens_cache_read=4000,
    input_tokens_cache_write=2000,
    output_tokens=300,
    total_tokens=7300,
)
PRICE_OF_JUDGE = 0.0104


def tokens(input: int, output: int, read: int = 0, written: int = 0) -> TokenCounts:
    return TokenCounts(
        input=input,
        read_from_cache=read,
        written_to_cache=written,
        output=output,
        reasoning=0,
    )


def answered(
    name: str,
    *requests: TokenCounts,
    model: str = HAIKU,
    failed_requests: int = 0,
    seconds: tuple[float, float] = (1.0, 2.0),
    **metadata: Any,
) -> Sample:
    """A question with what the solver of a run keeps for it."""
    report = AnswerReport(
        tool_calls=[],
        tokens=tokens(
            sum(request.input for request in requests),
            sum(request.output for request in requests),
        ),
        tokens_of_each_request=list(requests),
        model_requests=len(requests) + failed_requests,
    )
    return question(
        name,
        made_up_model=model,
        answer_report=asdict(report),
        seconds_until_first_text=seconds[0],
        seconds_until_end=seconds[1],
        **metadata,
    )


def sonnet(replies: Replies | None = None) -> PlannedJudge:
    return PlannedJudge(replies or {"": ALIGNED}, SONNET, USAGE_OF_JUDGE)


def show(log_file: Path) -> None:
    assert main([str(log_file)]) == 0


def read_table(log_file: Path, name: str) -> pd.DataFrame:
    # The first column has the names of the rows: the id of a question, the
    # category or the judge.
    return read_file(log_file.with_name(f"{log_file.stem}_{name}.csv"))


def read_file(file: Path) -> pd.DataFrame:
    table = pd.read_csv(file, index_col=0)
    # Every file also says where its prices come from.
    source = {"genai_prices_version": "0.4.1", "price_list_provider": "anthropic"}
    for column, value in source.items():
        assert (table.pop(column) == value).all()
    return table


def test_the_price_of_the_agent_with_tokens_of_the_cache(tmp_path: Path) -> None:
    request = tokens(1000, 200, read=600, written=100)
    log_file = make_log(tmp_path, [sonnet()], answered("a", request))
    show(log_file)

    # The input of 1,000 holds the tokens of the cache, so 300 are new:
    # 300 x 0.10 + 600 x 0.01 + 100 x 0.125 + 200 x 0.50 = 148.5, for a million.
    row = read_table(log_file, "questions").loc["a"]
    assert row["agent_price"] == pytest.approx(0.0001485)
    counts = [f"agent_{name}" for name in ("input", "cache_read", "cache_write")]
    assert list(row[[*counts, "agent_output", "agent_requests"]]) == [
        1000,
        600,
        100,
        200,
        1,
    ]


def test_each_request_of_the_agent_is_priced_on_its_own(tmp_path: Path) -> None:
    requests = [tokens(60_000, 100), tokens(60_000, 100), tokens(120_000, 100)]
    log_file = make_log(tmp_path, [sonnet()], answered("a", *requests))
    show(log_file)

    # Two requests below the size at which the model costs more:
    # 60,000 x 0.10 + 100 x 0.50 = 6,050 each. One above it:
    # 120,000 x 0.50 + 100 x 2.50 = 60,250. Together 72,350, for a million. The
    # 240,000 tokens as one request would cost 120,750.
    row = read_table(log_file, "questions").loc["a"]
    assert row["agent_price"] == pytest.approx(0.07235)
    assert row["agent_input"] == 240_000


def test_the_price_of_a_judge_with_tokens_of_the_cache(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # One request for correctness, and one for each of the two facts.
    judge = sonnet({"aligned": ALIGNED, "": "yes"})
    log_file = make_log(tmp_path, [judge], question("a", answer_facts=["Tin", "Ice"]))
    show(log_file)

    row = read_table(log_file, "questions").loc["a"]
    assert row["judges_price"] == pytest.approx(3 * PRICE_OF_JUDGE)
    # Inspect gives 1,000 as the input. All input is 1,000 + 4,000 + 2,000.
    assert row["judges_input"] == 3 * 7000
    [judges] = read_table(log_file, "judges").reset_index().to_dict("records")
    assert judges == {
        "judge": f"mockllm/{SONNET}",
        "requests": 3,
        "input": 21000,
        "cache_read": 12000,
        "cache_write": 6000,
        "output": 900,
        "price": pytest.approx(3 * PRICE_OF_JUDGE),
    }
    assert "No price for the model" not in capsys.readouterr().out


def test_a_later_scoring_is_in_the_price_of_its_judge(tmp_path: Path) -> None:
    # Two scorings by one judge and one by another, and no tokens of the cache for
    # the other one: 1,000 x 0.10 + 100 x 0.50 = 150, for a million.
    haiku = PlannedJudge(
        {"": ALIGNED},
        HAIKU,
        ModelUsage(input_tokens=1000, output_tokens=100, total_tokens=1100),
    )
    log_file = make_log(tmp_path, [sonnet(), sonnet(), haiku], question("a"))
    show(log_file)

    judges = read_table(log_file, "judges")
    assert judges["requests"].to_dict() == {
        f"mockllm/{HAIKU}": 2,
        f"mockllm/{SONNET}": 3,
    }
    assert judges.loc[f"mockllm/{SONNET}", "price"] == pytest.approx(0.0312)
    assert judges.loc[f"mockllm/{HAIKU}", "price"] == pytest.approx(0.0003)
    row = read_table(log_file, "questions").loc["a"]
    assert row["judges_requests"] == 5
    assert row["judges_price"] == pytest.approx(0.0315)


def test_a_model_that_the_price_list_does_not_know_has_no_price(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # genai-prices takes the name of the second question for "claude-sonnet-4-5".
    log_file = make_log(
        tmp_path,
        [sonnet(), PlannedJudge({"": ALIGNED}, "unknown-judge")],
        answered("a", tokens(1000, 100), model="unknown-agent"),
        answered("b", tokens(1000, 100), model="claude-sonnet-4-5-new"),
        answered("c", tokens(1000, 100)),
    )
    show(log_file)

    lines = capsys.readouterr().out.splitlines()
    without_price = [line for line in lines if line.startswith("No price for the ")]
    assert [line.split(":")[0] for line in without_price] == [
        "No price for the model claude-sonnet-4-5-new",
        "No price for the model unknown-agent",
        "No price for the model unknown-judge",
    ]
    rows = read_table(log_file, "questions")
    assert rows["agent_price"].isna().to_dict() == {"a": True, "b": True, "c": False}
    assert list(rows["agent_input"]) == [1000, 1000, 1000]
    # The price of one judge alone would look like the price of both, and that of
    # one question like that of its category.
    assert rows["judges_price"].isna().all()
    assert read_table(log_file, "sums")["agent_price_sum"].isna().all()
    judges = read_table(log_file, "judges")["price"]
    assert judges[f"mockllm/{SONNET}"] == pytest.approx(3 * PRICE_OF_JUDGE)
    assert pd.isna(judges["mockllm/unknown-judge"])


@pytest.mark.usefixtures("three_questions")
def test_a_log_of_the_controls_has_only_the_price_of_the_judge(
    capsys: pytest.CaptureFixture[str],
) -> None:
    log = run_controls(EvaluationSettings(), sonnet().model)
    assert log is not None
    log_file = Path(log.location)
    show(log_file)

    rows = read_table(log_file, "questions")
    assert rows.filter(regex="^agent_").isna().all(axis=None)
    assert rows["judges_price"].notna().all()
    # 14 requests for correctness, 14 for the class, and one for each of the two facts.
    assert read_table(log_file, "judges")["price"].sum() == pytest.approx(
        30 * PRICE_OF_JUDGE
    )
    printed = capsys.readouterr().out
    assert "Model of the agent: none\n" in printed
    assert "This log has no scores for each category.\n" in printed


def test_an_error_and_a_reached_limit_are_in_their_row(tmp_path: Path) -> None:
    failed = question("failed", answer_report=None)
    assert failed.metadata is not None
    del failed.metadata["made_up_answer"]
    log_file = make_log(
        tmp_path,
        [sonnet({"question judge failed?": "ERROR", "": ALIGNED})],
        failed,
        answered("judge failed", tokens(1000, 100)),
        answered("limited", tokens(1000, 100), reaches_the_time_limit=True),
        answered("good", tokens(1000, 100)),
    )
    show(log_file)

    rows = read_table(log_file, "questions")
    assert "made_up_answer" in rows.loc["failed", "error"]
    assert "A planned error of the judge." in rows.loc["judge failed", "error"]
    assert rows["error"].notna().sum() == 2
    assert rows.loc["limited", "limit"] == "time"
    assert rows["limit"].notna().sum() == 1
    # The tokens until the limit were used all the same.
    assert rows.loc["limited", "agent_input"] == 1000
    # A question with no tokens at all hides no sum, and a failed request to the
    # judge neither: 3 x (1,000 x 0.10 + 100 x 0.50) = 450, for a million.
    sums = read_table(log_file, "sums").loc["all"]
    assert sums["agent_price_sum"] == pytest.approx(0.00045)
    assert sums["judges_price_sum"] == pytest.approx(rows["judges_price"].sum())


def test_requests_with_no_count_of_tokens_are_named(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = make_log(
        tmp_path,
        [PlannedJudge({"": "ERROR"}, SONNET)],
        answered("a", tokens(1000, 100), failed_requests=2),
    )
    show(log_file)

    printed = capsys.readouterr().out
    end = "with no count of tokens, which are not in the price"
    assert f"Requests of the agent {end}: 2\n" in printed
    assert f"Requests of the judges {end}: 1\n" in printed
    assert read_table(log_file, "questions").loc["a", "agent_requests"] == 3


def test_a_row_shows_how_many_requests_have_no_count_of_tokens(
    tmp_path: Path,
) -> None:
    # The request about the one fact fails, and the one for correctness has its
    # count. The price of the row is the price of the requests with a count.
    judge = sonnet({"aligned": ALIGNED, "Tin": "ERROR"})
    log_file = make_log(
        tmp_path,
        [judge],
        answered("a", tokens(1000, 100), failed_requests=2, answer_facts=["Tin"]),
        answered("b", tokens(1000, 100)),
        question("c"),
    )
    show(log_file)

    rows = read_table(log_file, "questions")
    of_agent = rows["agent_requests_without_counts"]
    assert (of_agent["a"], of_agent["b"]) == (2, 0)
    assert pd.isna(of_agent["c"])
    assert list(rows["judges_requests"]) == [2, 1, 1]
    assert list(rows["judges_requests_without_counts"]) == [1, 0, 0]
    assert rows.loc["a", "judges_price"] == pytest.approx(PRICE_OF_JUDGE)


def test_more_tokens_of_the_cache_than_input_give_no_price(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = make_log(
        tmp_path,
        [sonnet()],
        answered("a", tokens(0, 200, read=600)),
        answered("b", tokens(1000, 100)),
        # Each count is below the input, and the two together are above it.
        answered("c", tokens(1000, 100, read=600, written=600)),
    )
    show(log_file)

    printed = capsys.readouterr().out
    assert (
        "Requests of the agent with no price, because they report more tokens of "
        "the cache than input: 2\n"
    ) in printed
    assert "No price for the model" not in printed
    prices = read_table(log_file, "questions")["agent_price"]
    assert prices["b"] == pytest.approx(0.00015)
    assert prices.isna().to_dict() == {"a": True, "b": False, "c": True}


def test_the_price_is_the_one_of_the_time_in_the_log(tmp_path: Path) -> None:
    # By the price list, claude-opus-4-6 cost more for a prompt over 200,000 tokens
    # before 2026-03-13: 10 and 37.50 in the place of 5 and 25.
    model = "claude-opus-4-6"
    usage = ModelUsage(input_tokens=250_000, output_tokens=1000, total_tokens=251_000)
    log_file = make_log(
        tmp_path,
        [PlannedJudge({"": ALIGNED}, model, usage)],
        answered("a", tokens(250_000, 1000), model=model),
    )
    log = read_eval_log(log_file)
    log.eval.created = "2026-02-01T12:00:00+00:00"
    for sample in log.samples or []:
        for event in sample.events:
            if isinstance(event, ModelEvent):
                event.timestamp = datetime(2026, 2, 1, 12, tzinfo=UTC)
    write_eval_log(log, log_file)
    show(log_file)

    # 250,000 x 10 + 1,000 x 37.50 = 2,537,500, for a million. Today it is 1.275.
    row = read_table(log_file, "questions").loc["a"]
    assert row["agent_price"] == pytest.approx(2.5375)
    assert row["judges_price"] == pytest.approx(2.5375)


def test_the_sums_and_the_medians_for_each_category(tmp_path: Path) -> None:
    log_file = make_log(
        tmp_path,
        [sonnet({"question b?": NOT_ALIGNED, "": ALIGNED})],
        answered("a", tokens(1000, 100), seconds=(1, 10)),
        answered("b", tokens(2000, 300), tokens(2000, 100), seconds=(2, 40)),
        answered("c", tokens(8000, 700), seconds=(6, 20), question_type="other"),
    )
    show(log_file)

    sums = read_table(log_file, "sums")
    assert list(sums.index) == ["basic", "other", "all"]
    assert list(sums["questions"]) == [2, 1, 3]
    # "basic" has the questions with 1,000 and 4,000 tokens of input, in one and in
    # two requests. "all" has 1,000, 4,000 and 8,000, whose middle is 4,000.
    assert list(sums["agent_input_sum"]) == [5000, 8000, 13000]
    assert list(sums["agent_input_median"]) == [2500, 8000, 4000]
    assert list(sums["agent_output_sum"]) == [500, 700, 1200]
    assert list(sums["agent_output_median"]) == [250, 700, 400]
    assert list(sums["agent_requests_sum"]) == [3, 1, 4]
    assert list(sums["seconds_until_first_text_sum"]) == [3, 6, 9]
    assert list(sums["seconds_until_first_text_median"]) == [1.5, 6, 2]
    assert list(sums["seconds_until_end_sum"]) == [50, 20, 70]
    assert list(sums["seconds_until_end_median"]) == [25, 20, 20]
    # basic: 5,000 x 0.10 + 500 x 0.50 = 750. other: 8,000 x 0.10 + 700 x 0.50 =
    # 1,150. For a million.
    assert list(sums["agent_price_sum"]) == pytest.approx([0.00075, 0.00115, 0.0019])
    assert list(sums["judges_price_sum"]) == pytest.approx(
        [2 * PRICE_OF_JUDGE, PRICE_OF_JUDGE, 3 * PRICE_OF_JUDGE]
    )
    # The figures of the log: one of two, one of one, two of three.
    scores = sums[f"score_correctness_{SONNET}"]
    assert list(scores) == pytest.approx([0.5, 1, 2 / 3])


def test_each_run_of_a_question_is_a_row(tmp_path: Path) -> None:
    log_file = make_log(
        tmp_path,
        [sonnet({"": [ALIGNED, NOT_ALIGNED]})],
        # Inspect leaves a report of this length out of its short form of a log.
        answered("a", *[tokens(1000, 100)] * 30),
        runs=2,
    )
    show(log_file)

    rows = read_table(log_file, "questions")
    assert list(rows["run"]) == [1, 2]
    assert list(rows["agent_input"]) == [30_000, 30_000]
    assert list(rows[f"score_correctness_{SONNET}"]) == ["yes", "no"]
    sums = read_table(log_file, "sums").loc["all"]
    assert (sums["questions"], sums["runs"]) == (1, 2)
    # The ways in which the log puts the two runs together.
    name = f"score_correctness_{SONNET}, "
    assert sums[f"{name}mean"] == 0.5
    assert (sums[f"{name}at_least_1"], sums[f"{name}at_least_2"]) == (1, 0)


def test_the_files_hold_what_was_printed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Wide enough for one line for each row.
    monkeypatch.setenv("COLUMNS", "5000")
    log_file = make_log(
        tmp_path,
        [sonnet({"aligned": ALIGNED, "": "yes"})],
        answered("a", tokens(1111, 100), answer_facts=["Tin"]),
        answered("b", tokens(2222, 100)),
    )
    content = log_file.read_bytes()
    show(log_file)
    first = {file: file.read_bytes() for file in log_file.parent.glob("*.csv")}
    printed = capsys.readouterr().out
    show(log_file)

    assert {file.name for file in first} == {
        f"{log_file.stem}_{name}.csv" for name in ("questions", "sums", "judges")
    }
    # A second call writes the same files again, and the log is as it was.
    assert {file: file.read_bytes() for file in first} == first
    assert log_file.read_bytes() == content

    lines = [line.split() for line in printed.splitlines()]
    rows = read_table(log_file, "questions")
    [header] = [line for line in lines if "agent_price" in line]
    # Only the first line of the names of the columns has no "id" and "run".
    assert header == [name for name in rows.columns if name != "run"]
    for name, row in rows.iterrows():
        [line] = [line for line in lines if line[:2] == [name, "1"]]
        assert str(row["agent_input"]) in line
        assert f"{row['agent_price']:.6f}" in line
        assert f"{row['judges_price']:.6f}" in line
    sums = read_table(log_file, "sums")
    assert ["agent_input_sum", *map(str, sums["agent_input_sum"])] in lines
    # Completeness has two figures, and each has a column.
    figures = rows.filter(regex="^score_completeness_")
    assert list(figures.loc["a"]) == [1, 1]


def test_a_log_that_no_judge_scored_has_the_price_of_the_agent(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log = score_all(tmp_path, document_recall(), answered("a", tokens(1000, 100)))
    log_file = Path(log.location)
    show(log_file)

    assert "This log has no request to a judge.\n" in capsys.readouterr().out
    row = read_table(log_file, "questions").loc["a"]
    assert row["agent_price"] == pytest.approx(0.00015)
    assert pd.isna(row["judges_price"])


def test_the_provider_of_the_price_list_is_a_setting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("EVALUATION_PRICE_LIST_PROVIDER", "openai")
    log_file = make_log(tmp_path, [sonnet()], question("a"))
    show(log_file)

    printed = capsys.readouterr().out
    assert f"No price for the model {SONNET}: " in printed
    assert "for the provider openai." in printed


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
    assert list(tmp_path.iterdir()) == [file]
