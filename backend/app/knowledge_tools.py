"""The two tools by which the agent reaches the documents of the index.

Their names, their arguments and the fields of their results are fixed in
docs/decisions/0007-two-tools-for-knowledge.md. The search itself is in
backend/app/document_index.py. This module also gives the list of the tools of
the product, and reads which documents an answer found and read.
"""

import asyncio
from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, ValidationError

from app.agent import ReportedToolCall
from app.agent_tool import AgentTool
from app.config import Settings
from app.document_index import (
    Document,
    DocumentIndexError,
    SearchResult,
    read_document,
    search_index,
)

SEARCH = "search"
READ_DOCUMENT = "read_document"

# The kind of file that every document is, as an IANA media type. The build of
# the index takes only files whose names end in ".txt".
MEDIA_TYPE_OF_A_DOCUMENT = "text/plain"

SEARCH_DESCRIPTION = (
    "Searches the documents of the organization and gives back those that fit "
    "the query best. Use it when a document of the organization may hold the "
    "answer. Do not use it for general knowledge or to look on the web: it "
    "knows only these documents. It looks for the words of the query and not "
    "for their meaning. A document that uses other words for the same thing is "
    "not found, so search again with other words when the results do not fit. "
    "The result is JSON. Its field `results` is a list with the best match "
    "first, and it is empty when no document holds any of the words. Only a "
    "limited number of results comes back. Each one has `id`, which the tool "
    "`read_document` takes; `title`; `source_type`, the kind of source that the "
    "document comes from; and `excerpt`, a short piece of the text around the "
    "words that were found. An excerpt is not the whole document: read the "
    "document before you rely on it. When the search could not give a result, "
    "the JSON has only the field `error`, which says what to do."
)
READ_DOCUMENT_DESCRIPTION = (
    "Gives the text of one document of the organization. Use it after `search`, "
    "when an excerpt is not enough to answer. It reads only documents that "
    "`search` can find, by the `id` from a result of `search`. It takes no title, "
    "no path and no web address. A long document comes in parts. The result is "
    "JSON with `id`, `title` and `source_type`, as in a result of `search`; "
    "`text`, the text of the document from `start_index` on, as much as fits "
    "into one result; and `next_start_index`. When `next_start_index` is a "
    "number, the text goes on: call the tool again with this number as "
    "`start_index` when you need the next part. When it is null, the text has "
    "ended. When the document could not be given, the JSON has only the field "
    "`error`, which says what to do."
)

QUERY_TOO_LONG = "The query is too long. Search again with fewer words."
NO_RESULT_FITS = (
    "Documents were found, but their results are too long to give back. "
    "Search again with other words."
)
UNKNOWN_ID = "No document has this id. Use an id from a result of search."
START_BEHIND_THE_END = (
    "This start_index is at or behind the end of the text. "
    "Start at 0 or at a next_start_index."
)
NO_PART_FITS = "No part of this document fits into one result. Use another document."
ERROR_TEXTS = (
    QUERY_TOO_LONG,
    NO_RESULT_FITS,
    UNKNOWN_ID,
    START_BEHIND_THE_END,
    NO_PART_FITS,
)


# The classes of the arguments have comments and no docstrings, because
# Pydantic puts a docstring into the schema that the model reads.
class SearchArguments(BaseModel):
    # Its longest length is checked by the tool and not by a rule here. The
    # model gets the text of a broken rule from the SDK or its runtime, and not
    # in the words of the project.
    query: str = Field(
        description="The words to look for, with spaces between them. A document "
        "that holds any of them can be found."
    )


class ReadDocumentArguments(BaseModel):
    id: str = Field(
        description="The id of the document, exactly as a result of search gives it."
    )
    start_index: int = Field(
        default=0,
        ge=0,
        description="The number of the character at which the part begins. Leave "
        "it out to start at the beginning, or give the next_start_index of the "
        "part before.",
    )


# The shapes of the results. They are written with these classes, and read back
# with them. A field that a class does not know is passed over then.
class FoundDocument(BaseModel):
    id: str
    title: str
    source_type: str
    excerpt: str


class SearchResults(BaseModel):
    results: list[FoundDocument]


class DocumentPart(BaseModel):
    id: str
    title: str
    source_type: str
    text: str
    next_start_index: int | None


class ToolError(BaseModel):
    error: str


def as_json(result: SearchResults | DocumentPart | ToolError) -> str:
    # The one writer of every result. The length of its text is what counts for
    # the limit: JSON writes some characters with two or with six.
    return result.model_dump_json()


def write_search_results(found: list[SearchResult], longest_result: int) -> str:
    """Write the results as JSON, and leave out the last ones until it fits."""
    entries = [
        FoundDocument(
            id=result.id,
            title=result.title,
            source_type=result.source_type,
            excerpt=result.excerpt,
        )
        for result in found
    ]
    written = as_json(SearchResults(results=entries))
    while len(written) > longest_result:
        entries.pop()
        if not entries:
            # An empty list would say that nothing was found.
            return as_json(ToolError(error=NO_RESULT_FITS))
        written = as_json(SearchResults(results=entries))
    return written


