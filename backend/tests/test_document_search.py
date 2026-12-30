import sqlite3
from pathlib import Path

import pytest
from documents_for_tests import write_documents

from app import document_index
from app.document_index import (
    SearchResult,
    build_index,
    match_expression,
    search_index,
)

# The words of the operators of FTS5 stand in one document each, so that a
# test sees that they are searched as words.
DOCUMENTS = {
    "wiki/both__a.txt": "Notes one\nThe cache has a timeout here",
    "wiki/cache__a.txt": "Notes two\nThe cache is full of rows",
    "tickets/timeout__a.txt": "Notes three\nA timeout stopped the job today",
    "tickets/ticket__a.txt": "Notes four\nSee ENG-1234 for the reason why",
    "tickets/reversed__a.txt": "Notes five\nRow 1234 of ENG was read",
    "wiki/near__a.txt": "Notes six\nThe office is near the old bridge",
    "wiki/title__a.txt": "Pelican\nNothing to see in this place",
}


@pytest.fixture
def index_file(tmp_path: Path) -> Path:
    documents_folder = write_documents(tmp_path / "documents", DOCUMENTS)
    index_file = tmp_path / "index.db"
    build_index(documents_folder, index_file)
    return index_file


def search(
    index_file: Path,
    query: str,
    most_results: int = 10,
    excerpt_words: int = 64,
    most_words: int = 32,
) -> list[SearchResult]:
    return search_index(
        index_file,
        query,
        most_results=most_results,
        excerpt_words=excerpt_words,
        most_words=most_words,
    )


def found_ids(index_file: Path, query: str) -> set[str]:
    return {result.id for result in search(index_file, query)}


def test_a_result_has_its_four_fields(index_file: Path) -> None:
    assert search(index_file, "bridge") == [
        SearchResult(
            id="near",
            title="Notes six",
            source_type="wiki",
            excerpt="The office is near the old bridge",
        )
    ]


def test_a_document_is_found_by_any_word_of_the_query(index_file: Path) -> None:
    query = "Which cache or timeout is it, and who is Zebedee"

    assert {"both", "cache", "timeout"} <= found_ids(index_file, query)


def test_a_document_is_found_by_its_title(index_file: Path) -> None:
    assert found_ids(index_file, "pelican") == {"title"}


def test_two_words_of_the_query_come_before_one(tmp_path: Path) -> None:
    # Both documents have the same length. The one that must come first is
    # the second in the index.
    contents = {
        "wiki/d1__one.txt": "Title\nmaple stone river cloud",
        "wiki/d2__two.txt": "Title\nmaple stone river lantern",
    }
    # Ten more documents, so that both words are rare, as BM25 needs it.
    for number in range(10):
        contents[f"wiki/more{number}__a.txt"] = "Title\nsome other plain words"
    documents_folder = write_documents(tmp_path / "documents", contents)
    index_file = tmp_path / "index.db"
    build_index(documents_folder, index_file)

    results = search(index_file, "lantern maple")

    assert [result.id for result in results] == ["d2", "d1"]


def test_no_more_results_come_than_were_asked_for(index_file: Path) -> None:
    assert len(search(index_file, "notes")) == 6
    assert len(search(index_file, "notes", most_results=2)) == 2


def test_the_excerpt_is_a_short_piece_around_the_word(tmp_path: Path) -> None:
    text = "before " * 200 + "lighthouse " + "after " * 200
    documents_folder = write_documents(
        tmp_path / "documents", {"wiki/d1__a.txt": f"Title\n{text}"}
    )
    index_file = tmp_path / "index.db"
    build_index(documents_folder, index_file)

    [result] = search(index_file, "lighthouse", excerpt_words=8)

    # The dots say that the text goes on. They are no words of the text.
    words = result.excerpt.replace("...", "").split()
    assert "lighthouse" in words
    assert set(words) <= {"before", "lighthouse", "after"}
    assert len(words) == 8


