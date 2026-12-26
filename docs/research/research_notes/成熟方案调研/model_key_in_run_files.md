# The model key in the files of a run

Written 2026-12-26. All links were read on 2026-12-26. The runs of this note used made-up keys, a new one for each run, and stand-ins on this computer. No real provider was asked. Nothing was mended: the owner chooses the way.

## How to read this note

- **(ran)** means that I ran it. **(source)** means that I read the installed source: SDK 2.0.16, `anthropic` 2.25.0, Inspect 0.3.298. **(doc)** means a page of the maker.
- Pages marked **(by a tool)** passed through a small model that gave me an answer, so details of them are unverified.
- "The key is repeated" means: the stand-in puts the key that it got into the text of its error.

## The result in short

1. In the product and in the evaluation, a repeated model key reaches one file, `events.jsonl` of the conversation. It does so after 400, 401 and 500, and after an error inside a stream. The page, the log of the backend and the database stayed clean.
2. A repeated key of the judge reaches the log of Inspect and its trace file after 400, 401 and 500, and the screen after 400 and 401.
3. No setting that I found stops either one. The hooks that work are `CopilotRequestHandler` of the SDK and `middleware` of the package `anthropic`. Both need a few lines of our own, and neither sees a key in a changed form.
4. The documentation of the Anthropic API shows no error that repeats a key. It does not promise that none does.
5. Proposal: for step 5, keys that expire soon, and the middleware for the judge. The request handler of the SDK is the way for the session file if the owner wants that closed in code.

## Where the key goes today

How it was run (ran). The product is `app.product:create_product` under uvicorn, with one user, one conversation and one message. The evaluation is the command of the project with one question. Each was started through `env -i` in `sandbox-exec`, with a home folder of its own. No connection to another computer and no write outside the scratch folder was possible. The system log of refused writes was read for one run of the product and one of the judge, both with 400: neither tried to write a file elsewhere, but for a lock of `git` that Inspect starts. The search looked for the whole key, its last 8 characters and its base64 form, also inside compressed files, and in text that the screen had broken over lines.

| Program | Error | Where the key was found | Searched, and clean |
|---|---|---|---|
| Product | 400 | `events.jsonl`: the events `hook.start` and `session.error` | A, B, C, D |
| Product | 401 | `events.jsonl`: 3 events `hook.start`, one for each of 3 requests | A, B, C, D |
| Product | 500 | `events.jsonl`: 6 events `hook.start` and one `session.error`, after 6 requests | A, B, C, D |
| Product | Error event inside a stream, then the end | The same as for 500 | A, B, C, D |
| Product | Connection closed with no answer | Nowhere | A, B, C, D, and `events.jsonl` |
| Evaluation, `--no-judge` | 400, 401, 500, error inside a stream | `events.jsonl` below the folder of runs, in the same events as in the product | A, E, F, G |
| Evaluation, `--no-judge` | Connection closed with no answer | Nowhere | A, E, F, G, and `events.jsonl` |
| Judge, 3 retries and 0 | 400 | Log of Inspect, trace file, screen | A, and `events.jsonl` |
| Judge, 3 retries and 0 | 401 | Log of Inspect, trace file, screen | A, and `events.jsonl` |
| Judge, 3 retries and 0 | 500 | Log of Inspect, trace file | A, `events.jsonl`, and the screen |
| Judge, 3 retries and 0 | Connection closed with no answer | Nowhere | A, E, F, G, and `events.jsonl` |

- **A**: every other file of the run. These are the other files of the session, the home folder and the temporary folder.
- **B**: what the backend prints and logs. **C**: both tables of the database, every row.
- **D**: what the page gets: headers and body of the start, of the stream, of the history and of the list. The page got only the fixed error text of the product.
- **E**: the log of Inspect. **F**: the screen, which is the whole output of the command. **G**: the trace file.

What the runs add to the older findings:

- **401 is not clean in the product.** The trial of 2026-12-24 found no file with the key after 401. That trial registered no hook. The product registers one, for the count of tool calls, and the runtime then writes an event `hook.start` of the type `errorOccurred` for each failed request. With the hook taken out of a copy, 401 was clean, and 400 still left the key in `session.error` (ran).
- **More forms of the leak in the session file** (ran, product): 403; an answer that is not JSON; and a key in the header `request-id`, which the runtime puts into its text. When the provider gives only the last 8 characters, they also reach the log of the backend, because the agent module looks for the whole key.
- **Both readers of step 2 were right** on the judge. More retries only make more copies: with 3 retries, a 500 gave 12 requests, 4 events in the log and more lines in the trace. In a real terminal (`script`), 401 and 500 behaved the same.
- In the log of Inspect the key is in the error of the question, in the event `model` and in the event `error`. After 400 and 401 it is also in the event `logger`.
- **The trace file can be moved.** `INSPECT_TRACE_FILE` names another file, and `INSPECT_TRACE_LEVEL` sets what goes in (source `inspect_ai/_util/logger.py`). Both were run and work. The page of Inspect on tracing names neither (by a tool). The folder also follows `HOME`.

## The ways

### For the session file of the runtime

| Way | Built on, and where found | Covers | Does not cover | Cost | Run or read |
|---|---|---|---|---|---|
| A handler for the requests to the model | `CopilotRequestHandler`, given as `models.request_handler` of the client. SDK, `copilot_request_handler.py` and `client.py` | 400, 401, 500, an error in a stream, text that is not JSON, a key in a header. The handler sees the reply before the runtime writes. The evaluation is covered too, because it uses the same module | The key in another form: its last characters stayed | About 25 lines of our own in the agent module. All traffic to the model goes through Python code of the backend: see below. The API group is marked experimental, and the README does not name it | Ran, in the product and in the evaluation |
| Our own code writes the session files | `SessionFsProvider`, SDK, `session_fs_provider.py` | 400, 401 and 500, in what is written | The key in another form. The live events still hold the key | About 60 lines of our own: ten methods. `get_session_metadata` then found no conversation, so the product answered 500 until a copy asked the folder instead. All stored conversations depend on this code | Ran with 400, 401, 500. No long conversation, no restart |
| The list of secret values of the SDK | `client.rpc.secrets.add_filter_values`, with `COPILOT_ENABLE_SECRET_FILTERING=true` | Nothing here. The list took the key, and `secrets.filter` hid it in a text. `events.jsonl` still held it | The session file | Small, but no use | Ran, with the runtime inside the process and as a process of its own |
| The hook on an error | `on_error_occurred` with `suppressOutput`. The page on it says that this hides the output from the user (by a tool) | Nothing here | The session file | No use | Ran, with 400 |
| No hook at all | Leave out `hooks` | 401 | 400: `session.error` stays | The product would lose its count of tool calls | Ran, with 400 and 401 |
| Switch the session file off | None found. The page on persistence describes no switch (by a tool). `infinite_sessions` off took away `workspace.yaml` and `checkpoints`, and `events.jsonl` stayed with the key | Nothing | The session file | The product reads its history from this file, so it needs it | Ran with 400, and read |
| Move the session files | `base_directory`, which the product uses today | Only the place | The key is still in a file | None | In use |
| Delete the conversation | `delete_session` of the SDK, or delete the folder of the run | All forms, after the fact | The time until then, and copies | The history and the token counts of that conversation are lost | Read |
| A key that expires soon | The provider: a key can be made for 3 hours, 1 day, 7 days or 30 days, and can be disabled or deleted (doc) | All forms and all places: a key in a file is of no use later | The time until it expires | No code. The owner makes a key for the run | Read |

What it costs that the traffic passes through the backend, for the handler:

- The runtime no longer opens the connection. The package `httpx` in the backend does. Every question, every answer and the key pass through it. No new computer is reached, and no package is added: the SDK brings `httpx`.
- Rules on certificates and proxies are then those of `httpx`, and not those of the runtime. The default client of the SDK has no time limit of its own; the wait of the agent module still holds (source).
- The provider got the same headers and the same size of body, but for `accept` and `accept-encoding`. So the replies come uncompressed (ran).
- An answer of 200 pieces took 0.06 seconds in place of 0.03, the median of 15 (ran, on this computer).
- The tests of the backend gave the same result on a copy with the handler as on a copy without it: 276 passed, and the same 3 failed in both, because a copy lies in another folder. The browser tests were not run on it.
- A mistake in this code would break every answer, and not only the failed ones. The handler that was tried reads each reply line by line, because one piece of the network can end inside the key.

### For the key of the judge

