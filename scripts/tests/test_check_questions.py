import json
from pathlib import Path
from typing import Any

import pytest

from check_questions import (
    LARGEST_NUMBER_OF_QUESTIONS,
    SMALLEST_NUMBER_OF_QUESTIONS,
    ChosenQuestion,
    check_number_of_questions,
    check_project_fields,
    main,
    read_lines,
)
from fetch_test_documents import read_list
from lay_out_test_documents import read_sets

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent.parent

WIKI_ONE = "dsid_" + "1" * 32
WIKI_TWO = "dsid_" + "2" * 32
TICKET = "dsid_" + "3" * 32
MAIL = "dsid_" + "4" * 32

# "all" includes "base" through "larger" only.
MADE_UP_LIST = {
    "resources": [
        {"name": "wiki.zip", "path": "https://files.example/wiki.zip"},
        {"name": "tickets.zip", "path": "https://files.example/tickets.zip"},
        {"name": "mail.zip", "path": "https://files.example/mail.zip"},
    ],
    "sets": [
        {"name": "base", "includes": [], "add": ["wiki.zip"]},
        {"name": "larger", "includes": ["base"], "add": ["tickets.zip"]},
        {"name": "all", "includes": ["larger"], "add": ["mail.zip"]},
    ],
}
DOCUMENTS_OF_SETS = {
    "base": [WIKI_ONE, WIKI_TWO],
    "larger": [WIKI_ONE, WIKI_TWO, TICKET],
    "all": [WIKI_ONE, WIKI_TWO, TICKET, MAIL],
}


def make_question(
    question_id: str,
    set_name: str,
    document_ids: list[str],
    *,
    category: str = "basic",
    checked_on: str | None = None,
) -> dict[str, Any]:
    return {
        "question_id": question_id,
        "question_type": category,
        "source_types": ["wiki"] if document_ids else [],
        "question": f"What does {question_id} ask?",
        "expected_doc_ids": document_ids,
        "gold_answer": "A made-up answer.",
        "answer_facts": ["A made-up fact."],
        "project": {"set": set_name, "answer_checked_on": checked_on},
    }


def questions_in_order() -> list[dict[str, Any]]:
    return [
        make_question("q1", "base", [WIKI_ONE]),
        make_question("q2", "larger", [WIKI_ONE, TICKET], category="hard"),
        make_question("q3", "base", [], category="no_answer"),
        make_question("q4", "larger", [TICKET]),
    ]


def write_json_lines(file_path: Path, lines: list[dict[str, Any]]) -> None:
    file_path.write_text("".join(json.dumps(line) + "\n" for line in lines))


def without_project(question: dict[str, Any]) -> dict[str, Any]:
    return {name: value for name, value in question.items() if name != "project"}


def add_document(tmp_path: Path, set_name: str, document_id: str, title: str) -> None:
    folder = tmp_path / "sets" / set_name / "source"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{document_id}__{title}.txt").write_text("A made-up document.")


def write_files(tmp_path: Path, questions: list[dict[str, Any]]) -> None:
    """Write the questions, a release that holds them, the list and the documents."""
    write_json_lines(tmp_path / "chosen.jsonl", questions)
    release = [
        without_project(line)
        for line in [make_question("not-chosen", "base", [WIKI_ONE]), *questions]
    ]
    write_json_lines(tmp_path / "release.jsonl", release)
    (tmp_path / "datapackage.json").write_text(json.dumps(MADE_UP_LIST))
    for set_name, document_ids in DOCUMENTS_OF_SETS.items():
        for document_id in document_ids:
            add_document(tmp_path, set_name, document_id, "a-title")


def run_command(tmp_path: Path, *, smallest: int = 1, largest: int = 10) -> int:
    return main(
        [
            "--questions",
            str(tmp_path / "chosen.jsonl"),
            "--release",
            str(tmp_path / "release.jsonl"),
            "--list",
            str(tmp_path / "datapackage.json"),
            "--sets",
            str(tmp_path / "sets"),
            "--smallest",
            str(smallest),
            "--largest",
            str(largest),
        ]
    )


def message_of_stop(output: pytest.CaptureFixture[str]) -> str:
    """Return the message of a run that stopped: one line, and no report."""
    captured = output.readouterr()
    assert captured.out == ""
    assert len(captured.err.splitlines()) == 1
    assert captured.err.startswith("Stopped at ")
    return captured.err


