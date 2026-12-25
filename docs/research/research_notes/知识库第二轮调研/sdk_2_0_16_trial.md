# A trial of the newest Copilot SDK, 2.0.16, against the stand-in (2026-12-24)

This trial helps to choose whether the pin of `microsoft-copilot-sdk` moves from 2.0.1 to a newer version. Everything ran against the local stand-in for the model provider. No real model and no real key was used. It ran in the night of 2026-12-24, from about 01:30 to 02:00 US Eastern Time.

A sentence in this note says what was seen in a run. What was only read is marked "read, not run". "The earlier trial" is `sdk_2_0_1_tool_trial.md`. "The folder of the trial" is `sdk_newer_trial/` in the scratch space of the session. File names such as `question_3_limit.json` are files in its folder `output/`.

## The result in short

| Question | Result on 2.0.16 |
|---|---|
| 1. Versions | 15 stable versions came after 2.0.1, from 2.0.2 (2026-11-24) to 2.0.16 (2026-12-18). Each names a runtime of its own; 2.0.16 names 1.0.129. All are MIT. Many points are marked as breaking. None of those that were read touches what this project uses, and no test and no script had to change. |
| 2. The tests of the product | The same counts on both versions: 201 passed, 27 skipped, 3 left out. No test fails. `mypy` finds nothing. The run took 34 seconds in place of 138. |
| 3. `max_tool_turns` | It works. One turn is one request to the model, and not one tool call. At the limit the last calls still run, the runtime sends no further request, and the answer ends with an error. The model gets no chance to write a last answer. The conversation then takes a new message. |
| 4. The limit next to the hook | They do two different things and work together. The hook stops a single call and tells the model why. The limit ends the whole answer and tells the model nothing. The hook alone does not end an answer: a model that keeps asking goes on without end. |
| 5. The handler and an MCP server | The handler is now asked for each call of a read-only tool, with the kind `mcp`. A refusal holds. An error in the handler refuses too. The list of allowed tools still holds. A hook that answers "allow" still goes past the handler. |
| 6. The earlier results | They stay, with small differences in texts, fields and events. The cause of an error in a tool is still lost. A hook that fails still lets the call go on to the handler. The usage figures count as before, but "read from the cache" can now be missing where it was 0. |
| 7. Start and stop | A stop takes about 0.001 seconds. On 2.0.1 it took 1.01 to 1.03 seconds, in the same script. |
| 8. What leaves the machine | No sample showed a connection to another machine, with the proxy variables and without them. New: each request to the provider carries the id of the conversation in a header. |
| 9. The key | No file held the key after a normal run. When the text of a provider's error repeats the key, the runtime still writes it into `events.jsonl`, for the statuses 400 and 500, as 2.0.1 does. |

**What a move would give, cost and change.** It would give a limit that ends an answer which never stops asking for tools, a permission handler that is really asked about an MCP server, and a stop that takes no time, so the tests of the backend run four times faster. It would cost a larger runtime: the download grows from 104 MB to 177 MB, and the unpacked runtime from 181 MB to 255 MB, also in the container. The provider would also get the id of each conversation. And nothing here was tried with a real model or on Linux. `backend/app/agent.py` runs as it is, and no test has to change for the move itself; the pin, the lock file, the two rows in `docs/sources.md` and two comments that name 2.0.1 would change. To use the limit, `agent.py` must give it when it makes and when it resumes a conversation, and it must treat the error type `max_tool_turns` as its own case. Today it would say "The model provider failed: Reached maxToolTurns (2) before completing the request", which is wrong, because the provider did not fail. New tests would be needed for that. The two old weak points stay and still need the project's own code: the lost cause of an error in a tool, and the key in the session file.

## What was installed

- `microsoft-copilot-sdk` 2.0.16, from PyPI, one wheel of 1,460,921 bytes, SHA-256 `749e14f6dd9b8611abcd5c6cfcb9421e17c6e498779c0615687ac9ee3e9846cf`. The registry gives the license as `MIT`, the same as `docs/sources.md` records for 2.0.1. This was read before the install. 2.0.17 has only pre-releases (rc0 to rc6), so it was not taken.
- 62 other packages, in the versions of `backend/uv.lock`, with their checksums. `uv pip freeze` of the two environments differs in one line only: the SDK. So the new version needs no other package and no other version of a package (`installed.txt`).
- Every install took wheels only. The commands are in `install.sh` at the end of this note.
- The runtime 1.0.129, the one that SDK 2.0.16 names:

| | |
|---|---|
| Address | `https://github.com/github/copilot-cli/releases/download/v1.0.129/github-copilot-1.0.129-darwin-arm64.tgz` |
| Size | 177,179,561 bytes. Unpacked: 255 MB. The package of 1.0.114 is 104,397,451 bytes (its address was asked for the size only), and 181 MB unpacked |
| SHA-256 | `15b6fb2f3eb38460221dd00d6df40bf6ae4f2f05222039192127a0a698293d94`. The file `SHA256SUMS.txt` of the release names the same |
| What the SDK checks | It downloads `SHA256SUMS.txt` from the same release and compares the checksum of the package. It stops when they differ or when the package is not in the list. No signature is checked. Both files come from the same place, so this finds a broken download and not a replaced release (read in `_cli_download.py`, not run) |

- **Where the runtime lies.** The SDK takes the folder in the variable `COPILOT_CLI_EXTRACT_DIR`, and else a folder for each version in the cache folder of the home folder. This was read in the source before the download. The download ran with that variable and with a `HOME` in the folder of the trial. The place of the runtime that the project uses was listed before and after, with name, size, times and checksum of each file. The two lists are the same.
- **The license of the runtime.** `LICENSE.md` of the repository `github/copilot-cli` is the same file at the tags `v1.0.114` and `v1.0.129` and on `main`. Two things to know:
  - The release package of 1.0.129 holds a file `package/LICENSE.md`. `docs/sources.md` says of 1.0.114 that its package holds none. So for 1.0.129 the license no longer has to be inferred from the repository.
  - The two texts differ in one part, part 8. The copy in the package says that the use may need GitHub services, under GitHub's terms. The one in the repository speaks of services of GitHub, Microsoft and others. The parts about installing, running and passing on differ in white space only.
  - The SDK leaves `LICENSE.md` out when it unpacks the package (read in `_cli_download.py`). Part 2 of the license asks for a copy of it with each copy that is passed on. This matters only if the container image is given to others, and it is the same on 2.0.1.

## Method

- Machine: macOS 15.7.8 on arm64 (as the earlier note records it), Python 3.13.2, `uv` 0.13.10.
- The scripts of the earlier trial were copied. `custom_tool.py`, `questions_1_to_4.py`, `questions_5_to_7.py`, `questions_14_and_15.py`, `usage_with_cache.py`, `mcp_question_13.py` and `mcp_servers.py` ran unchanged. In `trial.py` two places changed, and neither was forced by the new version: the name of the output file, and the search for the key, which now covers the whole folder of the trial.
- **Each script ran on both versions, one after the other.** So a difference comes from the version and not from the day. 2.0.1 ran from the environment of the backend, which was only read, with a copy of its runtime in the folder of the trial. `compare.py` takes out ids, times and places and shows the rest. For three scripts the new run on 2.0.1 was also compared with the files of the earlier trial. The differences were times and the length of one path.
- Which SDK and which runtime a run really had was asked of the runtime itself: 2.0.16 with 1.0.129, and 2.0.1 with 1.0.114 (`which_version_new.json`, `which_version_old.json`).
- Different from the earlier trial:
  - Every program started through `env -i`, with `HOME` and `TMPDIR` in the folder of the trial from the start.
  - The working folder of a run is `work/` in the folder of the trial, and not `backend/`.
  - `product_agent.py` runs the product's own class `Agent`, unchanged, and not only a copy of its settings.
- The two MCP servers are those of the earlier trial. They were started from its folder. Their state went into the new folder.
- The stand-in asks for what the script says. So this trial shows what the runtime does, and not what a real model does.

## 1. Which versions

Dates are those of the upload to PyPI, in UTC. The runtime was read out of each wheel (`runtime_of_each_version.txt`). Every wheel says MIT. No stable version is yanked.

| Version | Date | Runtime | Points of the release notes that touch this project (read, not run, but where the last column says so) | Seen here |
|---|---|---|---|---|
| 2.0.1 | 2026-11-18 | 1.0.114 | The version of the product | yes |
| 2.0.2 | 2026-11-24 | 1.0.115 | Read-only tools of MCP servers go through the permission handler. A hook whose handler fails is answered with an error. Session errors carry the provider's error code and type, and the turn. A resumed session keeps the permissions that were granted for the rest of the session. A tool result can switch off the rule for large results by itself. | handler, hook, errors: yes |
| 2.0.3 | 2026-11-25 | 1.0.116 | A tool can report progress while it runs (experimental) | no |
| 2.0.4 | 2026-11-27 | 1.0.117 | `max_tool_turns`. The documentation now says that the input tokens include the tokens of the cache; the counting did not change | yes |
| 2.0.5 | 2026-12-01 | 1.0.118 | The count of tokens read from the cache is left out when the provider did not report it. The note names two OpenAI formats; it was also seen with the type "anthropic" | yes |
| 2.0.6 | 2026-12-02 | 1.0.119 | Instructions of the runtime are given to Anthropic models inside the conversation. Session errors have a code for an empty turn | no such text was in a request |
| 2.0.7 | 2026-12-03 | 1.0.120 | Fixes for a failed resume | no |
| 2.0.8 | 2026-12-04 | 1.0.121 | `allow_request_rewrites` for a provider of one's own: false stops the runtime from shortening a request | no |
| 2.0.9 | 2026-12-07 | 1.0.122 | Nothing found that touches the project | no |
| 2.0.10 | 2026-12-08 | 1.0.123 | The delay of one second at a stop is gone. Raw internal events of the model are no longer sent | yes |
| 2.0.11 | 2026-12-09 | 1.0.124 | The runtime uses the proxy that is saved in its settings | no |
| 2.0.12 | 2026-12-11 | 1.0.125 | An answer of an Anthropic model ends within a second after `message_stop`. MCP calls can be cancelled while they wait | no |
| 2.0.13 | 2026-12-14 | 1.0.126 | Nothing found that touches the project | no |
| 2.0.14 | 2026-12-15 | 1.0.127 | Nothing found that touches the project | no |
| 2.0.15 | 2026-12-16 | 1.0.128 | After a stream that broke off, the text that was kept is sent again as `assistant.message_delta` under a new message id. **A reader that only appends the pieces, as `agent.py` does, can show that text twice.** Lists of tools of MCP servers in the cache are checked again after a sign-in runs out | no |
| 2.0.16 | 2026-12-18 | 1.0.129 | Requests to a provider of one's own carry `X-Client-Session-Id`. Sessions with Anthropic models choose the lifetime of the prompt cache by themselves. `catalog_offer` cannot be the name of a tool | the header: yes |

Each release note is at `https://github.com/microsoft/copilot-sdk/releases/tag/v<version>`; the links are under "Sources". The notes are long lists. They were searched by words and read in the parts that matched, and not every line was read.

**Breaking points.** Many lines are marked "breaking". By their own text they are about: Rust, Go and .NET; the private interface of the runtime for Node.js; functions that the project does not use, such as canvases, extensions, task analytics and Microsoft Entra accounts. For Python, the lines that were found change the order of arguments in classes of the catalogue (2.0.14) and of decision options (2.0.9), and the callbacks of canvases (2.0.10). The project uses none of them. The change of the MCP permission in 2.0.2 is not marked as breaking, though it changes what an application sees.

## 2. The tests of the product

The same command on both versions, `product_checks.sh`: the settings of `backend/pyproject.toml`, no cache, no compiled files, the folder `backend/tests`. The tests of the scripts in `scripts/tests` do not touch the SDK and were left out.

| | 2.0.1 | 2.0.16 |
|---|---|---|
| Passed | 201 | 201 |
| Skipped | 27 | 27 |
| Left out (browser) | 3 | 3 |
| Failed | 0 | 0 |
| Seconds | 137.85 | 33.55 |
| `mypy` on `app` | no issue in 14 files | no issue in 14 files |
| `mypy` on `backend` and `scripts` | no issue in 46 files | no issue in 46 files |

The 27 skipped tests need a SQL Server and are the same tests in both runs. No test fails or behaves in another way but for the time: each stop of the runtime took one second before (question 7).

**Conversations that exist already** (`move_between_versions.*.json`; not one of the nine questions). 2.0.1 made a conversation. 2.0.16 read its history, sent the old messages to the model and went on. Then 2.0.1 went on again and read the messages that 2.0.16 had written. So a move, and a move back, kept this one short conversation. It held reasoning and no tool call.

## 3. The limit `max_tool_turns`

**Where it is set** (`question_3_limit.json`, the parts "where it is set"):

- In `create_session` and in `resume_session`, as `execution={"max_tool_turns": n}`.
- In `send`, as `max_tool_turns=n`. It wins over the value of the session: with 2 at the resume and 4 at `send`, the answer made 4 requests.
- Not in `CopilotClient` (read in the source).
- **The value is stored with the conversation.** A conversation that was made with 2, left, and resumed without the option still stopped at 2. So a setting must be given at each resume. By the source, leaving the option out or giving `None` sends nothing, so it cannot take an old value away.

**What happens at the limit.** The stand-in asked for one more call after each result, with a short text before each. Each conversation was made, left and resumed first, as the product does.

| Limit | Requests to the model | The function ran | How it ended | Text that the user would have |
|---|---|---|---|---|
| 1 | 1 | 1 time | error | "Look-up 1." |
| 3 | 3 | 3 times | error | "Look-up 1. Look-up 2. Look-up 3." |
| 0 | 0 | not at all | error | none |
| none | 41 (all that were planned) | 40 times | normal | all of it |
| 2, two calls in each answer | 2 | 4 times | error | "Look-up 1. Look-up 2." |

- **One turn is one request to the model, and not one tool call.** The last row shows it: four calls ran within a limit of two. A second try says the same: with a limit of 2, two calls in one answer and then a text ended well.
- **The last text needs a turn too.** Limit 2 with one call, one more call and then a text: error. Limit 3 with the same plan: a normal answer. So for N rounds of calls the limit must be N + 1.
- The calls of the last turn still run, and their results are stored. The model does not see them in this answer. The stand-in was sent no request that says that the limit is near or reached.
- The events at the end are `tool.execution_complete`, `assistant.turn_end`, `session.error`, `session.usage_checkpoint`, `assistant.idle`, `session.idle`. The error:

```
{"errorType": "max_tool_turns", "message": "Reached maxToolTurns (3) before completing the request", "originatingMessageId": "..."}
```

- It has no status code and no error code, so `errorType` is what tells it apart.
- **The next message works.** After a leave and a resume it was answered with one request. That request held the earlier calls with all their results, also the result of the last turn. The count begins anew with each message.
- A request that the provider refuses with status 529 and that the runtime repeats does not use up a turn: limit 1, two requests, a normal answer.

**Through the product's own class** (`product_agent.new.json`). `Agent` was given the tool and a limit of 2 from outside. A caller got the two pieces of text and then this error:

```
raised: ModelProviderError, status_code: null
"The model provider failed: Reached maxToolTurns (2) before completing the request"
```

The next message was answered. The history gave the user's message, then "Look-up 1. " and "Look-up 2. " as two messages of the assistant, then the next message and its answer.

## 4. The limit next to the hook

`questions_14_and_15.py` ran unchanged and gave what it gave on 2.0.1. `question_4_limit_and_hook.py` sets the two side by side. The hook refuses every call after the N-th, with the reason "The limit of 2 calls is reached. Answer now." The stand-in never obeys.

