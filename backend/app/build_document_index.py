"""Build the index of a folder of documents from the command line.

Run from the backend folder:

    uv run python -m app.build_document_index <folder of the set> <index file>

An older index under the same name is replaced. Any other file is left alone.
"""

import argparse
import sqlite3
import sys
from pathlib import Path

from app.document_index import DocumentIndexError, build_index


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the index of the documents.")
    parser.add_argument(
        "documents_folder",
        type=Path,
        help="the folder of the set; each folder in it is one kind of source",
    )
    parser.add_argument("index_file", type=Path, help="the index file to make")
    places = parser.parse_args(arguments)

    try:
        number_of_documents = build_index(places.documents_folder, places.index_file)
    except (DocumentIndexError, OSError, sqlite3.Error) as error:
        print(f"No index was built. {error}", file=sys.stderr)
        return 1

    print(f"Built the index of {number_of_documents} documents: {places.index_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
