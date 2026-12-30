from pathlib import Path

from documents_for_tests import write_documents

from app import build_document_index


def build_index_of(folder: Path, contents: dict[str, str]) -> Path:
    """Build an index of a few documents with the command, and return its file.

    The contents are those of write_documents: a place such as
    "wiki/d1__a.txt", and the whole text of that file.
    """
    documents_folder = write_documents(folder / "documents", contents)
    index_file = folder / "index.db"
    exit_code = build_document_index.main([str(documents_folder), str(index_file)])
    assert exit_code == 0
    return index_file
