import os
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from documents_for_tests import write_documents

from app import document_index
from app.database import connect, create_tables
from app.document_index import (
    INDEX_VERSION,
    Document,
    DocumentIndexError,
    build_index,
    open_index,
)

TWO_DOCUMENTS = {
    "wiki/d1__first.txt": "The first title\nThe first text",
    "wiki/d2__second.txt": "The second title\nThe second text",
}


@pytest.fixture
def documents_folder(tmp_path: Path) -> Path:
    return tmp_path / "documents"


@pytest.fixture
def index_file(tmp_path: Path) -> Path:
    # Nothing else is in this folder, so a test sees what a build leaves over.
    folder = tmp_path / "place of the index"
    folder.mkdir()
    return folder / "index.db"


def documents_in(index_file: Path) -> list[Document]:
    with closing(open_index(index_file)) as connection:
        rows = connection.execute(
            "SELECT id, file_name, source_type, title, text "
            "FROM documents ORDER BY number"
        ).fetchall()
    return [Document(*row) for row in rows]


def ids_in(index_file: Path) -> list[str]:
    return [document.id for document in documents_in(index_file)]


def set_version(index_file: Path, version: int) -> None:
    with closing(sqlite3.connect(index_file)) as connection:
        connection.execute(f"PRAGMA user_version = {version}")


def test_the_index_holds_the_fields_of_each_document(
    documents_folder: Path, index_file: Path
) -> None:
    write_documents(
        documents_folder,
        {
            "wiki/d2__plan__v3.txt": "The plan\n\n  One line\\nand the next.\n\n",
            "tickets/d1__fault.txt": "  The fault  \nIt is slow.",
            "tickets/notes.md": "This is no *.txt file.",
        },
    )

    number_of_documents = build_index(documents_folder, index_file)

    assert number_of_documents == 2
    assert documents_in(index_file) == [
        Document("d1", "d1__fault.txt", "tickets", "The fault", "It is slow."),
        Document(
            "d2", "d2__plan__v3.txt", "wiki", "The plan", "One line\nand the next."
        ),
    ]


def test_a_character_with_the_code_0_is_left_out(
    documents_folder: Path, index_file: Path
) -> None:
    write_documents(documents_folder, {"wiki/d1__a.txt": "A ti\0tle\nA te\0xt"})

    build_index(documents_folder, index_file)

    [document] = documents_in(index_file)
    assert (document.title, document.text) == ("A title", "A text")


def test_a_byte_order_mark_is_no_part_of_the_title(
    documents_folder: Path, index_file: Path
) -> None:
    # Some programs write this mark in front of the text of a UTF-8 file.
    write_documents(documents_folder, {"wiki/d1__a.txt": "\ufeffA title\nA text"})

    build_index(documents_folder, index_file)

    [document] = documents_in(index_file)
    assert (document.title, document.text) == ("A title", "A text")


def test_the_title_and_the_text_follow_one_rule_for_a_line_break(
    documents_folder: Path, index_file: Path
) -> None:
    # The two characters \n stand in the first line of this file.
    write_documents(documents_folder, {"wiki/d1__a.txt": "A title\\nA line\nA text"})

    build_index(documents_folder, index_file)

    [document] = documents_in(index_file)
    assert (document.title, document.text) == ("A title", "A line\nA text")


def test_a_document_may_have_a_title_only(
    documents_folder: Path, index_file: Path
) -> None:
    write_documents(documents_folder, {"wiki/d1__a.txt": "Only a title"})

    build_index(documents_folder, index_file)

    [document] = documents_in(index_file)
    assert (document.title, document.text) == ("Only a title", "")


