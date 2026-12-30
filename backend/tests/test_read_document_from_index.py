# Tests of the two functions of backend/app/document_index.py that read one
# document and count the documents.
from pathlib import Path

import pytest
from index_for_tests import build_index_of

from app.document_index import Document, count_documents, read_document


@pytest.fixture
def index_file(tmp_path: Path) -> Path:
    return build_index_of(
        tmp_path,
        {
            "wiki/d1__a.txt": "The bridge\nIt is old.\nIt is long.",
            "tickets/d2__b.txt": "The river",
        },
    )


def test_a_document_is_read_by_its_id(index_file: Path) -> None:
    assert read_document(index_file, "d1") == Document(
        id="d1",
        file_name="d1__a.txt",
        source_type="wiki",
        title="The bridge",
        text="It is old.\nIt is long.",
    )


@pytest.mark.parametrize(
    "document_id",
    ["d3", "", "D1", "d1' OR '1'='1", "../d1", "d1\0", "\0", "d1\ud800", "\udfff"],
    ids=ascii,
)
def test_an_id_that_no_document_has_gives_nothing(
    index_file: Path, document_id: str
) -> None:
    assert read_document(index_file, document_id) is None


@pytest.mark.parametrize("document_id", ["d1\0", "d1\ud800"], ids=ascii)
def test_an_id_that_sqlite_must_not_get_does_not_reach_it(
    tmp_path: Path, document_id: str
) -> None:
    # Opening a file that is not there would raise an error.
    assert read_document(tmp_path / "missing.db", document_id) is None


def test_the_documents_are_counted(index_file: Path) -> None:
    assert count_documents(index_file) == 2
