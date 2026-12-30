"""The index of the documents: one SQLite file with the full-text search FTS5.

This is the only module that knows the tables of the index. It builds the
file from a folder of text files, checks it at the start of the backend,
searches it and reads one document from it. The file is made one time, whole,
and then only read. To change it, build it again.
"""

import os
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

# SQLite keeps two numbers in the head of a file for the application that made
# it. The first says that a file is an index of this module, and not another
# database. It is the four letters PDOC as one number, as the standard
# GeoPackage does it with GPKG. The second says which form the tables have:
# give it the next number when they change. A file with no mark has 0 in both.
APPLICATION_ID = int.from_bytes(b"PDOC")
INDEX_VERSION = 1

# "document_words" is the full-text index over two columns of "documents".
# FTS5 calls this form "external content": the text is stored one time, in the
# ordinary table, where a document can also be read by its id.
CREATE_TABLES = """
CREATE TABLE documents (
    number      INTEGER PRIMARY KEY,
    id          TEXT NOT NULL UNIQUE,
    file_name   TEXT NOT NULL,
    source_type TEXT NOT NULL,
    title       TEXT NOT NULL,
    text        TEXT NOT NULL
);
CREATE VIRTUAL TABLE document_words USING fts5(
    title, text, content='documents', content_rowid='number'
);
"""
INSERT_DOCUMENT = """
INSERT INTO documents (id, file_name, source_type, title, text)
VALUES (:id, :file_name, :source_type, :title, :text)
"""
# Two commands of FTS5, which it takes in the form of an insert. The first
# reads every document into the full-text index. The second packs that index
# together, which pays off because it never changes afterwards.
FILL_WORDS = "INSERT INTO document_words(document_words) VALUES ('rebuild')"
PACK_WORDS = "INSERT INTO document_words(document_words) VALUES ('optimize')"

# The 1 is the column "text" of document_words. The two empty texts are the
# marks that snippet() can put around a word that was found. "rank" is a column
# that FTS5 adds: the BM25 score, where the best match is the smallest number.
SEARCH = """
SELECT documents.id,
       documents.title,
       documents.source_type,
       snippet(document_words, 1, '', '', ' ... ', :excerpt_words)
FROM document_words
JOIN documents ON documents.number = document_words.rowid
WHERE document_words MATCH :expression
ORDER BY rank
LIMIT :most_results
"""

READ_DOCUMENT = """
SELECT id, file_name, source_type, title, text
FROM documents
WHERE id = :id
"""
COUNT_DOCUMENTS = "SELECT count(*) FROM documents"

CREATE_TRIAL_TABLE = "CREATE VIRTUAL TABLE trial USING fts5(words)"

HOW_TO_BUILD = (
    "From the folder backend, this command builds an index: "
    "uv run python -m app.build_document_index <folder of the set> <index file>"
)
LEFT_ALONE = "It was left as it is. Name another file for the index."


class DocumentIndexError(Exception):
    """Why an index cannot be built or used, as a text for the person who runs it."""


@dataclass(frozen=True)
class Document:
    id: str
    file_name: str
    source_type: str
    title: str
    text: str


@dataclass(frozen=True)
class SearchResult:
    id: str
    title: str
    source_type: str
    excerpt: str


def build_index(documents_folder: Path, index_file: Path) -> int:
    """Build the index of a folder of documents, and return their number.

    An older index under the same name is replaced only by a whole new one.
    """
    check_fts5()
    check_place(index_file)
    documents = read_documents(documents_folder)

    index_file.parent.mkdir(parents=True, exist_ok=True)
    # The temporary folder is next to the index, because os.replace works in
    # one step only inside one file system. The folder is removed at the end,
    # also after an error or Ctrl-C.
    with TemporaryDirectory(
        dir=index_file.parent, prefix="document-index-"
    ) as temporary_folder:
        new_file = Path(temporary_folder) / "index.db"
        write_index(new_file, documents)
        os.replace(new_file, index_file)
    return len(documents)


