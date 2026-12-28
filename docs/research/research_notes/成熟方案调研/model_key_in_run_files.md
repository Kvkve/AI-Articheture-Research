# The model key in the files of a run

Written 2026-12-26. All links were read on 2026-12-26. The runs of this note used made-up keys, a new one for each run, and stand-ins on this computer. No real provider was asked. The trials mended nothing. Later on the same day the owner chose a way for step 5, and the part for the judge was built: see "The owner's choice".

## How to read this note

- **(ran)** means that I ran it. **(source)** means that I read the installed source: SDK 2.0.16, `anthropic` 2.25.0, Inspect 0.3.298. **(doc)** means a page of the maker.
- Pages marked **(by a tool)** passed through a small model that gave me an answer, so details of them are unverified.
- "The key is repeated" means: the stand-in puts the key that it got into the text of its error.

## The result in short

1. In the product and in the evaluation, a repeated model key reaches one file, `events.jsonl` of the conversation. It does so after 400, 401 and 500, and after an error inside a stream. The page, the log of the backend and the database stayed clean.
2. A repeated key of the judge reaches the log of Inspect and its trace file after 400, 401 and 500, and the screen after 400 and 401.
3. No setting that I found stops either one. The hooks that work are `CopilotRequestHandler` of the SDK and `middleware` of the package `anthropic`. Both need a few lines of our own, and neither sees a key in a changed form. For the product on Azure there is also a way with no long-lived key at all: tokens that live for an hour. It was read, not run.
4. The documentation of the Anthropic API shows no error that repeats a key. It does not promise that none does.
5. The owner chose for step 5: keys that expire, and the middleware for the judge. For the product on Azure the owner chose a trial of short-lived tokens, after task 5.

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

What a finder of the key could do: send requests with it, at the cost of the owner's account, until the key expires, is disabled or is deleted.

Nobody has looked at the session files of real runs. Only the owner can search them, because the search needs the real key. The same search after step 5, before the keys are deleted, shows whether the real provider repeated a key in those runs. An empty result does not prove that it never does. The logs of Inspect are packed, so a search must unpack them first.

## The ways

### For the session file of the runtime

| Way | Built on, and where found | Covers | Does not cover | Cost | Run or read |
|---|---|---|---|---|---|
| A handler for the requests to the model | `CopilotRequestHandler`, given as `models.request_handler` of the client. SDK, `copilot_request_handler.py` and `client.py` | 400, 401, 500, an error in a stream, text that is not JSON, a key in a header. The handler sees the reply before the runtime writes. The evaluation is covered too, because it uses the same module | The key in another form: its last characters stayed | About 25 lines of our own in the agent module. All traffic to the model goes through Python code of the backend: see below. The mark "experimental" is on the group below it, `LlmInferenceHandler` in `_generated/rpc.py`. `CopilotRequestHandler` itself has no such mark. The README does not name it. A smaller form reads only the replies with an error and misses an error inside a stream (ran for 400, 401 and 500; the stream by reading) | Ran, in the product and in the evaluation |
| Our own code writes the session files | `SessionFsProvider`, SDK, `session_fs_provider.py` | 400, 401 and 500, in what is written | The key in another form. The live events still hold the key | About 60 lines of our own: ten methods. `get_session_metadata` then found no conversation, so the product answered 500 until a copy asked the folder instead. All stored conversations depend on this code | Ran with 400, 401, 500. No long conversation, no restart |
| The list of secret values of the SDK | `client.rpc.secrets.add_filter_values`, with `COPILOT_ENABLE_SECRET_FILTERING=true` | Nothing here. The list took the key, and `secrets.filter` hid it in a text. `events.jsonl` still held it | The session file | Small, but no use | Ran, with the runtime inside the process and as a process of its own |
| The hook on an error | `on_error_occurred` with `suppressOutput`. The page on it says that this hides the output from the user (by a tool) | Nothing here | The session file | No use | Ran, with 400 |
| No hook at all | Leave out `hooks` | 401 | 400: `session.error` stays | The product would lose its count of tool calls | Ran, with 400 and 401 |
| Switch the session file off | None found. The page on persistence describes no switch (by a tool). `infinite_sessions` off took away `workspace.yaml` and `checkpoints`, and `events.jsonl` stayed with the key | Nothing | The session file | The product reads its history from this file, so it needs it | Ran with 400, and read |
| Move the session files | `base_directory`, which the product uses today | Only the place | The key is still in a file | None | In use |
| Delete the conversation | `delete_session` of the SDK, or delete the folder of the run | All forms, after the fact | The time until then, and copies | The history and the token counts of that conversation are lost | Read |
| A key that expires | The provider: a key can be made for 3 hours, 1 day, 7 days, 30 days or until a chosen date (doc) | All forms and all places: a key in a file is of no use later | The time until it expires | No code. The expiration cannot be changed after the key is made, so it must be long enough for the whole run. An organization can set a maximum. A disabled key can be turned on again; "Delete is permanent" (doc). For the product: it stops answering when the key expires, until the owner sets a new one | Read |
| A token that lives for about an hour, for the product on Azure | The provider: Workload Identity Federation (doc). The SDK: `bearer_token_provider`, a field of `NamedProviderConfig` in `copilot/session.py` | All forms and all places, because no long-lived key is on Azure any more | The life of one token. A repeated token would still be written into the session file | See "The token way" below | Read, not run |
| The sign-in with the command line tool `ant` of the provider | The page "Authentication": a short-lived token on the owner's own computer, with no key to create (doc) | The same, for a run on the owner's computer | The life of the token | It fits step 5 less well. It is one more tool to install. Nothing renews a token that is copied out of it (inference). The command of the project removes `ANTHROPIC_AUTH_TOKEN` | Read |
| A proxy in front of the provider | `sub_filter` of nginx; "Modify Body" of mitmproxy | What its rule finds | nginx acts on HTML only and on the first match only, unless it is told otherwise (by a tool). "Modify Body" of mitmproxy 12.3.2 has no effect on streamed bodies (by the check for hand-made parts, not read by me). No gateway was found that says that it removes a key from the text of an error (by the same check) | One more program, which sees all traffic and must be kept up | Read |
| A list of allowed IP addresses | The provider, in beta (doc) | It hides nothing. It is a second limit: a leaked key works only from the listed addresses | A finder behind a listed address | A setting for the whole organization, which can lock people out. The addresses of the product on Azure must be known and stay the same | Read |