| Hook allows | `max_tool_turns` | Requests | The function ran | The hook was asked | End |
|---|---|---|---|---|---|
| 2 | none | 41 (all that were planned) | 2 | 40 | normal, only because the plan ended |
| only counts | 2 | 2 | 2 | 2 | error |
| 2 | 2 | 2 | 2 | 2 | error; the hook refused nothing |
| 2 | 3 | 3 | 2 | 3 | error; the third call was refused, and the model was not told |
| 2 | 5 | 5 | 2 | 5 | error; the model was told twice before |
| 4 | 2 | 2 | 2 | 2 | error; the hook refused nothing |
| 2, with three calls in each answer | 2 | 2 | 2 | 6 | error; the model was told once |

- Which acts first depends on the numbers only. The hook looks at each call. The limit is looked at before each request.
- From the hook the model gets, as the result of the call: "Denied by preToolUse hook: The limit of 2 calls is reached. Answer now." From the limit it gets nothing.
- **The hook alone does not end an answer.** A model that does not obey goes on asking, and each time costs a request.
- So the two fit together: the hook with N calls, so that the model can still write an answer with what it has, and `max_tool_turns` a little higher as the last stop. With one call in each answer, the model needs N turns for the calls, one in which a call is refused, and one for the text: N + 2. This was run with N = 2 and a model that answers after the refusal: with a limit of 4 the answer ended well, and with a limit of 3 it ended with the error.
- With three calls in one answer the hook was asked in order, and the refused call was stored first. The order of the results in the stored events is not the order of the calls.

## 5. The handler for permission requests and an MCP server

`mcp_question_13.py` ran unchanged on both versions, with both servers. `question_5_allowed_list.py` is new.

| Try, the same for both servers | 2.0.1 | 2.0.16 |
|---|---|---|
| The handler lets through | handler not asked; the tool ran | asked once; the tool ran |
| The handler refuses | not asked; **the tool ran** | asked once; "The user rejected this tool call. User feedback: The handler of the trial refuses this." |
| The handler raises an error | not asked; the tool ran | asked once; "Permission denied. The required approval was not received." |
| The hook fails, the handler refuses | not asked; **the tool ran** | asked once; refused |
| The hook says "allow", the handler refuses | not asked; the tool ran | **not asked; the tool ran** |
| The hook says "ask" | asked, kind `hook` | asked once, kind `hook` |
| Two calls in one answer | not asked | asked twice |
| A tool that is not in the list of allowed tools | "Tool '...' does not exist. ..."; not asked | the same |
| An empty list | no tool offered; a call gets "does not exist" | the same |

The request on 2.0.16, for the server `files`:

```
{"kind": "mcp", "serverName": "files", "toolName": "files-read_text_file", "toolTitle": "Read Text File",
 "args": {"path": "holidays.md"}, "readOnly": true, "toolCallId": "..."}
```

- `toolName` has the name of the server before it. In the second argument of the handler, under `prompt_request`, the same tool is called `read_text_file`, without it.
- The handler is also asked for a call with a wrong argument. The server finds the mistake only afterwards.
- A server that is killed and a resume gave what they gave on 2.0.1.
- `session.mcp.listTools` now gives the marks of each tool, such as `readOnlyHint`. On 2.0.1 it gave none.
- A tool that is not marked as read-only was not called. All tools that were called are marked read-only by their server.

## 6. The earlier results for a tool of the application

All four scripts ran unchanged. The differences are in `*.differences.txt`. What stayed:

- The five forms of the list of allowed tools give the same tools and the same results.
- **The cause of an error in a tool is still lost.** The model gets "Failed to execute `look_up_note` tool with arguments: ... due to error: Error: Tool execution failed". The cause is in no event and in no stored event. A function that returns a failure itself still hands the cause on.
- **A hook that fails still does not stop a call.** The handler is asked next. A hook that says "allow" still goes past the handler.
- A large result is still written to a file above 20,480 bytes.
- A resume, a slow tool, a stop during a tool, two calls in one answer and the hostile result gave the same.
- The usage figures count as before. The input tokens include the tokens of the cache: 1,000 + 300 + 70 gives 1,370.

What differs:

| What | 2.0.1 | 2.0.16 |
|---|---|---|
| A call with a missing argument | The handler is asked. Then "Invalid tool arguments: name: Field required" | **The handler is not asked.** "Invalid input: missing required arguments for tool 'look_up_note': name. Call the tool again with every required argument. Its parameters schema is: ..." |
| The handler raises an error: what the model gets | "Permission denied and could not request permission from user. Copilot needed the user's approval and no one could answer." | "Permission denied. The required approval was not received." |
| The second argument of the handler | | New: `request_id`, `host_auto_approval_allowed`, `can_accept_assisted_approval`, `requires_human_approval` |
| Tokens read from the cache, when the provider reports nothing about the cache | `cacheReadTokens` is 0 | **`cacheReadTokens` is missing**; `cacheWriteTokens` is still 0 |
| Fields of `assistant.usage` | | New: `attemptIndex`, `retryIndex`, `logicalRequestId`, `afterResume`, `resumeGeneration` |
| Live events | 18 of 54 events of one answer have the type `unknown`; one `commands.changed` | 2 of 38 are `unknown`; a new `session.usage_checkpoint` before `assistant.idle` |
| Stored events | `assistant.message` has no tokens | `assistant.message` has `outputTokens`; a new `session.usage_checkpoint` |
| `session.error` for an error of the provider | | New: `turnId` |

For task 4: a sum of the tokens must take a missing `cacheReadTokens` as "not reported" or as 0. A real answer of the provider reported both cache counts in the run of 2026-12-23, so the product may never see this.