def check_place(index_file: Path) -> None:
    """Stop a build that could harm another file, or get harm from one."""
    # os.replace would put the index in the place of the link, and the file
    # that the link names would stay as it was.
    if index_file.is_symlink():
        raise DocumentIndexError(
            f"{index_file} is a link, which is not replaced. Name the file itself."
        )
    # SQLite finds the journal of a database by its name. What a crashed
    # program left of another database would be read into the new index.
    for ending in ("-journal", "-wal"):
        old_journal = Path(f"{index_file}{ending}")
        if old_journal.exists():
            raise DocumentIndexError(
                f"{old_journal} is the journal of another database, and SQLite "
                f"would read it into the index. {LEFT_ALONE}"
            )
    if not index_file.exists():
        return
    try:
        application_id, _ = read_marks(index_file)
    except sqlite3.Error as error:
        raise DocumentIndexError(
            f"{index_file} is there already, and SQLite cannot read it: {error}. "
            f"{LEFT_ALONE}"
        ) from error
    # The version may be another one: that is why somebody builds it again.
    if application_id != APPLICATION_ID:
        raise DocumentIndexError(
            f"{index_file} is there already and is no index of documents. {LEFT_ALONE}"
        )


def read_documents(documents_folder: Path) -> list[Document]:
    if not documents_folder.is_dir():
        raise DocumentIndexError(f"There is no folder {documents_folder}.")

    documents = []
    file_of_id: dict[str, Path] = {}
    # Sorted, so that the same folder always gives the same index.
    for file in sorted(documents_folder.rglob("*.txt")):
        if file.parent == documents_folder:
            raise DocumentIndexError(
                f"{file} must be in a folder that names its kind of source, "
                f"and not in {documents_folder} itself."
            )
        document = read_text_file(file)
        if document.id in file_of_id:
            raise DocumentIndexError(
                f"Two files have the id {document.id}: "
                f"{file_of_id[document.id]} and {file}."
            )
        file_of_id[document.id] = file
        documents.append(document)

    if not documents:
        raise DocumentIndexError(f"No *.txt file is in {documents_folder}.")
    return documents


def read_text_file(file: Path) -> Document:
    document_id, separator, _ = file.name.partition("__")
    if not separator or not document_id:
        raise DocumentIndexError(
            f"The name of {file} must be an id, then __, then the rest."
        )
    try:
        # "sig" is the byte order mark that some programs write in front of the
        # text. It would become the first character of the title.
        content = file.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        raise DocumentIndexError(f"{file} is not UTF-8.") from error

    # SQLite does not define what its functions do with a character of the
    # code 0 inside a text. And in some of the documents a line break is
    # written as a backslash and an "n": FTS5 would read that "n" as the first
    # letter of the next word.
    content = content.replace("\0", "").replace("\\n", "\n")
    title, _, text = content.partition("\n")
    title = title.strip()
    if not title:
        raise DocumentIndexError(f"The first line of {file} is empty.")
    return Document(
        id=document_id,
        file_name=file.name,
        source_type=file.parent.name,
        title=title,
        text=text.strip(),
    )


def write_index(new_file: Path, documents: list[Document]) -> None:
    # closing() matters here: SQLite warns against moving a database file
    # while a connection to it is open.
    with closing(sqlite3.connect(new_file)) as connection:
        connection.executescript(CREATE_TABLES)
        with connection:
            connection.executemany(
                INSERT_DOCUMENT, (asdict(document) for document in documents)
            )
            connection.execute(FILL_WORDS)
            connection.execute(PACK_WORDS)
        # A PRAGMA takes no bound value. Both numbers are constants of this file.
        connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
        connection.execute(f"PRAGMA user_version = {INDEX_VERSION}")


def open_index(index_file: Path) -> sqlite3.Connection:
    # "mode=ro" is for reading only: SQLite refuses every write, and makes no
    # file where none is. It needs the path as an address, and as_uri() writes
    # a "?" or a "#" in the path so that it stays a part of the path.
    return sqlite3.connect(f"{index_file.absolute().as_uri()}?mode=ro", uri=True)


def read_marks(index_file: Path) -> tuple[int, int]:
    """Return the application_id and the user_version of a file."""
    with closing(open_index(index_file)) as connection:
        [application_id] = connection.execute("PRAGMA application_id").fetchone()
        [version] = connection.execute("PRAGMA user_version").fetchone()
    return application_id, version