| Way | Built on, and where found | Covers | Does not cover | Cost | Run or read |
|---|---|---|---|---|---|
| A middleware that replaces the key in a reply with an error | The argument `middleware` of `anthropic`, on its page "SDK middleware" (doc). Inspect hands the argument on (source) | Log, trace and screen: 400, 401, 500 with 3 and 0 retries, `Bearer` in front of the key, text that is not JSON. It runs at each try. A closed connection worked as before | The key in another form: last characters and base64 stayed. A key in a header of the reply: gone from the error, but Inspect itself records the headers earlier, and one copy stayed in the log. A key in a good reply | About 12 lines in `evaluation/runner/judge.py`. The path of the traffic does not change | Ran, through the command, on a copy |
| A middleware that leaves out the whole text of an error | The same | The same places, and also last characters and base64 | A key in a header: one copy stayed in the log | About 8 lines. The run no longer says why a request failed, only the status | Ran with 400 |
| Our own HTTP client | The argument `http_client` of `anthropic` (doc), with a transport of `httpx2` | All that the first way covers, and also a key in a header and in a good reply | Last characters | About 25 lines. Inspect then leaves its own client settings out, such as its time to connect, so they must be set again | Ran with 400, 401, 500, a closed connection |
| Hooks of Inspect | `inspect_ai.hooks` | Nothing | Its text says that hooks "must not mutate them in place" (source), about the events. So a hook can only watch | No use | Read |
| Redaction of Inspect | `inspect_ai/_util/redact.py`, and pull request 6875 | Values under a name such as `api_key`, and addresses | The text of an error: "Matching is by name only" (by a tool) | It is on already | Read |
| `log_samples=False` | An argument of `eval` | The log | Trace and screen | The log loses all questions, answers and errors, so the run is of no use | Ran with 400 |
| `INSPECT_TRACE_LEVEL=CRITICAL`, or `INSPECT_TRACE_FILE` | Inspect (source) | The trace, or only its place | Log and screen | One variable | Ran with 400 |
| A key that expires soon | As above | All forms and all places | The time until it expires | No code | Read |

## Packages that replace a secret in a text

None was installed. The facts are from the data of PyPI and the pages of the projects (by a tool). The numbers of downloads were not found: the site for them could not be reached.

| Package | License in its data | Who | Latest release | Use | Fit | Criticism |
|---|---|---|---|---|---|---|
| `misprint` 0.2.0 | No license field. The README says MIT | One person | 2023-10-23 | 0 stars | The closest: `Misprinter.mask()` replaces an exact text in any string | No release for three years. The links in its data point to a project `unknown` |
| `securelogging` 1.0.1 | MIT, as a text | One person | 2025-05-16 | 0 stars, 3 commits | Logging of Python only | Both releases are of one day. Its example leaves the first and last characters of the secret |
| `loggingredactor` 0.0.7 | MIT | One person; a fork | 2026-06-30 | 7 stars | Logging of Python only, by pattern or name | It does not say whether the text of an exception is covered |
| `secretscreen` 0.6.2 | MIT | One account | 2026-12-21 | 1 star | By the name of a field and by known forms of keys | It names no list of known values. Its own words: "Not a security boundary" |
| `presidio-anonymizer` 2.2.366 | MIT | A project with three owners | 2026-10-27 | Not looked up | Made for personal data that another part has found | Brings `cryptography`. Much larger than the need |

**None is clearly better than one `replace` of Python inside a hook that a package supports.** The log and the trace of Inspect and the session file are not fed by a logger that such a package could filter. All of them would still need the same hook. `misprint` would do the one call, and is not mature by the rule of `AGENTS.md`. The outside work here is the hook, and our lines connect to it.

## What a real provider does

