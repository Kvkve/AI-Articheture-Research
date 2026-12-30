# The solver: the part that Inspect calls for each question. It sends the
# question to the agent module of the product and puts what came back into the
# state of the question, which Inspect writes into the log.
import time
from dataclasses import asdict
from typing import Any

from inspect_ai.model import ModelOutput
from inspect_ai.solver import Generate, Solver, TaskState, solver

from app.agent import Agent, AnswerPiece, AnswerReport
from app.knowledge_tools import documents_of


class AnswerText:
    """Joins the pieces of an answer into the text that the page shows."""

    def __init__(self) -> None:
        self._text_of_ended_calls = ""
        # Kept apart, because the runtime can give up an attempt and make the
        # same call of the model again. Only the pieces of that call are void.
        self._text_of_this_call = ""

    def take(self, piece: AnswerPiece) -> None:
        if piece.kind == "text":
            self._text_of_this_call += piece.text
        elif piece.kind == "further_model_call":
            self._text_of_ended_calls += self._text_of_this_call
            self._text_of_this_call = ""
        elif piece.kind == "attempt_given_up":
            self._text_of_this_call = ""

    def joined(self) -> str:
        return self._text_of_ended_calls + self._text_of_this_call


def report_for_the_log(report: AnswerReport) -> dict[str, Any]:
    # The log holds no text of a result: with documents it would hold their
    # text. The ids of the documents are in two lists of their own.
    logged = asdict(report)
    for call in logged["tool_calls"]:
        del call["result"]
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
            )
        return state

    return solve