def test_file_in_order_passes_and_the_numbers_are_printed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_files(tmp_path, questions_in_order())
    before = sorted(tmp_path.rglob("*"))

    assert run_command(tmp_path) == 0

    assert capsys.readouterr().out.splitlines() == [
        "Questions: 4 (base 2, larger 2, all 0)",
        "Category basic: 2 (base 1, larger 1, all 0)",
        "Category hard: 1 (base 0, larger 1, all 0)",
        "Category no_answer: 1 (base 1, larger 0, all 0)",
        "Documents: 2 questions need one, 1 need more, 1 name none",
        (
            "Expected answers: 0 checked of 3 that can be checked; 1 cannot be "
            "checked, because the question names no document"
        ),
    ]
    assert sorted(tmp_path.rglob("*")) == before


def test_id_that_a_question_lists_two_times_is_one_document(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_files(tmp_path, [make_question("q1", "base", [WIKI_ONE, WIKI_ONE])])

    assert run_command(tmp_path) == 0

    assert "1 questions need one, 0 need more" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("changed_fields", "place"),
    [
        ({"question": 5}, "question"),
        ({"expected_doc_ids": WIKI_ONE}, "expected_doc_ids"),
        ({"answer_facts": ["A fact.", None]}, "answer_facts.1"),
        ({"project": {"answer_checked_on": None}}, "project.set"),
        ({"project": {"set": "base"}}, "project.answer_checked_on"),
        ({"note": "Not a field of a line."}, "note"),
        (
            {"project": {"set": "base", "answer_checked_on": None, "note": ""}},
            "project.note",
        ),
    ],
)
def test_line_with_a_wrong_field_stops(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    changed_fields: dict[str, object],
    place: str,
) -> None:
    questions = questions_in_order()
    questions[2] |= changed_fields
    write_files(tmp_path, questions)

    assert run_command(tmp_path) == 1

    assert f"chosen.jsonl: line 3: {place}: " in message_of_stop(capsys)


@pytest.mark.parametrize("field", list(make_question("q1", "base", [])))
def test_line_with_a_missing_field_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], field: str
) -> None:
    questions = questions_in_order()
    del questions[1][field]
    write_files(tmp_path, questions)

    assert run_command(tmp_path) == 1

    assert f"chosen.jsonl: line 2: {field}: Field required" in message_of_stop(capsys)


@pytest.mark.parametrize(
    "no_date",
    [
        "yesterday",
        "",
        "2026-13-01",
        "2026-02-30",
        "2026-12-24T00:00:00",
        "1766534400",
        "24/12/2026",
        "20261224",
        "2026-W52-4",
        " 2026-12-24",
        5,
        1766534400,
        0,
        1.5,
        True,
        [],
        {},
    ],
)
def test_answer_checked_on_that_is_no_date_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], no_date: object
) -> None:
    questions = questions_in_order()
    questions[3]["project"]["answer_checked_on"] = no_date
    write_files(tmp_path, questions)

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert "chosen.jsonl: line 4: project.answer_checked_on: " in message
    if isinstance(no_date, str):
        assert "the date is not in the format YYYY-MM-DD" in message


@pytest.mark.parametrize("text", ["no JSON", "", "[]", '{"question_id": '])
def test_line_that_is_no_json_object_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], text: str
) -> None:
    write_files(tmp_path, questions_in_order())
    questions_path = tmp_path / "chosen.jsonl"
    lines = questions_path.read_text().splitlines()
    lines[1] = text
    questions_path.write_text("\n".join(lines))

    assert run_command(tmp_path) == 1

    assert "chosen.jsonl: line 2: the top level: " in message_of_stop(capsys)


def test_line_separator_inside_a_text_does_not_end_the_line(tmp_path: Path) -> None:
    question = make_question("q1", "base", [WIKI_ONE])
    question["question"] = "One part\u2028and another?"
    write_files(tmp_path, [question])
    # json.dumps escapes the character by default, and the release may not.
    for file_name, line in [
        ("chosen.jsonl", question),
        ("release.jsonl", without_project(question)),
    ]:
        (tmp_path / file_name).write_text(
            json.dumps(line, ensure_ascii=False), encoding="utf-8"
        )

    assert run_command(tmp_path) == 0


def test_one_id_two_times_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    questions = questions_in_order()
    write_files(tmp_path, questions)
    write_json_lines(tmp_path / "chosen.jsonl", [*questions, questions[0]])

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert 'chosen.jsonl: line 5: the question_id "q1" is there two times' in message


