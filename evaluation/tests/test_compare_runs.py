# Tests of two runs side by side, with made-up logs as in test_show_run.py.
from pathlib import Path

import pandas as pd
import pytest
from inspect_ai.dataset import Sample
from test_scorers import ALIGNED, NO_VERDICT, NOT_ALIGNED, PlannedJudge
from test_show_run import HAIKU, SONNET, answered, read_file, sonnet, tokens
from test_show_tables import make_log

from runner.compare_runs import main
from runner.show_run import main as show_run

CORRECTNESS_NAME = f"correctness_{SONNET}"


def make_run(folder: Path, judge: PlannedJudge, *questions: Sample) -> Path:
    folder.mkdir()
    return make_log(folder, [judge], *questions)


def compare(
    first: Path, second: Path, capsys: pytest.CaptureFixture[str]
) -> dict[str, str]:
    """The printed parts by their titles, with one space between two words."""
    capsys.readouterr()
    assert main([str(first), str(second)]) == 0
    lines = capsys.readouterr().out.splitlines()
    printed = "\n".join(" ".join(line.split()) for line in lines)
    parts = [part.partition("\n") for part in printed.split("== ")[1:]]
    return {title: text.strip() for title, _, text in parts}


def read_table(first: Path, second: Path, name: str) -> pd.DataFrame:
    file = f"{second.stem}_compared_with_{first.stem}_{name}.csv"
    return read_file(second.with_name(file))


def test_two_runs_side_by_side(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Wide enough for one line for each row.
    monkeypatch.setenv("COLUMNS", "5000")
    first = make_run(
        tmp_path / "first",
        sonnet(),
        answered("changes", tokens(1000, 100), seconds=(1, 10)),
        answered("no verdict", tokens(1000, 100)),
        answered("only first", tokens(1000, 100)),
        answered("same", tokens(1000, 100)),
    )
    second = make_run(
        tmp_path / "second",
        sonnet(
            {
                "question changes?": NOT_ALIGNED,
                "question no verdict?": NO_VERDICT,
                "": ALIGNED,
            }
        ),
        answered("changes", tokens(2000, 100), tokens(3000, 100), seconds=(2, 30)),
        answered("no verdict", tokens(1000, 100)),
        answered("only second", tokens(1000, 100), question_type="other"),
        answered("same", tokens(1000, 100)),
    )

    printed = compare(first, second, capsys)

    assert printed["Questions that only one run has"].splitlines()[-2:] == [
        "only first 1 only the first",
        "only second 1 only the second",
    ]
    # Only the lines below the two lines with the names of the columns.
    assert printed["Scores that differ"].splitlines()[2:] == [
        f"changes 1 {CORRECTNESS_NAME} yes no"
    ]
    one_score = "Answers with a score in one run and with no score in the other"
    assert printed[one_score].splitlines()[2:] == [
        f"no verdict 1 {CORRECTNESS_NAME} yes"
    ]

    rows = read_table(first, second, "questions")
    assert rows["in_runs"].to_dict() == {
        "changes": "both",
        "no verdict": "both",
        "only first": "only the first",
        "only second": "only the second",
        "same": "both",
    }
    changed = rows.loc["changes"]
    # 1,000 x 0.10 + 100 x 0.50 = 150, and 5,000 x 0.10 + 200 x 0.50 = 600, for a
    # million.
    pairs = {
        "agent_input": (1000, 5000),
        "agent_requests": (1, 2),
        "seconds_until_first_text": (1, 2),
        "seconds_until_end": (10, 30),
        "agent_price": (0.00015, 0.0006),
        "judges_price": (0.0104, 0.0104),
    }
    for name, pair in pairs.items():
        assert (changed[f"{name}_1"], changed[f"{name}_2"]) == pytest.approx(pair)
    assert pd.isna(rows.loc["only first", "agent_input_2"])

    sums = read_table(first, second, "sums")
    assert sums.loc["other", "in_runs"] == "only the second"
    assert sums.loc["all", "agent_input_sum_1"] == 4000
    assert sums.loc["all", "agent_input_sum_2"] == 8000
    # In the second run three answers have a verdict, and two of them are right.
    assert sums.loc["all", f"score_{CORRECTNESS_NAME}_1"] == 1
    assert sums.loc["all", f"score_{CORRECTNESS_NAME}_2"] == pytest.approx(2 / 3)
    printed_sums = printed["The sums, the medians and the scores of both runs"]
    assert "agent_input_sum_1 4000 4000\n" in printed_sums
    assert printed_sums.startswith("The two runs do not hold the same questions")

    # The figures are those of the first command.
    assert show_run([str(second)]) == 0
    alone = read_file(second.with_name(f"{second.stem}_questions.csv")).drop(
        columns="run"
    )
    both = rows.loc[alone.index, [f"{name}_2" for name in alone.columns]]
    pd.testing.assert_frame_equal(
        both.set_axis(alone.columns, axis="columns"), alone, check_dtype=False
    )


def test_two_runs_with_other_judges_have_no_score_to_compare(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Document recall has no value here, because the questions list no document.
    first = make_run(tmp_path / "first", sonnet(), answered("a", tokens(1000, 100)))
    second = make_run(
        tmp_path / "second",
        PlannedJudge({"": NOT_ALIGNED}, HAIKU),
        answered("a", tokens(1000, 100)),
    )

    printed = compare(first, second, capsys)

    assert printed["Questions that only one run has"] == "None."
    assert printed["Scores that differ"] == "None."
    only = printed["Scores that only one run has, for example by another judge"]
    assert f"Only the first: completeness_{SONNET}, {CORRECTNESS_NAME}\n" in only
    assert f"Only the second: completeness_{HAIKU}, correctness_{HAIKU}" in only


def test_a_fact_with_no_verdict_is_explained(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("COLUMNS", "5000")
    first, second = [
        make_run(
            tmp_path / name,
            sonnet({"aligned": ALIGNED, "": reply}),
            answered("a", tokens(1000, 100), answer_facts=["Tin"]),
        )
        for name, reply in (("first", "yes"), ("second", "Perhaps."))
    ]

    printed = compare(first, second, capsys)

    *_, row, line = printed["Scores that differ"].splitlines()
    figure = "completeness_no_verdict_is_wrong"
    assert row == f"a 1 completeness_{SONNET}/{figure} 1.000 0.000"
    assert line.startswith(f"The figure {figure} also differs where a judge gave no ")
    sums = printed["The sums, the medians and the scores of both runs"]
    assert "do not hold the same questions" not in sums


def test_a_file_that_is_no_log_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = make_run(tmp_path / "run", sonnet(), answered("a", tokens(1000, 100)))
    file = tmp_path / "text.eval"
    file.write_text("This is no log.", encoding="utf-8")

    assert main([str(log_file), str(file)]) == 1

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("Inspect cannot read this file as a log: ")
    assert captured.err.count("\n") == 1