def check_fts5() -> None:
    # Making a table is the surest question: the list of the options of SQLite
    # can be left out of a build.
    with closing(sqlite3.connect(":memory:")) as connection:
        try:
            connection.execute(CREATE_TRIAL_TABLE)
        except sqlite3.OperationalError as error:
            raise DocumentIndexError(
                f"The SQLite {sqlite3.sqlite_version} of this Python has no "
                "full-text search FTS5. The index of the documents needs it."
            ) from error


def check_index(index_file: Path) -> None:
    """Stop the start of the backend when the index of the settings cannot work."""
    check_fts5()
    named = f"POC_DOCUMENT_INDEX_FILE names {index_file}"
    if not index_file.is_file():
        raise DocumentIndexError(f"{named}, but no file is there. {HOW_TO_BUILD}")
    try:
        application_id, version = read_marks(index_file)
    except sqlite3.Error as error:
        # The reason of SQLite tells a file that is no database from one that
        # the backend is not allowed to read.
        raise DocumentIndexError(
            f"{named}, but SQLite cannot read it: {error}. {HOW_TO_BUILD}"
        ) from error
    if application_id != APPLICATION_ID:
        raise DocumentIndexError(
            f"{named}, which is no index of documents. {HOW_TO_BUILD}"
        )
    if version != INDEX_VERSION:
        raise DocumentIndexError(
            f"{named}, an index of version {version}. This backend reads "
            f"version {INDEX_VERSION}. {HOW_TO_BUILD}"
        )


def search_index(
    index_file: Path,
    query: str,
    *,
    most_results: int,
    excerpt_words: int,
    most_words: int,
) -> list[SearchResult]:
    """Find the documents that hold any word of the query, the best match first."""
    expression = match_expression(query, most_words)
    if not expression:
        return []
    # Each search opens the file for itself, so that no connection is open for
    # long when a new index takes the place of the file.
    with closing(open_index(index_file)) as connection:
        rows = connection.execute(
            SEARCH,
            {
                "expression": expression,
                "excerpt_words": excerpt_words,
                "most_results": most_results,
            },
        ).fetchall()
    return [SearchResult(*row) for row in rows]


def read_document(index_file: Path, document_id: str) -> Document | None:
    """Read one document, or return None when no document has the id."""
    if not can_be_an_id(document_id):
        return None
    with closing(open_index(index_file)) as connection:
        row = connection.execute(READ_DOCUMENT, {"id": document_id}).fetchone()
    return None if row is None else Document(*row)


def can_be_an_id(text: str) -> bool:
    # SQLite does not define what an expression gives for a text that holds the
    # code 0, and sqlite3 cannot bind half of a surrogate pair. The build has
    # stored no id with either: an id is the beginning of the name of a file.
    if "\0" in text:
        return False
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def count_documents(index_file: Path) -> int:
    with closing(open_index(index_file)) as connection:
        [number] = connection.execute(COUNT_DOCUMENTS).fetchone()
    return int(number)


def match_expression(query: str, most_words: int) -> str:
    """Turn a free text into an expression of FTS5 that asks for any of its words.

    FTS5 has a language of its own, in which a quote, a dash or the word AND
    has a meaning. A piece in double quotes is only text in it, and a quote
    inside is written two times. FTS5 splits such a piece into words itself and
    looks for them next to each other: "ENG-1234" finds ENG followed by 1234.
    """
    # The code 0 would end the expression too early, and sqlite3 cannot take
    # half of a surrogate pair, which is no character on its own.
    query = query.replace("\0", "").encode("utf-8", "ignore").decode("utf-8")

    pieces: dict[str, str] = {}
    for piece in query.split():
        # FTS5 finds no word in a piece of punctuation. It ignores case, so
        # "Cache" and "cache" are one piece, and the first one stays.
        if any(character.isalnum() for character in piece):
            pieces.setdefault(piece.lower(), piece)

    quoted = ['"' + piece.replace('"', '""') + '"' for piece in pieces.values()]
    return " OR ".join(quoted[:most_words])