What it costs that the traffic passes through the backend, for the handler:

- The runtime no longer opens the connection. The package `httpx` in the backend does. Every question, every answer and the key pass through it. No new computer is reached, and no package is added: the SDK brings `httpx`.
- Rules on certificates and proxies are then those of `httpx`, and not those of the runtime. The default client of the SDK has no time limit of its own; the wait of the agent module still holds (source).
- The provider got the same headers and the same size of body, but for `accept` and `accept-encoding`. So the replies come uncompressed (ran).
- An answer of 200 pieces took 0.06 seconds in place of 0.03, the median of 15 (ran, on this computer).
- The tests of the backend gave the same result on a copy with the handler as on a copy without it: 276 passed, and the same 3 failed in both, because a copy lies in another folder. The browser tests were not run on it.
- A mistake in this code would break every answer, and not only the failed ones. The handler that was tried reads each reply line by line, because one piece of the network can end inside the key.

#### The token way, for the product on Azure

All of this is read, and none of it was run.

- **How it works** (doc). The product runs with a managed identity, an account that Azure gives to a program. Azure gives the program a signed token for it. The program sends that token to the provider and gets an access token back. The access token lives between 1 minute and 24 hours, 1 hour by default. The assistant in the console of the provider fills in 10 minutes. It also lives at most two times as long as what is left of the token of Azure.
- **Where it enters the SDK** (source). `bearer_token_provider` is a function of ours that the runtime calls for a token. It wins over a fixed key, and the token goes out in the header `Authorization`.
- **What it gives.** The program asks for each new token by itself, so nobody makes one by hand. No long-lived key is on Azure. The cause is gone, for every form and every place. The traffic keeps its path. The project has a managed identity on Azure already, and `azure-identity` is in the lock file of the backend. The page of the provider names that library as a way to get the token of Azure.
- **What must be set up once.** At the provider, by an admin of the organization: an issuer, a service account and a rule. In Microsoft Entra: one app registration with its service principal. Two details break it when they are missed (doc). The longest life of a token of Azure must be raised to 86400 seconds at the issuer, because a managed identity gets tokens for up to 24 hours. And the rule must name the one identity, or every identity of the tenant could use it.
- **What must be built.** Something must do the exchange and renew the token in time: the package `anthropic`, which has it ready and which the product does not have today, or a small request of our own.
- **What does not fit yet.** The field, and the way of naming a provider that the product uses today, are marked experimental. `_without_key` in `backend/app/agent.py` cleans only the fixed key of the settings, so it would not clean such a token out of the errors that the module gives out. `begin_answer` refuses a message when no fixed key is set. The way works for this provider only.
- **Not verified:** whether the runtime takes such a token for the type `anthropic`. A trial needs the provider, Azure and the owner's word.