def test_a_second_build_makes_the_index_anew(
    documents_folder: Path, index_file: Path, tmp_path: Path
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    build_index(documents_folder, index_file)
    other_folder = write_documents(
        tmp_path / "other documents", {"wiki/d3__third.txt": "The third title\nText"}
    )

    build_index(other_folder, index_file)

    assert ids_in(index_file) == ["d3"]
    assert list(index_file.parent.iterdir()) == [index_file]


def test_an_index_of_another_version_can_be_built_again(
    documents_folder: Path, index_file: Path
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    build_index(documents_folder, index_file)
    set_version(index_file, INDEX_VERSION + 1)

    build_index(documents_folder, index_file)

    with closing(open_index(index_file)) as connection:
        [version] = connection.execute("PRAGMA user_version").fetchone()
    assert version == INDEX_VERSION


def test_the_folder_of_the_index_is_made_when_it_is_missing(
    documents_folder: Path, tmp_path: Path
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    index_file = tmp_path / "new" / "folder" / "index.db"

    build_index(documents_folder, index_file)

    assert ids_in(index_file) == ["d1", "d2"]


def test_a_place_with_odd_characters_and_a_relative_place_work(
    documents_folder: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # In the address of a file, "?" begins the options, "#" ends the path and
    # "%" begins a code.
    write_documents(documents_folder, TWO_DOCUMENTS)
    monkeypatch.chdir(tmp_path)
    index_file = Path("odd ?mode=rw #1 %41.db")

    build_index(Path("documents"), index_file)

    assert (tmp_path / index_file).is_file()
    assert ids_in(index_file) == ["d1", "d2"]


@pytest.mark.parametrize(
    ("contents", "named_in_the_message"),
    [
        pytest.param(
            {"wiki/d1__a.txt": "A\ntext", "tickets/d1__b.txt": "B\ntext"},
            ["wiki/d1__a.txt", "tickets/d1__b.txt"],
            id="one id on two files",
        ),
        pytest.param(
            {"wiki/plain_name.txt": "A\ntext"},
            ["wiki/plain_name.txt"],
            id="no __ in the name",
        ),
        pytest.param(
            {"wiki/__a.txt": "A\ntext"}, ["wiki/__a.txt"], id="no id in the name"
        ),
        pytest.param(
            {"wiki/d1__a.txt": "\nA text"}, ["wiki/d1__a.txt"], id="empty first line"
        ),
        pytest.param(
            {"wiki/d1__a.txt": " \t\0\nA text"},
            ["wiki/d1__a.txt"],
            id="first line of white space",
        ),
        pytest.param({"wiki/d1__a.txt": ""}, ["wiki/d1__a.txt"], id="empty file"),
        pytest.param({"d1__a.txt": "A\ntext"}, ["d1__a.txt"], id="no kind of source"),
        pytest.param({"wiki/notes.md": "A\ntext"}, [""], id="no document"),
    ],
)
def test_a_build_stops_and_names_the_file_or_the_folder(
    documents_folder: Path,
    index_file: Path,
    contents: dict[str, str],
    named_in_the_message: list[str],
) -> None:
    # A good document stands next to the bad one, but not in the last case.
    if named_in_the_message != [""]:
        contents = {"wiki/d0__good.txt": "Good\ntext", **contents}
    write_documents(documents_folder, contents)

    with pytest.raises(DocumentIndexError) as stopped:
        build_index(documents_folder, index_file)

    for name in named_in_the_message:
        assert str(documents_folder / name) in str(stopped.value)
    assert "d0__good.txt" not in str(stopped.value)
    assert list(index_file.parent.iterdir()) == []


def test_a_build_stops_for_a_folder_that_is_missing(
    documents_folder: Path, index_file: Path
) -> None:
    with pytest.raises(DocumentIndexError, match="There is no folder") as stopped:
        build_index(documents_folder, index_file)

    assert str(documents_folder) in str(stopped.value)
    assert list(index_file.parent.iterdir()) == []


def test_a_build_stops_for_a_file_that_is_not_utf_8(
    documents_folder: Path, index_file: Path
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    bad_file = documents_folder / "wiki" / "d3__latin.txt"
    bad_file.write_bytes("Café\ntext".encode("latin-1"))

    with pytest.raises(DocumentIndexError, match="UTF-8") as stopped:
        build_index(documents_folder, index_file)

    assert str(bad_file) in str(stopped.value)


def test_a_build_that_stops_leaves_the_older_index_as_it_was(
    documents_folder: Path, index_file: Path
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    build_index(documents_folder, index_file)
    before = index_file.read_bytes()
    write_documents(documents_folder, {"tickets/d1__again.txt": "Again\ntext"})

    with pytest.raises(DocumentIndexError):
        build_index(documents_folder, index_file)

    assert index_file.read_bytes() == before
    assert list(index_file.parent.iterdir()) == [index_file]


def test_no_half_index_stands_under_the_name_of_the_index(
    documents_folder: Path, index_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Ctrl-C arrives when the new file is there and has not taken its place.
    write_documents(documents_folder, TWO_DOCUMENTS)
    really_write_index = document_index.write_index
    written: list[Path] = []

    def write_index_and_stop(new_file: Path, documents: list[Document]) -> None:
        really_write_index(new_file, documents)
        assert new_file.is_file()
        assert not index_file.exists()
        written.append(new_file)
        raise KeyboardInterrupt

    monkeypatch.setattr(document_index, "write_index", write_index_and_stop)

    with pytest.raises(KeyboardInterrupt):
        build_index(documents_folder, index_file)

    assert len(written) == 1
    assert list(index_file.parent.iterdir()) == []


def test_the_new_file_is_closed_before_it_takes_its_place(
    documents_folder: Path, index_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # SQLite does not define what happens when an open database file is moved.
    write_documents(documents_folder, TWO_DOCUMENTS)
    really_connect = sqlite3.connect
    really_replace = os.replace
    opened: list[sqlite3.Connection] = []
    moved: list[Path] = []

    def connect_and_keep(database: Path | str) -> sqlite3.Connection:
        connection = really_connect(database)
        opened.append(connection)
        return connection

    def replace_when_all_are_closed(new_file: Path, place: Path) -> None:
        assert opened
        for connection in opened:
            with pytest.raises(sqlite3.ProgrammingError, match="closed"):
                connection.execute("SELECT 1")
        really_replace(new_file, place)
        moved.append(place)

    monkeypatch.setattr(sqlite3, "connect", connect_and_keep)
    monkeypatch.setattr(os, "replace", replace_when_all_are_closed)

    build_index(documents_folder, index_file)

    assert moved == [index_file]


def test_an_error_of_sqlite_during_the_build_leaves_the_older_index(
    documents_folder: Path, index_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    build_index(documents_folder, index_file)
    before = index_file.read_bytes()
    # The rows of the documents are written, and then the words are not.
    monkeypatch.setattr(document_index, "FILL_WORDS", "INSERT INTO not_there VALUES(1)")

    with pytest.raises(sqlite3.OperationalError, match="not_there"):
        build_index(documents_folder, index_file)

    assert index_file.read_bytes() == before
    assert list(index_file.parent.iterdir()) == [index_file]


def test_a_build_leaves_the_database_of_the_users_alone(
    documents_folder: Path, database_file: Path
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    connection = connect(database_file)
    create_tables(connection)
    connection.close()
    before = database_file.read_bytes()

    with pytest.raises(DocumentIndexError) as stopped:
        build_index(documents_folder, database_file)

    assert str(database_file) in str(stopped.value)
    assert database_file.read_bytes() == before
    assert list(database_file.parent.iterdir()) == [database_file]


@pytest.mark.parametrize(
    ("content", "reason"),
    [
        ("", "no index of documents"),
        # The reason is in the words of SQLite.
        ("No database, only some text. " * 40, "file is not a database"),
    ],
)
def test_a_build_leaves_a_file_that_is_no_database_alone(
    documents_folder: Path, index_file: Path, content: str, reason: str
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    index_file.write_text(content)

    with pytest.raises(DocumentIndexError, match=reason) as stopped:
        build_index(documents_folder, index_file)

    assert str(index_file) in str(stopped.value)
    assert index_file.read_text() == content


@pytest.mark.parametrize("ending", ["-journal", "-wal"])
def test_a_build_stops_for_an_old_journal_next_to_the_index(
    documents_folder: Path, index_file: Path, ending: str
) -> None:
    # SQLite would take this file for a journal of the new index, and write
    # what it holds into it.
    write_documents(documents_folder, TWO_DOCUMENTS)
    old_journal = index_file.with_name(index_file.name + ending)
    old_journal.write_text("What a crashed program left")

    with pytest.raises(DocumentIndexError) as stopped:
        build_index(documents_folder, index_file)

    assert str(old_journal) in str(stopped.value)
    assert old_journal.read_text() == "What a crashed program left"
    assert list(index_file.parent.iterdir()) == [old_journal]


@pytest.mark.parametrize("target_is_there", [True, False])
def test_a_build_stops_for_a_link(
    documents_folder: Path, index_file: Path, target_is_there: bool
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    target = index_file.with_name("target.db")
    if target_is_there:
        build_index(documents_folder, target)
    index_file.symlink_to(target)

    with pytest.raises(DocumentIndexError, match="is a link") as stopped:
        build_index(documents_folder, index_file)

    assert str(index_file) in str(stopped.value)
    assert index_file.is_symlink()
    assert target.exists() == target_is_there


def test_a_build_leaves_a_folder_under_the_name_alone(
    documents_folder: Path, index_file: Path
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    index_file.mkdir()

    with pytest.raises(DocumentIndexError):
        build_index(documents_folder, index_file)

    assert index_file.is_dir()


def test_a_build_stops_for_a_place_with_no_name(
    documents_folder: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The current folder, as a person can type it in the place of a file.
    write_documents(documents_folder, TWO_DOCUMENTS)
    monkeypatch.chdir(tmp_path)

    with pytest.raises(DocumentIndexError):
        build_index(documents_folder, Path("."))


def test_a_build_needs_fts5(
    documents_folder: Path, index_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_documents(documents_folder, TWO_DOCUMENTS)
    monkeypatch.setattr(
        document_index,
        "CREATE_TRIAL_TABLE",
        "CREATE VIRTUAL TABLE trial USING fts5_that_is_not_there(words)",
    )

    with pytest.raises(DocumentIndexError, match="FTS5"):
        build_index(documents_folder, index_file)

    assert list(index_file.parent.iterdir()) == []