**What the runtime sends to the provider** (`product_agent.*.json`, two messages through the product's own class). The body of each request is the same on both versions, but for the time in it. The headers differ:

| | 2.0.1 | 2.0.16 |
|---|---|---|
| `x-client-session-id` | not there | **the id of the conversation** |
| `user-agent` | `Anthropic/JS 0.94.0` | `copilot-agent-runtime/1.0.129` |
| `anthropic-beta` | `thinking-binding-controls-2026-08-01` | the same, and `mid-conversation-output-config-2026-07-01` |
| `x-stainless-...` | nine headers about the client | none |

The provider now sees that it is talked to by the Copilot runtime, and which requests belong to one conversation. The release note says that headers of one's own can be set; whether this one can be switched off was not tried. How the real provider answers to the new beta header was not tried.

## 7. Start and stop

Ten rounds in one process. Every second round made a conversation and answered one message before the stop. Seconds (`question_7_start_stop.*.json`):

| | 2.0.1 | 2.0.16 |
|---|---|---|
| Start, ten times | 0.003 to 0.011 | 0.001 to 0.002 |
| Stop, ten times | 1.007 to 1.026 | under 0.0005 |

The first start in a new process, three times: 0.011 to 0.073 on 2.0.1, and 0.016 to 0.032 on 2.0.16. The stop there took 1.012 to 1.018 and 0.001 (`question_7_first_start.*.log`). That a conversation is not lost by the fast stop is shown by the tests of the product that restart the agent. They pass.

## 8. What leaves the machine

- Every run that went through `trial.py` sampled the connections of the process and its children with `lsof`, and had a recorder in place of a proxy. No run on 2.0.16 showed an end of a connection outside 127.0.0.1, and the recorder got no request. The tests of the product, `mypy` and `question_7_first_start.py` were not sampled, and they have no recorder.
- `question_8_connections.py` looked longer: 15 seconds after the start, three conversations, one with a tool, and 30 more seconds. With the proxy variables: 191 samples. Without them, as in the product: 188 samples. Both saw only the connections to the stand-in. A sample can miss a connection that is shorter than the pause between two samples, about 0.2 seconds, and `lsof` does not show a question to a name server by its content.
- The runtime reports `"errorReporting": "enabled"` in its status, on both versions. What it would send, and when, was not found out. Nothing was seen.
- What it wrote into `home/`: one file, `Library/Application Support/Microsoft/DeveloperTools/deviceid`, 36 bytes, an id of the device. 2.0.1 does the same (`fresh_home.new.txt`, `fresh_home.old.txt`). The runtime took part in no other place of `home/`.
- What it wrote into the folder of the sessions: for each conversation `events.jsonl`, `workspace.yaml`, `checkpoints/index.md` and a lock file; a folder for locks; and for the MCP servers a cache with the lists of their tools, in `cache/mcp-tools/`. The same kinds of files as on 2.0.1.

## 9. The key

- Each run made a new key and searched the whole folder of the trial for it at the end, while the key was still known. After the normal runs no file held it.
- `question_9_key_in_errors.py` let the stand-in answer with an error, once with the key in its text and once without. It gave the same on both versions:

| Status | Text repeats the key | Requests | File with the key | Live events with the key |
|---|---|---|---|---|
| 400 | yes | 1 | `events.jsonl` | `model.call_failure`, `session.error` |
| 401 | yes | 3 | none | `model.call_failure` |
| 500 | yes | 6 | `events.jsonl` | `model.call_failure`, `session.error` |
| all three | no | the same | none | none |

- **So the new version does the same as the old one.** The line in the file, with the key taken out:

```
{"type":"session.error","data":{"errorType":"query","message":"400 The stand-in answers 400 on purpose. The key was [KEY].","statusCode":400,...}}
```

- For 401 the runtime writes a text of its own, without the text of the provider.
- The SDK has a list of secret values that it should take out of its logs, `client.rpc.secrets.add_filter_values`. **It did not help.** Without the variable `COPILOT_ENABLE_SECRET_FILTERING=true` it answers with an error. With the variable, and with the key in the list, the key was still in `events.jsonl` and in the live events, on both versions (`question_9_filter.*.json`). Only this one way of using it was tried.
- The conversations that held a key were deleted by the scripts. A last search for any text of the form of the made-up keys found none in the folder of the trial and none in the repository, and the control file was found (`search_for_keys.txt`).

## What the main agent checked

The main agent did not write the trial. It checked this note on 2026-12-24, before the note went into the repository.

- It ran four scripts again on the newer version, with the starts of the trial (`run.sh` and `product_checks.sh`):
  - `which_version.py`: the SDK 2.0.16 with the runtime 1.0.129, from the folder of the trial.
  - The tests of the backend: 201 passed, 27 skipped, 3 left out, in 33.48 seconds.
  - `question_3_limit.py`: every line of the short form of its output was the same as the agent's. So were the counts of requests and of calls at each limit, the error type `max_tool_turns`, and the next message that is answered.
  - `product_agent.py`: no difference from the agent's output after ids and times are taken out. The product's own class raised `ModelProviderError` with the text "The model provider failed: Reached maxToolTurns (2) before completing the request", and each request carried the header `x-client-session-id`.
  - `question_9_key_in_errors.py`: the same but for the seconds that the runtime waited between its tries. With the status 400 and 500, and the key in the text of the error, the file `events.jsonl` of the conversation held the made-up key. With 401 it did not. At the end no file of the trial held the key.
- It ran `state_at_the_end.sh` after its own runs: the runtime that the project uses is unchanged, by 186 lines of names, sizes, times and checksums; no file of `backend/.venv` and none of the earlier trial changed; no process of the trial was left.
- It read the installed metadata: `microsoft-copilot-sdk` 2.0.16 with the license expression "MIT", and 63 packages in the environment of the trial.
- It did not run the scripts of questions 4, 5, 6, 7 and 8 again, and it ran nothing on 2.0.1 again. It did not read the release notes, the source of the SDK or the license file inside the package of the runtime: what the note says about them is the trial agent's.
- The note held no path of a home folder and no user name, so no line was changed.

## What was not done or not verified

- No real model. So it is open how the real provider answers to the new headers, whether the new choice of the lifetime of the prompt cache changes the cost (the release note of 2.0.16 speaks of a price for one hour; the requests here carried the same cache marks as on 2.0.1), and how a real model behaves near a limit.
- No Linux and no container. The runtime for Linux was not downloaded. The size of the image was not measured.
- The browser tests, the tests against a SQL Server and the tests of the scripts did not run on the new version.
- A stream that breaks off in the middle was not tried. The release note of 2.0.15 says that text can then come twice.
- An MCP tool that can write was not called. The file tools of the SDK were tried only in question 15. The sandbox and `configure()` were not tried.
- The versions between 2.0.1 and 2.0.16 were not run.
- The release notes were searched by words and not read line by line.
- The move between versions was tried with one short conversation with no tool call in it.
- The comparison of times is one run for each version of the tests.

## Assumptions

- The newest version means the newest stable one, 2.0.16. 2.0.17 is a pre-release.
- "The tests of the backend" means the folder `backend/tests`.
- A copy of the runtime 1.0.114 in the folder of the trial may stand in for the original, so that no run on 2.0.1 could touch the original.
- The folder `servers/` of the trial is a link to the installed servers of the earlier trial.
- A second download of the release package, to read its size, its checksum and its license file, is within the brief. It lies in the folder of the trial, as do the 16 wheels that were opened to read which runtime they name.
- A run without the proxy variables is allowed, because the tests of the product run in the same way.

## The state at the end

`state_at_the_end.sh`: no process of the trial is left. The runtime that the project uses is unchanged. No file of `backend/.venv` and none of the earlier trial changed. In the repository only files under `docs/` changed during the trial, and two commits were made. All of it came from another party; this trial wrote nothing there.

## Sources

All read on 2026-12-24.

- The registry: https://pypi.org/pypi/microsoft-copilot-sdk/json
- The list of releases, with the text of each note: https://api.github.com/repos/microsoft/copilot-sdk/releases?per_page=100
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.1
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.2
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.3
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.4
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.5
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.6
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.7
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.8
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.9
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.10
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.11
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.12
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.13
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.14
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.15
  - https://github.com/microsoft/copilot-sdk/releases/tag/v2.0.16
- The change log of the repository, which has no entry for a version 2.0: https://raw.githubusercontent.com/microsoft/copilot-sdk/main/CHANGELOG.md
- The runtime: https://github.com/github/copilot-cli/releases/download/v1.0.129/github-copilot-1.0.129-darwin-arm64.tgz and `SHA256SUMS.txt` next to it
- The license of the runtime: https://raw.githubusercontent.com/github/copilot-cli/main/LICENSE.md, and the same file at the tags `v1.0.114` and `v1.0.129`
- The source of the SDK in the two installed packages: `_cli_download.py`, `_cli_version.py`, `client.py`, `session.py`, `tools.py`

## The scripts

These ran unchanged and are printed in the note of the earlier trial: `custom_tool.py`, `questions_1_to_4.py`, `questions_5_to_7.py`, `questions_14_and_15.py`, `usage_with_cache.py`, `mcp_question_13.py`, `mcp_servers.py`. All others follow in full. Three scripts (`question_3_limit.py`, `question_9_key_in_errors.py`, `product_agent.py`) got the line `if __name__ == "__main__":` after their run, so that another script could import them. `run.sh` got the variable `TRIAL_NO_PROXY` before question 8.

### `list_versions.py`

```python
"""Lists every version of the SDK after 2.0.1 from the saved answer of the registry."""
import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text())
info = data["info"]
for name in ("version", "license", "license_expression", "requires_dist", "requires_python", "yanked"):
    print(name, "=", info[name])
print([line for line in info["classifiers"] if "License" in line])
for version, files in sorted(data["releases"].items(), key=lambda item: item[1][0]["upload_time_iso_8601"] if item[1] else ""):
    for file in files:
        if file["upload_time_iso_8601"] >= "2026-11-2":
            if "rc" in version or "dev" in version:
                print("  pre-release", version, file["upload_time_iso_8601"][:16])
            else:
                print(version, file["upload_time_iso_8601"][:16], "yanked" if file["yanked"] else "", file["filename"], file["size"], file["digests"]["sha256"])
```

### `runtime_of_each_version.py`

```python
"""Reads out of each stable wheel after 2.0.1 which runtime it names. The wheel is not installed."""
import json
import re
import sys
import urllib.request
import zipfile
from pathlib import Path

folder = Path(sys.argv[1])
releases = json.loads((folder / "pypi_sdk.json").read_text())["releases"]
for version in ["2.0.1", *(f"2.0.{number}" for number in range(2, 17))]:
    file = releases[version][0]
    wheel = folder / "wheels" / file["filename"]
    if not wheel.exists():
        wheel.write_bytes(urllib.request.urlopen(file["url"]).read())
    with zipfile.ZipFile(wheel) as archive:
        text = archive.read("copilot/_cli_version.py").decode()
        metadata = archive.read(f"microsoft_copilot_sdk-{version}.dist-info/METADATA").decode()
    runtime = re.search(r'^CLI_VERSION.*"(.*)"', text, re.M).group(1)
    license_line = re.search(r"^License.*", metadata, re.M).group(0)
    print(version, file["upload_time_iso_8601"][:10], "runtime", runtime, "|", license_line)
```

### `install.sh`

```bash
#!/usr/bin/env bash
# Makes the environment of the trial and downloads the runtime of the new SDK into the folder of the trial.
#   install.sh <repository> <version of the SDK>
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
clean=(env -i "PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin" "HOME=$trial/home" "TMPDIR=$trial/tmp" "UV_CACHE_DIR=$trial/uv_cache" "PYTHONDONTWRITEBYTECODE=1")
cd "$trial"
# What the lock file of the backend names, without the SDK. --frozen: the lock file is only read.
"${clean[@]}" uv export --project "$1/backend" --frozen --no-emit-project --no-emit-package microsoft-copilot-sdk \
  --output-file "$trial/sources/requirements.txt" --quiet
"${clean[@]}" uv venv --python 3.13 --allow-existing "$trial/venv"
"${clean[@]}" uv pip install --python "$trial/venv/bin/python" --only-binary :all: --require-hashes -r "$trial/sources/requirements.txt"
"${clean[@]}" uv pip install --python "$trial/venv/bin/python" --only-binary :all: "microsoft-copilot-sdk==$2"
"${clean[@]}" uv pip freeze --python "$trial/venv/bin/python" > "$trial/output/installed.txt"
```

### `download_runtime.sh`

```bash
#!/usr/bin/env bash
# Downloads the runtime that the new SDK names. Both guards keep it in the folder of the trial:
# COPILOT_CLI_EXTRACT_DIR is the place, and HOME is a folder of the trial if the first were ignored.
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
cd "$trial"
mkdir -p "$trial/runtime"
/usr/bin/time -p env -i "PATH=/usr/bin:/bin:/usr/sbin" "HOME=$trial/home" "TMPDIR=$trial/tmp" PYTHONDONTWRITEBYTECODE=1 \
  "COPILOT_CLI_EXTRACT_DIR=$trial/runtime" \
  "$trial/venv/bin/python" -m copilot download-runtime --in-process
```

### `check_download.sh`

```bash
#!/usr/bin/env bash
# Fetches the release package and the list of checksums a second time, only to record size and checksum.
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
version="$1"
base="https://github.com/github/copilot-cli/releases/download/v$version"
asset="github-copilot-$version-darwin-arm64.tgz"
mkdir -p "$trial/sources/runtime_package"; cd "$trial/sources/runtime_package"
curl -sSL "$base/SHA256SUMS.txt" -o SHA256SUMS.txt
curl -sSL "$base/$asset" -o "$asset"
echo "$base/$asset"
grep "$asset" SHA256SUMS.txt
shasum -a 256 "$asset"; stat -f '%z bytes' "$asset"
echo "files in the package: $(tar tzf "$asset" | wc -l)"
echo "files with LICENSE or NOTICE in the name:"; tar tzf "$asset" | grep -iE 'licen[sc]e|notice' | grep -v node_modules | head
```

### `list_old_runtime.sh`

```bash
#!/usr/bin/env bash
# Lists the cache of the SDK in the real home folder: name, size, times and checksum of each file. Reads only.
cd "$1"
find . -exec stat -f '%N %z %m %c' {} + | sort
find . -type f -exec shasum -a 256 {} + | sort -k2
```

### `run.sh`

```bash
#!/usr/bin/env bash
# Runs one script of the trial with an almost empty environment.
#   run.sh <repository> <new|old> <name of the script without .py> [name of the output]
# "new" is the environment of the trial with the newest SDK. "old" is the environment of the
# backend with 2.0.1, read only, with a copy of its runtime in the folder of the trial.
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
repository="$1"; version="$2"; script="$3"; output="${4:-$3}"
if [[ "$version" == new ]]; then
  python="$trial/venv/bin/python"; runtime="$trial/runtime"
else
  python="$repository/backend/.venv/bin/python"; runtime="$trial/runtime_of_2_0_1"
fi
cd "$trial/work"
env -i PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin" HOME="$trial/home" TMPDIR="$trial/tmp" LANG=en_US.UTF-8 \
  UV_CACHE_DIR="$trial/uv_cache" PYTHONDONTWRITEBYTECODE=1 COPILOT_CLI_EXTRACT_DIR="$runtime" COPILOT_SKIP_CLI_DOWNLOAD=1 \
  TRIAL_NO_PROXY="${TRIAL_NO_PROXY:-}" PYTHONPATH="$trial/scripts:$repository/backend:$repository/backend/tests" TRIAL_OUTPUT="$output" \
  uv run --no-project --python "$python" python "$trial/scripts/$script.py" 2>&1 | tee "$trial/output/$output.log"
```

### `trial.py`

```python
"""What every script of the tool trial shares. Throwaway experiment. Not project code.

It cleans the environment, extends the project's stand-in for the model provider so
that it can ask for tools, starts the SDK as backend/app/agent.py does, and writes what
was seen to a file in output/.

Run a script from backend/:
  PYTHONPATH=tests uv run --no-sync python <script>
"""

import asyncio
import json
import os
import secrets
import subprocess
import tempfile
import threading
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from copilot import CopilotClient, RuntimeConnection
from copilot._cli_download import get_cache_dir
from copilot._cli_version import CLI_VERSION
from copilot.rpc import PermissionDecisionApproveOnce, PermissionDecisionReject
from model_stand_in import ModelStandIn, Plan

TRIAL = Path(__file__).resolve().parent.parent
KNOWLEDGE = TRIAL / "knowledge"
OUTSIDE = TRIAL / "outside"
SYSTEM_PROMPT = "You are the assistant of a trial."
LONGEST_WAIT_SECONDS = 60


# --- The environment -------------------------------------------------------------


def clean_environment(recorder_address: str) -> None:
    # The place of the installed runtime is taken before HOME changes.
    os.environ["COPILOT_CLI_EXTRACT_DIR"] = str(get_cache_dir(CLI_VERSION))
    os.environ["COPILOT_SKIP_CLI_DOWNLOAD"] = "1"
    for name in list(os.environ):
        if name.startswith("POC_") or name.lower().endswith("_proxy"):
            del os.environ[name]
    # Everything that the runtime writes by itself stays in the scratch folder.
    os.environ["HOME"] = str(TRIAL / "home")
    os.environ["TMPDIR"] = str(TRIAL / "tmp")
    tempfile.tempdir = None
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
        os.environ[name] = recorder_address
        os.environ[name.lower()] = recorder_address
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1"


class ProxyRecorder:
    """A proxy that writes down each request and lets none through."""

    def __init__(self) -> None:
        self.requests: list[str] = []
        recorder = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:
                return

            def refuse(self) -> None:
                recorder.requests.append(f"{self.command} {self.path}")
                self.send_response(403)
                self.send_header("Content-Length", "0")
                self.end_headers()

            do_CONNECT = do_GET = do_POST = do_HEAD = do_PUT = refuse

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = True
        self.address = f"http://127.0.0.1:{self._server.server_address[1]}"
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()


class ConnectionSampler:
    """Lists the network connections of this process and its children again and again.

    The runtime runs inside this process. A sample can miss a short connection.
    """

    def __init__(self) -> None:
        self.samples = 0
        self.seen: set[str] = set()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._sample, daemon=True)
        self._thread.start()

    def _sample(self) -> None:
        while not self._stop.is_set():
            pids = [os.getpid(), *children_of(os.getpid())]
            result = subprocess.run(
                ["lsof", "-a", "-i", "-n", "-P", "-p", ",".join(map(str, pids))],
                capture_output=True,
                text=True,
            )
            for line in result.stdout.splitlines()[1:]:
                self.seen.add(line.split()[8])
            self.samples += 1
            self._stop.wait(0.2)

    def stop(self) -> None:
        self._stop.set()
        self._thread.join()

    def outside(self) -> list[str]:
        # Every end of every connection that is not on this machine.
        ends = {end for name in self.seen for end in name.split("->")}
        return sorted(e for e in ends if not e.startswith(("127.0.0.1:", "localhost:")))


def children_of(pid: int) -> list[int]:
    result = subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True)
    children = [int(line) for line in result.stdout.split()]
    return children + [g for child in children for g in children_of(child)]


# --- The stand-in, with tool calls ------------------------------------------------


@dataclass
class ToolPlan(Plan):
    # Each entry is (name of the tool, arguments, id of the call).
    calls: list[tuple[str, dict[str, Any], str]] = field(default_factory=list)
    # The count of tokens at the start of the answer, as the provider reports it.
    usage: dict[str, int] = field(default_factory=lambda: {"input_tokens": 10, "output_tokens": 1})


class ToolStandIn(ModelStandIn):
    """The stand-in of the project, which can also ask for one or more tools."""

    def __init__(self) -> None:
        super().__init__()
        self._calls_made = 0

    def ask_for_tools(self, *calls: tuple[str, dict[str, Any]], text: str = "") -> ToolPlan:
        """The next answer asks for these tools, with a text before them when one is given."""
        numbered = []
        for name, arguments in calls:
            self._calls_made += 1
            numbered.append((name, arguments, f"toolu_trial_{self._calls_made}"))
        plan = ToolPlan(calls=numbered, pieces=[text] if text else [])
        self._add(plan)
        return plan

    def answer_with_usage(self, text: str, usage: dict[str, int]) -> None:
        self._add(ToolPlan(pieces=[text], usage=usage))

    def _handler_class(self) -> type[BaseHTTPRequestHandler]:
        base: Any = super()._handler_class()
        stand_in = self

        class Handler(base):  # type: ignore[misc]
            def _follow(self, plan: Plan) -> None:
                if not isinstance(plan, ToolPlan):
                    super()._follow(plan)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Connection", "close")
                self.end_headers()
                model = stand_in.message_requests()[-1].body.get("model")
                message = {
                    "id": "msg_stand_in", "type": "message", "role": "assistant",
                    "model": model, "content": [], "stop_reason": None,
                    "stop_sequence": None,
                    "usage": plan.usage,
                }
                self._send_event("message_start", {"type": "message_start", "message": message})
                for index, text in enumerate(plan.pieces):
                    self._send_event("content_block_start", {
                        "type": "content_block_start", "index": index,
                        "content_block": {"type": "text", "text": ""},
                    })
                    self._send_event("content_block_delta", {
                        "type": "content_block_delta", "index": index,
                        "delta": {"type": "text_delta", "text": text},
                    })
                    self._send_event("content_block_stop", {"type": "content_block_stop", "index": index})
                for index, (name, arguments, call_id) in enumerate(plan.calls, start=len(plan.pieces)):
                    block = {"type": "tool_use", "id": call_id, "name": name, "input": {}}
                    self._send_event("content_block_start", {
                        "type": "content_block_start", "index": index, "content_block": block,
                    })
                    self._send_event("content_block_delta", {
                        "type": "content_block_delta", "index": index,
                        "delta": {"type": "input_json_delta", "partial_json": json.dumps(arguments)},
                    })
                    self._send_event("content_block_stop", {"type": "content_block_stop", "index": index})
                self._send_event("message_delta", {
                    "type": "message_delta",
                    "delta": {
                        "stop_reason": "tool_use" if plan.calls else "end_turn",
                        "stop_sequence": None,
                    },
                    "usage": {"output_tokens": 7},
                })
                self._send_event("message_stop", {"type": "message_stop"})

        return Handler

    # What the runtime sent to the model.

    def offered_tools(self) -> list[str]:
        """The tools that the last request offered to the model."""
        return [tool["name"] for tool in self.message_requests()[-1].body.get("tools", [])]

    def tool_results(self) -> list[dict[str, Any]]:
        """The results of tools in the last message of the last request."""
        content = self.message_requests()[-1].body["messages"][-1]["content"]
        if isinstance(content, str):
            return []
        return [part for part in content if part["type"] == "tool_result"]


# --- The SDK, as the product uses it -----------------------------------------------


def let_through(request: Any, invocation: Any) -> Any:
    return PermissionDecisionApproveOnce()


def refuse(request: Any, invocation: Any) -> Any:
    return PermissionDecisionReject(feedback="The handler of the trial refuses this.")


def plain(value: Any) -> Any:
    """Any object of the SDK as plain JSON data."""
    if hasattr(value, "to_dict"):
        return value.to_dict()
    if isinstance(value, dict):
        return {key: plain(item) for key, item in value.items()}
    if isinstance(value, list | tuple):
        return [plain(item) for item in value]
    if isinstance(value, str | int | float | bool) or value is None:
        return value
    return str(value)


class Trial:
    def __init__(self, name: str, client: CopilotClient, stand_in: ToolStandIn, key: str) -> None:
        self.name = name
        self.client = client
        self.stand_in = stand_in
        self._key = key
        self.seen: dict[str, Any] = {}
        # Every permission request, in order, for the try that runs now.
        self.permission_requests: list[dict[str, Any]] = []

    def options(self, tools: dict[str, Any], handler: Any = let_through, **more: Any) -> dict[str, Any]:
        """The options of backend/app/agent.py, plus the ones that a question needs."""

        def record_and_decide(request: Any, invocation: Any) -> Any:
            self.permission_requests.append(
                {"request": plain(request), "invocation": plain(dict(invocation))}
            )
            return handler(request, invocation)

        provider = {
            "name": "provider",
            "type": "anthropic",
            "base_url": self.stand_in.address,
            "api_key": self._key,
        }
        return {
            "model": "claude-haiku-5-5",
            "system_message": {"mode": "replace", "content": SYSTEM_PROMPT},
            "permissions": {"on_request": record_and_decide, **more.pop("permissions", {})},
            "inference": {"default_provider": "provider", "providers": [provider]},
            "tools": tools,
            "github": {"capi": {"enabled": False}},
            "events": {"streaming": True},
            # The product sets no working directory. Here it is always the folder
            # of the made-up files, so that no tool starts in the repository.
            "working_directory": more.pop("working_directory", str(KNOWLEDGE)),
            **more,
        }

    async def new_session(self, options: dict[str, Any]) -> Any:
        """Makes a conversation, leaves it and resumes it, as the product does."""
        session_id = secrets.token_hex(16)
        session = await self.client.create_session(session_id=session_id, name=session_id, **options)
        await session.disconnect()
        return await self.client.resume_session(session_id, **options)

    async def send(self, session: Any, text: str = "Please help.") -> list[Any]:
        """Sends one message and returns the events until the session is idle."""
        events: list[Any] = []
        idle = asyncio.Event()
        loop = asyncio.get_running_loop()
        started = time.monotonic()

        def receive(event: Any) -> None:
            events.append((round(time.monotonic() - started, 2), event))
            if event.type.value == "session.idle":
                loop.call_soon_threadsafe(idle.set)

        stop_listening = session.on(receive)
        await session.send(text)
        await asyncio.wait_for(idle.wait(), LONGEST_WAIT_SECONDS)
        stop_listening()
        return events

    async def one_call(self, options: dict[str, Any], tool: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """One conversation in which the model asks for one tool and then answers."""
        self.permission_requests.clear()
        self.stand_in.ask_for_tools((tool, arguments))
        self.stand_in.answer("The answer of the stand-in.")
        session = await self.new_session(options)
        try:
            await self.send(session)
        finally:
            await session.disconnect()
        return {
            "the_model_asked_for": {tool: arguments},
            "tools_offered_to_the_model": self.stand_in.offered_tools(),
            "permission_requests": list(self.permission_requests),
            "the_model_got": self.stand_in.tool_results(),
        }

    def write(self) -> None:
        text = json.dumps(plain(self.seen), indent=1, ensure_ascii=False)
        text = text.replace(self._key, "[key removed]")
        # Changed: run.sh gives the name, so that a run on 2.0.1 has a file of its own.
        name = os.environ.get("TRIAL_OUTPUT", self.name)
        (TRIAL / "output" / f"{name}.json").write_text(text)
        print(f"wrote output/{name}.json")


@asynccontextmanager
async def trial(name: str) -> AsyncIterator[Trial]:
    recorder = ProxyRecorder()
    clean_environment(recorder.address)
    stand_in = ToolStandIn()
    if not stand_in.address.startswith("http://127.0.0.1:"):
        raise SystemExit("The provider address is not the stand-in.")
    stand_in.start()
    # A key made now. It is written to no file.
    key = "made-up-" + secrets.token_urlsafe(24)
    client = CopilotClient(
        mode="empty",
        runtime=RuntimeConnection.for_inprocess(base_directory=str(TRIAL / "sessions")),
        github={"use_logged_in_user": False},
    )
    this = Trial(name, client, stand_in, key)
    sampler = ConnectionSampler()
    # The control in second_round.py reads what these two have seen.
    this.recorder = recorder
    this.sampler = sampler
    await client.start()
    try:
        yield this
    finally:
        await client.stop()
        sampler.stop()
        recorder.stop()
        stand_in.stop()
        this.seen["what_left_the_machine"] = {
            "requests_at_the_proxy_recorder": recorder.requests,
            "samples_of_open_connections": sampler.samples,
            "ends_of_connections_outside_this_machine": sampler.outside(),
            "child_processes_left_at_the_end": children_of(os.getpid()),
        }
        # Any copy of the key in the files of the sessions is found here, while
        # the key is still known.
        this.seen["files_of_the_trial_that_hold_the_made_up_key"] = [
            str(file.relative_to(TRIAL))
            # Changed: the whole folder of the trial and not five folders of it.
            for file in TRIAL.rglob("*")
            if file.is_file() and key.encode() in file.read_bytes()
        ]
        this.write()
```

### `which_version.py`

```python
"""Which SDK and runtime a run of the trial really has."""
import asyncio
import os
import sys
from importlib.metadata import version

import copilot
from trial import plain, trial


async def main() -> None:
    async with trial("which_version") as t:
        t.seen["python"] = sys.version
        t.seen["sdk"] = version("microsoft-copilot-sdk")
        t.seen["place_of_the_sdk"] = copilot.__file__
        t.seen["place_of_the_runtime"] = os.environ["COPILOT_CLI_EXTRACT_DIR"]
        t.seen["status_of_the_runtime"] = plain(await t.client.get_status())
        t.seen["names_of_the_environment_variables"] = sorted(os.environ)


asyncio.run(main())
```

### `compare.py`

```python
"""Shows where two outputs of one script differ, after ids, times and places are taken out.

  compare.py <first file> <second file>
"""
import difflib
import json
import re
import sys
from pathlib import Path

CHANGING = [
    (r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "<uuid>"),
    (r"\b[0-9a-f]{32}\b", "<conversation>"),
    (r"\b[0-9a-f]{64}\b", "<hash>"),
    (r"\d{4}-\d\d-\d\dT[\d:.]+(Z|[+-]\d\d:\d\d)", "<time>"),
    (r"/(private/)?tmp/claude[^\"' ]*?/(tool_trial|sdk_newer_trial)", "<trial>"),
    (r"127\.0\.0\.1:\d+", "127.0.0.1:<port>"),
    (r"toolu_trial_\d+", "toolu_<n>"),
    (r"\d{10,13}", "<number of a time>"),
]


def lines(name: str) -> list[str]:
    text = json.dumps(json.loads(Path(name).read_text()), indent=1, ensure_ascii=False, sort_keys=True)
    for pattern, word in CHANGING:
        text = re.sub(pattern, word, text)
    return text.splitlines()


for line in difflib.unified_diff(lines(sys.argv[1]), lines(sys.argv[2]), "2.0.1", "2.0.16", lineterm="", n=2):
    print(line[:600])
```

### `product_checks.sh`

```bash
#!/usr/bin/env bash
# Runs the tests of the backend, or mypy, on the code of the repository. Writes nothing there.
#   product_checks.sh <repository> <new|old> <pytest|mypy> <name of the output> [more arguments]
# The browser tests are left out by the settings of the project. With no POC_TEST_DATABASE_SERVER
# the tests that need a SQL Server skip themselves.
set -uo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
repository="$1"; version="$2"; tool="$3"; output="$4"; shift 4
if [[ "$version" == new ]]; then
  python="$trial/venv/bin/python"; runtime="$trial/runtime"
else
  python="$repository/backend/.venv/bin/python"; runtime="$trial/runtime_of_2_0_1"
fi
if [[ "$tool" == pytest ]]; then
  arguments=(pytest -c "$repository/backend/pyproject.toml" --rootdir "$repository/backend" -p no:cacheprovider
    --basetemp "$trial/tmp/pytest_$version" -ra "$@" "$repository/backend/tests")
else
  arguments=(mypy --config-file "$repository/backend/pyproject.toml" --cache-dir "$trial/tmp/mypy_$version" "$@" app)
fi
if [[ "$tool" == pytest ]]; then cd "$trial/work"; else cd "$repository/backend"; fi
env -i PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin" HOME="$trial/home" TMPDIR="$trial/tmp" LANG=en_US.UTF-8 \
  UV_CACHE_DIR="$trial/uv_cache" PYTHONDONTWRITEBYTECODE=1 COPILOT_CLI_EXTRACT_DIR="$runtime" COPILOT_SKIP_CLI_DOWNLOAD=1 \
  uv run --no-project --python "$python" python -m "${arguments[@]}" 2>&1 | tee "$trial/output/$output.log"
```

### `question_3_limit.py`

```python
"""Question 3: the limit max_tool_turns. The stand-in asks for one more tool call after each result."""

import asyncio
from typing import Any

from copilot import ToolInvocation, ToolSet
from custom_tool import NOTES, LookUpNoteArguments, make_tool
from trial import Trial, plain, trial

from app.agent import _history_from

HOLIDAYS = ("look_up_note", {"name": "holidays"})
TRAVEL = ("look_up_note", {"name": "travel"})
# "No end" is this many answers with a call. A run that uses them all had no limit.
MANY = 40


def tools_that_count(ran: list[str]) -> dict[str, Any]:
    async def look_up(arguments: LookUpNoteArguments, invocation: ToolInvocation) -> str:
        ran.append(arguments.name)
        return NOTES[arguments.name]

    return {"definitions": [make_tool(look_up)], "available_tools": ToolSet().add_custom("look_up_note")}


def options_with(t: Trial, ran: list[str], limit: int | None) -> dict[str, Any]:
    more = {} if limit is None else {"execution": {"max_tool_turns": limit}}
    return t.options(tools_that_count(ran), **more)


def plan_calls_without_end(t: Trial, calls: tuple[Any, ...] = (HOLIDAYS,)) -> None:
    t.stand_in._plans.clear()
    for number in range(MANY):
        t.stand_in.ask_for_tools(*calls, text=f"Look-up {number + 1}. ")


def what_came(t: Trial, events: list[Any], requests_before: int, ran: list[str]) -> dict[str, Any]:
    types = [event.type.value for _, event in events]
    requests = t.stand_in.message_requests()[requests_before:]
    last = requests[-1].body if requests else {"messages": [None]}
    return {
        "requests_to_the_model": len(requests),
        "the_function_ran": len(ran),
        "ended_with": types[-1],
        "session_errors": [plain(e.data) for _, e in events if e.type.value == "session.error"],
        "text_that_the_user_would_get": "".join(
            e.data.delta_content for _, e in events if e.type.value == "assistant.message_delta"
        ),
        "types_of_the_last_ten_events": types[-10:],
        "data_of_the_events_at_the_end": [
            {e.type.value: plain(e.data)}
            for _, e in events[-6:]
            if e.type.value not in ("session.usage_checkpoint", "assistant.usage", "assistant.message")
        ],
        "last_request_offered_tools": [tool["name"] for tool in last.get("tools", [])],
        "last_request_tool_choice": last.get("tool_choice"),
        "last_request_last_message": last["messages"][-1],
    }


async def next_message(t: Trial, session_id: str, options: dict[str, Any]) -> dict[str, Any]:
    """The same conversation gets one more message, as the product sends it."""
    t.stand_in._plans.clear()
    t.stand_in.answer("Still here.")
    before = len(t.stand_in.message_requests())
    session = await t.client.resume_session(session_id, **options)
    events = await t.send(session, "Are you still there?")
    history = _history_from(await session.get_events())
    stored = await session.get_raw_events()
    await session.disconnect()
    return {
        **{
            key: value
            for key, value in what_came(t, events, before, []).items()
            if key in ("requests_to_the_model", "ended_with", "session_errors", "text_that_the_user_would_get")
        },
        "messages_of_its_request": t.stand_in.message_requests()[-1].body["messages"],
        "history_as_the_product_reads_it": [[m.role, m.text] for m in history],
        "stored_errors": [e["data"] for e in stored if e["type"] == "session.error"],
        "stored_events_that_name_the_limit": sorted({e["type"] for e in stored if "maxToolTurns" in str(e)}),
    }


async def the_product_way(t: Trial, limit: int | None, calls: tuple[Any, ...] = (HOLIDAYS,)) -> dict[str, Any]:
    """Make, leave, resume with the limit, send. Then one more message."""
    ran: list[str] = []
    options = options_with(t, ran, limit)
    plan_calls_without_end(t, calls)
    before = len(t.stand_in.message_requests())
    session = await t.new_session(options)
    events = await t.send(session)
    await session.disconnect()
    seen = what_came(t, events, before, ran)
    return {**seen, "the_next_message": await next_message(t, session.session_id, options)}


async def where_it_is_set(t: Trial) -> None:
    """The limit is 2 where it is given. How many requests does an answer without end make?"""
    ran: list[str] = []
    no, two = options_with(t, ran, None), options_with(t, ran, 2)
    for label, at_create, at_resume, at_send in (
        ("only at create, no leave", two, None, {}),
        ("only at create, then a leave and a resume without it", two, no, {}),
        ("only at the resume", no, two, {}),
        ("only at send", no, no, {"max_tool_turns": 2}),
        ("2 at the resume and 4 at send", no, two, {"max_tool_turns": 4}),
    ):
        ran.clear()
        plan_calls_without_end(t)
        before = len(t.stand_in.message_requests())
        session = await t.client.create_session(session_id=f"where-{len(t.seen)}-{before}", name="n", **at_create)
        if at_resume is not None:
            await session.disconnect()
            session = await t.client.resume_session(session.session_id, **at_resume)
        plain_send = session.send
        session.send = lambda text, more=at_send, send=plain_send: send(text, **more)
        events = await t.send(session)
        await session.disconnect()
        seen = what_came(t, events, before, ran)
        t.seen[f"where it is set: {label}"] = {
            key: seen[key] for key in ("requests_to_the_model", "the_function_ran", "ended_with", "session_errors")
        }


async def answers_that_end_in_time(t: Trial) -> None:
    for label, limit, answers in (
        ("limit 2, two calls in one answer, then text", 2, [[HOLIDAYS, TRAVEL]]),
        ("limit 3, one call, one call, then text", 3, [[HOLIDAYS], [TRAVEL]]),
        ("limit 2, one call, one call, then text", 2, [[HOLIDAYS], [TRAVEL]]),
    ):
        ran: list[str] = []
        t.stand_in._plans.clear()
        for calls in answers:
            t.stand_in.ask_for_tools(*calls)
        t.stand_in.answer("The answer.")
        before = len(t.stand_in.message_requests())
        session = await t.new_session(options_with(t, ran, limit))
        events = await t.send(session)
        await session.disconnect()
        seen = what_came(t, events, before, ran)
        t.seen[label] = {
            key: seen[key]
            for key in ("requests_to_the_model", "the_function_ran", "ended_with", "session_errors", "text_that_the_user_would_get")
        }
    t.stand_in._plans.clear()


async def one_failed_request(t: Trial) -> None:
    """The provider fails once and the runtime asks again. Does that use up a turn?"""
    ran: list[str] = []
    t.stand_in._plans.clear()
    t.stand_in.fail(529)
    t.stand_in.answer("The answer.")
    before = len(t.stand_in.message_requests())
    session = await t.new_session(options_with(t, ran, 1))
    events = await t.send(session)
    await session.disconnect()
    seen = what_came(t, events, before, ran)
    t.seen["limit 1, the first request fails with 529"] = {
        key: seen[key] for key in ("requests_to_the_model", "ended_with", "session_errors", "text_that_the_user_would_get")
    }
    t.stand_in._plans.clear()


async def main() -> None:
    async with trial("question_3_limit") as t:
        for limit in (1, 3, 0, None):
            print("limit", limit, flush=True)
            t.seen[f"limit {limit}, one call in each answer"] = await the_product_way(t, limit)
        print("two calls", flush=True)
        t.seen["limit 2, two calls in each answer"] = await the_product_way(t, 2, (HOLIDAYS, TRAVEL))
        await answers_that_end_in_time(t)
        print("where", flush=True)
        await where_it_is_set(t)
        await one_failed_request(t)


if __name__ == "__main__":
    asyncio.run(main())
```

### `short_question_3.py`

```python
"""One line for each part of output/question_3_limit.json."""
import json
import sys
from pathlib import Path

for label, seen in json.loads(Path(sys.argv[1]).read_text()).items():
    if not isinstance(seen, dict) or "ended_with" not in seen:
        print(label, seen)
        continue
    text = seen.get("text_that_the_user_would_get", "(not kept)")
    text = text if len(text) < 80 else f"{text[:24]}[...]{text[-24:]}"
    errors = [f"{e['errorType']}: {e['message']}" for e in seen["session_errors"]]
    print(f"{label} | requests {seen['requests_to_the_model']} | function ran {seen.get('the_function_ran')} | {seen['ended_with']} | text {text!r} | errors {errors}")
    if "the_next_message" in seen:
        following = seen["the_next_message"]
        print(f"    next message | requests {following['requests_to_the_model']} | text {following['text_that_the_user_would_get']!r} | errors {[e['errorType'] for e in following['session_errors']]} | messages sent {len(following['messages_of_its_request'])}")
```

### `question_4_limit_and_hook.py`

```python
"""Question 4: the hook that counts and stops calls next to max_tool_turns. Which acts first, what is the model told?"""

import asyncio
from typing import Any

from question_3_limit import HOLIDAYS, TRAVEL, options_with, plan_calls_without_end, what_came
from trial import Trial, trial


async def one_try(t: Trial, turns: int | None, calls_allowed: int | None, calls: tuple[Any, ...], rounds: int | None = None) -> dict[str, Any]:
    """With "rounds" the model obeys: it answers with a text after so many answers with calls."""
    ran: list[str] = []
    asked: list[str] = []

    def count_and_stop(hook_input: Any, invocation: Any) -> Any:
        asked.append(hook_input["toolName"])
        if calls_allowed is not None and len(asked) > calls_allowed:
            return {
                "permissionDecision": "deny",
                "permissionDecisionReason": f"The limit of {calls_allowed} calls is reached. Answer now.",
            }
        return None

    options = options_with(t, ran, turns)
    options["hooks"] = {"handlers": {"on_pre_tool_use": count_and_stop}}
    plan_calls_without_end(t, calls)
    if rounds is not None:
        del t.stand_in._plans[rounds:]
        t.stand_in.answer("The answer.")
    before = len(t.stand_in.message_requests())
    session = await t.new_session(options)
    events = await t.send(session)
    stored = await session.get_raw_events()
    await session.disconnect()
    seen = what_came(t, events, before, ran)
    return {
        "requests_to_the_model": seen["requests_to_the_model"],
        "the_hook_was_asked": len(asked),
        "the_function_ran": len(ran),
        "ended_with": seen["ended_with"],
        "session_errors": seen["session_errors"],
        "results_that_the_last_request_carried": [
            part["content"]
            for message in t.stand_in.message_requests()[-1].body["messages"]
            for part in message["content"]
            if part["type"] == "tool_result"
        ][:8],
        "results_that_are_stored": [
            (e["data"]["success"], (e["data"].get("result") or e["data"].get("error") or {}))
            for e in stored
            if e["type"] == "tool.execution_complete"
        ][:8],
    }


async def main() -> None:
    async with trial("question_4_limit_and_hook") as t:
        for label, turns, calls_allowed, calls in (
            ("hook 2, no max_tool_turns", None, 2, (HOLIDAYS,)),
            ("max_tool_turns 2, the hook only counts", 2, None, (HOLIDAYS,)),
            ("both 2", 2, 2, (HOLIDAYS,)),
            ("hook 2, max_tool_turns 3", 3, 2, (HOLIDAYS,)),
            ("hook 2, max_tool_turns 5", 5, 2, (HOLIDAYS,)),
            ("hook 4, max_tool_turns 2", 2, 4, (HOLIDAYS,)),
            ("hook 2, max_tool_turns 2, three calls in each answer", 2, 2, (HOLIDAYS, TRAVEL, HOLIDAYS)),
        ):
            t.seen[label] = await one_try(t, turns, calls_allowed, calls)
        # The model asks three times, is refused the third time, and then answers.
        for turns in (3, 4):
            label = f"hook 2, max_tool_turns {turns}, the model answers after the refusal"
            t.seen[label] = await one_try(t, turns, 2, (HOLIDAYS,), rounds=3)


asyncio.run(main())
```

### `question_5_allowed_list.py`

```python
"""Question 5: the list of allowed tools with an MCP server, the hook that says "ask", and two servers' marks."""

import asyncio
from typing import Any

from copilot import ToolSet
from mcp_question_13 import READ, one_tool, short
from mcp_servers import SERVERS, all_results, tools_of, with_server
from trial import Trial, let_through, refuse, trial

NOT_ALLOWED = {
    "files": ("files-list_directory", {"path": "."}),
    "vault": ("vault-list_documents", {}),
}


async def main() -> None:
    async with trial("question_5_allowed_list") as t:
        for name in SERVERS:
            # The model asks for a tool of the server that is not in the list.
            one = await t.one_call(with_server(t, name, let_through, one_tool(name)), *NOT_ALLOWED[name])
            t.seen[f"{name}, a tool that is not in the list"] = {
                "offered": one["tools_offered_to_the_model"], **short(one)
            }
            # An empty list: the server is there, and no tool of it is allowed.
            one = await t.one_call(with_server(t, name, let_through, []), *READ[name])
            t.seen[f"{name}, an empty list"] = {"offered": one["tools_offered_to_the_model"], **short(one)}
            # The way of the earlier trial to have the handler asked.
            ask = {"hooks": {"handlers": {"on_pre_tool_use": lambda *_: {"permissionDecision": "ask"}}}}
            for label, handler in (("lets through", let_through), ("refuses", refuse)):
                one = await t.one_call(with_server(t, name, handler, one_tool(name), **ask), *READ[name])
                t.seen[f"{name}, the hook says ask, the handler {label}"] = {
                    **short(one), "requests": [r["request"] for r in one["permission_requests"]]
                }
            # Two calls in one answer.
            await two_calls(t, name)
            session = await t.new_session(with_server(t, name, allowed=ToolSet().add_mcp("*")))
            t.seen[f"{name}, marks of the tools"] = {
                tool["name"]: tool.get("annotations") for tool in await tools_of(session, name)
            }
            await session.disconnect()


async def two_calls(t: Trial, name: str) -> None:
    t.permission_requests.clear()
    t.stand_in.ask_for_tools(READ[name], READ[name])
    t.stand_in.answer("The answer.")
    session = await t.new_session(with_server(t, name, allowed=one_tool(name)))
    await t.send(session)
    await session.disconnect()
    t.seen[f"{name}, two calls in one answer"] = {
        "permission_requests": len(t.permission_requests),
        "results": [str(result)[:80] for result in all_results(t)],
    }


asyncio.run(main())
```

### `question_7_start_stop.py`

```python
"""Question 7: the seconds of a start and of a stop of the runtime in this process, ten times.

Each round makes a client as the product does. In every second round a conversation is made
and answered before the stop, so that the stop has something to close."""

import asyncio
import os
import time
from typing import Any

from copilot import CopilotClient, RuntimeConnection
from trial import TRIAL, Trial, trial


async def one_round(t: Trial, with_a_conversation: bool) -> dict[str, Any]:
    client = CopilotClient(
        mode="empty",
        runtime=RuntimeConnection.for_inprocess(base_directory=str(TRIAL / "sessions")),
        github={"use_logged_in_user": False},
    )
    started = time.monotonic()
    await client.start()
    start_seconds = time.monotonic() - started
    if with_a_conversation:
        of_the_trial, t.client = t.client, client
        t.stand_in.answer("The answer.")
        session = await t.new_session(t.options({"available_tools": []}))
        await t.send(session)
        await session.disconnect()
        t.client = of_the_trial
    started = time.monotonic()
    await client.stop()
    return {
        "with_a_conversation": with_a_conversation,
        "start": round(start_seconds, 3),
        "stop": round(time.monotonic() - started, 3),
    }


async def main() -> None:
    async with trial("question_7_start_stop") as t:
        # The client of the trial is stopped first, so that each round has the only one.
        await t.client.stop()
        t.seen["rounds"] = [await one_round(t, number % 2 == 1) for number in range(10)]
        t.seen["process"] = os.getpid()


asyncio.run(main())
```

### `question_7_first_start.py`

```python
"""Question 7: the very first start of the runtime in a new process, with the import of the SDK before it."""

import time

before_import = time.monotonic()
import asyncio  # noqa: E402

from copilot import CopilotClient, RuntimeConnection  # noqa: E402
from trial import TRIAL  # noqa: E402


async def main() -> None:
    started = time.monotonic()
    client = CopilotClient(
        mode="empty",
        runtime=RuntimeConnection.for_inprocess(base_directory=str(TRIAL / "sessions")),
        github={"use_logged_in_user": False},
    )
    await client.start()
    ready = time.monotonic()
    await client.stop()
    stopped = time.monotonic()
    print(f"import {started - before_import:.3f}  first start {ready - started:.3f}  stop {stopped - ready:.3f}")


asyncio.run(main())
```

### `question_8_connections.py`

```python
"""Question 8: does the runtime open a connection to another machine? Three phases, sampled all the time.

  1. the start and 15 seconds with nothing to do
  2. three conversations, one of them with a tool
  3. 30 seconds with nothing to do, then the stop
With TRIAL_NO_PROXY=1 the proxy variables are taken out, as in the product. Then a request
that the runtime makes goes straight out, and only the samples of lsof can show it."""

import asyncio
import os
from typing import Any

from copilot import ToolSet
from custom_tool import make_tool
from trial import TRIAL, Trial, trial

if os.environ.get("TRIAL_NO_PROXY"):
    import trial as shared

    with_the_proxy = shared.clean_environment

    def without_the_proxy(recorder_address: str) -> None:
        with_the_proxy(recorder_address)
        for name in list(os.environ):
            if name.lower().endswith("_proxy"):
                del os.environ[name]

    shared.clean_environment = without_the_proxy


def so_far(t: Trial) -> dict[str, Any]:
    return {
        "samples": t.sampler.samples,
        "connections_seen": len(t.sampler.seen),
        "outside": t.sampler.outside(),
        "at_the_proxy_recorder": list(t.recorder.requests),
    }


def home_files() -> list[str]:
    return sorted(str(f.relative_to(TRIAL)) for f in (TRIAL / "home").rglob("*"))


async def main() -> None:
    async with trial("question_8_connections") as t:
        t.seen["proxy_variables"] = sorted(n for n in os.environ if n.lower().endswith("_proxy"))
        await asyncio.sleep(15)
        t.seen["after the start and 15 seconds"] = so_far(t)
        for number in range(3):
            tools: dict[str, Any] = {"available_tools": []}
            if number == 2:
                tools = {"definitions": [make_tool()], "available_tools": ToolSet().add_custom("look_up_note")}
                t.stand_in.ask_for_tools(("look_up_note", {"name": "travel"}))
            t.stand_in.answer("The answer.")
            session = await t.new_session(t.options(tools))
            await t.send(session)
            await asyncio.sleep(1)
            await session.disconnect()
        t.seen["after three conversations"] = so_far(t)
        await asyncio.sleep(30)
        t.seen["after 30 more seconds"] = so_far(t)
        t.seen["what_lies_in_home"] = home_files()


asyncio.run(main())
```

### `question_9_key_in_errors.py`

```python
"""Question 9: the provider answers with an error that repeats the key. Where does the key end up?

A run with an error that does not repeat the key comes first, as the other side of the check.
The conversations with a key in a file are deleted at the end."""

import asyncio
import shutil
from pathlib import Path
from typing import Any

from trial import TRIAL, Trial, plain, trial


def files_with(key: str) -> list[str]:
    return sorted(
        str(file.relative_to(TRIAL))
        for file in TRIAL.rglob("*")
        if file.is_file() and key.encode() in file.read_bytes()
    )


def lines_with(key: str, file: Path) -> list[str]:
    """The lines of a file that hold the key, with the key taken out."""
    return [line.replace(key, "[KEY]")[:900] for line in file.read_text().splitlines() if key in line]


async def one_error(t: Trial, status: int, echo_key: bool) -> tuple[dict[str, Any], Path]:
    # More than one plan: the runtime may ask again after an error.
    t.stand_in._plans.clear()
    for _ in range(12):
        t.stand_in.fail(status, echo_key=echo_key)
    before = len(t.stand_in.message_requests())
    session = await t.new_session(t.options({"available_tools": []}))
    folder = TRIAL / "sessions" / "session-state" / session.session_id
    events = await t.send(session)
    before_the_disconnect = files_with(t._key)
    await session.disconnect()
    errors = [plain(e.data) for _, e in events if e.type.value == "session.error"]
    after = files_with(t._key)
    seen = {
        "requests_to_the_model": len(t.stand_in.message_requests()) - before,
        "live_events_that_hold_the_key": sorted({e.type.value for _, e in events if t._key in str(plain(e))}),
        "session_error": errors,
        "files_with_the_key_before_the_disconnect": before_the_disconnect,
        "files_with_the_key_after_the_disconnect": after,
        "the_lines": {name: lines_with(t._key, TRIAL / name) for name in after},
    }
    return seen, folder


async def main() -> None:
    async with trial("question_9_key_in_errors") as t:
        for status in (400, 401, 500):
            for echo_key in (False, True):
                seen, folder = await one_error(t, status, echo_key)
                t.seen[f"status {status}, the text of the error repeats the key: {echo_key}"] = seen
                if folder.exists():
                    shutil.rmtree(folder)
                else:
                    print("the folder of the conversation is not where it was expected:", folder)


if __name__ == "__main__":
    asyncio.run(main())
```

### `question_9_filter.py`

```python
"""Question 9: does the SDK's own list of secret values keep the key out of the session file?

The runtime takes the list only when a variable of its process says so. Without the variable
it answers with an error: "addFilterValues is only supported in single-tenant environments"."""

import asyncio
import os
import shutil

os.environ["COPILOT_ENABLE_SECRET_FILTERING"] = "true"

from copilot.rpc import SecretsAddFilterValuesRequest  # noqa: E402
from question_9_key_in_errors import one_error  # noqa: E402
from trial import trial  # noqa: E402


async def main() -> None:
    async with trial("question_9_filter") as t:
        t.seen["with the variable, and no list given"], folder = await one_error(t, 400, True)
        shutil.rmtree(folder)
        await t.client.rpc.secrets.add_filter_values(SecretsAddFilterValuesRequest(values=[t._key]))
        t.seen["with the variable, and the key in the list"], folder = await one_error(t, 400, True)
        shutil.rmtree(folder)


asyncio.run(main())
```

### `product_agent.py`

```python
"""The product's own class Agent (backend/app/agent.py, not changed) on the SDK of this run.

Part 1, on both versions: two messages. What does the runtime send to the provider?
Part 2, only where the SDK has the limit: the agent gets the tool of the trial and
max_tool_turns=2. What does a caller of the agent get at the limit, and after it?"""

import asyncio
import functools
import inspect
from pathlib import Path
from typing import Any

from copilot import CopilotSession, ToolSet
from custom_tool import make_tool
from question_3_limit import plan_calls_without_end
from trial import TRIAL, Trial, let_through, trial

from app.agent import Agent, AgentError
from app.config import Settings


class AgentWithATool(Agent):
    def _tools(self) -> Any:
        return {"definitions": [make_tool()], "available_tools": ToolSet().add_custom("look_up_note")}

    def _permissions(self) -> Any:
        return {"on_request": let_through}


def settings(t: Trial) -> Settings:
    return Settings(
        model_provider_address=t.stand_in.address,
        model_api_key=t._key,
        model_name="claude-haiku-5-5",
        model_provider_type="anthropic",
        session_directory=TRIAL / "sessions",
        database_file=Path(TRIAL / "tmp" / "not_used.db"),
    )


async def message(agent: Agent, conversation: str, text: str) -> dict[str, Any]:
    pieces: list[Any] = []
    try:
        async for piece in await agent.begin_answer(conversation, text):
            pieces.append([piece.kind, piece.text])
    except AgentError as error:
        return {
            "pieces": pieces, "raised": type(error).__name__, "text_of_the_error": str(error),
            "status_code": getattr(error, "status_code", None),
        }
    return {"pieces": pieces, "raised": None}


async def two_messages(t: Trial) -> None:
    agent = Agent(settings(t))
    await agent.start()
    conversation = await agent.start_conversation()
    t.stand_in.answer("One ", "answer.", reasoning=["Think", "ing."])
    t.stand_in.answer("Another answer.")
    first = await message(agent, conversation, "Hello?")
    second = await message(agent, conversation, "And now?")
    history = await agent.read_history(conversation)
    await agent.stop()
    t.seen["two messages"] = {
        "first": first, "second": second,
        "history": [[m.role, m.text, m.reasoning] for m in history],
        "requests": [
            {
                "method": r.method, "path": r.path,
                "headers": {k: "[a key]" if k.lower() == "x-api-key" else v for k, v in sorted(r.headers.items())},
                "body": r.body,
            }
            for r in t.stand_in.requests
        ],
    }


async def at_the_limit(t: Trial) -> None:
    agent = AgentWithATool(settings(t))
    await agent.start()
    for name in ("create_session", "resume_session"):
        call = getattr(agent._client, name)
        setattr(agent._client, name, functools.partial(call, execution={"max_tool_turns": 2}))
    conversation = await agent.start_conversation()
    plan_calls_without_end(t)
    at_the_limit = await message(agent, conversation, "How many days of holiday?")
    t.stand_in._plans.clear()
    t.stand_in.answer("Still here.")
    after = await message(agent, conversation, "Are you still there?")
    history = await agent.read_history(conversation)
    await agent.stop()
    t.seen["at the limit of 2"] = {
        "the_message": at_the_limit, "the_next_message": after, "history": [[m.role, m.text] for m in history],
    }


async def main() -> None:
    async with trial("product_agent") as t:
        await two_messages(t)
        if "max_tool_turns" in inspect.signature(CopilotSession.send).parameters:
            await at_the_limit(t)


if __name__ == "__main__":
    asyncio.run(main())
```

### `move_between_versions.py`

```python
"""Not one of the nine questions: does a conversation survive a move of the pin, and a move back?

Runs as three processes on one conversation: 2.0.1 makes it, 2.0.16 goes on, 2.0.1 goes on again."""

import asyncio
from importlib.metadata import version

from product_agent import message, settings
from trial import TRIAL, trial

from app.agent import Agent, AgentError

NOTED = TRIAL / "tmp" / "moved_conversation.txt"


async def main() -> None:
    sdk = version("microsoft-copilot-sdk")
    async with trial("move_between_versions") as t:
        agent = Agent(settings(t))
        await agent.start()
        if NOTED.exists():
            conversation = NOTED.read_text()
        else:
            conversation = await agent.start_conversation()
            NOTED.write_text(conversation)
        t.stand_in.answer(f"Answer on {sdk}.", reasoning=["Thought."])
        t.seen["sdk"] = sdk
        t.seen["message"] = await message(agent, conversation, f"Sent on {sdk}")
        t.seen["messages_that_the_model_got"] = t.stand_in.message_requests()[-1].message_texts()
        try:
            t.seen["history"] = [[m.role, m.text, m.reasoning] for m in await agent.read_history(conversation)]
        except AgentError as error:
            t.seen["history"] = str(error)
        await agent.stop()


asyncio.run(main())
```

### `fresh_home.sh`

```bash
#!/usr/bin/env bash
# What does one conversation write, in a new home folder and a new folder for the sessions?
#   fresh_home.sh <repository> <new|old>
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
place="$trial/tmp/fresh_$2"
if [[ -e "$place" ]]; then echo "$place is there already" >&2; exit 1; fi
mkdir -p "$place/home" "$place/tmp" "$place/sessions" "$place/output"
# A copy of the scripts finds its own folder as the folder of the trial.
cp -R "$trial/scripts" "$place/scripts"; cp -RpP "$trial/knowledge" "$trial/outside" "$place/"; mkdir "$place/work"
ln -s "$trial/venv" "$place/venv"; ln -s "$trial/runtime" "$place/runtime"; ln -s "$trial/runtime_of_2_0_1" "$place/runtime_of_2_0_1"; mkdir "$place/uv_cache"
"$place/scripts/run.sh" "$1" "$2" product_agent
cd "$place"
echo "== home, tmp, sessions after one run of product_agent.py"
find home tmp sessions -type f -exec stat -f '%z %N' {} + | sort -k2 | sed -E 's/[0-9a-f]{32}/<conversation>/g'
```

### `search_for_keys.sh`

```bash
#!/usr/bin/env bash
# Looks for a made-up key of the trial in every file of the trial and of the repository.
#   search_for_keys.sh <repository>
# A control comes first: a file that holds text of the same form must be found.
trial="$(cd "$(dirname "$0")/.." && pwd)"
form='made-up-[A-Za-z0-9_-]{32}'
control="$trial/control_for_the_search"
mkdir -p "$control"
printf 'made-up-%s' "$(head -c 24 /dev/urandom | base64 | tr '+/' '-_')" > "$control/not_a_key.txt"
echo "control, files found: $(grep -rlaE -- "$form" "$control" | wc -l)"
echo "folder of the trial, files found: $(grep -rlaE --exclude-dir=control_for_the_search --exclude-dir=servers -- "$form" "$trial" | wc -l)"
echo "repository, files found: $(grep -rlaE --exclude-dir=node_modules -- "$form" "$1" | wc -l)"
```

### `state_at_the_end.sh`

```bash
#!/usr/bin/env bash
# Compares what must not change with the lists that were made before the first install.
#   state_at_the_end.sh <repository> <folder of the earlier trial>
trial="$(cd "$(dirname "$0")/.." && pwd)"
"$trial/scripts/list_old_runtime.sh" "$HOME/Library/Caches/copilot-sdk" > "$trial/output/old_runtime_after.txt"
cmp "$trial/output/old_runtime_before.txt" "$trial/output/old_runtime_after.txt" && echo "the runtime that the project uses: unchanged ($(wc -l < "$trial/output/old_runtime_after.txt") lines)"
cd "$1"
(find . \( -path ./frontend/node_modules -o -path ./backend/.venv \) -prune -o -type f -print0 | xargs -0 stat -f '%N %z %m' | sort) > "$trial/output/repo_files_after.txt"
(find backend/.venv -type f -print0 | xargs -0 stat -f '%N %z %m' | sort) > "$trial/output/repo_venv_after.txt"
echo "files of the repository that differ:"; diff "$trial/output/repo_files_before.txt" "$trial/output/repo_files_after.txt"
echo "files of backend/.venv that differ:"; diff "$trial/output/repo_venv_before.txt" "$trial/output/repo_venv_after.txt"
echo "git status:"; git status --short; git rev-parse HEAD
cd "$2"
(find . -path ./servers -prune -o \( -type f -o -type l \) -print0 | xargs -0 stat -f '%N %z %m' | sort; find servers -maxdepth 3 | xargs stat -f '%N %z %m' | sort) > "$trial/output/old_trial_after.txt"
echo "files of the earlier trial that differ:"; diff "$trial/output/old_trial_before.txt" "$trial/output/old_trial_after.txt"
echo "processes of the trial:"; pgrep -fl "sdk_newer_trial|server-filesystem/dist/index.js|bin/markdown-vault-mcp" | grep -v state_at_the_end
echo "end"
```

## The move (2026-12-24)

The product moved from 2.0.1 to 2.0.16, and its runtime from 1.0.114 to 1.0.129, as step 2 of task 4 in `docs/tasks.md`. This section says what was found. Everything but one conversation ran against the stand-in for the model provider, with no real model and no real key. The one conversation with the real model has a sub-section of its own, below. "The folder of the move" is `sdk_move_build/` in the scratch space of the session, and the file names below are files in its folder `output/`, with two exceptions. `old_cut_2.txt` and `new_cut_2.txt` are the main agent's own runs, in `sdk_move_main_agent_checks/`. The files of the conversation with the real model are in `sdk_move_real_run/output/`.

### The pin

- `backend/uv.lock` changed only in the entry of the SDK and in the line that asks for it.
- `./scripts/check.sh` passed on the new version before any code was changed: 373 passed, 27 skipped, 3 left out in the tests of `backend/` and `scripts/`; 75 in the tests of the frontend; 3 in the browser test (`check_before_code.txt`).
- The list of provider types and the list of error types in `backend/app/agent.py` were compared with the Python source of 2.0.16 (read, not run). Both still hold.

### A stream that breaks off

The release note of 2.0.15 says that the runtime sends the kept text again after a stream that broke off. **That was not seen in any run.** The runtime tries again, and the model starts its answer from the beginning.

The kinds of break that were tried, 15 runs in all. In each, the stand-in sent some pieces and then broke off, and its next answer was another text:

| Kind of break | Output |
|---|---|
| The stream ends with no closing events | `end_after_2.txt` |
| The connection is cut | `cut_after_2.txt` |
| Both, after two paragraphs of about 2,400 characters each | `long_end.txt`, `long_cut.txt` |
| Both, after the block of text was closed | `stopped_block_end.txt`, `stopped_block_cut.txt` |
| An event `error` with `overloaded_error` inside the stream | `error_event.txt` |
| A cut after a slow stream, 2 seconds between the pieces | `slow_cut.txt` |
| A cut inside the reasoning | `reasoning_break_in_reasoning.txt` |
| A cut in the text after a reasoning | `reasoning_break_in_text.txt` |
| An end after a reasoning and a closed block of text | `reasoning_stopped_block_end.txt` |
| Two breaks in a row, and eight planned | `two_breaks.txt`, `eight_breaks.txt` |
| A cut, with the model names `claude-sonnet-4-5` and `claude-opus-4-1` | `other_model_sonnet_4_5.txt`, `other_model_opus_4_1.txt` |

What the runtime did, the same in every run but where it says otherwise:

- **The order of the events.** `assistant.message_start` and `assistant.message_delta` with a first message id; `model.call_failure`; after 0.5 to 1 second `assistant.turn_retry`; `session.info` with "Response was interrupted due to a server error. Retrying...", and in the run with the event `error` with "Request failed due to a transient API error. Retrying..."; `assistant.message_start` and `assistant.message_delta` with a new message id; `assistant.message` with the new id; `session.idle`. The reason in `assistant.turn_retry` is `streaming_error`, and `api_error` for the event `error`. From `cut_after_2.txt`, made shorter:

```
0.007 assistant.message_delta "One two "     id 80ff0f39
0.007 assistant.message_delta "three "       id 80ff0f39
0.008 model.call_failure
1.009 assistant.turn_retry                   reason streaming_error
1.012 assistant.message_delta " CONTINUED"   id d5d7a24d
1.012 assistant.message_delta " END."        id d5d7a24d
1.013 assistant.message " CONTINUED END."    id d5d7a24d
1.013 session.idle
```

- **No kept text.** The new message holds only what the stand-in sent in its next answer.
- **The second request** holds the same messages as the first. Nothing of the answer that broke off is in it.
- **Reasoning.** What was sent before the break does not come again. The new attempt sends its own reasoning, under a new `reasoningId`.
- **The history** of the conversation holds the last attempt only, its text and its reasoning.
- **The end after five retries.** When every attempt broke off, the runtime sent six requests, and then a `session.error`: "Failed to get response from the AI model; retried 5 times". The history then holds only the message of the user.
- **2.0.1 does the same.** The main agent ran the same probe with a cut after two pieces on 2.0.1 with the runtime 1.0.114: a retry, a new message id, no kept text, the same second request, and only the last attempt in the history (`old_cut_2.txt` in its folder `sdk_move_main_agent_checks/`). So the move did not bring this.

What it means for the product: `backend/app/agent.py` passes on every piece. So a user sees the start that broke off, and behind it a whole new answer. After a reload the page shows the new answer only. This follows from the events and from the code; it was not run through the API of the product. The release note of 2.0.15 advises a reader to keep the pieces by message id, and to drop an attempt that was given up when `assistant.turn_retry` comes. **The owner chose on 2026-12-24 to handle a retry in this way, in a step of its own: step 3 of task 4 in `docs/tasks.md`.**

### What a request to the provider carries

From the record of the stand-in in `cut_after_2.txt`, and for 2.0.1 in `old_cut_2.txt`:

| Header | 2.0.1 | 2.0.16 |
|---|---|---|
| `x-client-session-id` | not there | the id of the conversation |
| `user-agent` | `Anthropic/JS 0.94.0` | `copilot-agent-runtime/1.0.129` |
| `anthropic-beta` | `thinking-binding-controls-2026-08-01` | the same, and `mid-conversation-output-config-2026-07-01` |

### The license file

- The release packages for Linux were downloaded once in a build of Docker, only to read their license file: `github-copilot-1.0.129-linux-arm64.tgz`, 184,649,567 bytes, and `github-copilot-1.0.129-linux-x64.tgz`, 190,767,738 bytes. The checksum of each is the one in `SHA256SUMS.txt`. The file `package/LICENSE.md` is the same in both: 2,955 bytes, SHA-256 `b9680937e10425bf19862908856c16ed274e6b81a1368bd62be7a757eab21628` (`compare_license_arm64.txt`, `compare_license_amd64.txt`).
- The small package of the same release, `github-copilot-1.0.129.tgz`, 6,532 bytes, holds the same file by its checksum. `SHA256SUMS.txt` does not name this package. This note first said that a build could therefore not check it. That was wrong: the release API of GitHub gives the digest `sha256:a44f833ff0cf993597f69d7162720859822534a656259f4576bba36b23fdda72` for it, which is the checksum of the file that was fetched, and a build could pin it with `ADD --checksum` of Docker. The check for hand-made parts found this after the build. The way was then weighed and not taken: the `Dockerfile` would hold a version and a digest that a person must move by hand with the SDK.
- The file in the repository of the vendor does not serve either, because its part 8 is another text.
- The `Dockerfile` takes the file out of the platform package, and downloads that package one time in a build. A stage of its own downloads the package and `SHA256SUMS.txt`. The last stage borrows them for one step. In that step the SDK's own command reads them, through its setting `COPILOT_CLI_DOWNLOAD_BASE_URL` with a `file://` address, compares the checksum and unpacks the runtime. Then `package/LICENSE.md` is taken out of the same package.
- These steps ran first with a made-up release, in a container with no network (`rehearsal.txt`). A good release passes. A wrong checksum stops the SDK's command, and nothing is unpacked. A package with no license file stops the step.
- Then the download stage was built for arm64, and the step of the last stage ran on the real package, in a container with no network (`build_download_arm64.txt`, `real_unpack_arm64.txt`). It passed, and the license file has the checksum above.

### The images

Both images were built on 2026-12-24 (`build_arm64.txt`, `build_amd64.txt`). The images of 2.0.1 were there before. They are from older commits, so the comparison also holds other changes. The size is the one of `docker image inspect` (`new_images.txt`, `start_arm64.txt`, `old_images.txt`):

| CPU | Image with 2.0.1 | Image with 2.0.16 | Runtime 1.0.114 | Runtime 1.0.129 |
|---|---|---|---|---|
| arm64 | 647,030,970 bytes (`arm64-13301c3`) | 729,755,780 bytes | 202,739,494 bytes | 254,991,418 bytes |
| amd64 | 637,358,263 bytes (`amd64-0fc5dec`) | 725,627,325 bytes | 204,898,988 bytes | 262,262,772 bytes |

- **The start of the arm64 image**, with a made-up key for the tokens and no model key: `/api/health` answered `{"status":"ok"}` with status 200, and the page came with status 200. `/health` without `/api` answers 404, because the product has its API under `/api`. The image holds the SDK 2.0.16 with the runtime 1.0.129. `COPILOT_CLI_DOWNLOAD_BASE_URL` is not set in the container.
- **In both images** the license file has the checksum above, and no file of the release package is left.
- The amd64 image was not started as a product. Only its files were read.

What the builds downloaded:

| What | Size |
|---|---|
| `github-copilot-1.0.129-linux-arm64.tgz`, one time for the image | 184,649,567 bytes |
| `github-copilot-1.0.129-linux-x64.tgz`, one time for the image | 190,767,738 bytes |
| Debian packages with their lists, for arm64 | 9,324 kB and 953 kB |
| Debian packages with their lists, for amd64 | 9,427 kB and 982 kB |
| The npm packages of the page, one time for both images | 298 packages; Docker prints no size |
| The base image of Node | about 52 MB |
| The Python packages of the product, once for each image | the six that `uv` names for amd64: about 26 MiB |

Each of the two packages of the runtime was also downloaded one time before, to compare the license files. The Debian packages for arm64 were downloaded before the owner was asked. That was a mistake: the main agent's list of the downloads did not name them, and the build was started without a look at what it would download. The owner agreed to those for amd64 and to the npm packages on the same day, before they were downloaded.

### The conversation with the real model

The owner agreed on 2026-12-24 and typed the key at a hidden prompt of a terminal tab. `real_conversation.py` uses the product's own `Agent` with the settings of the product, and sends two messages in one conversation. The first is long: 400 lines of made-up rules and the question for "good morning" in French, 24,951 characters, so that the prompt cache has something to keep. The second asks for the same in Spanish. A forwarder on this computer stands between the runtime and the provider. It records each request and lets through 6 at most. A second listener takes the place of a proxy: it records every request to another address and refuses it. Before the run with the key, `dry_run.py` ran the same script against the stand-in with a made-up key.

- **The provider accepts the requests.** Both got the status 200. They carried the headers of the table above: the user agent `copilot-agent-runtime/1.0.129`, both values of `anthropic-beta`, and the id of the conversation in `x-client-session-id`, the same id in both. `anthropic-version` was `2023-06-01`. The answers were "Bonjour !" and "Buenos días.", the second inside quote marks. The model of both answers is `claude-haiku-5-5`.
- **Requests:** 2 were sent, and none to another address. The key was in the header `x-api-key` of both, and in no file of the run.
- **The settings of a request,** as the runtime chose them: `max_tokens` 128000, `temperature` 1, `thinking` of type `adaptive` with `display` `summarized` and `block_binding.prefix_mismatch_behavior` `drop_block`, `output_config.effort` `medium`, and `stream` true.
- **The counts of tokens,** by the provider:

| | Request 1 | Request 2 |
|---|---|---|
| Input tokens that are not from the cache and not written to it | 4 | 4 |
| Written to the cache | 11,210 | 158 |
| Read from the cache | 0 | 11,210 |
| Output tokens | 114, of which 106 for thinking | 9, none for thinking |

- **The usage event of the SDK** gives the same counts: `cacheWriteTokens` 11,210 and 158, `cacheReadTokens` 0 and 11,210, `outputTokens` 114 and 9. Its `inputTokens` is 11,214 and 11,372, the sum of the first three rows. Its `cost` is 0.0 in both, so the SDK counts no money for a key of the user's own.
- **The prompt cache.** The runtime puts two marks into each request, `cache_control` of type `ephemeral` with no lifetime: one on the first block of the system prompt, and one on the last message. With no lifetime named, the provider keeps a marked part for five minutes, and each use starts the five minutes again (https://platform.claude.com/docs/en/build-with-claude/prompt-caching, read on 2026-12-24). Both sides say the same of this run: the provider counted every written token under `ephemeral_5m_input_tokens` and none under `ephemeral_1h_input_tokens`, and the usage event of the SDK has `cachePolicyTtlSeconds` 300. The second request, sent seconds after the first, read from the cache all that the first had written. What happens after five minutes was not tried.
- **The cost,** an estimate and not a bill: about 0.0016 US dollars for both requests. It uses the list price of the model, 0.10 US dollars for a million input tokens and 0.50 for a million output tokens, for prompts up to 100,000 tokens (https://platform.claude.com/docs/en/about-claude/pricing, read on 2026-12-24), and the factors of the page above: 1.25 for a write of five minutes and 0.1 for a read. Without the cache the same two requests would cost about 0.0023 US dollars. Each further message inside the five minutes pays a tenth of the input price for all that was said before.
- **The events:** message 1 had 17 events `assistant.reasoning_delta` and 2 events `assistant.message_delta`. Message 2 had no reasoning. In each message the script counted one event under the type `unknown`. The same came in the run against the stand-in. What event it is was not looked into.
- **The history** of the conversation holds four entries afterwards: user, assistant, user, assistant.

The outputs are `real_conversation.json` and `real_conversation.log`, and for the run against the stand-in `real_conversation.dry_run_against_the_stand_in.json` and its log. They are outside the repository, in `sdk_move_real_run/output/` of the scratch space.

### What was not verified

- In which case the runtime sends kept text again. Other provider types, tools, and a real provider were not tried.
- What the prompt cache does after its five minutes. A conversation with a tool or with a file, with the real provider. A stream of the real provider that breaks off.
- A start of the amd64 image, and an answer of a model from either image.

### The scripts of the move

`run_probe.sh` starts `probe.py`, and `variations.sh` starts all runs but the first two. Those two were `run_probe.sh end_after_2 end 2` and `run_probe.sh cut_after_2 cut 2`.

#### `probe.py`

```python
"""Prints what the runtime does when the stream of the provider breaks off.

usage: probe.py <end|cut|none> <text pieces before the break> [reasoning]
The break is made here, in a copy of the stand-in's stream, not in the repository.
"""
import asyncio, json, os, secrets, socket, sys, tempfile, time
from pathlib import Path

W = Path(os.environ["WORKTREE"])
sys.path[:0] = [str(W / "backend"), str(W / "backend/tests")]
import model_stand_in as stand_ins
from model_stand_in import Plan, running_stand_in

kind, count = sys.argv[1], int(sys.argv[2])
with_reasoning = "reasoning" in sys.argv[3:]
breaks = int(os.environ.get("BREAKS", "1"))
broken_plans = []
usual_events = stand_ins.answer_events


def events_with_a_break(plan, connection, model_name):
    if id(plan) not in broken_plans:
        yield from usual_events(plan, connection, model_name)
        return
    sent = 0
    for one in usual_events(plan, connection, model_name):
        yield one
        sent += '"text_delta"' in one or '"thinking_delta"' in one
        if '"text_delta"' in one:
            time.sleep(float(os.environ.get("PAUSE", "0")))
        # "stop_" kinds break only after the text block was closed.
        if sent >= count and (not kind.startswith("stop_") or "content_block_stop" in one):
            break
    if kind == "error":
        yield stand_ins.event("error", {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}})
    if kind.endswith("cut"):
        connection.shutdown(socket.SHUT_RDWR)


stand_ins.answer_events = events_with_a_break


async def main():
    folder = tempfile.mkdtemp(dir=Path(__file__).parent)
    for name in list(os.environ):
        if name.lower().endswith("_proxy") or name.startswith("POC_"):
            del os.environ[name]
    os.environ["NO_PROXY"] = "127.0.0.1"
    os.environ["POC_MODEL_API_KEY"] = secrets.token_urlsafe(24)
    os.environ["POC_SESSION_DIRECTORY"] = folder
    os.environ["POC_ANSWER_WAIT_SECONDS"] = "60"
    if "MODEL" in os.environ:
        os.environ["POC_MODEL_NAME"] = os.environ["MODEL"]
    with running_stand_in() as stand_in:
        os.environ["POC_MODEL_PROVIDER_ADDRESS"] = stand_in.address
        from copilot._cli_version import CLI_VERSION
        from app.agent import Agent
        from app.config import Settings

        print("runtime", CLI_VERSION, "break:", kind, "after", count, "pieces")
        thinking = ["Think A. ", "Think B. ", "Think C."] if with_reasoning else None
        for _ in range(breaks):
            plan = stand_in.answer(*json.loads(os.environ.get("FIRST", '["One two ", "three ", "four ", "five."]')), reasoning=thinking)
            if kind != "none":
                broken_plans.append(id(plan))
        stand_in.answer(*json.loads(os.environ.get("NEXT", '[" CONTINUED", " END."]')), reasoning=["Again D. ", "Again E."] if with_reasoning else None)
        agent = Agent(Settings())
        await agent.start()
        conversation = await agent.start_conversation()
        session = await agent._resume(agent._client, conversation)
        done = asyncio.Event()
        loop = asyncio.get_running_loop()
        begin = loop.time()

        def show(event):
            data = event.data.to_dict() if hasattr(event.data, "to_dict") else str(event.data)
            print(f"{loop.time() - begin:7.3f} {event.type.value}", json.dumps(data, ensure_ascii=False)[:900])
            if event.type.value in ("session.idle",):
                loop.call_soon_threadsafe(done.set)

        session.on(show)
        await session.send("Please count.")
        try:
            await asyncio.wait_for(done.wait(), 60)
        except TimeoutError:
            print("NO session.idle in 60 seconds")
        stored = await session.get_events()
        print("--- stored events")
        for event in stored:
            if event.type.value.startswith(("assistant.", "user.", "session.error", "model.")):
                print(event.type.value, json.dumps(event.data.to_dict(), ensure_ascii=False)[:700])
        await session.disconnect()
        print("--- history of the module")
        for message in await agent.read_history(conversation):
            print(message)
        print("--- requests to the stand-in")
        for number, request in enumerate(stand_in.message_requests(), 1):
            print(number, json.dumps(request.body["messages"], ensure_ascii=False))
            headers = dict(request.headers)
            print("   headers", {k: headers.get(k) for k in ("x-client-session-id", "user-agent", "anthropic-beta")}, "id is the conversation:", headers.get("x-client-session-id") == conversation)
        await agent.stop()


asyncio.run(main())
```

#### `run_probe.sh`

```bash
#!/bin/bash
# run_probe.sh <name of the output> <arguments of probe.py...>
S="$(cd "$(dirname "$0")" && pwd)"
export WORKTREE=<the worktree>
cd "$WORKTREE"; name="$1"; shift
uv run --no-sync --project backend python "$S/probe.py" "$@" > "$S/output/$name.txt" 2>&1
echo "exit $?"; cat "$S/output/$name.txt"
```

#### `variations.sh`

```bash
#!/bin/bash
# Runs many kinds of break and prints only the events that matter.
S="$(cd "$(dirname "$0")" && pwd)"
one() { name="$1"; shift; "$S/run_probe.sh" "$name" "$@" > /dev/null
  echo "=== $name"; /usr/bin/grep -E '^ *[0-9.]+ (assistant\.(message_start|message_delta|reasoning_delta|reasoning|message|turn_retry)|session\.(error|idle)) |^HistoryMessage|^[0-9]+ \[|Traceback|Error' "$S/output/$name.txt" | cut -c1-330; }
long="$(printf '["%s","%s","%s"]' "$(printf 'A first paragraph with many words in it. %.0s' {1..60})\\n\\n" "$(printf 'A second paragraph follows the first one. %.0s' {1..60})\\n\\n" "$(printf 'And a third. %.0s' {1..60})")"
FIRST="$long" one long_end end 2
FIRST="$long" one long_cut cut 2
one stopped_block_end stop_end 4
one stopped_block_cut stop_cut 4
one error_event error 2
PAUSE=2 one slow_cut cut 3
one reasoning_break_in_reasoning cut 2 reasoning
one reasoning_break_in_text cut 5 reasoning
one reasoning_stopped_block_end stop_end 7 reasoning
BREAKS=2 one two_breaks cut 2
BREAKS=8 one eight_breaks cut 2
MODEL=claude-sonnet-4-5 one other_model_sonnet_4_5 cut 2
MODEL=claude-opus-4-1 one other_model_opus_4_1 cut 2
```

The three scripts of the conversation with the real model follow. `run_real_conversation.sh` asks for the key at a hidden prompt, in a shell with an almost empty environment, and starts `real_conversation.py`. `dry_run.py` starts the same script against the stand-in with a made-up key.

#### `run_real_conversation.sh`

```bash
#!/usr/bin/env bash
# Asks for the model key at a hidden prompt and runs real_conversation.py. It costs money.
# Start it only when the owner has agreed.
#   run_real_conversation.sh <folder backend/ of the repository> [NAME=value ...]
# A setting of the product can follow, for a run against the stand-in:
#   POC_MODEL_PROVIDER_ADDRESS=http://127.0.0.1:<port>
set -euo pipefail
run="$(cd "$(dirname "$0")/.." && pwd)"
cd "$1"
shift
# Both are looked at before the key is asked for, so that no key is typed for nothing.
if ! command -v uv >/dev/null; then
  echo "uv is not on the PATH of this shell."
  exit 1
fi
if [ -e "$run/output/real_conversation.json" ]; then
  echo "output/real_conversation.json is there already. Give it another name first."
  exit 1
fi
# The shell that reads the key starts with almost no environment, so nothing of the
# session reaches the run. The key is typed into that shell: it is on no command line
# and in no file.
exec env -i HOME="$HOME" PATH="$PATH" LANG=en_US.UTF-8 PYTHONPATH=tests:. PYTHONDONTWRITEBYTECODE=1 "$@" \
  bash -c 'printf "Model key: "; IFS= read -r -s POC_MODEL_API_KEY; echo; export POC_MODEL_API_KEY
set -o pipefail
uv run --no-sync python "$1/scripts/real_conversation.py" "$1" --the-owner-agreed 2>&1 | tee "$1/output/real_conversation.log"' run_real_conversation "$run"
```

#### `real_conversation.py`

```python
"""One short conversation with the REAL model, through the product's agent module. It costs money.

Step 2 of task 4, after the move of the SDK to 2.0.16. It answers three things: does
the provider accept the requests of the runtime 1.0.129; what are the counts of tokens,
with those of the cache; and what is seen of the lifetime of the prompt cache, which
this version of the runtime chooses by itself.

Run it only when the owner has agreed, from backend/:
  PYTHONPATH=tests:. uv run --no-sync python <this file> <folder of the run> --the-owner-agreed

The key comes from the variable POC_MODEL_API_KEY. It is never printed or written. The
model, the provider type and the address come from the settings of the product.

A small forwarder on 127.0.0.1 stands between the runtime and the provider, as in the
run of 2026-12-23 (sdk_2_0_1_tool_trial.md). It refuses every request after the highest
number. Of each request it notes the headers that are new with this runtime and every
mark for the cache. Of each answer it notes the provider's own count of tokens.

Without the last argument it prints the estimate of the cost and stops.
"""

import asyncio
import json
import os
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import httpx
from app.agent import Agent
from app.config import Settings
from copilot._cli_download import get_cache_dir
from copilot._cli_version import CLI_VERSION

RUN = Path(sys.argv[1]).resolve()
EXPECTED_REQUESTS = 2
HIGHEST_NUMBER_OF_REQUESTS = 6
LONGEST_WAIT_FOR_AN_ANSWER_SECONDS = 90

# A provider caches only a long start of a request. The system prompt of the product is
# short and is not changed here, so the first message is long. How long a start must be
# for this model was not checked.
RULES = "".join(
    f"\nRule {number}: shelf {number} of the store holds kites of the kind {number * 7}."
    for number in range(400)
)
MESSAGES = [
    "Here are the rules of a made-up store. You need not use them." + RULES
    + "\n\nNow the question: say good morning in French, in one short sentence.",
    "And in Spanish?",
]

# For the estimate: dollars for a million tokens of claude-haiku-5-5, as the earlier
# runs read them. Input is counted at two times the plain price, the price of a token
# that is written to a cache of one hour, by the provider's page on prompt caching.
PRICE_OF_INPUT = 0.10 * 2
PRICE_OF_OUTPUT = 0.50
CHARACTERS_OF_A_TOKEN = 3
OUTPUT_TOKENS_OF_A_REQUEST = 2_000


def print_the_estimate() -> None:
    input_tokens = sum(len(message) for message in MESSAGES) * 2 // CHARACTERS_OF_A_TOKEN + 2_000
    dollars = HIGHEST_NUMBER_OF_REQUESTS * (
        input_tokens * PRICE_OF_INPUT + OUTPUT_TOKENS_OF_A_REQUEST * PRICE_OF_OUTPUT
    ) / 1_000_000
    print(f"Requests expected: {EXPECTED_REQUESTS}. The forwarder lets through {HIGHEST_NUMBER_OF_REQUESTS} at most.")
    print(f"Highest cost, if all {HIGHEST_NUMBER_OF_REQUESTS} were sent and each one long: about {dollars:.3f} US dollars.")


def cache_marks(value: Any, place: str = "") -> list[dict[str, Any]]:
    """Every "cache_control" in a request, with the place where it stands."""
    found: list[dict[str, Any]] = []
    if isinstance(value, dict):
        if "cache_control" in value:
            found.append({"place": place, "cache_control": value["cache_control"]})
        for name, inner in value.items():
            found += cache_marks(inner, f"{place}.{name}" if place else name)
    elif isinstance(value, list):
        for number, inner in enumerate(value):
            found += cache_marks(inner, f"{place}[{number}]")
    return found


class Forwarder:
    """Passes a request on to the provider. Notes what the request carries and what the answer cost."""

    def __init__(self, provider_address: str, key: str) -> None:
        self.records: list[dict[str, Any]] = []
        self.requests = 0
        forwarder = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:
                return

            def do_POST(self) -> None:
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                forwarder.requests += 1
                record: dict[str, Any] = {"number": forwarder.requests, "path": self.path}
                forwarder.records.append(record)
                if forwarder.requests > HIGHEST_NUMBER_OF_REQUESTS:
                    record["refused_by_the_forwarder"] = True
                    self.send_response(400)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                sent = json.loads(body or b"{}")
                record["headers"] = {
                    name: self.headers.get(name)
                    for name in ("user-agent", "anthropic-beta", "anthropic-version", "x-client-session-id")
                }
                record["key_is_in_the_header_x_api_key"] = self.headers.get("x-api-key") == key
                # Everything of the body but the texts: the settings of the request.
                record["settings_of_the_request"] = {
                    name: value for name, value in sent.items() if name not in ("messages", "system", "tools")
                }
                record["messages"] = len(sent.get("messages", []))
                record["cache_marks"] = cache_marks(sent)
                # The key travels on in its header and is noted nowhere.
                left_out = {"host", "content-length", "accept-encoding", "connection"}
                headers = {k: v for k, v in self.headers.items() if k.lower() not in left_out}
                headers["accept-encoding"] = "identity"
                usage: dict[str, Any] = {}
                record["usage_by_the_provider"] = usage
                try:
                    with (
                        httpx.Client(timeout=60, trust_env=False) as http,
                        http.stream(
                            "POST", provider_address.rstrip("/") + self.path, headers=headers, content=body
                        ) as response,
                    ):
                        record["status"] = response.status_code
                        self.send_response(response.status_code)
                        self.send_header("Content-Type", response.headers.get("content-type", "text/plain"))
                        self.send_header("Connection", "close")
                        self.end_headers()
                        other_lines: list[str] = []
                        for line in response.iter_lines():
                            if line.startswith("data:"):
                                event = json.loads(line[5:])
                                usage.update(event.get("message", {}).get("usage", {}))
                                usage.update(event.get("usage") or {})
                                if event.get("type") == "message_start":
                                    record["model_of_the_answer"] = event.get("message", {}).get("model")
                                if event.get("type") == "error":
                                    record["error_event"] = event.get("error")
                            elif response.status_code != 200 and line:
                                other_lines.append(line)
                            self.wfile.write(line.encode() + b"\n")
                            self.wfile.flush()
                        if other_lines:
                            record["body_of_the_error"] = "\n".join(other_lines).replace(key, "[key removed]")[:2000]
                except (httpx.HTTPError, OSError) as error:
                    record["error"] = type(error).__name__

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = True
        self.address = f"http://127.0.0.1:{self._server.server_address[1]}"
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()


class ProxyRecorder:
    """A proxy that writes down each request and lets none through."""

    def __init__(self) -> None:
        self.requests: list[str] = []
        recorder = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:
                return

            def refuse(self) -> None:
                recorder.requests.append(f"{self.command} {self.path}")
                self.send_response(403)
                self.send_header("Content-Length", "0")
                self.end_headers()

            do_CONNECT = do_GET = do_POST = do_HEAD = do_PUT = refuse

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = True
        self.address = f"http://127.0.0.1:{self._server.server_address[1]}"
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()


def clean_environment(recorder_address: str) -> None:
    """Takes the key and every setting of the product out of the environment, before the runtime starts."""
    # The place of the installed runtime is taken before HOME changes.
    os.environ["COPILOT_CLI_EXTRACT_DIR"] = str(get_cache_dir(CLI_VERSION))
    os.environ["COPILOT_SKIP_CLI_DOWNLOAD"] = "1"
    for name in list(os.environ):
        if name.startswith("POC_") or name.lower().endswith("_proxy"):
            del os.environ[name]
    # Everything that the runtime writes by itself stays in the folder of the run.
    for name in ("home", "tmp", "sessions", "output"):
        (RUN / name).mkdir(exist_ok=True)
    os.environ["HOME"] = str(RUN / "home")
    os.environ["TMPDIR"] = str(RUN / "tmp")
    tempfile.tempdir = None
    # A request of the runtime to any other address goes to the recorder, which refuses it.
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
        os.environ[name] = recorder_address
        os.environ[name.lower()] = recorder_address
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1"


async def ask(agent: Agent, conversation: str, text: str, key: str) -> dict[str, Any]:
    """Sends one message with the options of the product, and notes the events of the SDK."""
    session = await agent._resume(agent._client, conversation)  # noqa: SLF001
    done = asyncio.Event()
    loop = asyncio.get_running_loop()
    seen: dict[str, Any] = {"events": {}, "usage_by_the_sdk": [], "errors": [], "answer": None}

    def receive(event: Any) -> None:
        kind = event.type.value
        seen["events"][kind] = seen["events"].get(kind, 0) + 1
        data = event.data.to_dict() if hasattr(event.data, "to_dict") else {}
        if kind == "assistant.usage":
            seen["usage_by_the_sdk"].append(data)
        elif kind == "assistant.message":
            seen["answer"] = data.get("content")
        elif kind in ("session.error", "model.call_failure", "assistant.turn_retry"):
            seen["errors"].append({"event": kind, "data": json.loads(json.dumps(data).replace(key, "[key removed]"))})
        if kind == "session.idle":
            loop.call_soon_threadsafe(done.set)

    session.on(receive)
    await session.send(text)
    try:
        await asyncio.wait_for(done.wait(), LONGEST_WAIT_FOR_AN_ANSWER_SECONDS)
    except TimeoutError:
        seen["errors"].append({"event": "no session.idle in time"})
    await session.disconnect()
    return seen


async def main() -> None:
    print_the_estimate()
    if sys.argv[2:] != ["--the-owner-agreed"]:
        raise SystemExit("This sends requests to the real model. Start it only with --the-owner-agreed.")
    settings = Settings()
    if settings.model_api_key is None:
        raise SystemExit("POC_MODEL_API_KEY is not set.")
    key = settings.model_api_key.get_secret_value()
    print(f"Model: {settings.model_name}")
    print(f"Address: {settings.model_provider_address}")
    print(f"Runtime: {CLI_VERSION}")

    recorder = ProxyRecorder()
    clean_environment(recorder.address)
    forwarder = Forwarder(settings.model_provider_address, key)
    # The forwarder takes the place of the provider: the product needs only its address.
    agent = Agent(
        settings.model_copy(
            update={"model_provider_address": forwarder.address, "session_directory": RUN / "sessions"}
        )
    )
    result: dict[str, Any] = {
        "model": settings.model_name,
        "provider_address": settings.model_provider_address,
        "runtime": CLI_VERSION,
        "messages": [],
    }
    await agent.start()
    try:
        conversation = await agent.start_conversation()
        result["conversation_id_is_in_the_header"] = None
        for text in MESSAGES:
            first = len(forwarder.records)
            seen = await ask(agent, conversation, text, key)
            seen["characters_of_the_message"] = len(text)
            seen["requests"] = forwarder.records[first:]
            result["messages"].append(seen)
        result["conversation_id_is_in_the_header"] = all(
            record.get("headers", {}).get("x-client-session-id") == conversation for record in forwarder.records
        )
        result["history"] = [
            {"role": message.role, "characters": len(message.text)} for message in await agent.read_history(conversation)
        ]
    finally:
        # The file comes first, so that an error while stopping loses nothing.
        result["requests_sent"] = min(forwarder.requests, HIGHEST_NUMBER_OF_REQUESTS)
        result["requests_to_other_addresses"] = recorder.requests
        text = json.dumps(result, indent=1, ensure_ascii=False)
        if key in text:
            print("The key is in the result. Nothing was written.")
        else:
            (RUN / "output" / "real_conversation.json").write_text(text, encoding="utf-8")
        await agent.stop()
        forwarder.stop()
        recorder.stop()
        with_key = [
            str(f.relative_to(RUN)) for f in RUN.rglob("*") if f.is_file() and key.encode() in f.read_bytes()
        ]
        print("Files of the run that hold the key:", with_key or "none")

    for number, message in enumerate(result["messages"], 1):
        print(f"--- message {number}: answer {message['answer']!r}")
        for record in message["requests"]:
            print("   status", record.get("status"), "| usage by the provider:", record.get("usage_by_the_provider"))
            print("   cache marks:", record.get("cache_marks"))
        print("   usage by the SDK:", message["usage_by_the_sdk"])
        print("   errors:", message["errors"] or "none")
    print("Requests sent:", result["requests_sent"], "| to other addresses:", result["requests_to_other_addresses"] or "none")


asyncio.run(main())
```

#### `dry_run.py`

```python
"""Runs run_real_conversation.sh against the stand-in, with a key made now. It reaches no real model and costs nothing.

It shows, before the owner types a key, that the script for the real model works.

Run it from the root of the repository:
  uv run --no-sync --project backend python -B <this file> backend <folder of the run>
"""

import secrets
import subprocess
import sys
from pathlib import Path

backend = Path(sys.argv[1]).resolve()
run = Path(sys.argv[2]).resolve()
sys.path[:0] = [str(backend / "tests")]

from model_stand_in import running_stand_in  # noqa: E402

key = "made-up-" + secrets.token_urlsafe(24)
with running_stand_in() as stand_in:
    if not stand_in.address.startswith("http://127.0.0.1:"):
        raise SystemExit("The stand-in is not on this machine.")
    stand_in.answer("Bonjour.")
    stand_in.answer("Buenos dias.")
    # The wrapper that the owner starts. It gets the key on its input, as the hidden prompt
    # would give it, and the address of the stand-in in place of the real one.
    done = subprocess.run(
        ["bash", str(run / "scripts" / "run_real_conversation.sh"), str(backend), f"POC_MODEL_PROVIDER_ADDRESS={stand_in.address}"],
        input=key + "\n",
        capture_output=True,
        text=True,
        timeout=270,
        check=False,
    )
    print("exit code of the wrapper:", done.returncode)
    print("--- what it printed")
    print(done.stdout.replace(key, "[key removed]").replace(str(Path.home()), "~"))
    print("--- its error output, the last lines")
    print(done.stderr.replace(key, "[key removed]").replace(str(Path.home()), "~")[-2500:])
    requests = stand_in.message_requests()
    print("--- what the stand-in got")
    print("requests:", len(requests))
    print("requests with the key in the header x-api-key:", sum(1 for r in requests if r.headers.get("x-api-key") == key))

# The wrapper refuses to start while a result with the plain name is there.
for ending in ("json", "log"):
    made = run / "output" / f"real_conversation.{ending}"
    if made.exists():
        text = made.read_text(encoding="utf-8")
        if key in text:
            raise SystemExit(f"The made-up key is in {made.name}.")
        made.replace(run / "output" / f"real_conversation.dry_run_against_the_stand_in.{ending}")
left = [str(f.relative_to(run)) for f in run.rglob("*") if f.is_file() and key.encode() in f.read_bytes()]
print("files of the run that hold the made-up key:", left or "none")
```

## An answer that the runtime tries again

Written on 2026-12-24, with step 3 of task 4 in `docs/tasks.md`. All runs used the stand-in, with no real model and no real key. The outputs are outside the repository, in the folder `step3_build/` of the scratch space of the session.

What was built:

- The stand-in `backend/tests/model_stand_in.py` has a planned answer whose stream breaks off after a chosen number of pieces: it ends with none of the events that close an answer. It can hold right before the break.
- `backend/app/agent.py` turns each event `assistant.turn_retry` into a piece of the kind "attempt_given_up", with an empty text. The event alone was enough. The message ids are not used.
- `backend/app/protected.py` sends the message `{"type":"reset-step"}` for it.
- The page drops the text and the reasoning that the answer has shown, and then shows the new attempt.

The stream to the browser and the stored history, through the API of the product (`show_stream.txt`):

```
=== a stream that breaks off
data: {"type":"reasoning","text":"Thought one."}
data: {"type":"text","text":"Text one "}
data: {"type":"reset-step"}
data: {"type":"reasoning","text":"Thought two."}
data: {"type":"text","text":"Text "}
data: {"type":"text","text":"two."}
data: {"type":"end"}
requests to the stand-in: 2
history: [{'role': 'assistant', 'text': 'Text two.', 'reasoning': 'Thought two.'}]
=== a 500 before any piece
data: {"type":"reset-step"}
data: {"type":"reasoning","text":"Thought two."}
data: {"type":"text","text":"Text "}
data: {"type":"text","text":"two."}
data: {"type":"end"}
requests to the stand-in: 2
history: [{'role': 'assistant', 'text': 'Text two.', 'reasoning': 'Thought two.'}]
```

The second part shows that the runtime sends `assistant.turn_retry` also when the provider answers with the status 500 and the attempt gave nothing. The reset then removes nothing, because one answer is one call of the model. With tools this case matters: see step 4 of the plan.

When every attempt breaks off, the stand-in gets six requests. The stream holds a piece and a `reset-step` for each of the first five attempts, then the piece of the sixth, and then the "error" message. The test in `backend/tests/test_answer_tried_again.py` compares the whole stream.

The tests fail when the thing that they guard is broken. Each fault was made in memory or in a copy outside the repository:

| Fault | What failed | Output |
|---|---|---|
| The module gives no piece for the event | The three tests of `backend/tests/test_answer_tried_again.py`. The first: "At index 2 diff: {'type': 'text', 'text': 'During the day '} != {'type': 'reset-step'}" | `without_the_handling.txt` |
| The stand-in sends the whole answer and does not break off | The two tests of the break in `backend/tests/test_model_stand_in.py` | `without_the_break.txt` |
| The reader of the page skips the message | The new unit test of the reader and the two of the chat view | `frontend_reader_skips_it.txt` |
| The chat view keeps the reasoning, the text, or the note that the text has started | The new test that the chat view drops an attempt, each time | `frontend_keeps_reasoning.txt`, `frontend_keeps_text.txt`, `frontend_keeps_text_started.txt` |
| The chat view forgets that the user closed the block by hand | The new test of the user's choice | `frontend_forgets_choice.txt` |
| The reader of the page skips the message, in the browser | The new browser test: the page showed "The sea is a Salt water, and a lot of it." | `browser_faulty_page.txt` |

What was not verified:

- In which case the runtime sends kept text again, as the release note of 2.0.15 says it can. No such case was looked for. The product drops the pieces before the event and adds up the pieces after it. So if the pieces under the new message id add up to the whole message, and every one of them comes after the event `assistant.turn_retry`, the user sees the kept text one time. A piece that the runtime sent again before that event would be dropped with the attempt. The release note does not state the order. This follows from the code and was not run.
- A stream of the real provider that breaks off, and an answer that has called a tool.