@pytest.mark.parametrize(("smallest", "largest"), [(5, 10), (1, 3)])
def test_too_few_and_too_many_questions_stop(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], smallest: int, largest: int
) -> None:
    write_files(tmp_path, questions_in_order())

    assert run_command(tmp_path, smallest=smallest, largest=largest) == 1

    message = message_of_stop(capsys)
    assert f"holds 4 questions, but it should hold {smallest} to {largest}" in message


@pytest.mark.parametrize(("smallest", "largest"), [(4, 10), (1, 4)])
def test_number_of_questions_at_a_limit_passes(
    tmp_path: Path, smallest: int, largest: int
) -> None:
    write_files(tmp_path, questions_in_order())

    assert run_command(tmp_path, smallest=smallest, largest=largest) == 0


def test_set_that_the_list_does_not_have_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_files(tmp_path, [make_question("q1", "smaller", [WIKI_ONE])])

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert 'q1: there is no set "smaller"' in message
    assert "base, larger, all" in message


def test_line_break_in_a_value_leaves_the_message_on_one_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_files(tmp_path, [make_question("q1", "ba\nse", [WIKI_ONE])])

    assert run_command(tmp_path) == 1

    # message_of_stop checks that there is one line only.
    assert r'q1: there is no set "ba\nse"' in message_of_stop(capsys)


def test_list_with_a_fault_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_files(tmp_path, questions_in_order())
    (tmp_path / "datapackage.json").write_text('{"resources": []}')

    assert run_command(tmp_path) == 1

    assert "datapackage.json: sets: Field required" in message_of_stop(capsys)


@pytest.mark.parametrize(
    ("field", "other_value"),
    [
        ("question_type", "hard"),
        ("source_types", []),
        ("question", "What does q1 ask? "),
        ("expected_doc_ids", [WIKI_TWO]),
        ("gold_answer", "Another answer."),
        ("answer_facts", []),
    ],
)
def test_line_that_differs_from_the_release_stops(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    field: str,
    other_value: object,
) -> None:
    questions = questions_in_order()
    write_files(tmp_path, questions)
    questions[0][field] = other_value
    write_json_lines(tmp_path / "chosen.jsonl", questions)

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert f"chosen.jsonl: q1: {field} is not the same as in the release" in message


def text_with_second_value(question: dict[str, Any], field: str, value: object) -> str:
    """Write a line with one more value of a field, in front of the real one."""
    return "{" + f'"{field}": {json.dumps(value)}, ' + json.dumps(question)[1:]


OTHER_PROJECT = {"set": "larger", "answer_checked_on": "2026-12-24"}
QUESTION = make_question("q1", "base", [WIKI_ONE])


# In each case a JSON reader finds the same values as in the right line.
@pytest.mark.parametrize(
    "text",
    [
        text_with_second_value(QUESTION, "question", "another text"),
        text_with_second_value(QUESTION, "project", OTHER_PROJECT),
        json.dumps(QUESTION, separators=(",", ":")),
        json.dumps(QUESTION) + " ",
        json.dumps(QUESTION) + "\r",
        json.dumps(dict(reversed(QUESTION.items()))),
    ],
    ids=[
        "second question",
        "second project",
        "no spaces",
        "space at the end",
        "other line break",
        "other order",
    ],
)
def test_line_that_is_not_the_text_of_the_release_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], text: str
) -> None:
    assert json.loads(text) == QUESTION
    write_files(tmp_path, [QUESTION])
    (tmp_path / "chosen.jsonl").write_text(text + "\n", newline="")

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert "chosen.jsonl: q1: the line is not written as the line" in message


def test_id_that_the_release_does_not_have_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    questions = questions_in_order()
    write_files(tmp_path, questions)
    questions[0]["question_id"] = "q9"
    write_json_lines(tmp_path / "chosen.jsonl", questions)

    assert run_command(tmp_path) == 1

    assert "q9: the release has no question with this id" in message_of_stop(capsys)


