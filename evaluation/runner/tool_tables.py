# Two tables on what the agent did in a kept log: what it did with its tools, and
# where the answers that are judged wrong went wrong. They ask no model. The command
# show_tables.py prints them. They are functions of their own here, so that another
# command can print them too.
#
# The split of the wrong answers follows two papers. The three kinds of failure are
# those of "Search, Inspect, Fetch" (arXiv 2608.02751), and that the earliest one
# holds is the rule of "Question's Gambit" (arXiv 2609.14412). See docs/sources.md.
import json

import pandas as pd
from inspect_ai.log import EvalLog

from app.agent import TooManyTurnsError
from app.knowledge_tools import READ_DOCUMENT, SEARCH
from runner.agent_solver import REFUSED_AT_THE_LIMIT
from runner.run_controls import CONTROLS_TASK
from runner.scorers import CORRECTNESS
from runner.verdicts import leave_out_failed_answers, list_scorings, list_verdicts

# The columns that read_samples of verdicts.py makes of the metadata of a question.
REPORT = "metadata_answer_report"
TEXTS = "metadata_texts_before_a_tool_call"
DOCUMENTS = [
    "metadata_expected_doc_ids",
    "metadata_documents_found",
    "metadata_documents_read",
]

NO_RESULT = "no result"
NEXT_CALLS = {SEARCH: "a search", READ_DOCUMENT: "a read"}
ANOTHER_TOOL = "another tool"
NO_NEXT_CALL = "none"

NO_LISTED_DOCUMENT = "no listed document"
RETRIEVAL_FAILURE = "retrieval failure"
SELECTION_FAILURE = "selection failure"
SYNTHESIS_FAILURE = "synthesis failure"

JUDGED_RIGHT = "judged right"
NO_VERDICT = "no verdict"
ENDED_WITH_AN_ERROR = "ended with an error"

OUTCOMES = [
    JUDGED_RIGHT,
    NO_LISTED_DOCUMENT,
    RETRIEVAL_FAILURE,
    SELECTION_FAILURE,
    SYNTHESIS_FAILURE,
    NO_VERDICT,
    ENDED_WITH_AN_ERROR,
]

QUESTION_SET = "set of the question"
NO_SET_NAMED = "no set named"

NO_VALUE = "-"

THIS_IS_A_LOG_OF_THE_CONTROLS = "This is a log of the controls: no agent ran."

WHAT_AN_OLDER_LOG_LACKS = (
    "This log does not hold which calls were refused, which searches gave nothing, "
    "which\nresults had an error, and how often a text came before a tool call. It "
    "was written\nbefore a run kept these."
)

LIMITS_OF_THE_TEXTS = (
    "A text that was cut at the limit of output tokens counts too. A text of the last\n"
    "call of the model does not, also when the answer used up its turns there."
)

LIMITS_OF_THE_NEXT_CALL = (
    "The next call is the one that started next, also when it did not work. When the\n"
    "model asked for several tools in one message, it had not seen the result yet. The\n"
    "log does not mark this."
)

LIMITS_OF_THE_SPLIT = (
    "Of the four groups, the first one that applies holds, from left to right. All\n"
    "listed documents must be found, and then all must be read.\n"
    '"Read" means that the agent got some text of the document, perhaps not the right\n'
    "part. An excerpt of a search can be enough to answer. So a document that was not\n"
    "found or not read need not be the cause.\n"
    "A listed document that is not in the index can never be found. A wrong answer to\n"
    "its question is always a retrieval failure, whatever the agent did.\n"
    "An answer that the time limit stopped is judged like any other, and the table\n"
    "does not mark it.\n"
    "The list of documents may be incomplete, and no person checked the verdicts."
)


def list_calls(samples: pd.DataFrame) -> pd.DataFrame:
    # One row for each tool call, in the order in which the calls started. Its index
    # is the one of its answer in "samples". A log from before the short form has
    # only the names, and the other columns are empty.
    calls = (
        samples[REPORT]
        .dropna()
        # Else pandas makes lists of pyarrow, and cannot take lists that are all empty
        # apart.
        .astype("object")
        .map(lambda report: json.loads(report)["tool_calls"])
        .explode()
        .dropna()
    )
    return pd.DataFrame(
        calls.tolist(),
        index=calls.index,
        columns=["name", "outcome", "results_found", "result_error"],
    )


