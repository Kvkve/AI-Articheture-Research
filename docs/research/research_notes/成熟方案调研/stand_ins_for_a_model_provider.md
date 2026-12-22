# Ready-made stand-ins for a model provider

Access date of every web page and search: 2026-12-22 (US Eastern Time). Nothing was run. Nothing was installed. No file was downloaded.

## How to read the labels

- READ: I fetched the page. The fetch tool passes a page through a small model first, so quotes, numbers and dates may be slightly off. I did not read any web page verbatim in full. For long pages (the aimock changelog, `helpers.ts`) the tool saw only the first 100,000 characters.
- SOURCE: I read the lines myself in this repository.
- SNIPPET: I saw only a search result summary. Treat as a lead.
- INFERENCE: my own reasoning.
- Kinds of evidence: MEASURED (a count or data from a registry), VENDOR (a maker's claim about its own product), ONE PERSON (one account).
- Publication date: the date of a release or an issue is given where the page had one. Documentation pages and repository pages showed no date. For those, only the access date applies.

## Main points

1. A mature outside server exists that does most of the job: **aimock** (`@copilotkit/aimock`). It is MIT, version 1.61.0 was released on 2026-12-21, and npm counts 3,222,484 downloads from 2026-11-21 to 2026-12-20. It is a real HTTP server for the Anthropic Messages API. [repo](https://github.com/CopilotKit/aimock), [releases](https://api.github.com/repos/CopilotKit/aimock/releases?per_page=3), [downloads](https://api.npmjs.org/downloads/point/last-month/@copilotkit/aimock) (READ; MEASURED)
2. It can hold a stream and let a test release it (`hold`, since 1.50.0, 2026-12-07). Release works over plain HTTP, so Python can do it. I saw this in no other LLM mock server. [streaming physics](https://aimock.copilotkit.dev/streaming-physics/), [control API](https://aimock.copilotkit.dev/control-api/), [changelog](https://github.com/CopilotKit/aimock/blob/main/CHANGELOG.md) (READ; VENDOR)
3. It needs Node.js 20.15 or newer. The package has no runtime dependencies. [package.json](https://raw.githubusercontent.com/CopilotKit/aimock/main/package.json), [registry](https://registry.npmjs.org/@copilotkit/aimock/latest) (READ). This repository already uses Node for the frontend, in the checks too (`.github/workflows/checks.yml` reads `frontend/.nvmrc`; SOURCE).
4. Three behaviours differ from the project's own stand-in: the recorded request hides the model key, "silence" done with `hold` still sends the response headers, and text is cut by character count unless the test writes the raw events. Details in section 3.
5. The hold feature is two weeks old and the project changes very fast. A short trial must come before the switch.
6. The name `llmock` means two different things. The npm package by CopilotKit is the old name of aimock. The `llmock` on PyPI is another project by one person. The PyPI one, `fakellm` and `mockllm` show no way to hold a stream on demand. `mockllm` comes from a repository that is now archived. `llmposter` is AGPL-3.0, which the project rules do not accept without asking.
7. The Copilot SDK's own tests use a record-and-replay proxy in TypeScript, set up for GitHub's own model service. I found no Anthropic path under a key of one's own. An open issue (2026-04-15) asks for one.
8. Record-and-replay libraries such as VCR.py cannot fit. They patch Python HTTP libraries inside the test process.
9. `pytest-httpserver` can probably carry the HTTP part of the project's own stand-in, including holding. It does not carry the Anthropic event format. It would save little code.

## Comparison table

The six points: (1) real server, (2) Messages API with text, tool use, thinking, usage, errors, (3) script each answer in order from Python or a file, (4) hold a stream until the test lets go, (5) record requests, (6) start and stop in pytest on a free port.

| Candidate | License | Latest release, maintainer | Use | Points met | Cost | Verdict |
|---|---|---|---|---|---|---|
| [aimock](https://github.com/CopilotKit/aimock) | MIT ([LICENSE](https://raw.githubusercontent.com/CopilotKit/aimock/main/LICENSE), read) | 1.61.0, 2026-12-21; CopilotKit, mostly one person | 1,063 stars; 3.2M npm downloads a month | 1 to 6 (3, 4, 6 need a trial) | Node 20.15+ | **Recommended** |
| [pytest-httpserver](https://pypi.org/pypi/pytest-httpserver/json) as a base | MIT (registry and GitHub) | 1.2.1, 2026-11-10; csernazs | 257 stars; already in this project | 1, 3, 5, 6; 4 by own code; 2 not at all | Already installed (Werkzeug) | Next best, as a base only |
| [MockServer](https://github.com/mock-server/mockserver-monorepo) | Apache-2.0 (repo page) | [9.4.1, 2026-12-01](https://api.github.com/repos/mock-server/mockserver-monorepo/releases/latest) | 5.0k stars | 1, 2 (thinking blocks not shown), 3, 4 by "breakpoints", 5, 6 | Java or Docker | Possible, too heavy |
| [stuntllm](https://pypi.org/pypi/stuntllm/json) | Apache-2.0 (registry) | 0.2.0, 2026-12-17; one person | [0 stars, created 2026-12-11](https://api.github.com/repos/jsvisa/stuntllm) | 1, 2, 3, 5, 6; not 4 | starlette, uvicorn, websockets, pydantic | Not mature; no hold |
| [llmock (PyPI)](https://pypi.org/pypi/llmock/json) | MIT (registry) | 0.2.2, 2026-09-24; one person | [1 star](https://api.github.com/repos/JulienRabault/LLMock) | 1, 2 (thinking not named), 3 partly, 5, 6; not 4 | FastAPI, uvicorn, httpx, typer | No use shown; no hold |
| [fakellm (PyPI)](https://pypi.org/pypi/fakellm/json) | MIT (registry) | 0.3.5, 2026-05-22; one person | [6 stars](https://api.github.com/repos/1dg618/fakellm) | 1, 2 (thinking not named), 3 by YAML rules; not 4 | FastAPI, uvicorn, click | No hold; quiet since May |
| [mockllm](https://pypi.org/pypi/mockllm/json) | Apache-2.0 (registry) | 0.0.8, 2025-09-18 | [104 stars, archived](https://api.github.com/repos/lukehinds/mockllm) | 1; 2 only text and streaming; not 4 | FastAPI, tiktoken and more | Archived |
| [llmposter](https://github.com/SkillDoAI/llmposter) | **AGPL-3.0** ([Cargo.toml](https://raw.githubusercontent.com/SkillDoAI/llmposter/main/Cargo.toml)) | 0.5.0, date not found | 4 stars | 1, 2 partly, 3, 5; not 4 | Rust binary | License not accepted |
| [mock-llm-server](https://github.com/acus9345/mock-llm-server) | MIT | no releases shown | 2 stars | 1, 2, 3, 5, 6; not 4 | Node | No use shown |
| [llm-mock-server](https://github.com/theblixguy/llm-mock-server) | MIT | no releases shown | 5 stars | 1, 2 partly (no cache counts), 5; not 4 | Node | No use shown |
| [AkaraChen/fakellm](https://github.com/AkaraChen/fakellm) | MIT | no releases; **archived** | 1 star | hangs a request, no mid-stream release seen | Rust | Archived |
| [pytest-mockllm](https://pypi.org/pypi/pytest-mockllm/json) | MIT | 0.4.0, 2026-10-19 | not checked | **not 1**: works inside the test process | none | Cannot fit |
| [VCR.py](https://vcrpy.readthedocs.io/en/latest/installation.html) | MIT ([GitHub](https://api.github.com/repos/kevin1024/vcrpy)) | release not checked; pushed 2026-12-20 | 3,028 stars | **not 1**: patches Python HTTP libraries | small | Cannot fit |
| [WireMock](https://wiremock.org/docs/simulating-faults/) | Apache-2.0 ([LICENSE](https://raw.githubusercontent.com/wiremock/wiremock/master/LICENSE.txt)) | [3.13.3, 2026-12-15](https://api.github.com/repos/wiremock/wiremock/releases/latest) | not checked | no hold and no SSE on the page read | Java or Docker | Does not fit on what was read |
| [Mockoon](https://api.github.com/repos/mockoon/mockoon) | MIT | [v9.12.0, 2026-12-21](https://api.github.com/repos/mockoon/mockoon/releases/latest) | 8,518 stars | not checked (docs page gave 404) | Node | Not judged |
| [LiteLLM mock responses](https://docs.litellm.ai/docs/completion/mock_requests) | MIT outside `enterprise/` ([LICENSE](https://raw.githubusercontent.com/BerriAI/litellm/main/LICENSE)) | not checked | not checked | the page read shows a library call with text and streaming only | large package | Does not fit on what was read |

Star counts come from the GitHub API or the repository page. All table facts are READ. "Use" is MEASURED. Feature facts are VENDOR.

"Points met" is my judgement from the maker's pages (INFERENCE). Where a page is silent about holding, "not 4" means "not described", not "proven absent".

Data that leaves the machine: all candidates can run on the local machine. For aimock, I saw no telemetry and no update check in [cli.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/cli.ts), and no runtime dependencies. I did not read the other source files. Real providers are called only in its record or proxy mode, which is off by default ([README](https://raw.githubusercontent.com/CopilotKit/aimock/main/README.md)). Fixtures can also be loaded from a web address if one is given. (READ; VENDOR) Do not turn record mode on in tests. Data flows of the other candidates were not checked.

## 1. aimock in detail

It started as `llmock` and was renamed at version 1.7.0 ([repo](https://github.com/CopilotKit/aimock), READ; rename also seen as SNIPPET).

### Fit to the six points

| Point | Fit | Basis |
|---|---|---|
| 1. Real local server | Yes. Listens on 127.0.0.1 by default | [cli.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/cli.ts) |
| 2. Messages API: text, tool use, thinking, usage, errors | Yes by the maker's pages | table below |
| 3. Script answers in order from Python or a file | Yes: JSON files or HTTP, order by `sequenceIndex`. Order behaviour needs a trial | [sequential responses](https://aimock.copilotkit.dev/sequential-responses/) |
| 4. Hold until released | Yes, over HTTP. The Python plugin has no method for it | [streaming physics](https://aimock.copilotkit.dev/streaming-physics/) |
| 5. Record requests | Yes, but the key is hidden | [journal.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/journal.ts) |
| 6. Start and stop in pytest on a free port | Yes: `--port 0`, the address is read from the output, then a health check | [_server.py](https://raw.githubusercontent.com/CopilotKit/aimock/main/packages/aimock-pytest/src/aimock_pytest/_server.py) |

All rows: READ; VENDOR for feature claims.

### What it covers

| Need | What aimock has | Source |
|---|---|---|
| `POST /v1/messages` with streaming | yes, with the normal event sequence | [Claude Messages](https://aimock.copilotkit.dev/claude-messages/) |
| One or two `tool_use` blocks | `toolCalls` is a list; `blocks` sets the order with text | [fixtures](https://aimock.copilotkit.dev/fixtures/) |
| Thinking block | `reasoning` field; signature sent as `signature_delta` | [fixtures](https://aimock.copilotkit.dev/fixtures/), [messages.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/messages.ts) |
| Usage with cache read and write | `cache_read_input_tokens`, `cache_creation_input_tokens` | [Claude Messages](https://aimock.copilotkit.dev/claude-messages/) |
| Error status | `error` answer, or a one-time error by HTTP | [control API](https://aimock.copilotkit.dev/control-api/) |
| Answer after a tool result | match field `hasToolResult` | [fixtures](https://aimock.copilotkit.dev/fixtures/) |
| Order | `sequenceIndex` | [sequential responses](https://aimock.copilotkit.dev/sequential-responses/) |
| Exact events, written by the test | "raw passthrough" answer, `wire: "anthropic"`, since 1.47.0 | [raw passthrough](https://aimock.copilotkit.dev/raw-passthrough/) |
| Hold | `hold: { afterFrames, timeoutMs }`; each Anthropic event is one frame; default time limit 30 s; raw streamed answers too | [streaming physics](https://aimock.copilotkit.dev/streaming-physics/) |
| Runtime closed the connection | journal shows `interrupted: true`, `interruptReason: "client aborted"` | same |
| Record requests | journal holds the request as sent (`requestBody`), plus a converted form (`body`) | [journal.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/journal.ts), [messages.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/messages.ts) |

All rows: READ; VENDOR.

### The Python plugin

- [`aimock-pytest`](https://pypi.org/pypi/aimock-pytest/json) 0.7.41, MIT, 2026-12-21. It starts the Node server as a child process and adds fixtures over HTTP. (READ)
- It has methods for adding answers, one-time errors and reading the journal. It has **no method for hold**. A test would call `GET /__aimock/streams` and `POST /__aimock/streams/{id}/release` itself. [_server.py](https://raw.githubusercontent.com/CopilotKit/aimock/main/packages/aimock-pytest/src/aimock_pytest/_server.py) (READ)
- By default it downloads the npm tarball at run time **with no checksum or signature check**. The variable `AIMOCK_CLI_PATH` skips the download. [_node_manager.py](https://raw.githubusercontent.com/CopilotKit/aimock/main/packages/aimock-pytest/src/aimock_pytest/_node_manager.py) (READ)
- Better (INFERENCE): pin `@copilotkit/aimock` in an npm lock file, so npm checks it like every other package, and point `AIMOCK_CLI_PATH` at it.

## 2. Criticism and failure reports

- **Young and fast.** The repository was created on 2026-03-03 ([API](https://api.github.com/repos/CopilotKit/aimock)). Releases 1.59.2, 1.60.0 and 1.61.0 came on 2026-12-16, 12-20 and 12-21 ([releases](https://api.github.com/repos/CopilotKit/aimock/releases?per_page=3)). The changelog shows many fixes to Anthropic thinking and request checks between 1.51 and 1.57 ([changelog](https://github.com/CopilotKit/aimock/blob/main/CHANGELOG.md)). (READ) Pin one version.
- **One main author.** `jpr5` has 2,410 contributions; the next person has 118 ([contributors](https://api.github.com/repos/CopilotKit/aimock/contributors?per_page=10)). (READ; MEASURED)
- **Bugs in the interrupt path.** Before 1.53.1, an interrupted stream could arrive with no frames at all ([PR 720](https://github.com/CopilotKit/aimock/pull/720)). (SNIPPET)
- **Newer strict checks.** Since 1.52.0 thinking blocks sent back are checked; since 1.57.x some request settings that real Claude models refuse are refused too ([changelog](https://github.com/CopilotKit/aimock/blob/main/CHANGELOG.md)). This could break a test after a version move. (READ)
- **Raw answers are not checked** against the real format, so they go stale if the provider changes ([raw passthrough](https://aimock.copilotkit.dev/raw-passthrough/)). The project's own stand-in has the same weakness. (READ; VENDOR)
- **Open issues** on 2026-12-22: four, none about Anthropic ([issues](https://github.com/CopilotKit/aimock/issues)). (READ)
- I found no independent review and no user's failure report.
- **Downloads may overstate use** (INFERENCE): npm counts CI runs, and the maker's own projects use it. The [README](https://raw.githubusercontent.com/CopilotKit/aimock/main/README.md) names one user, AG-UI, a related project.

## 3. What would change for this project

Read from `backend/tests/` (SOURCE). The effects are INFERENCE until tried.

1. **The model key is hidden in the journal.** `x-api-key` is stored as `[REDACTED]`, and I found no switch ([helpers.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/helpers.ts), [control API](https://aimock.copilotkit.dev/control-api/), READ). Tests assert that the request carried the key (`test_agent.py` line 623, `test_browser.py` lines 323 and 389). One way: start the server with `AIMOCK_API_KEYS` set to the test key; `x-api-key` is an accepted header ([api-key-auth.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/api-key-auth.ts), READ). A wrong key should then get 401. This changes an assertion, so **the owner must agree first** ("do not change the checks to pass the checks"). Another way, which keeps the assertion, is a small header-recording relay, but that is own code again.
2. **Exact text pieces.** Tests expect lists such as `"Slow ", "answer."`. A normal aimock answer cuts text every N characters (`chunkSize`, default 20). A raw answer sends exactly the events the test gives, so the project would keep a short Python function that builds Anthropic events. Without it, assertions on pieces would change.
3. **Silence.** Today the stand-in sends nothing, not even headers. With `hold: { afterFrames: 0 }` aimock sends the headers and then waits ([streaming physics](https://aimock.copilotkit.dev/streaming-physics/)). A very large `latency` might give true silence; not verified.
4. **Echo of the key in an error.** Easy: the test knows the key and can write it into the error message.
5. **Answer with no plan.** Today: a short text "(no plan)". aimock: 404 unless a catch-all answer is added ([cli.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/cli.ts)).
6. **Large requests.** The journal cuts bodies over 64 KB. Start with `--journal-body-cap 0` ([cli.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/cli.ts), READ). The Python plugin's source did not show this flag, so the project may have to start the server itself.
7. **Code that stays.** Starting the server, the event builder, hold and release calls, and reading the journal. This is connecting code. I guess it is well under half of today's file. This is a guess, not measured.

## 4. The other sources the brief named

### Copilot SDK's own tests

- The repository is `microsoft/copilot-sdk`, MIT. The GitHub API for `github/copilot-sdk` answered with the name `microsoft/copilot-sdk` ([API](https://api.github.com/repos/github/copilot-sdk)). Search results show both addresses. (READ)
- The Python tests start a replay proxy with `npx tsx test/harness/server.ts` ([proxy.py](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/python/e2e/testharness/proxy.py), READ). It replays YAML snapshots. The test context points the runtime at it as GitHub's own service, with a fake Copilot user. No Anthropic provider and no own key appear there ([context.py](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/python/e2e/testharness/context.py), READ).
- [Issue 1084](https://github.com/microsoft/copilot-sdk/issues/1084), opened 2026-04-15 and still open, asks for end-to-end tests with an own key, including Anthropic format. (READ)
- I could not open the proxy's source (404). So "cannot stand in for an Anthropic provider" rests on the issue and `context.py`, not on the proxy code. (INFERENCE)
- It is a test tool inside a repository; I saw no released package of it. (INFERENCE)

### Anthropic

- The Python SDK's tests use a mock server called Steady, run against the API description file ([CONTRIBUTING.md](https://raw.githubusercontent.com/anthropics/anthropic-sdk-python/main/CONTRIBUTING.md), READ). [Steady](https://api.github.com/repos/dgellow/steady) is MIT with 10 stars. It appears to answer from the API description; I saw nothing about scripted answers or holds. (INFERENCE)
- A word search of the fetched [streaming documentation](https://platform.claude.com/docs/en/build-with-claude/streaming) found nothing about mocks or testing. A search found a mock for the Rust SDK only ([Rust SDK page](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/rust), SNIPPET).

### pytest-httpserver

- MIT, 1.2.1, built on Werkzeug. It has a threaded mode, a request log and handler functions ([how-to](https://pytest-httpserver.readthedocs.io/en/latest/howto.html), READ). The how-to says nothing about streaming or closed connections.
- Werkzeug writes each item of a response iterator and flushes it, and puts the socket into `environ["werkzeug.socket"]` ([serving.py](https://raw.githubusercontent.com/pallets/werkzeug/main/src/werkzeug/serving.py), READ).
- So a handler can probably return a generator that waits on a `threading.Event` in the middle, and can watch the socket as today's code does. (INFERENCE; not tried)
- What it saves: the server thread, the port, the request parsing and the request log, perhaps a quarter of the file. The event format, the plans and the hold stay own code. (INFERENCE) The project rules allow own code only when no mature option fits. aimock appears to fit.

### MockServer

- Its "interactive breakpoints" hold a streamed answer frame by frame, for mocked streams too, with a 30 s default limit. A Python client exists. Release needs a callback WebSocket ([breakpoints](https://www.mock-server.com/mock_server/interactive_breakpoints.html), READ; VENDOR).
- It has an [LLM mocking page](https://www.mock-server.com/mock_server/llm_response_mocking.html) with Anthropic streaming, tool calls and cache counts. That page does not describe Anthropic thinking blocks. (READ; VENDOR)
- It needs Java or Docker. That is a large new part for this project. (INFERENCE)

## 5. Recommendation

This is a design choice, so the owner decides. Options:

| Option | What it is | Cost |
|---|---|---|
| **A (recommended)** | aimock, pinned by npm, started from pytest. Raw answers for exact events. A thin Python adapter. | A trial first. One new development package. Existing tests move to the adapter. The key assertion changes unless a relay is added. |
| B (next best) | Keep the own stand-in, put it on `pytest-httpserver`, add tool calls there. | No new package. Saves little code. Own event code grows. The rule then needs a written reason why aimock did not fit. |
| C | MockServer | Java or Docker. Hold needs a WebSocket callback client. Thinking blocks unproven. |

Recommend **A**, after a trial with a clear stop rule. Switch only if all of these pass with the pinned SDK 2.0.1:

1. A streamed text answer reaches the backend with the exact pieces (raw answer).
2. A thinking block, then two `tool_use` blocks, then a text answer after the results.
3. Several planned answers are served in order, also when a test adds one in the middle. The source shows that counts are kept per answer, not per group ([router.ts](https://raw.githubusercontent.com/CopilotKit/aimock/main/src/router.ts), READ), and I did not see how they rise. This is the point I trust least.
4. Hold in the middle, release, and "runtime closed the connection" seen in the journal.
5. A silent provider leads to the backend's time-out.
6. The full request, with system prompt and messages, is readable.
7. The control API works when `AIMOCK_API_KEYS` is set.

If 3 or 4 fails, use B and record why.

## What I could not find or verify

- Nothing was run. No claim about behaviour with the Copilot runtime is tested.
- How `sequenceIndex` counts rise, and whether an empty match is accepted when a fixture is loaded.
- Whether the control API asks for the key when `AIMOCK_API_KEYS` is set, and whether a refused request is in the journal. The documentation page on authentication was not found (404).
- A true silent answer (no headers) in aimock.
- When headers are sent if a hold comes after frames were already sent (I expect they are out by then; INFERENCE).
- The aimock documentation for raw answers does not mention `hold`. The table on the streaming page lists raw streamed answers as holdable.
- The dates of aimock versions before 1.59.2, other than 1.50.0, as shown by the fetch tool, may be wrong.
- The source of the Copilot SDK replay proxy and its license header (404 on the paths tried).
- PyPI download counts and dependents for the Python packages (the statistics site could not be reached). Dependents of aimock.
- Mockoon's streaming and hold features (404). LiteLLM proxy mocks for tool calls and thinking (not on the page read).
- Other projects seen only in search results and not judged: [puppetllm](https://github.com/Aetheria-LabsJP/puppetllm), [llm-mock](https://pypi.org/project/llm-mock/). (SNIPPET)
- Any independent criticism of aimock.