def write_document_part(
    document: Document, start_index: int, longest_result: int
) -> str:
    """Write the text from the start on as JSON, as much of it as fits."""
    text_length = len(document.text)
    # A document with no text is given at the start 0, with an empty text.
    if start_index > 0 and start_index >= text_length:
        return as_json(ToolError(error=START_BEHIND_THE_END))

    def write_until(end: int) -> str:
        return as_json(
            DocumentPart(
                id=document.id,
                title=document.title,
                source_type=document.source_type,
                text=document.text[start_index:end],
                next_start_index=end if end < text_length else None,
            )
        )

    whole_rest = write_until(text_length)
    if len(whole_rest) <= longest_result:
        return whole_rest
    # Each end from one character on, up to the last but one of the text. The
    # JSON grows with the end, so bisect can look for the last one that fits.
    ends = range(start_index + 1, text_length)
    number_that_fit = bisect_right(
        ends, longest_result, key=lambda end: len(write_until(end))
    )
    if number_that_fit == 0:
        return as_json(ToolError(error=NO_PART_FITS))
    return write_until(ends[number_that_fit - 1])


def check_longest_result(longest_result: int) -> None:
    # With room for every error, each result of the two tools fits. So the
    # agent module never cuts one, which would break its JSON.
    longest_error = max(len(as_json(ToolError(error=text))) for text in ERROR_TEXTS)
    if longest_result < longest_error:
        raise DocumentIndexError(
            "POC_LONGEST_TOOL_RESULT_CHARACTERS must be at least "
            f"{longest_error} when POC_DOCUMENT_INDEX_FILE names an index."
        )


def knowledge_tools(settings: Settings, index_file: Path) -> list[AgentTool[Any]]:
    """Make the two tools over one index file."""
    longest_result = settings.longest_tool_result_characters
    check_longest_result(longest_result)

    # Reading the index blocks, so both tools do it in another thread, and the
    # event loop goes on with other requests. When the answer is stopped, only
    # the wait ends: a call that is running in a thread cannot be cancelled, and
    # a trial saw it go on to its end. That costs little, because it only reads,
    # closes the file itself, and the settings limit how much one search can
    # ask for.
    async def search(arguments: SearchArguments) -> str:
        if len(arguments.query) > settings.longest_search_query_characters:
            return as_json(ToolError(error=QUERY_TOO_LONG))
        found = await asyncio.to_thread(
            search_index,
            index_file,
            arguments.query,
            most_results=settings.most_search_results,
            excerpt_words=settings.search_excerpt_words,
            most_words=settings.most_search_words,
        )
        return write_search_results(found, longest_result)

    async def read(arguments: ReadDocumentArguments) -> str:
        document = await asyncio.to_thread(read_document, index_file, arguments.id)
        if document is None:
            return as_json(ToolError(error=UNKNOWN_ID))
        return write_document_part(document, arguments.start_index, longest_result)

    return [
        AgentTool(SEARCH, SEARCH_DESCRIPTION, SearchArguments, search),
        AgentTool(
            READ_DOCUMENT, READ_DOCUMENT_DESCRIPTION, ReadDocumentArguments, read
        ),
    ]


def product_tools(settings: Settings) -> list[AgentTool[Any]]:
    """The one list of the tools of the product, for the product and a test run."""
    if settings.document_index_file is None:
        return []
    return knowledge_tools(settings, settings.document_index_file)


@dataclass(frozen=True)
class NamedDocument:
    id: str
    title: str


@dataclass(frozen=True)
class DocumentsOfAnAnswer:
    """The documents that the tool calls of an answer found and read.

    Each document is in a list one time, at the place where it came first.
    "Read" says that the agent got text of the document, and not that the answer
    rests on it.
    """

    found: list[NamedDocument]
    read: list[NamedDocument]


def documents_of(calls: Sequence[ReportedToolCall]) -> DocumentsOfAnAnswer:
    # A dict keeps the order in which its keys came first.
    found: dict[str, NamedDocument] = {}
    read: dict[str, NamedDocument] = {}
    for call in calls:
        if not call.worked or call.result is None:
            continue
        try:
            if call.name == SEARCH:
                for entry in SearchResults.model_validate_json(call.result).results:
                    found.setdefault(entry.id, NamedDocument(entry.id, entry.title))
            elif call.name == READ_DOCUMENT:
                part = DocumentPart.model_validate_json(call.result)
                read.setdefault(part.id, NamedDocument(part.id, part.title))
        except ValidationError:
            # A result with the field "error", or a text of another shape. It
            # names no document.
            continue
    return DocumentsOfAnAnswer(list(found.values()), list(read.values()))
