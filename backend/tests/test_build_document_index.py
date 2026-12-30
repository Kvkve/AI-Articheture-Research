from pathlib import Path

import pytest
from documents_for_tests import write_documents

from app import build_document_index
from app.document_index import search_index


def test_the_command_builds_an_index_that_can_be_searched(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    documents_folder = write_documents(
        tmp_path / "documents",
        {"wiki/d1__a.txt": "One\nA bridge", "wiki/d2__b.txt": "Two\nA river"},
    )
    index_file = tmp_path / "index.db"

    exit_code = build_document_index.main([str(documents_folder), str(index_file)])

    assert exit_code == 0
    output = capsys.readouterr()
    assert "2 documents" in output.out
    assert str(index_file) in output.out
    assert output.err == ""
    [result] = search_index(
        index_file, "bridge", most_results=10, excerpt_words=64, most_words=32
    )
    assert result.id == "d1"


def test_the_command_says_in_one_line_why_it_stopped(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    documents_folder = write_documents(
        tmp_path / "documents",
        {"wiki/d1__a.txt": "One\ntext", "tickets/d1__b.txt": "Two\ntext"},
    )
    index_file = tmp_path / "index.db"

    exit_code = build_document_index.main([str(documents_folder), str(index_file)])

    assert exit_code == 1
    output = capsys.readouterr()
    assert output.out == ""
    [line] = output.err.splitlines()
    assert "d1__a.txt" in line
    assert "d1__b.txt" in line
    assert not index_file.exists()


def test_an_error_of_the_file_system_is_one_line_too(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    documents_folder = write_documents(
        tmp_path / "documents", {"wiki/d1__a.txt": "One\ntext"}
    )
    # The folder of the index cannot be made, because a file has its name.
    (tmp_path / "taken").write_text("A file")
    index_file = tmp_path / "taken" / "index.db"

    exit_code = build_document_index.main([str(documents_folder), str(index_file)])

    assert exit_code == 1
    output = capsys.readouterr()
    assert output.out == ""
    assert len(output.err.splitlines()) == 1
