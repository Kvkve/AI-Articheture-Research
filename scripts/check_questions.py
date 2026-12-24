"""Check the file of the chosen test questions, and print what it holds.

The file is test_documents/chosen_questions.jsonl. Each line is a line of the
file questions.jsonl of the release of the dataset, with one more property,
"project", for the project's own fields. The command compares the file with the
release and with the folders of the sets of documents. These must be there
already: scripts/fetch_test_documents.py downloads the release, and
scripts/lay_out_test_documents.py makes the folder of a set.

It reads the names of the documents only, and it changes nothing.

pydantic is in the environment of the backend, so run this from the repository
root:

    uv run --project backend python scripts/check_questions.py
"""

import argparse
import json
import sys
from collections import Counter
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator, ConfigDict, ValidationError

from fetch_test_documents import read_list
from lay_out_test_documents import (
    DOWNLOAD_ADVICE,
    describe_first_fault,
    names_of_included_sets,
    read_sets,
)

SMALLEST_NUMBER_OF_QUESTIONS = 30
LARGEST_NUMBER_OF_QUESTIONS = 50

# In the name of a file, this stands between the id of the document and its title.
END_OF_DOCUMENT_ID = "__"


# The three classes give the shape of a line. "strict" stops pydantic from
# turning one type into another. "forbid" refuses a property that is not named
# here, so a wrong spelling is found also when the release is not there.


