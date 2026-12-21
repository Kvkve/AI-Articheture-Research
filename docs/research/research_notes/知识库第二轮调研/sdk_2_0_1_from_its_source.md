# What the pinned SDK 2.0.1 can do, read from its source

Researcher 5, round 1. Access date of every web page: 2026-12-07. Nothing here was run: every point from the source is "not tried".

## Method note

- What I read in full or in the needed part. All of it is the installed package of version 2.0.1 at `backend/.venv/lib/python3.13/site-packages/copilot/`. Label: "seen in the source of 2.0.1".
  - `tools.py` (all), `_mode.py` (all), `entra.py` (all), `canvas.py` (first 200 lines, which is the file's public part), `copilot_request_handler.py` (first 170 lines).
  - `session_fs_provider.py` (first 260 lines), `_cli_download.py` (first 180 lines), `_cli_version.py` (all).
  - `client.py`: the option types (lines 1990 to 2310), the `CopilotClient` docstring and `__init__` docstring, all of `create_session` (lines 3366 to 4508), the head of `resume_session`, and the helper functions near lines 486 to 620.
  - `session.py`: the types for attachments, system message, permissions, MCP, hooks, memory, providers (lines 296 to 2070), the tool and permission dispatch code (lines 3080 to 3550), and `send` (lines 2343 to 2480).
  - `_generated/session_events.py` and `_generated/rpc.py`: only the classes named below, found by Grep. These two files are machine-generated and very large (the rpc file has over 80,000 lines). I did not read them from top to bottom.
  - `backend/app/agent.py` in full.
- Tool note. Grep with a folder path skipped the `.venv` folder (it is ignored by git). I used Grep on single files. So "not found" below means: not found by name search in the file I searched. A word I did not search for could still be there.
- Web pages, fetched through a tool that passes the page through a small model first. Quotes and numbers may be slightly off.
  - The releases page and the GitHub API list of releases of `microsoft/copilot-sdk`. The tool showed them in parts of 100,000 characters. I read the parts for v2.0.9-preview.1 down to v2.0.3, and the single release pages for v2.0.2 and v2.0.1. Release bodies were summarized by the tool, so the summaries are not exact.
  - The Python README of the main branch (raw file). Read in full by the tool.
- What I did not do. I did not read the documentation folder `docs/` of the main branch page by page. I used it only through the Python README. I could not read the runtime itself (the program that the package starts). It is a downloaded binary, not Python code. So everything that only the runtime decides (default limits, the list of built-in tools, how a file attachment is read) is "not found in the source".
- Labels. "Seen in the source of 2.0.1" gives the file and the name. "Main branch only" means I saw it in the README or the release notes, not in 2.0.1. "Inference" is my reasoning.
- Checked by the main agent on 2026-12-07, by searching the same installed files for the names and reading the lines: the gate for the mode "empty" and `ToolSet` with `add_custom` and `add_mcp` (`_mode.py`); the ten names of `BUILTIN_TOOLS_ISOLATED`; the sentence on custom tool names in the docstring of `create_session` (`client.py`, lines 3439 to 3443); `LargeToolOutputConfig` and its 20480 bytes; the kind `custom-tool` of `PermissionRequestCustomTool`; `ToolInvocation.session_id`; the fields of `Tool`; the two fixed texts for a bad argument and for an error; the two kinds of MCP server and `McpAuthContext`; `enable_citations`, `CitableSource`, `CitationProvider`, and that `tools.py` holds no word "citable"; `MemoryConfiguration` and the default of the mode "empty"; the ten methods of `SessionFsProvider`; the five kinds of attachment; the fields of `CustomAgentConfig`; the defaults that `_mode.py` sends after a session is created; the value "block" of the prompt hook; runtime version 1.0.114; and, in the product, the empty allowlist, the session id that equals the conversation id, the handler that refuses every permission, and lines 88 and 122 of the `Dockerfile` (the runtime is downloaded while the image is built, and the download at start is switched off). All hold. One field is missing in the list of section 1: `ToolInvocation` also has `available_tools`, which is filled only for the built-in tool that searches tools. The main agent ran nothing either.
- Plain words. "BYOK" is "bring your own key": the application gives the runtime its own key for a model provider, as this product does. The "runtime" is the program (version 1.0.114, from `_cli_version.py`) that does the model calls and the tool loop. The Python package is a thin client that talks to it by JSON-RPC (messages in a fixed format). A "tool" is a function that the model may ask the application to run.

## Takeaways

1. A custom tool works in the mode "empty" in 2.0.1, but it must be named in two places: in `tools.definitions` and in the allowlist `tools.available_tools`. `create_session` says "Custom tool names must be explicitly included or they will be hidden from the model." The product's `{"available_tools": []}` hides everything, including a tool that is defined.
2. The tool function can know its conversation. `ToolInvocation.session_id` (tools.py) is the SDK session id, and `agent.py` makes the session id equal to the conversation id. So the tool can look up the user from the application's own table. The SDK does not carry a user identity.
3. A tool that returns text or JSON is simple. `define_tool` turns a string into the result and any other value into JSON text; an exception becomes a fixed text for the model ("Invoking this tool produced an error. Detailed information is not available."). A sync function runs on the event loop and blocks it. Use an async function and a thread for a database driver (inference from `_run_handler`).
4. Result size. `LargeToolOutputConfig` (session.py) says output over a size is "written to a temp file and a reference is returned to the model". The default is 20480 bytes. In the mode "empty" the model has no tool to open that file. So keep results small, or switch it off with `tools.large_output = {"enabled": False}`. Whether it applies to custom tools: not found in the source.
5. A custom tool raises a permission request of kind `custom-tool` (class `PermissionRequestCustomTool` with `tool_name`). The product's handler refuses everything today. To allow one tool, the handler must allow that kind and name. Or set `skip_permission=True` on the tool (main README; field seen in `tools.py`).
6. MCP servers (Model Context Protocol, a standard for tool servers) can be configured in 2.0.1 as a local process or a remote HTTP/SSE address (`MCPStdioServerConfig`, `MCPHTTPServerConfig`). A remote one can take fixed headers, and the application can answer OAuth requests per session with a token (`on_auth_request`). Each MCP tool must also be named in the allowlist. Not tried.
7. Citations are experimental and thin in 2.0.1. The switch `inference.enable_citations` exists and the final answer event can carry `citations`. But a Python tool result cannot hand over "citable sources": `ToolResult` has no such field. The first report's open point 7 is answered: it exists, it is experimental, and for a custom tool the source of 2.0.1 gives no way to feed it.
8. The runtime has a hook for every model request (`models.request_handler`, `copilot_request_handler.py`). An application could use it to watch, change or answer model calls. That is a possible place for a response cache. It is not documented as one.
9. Events give what feedback and cost records need: token counts and cache tokens (`assistant.usage`), tool name and arguments (`tool.execution_start`), tool result (`tool.execution_complete`). There is no event or call for a user's rating of an answer. Feedback must live in the application's own database.
10. The runtime is downloaded on first use from GitHub releases unless it is already present (`_cli_download.py`). The project's Dockerfile already pre-downloads it and sets `COPILOT_SKIP_CLI_DOWNLOAD=1` (I saw the lines by Grep, not the whole file). So this is not a new request for the first build.

## 1. Tools that the application defines

### How a tool is defined (seen in the source of 2.0.1: `tools.py`)

- `define_tool(name, description=..., handler=..., params_type=..., skip_permission=..., ...)` returns a `Tool` dataclass. It can also be used as a decorator `@define_tool(description=...)`.
- Parameters come from a Pydantic model: `ptype.model_json_schema()` becomes the JSON schema that the model sees. A bad argument is checked with `model_validate`; a failure returns "Invalid tool arguments:" plus the list of problems to the model (this is shown to the model, on purpose: comment "Highlight input validation problems to the LLM").
- Handler forms that the code detects: no parameter; one `ToolInvocation`; one Pydantic model; or two (`params, invocation`).
- Fields of `Tool` (tools.py): `name`, `description`, `handler`, `parameters`, `overrides_built_in_tool`, `skip_permission`, `defer`, `metadata`, `is_terminal`, `namespace` (experimental), `idempotent`.
  - `idempotent`: "declares that repeating a call with the same arguments has no additional effect... as is true of any tool without side effects"; it "does not affect permission checks". A read-only tool should set it. The runtime "may use this to decide that a call whose outcome was lost can be safely repeated".
  - `is_terminal`: a successful call ends the turn.
  - `defer`: "auto" or "never"; whether the tool may be loaded lazily through tool search.
- A tool name that clashes with a built-in tool is an error unless `overrides_built_in_tool=True` (docstring of `define_tool`).

### How tools are given to a session, in the mode "empty"

- `CopilotClient.create_session(tools={"definitions": [tool], "available_tools": [...]})` and the same on `resume_session` (client.py, `SessionToolOptions`).
- `_require_available_tools_for_empty_mode` (`_mode.py`) raises if `available_tools` is None in the mode "empty". The error text says empty mode "requires every session to explicitly opt into the tools it wants".
- The `create_session` docstring for `tools.available_tools`: it "Applies to the full merged tool catalog including built-in tools, MCP tools, and custom tools... Custom tool names must be explicitly included or they will be hidden from the model."
- The form of the names: `ToolSet` (`_mode.py`) builds entries with a source prefix: `builtin:bash`, `mcp:*`, `custom:my_tool`. Its docstring: tool class "is determined by the runtime at registration time". A bare name is not rejected by `_validate_tool_filter_list` (only a bare `"*"` is). Whether the runtime accepts a bare name or needs `custom:name` for a custom tool: not found in the source. Use `ToolSet().add_custom("name")` or the string `"custom:name"`, which the source documents.
- On resume the definitions must be given again. `resume_session` says: `tools.definitions`, "An empty list replaces the tools previously registered for this session with none; None leaves them unchanged." The handlers are Python functions in the process, so they cannot be stored on disk. `agent.py` already gives `tools=self._tools()` on every resume, so one place covers both calls.
- `session.set_tools(tools)` (session.py) can replace the tools of a live session. It is marked experimental. The product disconnects after each action, so it is not needed.

### What the function receives (seen: `session.py` `_execute_tool_and_respond`, `tools.py` `ToolInvocation`)

- `ToolInvocation` has: `session_id`, `tool_call_id`, `tool_name`, `arguments`, plus experimental `agent_id` and `request_id`. It is built from the runtime's request in `_execute_tool_and_respond`.
- So the function knows the session. In this product the session id is the conversation id (`agent.py`: `session_id=conversation_id`). The tool can read the conversation row and the user from the application's database. The SDK has no field for a user. Another way: build the `Tool` per call with a closure that holds the user (the product already builds the tool list on every resume, so the list could be built with the user inside). This is inference; both ways are possible in the code.
- Also: the tool runs inside the backend process (inference: `session.py` runs the handler with `asyncio.create_task`). It uses the backend's own database connection and identity. This is the identity question of Researcher 2.

### What it may return

- A `str`, `None`, a `ToolResult`, or any value that `json.dumps` can handle (with Pydantic models, dates, `Decimal`, `UUID`, enums, sets). `_normalize_result` in `tools.py`. A value that cannot be turned into JSON raises `TypeError`, which becomes the generic failure text.
- `ToolResult` fields: `text_result_for_llm`, `result_type` ("success", "failure", "rejected", "denied", "timeout"), `error`, `binary_results_for_llm`, `session_log`, `tool_telemetry`, `tool_references`.
- Images and other binary data: `ToolBinaryResult(data=<base64 string>, mime_type=..., type="image" | "resource", description=...)`. Sent on as `binaryResultsForLlm`. Whether the Anthropic provider shows an image from a tool result to the model: not found in the source.
- Exceptions: any exception inside the function is turned into a failure with the fixed text above; the real message goes in `error` (and to the runtime as the error). The model does not see it. Good for hiding SQL errors; bad for debugging unless the application logs it.
- A handler that returns `None` through the raw path gets "Tool returned no result." (`_execute_tool_and_respond`). `define_tool` itself returns an empty success for `None`.

### Limit on the size of a result

- seen: `LargeToolOutputConfig` (session.py, around line 1766): "When a tool produces output exceeding the configured size, the output is written to a temp file and a reference is returned to the model instead of the full payload." Fields: `enabled` (default True), `max_size_bytes` ("Uses the runtime's configured threshold when unset (20480 bytes by default)"), `output_directory` ("Defaults to the OS temp directory"). It is set by `tools={"large_output": {...}}`.
- Effect in the mode "empty": the model has no built-in file reader (the isolated list holds no read tool, see section 9). So an output over 20480 bytes could become a reference that the model cannot open. This is inference. The first report guessed the same (section 6, "tool results"). Two ways: keep results small (a size check inside the tool), or set `enabled` False. Not tried.
- Whether the limit applies to a tool that the application defines: not found in the source. `ToolResultExpanded` has a field `skip_large_output_processing` in `_generated/rpc.py`, but a Python `ToolResult` has no such field.
- Another limit: a request to the model that is too large gives a session error code `request_too_large` (main branch / release v2.0.8 notes only, not in 2.0.1).

### `skip_permission` and the kind of permission request

- `Tool.skip_permission` is sent as `skipPermission` (`session.py` `_tool_to_wire_definition`). The docstring in `define_tool`: "the tool can execute without a permission prompt". The README of the main branch says the same.
- Without it, a custom tool raises a permission request of kind `custom-tool`: class `PermissionRequestCustomTool` in `_generated/session_events.py` ("Custom tool invocation permission request") with `tool_name`, `tool_description`, `args`, `skip_permission`, `tool_call_id`, `managed_approval_required`. The union `PermissionRequest` also has kinds: shell, write, read, mcp, url, memory, hook, extension-management, workflow, extension-permission-access, extension-env-access.
- The handler gets `(request, invocation)`; `invocation` has `session_id`. It can return `PermissionDecisionApproveOnce()` or `PermissionDecisionReject(feedback=...)` (`copilot.rpc`). Any other result type: `PermissionNoResult`, which means "do not answer" and is for hosts with another client.
- Allowing only named tools, in a handler (inference from these types):
  - allow when `isinstance(request, PermissionRequestCustomTool) and request.tool_name in ALLOWED`, refuse everything else.
  - `PermissionRequestCustomTool` is in `copilot.session_events`. It is not imported in `agent.py` today.
- Also seen: `PermissionHandler.approve_all` refuses to run when managed settings are on. The product does not use it.
- An MCP tool raises kind `mcp` (`PermissionRequestMcp`), not `custom-tool`.
- A second control: the hook `on_pre_tool_use` (see section 3) can answer "allow", "deny" or "ask" before the permission step.

### What would change in `backend/app/agent.py` to give the agent one read-only tool

This is a list of places, not code. All inference from the source; not tried.

1. Imports: `define_tool` and `ToolSet` from `copilot`; `PermissionRequestCustomTool` from `copilot.session_events`; a Pydantic model for the arguments.
2. A function for the tool that does the read (in a new module without SDK types, so the rule "only `agent.py` imports the SDK" still holds: the function takes plain arguments and returns a string, and `agent.py` wraps it with `define_tool`).
3. `Agent._tools()`: it returns `{"definitions": [tool], "available_tools": ToolSet().add_custom("<name>")}` (or the list `["custom:<name>"]`). The method is used by both `create_session` and `resume_session`, so one edit covers both.
4. `_refuse_every_permission`: allow the request of kind `custom-tool` with the one name; refuse the rest. Its comment ("The sessions have no tools") then must change.
5. `_history_from`: it already skips an assistant message without text ("An answer that was only a request for a tool has no text"), so history reading needs no change for tool calls (I read the code, not tested).
6. `_produce_pieces`: it ignores events that are not reasoning, text, error or idle. Tool events pass by without a change. If the UI should show "searching...", add a branch on `TOOL_EXECUTION_START`.
7. A setting for the tool's limits (folder, result size), read from `Settings`, because the project rule is "no hard-coded configuration values".
8. `docs/architecture.md` must change in the same task (project rule).
9. The silent-answer timeout `answer_wait_seconds` counts time between events. A slow tool must send nothing for less than that time. Not found whether the runtime sends progress events while a tool runs (`tool.execution_progress` exists; release v2.0.3 notes say a tool can report progress through an experimental `reportProgress`, so that is probably not in 2.0.1).

## 2. Servers of the Model Context Protocol (MCP)

- Configuration (seen: `session.py` `MCPStdioServerConfig`, `MCPHTTPServerConfig`; `client.py` `_mcp_servers_to_wire`, `SessionMcpOptions`):
  - `mcp={"servers": {"<name>": {...}}}` on `create_session` and `resume_session`.
  - Local process: `command`, `args`, `env`, `working_directory` (sent as `cwd`), `timeout` in milliseconds, `tools` list ("[] means none. '*' means all").
  - Remote: `type` "http" or "sse", `url`, `headers` (fixed strings), `timeout`, `tools`.
  - Other options: `disabled_servers`, `oauth_token_storage` ("persistent" or "in-memory"), `auth_client_id_metadata_url`, `on_auth_request`, `enable_apps` (experimental MCP Apps).
- Sign-in:
  - Fixed headers are the simple form (for example a key). The product would put such a secret in the application's secret list.
  - OAuth: the runtime sends an event `mcp.oauth_required`; the session calls the application's `on_auth_request(request, context)`; the handler can return a token (`accessToken`, `tokenType`, `expiresIn`), cancel, or hand back to the runtime to refresh. The context holds `sessionId` (session.py `McpAuthContext`). So the application can give a token for the conversation's user. This is how a per-user token could reach an MCP server. Not tried.
  - Event `mcp.headers_refresh_required` ("Dynamic headers refresh request for a remote MCP server") exists in the event list. I did not find the Python handler that answers it in `session.py`: not found in the source.
  - `_mode.py`: in the mode "empty", `mcpOAuthTokenStorage` defaults to "in-memory" (function `_mcp_oauth_token_storage_default`). That shows the mode was designed with MCP in mind.
- Works in the mode "empty"? The options are not switched off by `_mode.py`. But the tools of an MCP server must be in the allowlist: the Python README (main branch) says "MCP tools registered from `mcp.servers` are exposed to the runtime as `<server-key>-<tool-name>`" and to use `ToolSet().add_mcp("<server-key>-<tool-name>")` or the form `mcp:<server-key>-<tool-name>`. With `available_tools=[]` the MCP tools are hidden. Whether config files for MCP are read from disk in the mode "empty": `enable_config_discovery` has no default in `_mode.py`; the runtime decides; not found in the source.
- Permission: kind `mcp`. Release v2.0.2 notes (main branch only): "Read-only tools from non-built-in MCP servers go through the permission handler."
- A local MCP server is a child process of the runtime. In the container the command (for example `npx` or `dotnet`) must exist in the image. Inference.
- Hook `on_pre_mcp_tool_call` (session.py `PreMcpToolCallHookInput`, with `serverName`, `toolName`, `arguments`) can set the `_meta` that goes with each MCP call. `send(client_turn_id=...)` is copied "into `_meta["com.github.copilot/turnId"]` on every MCP `tools/call`" (send docstring). That is a way to pass a request id to a server. Inference.
- The runtime also has built-in MCP servers (a GitHub one: `github.mcp`, `GitHubMcpToolConfig`). The product sets `github={"capi": {"enabled": False}}` and an empty allowlist. I did not check that the built-in servers stay off; the allowlist should hide their tools (docstring: it "Applies to the full merged tool catalog").

## 3. Citations, memory, hooks

### Citations (experimental)

- Switch: `inference.enable_citations` (client.py docstring: "**Experimental.** Enables native model citations for supported providers.") sent as `enableCitations`.
- Output: `AssistantMessageData.citations` of type `Citations` (`_generated/session_events.py`): `sources` (id, provider, path, title, url) and `spans` (start index, end index, references with `cited_text` and a location by character, block or page). Every class is marked "Experimental: this type is part of an experimental API and may change or be removed."
- `CitationProvider` enum: "anthropic" ("Citation produced by an Anthropic (Claude) model response"), "openai", "client" ("Citation synthesized client-side by the runtime from tool output"). So the Anthropic provider is named in the types.
- Input: `CitableSource` (id, content, path, title, url): "A source supplied by a tool that should be made available to the model as citable content." It appears in `ToolExecutionCompleteResult.citable_sources`. The Python `ToolResult` (tools.py) has no such field, and `tool_result_to_external_tool_text_result_for_llm` builds an `ExternalToolTextResultForLlm`, which has no citable-source field either (`_generated/rpc.py`). So in 2.0.1, from Python, a custom tool cannot give citable sources. Possible only for other tool kinds (MCP, built-in). I did not find how those feed it: not found in the source.
- Does it work with the product's key and the Anthropic provider? The enum names Anthropic, but no code path in the Python package says that BYOK is covered. Not found in the source. Not tried.
- The product already has a simpler way to show sources: the application's own tool can record which document it read (the tool runs in the application), and `tool.execution_start` gives the arguments. The first report said the same (section 5, "sources taken from the tool log").

### Memory

- `MemoryConfiguration` (session.py): `enabled`, `mode` ("system-prompt" default, or "user-prompt", experimental), `store_memory` (an async callback; experimental).
- Mode "empty": `_memory_default` returns `{"enabled": False}`; the README (main branch) says the same.
- `store_memory` comment: the runtime "validates the memory, filters secrets and requests approval, then awaits this callback"; "While set, the runtime retrieves no memories and `vote_memory` is unavailable, so supply recall yourself, for example through `system_message`." `StoredMemory` has `session_id`, `subject`, `fact`, `citations`, `reason`. It needs `enabled` True and is "unsupported for cloud sessions".
- So memory in 2.0.1 is a tool that the model calls to store a fact, with a callback where the application stores it. The application must do the recall. The permission kind is `memory` (`PermissionRequestMemory`). This is the "memory the agent writes by itself" of Researcher 3: it needs an approval step in the handler. Does it work with the Anthropic provider? Not found in the source; the code does not depend on the provider. Not tried. Releases v2.0.8 and v2.0.2 (main branch only) mention memory changes, among them "Copilot Memory is unavailable when the session is signed out of GitHub" (v2.0.9-preview.0). That sentence is about the built-in memory of GitHub. Which memory backends need a GitHub sign-in: not found in the source.

### Hooks

- `hooks={"handlers": {...}}` (client.py `SessionHookOptions`, session.py `SessionHooks`). A hook is an application function that the runtime calls at a point of the turn. Seen hooks: `on_pre_tool_use`, `on_pre_mcp_tool_call`, `on_post_tool_use`, `on_post_tool_use_failure`, `on_user_prompt_submitted`, `on_user_prompt_transformed`, `on_session_start`, `on_session_end`, `on_error_occurred`, `on_agent_stop`, `on_subagent_start`, `on_subagent_stop`. In the mode "empty" file hooks are off (`_enable_file_hooks_default`), but callback hooks given by the application are not touched by `_mode.py`.
- What they can do (session.py types):
  - `PreToolUseHookOutput`: `permissionDecision` ("allow", "deny", "ask"), `permissionDecisionReason`, `modifiedArgs`, `additionalContext`. The input has `sessionId`, `toolName`, `toolArgs`, `workingDirectory`. This is the place to check a path or a query before a tool runs, and to log it with the session id.
  - `PostToolUseHookOutput`: `modifiedResult`, `additionalContext`.
  - `UserPromptSubmittedHookOutput`: `modifiedPrompt`, `additionalContext`, and `decision: "block"` with `reason`. Docstring: "no model turn runs, no user message is recorded, and the session emits an ephemeral `session.warning`". This is a place for an input guard. A new feature for a later round.
  - `SessionStartHookOutput`: `additionalContext`, `modifiedConfig`.
- These work with any provider as far as the source shows: they are called by the runtime around the tool and prompt steps. Not tried.

## 4. A store for the session files other than the local disk (`session_fs_provider.py`)

- What it is (seen): a client-level option `session_fs` (`SessionFsConfig`: `initial_working_directory`, `session_state_path`, `conventions` "posix" or "windows", optional `capabilities` `sqlite`, `binary`, `read_file_range`). With it, the runtime does not use the disk for session state and files. It calls the application's provider for each file operation. `_validate_session_fs_config` requires the first three fields.
- What an application writes: a subclass of `SessionFsProvider` with ten async methods: `read_file`, `write_file`, `append_file`, `exists`, `stat`, `mkdir`, `readdir`, `readdir_with_types`, `rm`, `rename`. It raises Python exceptions (`ENOENT` maps to a "not found" code). Its factory `state={"create_session_fs_provider": lambda session: Provider(...)}` is called once per session and is required when `session_fs` is set (`create_session` raises a ValueError otherwise).
- Optional extras: `SessionFsBinaryProvider` (exact bytes; the limit constant `_MAX_BINARY_BYTES` is about 48 MB: `(64 MiB - 1024) // 4 * 3`), `SessionFsReadFileRangeProvider`, and `SessionFsSqliteProvider` (the runtime keeps a small SQLite database per session; the provider must run SQL for it). If a capability is declared and the class is missing, `create_session` raises.
- Mode "empty": `_require_storage_for_empty_mode` accepts `base_directory`, `session_fs`, or a TCP connection. The comment: "Empty mode needs explicit per-tenant storage and won't fall back to ~/.copilot." The product uses `base_directory`.
- What it would give the product: the conversation text could be stored in Azure Blob Storage or in a database instead of an Azure Files share, if the application writes those ten methods. That removes the share, its lock questions, and the one-replica limit, but the application then owns correctness (appends, renames, whether a write is atomic). This is inference. The interface is simple; the semantics (what the runtime expects from `rename` and `append_file` under load) are not in the Python source: not found. The first report (Azure deployment research, section on session files) already treats the share as the risk.
- The statement in the docstring of `SessionFsWriteFailure`: raise it "only when the failed write changed its target". The runtime thus tracks partial writes.
- Release notes mention many fixes for session filesystem providers after 2.0.1 (v2.0.2, v2.0.5, v2.0.6 notes, main branch only). Treat the feature as new.

## 5. `entra.py`

- What it is (seen): "Experimental host-owned Microsoft Entra acquisition". A host (an application such as a desktop app) can give the runtime a callback `token_provider` that returns an Entra identity or a token for a resource. `CopilotClient(entra=EntraAuthOptions(..., token_provider=...))`. The runtime asks through the request `entraToken.getToken`. Fields: `mats_app_name`, `one_auth_application_id` (names from Microsoft's own sign-in libraries). The client checks the runtime supports it and raises if not (`client.py`, around lines 6008 to 6041).
- What it is for: signing in to Microsoft services by the runtime's built-in sign-in (the runtime's own accounts, for example Microsoft-hosted model access and MCP sign-in windows; the v2.0.9-preview.1 notes say "Entra sign-in windows for MCP servers now show the server name"). It is not the way to authenticate to a BYOK model provider. For that, the code has `bearer_token_provider` in `NamedProviderConfig` ("Per-request callback that resolves a bearer token on demand for a BYOK provider (for example via Azure Managed Identity). The Copilot SDK takes no identity dependency: supply a callback backed by your own identity library.", session.py, marked experimental).
- Not for this product: the product's provider is the Anthropic API with a key. Entra matters later if the model is reached through an Azure service that accepts a managed-identity token. Whether Claude on that route is a provider type in 2.0.1: the types are "openai", "azure", "anthropic", "google", "winml" only. Claude through Foundry would need `base_url` plus the right type: not found in the source.
  - Added by the main agent on 2026-12-07, to prevent a wrong reading of the line above. The address itself can be set: `NamedProviderConfig` in `session.py` (line 1979) has the field `base_url`, and also `headers`, `bearer_token` and the callback `bearer_token_provider`, which returns a token for each request. The product already sets `base_url` from its configuration, with the type "anthropic" (`backend/app/agent.py`, the method `_inference`). So pointing the SDK at a gateway in front of the model is a change of one setting. What is not found is only which provider type fits Claude on Foundry. Not tried: whether a gateway passes on the streamed interface of the model provider unchanged.

## 6. Events about use

Seen in `_generated/session_events.py` (class names given). The application receives events with `session.on(handler)` (agent.py does it) and can read stored ones with `session.get_events()` (agent.py `read_history` does it).

| Event (`SessionEventType`) | Data class | Useful fields |
|---|---|---|
| `assistant.usage` | `AssistantUsageData` | `model`, `input_tokens`, `output_tokens`, `reasoning_tokens`, `cache_read_tokens`, `cache_write_tokens`, `cache_expires_at`, `duration`, `time_to_first_token`, `finish_reason`, `is_byok`, `byok_kind`, `provider`, `response_model`, `request_body_bytes`, `cost` (experimental), `api_call_id` |
| `prompt_cache_break` | `PromptCacheBreakData` | `primary_reason`, `contributing_reasons`, `frontier_tokens`, `survived_tokens`, `shortfall_tokens`, `retention_ratio` ("A detected loss of a previously cached prompt prefix") |
| `model.call_finished` / `model.call_failure` / `model.call_start` | `ModelCallFinishedData` | `outcome`, `dispatch_duration`, `turn_id` |
| `tool.execution_start` | `ToolExecutionStartData` | `tool_name`, `tool_call_id`, `arguments`, `mcp_server_name`, `mcp_tool_name`, `read_only` |
| `tool.execution_complete` | `ToolExecutionCompleteData` | `success`, `tool_call_id`, `error`, `result` (content, `binary_results_for_llm`, `citable_sources`), `tool_telemetry`, `model`, `turn_id` |
| `assistant.message` | `AssistantMessageData` | `content`, `message_id`, `model`, `output_tokens`, `tool_requests`, `reasoning_text`, `citations`, `request_id`, `turn_id` |
| `user.message` | `UserMessageData` | `content`, `transformed_content`, `attachments`, `turn_id`, `source` |
| `session.usage_info` | `SessionUsageInfoData` | `current_tokens`, `token_limit`, `messages_length`, `system_tokens`, `tool_definitions_tokens` |
| `session.shutdown` | `SessionShutdownData` | `model_metrics`, `total_api_duration`, `conversation_tokens`, `tool_definitions_tokens`, `events_file_size_bytes` |
| `session.compaction_*` | (not read) | compaction of long histories |
| `permission.requested` / `permission.completed` | (not read) | what the tool asked and what was decided |
| `session.error` | `SessionErrorData` | `message`, `status_code` (agent.py uses both) |

- What an application can store from these, for feedback or a cache (inference): token counts and cache tokens per answer (cost, and proof that prompt caching works: `cache_read_tokens` and `cache_write_tokens`); the tool name and arguments (which document was read); the model name; the turn id that ties a user message, tool calls and the answer together.
- "Documents that were read": there is no event for it by name. It is the pair of `tool.execution_start` (arguments) and `tool.execution_complete` of the application's own read tool. If the application owns the tool, it can also write its own record directly.
- Prompt caching: `assistant.usage` has `cache_read_tokens`, `cache_write_tokens`, `cache_expires_at` and several fields starting with an underscore that are marked "Internal: this field is an internal SDK API". Whether the Anthropic provider fills them for BYOK: not found in the source; `byok_kind` exists. This matters to Researcher 3 (the product's runtime sets the markers; the report asked for proof).
- Rating of answers: not found in the source. I searched `session_events.py` and `rpc.py` for "thumbs", "rating", "feedback". "feedback" appears only for permission and plan-mode answers. So user feedback is the application's job (table plus a link to the `message_id` of `assistant.message` and the conversation id).
- Not all events are saved in the session files (some are "ephemeral", for example the `session.warning` named in the hook docstring). Which events `get_events()` returns: not found in the source.

## 7. Images and files in a message

- `session.send(prompt, attachments=[...])` (session.py `send`, `Attachment` union). Forms (seen, session.py lines 326 to 381):
  - `FileAttachment`: `{"type": "file", "path": "<path on the machine of the runtime>", "displayName"?}`. The Python README of the main branch shows an image file passed this way ("The SDK supports image attachments via the `attachments` parameter").
  - `BlobAttachment`: `{"type": "blob", "data": "<base64>", "mimeType": "image/png", "displayName"?}`. The class comment: "Inline base64-encoded content attachment (e.g. images)."
  - `DirectoryAttachment`, `SelectionAttachment` (text of a file range), `ExtensionContextAttachment`.
  - A link (URL) as an attachment: not found. A URL is only text in the prompt.
- Stored form: `user.message` events carry `attachments`; `AttachmentBlob` has `asset_id`, `byte_length`, `data`, `omitted_reason`. `OmittedBinaryOmittedReason` (seen): `too_large` ("Bytes exceeded the session's inline size limit"), `asset_unavailable`, `unsupported_format` ("The image format or MIME label is not accepted by the model"). The size number: not found in the source. It is in the runtime.
- Depends on the model: yes. The runtime keeps model capabilities, and `inference.capabilities` (`ModelCapabilitiesOverride`) can override `supports.vision`, `limits.vision.max_prompt_image_size`, `max_prompt_images`, `supported_media_types` (rpc.py). Whether Haiku 5.5 on the Anthropic route is known to support images: not found in the source. For a BYOK model the application may have to declare it. Inference.
- Whether it depends on the provider: `UserMessageData` has `supported_native_document_mime_types` and `native_document_path_fallback_paths`. This suggests documents (for example PDF) go natively to providers that support them and by a file path to others. The rule: not found in the source (runtime).
- In the mode "empty" a file attachment by path: whether the runtime reads the file at once (it needs the file to exist on the container's disk) or the model must read it with a tool: not found in the source. A blob needs no disk, so it is the safer form for an upload feature. Inference.
- Release notes, main branch only: v2.0.5 "Pathless blob attachments are saved to the session files directory and referenced by path" and "Blob attachments can now be saved to the session files directory when the model can't receive them natively"; one line in v2.0.5 reads the other way ("Binary blob attachments without a path are no longer saved as session files"); v2.0.2 "Inline image blobs are labelled as inline images"; v2.0.8 "SDK PDF blob attachments could be dropped or sent as the wrong file type". So blobs and PDF changed after 2.0.1. The tool summarized these, so the wording may be off. Any upload feature should be tested on the pinned version, and the newer notes read as "these were bugs or changes".
- The pinned version also sends one `ModelCapabilitiesOverride` only if the application gives it.

## 8. Agent definitions

- Custom agents (seen: `CustomAgentConfig` in session.py; `_convert_custom_agent_to_wire_format` in client.py): `agents={"definitions": [{"name", "prompt", "description", "display_name", "tools", "mcp_servers", "infer", "skills", "model", "model_policy", "reasoning_effort", "hooks"}], "selected": "<name>", "default": {"excluded_tools": [...]}}`. `selected` is "Agent to use for the session". Per-agent `tools` is a list of tool names the agent can use. Per-agent `model` falls back to the parent "unless model_policy is 'required'". So in the code each team could have its own agent definition: one entry per team with its own prompt, tool list and MCP servers. The application builds the list on every create and resume (the product already does this for the system prompt). Not tried; whether the allowlist `available_tools` at session level must also contain the tools of the chosen agent: not found in the source.
- A separate path for a team prompt that needs no agent definition: `system_message` (the product's own, mode "replace") can be built per team on every resume (`agent.py` `_system_message`). That is the simplest team difference. Inference.
- System message modes (session.py, `SystemMessageConfig`): "append" (runtime prompt plus content), "replace" (only the caller's text; the docstring says: "Removes all SDK guardrails including security restrictions."), "customize" (change named sections: preamble, identity, tone, tool_efficiency, environment_context, code_change_rules, guidelines, safety, tool_instructions, custom_instructions, runtime_instructions, last_instructions; actions replace, remove, append, prepend, preserve, or a callback). `_mode.py` `_system_message_for_mode`: in the mode "empty" it removes `environment_context` unless the caller sets it; "replace" is passed through untouched.
- Instruction files that the runtime reads by itself (seen: `rpc.py` `SessionUpdateInstructionOptions`): `on_demand_discovery` is described as "Whether to discover custom instructions on demand after successful file views (AGENTS.md / CLAUDE.md / .github/copilot-instructions.md surfacing)". `skip_custom_instructions` is "Whether to skip loading custom instruction sources". `organization_text` is "Organization-level custom instructions to inject into the system prompt". `instructions.directories` are "discovery-only instruction roots".
  - Mode "empty" (`_mode.py`): `skipCustomInstructions` defaults to True (sent in `_post_create_options_patch`), `enable_on_demand_instruction_discovery` defaults False. So the runtime does not read `AGENTS.md` files by itself. Good for this product.
  - The system message mode "replace" would also leave out the section `custom_instructions`. Inference.
  - `organization_text` is a real option, but with "replace" it is not clear that it is applied. Not found in the source.
- Skills (a skill is a folder with `SKILL.md`, loaded when needed):
  - Off in the mode "empty" (`_enable_skills_default` returns False; `_post_create_options_patch` sets `includedBuiltinSkills` to `[]`).
  - Turn on with `skills={"enabled": True, "directories": [...]}` or a provider object (`SkillProvider` protocol: `list_skills()` and `read_skill(name)`; experimental; "Providers are ephemeral and must be supplied again when resuming"). The runtime limit for `SKILL.md` text from a provider: "The runtime enforces a 1 MiB UTF-8 byte limit" (`_SkillProviderReadResult` in rpc.py). A descriptor has `name`, `description`, `directory` (supporting files), `disable_model_invocation`, `user_invocable`.
  - The README of the main branch shows `tools={"available_tools": []}, skills={"enabled": True, "provider": MemorySkills()}` with the mode "empty". So skills work with an empty allowlist (main branch README; the 2.0.1 code has the same option types). The built-in tool `skill` is in `BUILTIN_TOOLS_ISOLATED` (`_mode.py`). Which tool the model uses to open a skill when the allowlist is empty: not found in the source. This is the path that the first report's section 6 (the table of ways to give knowledge) calls "skill"; the question there was "the model needs a tool to open other files". The provider's `directory` field says the runtime "lists the folder's files for the model through the session's filesystem", and the model then needs a reader. Not tried.
  - The first report cites a measurement (Vercel) in which skills were less reliable than a short index in the prompt (79% against 100%, and skills not loaded in 56% of cases, vendor self-test). That is outside this file's scope.
- What is switched off in the mode "empty" (`_mode.py`, all seen):
  - required: `available_tools`, and storage (`base_directory`, `session_fs`, or TCP).
  - `environment_context` removed from the system message.
  - Session telemetry off (`enableSessionTelemetry` False).
  - Embedding retrieval off (`skipEmbeddingRetrieval` True) and embedding cache in memory.
  - Memory disabled; on-demand instruction discovery off; file hooks off; host git operations off; cross-session store off (`enableSessionStore` False); skills off; experimental mode off; `customAgentsLocalOnly` True; MCP OAuth tokens in memory.
  - Patch sent after create: `skipCustomInstructions` True, `git.coauthorEnabled` False, `manageScheduleEnabled` False, `plugins.installed` empty, `includedBuiltinSkills` empty.
  - Not switched off by the mode: the allowlist is the one gate for tools; built-in agents (`agents.included_builtin_agents` can be set to `[]`: "An empty list disables all built-in subagents"); and `infinite_sessions` (see section 11).
- `custom_agents_local_only` ("local discovery only"): custom agents are found only from local sources, not from the account. For an application the definitions come from `agents.definitions`.

## 9. The built-in tools of the runtime

- Which exist: the Python package does not list them. The only list is `BUILTIN_TOOLS_ISOLATED` in `_mode.py`: `ask_user`, `task_complete`, `exit_plan_mode`, `task`, `read_agent`, `write_agent`, `list_agents`, `send_inbox`, `context_board`, `skill`. Its comment: tools that "operate only within a single session — no host FS access outside the session, no cross-session state, no host environment access, no network. Safe to enable in `mode="empty"` scenarios". "Contract: tools in this set MUST NOT be extended... to read or write state outside the session boundary."
- Other names that appear in the code and comments: `builtin:bash`, `builtin:*`, `view`, `create`, `edit`, `str_replace`, `apply_patch` (docstrings and release notes), a built-in `tool_search_tool`, and the permission kinds shell, write, read, url, memory. `rpc.py` mentions that a session "restricted to, say, `view`" would lose a fallback. A complete list with search and fetch tools: not found in the source (it is inside the runtime). The release notes of v2.0.8 (main branch only) mention a `lexical_code_search` tool offered "by default" in online sessions, as a deferred tool.
- On in the mode "empty": none by default. The product passes an empty allowlist, so no built-in tool is offered to the model. `create_session` requires the allowlist, so there is no default-on set.
- Limit to one folder: the Python package has no option for "only this folder" on the built-in file tools. The facts found: `working_directory` for the session; `filesystem.additional_directories`; `filesystem.trust_working_directory` ("session" or "user"); `permissions.sandbox` (`SandboxConfig`, "applied when the session is constructed, before MCP servers start"); hook `on_pre_tool_use` (the way to check a path: the first report found the same advice in the documentation); a permission handler that checks `PermissionRequestRead` paths (the request types have a path field; I did not read them). Whether `sandbox` can limit the folder: not read in detail; not found in the source.
- Recommended by the first report: write the read tools in the application (list, search, read) and check the path inside. Nothing in the 2.0.1 source argues against it. Their own tools also give the source list for citations (section 3) and the audit record.

## 10. `canvas.py`

- What a canvas is (seen: `canvas.py`): an experimental surface where a host (an application with a window) declares "canvases" (`CanvasDeclaration`: `id`, `display_name`, `description`, `input_schema`, `actions`). The model sees them in a catalog and can open one and call its actions (tool names `open_canvas`, `invoke_canvas_action`, `list_canvas_capabilities` appear in `rpc.py` and the handler docstring). The application supplies a `CanvasHandler` with `on_open` (returns `status`, `title`, `url` for a web-rendered canvas), `on_close`, `on_action` (the return value goes to the model "as the `invoke_canvas_action` tool result"; it can be text and images in tool-result form).
- Is it for documents that the agent writes and the user sees? Partly. It is a panel in the host's interface that the agent can drive (open a view, call actions such as "show this table" or "update this form"). The host decides what is shown (it returns a URL to a page it serves). It does not store documents; the application would store them. Events: `session.canvas.opened`, `session.canvas.closed`, `session.canvas.recorded`, `session.canvas.removed`. Inference from the types: a canvas can be the way for an agent to show a draft report in a side panel, but the frontend must build the panel and a server must serve the page. Nothing in the SDK does that.
- Canvas needs `canvases={"definitions": [...], "handler": ..., "request_renderer": ...}` on the session; the mode "empty" does not switch it off (not in `_mode.py`). Whether canvas tools must be in the allowlist: not found in the source.
- Release notes (main branch only) say canvas IDs changed to `session:SESSION_ID:NAME` in v2.0.7 and that Python canvas actions can return a `ToolResult` since v2.0.2. So the canvas surface changes fast. Treat it as unstable in 2.0.1.

## 11. The working directory of a session and its files

- Seen: `create_session(working_directory=...)` and `resume_session(working_directory=...)` set the session's working directory (`payload["workingDirectory"]`). The client-level `working_directory` is not allowed with the in-process runtime ("rejects per-client `working_directory` and `env`", `for_inprocess` docstring: "set working directories on individual sessions"). `agent.py` does not set it. What the working directory is then: not found in the source (the runtime decides; probably the process directory; inference).
- The session's own files: the session state is under the client's `base_directory` ("Base directory for Copilot data (session state, config, etc.). Sets the `COPILOT_HOME`"; `agent.py` uses `session_directory`). `session.workspace_path` is "Path to the session workspace directory when infinite sessions are enabled. Contains checkpoints/, plan.md, and files/ subdirectories. None if infinite sessions are disabled." `InfiniteSessionConfig.enabled` defaults to True per its comment. So by default each conversation has a workspace folder with a `files/` subfolder, inside the base directory. The product does not read `workspace_path`.
- Where files written by the agent would land: the product gives the agent no write tool, so none are written. If one were added, the application's own tool decides. Other writers in the code: generated images ("Images go under the session-state directory's `images` folder", `ImageGenerationConfig.save_to_disk`, experimental, and "BYOK is not supported"), large tool output (OS temp directory by default, `output_directory` can be set), and in later releases blob attachments (release notes of v2.0.5, main branch only).
- One folder per conversation: it already exists as the session folder. For a folder of the application's choice per conversation, pass `working_directory=<folder>` in both `create_session` and `resume_session` (inference; resume must repeat it: the docstring of `resume_session` lists `working_directory` as an option). Then a path check in the application's tool or in `on_pre_tool_use` keeps access inside that folder. `filesystem.trust_working_directory` and `additional_directories` change what the runtime may touch. Not tried.
- Do not rely on `session_fs` for this: it moves the session state; the working directory is a separate option (`SessionFsConfig.initial_working_directory` is the starting directory in that case).

## Differences between 2.0.1 and the newest release, for these points

Sources: the releases page and the GitHub API list, `microsoft/copilot-sdk`, fetched 2026-12-07 through a tool that summarizes (so details may be off). Dates are the `published_at` values the tool gave; the tool wrote the year of v2.0.3 as 2025, which is a slip (the neighbors are 2026-11-25). Label: main branch / release notes only, not seen in the source of 2.0.1.

- Releases: v2.0.1 on 2026-11-18; v2.0.2 on 2026-11-24; v2.0.3 on 2026-11-25; v2.0.4 on 2026-11-27; v2.0.5 on 2026-12-01; v2.0.6 on 2026-12-02; v2.0.7 on 2026-12-03; v2.0.8 on 2026-12-04; v2.0.9-preview.1 on 2026-12-04. The newest stable the tool showed is v2.0.8. A runtime build 1.0.122 was published 2026-12-06 as an unstable asset-only build. The pinned package holds runtime 1.0.114 (`_cli_version.py`). The first report said that the CHANGELOG file does not record 2.0.2 to 2.0.8; the release pages do carry notes, so the notes exist but only on the releases page.
- v2.0.1's own notes: only model selection (GPT-6.2 models), and old import paths of the Node package. Nothing on tools, MCP, citations, memory, hooks, skills, attachments, canvas or Entra.
- Notes that touch this file's points, by version (from the tool's summary):
  - v2.0.2: client-defined tools "called without a required argument now fail with an error that names the missing arguments"; MCP prompt and resource calls work right after session creation; read-only tools from non-built-in MCP servers go through the permission handler; experimental topic-based cloud memory; inline image blobs labelled; Python canvas actions can return a `ToolResult`; in empty mode, no git probes when host git operations are off.
  - v2.0.3: experimental `reportProgress` for a tool (`tool.execution_progress`); per-server `deferTools` for MCP; an opt-in host callback to pre-check permission requests; images in `ask_user` answers.
  - v2.0.4: extension launch needs approval; "State notes are placed in a stable prompt prefix on Anthropic and Responses requests when the experiment is enabled" (a prompt-cache point).
  - v2.0.5: blob attachments saved to the session files directory when the model cannot take them; hook flag `hooks.enableHostHooks`; assisted permissions.
  - v2.0.6: `sessionDirectoryTool` (off by default; runs tools in another directory); lazy temporary storage for session filesystems; "Runtime instruction updates go into context without changing the prompt prefix" for Anthropic and OpenAI; Claude model names added.
  - v2.0.7: tool results can carry a sensitivity label (`sensitivityLabel`, experimental); the built-in task agent was removed ("Use general-purpose for delegation").
  - v2.0.8: `allowRequestRewrites` in the BYOK provider config; PDF blob fixes; `session.error` with `errorCode: "request_too_large"`; saved memories "presented to the agent as context, not instructions"; `lexical_code_search` offered by default as a deferred tool; `session.mcp.listTools` returns standard fields.
  - v2.0.9 (preview): the model sees MCP output schemas before calling tools; a new call for approving MCP sampling.
- What this means. Nothing in the notes says that custom tools, the allowlist, hooks or the permission kinds changed in an incompatible way after 2.0.1. Most of the later changes are fixes in features that are "experimental" in 2.0.1 (canvas, session filesystem, memory, citations, blob attachments, skills providers). So: features marked "Experimental" in the 2.0.1 source should not be built on without a test, and a test on 2.0.1 may show a bug that a later release fixed. Whether to move the pin is the owner's choice and is outside this file.

## Table: feature, in 2.0.1 or not, where in the source, what it needs

All rows are "seen in the source of 2.0.1" unless the last column says otherwise. All are "not tried".

| Feature | In 2.0.1? | Where in the source | What it needs |
|---|---|---|---|
| Custom tool (`define_tool`) | Yes | `tools.py` `define_tool`, `Tool`; `client.py` `SessionToolOptions.definitions` | The tool in `tools.definitions` and its name in `tools.available_tools` (as `custom:<name>`); a handler for kind `custom-tool` or `skip_permission=True` |
| Which conversation a tool serves | Yes | `tools.py` `ToolInvocation.session_id`; `session.py` `_execute_tool_and_respond` | The application maps session id to user. The product's session id equals the conversation id |
| Text or JSON result | Yes | `tools.py` `_normalize_result` | Keep it small; async function for a database |
| Image or binary result | Yes (types) | `tools.py` `ToolBinaryResult` | Base64 data and MIME type. Works with the Anthropic route: not found |
| Large output to a temp file | Yes | `session.py` `LargeToolOutputConfig`; `client.py` `tools.large_output` | Default 20480 bytes. In the mode "empty" the model cannot open the file. Applies to custom tools: not found |
| Permission kind of a custom tool | Yes | `_generated/session_events.py` `PermissionRequestCustomTool` | A handler that allows the named tools. The current one refuses all |
| MCP server, local process | Yes | `session.py` `MCPStdioServerConfig`; `client.py` `SessionMcpOptions.servers` | The command in the image; allowlist entry `mcp:<server>-<tool>` |
| MCP server, remote | Yes | `session.py` `MCPHTTPServerConfig` | URL, fixed headers, or `on_auth_request` for OAuth tokens; the network opening |
| MCP in the mode "empty" | Options not switched off | `_mode.py` (OAuth storage default) | The allowlist names its tools. Config-file discovery default: not found |
| Citations | Experimental | `client.py` `inference.enable_citations`; `_generated/session_events.py` `Citations`, `CitationProvider` | A provider that supports it. Custom tools cannot give citable sources in Python: `ToolResult` has no field. Anthropic BYOK: not found |
| Memory | Experimental; off in "empty" | `session.py` `MemoryConfiguration`, `StoredMemory`; `_mode.py` `_memory_default` | `memory={"enabled": True, "store_memory": callback}`; the application stores and recalls; approval in the permission handler (kind `memory`) |
| Hooks | Yes | `session.py` `SessionHooks` and the hook types | `hooks={"handlers": {...}}`. File hooks are off in "empty". Useful: `on_pre_tool_use`, `on_user_prompt_submitted` |
| Session filesystem provider | Yes (new) | `session_fs_provider.py`; `client.py` `session_fs`, `state.create_session_fs_provider` | Ten async methods; the factory; optional binary, range and SQLite classes |
| `entra.py` | Experimental | `entra.py`; `client.py` `entra=` | A host that signs in with Microsoft accounts. Not for the BYOK model key. A BYOK token callback is `bearer_token_provider` |
| Usage and tool events | Yes | `_generated/session_events.py` (table in section 6) | `session.on(handler)`; store in the application's database |
| Rating of an answer | No | searched `session_events.py` and `rpc.py` | Application's own table |
| Request handler for model calls | Yes | `copilot_request_handler.py`; `client.py` `models.request_handler` | An `httpx`-based subclass. A cache here is not documented |
| File or image attachment | Yes | `session.py` `Attachment`, `send` | Blob (base64) or file path; the model must accept the media type; size limit in the runtime: not found |
| Custom agents, per team | Yes | `session.py` `CustomAgentConfig`; `client.py` `agents.definitions`, `agents.selected` | Built by the application on every create and resume |
| System message: append, replace, customize | Yes | `session.py` `SystemMessageConfig`; `_mode.py` | The product uses "replace" |
| Runtime reads `AGENTS.md` and similar | Off in "empty" | `_mode.py` (`skipCustomInstructions` True); `rpc.py` `SessionUpdateInstructionOptions` | Nothing; leave off |
| Skills | Off in "empty"; types present | `session.py` `SkillProvider`; `_mode.py` `_enable_skills_default` | `skills={"enabled": True, ...}`; 1 MiB limit per `SKILL.md`; how the model opens it with an empty allowlist: not found |
| Built-in tools | Not listed in Python | `_mode.py` `BUILTIN_TOOLS_ISOLATED` (ten) | The allowlist. None offered today |
| Canvas | Experimental | `canvas.py`; `client.py` `canvases` | A handler, a renderer, a page served by the application; a frontend panel |
| Working directory per session | Yes | `client.py` `create_session(working_directory=...)` | Repeat on resume; a path check in the application |
| Session workspace folder | Yes (default on) | `session.py` `workspace_path`, `InfiniteSessionConfig` | Nothing; the product does not use it |
| Runtime download on first use | Yes | `_cli_download.py`, `_cli_version.py` (runtime 1.0.114) | Access to GitHub releases, or the pre-download the Dockerfile already does |

## What this means for this product

Choices for the next steps. I do not decide for the owner.

1. A first read-only tool, written by the application (the path the first report recommended).
   - Cost: the changes listed at the end of section 1. About one new function, one change in `_tools()`, one change in the permission handler, one setting, and the architecture file. No change in the frontend or the API contract needed for the tool itself. If the frontend should show "searching...", a new message type in the project's own stream format is needed.
   - The 2.0.1 source supports it as far as read. What is not known until tried: that the Anthropic route accepts the tool schema and that the small model calls the tool well.
   - Database: none for the tool itself. A table for a record of tool calls (conversation id, user id, tool name, arguments, time) is inference, for audit, and fits the events in section 6.
2. The same tool as an MCP server instead of a function.
   - Cost: one more process or service, a network opening for a remote one, and a sign-in method (fixed header, or OAuth through `on_auth_request`). Gain: a database tool can be shared with other products. In 2.0.1 an MCP tool raises permission kind `mcp`, and each tool name must be allowed. The source gives no reason to prefer it for a first build. Researcher 2 decides this for databases.
3. A user's identity in a tool. In 2.0.1 the tool function gets only the session id (and the closure option). Taking the user's own identity to a database ("on behalf of") is the application's work: look up the user for the conversation, get a token, call the database. The SDK does not help. For MCP, `on_auth_request` receives `sessionId`, so a per-conversation token is possible. Not tried.
4. Feedback and cache. The SDK has no rating feature. The ids to store with a rating are `conversation id` and the `message_id` of the `assistant.message` event (the product's `_history_from` drops the id today; it would have to keep it). The events in section 6 give the numbers for a cache decision. A cache of whole answers could sit in the application before the call (no SDK change), or in a request handler (`models.request_handler`; untested idea, with the risk that it sees every internal model call, not only user questions).
5. Session files on another store. Writing a `SessionFsProvider` is a real option for removing the Azure Files share, but the interface is new in the 2.x line and many fixes came after 2.0.1. Do not take it as a first step. The alternative is to keep the share and the single replica.
6. Per-team agents: `agents.definitions` plus `agents.selected`, or only a per-team `system_message`. The second needs no new SDK feature. A team's own tool list is a different `available_tools` per team.
7. Uploads: a blob attachment is the form that needs no disk. Needs a check that the model accepts the image type, a size limit set by the application (the runtime's limit is not in the source), and a place to keep the file if the user should see it again (the SDK stores only the message).
8. What would change in the product for the choices above: backend, `agent.py` (tools, permissions, per-team options, an extra event branch); contract of the API (only if new message types are shown, or if attachments are sent); database (a table for tool-call records, one for feedback, maybe the user-to-conversation lookup that the tool uses; the table `conversations` already has the user and the id); frontend (a tool-progress state, a rating button, an upload control).

## What can only be learned by trying

- Whether a custom tool named only in `available_tools` as `custom:<name>` appears to the model in the mode "empty", and whether a bare name works.
- What the model does with a tool result over 20480 bytes when it cannot read files; whether the limit applies to a custom tool.
- Whether a permission request of kind `custom-tool` reaches the product's handler on 2.0.1, and with which `tool_name`.
- Whether Haiku 5.5 calls a read tool well, how many calls per question, and the time one call adds against `answer_wait_seconds`.
- Whether citations return anything through the Anthropic provider with a key, and with which sources.
- Whether `assistant.usage` shows `cache_read_tokens` with the product's provider (proof that prompt caching works) and what `prompt_cache_break` says after a resume.
- Whether an MCP server in the mode "empty" starts, appears in the allowlist as `mcp:<server>-<tool>`, and signs in with a header or a token.
- Whether an image blob works with Haiku 5.5 and what size limit the runtime gives.
- Which events `get_events()` returns after resume (needed if feedback is tied to stored events).
- Whether a `SessionFsProvider` backed by blob storage or a database keeps a conversation intact across a resume and a restart.
- Whether `working_directory` per conversation has any effect when the agent has no file tools.

## Not found or not verified

Most important first.

1. The runtime's own rules, which are not in the Python package: the default size limit for inline images and files, the full list of built-in tool names, what a bare tool name in the allowlist means, how a file attachment path is read. I could not read the runtime (a downloaded binary).
2. Whether the large-output rule (20480 bytes, temp file) applies to a tool that the application defines.
3. Whether citations, memory and hooks work with the product's route (Anthropic type, own key). The code does not name the provider as a condition, apart from `CitationProvider.ANTHROPIC` and `byok_kind`. Nothing was run.
4. How a citable source can be given by a custom Python tool: no field found in `ToolResult` or `ExternalToolTextResultForLlm`. Other tool kinds: not found.
5. Whether built-in tools and MCP servers of the runtime stay off in the mode "empty" with an empty allowlist: the docstring says the allowlist applies to the whole catalog; not tried.
6. The default working directory of a session in the in-process runtime when none is given.
7. Whether the allowlist must also name the tools of a selected custom agent; how `skill` is opened with an empty allowlist.
8. `permissions.sandbox`: what `SandboxConfig` can limit (I did not read it).
9. Whether `models.request_handler` sees only the model's HTTP calls for the Anthropic route and can answer a request from a cache. I read the first 170 lines of the file only.
10. The Python handler for `mcp.headers_refresh_required`: not found in `session.py`.
11. The release notes were read through a summarizing tool, in parts of 100,000 characters, and the last 44,000 characters of the API list were not read (they cover releases older than v2.0.3 and the early v2.0.0 notes). The v2.0.8 notes were cut in the tool's view of the releases page. The `docs/` folder of the main branch was not read directly. The first report's statement that the CHANGELOG file has no entries for 2.0.2 to 2.0.8 was not rechecked; I only saw that the release pages have notes.
12. Which of the experimental items is likely to change shape: only the release notes give hints (many fixes since 2.0.1); the 2.0.1 source marks them "Experimental" but gives no dates.
13. Files I did not open at all: `host.py`, `provider_configuration.py`, `installation_confirmation.py`, `_diagnostics.py`, `_telemetry.py`, `_jsonrpc.py`, `_ffi_runtime_host.py`. They may hold facts for the later rounds (for example, telemetry settings). The `lifecycle_diagnostics.py` generated file was not read either.