### For the key of the judge

| Way | Built on, and where found | Covers | Does not cover | Cost | Run or read |
|---|---|---|---|---|---|
| A middleware that replaces the key in a reply with an error | The argument `middleware` of `anthropic`, on its page "SDK middleware" (doc). Inspect hands the argument on (source) | Log, trace and screen: 400, 401, 500 with 3 and 0 retries, `Bearer` in front of the key, text that is not JSON. It runs at each try. A closed connection worked as before | The key in another form: last characters and base64 stayed. A key in a header of the reply: gone from the error, the trace and the screen, but Inspect itself records the id of each reply earlier, from the header `request-id`, and one copy stayed in the log: see below. A key in a good reply, with the status 200: it passes unchanged. An error inside a stream: see below | About 30 lines in `evaluation/runner/judge.py`, as built. The path of the traffic does not change | Ran, through the command, on a copy. Then built, with tests |
| A middleware that leaves out the whole text of an error | The same | The same places, and also last characters and base64 | A key in a header: one copy stayed in the log | About 8 lines. The run no longer says why a request failed, only the status | Ran with 400 |
| Our own HTTP client | The argument `http_client` of `anthropic` (doc), with a transport of `httpx2` | All that the first way covers, and also a key in a header and in a good reply | Last characters | About 25 lines. Inspect then leaves its own client settings out, such as its time to connect, so they must be set again | Ran with 400, 401, 500, a closed connection |
| Hooks of Inspect | `inspect_ai.hooks` | Nothing | Its text says that hooks "must not mutate them in place" (source), about the events. So a hook can only watch | No use | Read |
| Redaction of Inspect | `inspect_ai/_util/redact.py`, and pull request 6875 | Values under a name such as `api_key`, and addresses | The text of an error: "Matching is by name only" (by a tool) | It is on already | Read |
| `log_samples=False` | An argument of `eval` | The log | Trace and screen | The log loses all questions, answers and errors, so the run is of no use | Ran with 400 |
| `INSPECT_TRACE_LEVEL=CRITICAL`, or `INSPECT_TRACE_FILE` | Inspect (source) | The trace, or only its place | Log and screen | One variable | Ran with 400 |
| A key that expires | As above | All forms and all places | The time until it expires | No code | Read |

**The middleware and a header of the reply.** The package `anthropic` puts the header `request-id` into the text of its error. The version of the trials replaced the key in the headers too. The first version that was built, at the commit `6bde902`, did not, and `reviewer` ran it with the key in that header: after a 400 there were 15 copies in the log, 1 in the trace and 1 on the screen; after a 401 there were 11, 3 and 1. Now the values of the headers get the same replace. After a 400 and after a 401, one copy stays, in the log: in the field `request_ids` of the event `model`, which Inspect fills before the middleware runs. The trace and the screen are clean (ran).

**The middleware and a stream.** `reviewer` found this gap. Inspect asks for a stream by itself when the limit of output tokens is 8192 or more (`AUTO_STREAMING_MAX_TOKENS`), or when thinking is asked for. An error inside a stream comes after the status 200, so the middleware lets it pass. `reviewer` ran it with a limit of 9000: the whole key was in the log and in the trace. The default of the project is 8000, so only a changed setting would open the gap. It is closed now: `make_judge` gives the argument `streaming=False` of Inspect's provider class, which wins over both reasons (source). A test runs with 9000 and sees no request for a stream. Above about 21,300 the package `anthropic` refuses a request that is not a stream, before it is sent. Each question then gets a clear error, and the judge gets no request (ran with 30,000).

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
- The page "Authentication" names one more error 401 and its text, for a request from a browser. It holds no key (doc).
- The page on keys shows errors about a key. They hold no key. One names a workspace by its id (doc).
- **Unverified:** that no error ever repeats a key. No page that I read says so. The same holds for an error of a part between us and the provider.
- An error can come inside a stream after the status 200 (doc, "Streaming messages"). So a way that looks only at the status misses that case for the agent.
- Other providers differ. The help page of OpenAI speaks of comparing the key "shown in the error" (from a search result, unverified). The product can be set to another provider or address, and the risk changes then.

