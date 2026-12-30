# The one module that touches the Copilot SDK (the Python package "copilot").
# No other Python file may import the SDK; a ruff rule in
# backend/pyproject.toml enforces this. So the SDK can be replaced by
# changing this one file. No type of the SDK leaves this module: what it gives
# out and what it raises are the small types defined here.
#
# The conversation history lives only in the SDK's session files, one folder
# per conversation. Every action resumes the session from disk, does its work
# and disconnects, so no session stays open in memory between messages.
import asyncio
import contextlib
import logging
import re
import secrets
import time
from collections.abc import AsyncGenerator, Iterator, Sequence
from dataclasses import dataclass, field, replace
from typing import Any, Literal, cast, get_args

from copilot import (
    CopilotClient,
    CopilotSession,
    JsonRpcError,
    PermissionRequest,
    PermissionRequestResult,
    RuntimeConnection,
    Tool,
    ToolInvocation,
    ToolResult,
    ToolSet,
    define_tool,
)

# ProcessExitedError is what a request raises when the runtime has stopped.
# The SDK does not export it, so it comes from the SDK's internal module. The
# SDK is pinned at one version, so the name cannot move under this code.
from copilot._jsonrpc import ProcessExitedError
from copilot.client import (
    SessionEventOptions,
    SessionExecutionOptions,
    SessionGitHubOptions,
    SessionHookOptions,
    SessionInferenceOptions,
    SessionPermissionOptions,
    SessionToolOptions,
)
from copilot.rpc import PermissionDecisionApproveOnce, PermissionDecisionReject
from copilot.session import (
    NamedProviderConfig,
    PermissionInvocation,
    PreToolUseHookInput,
    PreToolUseHookOutput,
    SystemMessageReplaceConfig,
)
from copilot.session_events import (
    AssistantMessageData,
    AssistantMessageDeltaData,
    AssistantReasoningDeltaData,
    AssistantUsageData,
    PermissionRequestCustomTool,
    SessionErrorData,
    SessionEvent,
    SessionEventType,
    ToolExecutionCompleteData,
    ToolExecutionStartData,
    UserMessageData,
)
from pydantic import BaseModel

from app.agent_tool import AgentTool
from app.config import Settings

# The provider types that SDK version 2.0.16 accepts. The setting is checked
# against this list when the runtime starts, so a wrong value stops the
# backend with a clear message instead of failing at the first message.
ProviderType = Literal["openai", "azure", "anthropic", "google", "winml"]

# The label of the one provider connection in each session. The runtime uses
# it only to tie the model to the connection.
PROVIDER_LABEL = "provider"

# The error types that a request of SDK 2.0.16 can raise. They are turned
# into errors of this module, so that no type of the SDK leaves it. The SDK
# also raises a plain RuntimeError, for example "Client disconnected during
# session initialization" while its client stops. The conversion is used
# around calls on the SDK only, so it cannot hide a fault of this module.
SDK_ERRORS = (JsonRpcError, ProcessExitedError, RuntimeError)

# What the model gets when the function of a tool raises an error. It says
# nothing about the cause, which can name inner details.
TOOL_FAILED_TEXT = "The tool failed. No details are available."

# What the model gets in the place of a result when an answer has used up its
# tool calls. It asks for an answer, so that the user gets one.
TOOL_CALL_REFUSED_TEXT = (
    "The tool did not run: this answer has used up its tool calls. "
    "Do not call another tool. Answer now with what you have."
)

# What follows a result that was cut, so that the model does not take it for
# the whole.
RESULT_CUT_TEXT = (
    "\n\n[The result was longer than {limit} characters and was cut here.]"
)

# How many turns an answer gets on top of its tool calls. A turn is one call
# of the model. A request that the runtime tries again uses no turn of its own.
# A model that asks for one tool at a time needs a turn for each tool call, one
# in which a tool call is refused, and one for its text. When a text is cut at
# the limit of output tokens, the call in which the model goes on uses a turn
# too. So an answer can use up its turns with no tool call refused.
TURNS_BEYOND_THE_TOOL_CALLS = 2

# The type of the error with which the runtime ends an answer that has used
# up its turns. The error has no status code, so only this tells it apart.
TURNS_USED_UP = "max_tool_turns"

logger = logging.getLogger(__name__)