def test_fault_of_the_file_is_reported_before_a_fault_of_the_documents(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    questions = questions_in_order()
    write_files(tmp_path, questions)
    questions[0]["gold_answer"] = "Another answer."
    write_json_lines(tmp_path / "chosen.jsonl", questions)
    (tmp_path / "sets" / "base").rename(tmp_path / "elsewhere")

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert "q1: gold_answer is not the same as in the release" in message


def test_missing_release_names_the_download_command(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_files(tmp_path, questions_in_order())
    (tmp_path / "release.jsonl").unlink()

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert "release.jsonl: the file is not there" in message
    assert "scripts/fetch_test_documents.py" in message


def test_question_with_no_document_and_a_date_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    question = make_question("q1", "base", [], checked_on="2026-12-24")
    write_files(tmp_path, [question])

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert "q1: answer_checked_on is a date" in message
    assert "names no document" in message


# The one question is for "all", which includes "larger", which includes "base".
@pytest.mark.parametrize("missing_set", ["all", "larger", "base"])
def test_missing_folder_of_a_set_names_the_command_that_makes_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], missing_set: str
) -> None:
    write_files(tmp_path, [make_question("q1", "all", [MAIL])])
    (tmp_path / "sets" / missing_set).rename(tmp_path / "elsewhere")

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert f'the folder of the set "{missing_set}" is not there' in message
    assert f"scripts/lay_out_test_documents.py {missing_set} " in message


def test_folder_of_a_set_that_no_question_needs_can_be_missing(tmp_path: Path) -> None:
    write_files(tmp_path, questions_in_order())
    (tmp_path / "sets" / "all").rename(tmp_path / "elsewhere")

    assert run_command(tmp_path) == 0


def test_needed_document_that_is_not_in_the_set_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_files(tmp_path, [make_question("q1", "base", [WIKI_ONE, TICKET])])

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert f'q1: no file of the set "base" carries the id {TICKET}' in message


@pytest.mark.parametrize(
    ("set_name", "document_ids", "smaller_set"),
    [
        ("larger", [WIKI_ONE, WIKI_TWO], "base"),
        ("all", [WIKI_ONE, TICKET], "larger"),
    ],
)
def test_question_whose_documents_are_all_in_an_included_set_stops(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    set_name: str,
    document_ids: list[str],
    smaller_set: str,
) -> None:
    write_files(tmp_path, [make_question("q1", set_name, document_ids)])

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert f'q1: the set "{set_name}" is not the smallest one' in message
    assert f'"{smaller_set}"' in message


def test_set_that_is_included_through_another_can_be_the_smallest(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_files(tmp_path, [make_question("q1", "all", [WIKI_ONE])])
    # "all" names only "larger" itself. Without the document there, only a look
    # at "base" finds the fault.
    for document in (tmp_path / "sets" / "larger").rglob(f"{WIKI_ONE}*"):
        document.unlink()

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert 'q1: the set "all" is not the smallest one' in message
    assert '"base"' in message


def test_question_with_no_document_in_a_set_that_includes_another_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_files(tmp_path, [make_question("q1", "larger", [])])

    assert run_command(tmp_path) == 1

    message = message_of_stop(capsys)
    assert "q1: the question names no document" in message
    assert '"larger"' in message


def test_id_that_two_files_carry_is_printed_and_passes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_files(tmp_path, questions_in_order())
    add_document(tmp_path, "larger", TICKET, "another-title")

    assert run_command(tmp_path) == 0

    assert capsys.readouterr().out.splitlines()[-2:] == [
        f"q2: 2 files of the set larger carry the id {TICKET}",
        f"q4: 2 files of the set larger carry the id {TICKET}",
    ]


def test_date_of_a_question_with_documents_is_counted(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    questions = questions_in_order()
    questions[0]["project"]["answer_checked_on"] = "2026-12-24"
    write_files(tmp_path, questions)

    assert run_command(tmp_path) == 0

    assert "Expected answers: 1 checked of 3 that can be" in capsys.readouterr().out


def test_questions_of_the_repository() -> None:
    documents_folder = REPOSITORY_ROOT / "test_documents"
    sets = read_sets(read_list(documents_folder / "datapackage.json"))

    # This checks the fields, their types, and that no id is there two times.
    lines = read_lines(documents_folder / "chosen_questions.jsonl", ChosenQuestion)
    questions = [question for question, _ in lines]

    check_number_of_questions(
        questions, SMALLEST_NUMBER_OF_QUESTIONS, LARGEST_NUMBER_OF_QUESTIONS
    )
    # This checks the sets too, and that a question with no document has no date.
    check_project_fields(questions, sets)
    ids = [question.question_id for question in questions]
    assert len(set(ids)) == len(questions)
    assert ids == sorted(ids)
    for question in questions:
        assert question.project.set in sets