def count_by_answer(
    samples: pd.DataFrame, calls: pd.DataFrame, is_counted: pd.Series
) -> pd.Series:
    counts = calls[is_counted].groupby(level=0).size()
    # An answer that did not begin has no report. So it has no number, and not a 0.
    began = samples[REPORT].notna()
    return counts.reindex(samples.index, fill_value=0).astype("Int64").where(began)


def count_for_each_answer(samples: pd.DataFrame, calls: pd.DataFrame) -> pd.DataFrame:
    answers = pd.DataFrame(
        {
            "question": samples["id"],
            "run": samples["epoch"],
            "tool calls": count_by_answer(samples, calls, calls["name"].notna()),
        }
    )
    if TEXTS in samples:
        refused = calls["outcome"].eq(REFUSED_AT_THE_LIMIT)
        answers["refused calls"] = count_by_answer(samples, calls, refused)
        answers["texts before a tool call"] = samples[TEXTS].astype("Int64")
    # The log has an error as text, with the name of its class in front.
    used_up = (
        samples["error"]
        .astype("string")
        .str.startswith(TooManyTurnsError.__name__)
        .fillna(False)
    )
    answers["turns used up"] = used_up.map({True: "yes", False: "no"})
    return answers


def list_what_came_next(samples: pd.DataFrame, calls: pd.DataFrame) -> pd.DataFrame:
    # One row for each search with no result and for each result with an error.
    by_answer = calls.groupby(level=0)
    next_name = by_answer["name"].shift(-1)
    gave_nothing = calls["results_found"].eq(0)
    rows = pd.DataFrame(
        {
            "question": samples["id"].reindex(calls.index),
            "run": samples["epoch"].reindex(calls.index),
            "call": by_answer.cumcount() + 1,
            "result": calls["result_error"].mask(gave_nothing, NO_RESULT),
            "next call": next_name.map(NEXT_CALLS)
            .fillna(ANOTHER_TOOL)
            .mask(next_name.isna(), NO_NEXT_CALL),
        }
    )
    return rows.dropna(subset="result")


def print_rows(table: pd.DataFrame) -> None:
    cells = table.astype("object").where(table.notna(), NO_VALUE)
    print(cells.to_string(index=False))


def print_tools(log: EvalLog, samples: pd.DataFrame) -> None:
    """Print what the agent did with its tools. Takes also the failed answers."""
    print("\n== What the agent did with its tools")
    if log.eval.task == CONTROLS_TASK:
        print(THIS_IS_A_LOG_OF_THE_CONTROLS)
        return
    if REPORT not in samples:
        print("This log does not hold the tool calls of its answers.")
        return
    calls = list_calls(samples)
    answers = count_for_each_answer(samples, calls)
    print_rows(answers)
    numbers = answers["tool calls"].dropna()
    print(
        f"Answers that began: {len(numbers)}. Left out of the figures on tool calls: "
        f"{len(answers) - len(numbers)}"
    )
    figures = (
        f"median {numbers.median():g}, most {numbers.max()}"
        if len(numbers)
        else "not defined"
    )
    print(f"Tool calls of an answer: {figures}")
    print(
        f"Answers that used up their turns: {answers['turns used up'].eq('yes').sum()}"
    )
    # The solver writes this field for every answer, also for one that did not begin.
    # So it tells an older log from one with no tool call.
    if TEXTS not in samples:
        print(WHAT_AN_OLDER_LOG_LACKS)
        return
    print(f"Answers with a refused call: {answers['refused calls'].gt(0).sum()}")
    texts = answers["texts before a tool call"]
    print(f"Texts before a tool call: {texts.sum()}, in {texts.gt(0).sum()} answers")
    print(LIMITS_OF_THE_TEXTS)

    came_next = list_what_came_next(samples, calls)
    print("\nEach search with no result and each result with an error:")
    if came_next.empty:
        print("No search was without a result, and no result had an error.")
        return
    print_rows(came_next)
    counts = pd.crosstab(came_next["result"], came_next["next call"]).reindex(
        columns=[*NEXT_CALLS.values(), ANOTHER_TOOL, NO_NEXT_CALL], fill_value=0
    )
    counts["all"] = counts.sum(axis="columns")
    print("\nHow often each next call came:")
    print_rows(counts.reset_index())
    print(LIMITS_OF_THE_NEXT_CALL)


def how_many_of(listed_ids: str, seen_ids: str) -> str:
    # Each list comes as JSON, as the table of samples has it. pandas would turn a
    # column of sets into lists, and a comparison of lists means something else.
    listed = set(json.loads(listed_ids))
    seen = set(json.loads(seen_ids))
    if not listed:
        return NO_VALUE
    if listed <= seen:
        return "all"
    return "none" if listed.isdisjoint(seen) else "a part"