@pytest.mark.parametrize(
    ("query", "expected_ids"),
    [
        pytest.param('what "bridge', {"near"}, id="a double quote"),
        pytest.param('"bridge"', {"near"}, id="two double quotes"),
        pytest.param("bridge - pelican", {"near", "title"}, id="a dash on its own"),
        pytest.param("-bridge", {"near"}, id="a dash in front of a word"),
        pytest.param("title: bridge", {"near"}, id="a colon"),
        pytest.param("title:pelican", set(), id="a colon inside a piece"),
        pytest.param("brid*", set(), id="a star is no search for a beginning"),
        pytest.param("bridge*", {"near"}, id="a star behind a word"),
        pytest.param("(bridge", {"near"}, id="an open bracket"),
        pytest.param("{title text}: bridge", {"near"}, id="curly brackets"),
        pytest.param("^bridge", {"near"}, id="a caret"),
        pytest.param("bridge AND pelican", {"near", "title"}, id="AND"),
        pytest.param("bridge OR pelican", {"near", "title"}, id="OR"),
        pytest.param("bridge NOT office", {"near"}, id="NOT"),
        pytest.param("NEAR", {"near"}, id="NEAR as a word"),
        pytest.param("NEAR(bridge pelican)", {"title"}, id="NEAR with a bracket"),
        pytest.param("AND OR NOT", set(), id="only operators"),
        pytest.param("brid\0ge", {"near"}, id="the code 0"),
        pytest.param("\0", set(), id="only the code 0"),
        pytest.param("\ud800 bridge", {"near"}, id="a lone surrogate"),
        pytest.param("\ud800", set(), id="only a lone surrogate"),
        pytest.param("brid\ud800ge", {"near"}, id="a lone surrogate in a word"),
        pytest.param("--- !!! ???", set(), id="only punctuation"),
        pytest.param("", set(), id="nothing"),
        pytest.param(" \n\t ", set(), id="only white space"),
        pytest.param("ENG-1234", {"ticket"}, id="two words next to each other"),
        pytest.param(
            "bridge'); DROP TABLE documents; --", {"near"}, id="SQL in the query"
        ),
    ],
)
def test_a_query_is_searched_as_words_only(
    index_file: Path, query: str, expected_ids: set[str]
) -> None:
    assert found_ids(index_file, query) == expected_ids


def test_sqlite_is_not_asked_when_no_piece_is_left(tmp_path: Path) -> None:
    # Opening this file would fail.
    no_file = tmp_path / "not there.db"

    assert search(no_file, "--- !!!") == []


def test_the_pieces_are_quoted_and_joined_with_or() -> None:
    assert match_expression('the "old" ENG-1234', 32) == (
        '"the" OR """old""" OR "ENG-1234"'
    )


def test_a_piece_that_comes_again_is_left_out() -> None:
    assert match_expression("Cache cache CACHE full", 32) == '"Cache" OR "full"'


def test_two_words_that_only_look_alike_both_stay() -> None:
    # With casefold() in the place of lower(), the two would be equal.
    assert match_expression("straße strasse", 32) == '"straße" OR "strasse"'


def test_only_the_first_pieces_are_kept() -> None:
    # A piece that is left out does not count.
    query = "one - ONE two three four"

    assert match_expression(query, 3) == '"one" OR "two" OR "three"'


def test_the_search_keeps_to_the_most_words(index_file: Path) -> None:
    [result] = search(index_file, "bridge pelican", most_words=1)

    assert result.id == "near"


def test_a_write_through_the_connection_of_the_search_fails(
    index_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    really_open_index = document_index.open_index
    refused: list[str] = []

    def open_index_and_try_to_write(file: Path) -> sqlite3.Connection:
        connection = really_open_index(file)
        for statement in (
            "DELETE FROM documents",
            "DROP TABLE documents",
            "INSERT INTO document_words(document_words) VALUES ('optimize')",
        ):
            with pytest.raises(sqlite3.OperationalError, match="readonly"):
                connection.execute(statement)
            refused.append(statement)
        return connection

    monkeypatch.setattr(document_index, "open_index", open_index_and_try_to_write)

    assert found_ids(index_file, "bridge") == {"near"}
    assert len(refused) == 3


def test_each_search_closes_its_connection(
    index_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A new index takes the place of the old file, and SQLite advises against
    # that while a connection to the file is open.
    really_open_index = document_index.open_index
    opened: list[sqlite3.Connection] = []

    def open_index_and_keep_it(file: Path) -> sqlite3.Connection:
        connection = really_open_index(file)
        opened.append(connection)
        return connection

    monkeypatch.setattr(document_index, "open_index", open_index_and_keep_it)
    search(index_file, "bridge")

    [connection] = opened
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        connection.execute("SELECT 1")
