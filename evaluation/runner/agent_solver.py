# The solver: the part that Inspect calls for each question. It sends the
# question to the agent module of the product and puts what came back into the
# state of the question, which Inspect writes into the log.
import time
from dataclasses import asdict
from typing import Any

from inspect_ai.model import ModelOutput
from inspect_ai.solver import Generate, Solver, TaskState, solver
from pydantic import ValidationError

from app.agent import (
    TOOL_CALL_REFUSED_TEXT,
    TOOL_FAILED_TEXT,
    Agent,
    AnswerPiece,
    AnswerReport,
    ReportedToolCall,
)
from app.knowledge_tools import (
    NO_PART_FITS,
    NO_RESULT_FITS,
    QUERY_TOO_LONG,
    READ_DOCUMENT,
    SEARCH,
    START_BEHIND_THE_END,
    UNKNOWN_ID,
    SearchResults,
    ToolError,
    documents_of,
)

# How a tool call ended, for the log. The tables of tool_tables.py read these names.
WORKED = "worked"
REFUSED_AT_THE_LIMIT = "refused_at_the_limit"
FUNCTION_FAILED = "function_failed"
# For example a wrong argument, or a tool that does not exist.
OTHER_REASON = "other_reason"
NOT_ENDED = "not_ended"

# The log names the error of a result and does not hold its text. A test fails when
# the product gets a text that is not here.
ERROR_NAMES = {
    QUERY_TOO_LONG: "query_too_long",
    NO_RESULT_FITS: "no_result_fits",
    UNKNOWN_ID: "unknown_id",
    START_BEHIND_THE_END: "start_behind_the_end",
    NO_PART_FITS: "no_part_fits",
}
ERROR_WITH_NO_NAME = "error_with_no_name"


class AnswerText:
    """Joins the pieces of an answer into the text that the page shows."""

    def __init__(self) -> None:
        self._text_of_ended_calls = ""
        # Kept apart, because the runtime can give up an attempt and make the
        # same call of the model again. Only the pieces of that call are void.
        self._text_of_this_call = ""
        # How many calls of the model wrote a text and were followed by a further
        # call. The pieces do not say why a further call came. So a call that
        # follows a text cut at the limit of output tokens counts too.
        self.texts_before_a_further_call = 0

    def take(self, piece: AnswerPiece) -> None:
        if piece.kind == "text":
            self._text_of_this_call += piece.text
        elif piece.kind == "further_model_call":
            if self._text_of_this_call.strip():
                self.texts_before_a_further_call += 1
            self._text_of_ended_calls += self._text_of_this_call
            self._text_of_this_call = ""
        elif piece.kind == "attempt_given_up":
            self._text_of_this_call = ""

    def joined(self) -> str:
        return self._text_of_ended_calls + self._text_of_this_call


def how_it_ended(call: ReportedToolCall) -> str:
    if call.worked is None:
        return NOT_ENDED
    if call.worked:
        return WORKED
    result = call.result or ""
    # The runtime puts words of its own in front of this text, so the two are not
    # equal.
    if TOOL_CALL_REFUSED_TEXT in result:
        return REFUSED_AT_THE_LIMIT
    if result == TOOL_FAILED_TEXT:
        return FUNCTION_FAILED
    return OTHER_REASON


def count_results(call: ReportedToolCall) -> int | None:
    if call.name != SEARCH or not call.worked or call.result is None:
        return None
    try:
        return len(SearchResults.model_validate_json(call.result).results)
    except ValidationError:
        # A result with the field "error", or a text of another shape.
        return None


def name_error(call: ReportedToolCall) -> str | None:
    if call.name not in (SEARCH, READ_DOCUMENT) or not call.worked:
        return None
    if call.result is None:
        return None
    try:
        text = ToolError.model_validate_json(call.result).error
    except ValidationError:
        return None
    return ERROR_NAMES.get(text, ERROR_WITH_NO_NAME)


def short_form_of(call: ReportedToolCall) -> dict[str, Any]:
    # Made while an answer ends, also one that failed. So it must take every report:
    # an error from here would hide the one of the answer.
    return {
        "outcome": how_it_ended(call),
        "results_found": count_results(call),
        "result_error": name_error(call),
    }


def report_for_the_log(report: AnswerReport) -> dict[str, Any]:
    # The log holds no text of a result: with documents it would hold their
    # text. A short form takes its place. The ids of the documents are in two lists
    # of their own.
    logged = asdict(report)
    for logged_call, call in zip(logged["tool_calls"], report.tool_calls, strict=True):
        del logged_call["result"]
        logged_call.update(short_form_of(call))
    return logged


@solver
def ask_the_agent(agent: Agent, model_name: str) -> Solver:
    # Inspect writes the arguments of a solver into the log. Of an object such
    # as the agent it writes the name of the class only. The settings hold the
    # model key, so they are not an argument here.
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        # "generate" would call a model through Inspect. The agent of the
        # product calls its model itself, so it is not used.

        # Set first, so that every question has the same keys in the log, also
        # one that fails or is stopped before its answer begins.
        state.metadata.update(
            answer_report=None,
            seconds_until_first_text=None,
            seconds_until_end=None,
            attempts_given_up=0,
            # The ids of the documents that a search gave back, and of those
            # that were read.
            documents_found=[],
            documents_read=[],
            texts_before_a_tool_call=0,
        )
        conversation_id = await agent.start_conversation()
        answer = await agent.begin_answer(conversation_id, state.input_text)
        text = AnswerText()
        attempts_given_up = 0
        seconds_until_first_text: float | None = None
        # Nothing reaches the model before the first piece is asked for.
        started_at = time.monotonic()
        try:
            async for piece in answer:
                text.take(piece)
                if piece.kind == "attempt_given_up":
                    attempts_given_up += 1
                elif piece.kind == "text" and seconds_until_first_text is None:
                    # Also when a given-up attempt voids this piece later: a
                    # user sees it now.
                    seconds_until_first_text = time.monotonic() - started_at
        finally:
            # Reached too when the answer fails, and when Inspect stops the
            # solver at the time limit. So the log has what came until then.
            # Nothing here may wait, because a stopped solver is stopped again
            # at every wait. Inspect itself adds the error or the limit.
            state.output = ModelOutput.from_content(model_name, text.joined())
            report = answer.report
            documents = documents_of(report.tool_calls)
            state.metadata.update(
                answer_report=report_for_the_log(report),
                seconds_until_first_text=seconds_until_first_text,
                seconds_until_end=time.monotonic() - started_at,
                attempts_given_up=attempts_given_up,
                documents_found=[document.id for document in documents.found],
                documents_read=[document.id for document in documents.read],
                texts_before_a_tool_call=text.texts_before_a_further_call,
            )
        return state

    return solve