def group_answers(answers: pd.DataFrame) -> pd.DataFrame:
    """Give each answer the group that it is in when it is judged wrong."""
    listed, found, read = (answers[column] for column in DOCUMENTS)
    of_found = listed.combine(found, how_many_of)
    of_read = listed.combine(read, how_many_of)
    return pd.DataFrame(
        {
            "id": answers["id"],
            "epoch": answers["epoch"],
            # The first condition that is true holds.
            "group": pd.Series(SYNTHESIS_FAILURE, index=answers.index).case_when(
                [
                    (of_found.eq(NO_VALUE), NO_LISTED_DOCUMENT),
                    (of_found.ne("all"), RETRIEVAL_FAILURE),
                    (of_read.ne("all"), SELECTION_FAILURE),
                ]
            ),
            "listed documents found": of_found,
            "listed documents read": of_read,
        }
    )


def add_groups(samples: pd.DataFrame, verdicts: pd.DataFrame) -> pd.DataFrame:
    # One row for each answer in each scoring of its correctness. For an answer that
    # ended with an error no judge was asked, so it has no score of any kind. It gets
    # no group, and stays in the table. An answer that the time limit stopped has
    # scores, and is judged like any other: it gets a group, which counts when it is
    # judged wrong.
    answer = ["id", "epoch"]
    sets = samples[[*answer, "question_set"]].fillna({"question_set": NO_SET_NAMED})
    with_groups = group_answers(leave_out_failed_answers(samples))
    return (
        verdicts[verdicts["score"] == CORRECTNESS]
        .merge(sets, on=answer)
        .merge(with_groups, on=answer, how="left")
        .rename(columns={"question_set": QUESTION_SET})
    )


def count_groups(grouped: pd.DataFrame) -> pd.DataFrame:
    outcome = grouped["group"].case_when(
        [
            (grouped["group"].isna(), ENDED_WITH_AN_ERROR),
            (grouped["verdict"].isna(), NO_VERDICT),
            (grouped["verdict"].eq("yes").fillna(False), JUDGED_RIGHT),
        ]
    )
    keys = [grouped[key] for key in ("judge", "scoring", QUESTION_SET)]
    counts = pd.crosstab(keys, outcome).reindex(columns=OUTCOMES, fill_value=0)
    counts.insert(0, "answers", counts.sum(axis="columns"))
    return counts.reset_index()


def list_wrong_answers(grouped: pd.DataFrame) -> pd.DataFrame:
    # One row for each answer that one scoring or more judged wrong. Its group rests
    # on the log only, so it is the same in every scoring. groupby leaves out the
    # answers with no group, which ended with an error.
    about_an_answer = [
        "id",
        "epoch",
        QUESTION_SET,
        "group",
        "listed documents found",
        "listed documents read",
    ]
    wrong = grouped["verdict"].eq("no").fillna(False)
    answers = (
        grouped.assign(wrong=wrong)
        .groupby(about_an_answer, as_index=False)
        .agg(
            **{
                "scorings that judged it wrong": ("wrong", "sum"),
                "scorings with a verdict": ("verdict", "count"),
            }
        )
        .rename(columns={"id": "question", "epoch": "run"})
    )
    return answers[answers["scorings that judged it wrong"] > 0]


def print_split(log: EvalLog, samples: pd.DataFrame) -> None:
    """Print where the wrong answers went wrong. Takes also the failed answers."""
    print("\n== Where the answers that are judged wrong went wrong")
    if log.eval.task == CONTROLS_TASK:
        print(THIS_IS_A_LOG_OF_THE_CONTROLS)
        return
    if not set(DOCUMENTS) <= set(samples.columns):
        print("This log does not hold which documents its answers found.")
        return
    verdicts = list_verdicts(samples, list_scorings(log))
    if not verdicts["score"].eq(CORRECTNESS).any():
        print("No judge was asked whether an answer is correct.")
        return
    grouped = add_groups(samples, verdicts)
    print_rows(count_groups(grouped))
    wrong = list_wrong_answers(grouped)
    if wrong.empty:
        print("\nNo answer was judged wrong.")
        return
    print("\nEach answer that one scoring or more judged wrong:")
    print_rows(wrong)
    print(LIMITS_OF_THE_SPLIT)