# The form of the ids this module makes: 32 small hexadecimal characters.
# The id becomes the name of a folder on disk, so an id of any other form is
# refused before it reaches the SDK.
CONVERSATION_ID_FORM = re.compile(r"[0-9a-f]{32}")


class AgentError(Exception):
    """The base of every error this module raises."""


class InvalidConversationIdError(AgentError):
    """The id does not have the form of the ids this module makes."""


class UnknownConversationError(AgentError):
    """No conversation with this id is stored."""


class ConversationBusyError(AgentError):
    """The conversation is still answering a message."""


class NoModelKeyError(AgentError):
    """No model key is set, so no message can be sent."""


class ModelProviderError(AgentError):
    """The model provider answered with an error."""

    def __init__(self, message: str, status_code: int | None) -> None:
        super().__init__(message)
        self.status_code = status_code


class TooManyTurnsError(AgentError):
    """The answer used up its turns, so it was ended.

    A turn is one call of the model. The model may have kept asking for tools.
    Or it stayed within the limit of tool calls, and its text was cut at the
    limit of output tokens, because each call in which it goes on uses a turn
    too. The model provider did not fail. The pieces before this error are what
    the model wrote until then, and not a complete answer.
    """


class AnswerTimedOutError(AgentError):
    """No event of the answer arrived within the wait setting."""


@dataclass(frozen=True)
class AnswerPiece:
    """One piece of an answer, in the order in which it came.

    "reasoning" is a piece of the summary of the model's reasoning, and
    "text" is a piece of the answer's text. Many answers have no reasoning.

    "further_model_call" says that the model is called once more for the same
    answer. It comes before any piece of that call, whatever caused the call.
    Two causes are known: the model asked for a tool; or, which is rare, the
    answer was cut at the limit of output tokens, and the runtime asks the
    model to go on. So an answer with no tool can have this piece too. The
    first call of an answer has none. Its text is empty.

    "attempt_given_up" says that the runtime gave up this attempt and makes
    the same call of the model again, for example because the stream of the
    model provider broke off. Every piece after the last "further_model_call"
    is void, or every piece of the answer when none came. The pieces that
    follow give that call from its beginning. Its text is empty.
    """

    kind: Literal["reasoning", "text", "further_model_call", "attempt_given_up"]
    text: str


@dataclass(frozen=True)
class ReportedToolCall:
    """One tool call of an answer."""

    name: str
    # As the model sent them, so without the default values of the tool. When
    # the model sent something that is not valid JSON, this is an empty dict.
    arguments: Any
    # False when the function raised an error, and also when it never ran,
    # because no tool has this name, or because the answer had used up its
    # calls. None when the call had not ended when the answer did, for example
    # after a stop.
    worked: bool | None
    # The text that the model got for the call, also when the call did not
    # work. None when the call had not ended, or when the event that ends it
    # holds no text.
    result: str | None


@dataclass(frozen=True)
class TokenCounts:
    """The tokens of one request to the model, or a sum over several.

    A count that the provider does not report is 0.
    """

    # All input tokens. The SDK counts those of the cache in, so the next two
    # are parts of this number and must not be added to it.
    input: int
    read_from_cache: int
    written_to_cache: int
    # All output tokens. Those of the reasoning are a part of them.
    output: int
    reasoning: int


@dataclass(frozen=True)
class AnswerReport:
    """What one answer used."""

    # In the order in which the calls started.
    tool_calls: list[ReportedToolCall]
    # The sum of the entries of the next field.
    tokens: TokenCounts
    # In the order in which the requests ended. A request that failed, broke
    # off or was stopped has no entry, because the SDK reports no tokens for
    # it. So there can be fewer entries than model_requests says. The sum alone
    # is not enough for a price: a model can cost more for a prompt over a
    # certain length, so each request must be priced by itself.
    tokens_of_each_request: list[TokenCounts]
    # The requests that ended, well or with a failure, so also each attempt
    # that was given up. A request that was still open when the answer was
    # stopped is not counted, because the SDK says nothing about its end.
    model_requests: int


