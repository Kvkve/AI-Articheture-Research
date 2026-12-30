import os
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from documents_for_tests import write_documents
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app import document_index
from app.config import Settings
from app.database import connect, create_tables
from app.document_index import INDEX_VERSION, DocumentIndexError, build_index
from app.main import app


@pytest.fixture
def index_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    # A good index, named in the settings.
    documents_folder = write_documents(
        tmp_path / "documents", {"wiki/d1__a.txt": "One\nA bridge"}
    )
    index_file = tmp_path / "index.db"
    build_index(documents_folder, index_file)
    monkeypatch.setenv("POC_DOCUMENT_INDEX_FILE", str(index_file))
    return index_file


@pytest.fixture
def no_fts5(monkeypatch: pytest.MonkeyPatch) -> None:
    # SQLite is asked for a module that it does not have. Its error is then
    # the one that it gives when FTS5 is missing: "no such module".
    monkeypatch.setattr(
        document_index,
        "CREATE_TRIAL_TABLE",
        "CREATE VIRTUAL TABLE trial USING fts5_that_is_not_there(words)",
    )


def message_of_the_failed_start() -> str:
    with pytest.raises(DocumentIndexError) as stopped, TestClient(app):
        pass
    return str(stopped.value)


def test_with_an_index_the_backend_starts(index_file: Path) -> None:
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200


def test_without_fts5_the_start_stops(index_file: Path, no_fts5: None) -> None:
    assert "FTS5" in message_of_the_failed_start()


def test_with_no_index_named_nobody_asks_for_fts5(no_fts5: None) -> None:
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200


def test_an_empty_name_means_no_index(
    monkeypatch: pytest.MonkeyPatch, no_fts5: None
) -> None:
    monkeypatch.setenv("POC_DOCUMENT_INDEX_FILE", " ")

    with TestClient(app) as client:
        assert client.get("/health").status_code == 200


def test_a_missing_file_stops_the_start(index_file: Path, database_file: Path) -> None:
    index_file.unlink()

    message = message_of_the_failed_start()

    assert "no file" in message
    assert str(index_file) in message
    assert "POC_DOCUMENT_INDEX_FILE" in message
    assert "python -m app.build_document_index" in message
    # The check comes first: the start has made no database yet. And looking
    # for the index has not made an empty file in its place.
    assert not database_file.exists()
    assert not index_file.exists()


def test_the_database_of_the_users_is_no_index(index_file: Path) -> None:
    index_file.unlink()
    connection = connect(index_file)
    create_tables(connection)
    connection.close()

    message = message_of_the_failed_start()

    assert "no index of documents" in message
    assert str(index_file) in message
    assert "POC_DOCUMENT_INDEX_FILE" in message
    assert "python -m app.build_document_index" in message


def test_an_empty_file_is_no_index(index_file: Path) -> None:
    index_file.write_text("")

    assert "no index of documents" in message_of_the_failed_start()


def test_the_message_for_a_file_that_is_no_database_has_the_reason(
    index_file: Path,
) -> None:
    index_file.write_text("No database, only some text. " * 40)

    message = message_of_the_failed_start()

    assert "SQLite cannot read it: file is not a database" in message
    assert str(index_file) in message
    assert "POC_DOCUMENT_INDEX_FILE" in message
    assert "python -m app.build_document_index" in message


@pytest.mark.skipif(os.geteuid() == 0, reason="The user root may read every file.")
def test_the_message_for_an_index_that_may_not_be_read_has_the_reason(
    index_file: Path,
) -> None:
    index_file.chmod(0)

    message = message_of_the_failed_start()

    assert "SQLite cannot read it: unable to open database file" in message
    assert "no index of documents" not in message


def test_an_index_of_another_version_stops_the_start(index_file: Path) -> None:
    with closing(sqlite3.connect(index_file)) as connection:
        connection.execute(f"PRAGMA user_version = {INDEX_VERSION + 1}")

    message = message_of_the_failed_start()

    assert "version" in message
    assert str(index_file) in message
    assert "python -m app.build_document_index" in message


def test_the_defaults_of_the_settings() -> None:
    settings = Settings()

    assert settings.document_index_file is None
    assert settings.most_search_results == 10
    assert settings.search_excerpt_words == 64
    assert settings.most_search_words == 32


@pytest.mark.parametrize(
    ("variable", "value"),
    [
        ("POC_MOST_SEARCH_RESULTS", "0"),
        ("POC_SEARCH_EXCERPT_WORDS", "0"),
        ("POC_SEARCH_EXCERPT_WORDS", "65"),
        ("POC_MOST_SEARCH_WORDS", "0"),
    ],
)
def test_a_number_outside_its_limits_is_refused(
    monkeypatch: pytest.MonkeyPatch, variable: str, value: str
) -> None:
    monkeypatch.setenv(variable, value)

    with pytest.raises(ValidationError):
        Settings()