## The owner's choice

**For step 5**, on 2026-12-26, in the question dialog, the owner chose the first option, "过期密钥 + 评分侧拦截 (Recommended)". In English, as it was asked:

- The owner makes two keys in the console of the provider that expire after 1 day, one for the agent and one for the judge, and deletes them after the runs.
- The evaluation gets about 12 lines on the argument `middleware` of the package `anthropic`, which replace the key in the text of an error.
- After the runs the files are searched for the key.
- The code of the product does not change.

The middleware is built, in `evaluation/runner/judge.py`. It is longer than the 12 lines that were named, because it keeps the headers of the reply, takes the key out of them, and carries its types.

**For the product on Azure**, on the same day and also in the dialog. The owner first asked two questions back, "没有解决办法吗" and "短期令牌？每次都要我去创建新的吗". The main agent answered each. Then the owner chose "同意，任务 5 之后试验 (Recommended)": a trial of the token way after task 5. It is task 10 of the second milestone in `docs/tasks.md`. The owner does the setup once, and each command for Azure is asked about before it is run. If the trial fails, the request handler is used.

Nothing is built for it yet. Until then, a model key that a provider repeats would lie in `events.jsonl` on the file share until somebody finds it.

## The proposal for the product on Azure, before the owner chose

1. The choice for a key that lives long is between two ways in code. **The token way removes the cause:** there is no long-lived key that could leak, in any form or place. **The request handler hides one symptom:** the whole key in the session file.
2. I would try the token way first. It needs a trial with the provider and Azure, because nobody has seen the runtime take such a token.
3. If the trial fails, or the product is set to another provider, take `CopilotRequestHandler`, and not `SessionFsProvider`. Then test 400, 401, 500, an error in a stream, and "Stop".
4. A third choice needs no code: a key that expires, or that the owner replaces from time to time. The product stops answering when the key expires, until a new one is set.

## Not done, not verified, and assumptions

- No real provider was asked, so what one really sends is not known.
- The runtime was not looked into. Why its list of secret values leaves the session file alone is not known.
- `SessionFsProvider` was tried with one message only. The request handler was tried with the type `anthropic` only, and not on Linux or Azure.
- The database was the SQLite file. A SQL Server was not run. The same code writes to both.
- The token way, the sign-in with `ant`, the proxies and the list of IP addresses were only read.
- Assumption: "a message through the product" is a message through its API under uvicorn, as the page sends it. No browser was used.
- Pull request 6875 of Inspect is closed and merged, on 2026-12-02 (by a tool).
- The trials left no trace of Inspect in the real home folder, because each had a home folder of its own. The tests of the project do leave traces there, as before.

## Sources

Read on 2026-12-26.

- SDK middleware: https://platform.claude.com/docs/en/cli-sdks-libraries/middleware
- Claude API errors: https://platform.claude.com/docs/en/api/errors
- Streaming messages: https://platform.claude.com/docs/en/build-with-claude/streaming
- Authentication: https://platform.claude.com/docs/en/manage-claude/authentication
- Workload Identity Federation: https://platform.claude.com/docs/en/manage-claude/workload-identity-federation
- The same with Microsoft Entra ID: https://platform.claude.com/docs/en/manage-claude/wif-providers/azure
- The same, reference: https://platform.claude.com/docs/en/manage-claude/wif-reference
- IP allowlisting: https://platform.claude.com/docs/en/manage-claude/ip-allowlist
- `sub_filter` of nginx: https://nginx.org/en/docs/http/ngx_http_sub_module.html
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

## The search for the keys after the runs

Added on 2026-12-28, for step 5 of task 5. After each paid command the files of the runs are searched for the two keys, and one more time at the end. This section compares the ways to do it.

**Where the facts come from.** The check for hand-made parts read the plan of the search on 2026-12-28 and looked at each way. It read all web pages through a small model that sums a page up, so the details from the web are second-hand. "Ran" marks what `implementer` ran on the same day. All links were read on 2026-12-28.

**What the search must do.** Look for the exact text of two keys in three places: the session files (plain text), the logs of Inspect (`.eval`, a zip archive) and the traces of Inspect (`.log.gz`, or `.log` after a process that was killed). A key is never on a command line, in a file or on the screen. A file that cannot be read never counts as clean.