@dataclass(frozen=True)
class HistoryMessage:
    role: Literal["user", "assistant"]
    text: str
    # The stored summary of the model's reasoning for an answer. None for an
    # answer that had none, and always None for a message of the user.
    reasoning: str | None = None
    # The tool calls of the whole answer to one message of the user, in the
    # order in which they started. When the history holds several texts of that
    # answer, the last one has them, and the others have an empty list. So the
    # calls of an answer with no stored text are not in the history.
    tool_calls: list[ReportedToolCall] = field(default_factory=list)


@dataclass
class _ConversationInUse:
    # Marks a conversation that is answering or whose history is being read.
    # The SDK has no lock, so this module lets one action at a time into a
    # conversation.
    taken_at: float
    # False only between step one of an answer and the first read of it.
    started: bool
    freed: asyncio.Event = field(default_factory=asyncio.Event)


def check_conversation_id(conversation_id: str) -> None:
    if CONVERSATION_ID_FORM.fullmatch(conversation_id) is None:
        raise InvalidConversationIdError("This is not a valid conversation id.")


def _cut_result(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + RESULT_CUT_TEXT.format(limit=limit)


def _sdk_tool(tool: AgentTool[Any], longest_result: int) -> Tool:
    async def run(arguments: BaseModel, invocation: ToolInvocation) -> ToolResult:
        try:
            text = await tool.function(arguments)
        except Exception:
            # The SDK would take a raised error too, but it logs nothing, and
            # the runtime then gives the model a text of its own that repeats
            # the arguments. So the cause is logged here, and the model gets
            # the fixed text. This covers the function only. The SDK checks the
            # arguments before it calls run, so an error of a validator of
            # their class does not come here: it is not logged, and the model
            # gets a text of the SDK or of the runtime.
            logger.exception(
                "The tool %s failed in the conversation %s.",
                tool.name,
                invocation.session_id,
            )
            return ToolResult(
                text_result_for_llm=TOOL_FAILED_TEXT, result_type="failure"
            )
        return ToolResult(
            text_result_for_llm=_cut_result(text, longest_result),
            # The SDK would write a result over 20,480 bytes into a file and
            # give the model its first 500 characters. The model has no tool
            # that opens the file, so the limit of the settings is the only one.
            skip_large_output_processing=True,
        )

    return define_tool(
        tool.name,
        description=tool.description,
        handler=run,
        params_type=tool.arguments,
    )


class Agent:
    """The link to the SDK. One object serves one backend process."""

    def __init__(
        self, settings: Settings, tools: Sequence[AgentTool[Any]] = ()
    ) -> None:
        self._settings = settings
        self._tool_names = [tool.name for tool in tools]
        self._sdk_tools = [
            _sdk_tool(tool, settings.longest_tool_result_characters) for tool in tools
        ]
        self._client: CopilotClient | None = None
        # Which conversations are answering or being read. A dict in memory
        # fits one backend process only.
        self._in_use: dict[str, _ConversationInUse] = {}
        # The event queues of the answers that are open, so that stopping the
        # agent can end them.
        self._open_answers: set[asyncio.Queue[SessionEvent | None]] = set()
        # The clean-ups that are running. The event loop keeps only a weak
        # reference to a task, so without this set a clean-up whose reader
        # was cancelled could be collected before it ends.
        self._clean_ups: set[asyncio.Task[None]] = set()

    async def start(self) -> None:
        if self._settings.model_provider_type not in get_args(ProviderType):
            raise AgentError(
                "POC_MODEL_PROVIDER_TYPE must be one of: "
                + ", ".join(get_args(ProviderType))
            )
        directory = self._settings.session_directory
        directory.mkdir(parents=True, exist_ok=True)
        client = CopilotClient(
            # "empty" switches off the runtime's features for a coding agent
            # on the host machine, such as file tools and a shared memory.
            mode="empty",
            # The runtime runs inside the backend's own process. This is said
            # here, and not left to an environment variable.
            runtime=RuntimeConnection.for_inprocess(base_directory=str(directory)),
            # The machine may hold a GitHub token in its environment. The
            # runtime must not sign in to GitHub with it.
            github={"use_logged_in_user": False},
        )
        await client.start()
        self._client = client

    async def stop(self) -> None:
        client, self._client = self._client, None
        if client is None:
            return
        # An answer that is being read ends with an error of this module
        # instead of waiting for events that will never come. None in an
        # event queue means "the agent has stopped".
        for events in self._open_answers:
            events.put_nowait(None)
        # Clean-ups that are running get the chance to stop the model and
        # disconnect before the runtime goes away.
        if self._clean_ups:
            await asyncio.wait(
                set(self._clean_ups), timeout=self._settings.answer_wait_seconds
            )
        try:
            await client.stop()
        except ExceptionGroup as errors:
            # The SDK reports each failed step of its stop in a group of its
            # own error type.
            raise AgentError(
                self._without_key(f"The agent runtime did not stop cleanly: {errors}")
            ) from None

    async def runtime_version(self) -> str:
        """Returns the version that the running runtime reports of itself.

        This is not the version of the SDK, which has a number of its own.
        """
        client = self._started_client()
        with self._sdk_errors():
            status = await client.get_status()
        return status.version

    async def start_conversation(self) -> str:
        """Makes a new conversation and returns its id."""
        conversation_id = secrets.token_hex(16)
        client = self._started_client()
        with self._sdk_errors():
            # A name makes the session persist from the start. Without one,
            # the runtime can resume a session only after its first message,
            # and a conversation with no message would not survive a restart.
            session = await client.create_session(
                session_id=conversation_id,
                name=conversation_id,
                model=self._settings.model_name,
                system_message=self._system_message(),
                permissions=self._permissions(),
                inference=self._inference(),
                tools=self._tools(),
                execution=self._execution(),
                github=self._github(),
                events=self._events(),
            )
        await self._disconnect(session)
        return conversation_id

    async def begin_answer(self, conversation_id: str, text: str) -> "Answer":
        """Step one of sending a message.

        Refuses the message when the conversation is still answering or when
        no model key is set. Nothing reaches the model before step two, which
        is reading the returned Answer with "async for". The caller must read
        the Answer to its end or close it with aclose().
        """
        check_conversation_id(conversation_id)
        self._started_client()
        if self._settings.model_api_key is None:
            raise NoModelKeyError(
                "No model key is set. Set POC_MODEL_API_KEY and restart the backend."
            )
        in_use = self._take(conversation_id, started=False)
        try:
            client = self._started_client()
            with self._sdk_errors():
                metadata = await client.get_session_metadata(conversation_id)
        except BaseException:
            self._free(conversation_id, in_use)
            raise
        if metadata is None:
            self._free(conversation_id, in_use)
            raise UnknownConversationError("No conversation has this id.")
        return Answer(self, conversation_id, text, in_use)

    async def read_history(self, conversation_id: str) -> list[HistoryMessage]:
        """Returns the messages of a conversation in order.

        When the conversation is answering, waits until it is free, up to the
        wait setting.
        """
        check_conversation_id(conversation_id)
        self._started_client()
        in_use = await self._take_when_free(conversation_id)
        try:
            # The client is taken after the wait: the agent may have been
            # stopped meanwhile.
            client = self._started_client()
            session = await self._resume(client, conversation_id)
            try:
                with self._sdk_errors():
                    events = await session.get_events()
            finally:
                await self._disconnect(session)
        finally:
            self._free(conversation_id, in_use)
        return _history_from(events)

    async def _produce_pieces(
        self,
        conversation_id: str,
        text: str,
        in_use: _ConversationInUse,
        seen_events: list[SessionEvent],
    ) -> AsyncGenerator[AnswerPiece]:
        if self._in_use.get(conversation_id) is not in_use:
            # Step two came so late that the conversation was given free.
            raise AnswerTimedOutError("The answer was not read in time.")
        try:
            client = self._started_client()
        except AgentError:
            self._free(conversation_id, in_use)
            raise
        in_use.started = True
        session: CopilotSession | None = None
        events: asyncio.Queue[SessionEvent | None] = asyncio.Queue()
        sent = False
        finished = False
        first_call_began = False
        self._open_answers.add(events)
        try:
            session = await self._resume(client, conversation_id)
            loop = asyncio.get_running_loop()

            def take(event: SessionEvent) -> None:
                # Kept here and not when the reader gets to the event, so that
                # the report also has what a reader that stopped never read.
                seen_events.append(event)
                events.put_nowait(event)

            def receive(event: SessionEvent) -> None:
                # The runtime may call this from another thread, so the event
                # is handed to the event loop instead of put in the queue here.
                loop.call_soon_threadsafe(take, event)

            with self._sdk_errors():
                session.on(receive)
                await session.send(text)
            sent = True
            while True:
                event = await self._next_event(events)
                if event.type is SessionEventType.ASSISTANT_REASONING_DELTA:
                    reasoning = cast(AssistantReasoningDeltaData, event.data)
                    yield AnswerPiece(kind="reasoning", text=reasoning.delta_content)
                elif event.type is SessionEventType.ASSISTANT_MESSAGE_DELTA:
                    message = cast(AssistantMessageDeltaData, event.data)
                    yield AnswerPiece(kind="text", text=message.delta_content)
                elif event.type is SessionEventType.ASSISTANT_TURN_START:
                    # Comes one time for each call of the model, whatever
                    # caused the call, and not again when the runtime tries
                    # that call again.
                    if first_call_began:
                        yield AnswerPiece(kind="further_model_call", text="")
                    first_call_began = True
                elif event.type is SessionEventType.ASSISTANT_TURN_RETRY:
                    yield AnswerPiece(kind="attempt_given_up", text="")
                elif event.type is SessionEventType.SESSION_ERROR:
                    raise self._answer_error(cast(SessionErrorData, event.data))
                elif event.type is SessionEventType.SESSION_IDLE:
                    finished = True
                    return
        finally:
            self._open_answers.discard(events)
            # The clean-up runs as its own task and is shielded, because a
            # browser that leaves a streaming response cancels the task that
            # reads the answer, and may cancel it again at every wait. The
            # clean-up must still stop the model and free the conversation.
            clean_up = asyncio.ensure_future(
                self._clean_up(
                    client,
                    conversation_id,
                    in_use,
                    session,
                    events,
                    sent and not finished,
                )
            )
            self._clean_ups.add(clean_up)
            clean_up.add_done_callback(self._clean_up_done)
            await asyncio.shield(clean_up)

    def _clean_up_done(self, clean_up: asyncio.Task[None]) -> None:
        self._clean_ups.discard(clean_up)
        # When the reader was cancelled, nobody else reads the error of the
        # clean-up. Its text has the key removed already.
        if not clean_up.cancelled() and (error := clean_up.exception()) is not None:
            logger.warning("The clean-up of an answer failed: %s", error)

    async def _clean_up(
        self,
        client: CopilotClient,
        conversation_id: str,
        in_use: _ConversationInUse,
        session: CopilotSession | None,
        events: asyncio.Queue[SessionEvent | None],
        still_answering: bool,
    ) -> None:
        try:
            if session is not None:
                try:
                    # When the agent has stopped, its runtime has ended the
                    # model's request already, and there is nothing to stop.
                    if still_answering and self._client is client:
                        await self._stop_answer(session, events)
                finally:
                    await self._disconnect(session)
        finally:
            self._free(conversation_id, in_use)

    async def _stop_answer(
        self, session: CopilotSession, events: asyncio.Queue[SessionEvent | None]
    ) -> None:
        wait = self._settings.answer_wait_seconds
        with self._sdk_errors():
            try:
                await asyncio.wait_for(session.abort(), wait)
            except TimeoutError:
                raise AgentError(
                    f"The runtime did not stop the model within {wait:g} seconds."
                ) from None
        # The runtime ends a stopped turn with "session.idle". Waiting for it
        # means the next resume finds the session at rest. If it does not
        # come, the session is disconnected all the same.
        with contextlib.suppress(TimeoutError):
            async with asyncio.timeout(wait):
                while True:
                    event = await events.get()
                    if event is None or event.type is SessionEventType.SESSION_IDLE:
                        return

    async def _disconnect(self, session: CopilotSession) -> None:
        wait = self._settings.answer_wait_seconds
        with self._sdk_errors():
            try:
                await asyncio.wait_for(session.disconnect(), wait)
            except TimeoutError:
                raise AgentError(
                    f"The runtime did not disconnect the session within {wait:g} "
                    "seconds."
                ) from None

    async def _next_event(
        self, events: asyncio.Queue[SessionEvent | None]
    ) -> SessionEvent:
        try:
            event = await asyncio.wait_for(
                events.get(), self._settings.answer_wait_seconds
            )
        except TimeoutError:
            raise AnswerTimedOutError(
                "No event of the answer came for "
                f"{self._settings.answer_wait_seconds:g} seconds. The model sent "
                "nothing, or a tool did not end."
            ) from None
        if event is None:
            raise AgentError("The agent was stopped while the answer was open.")
        return event

    async def _resume(
        self, client: CopilotClient, conversation_id: str
    ) -> CopilotSession:
        self._check_still_held(client)
        with self._sdk_errors():
            metadata = await client.get_session_metadata(conversation_id)
        if metadata is None:
            raise UnknownConversationError("No conversation has this id.")
        self._check_still_held(client)
        with self._sdk_errors():
            # The provider settings and the key are given again on every
            # resume, because the runtime does not store the key on disk. The
            # limit on turns is given again for another reason: the runtime
            # stores it, and would go on with the one it has stored.
            return await client.resume_session(
                conversation_id,
                model=self._settings.model_name,
                system_message=self._system_message(),
                permissions=self._permissions(),
                inference=self._inference(),
                tools=self._tools(),
                hooks=self._hooks(),
                execution=self._execution(),
                github=self._github(),
                events=self._events(),
            )

    def _started_client(self) -> CopilotClient:
        if self._client is None:
            raise AgentError("The agent runtime is not started.")
        return self._client

    def _check_still_held(self, client: CopilotClient) -> None:
        # Called right before a call on the SDK's client, with no wait in
        # between. A stopped SDK client starts a new runtime by itself when
        # it is called, and nothing would ever stop that runtime.
        if self._client is not client:
            raise AgentError("The agent runtime is not started.")

    def _take(self, conversation_id: str, started: bool) -> _ConversationInUse:
        current = self._in_use.get(conversation_id)
        if current is not None:
            if not self._abandoned(current):
                raise ConversationBusyError(
                    "The conversation is still answering a message. Wait until "
                    "the answer has ended."
                )
            self._free(conversation_id, current)
        in_use = _ConversationInUse(taken_at=time.monotonic(), started=started)
        self._in_use[conversation_id] = in_use
        return in_use

    async def _take_when_free(self, conversation_id: str) -> _ConversationInUse:
        loop = asyncio.get_running_loop()
        deadline = loop.time() + self._settings.answer_wait_seconds
        while True:
            current = self._in_use.get(conversation_id)
            if current is None or self._abandoned(current):
                return self._take(conversation_id, started=True)
            try:
                await asyncio.wait_for(current.freed.wait(), deadline - loop.time())
            except TimeoutError:
                raise ConversationBusyError(
                    "The conversation stayed busy for longer than the wait setting."
                ) from None

    def _abandoned(self, in_use: _ConversationInUse) -> bool:
        # An answer whose step two never started, for example because the
        # caller failed between the two steps, must not block the
        # conversation for ever.
        waited = time.monotonic() - in_use.taken_at
        return not in_use.started and waited > self._settings.answer_wait_seconds

    def _free(self, conversation_id: str, in_use: _ConversationInUse) -> None:
        if self._in_use.get(conversation_id) is in_use:
            del self._in_use[conversation_id]
        in_use.freed.set()

    def _answer_error(self, data: SessionErrorData) -> AgentError:
        if data.error_type == TURNS_USED_UP:
            return TooManyTurnsError(
                self._without_key(f"The answer used up its turns: {data.message}")
            )
        return ModelProviderError(
            self._without_key(f"The model provider failed: {data.message}"),
            status_code=data.status_code,
        )

    def _without_key(self, text: str) -> str:
        # A provider may repeat the key in an error. The key must never reach
        # an error text, which may be logged or shown.
        key = self._settings.model_api_key
        if key is None or not key.get_secret_value():
            return text
        return text.replace(key.get_secret_value(), "[key removed]")

    @contextlib.contextmanager
    def _sdk_errors(self) -> Iterator[None]:
        # Turns an error of the SDK's runtime into an error of this module.
        try:
            yield
        except SDK_ERRORS as error:
            raise AgentError(
                self._without_key(f"The agent runtime failed: {error}")
            ) from None

    def _system_message(self) -> SystemMessageReplaceConfig:
        # "replace" sends only the project's own prompt, without the
        # runtime's built-in prompt for a coding agent.
        return {"mode": "replace", "content": self._settings.system_prompt}

    def _permissions(self) -> SessionPermissionOptions:
        return {"on_request": self._decide_permission}

    def _decide_permission(
        self, request: PermissionRequest, invocation: PermissionInvocation
    ) -> PermissionRequestResult:
        # Only a call of one of the application's own tools is let through.
        # Nothing else should ask. If the runtime asks anyway, the answer is no.
        if (
            isinstance(request, PermissionRequestCustomTool)
            and request.tool_name in self._tool_names
        ):
            return PermissionDecisionApproveOnce()
        return PermissionDecisionReject(feedback="This application does not allow it.")

    def _inference(self) -> SessionInferenceOptions:
        provider: NamedProviderConfig = {
            "name": PROVIDER_LABEL,
            "type": cast(ProviderType, self._settings.model_provider_type),
            "base_url": self._settings.model_provider_address,
        }
        if self._settings.model_api_key is not None:
            provider["api_key"] = self._settings.model_api_key.get_secret_value()
        return {"default_provider": PROVIDER_LABEL, "providers": [provider]}

    def _tools(self) -> SessionToolOptions:
        # The list of allowed tools names each tool as one of the application,
        # so no tool of the runtime can come in under the same name.
        allowed = ToolSet()
        for name in self._tool_names:
            allowed.add_custom(name)
        return {"definitions": self._sdk_tools, "available_tools": allowed}

    def _hooks(self) -> SessionHookOptions:
        # The count begins at 0 each time this runs. Each answer resumes its
        # conversation once, so the count is that of one answer.
        calls = 0

        def count_call(
            call: PreToolUseHookInput, context: dict[str, str]
        ) -> PreToolUseHookOutput | None:
            nonlocal calls
            calls += 1
            if calls > self._settings.most_tool_calls_per_answer:
                return {
                    "permissionDecision": "deny",
                    "permissionDecisionReason": TOOL_CALL_REFUSED_TEXT,
                }
            # Not "allow", which would let the call go past the handler for
            # permission requests.
            return None

        return {"handlers": {"on_pre_tool_use": count_call}}

    def _execution(self) -> SessionExecutionOptions:
        # The last stop, for a model that goes on asking after each refusal. It
        # counts every call of the model, so also one after a cut text.
        return {
            "max_tool_turns": self._settings.most_tool_calls_per_answer
            + TURNS_BEYOND_THE_TOOL_CALLS
        }

    def _github(self) -> SessionGitHubOptions:
        # Switches off GitHub's own model service, so only the project's
        # provider can answer.
        return {"capi": {"enabled": False}}

    def _events(self) -> SessionEventOptions:
        # Streaming makes the runtime send the answer in pieces.
        return {"streaming": True}


class Answer:
    """Step two of sending a message: the pieces of the answer.

    Each piece says whether it belongs to the summary of the model's
    reasoning or to the answer's text, or that a further call of the model
    begins, or that the pieces of the last call are void. With the models seen
    so far, the reasoning of a call comes first, but a reader must not count
    on that.

    Read it with "async for". It ends when the answer ends. Stopping early,
    by aclose() or by cancelling the task that reads it, stops the model and
    frees the conversation.

    When the pieces have ended, "report" says what the answer used. After a
    stop or an error it holds what was seen until then.
    """

    def __init__(
        self,
        agent: Agent,
        conversation_id: str,
        text: str,
        in_use: _ConversationInUse,
    ) -> None:
        self._agent = agent
        self._conversation_id = conversation_id
        self._in_use = in_use
        self._seen_events: list[SessionEvent] = []
        self._pieces = agent._produce_pieces(
            conversation_id, text, in_use, self._seen_events
        )

    def __aiter__(self) -> "Answer":
        return self

    async def __anext__(self) -> AnswerPiece:
        return await anext(self._pieces)

    @property
    def report(self) -> AnswerReport:
        return _report_from(self._seen_events)

    async def aclose(self) -> None:
        if not self._in_use.started:
            # Nothing was sent, so there is nothing to stop.
            self._agent._free(self._conversation_id, self._in_use)
        await self._pieces.aclose()


def _tokens_of(usage: AssistantUsageData) -> TokenCounts:
    return TokenCounts(
        input=usage.input_tokens or 0,
        read_from_cache=usage.cache_read_tokens or 0,
        written_to_cache=usage.cache_write_tokens or 0,
        output=usage.output_tokens or 0,
        reasoning=usage.reasoning_tokens or 0,
    )


def _reported_call(
    started: ToolExecutionStartData, ended: ToolExecutionCompleteData | None
) -> ReportedToolCall:
    result = None
    if ended is not None:
        # When the function raised an error, and when a call was refused, the
        # event has no result. The text for the model is in its error then. The
        # result comes first, because the error of a wrong argument has another
        # text than the one that the model got.
        if ended.result is not None:
            result = ended.result.content
        elif ended.error is not None:
            result = ended.error.message
    return ReportedToolCall(
        name=started.tool_name,
        arguments=started.arguments,
        worked=None if ended is None else ended.success,
        result=result,
    )


def _tool_calls_from(events: list[SessionEvent]) -> list[ReportedToolCall]:
    # The report of an answer and the history both read the calls here, so that
    # the two cannot differ.
    started_calls: list[ToolExecutionStartData] = []
    # The event that ended a call, by the id of the call.
    ended_calls: dict[str, ToolExecutionCompleteData] = {}
    for event in events:
        if event.type is SessionEventType.TOOL_EXECUTION_START:
            started_calls.append(cast(ToolExecutionStartData, event.data))
        elif event.type is SessionEventType.TOOL_EXECUTION_COMPLETE:
            ended_call = cast(ToolExecutionCompleteData, event.data)
            ended_calls[ended_call.tool_call_id] = ended_call
    return [
        _reported_call(call, ended_calls.get(call.tool_call_id))
        for call in started_calls
    ]


def _report_from(events: list[SessionEvent]) -> AnswerReport:
    requests: list[TokenCounts] = []
    failed_requests = 0
    for event in events:
        if event.type is SessionEventType.ASSISTANT_USAGE:
            requests.append(_tokens_of(cast(AssistantUsageData, event.data)))
        elif event.type is SessionEventType.MODEL_CALL_FAILURE:
            # A request that fails, or whose stream breaks off, sends this
            # event in the place of its usage.
            failed_requests += 1
    return AnswerReport(
        tool_calls=_tool_calls_from(events),
        tokens=TokenCounts(
            input=sum(request.input for request in requests),
            read_from_cache=sum(request.read_from_cache for request in requests),
            written_to_cache=sum(request.written_to_cache for request in requests),
            output=sum(request.output for request in requests),
            reasoning=sum(request.reasoning for request in requests),
        ),
        tokens_of_each_request=requests,
        model_requests=len(requests) + failed_requests,
    )


def _history_from(events: list[SessionEvent]) -> list[HistoryMessage]:
    history: list[HistoryMessage] = []
    for part in _parts_by_user_message(events):
        messages = _messages_from(part)
        if messages and messages[-1].role == "assistant":
            messages[-1] = replace(messages[-1], tool_calls=_tool_calls_from(part))
        history.extend(messages)
    return history


def _parts_by_user_message(events: list[SessionEvent]) -> list[list[SessionEvent]]:
    # Each part begins with a message of the user and holds the whole answer to
    # it. The first part holds what came before the first message.
    parts: list[list[SessionEvent]] = [[]]
    for event in events:
        if event.type is SessionEventType.USER_MESSAGE:
            parts.append([])
        parts[-1].append(event)
    return parts


def _messages_from(events: list[SessionEvent]) -> list[HistoryMessage]:
    messages: list[HistoryMessage] = []
    for event in events:
        if event.type is SessionEventType.USER_MESSAGE:
            # "content" is the text as the user sent it. The runtime keeps
            # the text with its date line in another field.
            user_text = cast(UserMessageData, event.data).content
            messages.append(HistoryMessage(role="user", text=user_text, reasoning=None))
        elif event.type is SessionEventType.ASSISTANT_MESSAGE:
            answer = cast(AssistantMessageData, event.data)
            # An answer that was only a request for a tool has no text.
            if answer.content:
                messages.append(
                    HistoryMessage(
                        role="assistant",
                        text=answer.content,
                        # An empty summary is shown as no summary, so a
                        # frontend needs one rule only: null means none.
                        reasoning=answer.reasoning_text or None,
                    )
                )
    return messages