class ReleaseLine(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    question_id: str
    question_type: str
    source_types: list[str]
    question: str
    expected_doc_ids: list[str]
    gold_answer: str
    answer_facts: list[str]


def read_iso_date(value: object) -> object:
    """Turn a text in the format YYYY-MM-DD into a date, and refuse any other text.

    pydantic itself also takes a text of digits, such as "1766534400", as a date:
    it counts the seconds since 1970.
    """
    # null does not come here, and pydantic refuses every other type afterwards.
    if not isinstance(value, str):
        return value
    day: date | None
    try:
        day = date.fromisoformat(value)
    except ValueError:
        day = None
    # fromisoformat takes other forms too, such as "20261224".
    if day is None or day.isoformat() != value:
        raise ValueError("the date is not in the format YYYY-MM-DD")
    # In strict mode pydantic would refuse the text itself at this point.
    return day


class ProjectFields(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    set: str
    answer_checked_on: Annotated[date, BeforeValidator(read_iso_date)] | None


class ChosenQuestion(ReleaseLine):
    project: ProjectFields


def read_lines[Line: ReleaseLine](
    file_path: Path, shape: type[Line]
) -> list[tuple[Line, str]]:
    """Read a file with one JSON object on each line.

    Return each line as an object of the given class, together with its text.
    """
    lines: list[tuple[Line, str]] = []
    ids: set[str] = set()
    # Only "\n" ends a line. str.splitlines would also cut at other characters,
    # which can stand inside a JSON text, and without "newline" Python would
    # turn "\r\n" into "\n", so the text would not be that of the file.
    with file_path.open(encoding="utf-8", newline="\n") as file:
        for number, text_with_end in enumerate(file, start=1):
            text = text_with_end.removesuffix("\n")
            try:
                line = shape.model_validate_json(text)
            except ValidationError as error:
                raise ValueError(
                    f"line {number}: {describe_first_fault(error)}"
                ) from error
            if line.question_id in ids:
                raise ValueError(
                    f'line {number}: the question_id "{line.question_id}" '
                    f"is there two times"
                )
            ids.add(line.question_id)
            lines.append((line, text))
    return lines


def check_number_of_questions(
    questions: list[ChosenQuestion], smallest: int, largest: int
) -> None:
    if not smallest <= len(questions) <= largest:
        raise ValueError(
            f"the file holds {len(questions)} questions, "
            f"but it should hold {smallest} to {largest}"
        )


def check_project_fields(
    questions: list[ChosenQuestion], sets: dict[str, dict[str, Any]]
) -> None:
    """Check what can be said about the project's own fields without the documents."""
    for question in questions:
        set_name = question.project.set
        if set_name not in sets:
            raise ValueError(
                f'{question.question_id}: there is no set "{set_name}". '
                f"The sets are: {', '.join(sets)}"
            )
        if question.expected_doc_ids:
            continue
        if question.project.answer_checked_on is not None:
            raise ValueError(
                f"{question.question_id}: answer_checked_on is a date, but the "
                f"question names no document to check the answer against"
            )
        if sets[set_name]["includes"]:
            raise ValueError(
                f"{question.question_id}: the question names no document, so its "
                f'set must include no other set, but "{set_name}" does'
            )


def read_release(release_path: Path) -> dict[str, tuple[ReleaseLine, str]]:
    """Return each line of the release, and its text, by its question_id."""
    if not release_path.is_file():
        raise ValueError(f"the file is not there. {DOWNLOAD_ADVICE}")
    return {
        line.question_id: (line, text)
        for line, text in read_lines(release_path, ReleaseLine)
    }


def check_values_against_release(
    questions: list[ChosenQuestion], release: dict[str, tuple[ReleaseLine, str]]
) -> None:
    for question in questions:
        if question.question_id not in release:
            raise ValueError(
                f"{question.question_id}: the release has no question with this id"
            )
        released_line, _ = release[question.question_id]
        # The classes allow no other property, so these are all of a line.
        released_fields = released_line.model_dump()
        chosen_fields = question.model_dump(exclude={"project"})
        for field, released_value in released_fields.items():
            if chosen_fields[field] != released_value:
                raise ValueError(
                    f"{question.question_id}: {field} is not the same as in the release"
                )


def check_texts_against_release(
    chosen_lines: list[tuple[ChosenQuestion, str]],
    release: dict[str, tuple[ReleaseLine, str]],
) -> None:
    """Check that each line is the text of the release with "project" after it.

    The values alone do not show this: of a property that is there two times, a
    JSON reader keeps the last one only. The lines must have passed
    check_values_against_release.
    """
    for question, text in chosen_lines:
        _, released_text = release[question.question_id]
        project_text = json.dumps(question.project.model_dump(mode="json"))
        expected_text = (
            released_text.removesuffix("}") + f', "project": {project_text}' + "}"
        )
        if text != expected_text:
            raise ValueError(
                f"{question.question_id}: the line is not written as the line of "
                f'the release with the property "project" after it'
            )


def count_files_by_document_id(set_folder: Path) -> Counter[str]:
    """Return how many files of a set carry each id. An id with no file counts 0."""
    return Counter(
        path.name.partition(END_OF_DOCUMENT_ID)[0]
        for path in set_folder.rglob(f"*{END_OF_DOCUMENT_ID}*")
        if path.is_file()
    )


def count_files_of_sets(
    questions: list[ChosenQuestion], sets: dict[str, dict[str, Any]], sets_folder: Path
) -> dict[str, Counter[str]]:
    """Count the files of each set that a question names, and of each included set."""
    needed_sets: set[str] = set()
    for set_name in {question.project.set for question in questions}:
        needed_sets.add(set_name)
        needed_sets.update(names_of_included_sets(set_name, sets))

    file_counts: dict[str, Counter[str]] = {}
    # In the order of the list, so that the same fault always gives the same line.
    for set_name in sets:
        if set_name not in needed_sets:
            continue
        set_folder = sets_folder / set_name
        if not set_folder.is_dir():
            raise ValueError(
                f'the folder of the set "{set_name}" is not there. '
                f"Run scripts/lay_out_test_documents.py {set_name} to make it."
            )
        file_counts[set_name] = count_files_by_document_id(set_folder)
    return file_counts


def check_documents(
    questions: list[ChosenQuestion],
    sets: dict[str, dict[str, Any]],
    file_counts: dict[str, Counter[str]],
) -> None:
    """Check that the set of each question holds its documents and is the smallest."""
    for question in questions:
        # Without a document there is nothing to look for here, and
        # check_project_fields has checked the set.
        if not question.expected_doc_ids:
            continue
        set_name = question.project.set
        for document_id in question.expected_doc_ids:
            if file_counts[set_name][document_id] == 0:
                raise ValueError(
                    f'{question.question_id}: no file of the set "{set_name}" '
                    f"carries the id {document_id}"
                )
        for included in names_of_included_sets(set_name, sets):
            if all(file_counts[included][id_] for id_ in question.expected_doc_ids):
                raise ValueError(
                    f'{question.question_id}: the set "{set_name}" is not the '
                    f'smallest one, because the set "{included}", which it '
                    f"includes, holds every document of the question"
                )


def describe_numbers_by_set(
    questions: list[ChosenQuestion], sets: dict[str, dict[str, Any]]
) -> str:
    numbers = Counter(question.project.set for question in questions)
    by_set = ", ".join(f"{set_name} {numbers[set_name]}" for set_name in sets)
    return f"{len(questions)} ({by_set})"


def make_report(
    questions: list[ChosenQuestion],
    sets: dict[str, dict[str, Any]],
    file_counts: dict[str, Counter[str]],
) -> list[str]:
    report = [f"Questions: {describe_numbers_by_set(questions, sets)}"]

    # A dict keeps each category once, in the order of the file.
    for category in dict.fromkeys(question.question_type for question in questions):
        of_category = [
            question for question in questions if question.question_type == category
        ]
        report.append(
            f"Category {category}: {describe_numbers_by_set(of_category, sets)}"
        )

    # One id that a question lists two times is still one document.
    id_counts = [len(set(question.expected_doc_ids)) for question in questions]
    need_one = sum(count == 1 for count in id_counts)
    need_more = sum(count > 1 for count in id_counts)
    name_none = sum(count == 0 for count in id_counts)
    report.append(
        f"Documents: {need_one} questions need one, {need_more} need more, "
        f"{name_none} name none"
    )

    checked = sum(
        question.project.answer_checked_on is not None for question in questions
    )
    report.append(
        f"Expected answers: {checked} checked of {need_one + need_more} that can be "
        f"checked; {name_none} cannot be checked, because the question names no "
        f"document"
    )

    for question in questions:
        set_name = question.project.set
        for document_id in dict.fromkeys(question.expected_doc_ids):
            file_count = file_counts[set_name][document_id]
            if file_count > 1:
                report.append(
                    f"{question.question_id}: {file_count} files of the set "
                    f"{set_name} carry the id {document_id}"
                )
    return report


def on_one_line(message: str) -> str:
    """Show line breaks and other characters that cannot be printed as escapes.

    A message can hold a value of the file, which is outside data.
    """
    return "".join(
        character if character.isprintable() else repr(character)[1:-1]
        for character in message
    )


def main(arguments: Sequence[str] | None = None) -> int:
    documents_folder = Path(__file__).resolve().parent.parent / "test_documents"
    parser = argparse.ArgumentParser(
        description="Check the file of the chosen test questions."
    )
    parser.add_argument(
        "--questions",
        type=Path,
        default=documents_folder / "chosen_questions.jsonl",
        help="the file of the chosen questions (default: %(default)s)",
    )
    parser.add_argument(
        "--release",
        type=Path,
        default=documents_folder / "downloaded" / "questions.jsonl",
        help="the file of all questions of the release (default: %(default)s)",
    )
    parser.add_argument(
        "--list",
        type=Path,
        default=documents_folder / "datapackage.json",
        help="the list of the files and of the sets (default: %(default)s)",
    )
    parser.add_argument(
        "--sets",
        type=Path,
        default=documents_folder / "sets",
        help="the folder that holds one folder for each set (default: %(default)s)",
    )
    parser.add_argument(
        "--smallest",
        type=int,
        default=SMALLEST_NUMBER_OF_QUESTIONS,
        help="the smallest number of questions (default: %(default)s)",
    )
    parser.add_argument(
        "--largest",
        type=int,
        default=LARGEST_NUMBER_OF_QUESTIONS,
        help="the largest number of questions (default: %(default)s)",
    )
    options = parser.parse_args(arguments)

    # Where the command is, for the message when it stops.
    place = str(options.list)
    try:
        sets = read_sets(read_list(options.list))

        # Everything that the file shows by itself comes first, then the release,
        # then the documents.
        place = str(options.questions)
        chosen_lines = read_lines(options.questions, ChosenQuestion)
        questions = [question for question, _ in chosen_lines]
        check_number_of_questions(questions, options.smallest, options.largest)
        check_project_fields(questions, sets)

        place = str(options.release)
        release = read_release(options.release)
        place = str(options.questions)
        check_values_against_release(questions, release)
        check_texts_against_release(chosen_lines, release)

        place = str(options.sets)
        file_counts = count_files_of_sets(questions, sets, options.sets)
        place = str(options.questions)
        check_documents(questions, sets, file_counts)
    # A fault of a file is a ValueError, and a fault of the file system is an
    # OSError. Any other error is not expected here, so it ends the command with
    # Python's own error text.
    except (ValueError, OSError) as error:
        print(on_one_line(f"Stopped at {place}: {error}"), file=sys.stderr)
        return 1

    for line in make_report(questions, sets, file_counts):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