### The ways

| Way | Fits | What speaks for it or against it |
|---|---|---|
| **1. Python's standard library and what Inspect brings. Taken** | yes | `getpass`, `pathlib`, `gzip` and `zipfile`. `zipfile` cannot read the logs alone: Inspect packs them with zstd, zip method 93, and Python reads that from 3.14 on (https://docs.python.org/3/library/zipfile.html). The import of the public module `inspect_ai.log` gives `zipfile` that support, through the package `zipfile-zstd`, which Inspect brings. A weak point: the last release of that package, 0.0.4, is of 2021-12-08. It comes with Inspect, falls away with Python 3.14, and is no choice of this search. Ran: without the import a log gives `NotImplementedError`, and with it all members are read. `getpass` can fall back to a text that the screen shows, with a `GetPassWarning` (https://docs.python.org/3/library/getpass.html), so the command stops on that warning |
| 2. Tools of macOS in a shell script | no | `grep -f -` takes the text from standard input, and `zgrep` reads gzip. But `unzip` 6.00 and `bsdtar` (libarchive 3.7.4) have no zstd. Ran: both refuse a real log of a dry run. In the shell of an agent here, `grep` is another program than in the owner's terminal, so a trial by an agent would not prove the owner's command |
| 3. `ugrep` 7.8.5 of 2026-09-15, BSD-3-Clause, by Robert van Engelen (Genivia), about 3,360 stars | probably | https://github.com/Genivia/ugrep. `-z` reads zip and gzip, and its source handles zip method 93 when it is built with zstd (https://raw.githubusercontent.com/Genivia/ugrep/master/src/zstream.hpp), as the formula of Homebrew does (https://formulae.brew.sh/api/formula/ugrep.json). `-F` takes an exact text, `-c` prints counts only, `--stats` gives the number of files (https://ugrep.com/). It could do most of the search. It is a new tool on the owner's computer, with a read of the parts inside it first, and two runs are needed to tell the keys apart. Unverified: that it reads a real `.eval` file, and that `-f -` works together with `-z -r` |
| 4. `ripgrep` 16.0.0 of 2026-11-22, the Unlicense, by BurntSushi | no | Its guide names gzip, zstd and others for `-z`, and not zip (https://raw.githubusercontent.com/BurntSushi/ripgrep/master/GUIDE.md) |
| 5. `scan-for-secrets` 0.3 of 2026-04-06, Apache-2.0, by Simon Willison, 105 stars | no | Made for exact known values. It also finds a key in an escaped form, as in JSON or in an address, which the project's command does not. It skips binary files, names no archives and prints the first four characters of the key (https://github.com/simonw/scan-for-secrets) |
| 6. `ripgrep-all` 0.10.10 of 2025-11-09, by phiresky | no | AGPL-3.0, which is not in the list of `AGENTS.md`. By default it keeps the text that it unpacked in a cache on disk (https://github.com/phiresky/ripgrep-all) |
| 7. Inspect Scout, `inspect-scout` 0.7.2 of 2026-12-16, MIT, by Meridian Labs, by its address | no | It searches logs of Inspect, and writes its results to disk. Nothing was found on traces or session files (https://meridianlabs-ai.github.io/inspect_scout/) |
| 8. Commands of Inspect itself, 0.3.298, MIT, by the UK AI Security Institute | no | `inspect trace dump --filter` takes the text as an argument, so the key would be in the list of processes, and it prints what it finds. `inspect log dump` prints one log and searches nothing (https://inspect.aisi.org.uk/tracing.html, https://inspect.aisi.org.uk/eval-logs.html) |
| 9. Scanners for secrets | no | They are made for the known forms of keys. `gitleaks` 8.30.1 of 2026-03-21, MIT (https://github.com/gitleaks/gitleaks), comes nearest: an exact text can be a rule, the rules can come from the variable `GITLEAKS_CONFIG_TOML` with no file, and `--redact` hides a find (https://raw.githubusercontent.com/gitleaks/gitleaks/master/README.md); its library for archives knows zstd in a zip (https://raw.githubusercontent.com/mholt/archives/main/zip.go). What speaks against it: it skips some files with only a debug line, and goes on after several errors of reading (https://raw.githubusercontent.com/gitleaks/gitleaks/master/sources/file.go). That breaks the rule that an unread file never counts as clean. And the key would sit in a rule that is given to another program. The first form of this row gave a wrong reason. `trufflehog` 3.101.0 of 2026-12-22, AGPL-3.0: by default it sends a key that it finds to the provider to test it (https://github.com/trufflesecurity/trufflehog). `detect-secrets` 1.5.0 of 2024-05-06, Apache-2.0 (https://pypi.org/project/detect-secrets/). `credsweeper` 1.21.2 of 2026-12-26, MIT, by Samsung: its reading of archives is marked experimental (https://credsweeper.readthedocs.io/en/latest/guide.html) |
| 10. `ztgrep`, Apache-2.0, 8 stars | no | Not mature: the last push is of 2022-03-11, and no release is shown. It takes the text as an argument, so the key would be in the list of processes, and by default it skips zip files over 10 MB (https://github.com/sclevine/ztgrep). The second read for hand-made parts found it |

- **What the rows do not have.** Who maintains the other scanners, and how widely the tools with no number are used, was not recorded. Nobody searched for criticism of each tool as such.
- **The cost.** Each tool of the table is free of charge. The cost is the work: an install, a read of its parts and a trial.
- **What leaves the machine.** With the chosen way, nothing: the command opens no connection. `trufflehog` is the one tool of the table for which the report says that it sends what it finds.
- The facts on `gitleaks` and `ztgrep` come from the check for hand-made parts of the finished change, on 2026-12-28. It read them through a small model too, and ran nothing.

### The choice

The main agent chose the first way on 2026-12-28, under the owner's standing words, as a choice that is not major. The reasons: nothing is installed; the test is in the project's own checks; and two rules are easier to hold in a command of one's own: nothing of the content is printed, and a file that cannot be read is named and never counted as clean. **The owner can choose `ugrep` in its place.** The cost would be one install, one read of its license and parts, and a trial on a real `.eval` file.

### What was built

`evaluation/runner/search_for_keys.py`. How it is started and what it prints is in `real_runs_prepared.md`, sections 1.5 and 2.5. It takes each key from the variable that the runs use, and asks for one that is not set. Exit code 1: a key was found. 2: nothing was found, but something could not be read, or a place was empty or missing, or the search broke off, which one line says. 0: everything was read and is clean. `--only judge` or `--only agent` searches for one key, and the command then says which one it leaves out.

- A file is opened as an archive when its name ends in `.eval` or `.writing`, or when `is_zipfile` of Python says that it is one. Inspect writes a log first as `.inspect_tmp_<random>.writing` in the same folder (`_util/atomic_write.py`), and a killed process can leave it. The first form of the command read such a file as plain bytes, and called it clean: `reviewer` found that. A half-written one, and an archive with no member, count as not read.
- No key is typed behind the command: a usage error would print it back.
- The folder of the traces is the one that `platformdirs` names for "inspect_ai". Inspect asks the same package in the same way. Its public command `inspect trace list --json` names the files too, and was not taken: it would be one more process, and it does not name the folder `samplebuffer`. **When the version of Inspect changes, look again where it puts the traces**: the command and its tests rest on the same place, so no test would show a move.
- The source of Inspect says what removes old traces: `rotate_trace_files` in `_util/trace.py`, which runs when the logger of Inspect starts, in `eval` and in some of its commands. The search imports Inspect and does not start that logger. A test and the runs by hand hold this.

### What it does not cover

- A part of a key, or a key in another form or coding. Keys that expire are the cover for that.
- Old bytes that a `.eval` file could still hold outside its listed members. `zipfile` does not see them.
- A database file in `samplebuffer`: a text there can be split over two pages. The folder is searched as bytes when it holds a file, and a line says that a clean result says less.
- Traces that Inspect has removed already, and a trace that the variable `INSPECT_TRACE_FILE` sent to another place. The shell of the runs does not set that variable.
- A packed file of a kind that is no zip and no `.gz`, and a broken archive under an unknown name. They are read as plain bytes. Nothing is known that writes one there.
- A plain file that holds a key and has a zip archive behind its text. `is_zipfile` says that it is an archive, so only its members are read, and the text in front is not searched. `reviewer` made such a file in the second read, and the search called it clean. Nothing is known that writes one there.
- The ending `.writing` is the name that Inspect 0.3.298 gives a log while it writes it. When the version of Inspect changes, look again at that name, and at the place of the traces.
- Other places, such as the window of the terminal, or a copy of the logs.
- An empty result does not prove that the provider never repeats a key.