- The page on errors of the Anthropic API gives the form of an error and many messages word for word. None holds a key (doc).
- For a wrong key, reports of others show the message "invalid x-api-key", which names the header and not the key (by a tool; https://docs.litellm.ai/docs/errors/anthropic/authentication-error).
- The page on keys shows errors about a key. They hold no key. One names a workspace by its id (doc).
- **Unverified:** that no error ever repeats a key. No page that I read says so. The same holds for an error of a part between us and the provider.
- An error can come inside a stream after the status 200 (doc, "Streaming messages"). So a way that looks only at the status misses that case for the agent.
- Other providers differ. The help page of OpenAI speaks of comparing the key "shown in the error" (from a search result, unverified). The product can be set to another provider or address, and the risk changes then.

## Proposal

The owner chooses. This is what I would do, and why.

1. **For step 5, make two keys that expire soon**, one for the agent and one for the judge, for example for 1 day, and disable them after the runs. It is the only way that covers every form of the key and every place, and it needs no code. The provider itself advises an expiration to limit a leak (doc).
2. **For the judge, add the middleware that replaces the key.** It is a documented argument, it is small, it does not change the path of the traffic, and the reason of an error stays readable. Keep the headers of the reply: they say when to try again.
3. **For the session file, do not change the product for step 5.** The only way that worked with little code puts all traffic to the model behind an API that is marked experimental. The documentation shows no case in which the provider repeats a key. With point 1, a key in a file is soon of no use.
4. **If the owner wants the session file closed in code, take `CopilotRequestHandler`, and not `SessionFsProvider`.** Reasons for it: the product on Azure keeps its session files on a file share, its key lives long, or the provider is changed to one that repeats keys. Then it is a change of the product, with tests for 400, 401, 500, an error in a stream, and "Stop".

The cost of this proposal: with points 1 to 3 the product on Azure stays as it is today. A model key that a provider repeats would lie in `events.jsonl` on the file share until somebody finds it.

## Not done, not verified, and assumptions

- No real provider was asked, so what one really sends is not known.
- The runtime was not looked into. Why its list of secret values leaves the session file alone is not known.
- `SessionFsProvider` was tried with one message only. The request handler was tried with the type `anthropic` only, and not on Linux or Azure.
- The database was the SQLite file. A SQL Server was not run. The same code writes to both.
- The two middlewares were not tried with a judge that sends a stream. An error event inside a stream has the status 200, so the middleware, which looks at the status, would miss it. The stand-in for the judge got requests with no stream.
- Assumption: "a message through the product" is a message through its API under uvicorn, as the page sends it. No browser was used.
- The older record calls pull request 6875 of Inspect "closed". The page says that it was merged on 2026-12-02 (by a tool).
- The trials left no trace of Inspect in the real home folder, because each had a home folder of its own. The tests of the project do leave traces there, as before.

## Sources

Read on 2026-12-26.

- SDK middleware: https://platform.claude.com/docs/en/cli-sdks-libraries/middleware
- Claude API errors: https://platform.claude.com/docs/en/api/errors
- Streaming messages: https://platform.claude.com/docs/en/build-with-claude/streaming
- Authentication: https://platform.claude.com/docs/en/manage-claude/authentication
- Developer API keys: https://platform.claude.com/docs/en/manage-claude/api-keys
- Copilot SDK, README for Python: https://raw.githubusercontent.com/microsoft/copilot-sdk/main/python/README.md
- Copilot SDK, session persistence: https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/features/session-persistence.md
- Copilot SDK, error hook: https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/hooks/error-handling.md
- Copilot SDK, multi-tenancy: https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/multi-tenancy.md
- Inspect, tracing: https://inspect.aisi.org.uk/tracing.html
- Inspect, pull request 6875: https://github.com/UKGovernmentBEIS/inspect_ai/pull/6875
- `misprint`: https://pypi.org/pypi/misprint/json and https://github.com/bernardcooke53/misprint
- `securelogging`: https://pypi.org/pypi/securelogging/json and https://github.com/Expl0dingBanana/securelogging
- `loggingredactor`: https://pypi.org/pypi/loggingredactor/json and https://github.com/armurox/loggingredactor
- `secretscreen`: https://pypi.org/pypi/secretscreen/json and https://github.com/featurecreep-cron/secretscreen
- `presidio-anonymizer`: https://pypi.org/pypi/presidio-anonymizer/json
- A wrong key at the Anthropic API, as others report it: https://docs.litellm.ai/docs/errors/anthropic/authentication-error
- OpenAI, wrong key, from a search result only: https://help.openai.com/en/articles/6882433-incorrect-api-key-provided
- Installed source: `copilot` 2.0.16 (`copilot_request_handler.py`, `session_fs_provider.py`, `client.py`, `session.py`, `_generated/rpc.py`), `anthropic` 2.25.0 (`_middleware.py`, `_base_client.py`), `inspect_ai` 0.3.298 (`_util/logger.py`, `_util/trace.py`, `_util/redact.py`, `hooks/_hooks.py`, `model/_providers/anthropic.py`, `model/_providers/util/hooks.py`).
