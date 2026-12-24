# A trial of `aimock` 1.61.0 as the stand-in for the model provider (2026-12-24)

Everything ran on one computer against 127.0.0.1, in the night of 2026-12-24 (US Eastern Time). No real model and no real key was used. No file of the repository was changed. The numbers 1 to 7 are the checks of section 5 of `stand_ins_for_a_model_provider.md`. The numbers 8 to 10 are from the brief of the trial.

A sentence in this note says what was seen in a run. What was only read in a file is marked "read, not run".

## The result in short

| Check | Result |
|---|---|
| 1. Exact pieces of a streamed text | Passed, with exact events. The short form of `aimock` cuts a text every 20 characters. |
| 2. Thinking, two tool calls, then a text | Passed, through the runtime of the SDK. |
| 3. Several planned answers in order, also when a test adds one | Passed on one condition: an answer that is added later is numbered by how many answers still wait. With the number that comes next in the whole list, it is never served, and the request gets a 404. |
| 4. Hold, let go, and see that the runtime closed the connection | Passed. The record says that the connection was closed. It does not give the time of it. |
| 5. A silent provider leads to the time-out | Passed, in two ways. One of them sends no byte at all. |
| 6. The full request can be read | Passed. The bodies were the same as those that the project's own stand-in recorded. |
| 7. The control interface with `AIMOCK_API_KEYS` | Passed. Every call to it then needs the key. |
| 8. The key in the record | The record shows `[REDACTED]`. No setting to turn that off was found. Two other ways show which key a request carried. |
| 9. A plain request with usage figures | Passed. |
| 10. Start and stop | A start took 0.14 seconds (median of ten), a stop less than 0.1. A sketch for pytest ran and passed. |

**The rule of the research** is: if check 3 or check 4 fails, keep the project's own stand-in. Check 4 did not fail. Check 3 did not fail when the later answer is numbered by the answers that still wait. It did fail with the plain numbering 0, 1, 2, 3. So the rule does not stop the switch, if the project accepts that its own connecting code works out this number. The choice is the owner's.

## What was installed

| | |
|---|---|
| Package | `@copilotkit/aimock` 1.61.0, from `https://registry.npmjs.org/@copilotkit/aimock/-/aimock-1.61.0.tgz` |
| License | MIT, in the field of the registry and in the file `LICENSE`: "Copyright (c) 2025 CopilotKit" |
| Checksum in the registry (`dist.integrity`) | `sha512-LyiTWqQJZLr+klpw8U93ss4oIhT+wkmUukPUQ8i6Nvf3XtL93eO8YK+a/TQppTD0fa8wRGFtWiiJ1VTuDePKaA==` |
| Checksum in the lock file after the install | The same. npm checks the download against it. |
| Signature | `npm audit signatures`: "1 package has a verified registry signature", "1 package has a verified attestation" |
| Size | 18,336,168 bytes unpacked, 1,022 files. 20 MB on the disk. |
| Packages that it brings | None. It names two optional ones, `jest` and `vitest`. They were not installed. |
| Node.js that it needs | 20.15.0 or newer |

- The registry was read before the install, and the values above were written to `output/registry_metadata.json`.
- The install ran with `--ignore-scripts` into the trial folder (`install.sh`).
- Node.js 23.9.0 and npm 10.9.2 ran the trial. The frontend of the project names version 22 in `frontend/.nvmrc`. The trial did not run with version 22.
- A search of the JavaScript files of the package for the words "copyright", "@license" and "SPDX" found nothing, so no sign of code of others inside it was seen. That is no proof.
- The package also holds a folder `skills/` and a folder `.claude-plugin/` with texts for coding agents. They were read as documentation only, and not installed.

## Method

- macOS 15.7.8 on arm64, Python 3.13 of the environment of the backend, `uv` 0.13.10, `microsoft-copilot-sdk` 2.0.1 with its runtime 1.0.114.
- `aimock` started with `env -i` and two variables: `PATH`, and a `HOME` in the trial folder. Checks 7 and 8 added the variables that they are about. The scripts in Python started with `env -i` too (`run.sh`).
- The command was `node dist/cli.js --port 0 --fixtures <an empty folder> --journal-body-cap 0`. It listens on 127.0.0.1 by default. No mode that records from a real provider or passes requests on was turned on.
- Checks 1, 3 (e and f), 4, 5, 6, 7 and 8 went through `backend/app/agent.py`, which was imported and not changed. Its settings pointed at `aimock`.
- Check 2 starts the SDK itself, because the product gives the agent no tool. It uses the settings of `backend/app/agent.py` and one tool. It sends its message at once. The product leaves and resumes a conversation before each message.
- Checks 3 (a to d) and 9 send HTTP requests from the script.
- "Exact events" means: the test gives the list of events of the Anthropic format, and `aimock` sends each one as it is. `aimock` calls this "raw". "The short form" means: the test gives only a text or tool calls, and `aimock` makes the events.
- Two scripts were corrected during the trial, because the script was wrong and not `aimock`:
  - In the first run of check 6 the script expected a space at the end of a long message. The runtime takes that space off before it sends the message. `compare_records.py` shows this: the project's own stand-in got the message without the space too. The first output is in `output/check_1_and_6.first_run.log`.
  - In the first run of `watch_network.py` the control used a port that `fetch` refuses by itself, so the control showed no connection. And the script did not expect that Node.js looks up `127.0.0.1` when a server starts to listen. The control now shows both. The first output is in `output/watch_network.first_run.log`.
- `check_2.py` also stopped once with an error, because it used a wrong name for an option of the SDK.

## What leaves the machine

- **In the runs: nothing was seen.** A small file was loaded into the Node.js process before `aimock` (`log_connections.cjs`). It writes down every connection that the JavaScript code opens and every host name that it looks up. In a run with a start, two planned answers, three requests, a look at the record, and 60 seconds of rest, it wrote one lookup: `127.0.0.1`. That is Node.js itself when a server starts to listen. The control has the same line, and also the connection that it opened on purpose.
- In almost every run `lsof` was asked about the process about five times a second. It never showed an end outside 127.0.0.1. A short connection can be missed. Runs of `check_9.py`, the second part of `check_1_and_6.py` and one part of `check_10.py` were so short that no sample was taken.
- Read, not run: in the JavaScript files a search for "telemetry", "posthog", "segment.io", "sentry", "update-notifier", "analytics" and "registry.npmjs" found nothing. The code that can open a connection is in the files that record from or pass on to a provider, in the loader for answers from a web address, and in helpers for test tools. Only the places of these calls were looked at, and not every line of the package.
- What this does not show: a run longer than about a minute, and what happens with the record modes on.
- The install itself asked the registry of npm for the package and for its signatures. npm also asked for its own newest version and printed a notice.
- `aimock` reads some environment variables that start with `AIMOCK_`. With the record mode on it also reads keys of providers from the environment (read, not run). `env -i` keeps both away.

## The checks

### 1. The exact pieces

Passed. The backend got the same pieces that the script planned, also with Chinese characters, a line break and a piece longer than 20 characters. Pieces of reasoning came as reasoning. With the short form, `aimock` cut the text after every 20 characters.

Output (`output/check_1_and_6.log`):

```text
  pieces of answer 1: [["text", "The "], ["text", "sky "], ["text", "is "], ["text", "blue"], ["text", "."], ["text", " 你好\n"], ["text", "**bold**, and a piece that is longer than twenty characters"]]
  pieces of answer 2: [["reasoning", "The user asks "], ["reasoning", "about air."], ["text", "Yes"], ["text", "."]]
  pieces of answer 4, the short form: [["text", "A normal answer of a"], ["text", "imock, cut by its ow"], ["text", "n rule."]]
  history, first four: [["user", "What colour is the sky?", null], ["assistant", "The sky is blue. 你好\n**bold**, and a piece that is longer than twenty characters", null], ["user", "Are you sure?", null], ["assistant", "Yes.", "The user asks about air."]]
CHECK 1: as expected
  keys of a record: ["body", "headers", "id", "method", "path", "requestBody", "response", "timestamp"]
  keys of its requestBody: ["max_tokens", "messages", "model", "output_config", "stream", "system", "temperature", "thinking"]
  system prompt in it: You are the assistant of a trial.
  messages in it: [{"role": "user", "content": [{"type": "text", "text": "<current_datetime>2026-12-24T00:43:12.838-05:00</current_datetime>\n\nWhat colour is the sky?"}]}, {"role": "assistant", "content": [{"type": "text", "text": "The sky is blue. 你好\n**bold**, and a piece that is longer than twenty characters"}]}, {"role": "user", "content": [{"type": "text", "text": "<current_datetime>2026-12-24T00:43:12.905-05:00</current_datetime>\n\nAre you sure?", "cache_control": {"type": "ephemeral"}}]}]
  settings in it: {"model": "claude-haiku-5-5", "max_tokens": 128000, "temperature": 1, "thinking": {"type": "adaptive", "display": "summarized", "block_binding": {"prefix_mismatch_behavior": "drop_block"}}, "output_config": {"effort": "medium"}, "stream": true}
  headers in the record: {"x-stainless-lang": "js", "accept": "application/json", "user-agent": "Anthropic/JS 0.94.0", "anthropic-beta": "thinking-binding-controls-2026-08-01", "anthropic-version": "2023-06-01", "x-stainless-retry-count": "0", "x-stainless-runtime-version": "unknown", "x-stainless-timeout": "600", "x-stainless-helper-method": "stream", "x-api-key": "[REDACTED]", "x-stainless-os": "MacOS", "x-stainless-package-version": "0.94.0", "x-stainless-runtime": "node", "x-stainless-arch": "arm64", "content-type": "application/json", "x-interaction-type": "conversation-user", "x-initiator": "user", "accept-encoding": "zstd,gzip,deflate,br", "host": "127.0.0.1:49194", "content-length": "810", "x-request-id": "req-ZmamzH_E7_EPz_EQ"}
  characters of the long message in record 3: 20000 words
CHECK 6: as expected
  [server stopped by SIGTERM in 0.00 s; 6 samples of its connections, ends outside 127.0.0.1: []]
  a request over 64 KB with the default limit: {"__aimock_truncated": true, "originalByteSize": 70084, "note": "body truncated by aimock journal cap (64 KB limit)"}
  [server stopped by SIGTERM in 0.00 s; 0 samples of its connections, ends outside 127.0.0.1: []]
```

### 2. Thinking, two tool calls, a text

Passed, three times: with exact events, with the short form, and with exact events under `--strict`. This went through the runtime of the SDK, with a tool that the script registered. The runtime ran both calls. Its second request held the thinking block with its signature, the two calls, and the two results in the right order. `aimock` took it without a complaint.

`--strict` refuses to start when no answer is loaded (read, not run). So that run loaded one answer that matches nothing.

Output (`output/check_2.log`):

```text
-- exact events
  events of the runtime: [["assistant.reasoning_delta", "I need "], ["assistant.reasoning_delta", "two notes."], ["tool.execution_start", "look_up_note", {"name": "travel"}], ["tool.execution_start", "look_up_note", {"name": "printers"}], ["tool.execution_complete", "True"], ["tool.execution_complete", "True"], ["assistant.message_delta", "Both notes "], ["assistant.message_delta", "are found."]]
  status of each request: [200, 200]
  tools offered: ["look_up_note"]
  the model's turn in request 2: [{"type": "thinking", "thinking": "I need two notes.", "signature": "trial-signature"}, {"type": "tool_use", "id": "toolu_trial_1", "name": "look_up_note", "input": {"name": "travel"}}, {"type": "tool_use", "id": "toolu_trial_2", "name": "look_up_note", "input": {"name": "printers"}}]
  the results in request 2: [{"type": "tool_result", "tool_use_id": "toolu_trial_1", "content": "A trip by train needs no approval."}, {"type": "tool_result", "tool_use_id": "toolu_trial_2", "content": "The printer is called Otter.", "cache_control": {"type": "ephemeral"}}]
  server log: 
CHECK 2, exact events: as expected
  [server stopped by SIGTERM in 0.00 s; 4 samples of its connections, ends outside 127.0.0.1: []]
-- the short form
  events of the runtime: [["assistant.reasoning_delta", "I need two notes."], ["tool.execution_start", "look_up_note", {"name": "travel"}], ["tool.execution_start", "look_up_note", {"name": "printers"}], ["tool.execution_complete", "True"], ["tool.execution_complete", "True"], ["assistant.message_delta", "Both notes are found"], ["assistant.message_delta", "."]]
  status of each request: [200, 200]
  tools offered: ["look_up_note"]
  the model's turn in request 2: [{"type": "thinking", "thinking": "I need two notes.", "signature": "eyJkIjoie1wia1wiOlwiYWltb2NrLXRoaW5raW5nLXYxXCIsXCJtXCI6XCJjbGF1ZGUtaGFpa3UtNS01XCIsXCJwXCI6XCI5TGVGc1BHRnFSbEx4YlBTakppcTZhM2tURno2X2poT1wiLFwiclwiOm51bGwsXCJ0XCI6XCJDb3BvdXo2V0JkQzJpVUFGazNpUGYyZHdsS0sxQ2xwRFwifSIsInMiOiJ4RnJaSnlDOTc2WTk3aHo3SUFtaVFtVnBoN1hpQmlicSJ9"}, {"type": "tool_use", "id": "toolu_trial_1", "name": "look_up_note", "input": {"name": "travel"}}, {"type": "tool_use", "id": "toolu_trial_2", "name": "look_up_note", "input": {"name": "printers"}}]
  the results in request 2: [{"type": "tool_result", "tool_use_id": "toolu_trial_1", "content": "A trip by train needs no approval."}, {"type": "tool_result", "tool_use_id": "toolu_trial_2", "content": "The printer is called Otter.", "cache_control": {"type": "ephemeral"}}]
  server log: 
CHECK 2, the short form: as expected
  [server stopped by SIGTERM in 0.00 s; 4 samples of its connections, ends outside 127.0.0.1: []]
-- exact events, strict
  events of the runtime: [["assistant.reasoning_delta", "I need "], ["assistant.reasoning_delta", "two notes."], ["tool.execution_start", "look_up_note", {"name": "travel"}], ["tool.execution_start", "look_up_note", {"name": "printers"}], ["tool.execution_complete", "True"], ["tool.execution_complete", "True"], ["assistant.message_delta", "Both notes "], ["assistant.message_delta", "are found."]]
  status of each request: [200, 200]
  tools offered: ["look_up_note"]
  the model's turn in request 2: [{"type": "thinking", "thinking": "I need two notes.", "signature": "trial-signature"}, {"type": "tool_use", "id": "toolu_trial_1", "name": "look_up_note", "input": {"name": "travel"}}, {"type": "tool_use", "id": "toolu_trial_2", "name": "look_up_note", "input": {"name": "printers"}}]
  the results in request 2: [{"type": "tool_result", "tool_use_id": "toolu_trial_1", "content": "A trip by train needs no approval."}, {"type": "tool_result", "tool_use_id": "toolu_trial_2", "content": "The printer is called Otter.", "cache_control": {"type": "ephemeral"}}]
  server log: 
CHECK 2, exact events, strict: as expected
  [server stopped by SIGTERM in 0.00 s; 4 samples of its connections, ends outside 127.0.0.1: []]
```

### 3. Planned answers in order

How it works, by the source and by the runs. Each planned answer has a number, `sequenceIndex`, and a count that starts at 0. Serving one answer raises the count of every answer that is loaded at that moment and has the same match. An answer is served when its count is the same as its number.

So an answer that a test adds later starts at 0, while the older ones have already moved on. This has a result that is easy to miss:

- **a. The plain numbering fails.** A, B and C got 0, 1 and 2. A was served. Then D was added as number 3. B and C were served, and the next request got a 404 and not D. The documentation in the package says that the count is kept for each group of answers. It does not warn about this case, as far as it was read.
- **b. The number of answers that still wait works.** With B and C waiting, D gets the number 2. All of six answers came in order, in three rounds of adding. One request more than planned got a 404.
- **c. 40 requests at the same time** got 40 different answers, each once, in the order in which they arrived.
- **d. An error between two answers** came at its place.
- **e. Through the backend**, with the steps of `test_two_conversations_answer_at_the_same_time`: one answer was held, a second was added and served meanwhile, and the first went on. Then three more in two conversations, one of them added in between.
- **f. A planned error through the backend** gave `ModelProviderError` with the status 400. The key that the error repeated was taken out by the backend.

The connecting code must know how many answers still wait. The sketch of check 10 works it out from the record: answers planned, less requests answered. If a request arrives between that count and the adding, the number is wrong. In the runs this did not happen. The project's own stand-in uses a plain queue and has no such gap.

There are other ways to plan an error, such as `POST /__aimock/error`. By the source it goes before all waiting answers (read, not run), so it does not keep an order.

To put an answer between two that already wait was not tried. The project's own stand-in cannot do that either.

Output (`output/check_3.log`):

```text
-- a: the later answer gets the next number of all answers so far (0, 1, 2, then 3)
  served: ["A", "B", "C", "status 404"]
CHECK 3a, numbered by all so far: NOT AS EXPECTED
-- b: the later answer gets the number of answers that still wait
  served, then one request more than planned: ["A", "B", "C", "D", "E", "F", "status 404"]
CHECK 3b, numbered by waiting: as expected
-- c: 40 requests at the same time for 40 planned answers
  indexes in the order of the record: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39]
CHECK 3c, each answer served once: as expected
-- d: an error planned between two answers
  served: ["A", "status 400", "C"]
CHECK 3d: as expected
-- e: through the backend: one answer is held, a later one is added and served, the first goes on
  slow: ["Slow ", "answer."]
  quick, while the slow one was held: [["text", "Quick "], ["text", "answer."]]
  the next three: [[["text", "One."]], [["text", "Two."]], [["text", "Three."]]]
CHECK 3e, through the backend: as expected
-- f: a planned error through the backend, with the key repeated in it
  error: ModelProviderError('The model provider failed: 400 The key was [key removed].') status 400
  after it: [["text", "Working "], ["text", "again."]]
CHECK 3f: as expected
  [server stopped by SIGTERM in 0.00 s; 10 samples of its connections, ends outside 127.0.0.1: []]
```

### 4. Hold, let go, and a closed connection

Passed.

- **a.** The stream stopped after the first piece. For 1.5 seconds no other piece came. After the release the rest came.
- **b.** The reader left while the stream was held. The question "tell me when this stream has ended", which the script had already asked `aimock`, was answered 0.013 seconds later with `interrupted` and `client aborted`. The record of the request then said the same. The backend answered the next message.
- **c.** A hold inside the thinking works too, and one release can let one single event through.
- **d.** When nobody lets go, `aimock` breaks the connection after a time limit: 30 seconds, or what the test says, up to 10 minutes. The runtime then sent the request again by itself. That request had no planned answer and got a 404, and the backend reported "Model not found". So a forgotten hold can use up the next planned answer.

About "when". The time in the record is the time when the request arrived. No field gives the time when the connection was closed. A test can wait for the event, as it does today, with `GET /__aimock/streams?id=...&state=interrupted&waitMs=...`.

A hold counts events and not pieces. In a text answer two events come before the first piece. So "hold after one piece" is `afterFrames: 3`.

A close while the stream is not held was not tried.

Output (`output/check_4.log`):

```text
-- a: hold after one of three pieces, look for a while, let go
  stream while held: [{"id": "stream-77sqNpIv_MF6f8WV", "journalId": "req-ndcEXt60SXfa8kkt", "surface": "raw", "testId": "__default__", "method": "POST", "path": "/v1/messages", "state": "held", "framesSent": 3, "totalFrames": 8, "holdCount": 1, "heldSince": 1798091037620, "timeoutMs": 30000}]
  answer of the release: 200 {"released":"all","stream":{"id":"stream-77sqNpIv_MF6f8WV","journalId":"req-ndcEXt60SXfa8kkt","surface":"raw","testId":"__default__","method":"POST","path":"/v1/messages","state":"streaming","framesSent":3,"totalFrames":8,"holdCount":1,"heldSince":null,"timeoutMs":30000}}
  pieces before and after: [["one "], ["two ", "three"]]
  record at the end: {"status": 200, "fixture": "..."}
CHECK 4a: as expected
-- b: the reader leaves while the stream is held
  read before leaving: ["one ", "two "]
  stream, 0.013 s after the reader left: [{"id": "stream-Hpkkcd1uilnj6h12", "journalId": "req-dcu_6ZQtpm-LJVIk", "surface": "raw", "testId": "__default__", "method": "POST", "path": "/v1/messages", "state": "interrupted", "framesSent": 4, "totalFrames": 9, "holdCount": 1, "heldSince": null, "timeoutMs": 30000, "interruptReason": "client aborted"}]
  record: {"id": "req-dcu_6ZQtpm-LJVIk", "timestamp": 1798091040208, "response": {"status": 200, "fixture": "...", "interrupted": true, "interruptReason": "client aborted"}}
  a release after the close: 410 Stream 'stream-Hpkkcd1uilnj6h12' is interrupted
  the next answer: [["text", "A new "], ["text", "answer."]]
CHECK 4b: as expected
-- c: hold inside the thinking, one frame at a time
  pieces: ["a", "b", "c"]
  frames sent at the second hold, and holds so far: [4, 2]
CHECK 4c: as expected
-- d: nobody lets go: the time limit of the hold
  the backend raised: ModelProviderError: The model provider failed: Model 'claude-haiku-5-5' not found on provider at http://127.0.0.1:49269 (HTTP 404).
  Check that the model is available on your provider.
  streams: [["interrupted", "hold timeout"]]
  statuses in the record: [200, 404]
  [server stopped by SIGTERM in 0.00 s; 31 samples of its connections, ends outside 127.0.0.1: []]
```

### 5. A silent provider

Passed, in two ways. The backend raised `AnswerTimedOutError` after its wait of one second, the record showed `client aborted`, no second request came, and the next message was answered.

- `hold` with `afterFrames: 0` sends the status and the headers, and then waits.
- A `latency` of ten minutes sends no byte. This is what the project's own stand-in does today. The research note had left this open.

Output (`output/check_5.log`):

```text
-- hold before the first frame
  bytes that come within a second: b'HTTP/1.1 200 OK\r\nX-Request-Id: req-JntGesPR3PkDNLoa\r\nAccess-'
  after 1.03 s the backend raised: AnswerTimedOutError: The model sent nothing for 1 seconds.
  requests so far, and the record of the silent one: [1, {"status": 200, "fixture": "...", "interrupted": true, "interruptReason": "client aborted"}]
  the next answer: [["text", "Back "], ["text", "again."]]
CHECK 5, hold before the first frame: as expected
-- a latency of ten minutes
  bytes that come within a second: b''
  after 1.03 s the backend raised: AnswerTimedOutError: The model sent nothing for 1 seconds.
  requests so far, and the record of the silent one: [1, {"status": 0, "fixture": "...", "interrupted": true, "interruptReason": "client aborted"}]
  the next answer: [["text", "Back "], ["text", "again."]]
CHECK 5, a latency of ten minutes: as expected
  [server stopped by SIGTERM in 0.00 s; 24 samples of its connections, ends outside 127.0.0.1: []]
```

### 6. The full request

Passed. The field `requestBody` holds the request as it was sent: the system prompt, all messages, and the settings. A message of 20,000 words was there in full.

A second way: the same conversation went once to `aimock` and once to the project's own stand-in. The bodies of all three requests were the same in both records, except for the date line of the runtime and the signature that each script had planned.

Differences:

- `aimock` writes the names of headers in small letters, and it adds a header `x-request-id` of its own to the record.
- By default a body over 64 KB is replaced by a short remark. `--journal-body-cap 0` keeps it whole.
- By default the record keeps the last 1,000 requests (read, not run).
- A request that is refused for a wrong key is not in the record. See check 7.

Output (`output/compare_records.log`):

```text
  [server stopped by SIGTERM in 0.01 s; 6 samples of its connections, ends outside 127.0.0.1: []]
  bytes of each request, own stand-in: [100514, 100716, 100976]
  bytes of each request, aimock: [100514, 100716, 100976]
  the long message ends with a space, own stand-in: False
  headers only in the record of aimock: ["x-request-id"]
  headers only in the record of the own stand-in: []
  headers with another value: ["host", "x-api-key"]
CHECK 6, second way: as expected
```

### 7. The control interface with `AIMOCK_API_KEYS`

Passed. With the right key all calls worked, a hold and a release too. With no key or a wrong key each call got a 401, also `/__aimock/health`. By the source the address `/health` needs no key (read, not run).

A backend with a wrong key got a 401, and raised `ModelProviderError`. The planned answer was not used up. The refused request was not in the record.

The output is under check 8, because one script did both.

### 8. Which key did a request carry?

The record shows `[REDACTED]` in place of the key. The key was nowhere else in the record. In the source the list of hidden headers is fixed, and no setting for it was found in the help text or in the code that hides them (read, not run).

These lines of the project assert the key: `backend/tests/test_agent.py` line 623, and `backend/tests/test_browser.py` lines 323 and 389. They could not stay as they are.

What `aimock` itself offers:

| Way | What a test can see | What it cannot see |
|---|---|---|
| `AIMOCK_API_KEYS` with the key of the test | A request with another key gets a 401 and no answer. So an answered request carried the right key. | The key itself. The key must be known when the server starts. |
| `AIMOCK_KEYS_JSON` with named keys, and `--access-log` | One line in the output of the server for each answered request, with the name of the key and the first 12 characters of its SHA-256. | The key itself. The line is not in the record, and it has no id of the request. The keys must be known when the server starts. |
| `aimock` as a JavaScript library | A match function of the test gets the headers as they were sent, with the full key. | Nothing is hidden. But the project would have to write and start a small JavaScript program of its own. |

Today each test makes a new key. With the first two ways the key would have to be made once for each start of the server.

Output (`output/check_7_and_8.log`):

```text
-- 8: started with no key setting
  x-api-key in the record: [REDACTED]
  the key anywhere in the whole record: False
  [server stopped by SIGTERM in 0.00 s; 6 samples of its connections, ends outside 127.0.0.1: []]
-- 7: started with AIMOCK_API_KEYS
  no key: {"health": 401, "add an answer": 401, "record": 401, "streams": 401, "reset": 401}
  wrong key: {"health": 401, "add an answer": 401, "record": 401, "streams": 401, "reset": 401}
  right key: {"health": 200, "add an answer": 200, "record": 200, "streams": 200, "reset": 200}
  the backend with the right key, with a hold: ["The key ", "was right."]
  the backend with a wrong key: ModelProviderError 401: The model provider failed: Authentication failed with provider at http://127.0.0.1:49286 (HTTP 401).
  Check your COPILOT_PROVIDER_API_KEY, COPILOT_PROVIDER_API_KEY_COMMAND, or COPILOT_PROVIDER_BEARER_TOKEN.
  requests in the record (two were sent): 1
  key in the record: [REDACTED]
CHECK 7: as expected
  [server stopped by SIGTERM in 0.00 s; 17 samples of its connections, ends outside 127.0.0.1: []]
-- 8: started with two named keys and the access log
  server log: [aimock] fixture {"ts":"2026-12-24T05:44:47.991Z","kind":"fixture","ip":"127.0.0.1","keyId":"key-of-the-test","keyFingerprint":"ea44e1068aa3","method":"POST","route":"/v1/messages","provider":"anthropic","model":"claude-haiku-5-5","status":200,"latencyMs":6}
  server log: [aimock] fixture {"ts":"2026-12-24T05:44:49.064Z","kind":"fixture","ip":"127.0.0.1","keyId":"other-key","keyFingerprint":"5197037b6179","method":"POST","route":"/v1/messages","provider":"anthropic","model":"claude-haiku-5-5","status":200,"latencyMs":1}
  server log: [aimock] access {"ts":"2026-12-24T05:44:50.126Z","event":"auth_failure","ip":"127.0.0.1","route":"/v1/messages","status":401,"reason":"invalid"}
  key in the record: ["[REDACTED]", "[REDACTED]"]
  first 12 characters of the SHA-256 of the key: ea44e1068aa3
CHECK 8, the log names the key: as expected
  [server stopped by SIGTERM in 0.00 s; 20 samples of its connections, ends outside 127.0.0.1: []]
-- 8: as a library: a function of the test gets the headers as they were sent
  status 200 from 127.0.0.1
  the function saw: made-up-key-for-the-trial
  the record shows: [REDACTED]
CHECK 8, the library shows the key: as expected
```

### 9. A plain request

Passed. It was sent with `httpx`, not with the package `anthropic`. The answer had the planned usage figures, with the two for the cache. `aimock` can also send a whole body that the test wrote.

- With no figures planned, `aimock` makes up its own: here 5 and 5.
- An answer that has only events for a stream gives a 500 for a plain request.

Output (`output/check_9.log`):

```text
  short form with figures: 200 application/json {"id":"msg_6hStPyZ1Xt9wW7qV","type":"message","role":"assistant","content":[{"type":"text","text":"A planned answer."}],"model":"claude-haiku-5-5","stop_reason":"end_turn","stop_sequence":null,"usage":{"input_tokens":321,"output_tokens":12,"cache_creation_input_tokens":20,"cache_read_input_tokens":100}}
  exact body: 200 application/json {"id":"msg_whole","type":"message","role":"assistant","model":"claude-haiku-5-5","content":[{"type":"text","text":"The whole body, written by the test."}],"stop_reason":"end_turn","stop_sequence":null,"usage":{"input_tokens":321,"output_tokens":12,"cache_read_input_tokens":100,"cache_creation_input_tokens":20}}
  short form, no figures: 200 application/json {"id":"msg_frR4YbEEpGVfhSXE","type":"message","role":"assistant","content":[{"type":"text","text":"No figures given."}],"model":"claude-haiku-5-5","stop_reason":"end_turn","stop_sequence":null,"usage":{"input_tokens":5,"output_tokens":5,"cache_creation_input_tokens":0,"cache_read_input_tokens":0}}
  events only: 500 application/json {"type":"error","error":{"type":"api_error","code":"aimock_raw_mode_unavailable","message":"raw fixture has no \"json\" body for a non-streaming request on anthropic"}}
CHECK 9: as expected
  [server stopped by SIGTERM in 0.01 s; 0 samples of its connections, ends outside 127.0.0.1: []]
```

### 10. Start and stop

- Ten servers started one after the other and ran side by side, each on its own free port. From the start of the process to the first answer: 0.141 seconds in the median, 0.397 at most.
- A stop with SIGTERM took 0.068 seconds at most. It was quick also while a stream was held and its reader still waited.
- `POST /__aimock/reset` took about 0.002 seconds. It takes away the answers, the counts, the record and the held streams.
- **When the process that started `aimock` is killed, `aimock` goes on running.** The project's own stand-in runs in a thread and ends with the tests. The leftover server of the try ended after a SIGTERM of its own.

The sketch `test_sketch.py` starts one server for the whole run of pytest, on a free port, and resets it before each test. It reads the address from the output of the server. It ran with the pytest of the backend in the trial folder: 2 passed. It is a sketch and no product code. It plans only text answers.

Output (`output/check_10.log`):

```text
  ten servers at the same time, different ports: True
  [server stopped by SIGTERM in 0.01 s; 6 samples of its connections, ends outside 127.0.0.1: []]
  [server stopped by SIGTERM in 0.07 s; 5 samples of its connections, ends outside 127.0.0.1: []]
  [server stopped by SIGTERM in 0.00 s; 6 samples of its connections, ends outside 127.0.0.1: []]
  [server stopped by SIGTERM in 0.00 s; 5 samples of its connections, ends outside 127.0.0.1: []]
  [server stopped by SIGTERM in 0.00 s; 5 samples of its connections, ends outside 127.0.0.1: []]
  [server stopped by SIGTERM in 0.00 s; 4 samples of its connections, ends outside 127.0.0.1: []]
  [server stopped by SIGTERM in 0.00 s; 3 samples of its connections, ends outside 127.0.0.1: []]
  [server stopped by SIGTERM in 0.00 s; 2 samples of its connections, ends outside 127.0.0.1: []]
  [server stopped by SIGTERM in 0.00 s; 1 samples of its connections, ends outside 127.0.0.1: []]
  [server stopped by SIGTERM in 0.01 s; 1 samples of its connections, ends outside 127.0.0.1: []]
  seconds from the start to the first answer: median, longest: [0.141, 0.397]
  seconds for a stop: longest: 0.068
  seconds for a reset: median: 0.0021
-- a stop while a stream is held and its reader still waits
  the reader got: RemoteProtocolError
  [server stopped by SIGTERM in 0.00 s; 0 samples of its connections, ends outside 127.0.0.1: []]
-- the process that started aimock is killed
  aimock still runs a second later: True
  aimock still runs after a SIGTERM of its own: False
```

Output (`output/run_sketch.log`):

```text
============================= test session starts ==============================
platform darwin -- Python 3.13.2, pytest-9.2.0, pluggy-1.7.0 -- <the root of the repository>/backend/.venv/bin/python
rootdir: <the folder of the trial>/scripts
configfile: ../../../../../../../../dev/null
plugins: platformdirs-4.16.0, pytest_httpserver-1.2.1, anyio-4.16.0
collecting ... collected 2 items

scripts/test_sketch.py::test_answers_come_in_order[1] PASSED             [ 50%]
scripts/test_sketch.py::test_answers_come_in_order[2] PASSED             [100%]

============================== slowest durations ===============================
1.73s call     test_sketch.py::test_answers_come_in_order[1]
1.10s call     test_sketch.py::test_answers_come_in_order[2]
0.30s setup    test_sketch.py::test_answers_come_in_order[1]

(3 durations < 0.005s hidden.  Use -vv to show these durations.)
============================== 2 passed in 3.24s ===============================
```

The run that watched the network:

Output (`output/watch_network.log`):

```text
  control: refused, as it should be
  control: loaded in undefined
lookup 127.0.0.1
connect [[{"highWaterMark":65536,"localAddress":null,"port":"49479","host":"127.0.0.1"},null]]

  statuses: [200, 200, 404]
COMMAND   PID      USER   FD   TYPE             DEVICE SIZE/OFF NODE NAME
node    23541 <user>   12u  IPv4 0xfe0b57fe2b838e5c      0t0  TCP 127.0.0.1:49481 (LISTEN)

  [server stopped by SIGTERM in 0.01 s; 240 samples of its connections, ends outside 127.0.0.1: []]
  what the hook wrote in the run of aimock: loaded in <the folder of the trial>/node/node_modules/@copilotkit/aimock/dist/cli.js
lookup 127.0.0.1

CHECK network: as expected
```

What the hook wrote for `aimock` (`output/watch_network.connections.txt`):

```text
loaded in <the folder of the trial>/node/node_modules/@copilotkit/aimock/dist/cli.js
lookup 127.0.0.1
```

## Seen on the way, not part of the checks

- The runtime of the SDK writes the text of an error of the provider into its session file. In check 3f the planned error repeated the made-up key, and the key was then in `events.jsonl` of that conversation. The backend takes the key out of the error that it raises, and not out of this file. This has nothing to do with `aimock`. It matters only if a real provider repeats a key in an error.
- `check_7_and_8.log` holds the made-up key too, because the script prints it on purpose. No output file of an `aimock` server holds it.

## What was not done or not verified

- The tests of the project did not run against `aimock`. Only single steps of them were repeated in scripts.
- No test in a browser, no run in the automatic checks on GitHub, no Linux, and not Node.js 22.
- One run of each script in its last form counts. How steady the times are was not measured.
- The package `anthropic` was not used for check 9.
- The Python plugin `aimock-pytest` was not installed or tried.
- Not every line of the source was read. Statements about the source are about the parts for matching, the record, hold, raw answers, keys, and the command line.
- How much of the project's own stand-in would go away was not measured. The code that builds the events stays, if tests need exact pieces.
- The documentation on the web was not read again. The claims of the maker about real providers were not checked.

## What the main agent checked

The main agent did not write the trial. It checked this note on 2026-12-24, before the note went into the repository.

- It read the package in the folder of the trial: the name, version 1.61.0, the license field "MIT", the first lines of the file `LICENSE` ("MIT License", "Copyright (c) 2025 CopilotKit"), no dependency, two optional ones (`jest`, `vitest`), no install script, and Node.js 20.15.0 or newer. The folder `node_modules` holds this one package.
- It asked the registry of npm again: version 1.61.0, license MIT, the same checksum as the lock file of the trial, 18,336,168 bytes unpacked. The newest version on the registry was then 1.62.0, changed on 2026-12-23. The trial ran 1.61.0.
- It ran three scripts again, with the start of the trial (`run.sh`): `check_3.py`, `check_4.py` and `check_9.py`. Each gave the same result as above: the plain numbering fails and the numbering by the answers that still wait works; a hold, a release and a closed connection are seen; a hold that nobody lets go ends after its time limit, and the request that the runtime then sends again gets a 404; a plain request gets usage figures. The samples of `lsof` showed no end outside 127.0.0.1. No process was left.
- It did not run the other scripts again, and it did not read the source of the package.
- It changed five lines of the outputs above for the repository: a path of a home folder, the path of the scratch folder and a user name are replaced by words in angle brackets. Nothing else was changed.

## A second trial: answers matched on the request

Run on 2026-12-24 (US Eastern Time), after the checks above, by a second `implementer` on Opus. The check for hand-made parts had read in the source that an answer can be matched on the request, and had inferred that tests with different messages need no numbering. The question: if each planned answer is matched on the message of the user, does the connecting code still have to count answers?

### The answer in short

- **The message alone is not enough.** It works for 34 of the 42 tests that plan answers (by reading). It fails when an answer failed or was stopped and the same conversation then goes on. The runtime then sends both messages of the user as one, and the answer for the first message matches again. This was seen in runs. It touches 8 tests.
- **The message together with the fixed number 0 works in every case that was run, except where one message needs two answers.** `sequenceIndex: 0` then means "serve this one time". It is always 0, so nothing is counted.
- **The gap is gone for all 42 tests** (by reading). One case is left in which code must count. A test adds an answer for a message while another answer for the same message still waits. No test does that today.

### Method

- The same `aimock` 1.61.0, the same way to start it and the same environment as in the trial above. Every address was 127.0.0.1. No real model and no real key was used. No file of the repository was changed.
- `match_http.py` sends plain HTTP requests. `match_backend.py` goes through `backend/app/agent.py`, imported and not changed. `match_tool.py` starts the SDK itself with one tool, because the product gives the agent no tool. `match_count_tests.py` counts the tests that plan answers. `match_common.py` holds what the scripts share.
- `match_backend.py` was changed after its first run. The first run stopped with an error at the step after a planned error. That was not a fault of the script: it is the finding of 3d below. The first run also used one conversation for two tries in 3c, which mixed two things. The first output is in `output/match_backend.first_run.log`.
- "As expected" for a line with "no number" in 3d and 3e means that the failure was seen again, as the first run had shown it.

### 1. What a planned answer can match on

All fields that are given must fit (read). For the Anthropic messages endpoint, given as JSON over the control interface:

| Field | What is compared | Run or read |
|---|---|---|
| `userMessage` | The text is a part of the last user message that has text. Capital letters count. Earlier messages do not count. | Run |
| `toolCallId` | The last entry of the request must be a tool result with exactly this id. With two results in one request, only the last one counts. | Run |
| `hasToolResult` | Whether a tool result comes after the last user message. | Run |
| `turnIndex` | The number of answers of the model in the request. It only chooses between answers that fit otherwise. It does not refuse. `AIMOCK_STRICT_TURN_INDEX=1` makes it refuse. | Run; the setting is read |
| `sequenceIndex` | How often this answer, or another one with the same match, was served since it was added. | Run |
| `toolResultContains` | The text is a part of the last tool result, which must be the last entry. | Read |
| `systemMessage` | The text, or each text of a list, is a part of the system prompt. | Read |
| `toolName` | Exactly the name of a tool that the request offers. | Read |
| `model` | The name of the model. A date at its end may be left out. | Read |

There are more fields, for the format of the answer, a hash of the whole request and other kinds of requests (read). A pattern or a function of one's own is possible only from JavaScript, not over HTTP (read).

- **Two answers match:** the one that was added first is served (run). `turnIndex` can change that (read).
- **How often:** without a number, an answer is served again and again (run). With `sequenceIndex: 0` it is served one time, and the next request gets a 404 (run). No other setting for "one time" was found for a normal answer. An error can be planned for one time with `POST /__aimock/error`, but it has no match on the message, and it goes before all other answers (read).

### 2. Matching on the message, by plain requests

- **a.** Planned for three messages, asked in another order: each got its answer (run).
- **b.** The case that failed in check 3a: the answer that was added later was served for its message (run).
- **c.** The same message two times: without a number, the first answer is served two times (run). With 0 and 1 for this message only, both came in order, also with another message between them (run). A third answer for the same message, added while one waited, was not served as number 2 (run). That is the weak point of check 3a again, now for one message only. In one conversation, `turnIndex` 0 and 1 also told the two apart (run).
- **d.** 40 requests at the same time with 40 messages: 40 right answers (run).

Output (`output/match_http.log`):

```text
-- 1a: the text is a part of the last user message, with the same capital letters
  part, other capital, too short, two messages: ["A", "status 404", "status 404", "P"]
CHECK 1a: as expected
-- 1b: two answers match; the first one added is served, again and again
  served: ["short", "short", "short"]
CHECK 1b: as expected
-- 1c: message and the fixed number 0: served once; the same message planned again later
  served: ["P", "A", "status 404", "A2", "status 404"]
CHECK 1c: as expected
-- 2a: planned for alpha, beta, gamma; asked as gamma, alpha, beta
  served: ["to gamma", "to alpha", "to beta"]
CHECK 2a: as expected
-- 2b: the case that failed in check 3a: one is served, then one more is added
  served: ["to alpha", "to delta", "to beta", "to gamma"]
CHECK 2b: as expected
-- 2c: the same message two times, two answers
  no number: ["first", "first"]
  numbered for this message only, another message between: ["first", "other", "second"]
  a third for the same message, added after one was served, as number 2: ["first", "second", "status 404"]
  told apart by the turn of one conversation, then a new conversation: ["first", "second", "first"]
CHECK 2c: as expected
-- 2d: 40 requests at the same time with 40 messages, planned in the opposite order
  right answers: 40
CHECK 2d: as expected
-- 4, more: two results in one request; the id is compared with the last one only
  by id, then with the message alone: ["by the last", "the plan for the message"]
CHECK 4, more: as expected
  [server stopped by SIGTERM in 0.00 s; 0 samples of its connections, ends outside 127.0.0.1: []]
```

### 3. Through the backend

- **a.** The steps of `test_two_conversations_answer_at_the_same_time` worked with the message alone (run).
- **b.** One conversation with two messages: the second request carried both, and the match looked at the last one (run).
- **c.** The text that the runtime sends is not the text of the test. It puts the date and the time and an empty line before it. This does no harm, because the text only has to be a part. The runtime also takes white space off the end. So a message that ends with spaces is not found when the whole text is given. Without the white space at the end it is found (run). White space at the start stays (run).
- **d. After an error, the message alone fails.** The model gave no answer to the first message. So the next request has one user message with two text parts: the old one and the new one. The planned error matches again and is served again (run). Two ways worked: the fixed number 0 for both, or to plan the later answer first (run). `turnIndex` cannot help, because both requests have no answer of the model in them (read).
- **e. After an answer that was closed early** the same happens: the next message got the stopped answer again. With the fixed number 0 it got its own (run).

Output (`output/match_backend.log`):

```text
-- 3a: one answer is held, a second is added and served, the first goes on
  slow, then quick: [["Slow ", "answer."], "Quick answer."]
CHECK 3a: as expected
-- 3b: one conversation, two messages
  served: [[["text", "Blue."]], [["text", "Green."]]]
  roles in request 2: ["user", "assistant", "user"]
  last message as the runtime sent it: <current_datetime>2026-12-24T02:34:54.264-05:00</current_datetime>

And the grass?
CHECK 3b: as expected
-- 3c: messages of the tests with white space at the ends, each in a new conversation
  sent '  What colour\nis the sky?  '; it arrived as '\n\n  What colour\nis the sky?'
  sent '  Plans\n\nfor   the\tweekend \r\n '; it arrived as '\n\n  Plans\n\nfor   the\tweekend'
  sent 'Two lines:\n  *one* and `two` — 你好'; it arrived as '\n\nTwo lines:\n  *one* and `two` — 你好'
  [match, answer]: [["  What colour\nis the sky?  ", "ModelProviderError 404"], ["  What colour\nis the sky?", "found"], ["  Plans\n\nfor   the\tweekend \r\n ", "ModelProviderError 404"], ["  Plans\n\nfor   the\tweekend", "found"], ["Two lines:\n  *one* and `two` — 你好", "found"], ["Two lines:\n  *one* and `two` — 你好", "found"]]
CHECK 3c: as expected
-- 3d: a message that failed, then another in the same conversation; no number
  got: ["ModelProviderError 400", "ModelProviderError 400"]
CHECK 3d, no number, second answer is 'ModelProviderError 400': as expected
-- 3d: a message that failed, then another in the same conversation; no number, the later answer planned first
  got: ["ModelProviderError 400", "Working."]
CHECK 3d, no number, the later answer planned first, second answer is 'Working.': as expected
-- 3d: a message that failed, then another in the same conversation; the fixed number 0 for both
  got: ["ModelProviderError 400", "Working."]
CHECK 3d, the fixed number 0 for both, second answer is 'Working.': as expected
  messages in request 2: [["user", ["<current_datetime>2026-12-24T02:34:58.733-05:00</current_datetime>\n\nThis one fails.", "<current_datetime>2026-12-24T02:34:58.756-05:00</current_datetime>\n\nTry again."]]]
-- 3e: an answer that is closed early, then another message; no number
  the second answer: one 
CHECK 3e, no number, second answer begins with 'one ': as expected
-- 3e: an answer that is closed early, then another message; the fixed number 0 for both
  the second answer: A new answer.
CHECK 3e, the fixed number 0 for both, second answer begins with 'A new answer.': as expected
-- 5: one message; 404, no number
  got, seconds, status of each request: ["ModelProviderError 404", 1.0, [404]]
-- 5: one message; 429, no number
  got, seconds, status of each request: ["ModelProviderError 429", 6.5, [429, 429, 429, 429, 429, 429]]
-- 5: one message; 500, no number
  got, seconds, status of each request: ["ModelProviderError 500", 16.3, [500, 500, 500, 500, 500, 500]]
-- 5: one message; 500 with the fixed number 0, nothing more planned
  got, seconds, status of each request: ["ModelProviderError 404", 1.6, [500, 404]]
-- 5: one message; 500 and then an answer, numbers 0 and 1
  got, seconds, status of each request: ["Second try.", 1.7, [500, 200]]
  [server stopped by SIGTERM in 0.01 s; 142 samples of its connections, ends outside 127.0.0.1: []]
```

### 4. With a tool

All three ways told the two answers apart, with no numbering (run):

- `hasToolResult` false and true, together with the message;
- `toolCallId` for the last answer, when it is planned **before** the answer with the call, because the message alone still matches the second request;
- `turnIndex` 0 and 1, together with the message.

With the message alone, a request with a tool result got the plan for the message (run, by plain HTTP). In the runtime this would call the tool again and again (read, not run). `hasToolResult` is the plainest for one round of tools. For two rounds or more, `turnIndex` or `toolCallId` is needed (read).

Output (`output/match_tool.log`):

```text
-- a tool result is there or not
  events: ["I need a note.", "tool.execution_start", "The note is found."]
  status of each request: [200, 200]
CHECK 4, a tool result is there or not: as expected
-- the id of the tool call, planned before the call
  events: ["I need a note.", "tool.execution_start", "The note is found."]
  status of each request: [200, 200]
CHECK 4, the id of the tool call, planned before the call: as expected
-- the number of the turn
  events: ["I need a note.", "tool.execution_start", "The note is found."]
  status of each request: [200, 200]
CHECK 4, the number of the turn: as expected
  [server stopped by SIGTERM in 0.01 s; 12 samples of its connections, ends outside 127.0.0.1: []]
```

### 5. The tests of the project

By reading. `match_count_tests.py` counted 42 tests that plan answers. A test with parameters counts as one. The sorting was not run.

| Kind | Tests |
|---|---|
| The message alone is enough | 34 |
| The message and the fixed number 0 | 8 |
| An order for one and the same message | 0 |

The 8 tests go on in the same conversation after an answer that failed or was stopped:

- `test_agent.py`: `test_closing_the_answer_early_stops_the_model`, `test_cancelling_the_reading_task_stops_the_model`, `test_a_cancel_scope_like_starlettes_stops_the_model`, `test_a_provider_error_reaches_the_reader_without_the_key`, `test_a_silent_provider_ends_the_answer_with_a_time_out`.
- `test_send_message.py`: `test_a_provider_error_becomes_an_error_message_and_the_stream_closes`, `test_a_reader_that_goes_away_stops_the_answer_and_frees_the_conversation`, `test_a_reader_that_goes_away_during_the_reasoning_stops_the_answer`.

Two of the 34 send a text with white space at the end, so the match must leave that out: `test_after_a_complete_answer_the_history_holds_the_message_and_the_answer` and `test_the_first_message_sets_the_title_and_a_later_one_keeps_it`, both in `test_send_message.py`.

**Requests that the runtime repeats by itself.** After a 429 and after a 500 the runtime sent the same request six times in all. It did not repeat a 400 or a 404 (run; the output is under 3). The repeated request has the same message.

- With no number, each try gets the error again (run).
- With the fixed number 0 and nothing more planned, the second try gets a 404, and the backend then reports 404 and not 500 (run). So an error that must last through all tries gets no number.
- "An error one time, then an answer" needs 0 and 1 for the same message. Both can be planned at the start, so nothing is counted (run).

The tests plan only the status 400, so no test meets this today. A comment in `test_send_message.py` gives the reason: the runtime tries 401 and 500 again for seconds. 401 was not run here.

Output (`output/match_count_tests.log`):

```text
test_agent.py: 20
test_browser.py: 3
test_conversations.py: 2
test_product.py: 2
test_send_message.py: 15
all: 42
```

### 6. Is the gap gone?

| Case | What the match needs | Must code count? |
|---|---|---|
| Different messages, each answered | The message | No |
| A message after one that failed or was stopped, in the same conversation | The message and the fixed number 0 | No |
| A call of a tool, then a text | The message and `hasToolResult` or `turnIndex` | No |
| Several answers for the same message, all planned at the start | The message and 0, 1, 2 | No, the place in the list is the number |
| One more answer for the same message, when none waits | The message and 0 | No, but the test must know that none waits |
| One more answer for the same message, while others wait | The message and the number of those that wait | **Yes**, and the gap is there again |

So the inference of the check for hand-made parts is true in its main point and not complete. Different messages take the counting away. But "no numbering at all" does not hold: 8 tests need `sequenceIndex: 0`, or the later answer planned first. The simplest rule that covers all 42 tests is to give every answer its message and `sequenceIndex: 0` (by reading).

The cost: each planned answer must name its message. The tests do not do that now. They plan answers in the order in which they are used.

### What was not done or not verified

- No test of the project ran against `aimock`. The numbers of question 5 come from reading.
- The silent provider was not run. That its next request also carries both messages is taken from 3d and 3e.
- A timing in which a request arrives between a count and an adding was not made on purpose.
- Two rounds of tools, and a tool together with the fixed number 0, were not run.
- A dropped connection was not run, so it is open whether the runtime repeats the request then.
- The number of tries, six, was seen in one run for each status, with runtime 1.0.114. A `retry-after` header was not tried.
- The fields marked "read" were not run.
- The run of `match_http.py` was too short for `lsof` to take a sample of its connections. The other two runs showed no end outside 127.0.0.1.

### What the main agent checked of the second trial

- It ran the four scripts again, by the same start. The outputs were the same as the trial agent's, but for the dates and times in the messages, one time in seconds (1.1 against 1.0) and the count of samples of `lsof`. The outputs printed above are the trial agent's.
- Its first run of `match_count_tests.py` had no folder as argument and stopped with an error. With the folder `backend/tests` it printed the same counts.
- After the runs, no process of `aimock` was left.
- It did not check the sorting of the 42 tests into 34 and 8. That is the trial agent's reading.
- The count of 42 is of the tests that plan an answer, by a script. `reviewer` counted about 47 tests that reach the stand-in, by another rule.

## Sources

All read or used on 2026-12-24.

- The registry entry of the package: <https://registry.npmjs.org/@copilotkit/aimock/1.61.0>
- The package itself, MIT: its `LICENSE`, `README.md`, `CHANGELOG.md`, `skills/write-fixtures/SKILL.md`, and in `dist/`: `cli.js`, `router.js`, `journal.js`, `messages.js`, `server.js`, `helpers.js`, `api-key-auth.js`, `access-log.js`, `response/hold.js`, `response/raw.js`, `response/deliver.js`, `response/frame-loop.js`. Most were read in part.
- The repository of the package, as the registry names it: <https://github.com/CopilotKit/aimock> (not opened in this trial)
- In the project: `stand_ins_for_a_model_provider.md`, `sdk_2_0_1_tool_trial.md`, `backend/tests/model_stand_in.py`, `backend/tests/conftest.py`, `backend/tests/test_agent.py`, `backend/app/agent.py`, `backend/app/config.py`.

## The scripts

They are throwaway code. Start one with:

```bash
bash <trial folder>/scripts/run.sh <folder backend/ of the repository> <name of the script without .py>
```

### `install.sh`

```bash
#!/usr/bin/env bash
# Installs aimock into the trial folder, with an almost empty environment and no install scripts.
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
clean=(env -i PATH=/opt/homebrew/bin:/usr/bin:/bin HOME="$trial/home" TMPDIR="$trial/tmp")
cd "$trial"
"${clean[@]}" npm install --prefix "$trial/node" --ignore-scripts --no-fund --no-audit @copilotkit/aimock@1.61.0
"${clean[@]}" npm ls --all --prefix "$trial/node"
cd "$trial/node" && "${clean[@]}" npm audit signatures
```

### `run.sh`

```bash
#!/usr/bin/env bash
# Runs one script of the trial with the environment of the backend.
#   run.sh <folder backend/ of the repository> <name of the script without .py> [arguments]
# The script starts with four variables only, so nothing of the session reaches it.
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
backend="$1"; name="$2"; shift 2
cd "$trial"
env -i PATH=/opt/homebrew/bin:/usr/sbin:/usr/bin:/bin HOME="$HOME" \
  PYTHONPATH="$backend:$backend/tests" PYTHONDONTWRITEBYTECODE=1 \
  uv run --no-sync --project "$backend" python "$trial/scripts/$name.py" "$@" 2>&1 \
  | tee "$trial/output/$name.log"
```

### `trial.py`

```python
"""What the scripts of the aimock trial share. Throwaway experiment. Not project code."""

import json
import os
import re
import signal
import subprocess
import tempfile
import threading
import time
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Any

import httpx
from copilot._cli_download import get_cache_dir
from copilot._cli_version import CLI_VERSION

TRIAL = Path(__file__).resolve().parent.parent
AIMOCK_CLI = TRIAL / "node/node_modules/@copilotkit/aimock/dist/cli.js"
KEY = "made-up-key-for-the-trial"
MODEL = "claude-haiku-5-5"
SYSTEM_PROMPT = "You are the assistant of a trial."


def clean_environment() -> None:
    # The place of the installed runtime is taken before HOME changes.
    os.environ["COPILOT_CLI_EXTRACT_DIR"] = str(get_cache_dir(CLI_VERSION))
    os.environ["COPILOT_SKIP_CLI_DOWNLOAD"] = "1"
    os.environ["HOME"] = str(TRIAL / "home")
    os.environ["TMPDIR"] = str(TRIAL / "tmp")
    tempfile.tempdir = None


# --- The server ---------------------------------------------------------------------


class Aimock:
    """One aimock process, and its control interface over HTTP."""

    def __init__(self, *flags: str, name: str = "aimock", key: str | None = None, **variables: str) -> None:
        self.log = TRIAL / "output" / f"{name}.server.log"
        command = [
            "/usr/bin/env", "-i", "PATH=/opt/homebrew/bin:/usr/bin:/bin",
            f"HOME={TRIAL / 'home'}", *(f"{k}={v}" for k, v in variables.items()),
            "node", str(AIMOCK_CLI), "--port", "0",
            "--fixtures", str(TRIAL / "empty_fixtures"), "--journal-body-cap", "0", *flags,
        ]
        started = time.monotonic()
        with self.log.open("w") as log:
            # "env" replaces itself by node, so this is the process id of node.
            self.process = subprocess.Popen(command, stdout=log, stderr=log, stdin=subprocess.DEVNULL)
        self.address = self._read_address()
        self.http = httpx.Client(
            base_url=self.address, timeout=40, trust_env=False,
            headers={"x-api-key": key} if key else {},
        )
        assert self.http.get("/__aimock/health").json() == {"status": "ok"}
        self.seconds_to_start = time.monotonic() - started
        self.samples, self.outside = 0, set[str]()
        self._stopped = threading.Event()
        self._watcher = threading.Thread(target=self._watch_connections, daemon=True)
        self._watcher.start()

    def _read_address(self) -> str:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            found = re.search(r"listening on (http://127\.0\.0\.1:\d+)", self.log.read_text())
            if found:
                return found[1]
            if self.process.poll() is not None:
                break
            time.sleep(0.01)
        self.process.kill()
        raise RuntimeError("aimock did not start:\n" + self.log.read_text())

    def _watch_connections(self) -> None:
        # A sample can miss a short connection. watch_network.py uses a second way.
        while not self._stopped.wait(0.2):
            out = subprocess.run(
                ["lsof", "-a", "-i", "-n", "-P", "-p", str(self.process.pid)],
                capture_output=True, text=True,
            ).stdout
            for line in out.splitlines()[1:]:
                for end in line.split()[8].split("->"):
                    if not end.startswith("127.0.0.1:"):
                        self.outside.add(end)
            self.samples += 1

    def stop(self) -> None:
        self._stopped.set()
        self._watcher.join()
        self.http.close()
        started = time.monotonic()
        self.process.send_signal(signal.SIGTERM)
        try:
            self.process.wait(10)
            how = "SIGTERM"
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
            how = "SIGKILL after 10 s"
        self.seconds_to_stop = time.monotonic() - started
        print(f"  [server stopped by {how} in {self.seconds_to_stop:.2f} s; {self.samples} samples "
              f"of its connections, ends outside 127.0.0.1: {sorted(self.outside)}]")

    # The control interface.

    def add(self, *fixtures: dict[str, Any]) -> None:
        answer = self.http.post("/__aimock/fixtures", json={"fixtures": list(fixtures)})
        assert answer.status_code == 200, answer.text

    def journal(self) -> list[dict[str, Any]]:
        entries: list[dict[str, Any]] = self.http.get("/__aimock/journal").json()
        return [entry for entry in entries if entry["path"].endswith("/messages")]

    def streams(self, **query: Any) -> list[dict[str, Any]]:
        return self.http.get("/__aimock/streams", params=query).json()["streams"]

    def release(self, stream_id: str) -> httpx.Response:
        return self.http.post(f"/__aimock/streams/{stream_id}/release", json={"all": True})


@contextmanager
def aimock(*flags: str, **options: Any) -> Iterator[Aimock]:
    server = Aimock(*flags, **options)
    try:
        yield server
    finally:
        server.stop()


# --- Answers in the exact events of the Anthropic format --------------------------------


def message_events(blocks: list[tuple[dict[str, Any], list[dict[str, Any]]]], stop_reason: str) -> list[dict[str, Any]]:
    """The events of one answer. A block is (content_block, its deltas)."""
    events: list[dict[str, Any]] = [{
        "type": "message_start",
        "message": {
            "id": "msg_trial", "type": "message", "role": "assistant", "model": MODEL,
            "content": [], "stop_reason": None, "stop_sequence": None,
            "usage": {"input_tokens": 10, "output_tokens": 1},
        },
    }]
    for index, (block, deltas) in enumerate(blocks):
        events.append({"type": "content_block_start", "index": index, "content_block": block})
        events += [{"type": "content_block_delta", "index": index, "delta": d} for d in deltas]
        events.append({"type": "content_block_stop", "index": index})
    events.append({
        "type": "message_delta", "delta": {"stop_reason": stop_reason, "stop_sequence": None},
        "usage": {"output_tokens": 7},
    })
    events.append({"type": "message_stop"})
    return events


def text_block(*pieces: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    return {"type": "text", "text": ""}, [{"type": "text_delta", "text": p} for p in pieces]


def thinking_block(*pieces: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    return (
        {"type": "thinking", "thinking": "", "signature": ""},
        [{"type": "thinking_delta", "thinking": p} for p in pieces]
        + [{"type": "signature_delta", "signature": "trial-signature"}],
    )


def tool_block(call_id: str, name: str, arguments: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    return (
        {"type": "tool_use", "id": call_id, "name": name, "input": {}},
        [{"type": "input_json_delta", "partial_json": json.dumps(arguments)}],
    )


def raw(events: list[dict[str, Any]], index: int, **more: Any) -> dict[str, Any]:
    """A planned answer that sends exactly these events."""
    return {
        "match": {"sequenceIndex": index},
        "response": {"raw": {"wire": "anthropic", "events": events}},
        **more,
    }


def text_answer(*pieces: str, index: int, **more: Any) -> dict[str, Any]:
    return raw(message_events([text_block(*pieces)], "end_turn"), index, **more)


# --- The backend ------------------------------------------------------------------------


@asynccontextmanager
async def backend_agent(server: Aimock, wait: float = 20, key: str = KEY) -> AsyncIterator[Any]:
    """The agent module of the backend, unchanged, with its settings pointed at aimock."""
    from app.agent import Agent
    from app.config import Settings

    assert server.address.startswith("http://127.0.0.1:")
    os.environ.update({
        "POC_MODEL_PROVIDER_ADDRESS": server.address,
        "POC_MODEL_API_KEY": key,
        "POC_MODEL_NAME": MODEL,
        "POC_SYSTEM_PROMPT": SYSTEM_PROMPT,
        "POC_ANSWER_WAIT_SECONDS": str(wait),
        "POC_SESSION_DIRECTORY": str(TRIAL / "sessions"),
        "NO_PROXY": "127.0.0.1",
    })
    agent = Agent(Settings())
    await agent.start()
    try:
        yield agent
    finally:
        await agent.stop()


async def ask(agent: Any, conversation_id: str, text: str) -> list[tuple[str, str]]:
    answer = await agent.begin_answer(conversation_id, text)
    return [(piece.kind, piece.text) async for piece in answer]


def show(label: str, value: Any) -> None:
    print(f"  {label}: {value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)}")


def verdict(number: str, good: bool) -> None:
    print(f"CHECK {number}: {'as expected' if good else 'NOT AS EXPECTED'}")
```

### `check_1_and_6.py`

```python
"""Check 1: the exact pieces. Check 6: the full request in the record."""

import asyncio

from trial import KEY, SYSTEM_PROMPT, aimock, ask, backend_agent, message_events, raw, show, text_answer, text_block, thinking_block, verdict, clean_environment, Aimock

PIECES = ["The ", "sky ", "is ", "blue", ".", " 你好\n", "**bold**, and a piece that is longer than twenty characters"]


def text_of(message: dict) -> str:
    content = message["content"]
    return content if isinstance(content, str) else "".join(p.get("text", "") for p in content)


async def main(server: Aimock) -> None:
    server.add(
        text_answer(*PIECES, index=0),
        raw(message_events([thinking_block("The user asks ", "about air."), text_block("Yes", ".")], "end_turn"), 1),
        text_answer("Long ", "noted.", index=2),
        # An answer in the short form of aimock, to see how it cuts a text.
        {"match": {"sequenceIndex": 3}, "response": {"content": "A normal answer of aimock, cut by its own rule."}},
    )
    # No space at the end: the runtime takes it off (see compare_records.py).
    long_text = ("word " * 20_000).strip()
    async with backend_agent(server) as agent:
        conversation = await agent.start_conversation()
        first = await ask(agent, conversation, "What colour is the sky?")
        second = await ask(agent, conversation, "Are you sure?")
        await ask(agent, conversation, long_text)
        fourth = await ask(agent, conversation, "One more.")
        history = await agent.read_history(conversation)
    show("pieces of answer 1", first)
    show("pieces of answer 2", second)
    show("pieces of answer 4, the short form", fourth)
    show("history, first four", [(m.role, m.text, m.reasoning) for m in history[:4]])
    verdict("1", first == [("text", p) for p in PIECES]
            and second == [("reasoning", "The user asks "), ("reasoning", "about air."), ("text", "Yes"), ("text", ".")])

    entries = server.journal()
    request = entries[1]["requestBody"]
    system = request["system"] if isinstance(request["system"], str) else "".join(p["text"] for p in request["system"])
    show("keys of a record", sorted(entries[1]))
    show("keys of its requestBody", sorted(request))
    show("system prompt in it", system)
    show("messages in it", request["messages"])
    show("settings in it", {k: v for k, v in request.items() if k not in ("system", "messages")})
    show("headers in the record", entries[1]["headers"])
    show("characters of the long message in record 3", str(text_of(entries[2]["requestBody"]["messages"][-1]).count("word")) + " words")
    verdict("6", system == SYSTEM_PROMPT
            and [m["role"] for m in request["messages"]] == ["user", "assistant", "user"]
            and text_of(request["messages"][0]).endswith("What colour is the sky?")
            and text_of(request["messages"][1]) == "".join(PIECES)
            and text_of(request["messages"][2]).endswith("Are you sure?")
            and long_text in text_of(entries[2]["requestBody"]["messages"][-1]))


clean_environment()
with aimock(name="check_1_and_6") as running:
    asyncio.run(main(running))
# The same with the default size limit of the record.
with aimock("--journal-body-cap", "65536", name="check_6_default_cap") as running:
    running.add(text_answer("Fine.", index=0))
    running.http.post("/v1/messages", headers={"x-api-key": KEY}, json={
        "model": "m", "max_tokens": 5, "stream": True, "messages": [{"role": "user", "content": "x" * 70_000}]})
    show("a request over 64 KB with the default limit", running.journal()[0]["requestBody"])
```

### `compare_records.py`

```python
"""Check 6, a second way: one conversation, sent once to aimock and once to the project's own
stand-in. The bodies in the two records must be the same, but for the date line of the runtime."""

import asyncio
import json
import re

from model_stand_in import running_stand_in
from trial import aimock, ask, backend_agent, clean_environment, message_events, raw, show, text_answer, text_block, thinking_block, verdict

# The first message ends with a space on purpose.
MESSAGES = ["word " * 20_000, "What colour is the sky?", "Are you sure?"]


async def talk(server: object) -> None:
    async with backend_agent(server) as agent:  # type: ignore[arg-type]
        conversation = await agent.start_conversation()
        for message in MESSAGES:
            await ask(agent, conversation, message)


def without_dates(body: dict) -> str:
    return re.sub(r"<current_datetime>[^<]*<", "<current_datetime><", json.dumps(body, sort_keys=True))


clean_environment()
with aimock(name="compare_records") as server:
    server.add(
        text_answer("Long ", "noted.", index=0),
        raw(message_events([thinking_block("About ", "air."), text_block("Blue.")], "end_turn"), 1),
        text_answer("Yes.", index=2),
    )
    asyncio.run(talk(server))
    entries = server.journal()
with running_stand_in() as own:
    own.answer("Long ", "noted.")
    own.answer("Blue.", reasoning=["About ", "air."])
    own.answer("Yes.")
    asyncio.run(talk(own))
    requests = own.message_requests()

ours = [without_dates(r.body).replace("stand-in-signature", "SIGNATURE") for r in requests]
theirs = [without_dates(e["requestBody"]).replace("trial-signature", "SIGNATURE") for e in entries]
show("bytes of each request, own stand-in", [len(x) for x in ours])
show("bytes of each request, aimock", [len(x) for x in theirs])
show("the long message ends with a space, own stand-in", str(requests[0].body["messages"][0]["content"][0]["text"].endswith(" ")))
own_headers = {k.lower(): v for k, v in requests[1].headers.items()}
show("headers only in the record of aimock", sorted(set(entries[1]["headers"]) - set(own_headers)))
show("headers only in the record of the own stand-in", sorted(set(own_headers) - set(entries[1]["headers"])))
show("headers with another value", sorted(k for k in own_headers if k in entries[1]["headers"] and entries[1]["headers"][k] != own_headers[k]))
verdict("6, second way", ours == theirs)
```

### `check_2.py`

```python
"""Check 2: thinking, then two tool calls, then a text after the results, through the runtime.

The product gives the agent no tool, so this script starts the SDK itself, with the settings of
backend/app/agent.py and one tool, as the trial of the tools did. It runs three times: with exact
events, with the short form of aimock, and with exact events under --strict.
"""

import asyncio
import secrets
from typing import Any

from copilot import CopilotClient, RuntimeConnection, define_tool
from copilot.rpc import PermissionDecisionApproveOnce
from pydantic import BaseModel
from trial import KEY, MODEL, SYSTEM_PROMPT, TRIAL, Aimock, aimock, clean_environment, message_events, raw, show, text_answer, thinking_block, tool_block, verdict

NOTES = {"travel": "A trip by train needs no approval.", "printers": "The printer is called Otter."}
CALLS = [("toolu_trial_1", "travel"), ("toolu_trial_2", "printers")]


class LookUpNote(BaseModel):
    name: str


async def look_up_note(arguments: LookUpNote) -> str:
    return NOTES[arguments.name]


async def one_message(server: Aimock) -> list[Any]:
    client = CopilotClient(
        mode="empty",
        runtime=RuntimeConnection.for_inprocess(base_directory=str(TRIAL / "sessions")),
        github={"use_logged_in_user": False},
    )
    await client.start()
    tool = define_tool("look_up_note", description="Gives back one note.", handler=look_up_note, params_type=LookUpNote)
    provider = {"name": "provider", "type": "anthropic", "base_url": server.address, "api_key": KEY}
    session = await client.create_session(
        session_id=secrets.token_hex(16),
        model=MODEL,
        system_message={"mode": "replace", "content": SYSTEM_PROMPT},
        permissions={"on_request": lambda request, invocation: PermissionDecisionApproveOnce()},
        inference={"default_provider": "provider", "providers": [provider]},
        tools={"available_tools": ["custom:look_up_note"], "definitions": [tool]},
        github={"capi": {"enabled": False}},
        events={"streaming": True},
        working_directory=str(TRIAL / "empty_fixtures"),
    )
    events: list[Any] = []
    idle = asyncio.Event()
    loop = asyncio.get_running_loop()

    def receive(event: Any) -> None:
        events.append(event)
        if event.type.value == "session.idle":
            loop.call_soon_threadsafe(idle.set)

    session.on(receive)
    await session.send("Please look up two notes.")
    await asyncio.wait_for(idle.wait(), 40)
    await session.disconnect()
    await client.stop()
    return events


def report(label: str, server: Aimock, events: list[Any]) -> None:
    print(f"-- {label}")
    seen: list[Any] = []
    for event in events:
        kind = event.type.value
        if kind in ("assistant.reasoning_delta", "assistant.message_delta"):
            seen.append((kind, event.data.delta_content))
        elif kind == "tool.execution_start":
            seen.append((kind, event.data.tool_name, event.data.arguments))
        elif kind in ("tool.execution_complete", "session.error"):
            seen.append((kind, str(getattr(event.data, "success", event.data))))
    show("events of the runtime", seen)
    entries = server.journal()
    show("status of each request", [e["response"]["status"] for e in entries])
    show("tools offered", [t["name"] for t in entries[0]["requestBody"].get("tools", [])])
    last = entries[-1]["requestBody"]["messages"]
    show("the model's turn in request 2", last[1]["content"])
    show("the results in request 2", last[2]["content"])
    print("  server log: " + " | ".join(line for line in server.log.read_text().splitlines() if "THINK" in line or "SAMPL" in line or "rror" in line))
    names = [s[2]["name"] for s in seen if s[0] == "tool.execution_start"]
    verdict("2, " + label, len(entries) == 2
            and [e["response"]["status"] for e in entries] == [200, 200]
            and seen[0][0] == "assistant.reasoning_delta"
            and sorted(names) == ["printers", "travel"]
            and [b["type"] for b in last[1]["content"]] == ["thinking", "tool_use", "tool_use"]
            and [b["type"] for b in last[2]["content"]] == ["tool_result", "tool_result"]
            and "".join(s[1] for s in seen if s[0] == "assistant.message_delta") == "Both notes are found.")


clean_environment()
blocks = [thinking_block("I need ", "two notes."), *(tool_block(i, "look_up_note", {"name": n}) for i, n in CALLS)]
exact = [raw(message_events(blocks, "tool_use"), 0), text_answer("Both notes ", "are found.", index=1)]
short = [
    {"match": {"sequenceIndex": 0}, "response": {
        "reasoning": "I need two notes.",
        "toolCalls": [{"id": i, "name": "look_up_note", "arguments": f'{{"name": "{n}"}}'} for i, n in CALLS]}},
    {"match": {"sequenceIndex": 1}, "response": {"content": "Both notes are found."}},
]
for label, fixtures, flags in (("exact events", exact, []), ("the short form", short, []), ("exact events, strict", exact, ["--strict", "--log-level", "debug"])):
    # --strict refuses to start with no answer loaded, so that run gets one that never matches.
    if flags:
        flags = [*flags, "--fixtures", str(TRIAL / "scripts" / "never_matches.json")]
    with aimock(*flags, name="check_2_" + label.replace(" ", "_").replace(",", "")) as running:
        running.add(*fixtures)
        report(label, running, asyncio.run(one_message(running)))
```

### `never_matches.json`

```json
{"fixtures":[{"match":{"userMessage":"a text that no request holds"},"response":{"content":"Never."}}]}
```

### `check_3.py`

```python
"""Check 3: planned answers are served in order, also when a test adds one while others run.

aimock keeps a count for each planned answer. Serving one raises the count of every planned answer
that is loaded at that moment and has the same match. An answer is served when its count equals its
sequenceIndex. So an answer that is added later starts at 0, and its index must be the number of
answers that still wait, not the number of all answers so far.
"""

import asyncio
from concurrent.futures import ThreadPoolExecutor

import httpx
from trial import KEY, Aimock, aimock, ask, backend_agent, clean_environment, show, text_answer, verdict


def ask_over_http(server: Aimock) -> str:
    """The text of the next answer, or the status when it is an error."""
    answer = httpx.post(server.address + "/v1/messages", headers={"x-api-key": KEY}, trust_env=False, json={
        "model": "m", "max_tokens": 5, "stream": True, "messages": [{"role": "user", "content": "x"}]})
    if answer.status_code != 200:
        return f"status {answer.status_code}"
    return "".join(line.split('"text":"')[1].split('"')[0] for line in answer.text.splitlines() if "text_delta" in line)


def numbered_by_all_so_far(server: Aimock) -> None:
    print("-- a: the later answer gets the next number of all answers so far (0, 1, 2, then 3)")
    server.add(*(text_answer(t, index=i) for i, t in enumerate(["A", "B", "C"])))
    got = [ask_over_http(server)]
    server.add(text_answer("D", index=3))
    got += [ask_over_http(server) for _ in range(3)]
    show("served", got)
    verdict("3a, numbered by all so far", got == ["A", "B", "C", "D"])


def numbered_by_waiting(server: Aimock) -> None:
    print("-- b: the later answer gets the number of answers that still wait")
    server.add(*(text_answer(t, index=i) for i, t in enumerate(["A", "B", "C"])))
    got = [ask_over_http(server)]
    server.add(text_answer("D", index=2))  # B and C wait
    got.append(ask_over_http(server))
    server.add(text_answer("E", index=2))  # C and D wait
    got += [ask_over_http(server) for _ in range(3)]
    server.add(text_answer("F", index=0))  # none waits
    got += [ask_over_http(server) for _ in range(2)]
    show("served, then one request more than planned", got)
    verdict("3b, numbered by waiting", got == ["A", "B", "C", "D", "E", "F", "status 404"])


def many_at_once(server: Aimock) -> None:
    print("-- c: 40 requests at the same time for 40 planned answers")
    planned = [f"answer-{i}" for i in range(40)]
    server.add(*(text_answer(t, index=i) for i, t in enumerate(planned)))
    with ThreadPoolExecutor(40) as pool:
        got = list(pool.map(lambda _: ask_over_http(server), planned))
    by_arrival = [e["response"]["fixture"]["match"]["sequenceIndex"] for e in server.journal()]
    show("indexes in the order of the record", by_arrival)
    verdict("3c, each answer served once", sorted(got) == sorted(planned) and by_arrival == list(range(40)))


def an_error_in_the_middle(server: Aimock) -> None:
    print("-- d: an error planned between two answers")
    server.add(
        text_answer("A", index=0),
        {"match": {"sequenceIndex": 1}, "response": {"status": 400, "error": {"message": f"The key was {KEY}.", "type": "api_error"}}},
        text_answer("C", index=2),
    )
    got = [ask_over_http(server) for _ in range(3)]
    show("served", got)
    verdict("3d", got == ["A", "status 400", "C"])


async def through_the_backend(server: Aimock) -> None:
    # The steps of test_two_conversations_answer_at_the_same_time in backend/tests/test_agent.py,
    # then more answers in one conversation.
    print("-- e: through the backend: one answer is held, a later one is added and served, the first goes on")
    server.add(text_answer("Slow ", "answer.", index=0, hold={"afterFrames": 3}))
    async with backend_agent(server) as agent:
        slow_id, quick_id = await agent.start_conversation(), await agent.start_conversation()
        slow = await agent.begin_answer(slow_id, "Slow question")
        first = (await anext(slow)).text
        server.add(text_answer("Quick ", "answer.", index=0))
        quick = await ask(agent, quick_id, "Quick question")
        held = server.streams(state="held")
        server.release(held[0]["id"])
        rest = [piece.text async for piece in slow]
        server.add(text_answer("One.", index=0), text_answer("Two.", index=1))
        one = await ask(agent, quick_id, "One?")
        server.add(text_answer("Three.", index=1))
        two, three = await ask(agent, slow_id, "Two?"), await ask(agent, quick_id, "Three?")
    show("slow", [first, *rest])
    show("quick, while the slow one was held", quick)
    show("the next three", [one, two, three])
    verdict("3e, through the backend", [first, *rest] == ["Slow ", "answer."] and len(held) == 1
            and quick == [("text", "Quick "), ("text", "answer.")]
            and [one, two, three] == [[("text", "One.")], [("text", "Two.")], [("text", "Three.")]])


async def provider_error(server: Aimock) -> None:
    print("-- f: a planned error through the backend, with the key repeated in it")
    from app.agent import ModelProviderError

    server.add(
        {"match": {"sequenceIndex": 0}, "response": {"status": 400, "error": {"message": f"The key was {KEY}.", "type": "api_error"}}},
        text_answer("Working ", "again.", index=1),
    )
    async with backend_agent(server) as agent:
        conversation = await agent.start_conversation()
        try:
            await ask(agent, conversation, "This one fails.")
            error = None
        except ModelProviderError as raised:
            error = raised
        after = await ask(agent, conversation, "Try again.")
    show("error", f"{error!r} status {error.status_code if error else None}")
    show("after it", after)
    verdict("3f", error is not None and error.status_code == 400 and KEY not in str(error)
            and "[key removed]" in str(error) and after == [("text", "Working "), ("text", "again.")])


clean_environment()
with aimock(name="check_3") as running:
    for step in (numbered_by_all_so_far, numbered_by_waiting, many_at_once, an_error_in_the_middle, through_the_backend, provider_error):
        result = step(running)
        if result is not None:
            asyncio.run(result)
        # A reset takes away the answers, the counts and the record, as between two tests.
        assert running.http.post("/__aimock/reset").json() == {"reset": True}
```

### `check_4.py`

```python
"""Check 4: a stream is held in the middle and let go, and the record shows a closed connection."""

import asyncio
import time

from trial import Aimock, aimock, ask, backend_agent, clean_environment, message_events, raw, show, text_answer, text_block, thinking_block, verdict

# Two frames come before the first piece of a text answer: message_start and content_block_start.
BEFORE_THE_FIRST_PIECE = 2


async def hold_and_let_go(server: Aimock) -> None:
    print("-- a: hold after one of three pieces, look for a while, let go")
    server.add(text_answer("one ", "two ", "three", index=0, hold={"afterFrames": BEFORE_THE_FIRST_PIECE + 1}))
    async with backend_agent(server) as agent:
        conversation = await agent.start_conversation()
        answer = await agent.begin_answer(conversation, "Count.")
        first = (await anext(answer)).text
        next_piece = asyncio.create_task(anext(answer))
        done, _ = await asyncio.wait({next_piece}, timeout=1.5)
        held = server.streams(state="held")
        show("stream while held", held)
        released = server.release(held[0]["id"])
        rest = [(await next_piece).text] + [piece.text async for piece in answer]
    show("answer of the release", f"{released.status_code} {released.text}")
    show("pieces before and after", [[first], rest])
    show("record at the end", server.journal()[0]["response"] | {"fixture": "..."})
    verdict("4a", not done and first == "one " and rest == ["two ", "three"]
            and server.streams()[0]["state"] == "completed")


async def the_reader_leaves(server: Aimock) -> None:
    print("-- b: the reader leaves while the stream is held")
    server.add(
        text_answer("one ", "two ", "three ", "four", index=0, hold={"afterFrames": BEFORE_THE_FIRST_PIECE + 2}),
        text_answer("A new ", "answer.", index=1),
    )
    async with backend_agent(server) as agent:
        conversation = await agent.start_conversation()
        answer = await agent.begin_answer(conversation, "Count to four.")
        read = [(await anext(answer)).text, (await anext(answer)).text]
        stream = server.streams(state="held", waitMs=5000)[0]
        # A long question to aimock: it answers when this stream ends.
        waiting = asyncio.create_task(asyncio.to_thread(server.streams, id=stream["id"], state="interrupted", waitMs=10000))
        await asyncio.sleep(0.3)
        assert not waiting.done()
        left = time.monotonic()
        await answer.aclose()
        ended = await waiting
        seconds = time.monotonic() - left
        show("read before leaving", read)
        show(f"stream, {seconds:.3f} s after the reader left", ended)
        entry = server.journal()[0]
        show("record", {k: entry[k] for k in ("id", "timestamp")} | {"response": entry["response"] | {"fixture": "..."}})
        after = await ask(agent, conversation, "Something else.")
    late = server.release(stream["id"])
    show("a release after the close", f"{late.status_code} {late.json()['error']}")
    show("the next answer", after)
    verdict("4b", ended[0]["state"] == "interrupted" and ended[0]["interruptReason"] == "client aborted"
            and ended[0]["framesSent"] == BEFORE_THE_FIRST_PIECE + 2
            and entry["response"].get("interrupted") is True
            and entry["response"]["interruptReason"] == "client aborted"
            and after == [("text", "A new "), ("text", "answer.")])


async def hold_in_the_thinking(server: Aimock) -> None:
    print("-- c: hold inside the thinking, one frame at a time")
    server.add(raw(message_events([thinking_block("a", "b"), text_block("c")], "end_turn"), 0,
                   hold={"afterFrames": BEFORE_THE_FIRST_PIECE + 1}))
    async with backend_agent(server) as agent:
        conversation = await agent.start_conversation()
        answer = await agent.begin_answer(conversation, "Think.")
        read = [(await anext(answer)).text]
        stream = server.streams(state="held", waitMs=5000)[0]
        server.http.post(f"/__aimock/streams/{stream['id']}/release", json={"frames": 1})
        read.append((await anext(answer)).text)
        again = server.streams(state="held", waitMs=5000)[0]
        server.release(stream["id"])
        read += [piece.text async for piece in answer]
    show("pieces", read)
    show("frames sent at the second hold, and holds so far", [again["framesSent"], again["holdCount"]])
    verdict("4c", read == ["a", "b", "c"] and again["framesSent"] == BEFORE_THE_FIRST_PIECE + 2 and again["holdCount"] == 2)


async def nobody_lets_go(server: Aimock) -> None:
    print("-- d: nobody lets go: the time limit of the hold")
    server.add(text_answer("one ", "two", index=0, hold={"afterFrames": BEFORE_THE_FIRST_PIECE + 1, "timeoutMs": 500}))
    async with backend_agent(server, wait=8) as agent:
        conversation = await agent.start_conversation()
        try:
            show("pieces", await ask(agent, conversation, "Count."))
        except Exception as error:
            show("the backend raised", f"{type(error).__name__}: {error}")
    show("streams", [[s["state"], s.get("interruptReason")] for s in server.streams()])
    show("statuses in the record", [e["response"]["status"] for e in server.journal()])


clean_environment()
with aimock(name="check_4") as running:
    for step in (hold_and_let_go, the_reader_leaves, hold_in_the_thinking, nobody_lets_go):
        asyncio.run(step(running))
        running.http.post("/__aimock/reset")
```

### `check_5.py`

```python
"""Check 5: a provider that stays silent leads to the time-out of the backend."""

import asyncio
import json
import socket
import time

from trial import KEY, Aimock, aimock, ask, backend_agent, clean_environment, show, text_answer, verdict

# Two ways to stay silent. "hold" sends the headers and waits. "latency" waits before all bytes.
WAYS = {
    "hold before the first frame": {"hold": {"afterFrames": 0}},
    "a latency of ten minutes": {"latency": 600_000},
}


def bytes_in_one_second(server: Aimock) -> bytes:
    host, port = server.address.removeprefix("http://").split(":")
    body = json.dumps({"model": "m", "max_tokens": 5, "stream": True, "messages": [{"role": "user", "content": "x"}]})
    with socket.create_connection((host, int(port))) as connection:
        connection.settimeout(1)
        connection.sendall(f"POST /v1/messages HTTP/1.1\r\nHost: {host}\r\nx-api-key: {KEY}\r\n"
                           f"Content-Length: {len(body)}\r\n\r\n{body}".encode())
        try:
            return connection.recv(65536)
        except TimeoutError:
            return b""


async def silent(server: Aimock, way: str) -> None:
    from app.agent import AnswerTimedOutError

    print(f"-- {way}")
    server.add(text_answer("Never.", index=0, **WAYS[way]))
    show("bytes that come within a second", repr(bytes_in_one_second(server)[:60]))
    server.http.post("/__aimock/reset")

    server.add(text_answer("Never.", index=0, **WAYS[way]), text_answer("Back ", "again.", index=1))
    async with backend_agent(server, wait=1) as agent:
        conversation = await agent.start_conversation()
        started = time.monotonic()
        error = ""
        try:
            await ask(agent, conversation, "Hello?")
        except AnswerTimedOutError as raised:
            error = f"{type(raised).__name__}: {raised}"
        show(f"after {time.monotonic() - started:.2f} s the backend raised", error)
        await asyncio.sleep(0.3)
        entries = server.journal()
        show("requests so far, and the record of the silent one", [len(entries), entries[0]["response"] | {"fixture": "..."}])
        after = await ask(agent, conversation, "Hello again.")
    show("the next answer", after)
    verdict(f"5, {way}", error.startswith("AnswerTimedOutError") and len(entries) == 1
            and entries[0]["response"].get("interruptReason") == "client aborted"
            and after == [("text", "Back "), ("text", "again.")])
    server.http.post("/__aimock/reset")


clean_environment()
with aimock(name="check_5") as running:
    for name in WAYS:
        asyncio.run(silent(running, name))
```

### `check_7_and_8.py`

```python
"""Check 7: the control interface with AIMOCK_API_KEYS. Check 8: which key did a request carry?"""

import asyncio
import hashlib
import json
import subprocess

import httpx
from trial import AIMOCK_CLI, KEY, TRIAL, Aimock, aimock, ask, backend_agent, clean_environment, show, text_answer, verdict

OTHER_KEY = "another-made-up-key-for-the-trial"


async def one_question(server: Aimock, key: str) -> str:
    from app.agent import ModelProviderError

    async with backend_agent(server, key=key) as agent:
        conversation = await agent.start_conversation()
        try:
            return "".join(text for _, text in await ask(agent, conversation, "Hello."))
        except ModelProviderError as error:
            return f"{type(error).__name__} {error.status_code}: {error}"


def control_interface() -> None:
    print("-- 7: started with AIMOCK_API_KEYS")
    with aimock(name="check_7", key=KEY, AIMOCK_API_KEYS=KEY) as server:
        seen = {}
        for label, headers in {"no key": {}, "wrong key": {"x-api-key": OTHER_KEY}, "right key": {"x-api-key": KEY}}.items():
            with httpx.Client(base_url=server.address, headers=headers, trust_env=False) as http:
                seen[label] = {
                    "health": http.get("/__aimock/health").status_code,
                    "add an answer": http.post("/__aimock/fixtures", json={"fixtures": []}).status_code,
                    "record": http.get("/__aimock/journal").status_code,
                    "streams": http.get("/__aimock/streams").status_code,
                    "reset": http.post("/__aimock/reset").status_code,
                }
            show(label, seen[label])
        server.add(text_answer("The key ", "was right.", index=0, hold={"afterFrames": 3}))

        async def with_a_hold() -> list[str]:
            async with backend_agent(server) as agent:
                answer = await agent.begin_answer(await agent.start_conversation(), "Hello.")
                pieces = [(await anext(answer)).text]
                server.release(server.streams(state="held")[0]["id"])
                return pieces + [piece.text async for piece in answer]

        right = asyncio.run(with_a_hold())
        show("the backend with the right key, with a hold", right)
        server.add(text_answer("This must not come.", index=0))
        wrong = asyncio.run(one_question(server, OTHER_KEY))
        show("the backend with a wrong key", wrong)
        entries = server.journal()
        show("requests in the record (two were sent)", len(entries))
        show("key in the record", entries[0]["headers"]["x-api-key"])
        others = {k: v for k, v in seen["wrong key"].items() if k != "health"}
        verdict("7", set(others.values()) == {401} and set(seen["right key"].values()) == {200}
                and right == ["The key ", "was right."] and "401" in wrong)


def named_keys() -> None:
    print("-- 8: started with two named keys and the access log")
    keys = json.dumps([{"id": "key-of-the-test", "secret": KEY}, {"id": "other-key", "secret": OTHER_KEY}])
    with aimock("--access-log", name="check_8_named_keys", key=KEY, AIMOCK_KEYS_JSON=keys) as server:
        server.add(text_answer("One.", index=0), text_answer("Two.", index=1))
        asyncio.run(one_question(server, KEY))
        asyncio.run(one_question(server, OTHER_KEY))
        asyncio.run(one_question(server, "a-third-made-up-key"))
        lines = [line for line in server.log.read_text().splitlines() if "messages" in line]
        for line in lines:
            print("  server log: " + line)
        show("key in the record", [e["headers"]["x-api-key"] for e in server.journal()])
        expected = hashlib.sha256(KEY.encode()).hexdigest()[:12]
        show("first 12 characters of the SHA-256 of the key", expected)
        answered = [json.loads(line.split("fixture ", 1)[1]) for line in lines if "] fixture " in line]
        verdict("8, the log names the key", [a["keyId"] for a in answered] == ["key-of-the-test", "other-key"]
                and answered[0]["keyFingerprint"] == expected)


def as_a_library() -> None:
    print("-- 8: as a library: a function of the test gets the headers as they were sent")
    out = subprocess.run(
        ["/usr/bin/env", "-i", "PATH=/opt/homebrew/bin:/usr/bin:/bin", f"HOME={TRIAL / 'home'}",
         "node", str(TRIAL / "scripts/key_through_the_library.mjs"), str(AIMOCK_CLI.parent / "index.js"), KEY],
        capture_output=True, text=True, timeout=20,
    )
    print("  " + (out.stdout + out.stderr).strip().replace("\n", "\n  "))
    verdict("8, the library shows the key", f"the function saw: {KEY}" in out.stdout)


clean_environment()
with aimock(name="check_8_plain") as plain:
    print("-- 8: started with no key setting")
    plain.add(text_answer("One.", index=0))
    asyncio.run(one_question(plain, KEY))
    entry = plain.journal()[0]
    show("x-api-key in the record", entry["headers"]["x-api-key"])
    show("the key anywhere in the whole record", str(KEY in json.dumps(entry)))
control_interface()
named_keys()
as_a_library()
```

### `key_through_the_library.mjs`

```javascript
// Starts aimock as a JavaScript library and reads the key in a match function of its own.
//   node key_through_the_library.mjs <index.js of aimock> <made-up key>
const [library, key] = process.argv.slice(2);
const { LLMock } = await import(library);
const mock = new LLMock({ port: 0 });
let seen;
mock.on(
  { predicate: (request, sent) => { seen = sent.headers["x-api-key"]; return true; } },
  { content: "Fine." },
);
const address = await mock.start();
const answer = await fetch(`${address}/v1/messages`, {
  method: "POST",
  headers: { "x-api-key": key, "content-type": "application/json" },
  body: JSON.stringify({ model: "m", max_tokens: 5, messages: [{ role: "user", content: "x" }] }),
});
console.log(`status ${answer.status} from ${new URL(address).hostname}`);
console.log(`the function saw: ${seen}`);
console.log(`the record shows: ${mock.getRequests()[0].headers["x-api-key"]}`);
await mock.stop();
```

### `check_9.py`

```python
"""Check 9: a plain request, not a stream, as messages.create of the package "anthropic" sends it."""

import httpx
from trial import KEY, MODEL, aimock, show, text_answer, verdict

USAGE = {"input_tokens": 321, "output_tokens": 12, "cache_read_input_tokens": 100, "cache_creation_input_tokens": 20}
WHOLE = {"id": "msg_whole", "type": "message", "role": "assistant", "model": MODEL,
         "content": [{"type": "text", "text": "The whole body, written by the test."}],
         "stop_reason": "end_turn", "stop_sequence": None, "usage": USAGE}
with aimock(name="check_9") as server:
    server.add(
        {"match": {"sequenceIndex": 0}, "response": {"content": "A planned answer.", "usage": USAGE}},
        {"match": {"sequenceIndex": 1}, "response": {"raw": {"wire": "anthropic", "json": WHOLE}}},
        {"match": {"sequenceIndex": 2}, "response": {"content": "No figures given."}},
        text_answer("Only events.", index=3),
    )
    answers = [httpx.post(
        server.address + "/v1/messages", trust_env=False,
        headers={"x-api-key": KEY, "anthropic-version": "2023-06-01"},
        json={"model": MODEL, "max_tokens": 100, "system": "Judge.", "messages": [{"role": "user", "content": "Is it right?"}]},
    ) for _ in range(4)]
    for label, answer in zip(["short form with figures", "exact body", "short form, no figures", "events only"], answers, strict=True):
        show(label, f"{answer.status_code} {answer.headers['content-type']} {answer.text}")
    verdict("9", answers[0].json()["usage"] == USAGE and answers[0].json()["content"] == [{"type": "text", "text": "A planned answer."}]
            and answers[1].json() == WHOLE)
```

### `check_10.py`

```python
"""Check 10: how long a start and a stop take, and what a stop does in two unkind cases."""

import os
import signal
import statistics
import subprocess
import sys
import threading
import time

import httpx
from trial import Aimock, aimock, show, text_answer


def still_runs(pid: int) -> bool:
    return subprocess.run(["ps", "-p", str(pid)], capture_output=True).returncode == 0


if sys.argv[1:] == ["child"]:
    server = Aimock(name="check_10_child")
    print(server.process.pid, flush=True)
    time.sleep(60)

starts, resets, ports = [], [], []
servers = [Aimock(name=f"check_10_{i}") for i in range(10)]
for server in servers:
    starts.append(server.seconds_to_start)
    ports.append(server.address.rsplit(":", 1)[1])
    begun = time.monotonic()
    server.http.post("/__aimock/reset")
    resets.append(time.monotonic() - begun)
show("ten servers at the same time, different ports", str(len(set(ports)) == 10))
for server in servers:
    server.stop()
show("seconds from the start to the first answer: median, longest", [round(statistics.median(starts), 3), round(max(starts), 3)])
show("seconds for a stop: longest", round(max(s.seconds_to_stop for s in servers), 3))
show("seconds for a reset: median", round(statistics.median(resets), 4))

print("-- a stop while a stream is held and its reader still waits")
with aimock(name="check_10_held") as server:
    server.add(text_answer("one ", "two", index=0, hold={"afterFrames": 3, "timeoutMs": 6000}))

    def read() -> None:
        try:
            httpx.post(server.address + "/v1/messages", trust_env=False, timeout=60, json={
                "model": "m", "max_tokens": 5, "stream": True, "messages": [{"role": "user", "content": "x"}]})
        except httpx.HTTPError as error:
            show("the reader got", type(error).__name__)

    reader = threading.Thread(target=read)
    reader.start()
    server.streams(state="held", waitMs=5000)
reader.join()

print("-- the process that started aimock is killed")
child = subprocess.Popen([sys.executable, __file__, "child"], stdout=subprocess.PIPE, text=True)
assert child.stdout is not None
pid = int(child.stdout.readline())
child.kill()
child.wait()
time.sleep(1)
show("aimock still runs a second later", str(still_runs(pid)))
os.kill(pid, signal.SIGTERM)
time.sleep(1)
show("aimock still runs after a SIGTERM of its own", str(still_runs(pid)))
```

### `test_sketch.py`

```python
"""Check 10: a sketch of how a test of pytest starts and stops aimock. It ran in the trial folder."""

import asyncio
import os
import re
import secrets
import subprocess
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest

from app.agent import Agent
from app.config import Settings

CLI = Path(__file__).parent.parent / "node/node_modules/@copilotkit/aimock/dist/cli.js"


class PlannedModel:
    def __init__(self, address: str) -> None:
        self.address = address
        self.http = httpx.Client(base_url=address, trust_env=False)
        self._planned = 0

    def answer(self, *pieces: str) -> None:
        # The index is the number of answers that still wait, not of all answers so far.
        served = sum(1 for e in self.http.get("/__aimock/journal").json() if e["response"]["fixture"])
        deltas = [{"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": p}} for p in pieces]
        message = {"id": "m", "type": "message", "role": "assistant", "model": "m", "content": [],
                   "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}
        events: list[dict[str, Any]] = [
            {"type": "message_start", "message": message},
            {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
            *deltas,
            {"type": "content_block_stop", "index": 0},
            {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 1}},
            {"type": "message_stop"},
        ]
        fixture = {"match": {"sequenceIndex": self._planned - served}, "response": {"raw": {"wire": "anthropic", "events": events}}}
        self.http.post("/__aimock/fixtures", json={"fixtures": [fixture]}).raise_for_status()
        self._planned += 1

    def forget(self) -> None:
        self.http.post("/__aimock/reset").raise_for_status()
        self._planned = 0


@pytest.fixture(scope="session")
def aimock_server(tmp_path_factory: pytest.TempPathFactory) -> Iterator[PlannedModel]:
    folder = tmp_path_factory.mktemp("aimock")
    log = folder / "server.log"
    with log.open("w") as output:
        process = subprocess.Popen(
            ["node", str(CLI), "--port", "0", "--fixtures", str(folder), "--journal-body-cap", "0"],
            env={"PATH": os.environ["PATH"], "HOME": str(folder)}, stdout=output, stderr=output,
        )
    try:
        deadline = time.monotonic() + 15
        while not (found := re.search(r"listening on (\S+)", log.read_text())):
            assert process.poll() is None and time.monotonic() < deadline, log.read_text()
            time.sleep(0.01)
        model = PlannedModel(found[1])
        yield model
        model.forget()  # lets no held stream delay the stop
        model.http.close()
    finally:
        process.terminate()
        process.wait(10)


@pytest.fixture
def model(aimock_server: PlannedModel, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> PlannedModel:
    aimock_server.forget()
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("POC_MODEL_PROVIDER_ADDRESS", aimock_server.address)
    monkeypatch.setenv("POC_MODEL_API_KEY", secrets.token_urlsafe(24))
    monkeypatch.setenv("POC_SESSION_DIRECTORY", str(tmp_path / "sessions"))
    return aimock_server


async def talk(model: PlannedModel) -> list[str]:
    agent = Agent(Settings())
    await agent.start()
    try:
        conversation = await agent.start_conversation()
        pieces = [p.text async for p in await agent.begin_answer(conversation, "One?")]
        model.answer("Later.")
        pieces += [p.text async for p in await agent.begin_answer(conversation, "Two?")]
        pieces += [p.text async for p in await agent.begin_answer(conversation, "Three?")]
        return pieces
    finally:
        await agent.stop()


@pytest.mark.parametrize("run", [1, 2])
def test_answers_come_in_order(model: PlannedModel, run: int) -> None:
    model.answer("The ", "sky.")
    model.answer("Second.")
    assert asyncio.run(talk(model)) == ["The ", "sky.", "Second.", "Later."]
```

### `run_sketch.py`

```python
"""Runs test_sketch.py with the pytest of the backend. Writes no file outside the trial folder."""

import sys

import pytest
from trial import TRIAL, clean_environment

clean_environment()
sys.exit(pytest.main([
    str(TRIAL / "scripts/test_sketch.py"), "-v", "--durations=0", "-p", "no:cacheprovider",
    "-c", "/dev/null", "--rootdir", str(TRIAL / "scripts"), "--basetemp", str(TRIAL / "tmp/pytest"),
]))
```

### `log_connections.cjs`

```javascript
// Loaded into the node process before aimock. Writes down every connection that JavaScript code
// opens and every host name that it looks up. It does not stop them.
const fs = require("node:fs");
const net = require("node:net");
const dns = require("node:dns");
const dgram = require("node:dgram");
const note = (line) => fs.appendFileSync(process.env.CONNECTION_LOG, line + "\n");
note(`loaded in ${process.argv[1]}`);
const connect = net.Socket.prototype.connect;
net.Socket.prototype.connect = function (...args) {
  note(`connect ${JSON.stringify(args, (k, v) => (typeof v === "function" ? undefined : v)).slice(0, 300)}`);
  return connect.apply(this, args);
};
for (const owner of [dns, dns.promises]) {
  for (const name of Object.keys(owner).filter((n) => n === "lookup" || n.startsWith("resolve"))) {
    const original = owner[name];
    owner[name] = function (...args) { note(`${name} ${args[0]}`); return original.apply(this, args); };
  }
}
const send = dgram.Socket.prototype.send;
dgram.Socket.prototype.send = function (...args) { note("udp send"); return send.apply(this, args); };
require("node:module").syncBuiltinESMExports();
```

### `watch_network.py`

```python
"""Does aimock open a connection by itself? A run with every kind of use, then 60 seconds of rest."""

import subprocess
import time

import httpx
from trial import KEY, TRIAL, aimock, show, text_answer, verdict

HOOK = TRIAL / "scripts/log_connections.cjs"
log = TRIAL / "output/watch_network.connections.txt"
control = TRIAL / "output/watch_network.control.txt"
for file in (log, control):
    file.unlink(missing_ok=True)

# The control: a node program that calls fetch must show up, and so must a bare server that only
# listens on 127.0.0.1, which asks for its own address. Both addresses are of this machine.
CONTROL = """
require('node:http').createServer().listen(0, '127.0.0.1', function () {
  const port = this.address().port;
  this.close(() => fetch(`http://127.0.0.1:${port}/`).catch(() => console.log('  control: refused, as it should be')));
});
"""
subprocess.run(["/usr/bin/env", "-i", "PATH=/opt/homebrew/bin:/usr/bin:/bin", f"HOME={TRIAL / 'home'}",
                f"CONNECTION_LOG={control}", "node", "--require", str(HOOK), "-e", CONTROL], check=True)
show("control", control.read_text())

with aimock(name="watch_network", NODE_OPTIONS=f"--require={HOOK}", CONNECTION_LOG=str(log)) as server:
    server.add(text_answer("one ", "two", index=0), {"match": {"sequenceIndex": 1}, "response": {"content": "Whole."}})
    for stream in (True, False, True):
        httpx.post(server.address + "/v1/messages", trust_env=False, headers={"x-api-key": KEY}, json={
            "model": "m", "max_tokens": 5, "stream": stream, "messages": [{"role": "user", "content": "x"}]})
    show("statuses", [e["response"]["status"] for e in server.journal()])
    time.sleep(60)
    listing = subprocess.run(["lsof", "-a", "-i", "-n", "-P", "-p", str(server.process.pid)], capture_output=True, text=True).stdout
    print(listing)
show("what the hook wrote in the run of aimock", log.read_text())
# The lookup of 127.0.0.1 is node's own, when a server starts to listen: the control has it too.
verdict("network", "connect" in control.read_text() and "lookup 127.0.0.1" in control.read_text()
        and log.read_text().splitlines()[1:] == ["lookup 127.0.0.1"])
```

### The scripts of the second trial

They start as the scripts above do: `run.sh <folder backend/ of the repository> <name of the script>`. `match_count_tests.py` takes the folder of the tests as one more argument.

#### `match_common.py`

```python
"""What the scripts of the second trial share: planned answers that match on the request."""

from typing import Any

import httpx
from trial import KEY, Aimock, message_events, text_block


def planned(match: dict[str, Any], events: list[dict[str, Any]], **more: Any) -> dict[str, Any]:
    """A planned answer with this match, that sends exactly these events."""
    return {"match": match, "response": {"raw": {"wire": "anthropic", "events": events}}, **more}


def text_for(match: dict[str, Any], *pieces: str, **more: Any) -> dict[str, Any]:
    return planned(match, message_events([text_block(*pieces)], "end_turn"), **more)


def error_for(match: dict[str, Any], status: int) -> dict[str, Any]:
    return {"match": match, "response": {"status": status, "error": {"message": "Planned.", "type": "api_error"}}}


def request(server: Aimock, messages: list[dict[str, Any]]) -> str:
    """The text of the answer, or the status when it is an error."""
    answer = httpx.post(server.address + "/v1/messages", headers={"x-api-key": KEY}, trust_env=False, timeout=30,
                        json={"model": "m", "max_tokens": 5, "stream": True, "messages": messages})
    if answer.status_code != 200:
        return f"status {answer.status_code}"
    return "".join(line.split('"text":"')[1].split('"')[0] for line in answer.text.splitlines() if "text_delta" in line)


def user(text: str) -> dict[str, Any]:
    return {"role": "user", "content": text}


def say(server: Aimock, text: str) -> str:
    return request(server, [user(text)])
```

#### `match_http.py`

```python
"""Questions 1 and 2: what a match looks at, and answers matched on the user's message. Plain HTTP."""

from concurrent.futures import ThreadPoolExecutor

from match_common import request, say, text_for, user
from trial import Aimock, aimock, clean_environment, show, verdict


def what_is_compared(server: Aimock) -> None:
    print("-- 1a: the text is a part of the last user message, with the same capital letters")
    server.add(text_for({"userMessage": "apple"}, "A"), text_for({"userMessage": "pear"}, "P"))
    talk = [user("apple"), {"role": "assistant", "content": "A"}, user("pear")]
    got = [say(server, "one apple, please"), say(server, "Apple"), say(server, "app"), request(server, talk)]
    show("part, other capital, too short, two messages", got)
    verdict("1a", got == ["A", "status 404", "status 404", "P"])


def two_that_match(server: Aimock) -> None:
    print("-- 1b: two answers match; the first one added is served, again and again")
    server.add(text_for({"userMessage": "Hello"}, "short"), text_for({"userMessage": "Hello again"}, "long"))
    got = [say(server, "Hello again") for _ in range(3)]
    show("served", got)
    verdict("1b", got == ["short"] * 3)


def served_once(server: Aimock) -> None:
    print("-- 1c: message and the fixed number 0: served once; the same message planned again later")
    server.add(text_for({"userMessage": "apple", "sequenceIndex": 0}, "A"))
    server.add(text_for({"userMessage": "pear", "sequenceIndex": 0}, "P"))
    got = [say(server, "pear"), say(server, "apple"), say(server, "apple")]
    server.add(text_for({"userMessage": "apple", "sequenceIndex": 0}, "A2"))
    got += [say(server, "apple"), say(server, "apple")]
    show("served", got)
    verdict("1c", got == ["P", "A", "status 404", "A2", "status 404"])


def another_order(server: Aimock) -> None:
    print("-- 2a: planned for alpha, beta, gamma; asked as gamma, alpha, beta")
    server.add(*(text_for({"userMessage": m}, f"to {m}") for m in ("alpha", "beta", "gamma")))
    got = [say(server, m) for m in ("gamma", "alpha", "beta")]
    show("served", got)
    verdict("2a", got == ["to gamma", "to alpha", "to beta"])


def added_later(server: Aimock) -> None:
    print("-- 2b: the case that failed in check 3a: one is served, then one more is added")
    server.add(*(text_for({"userMessage": m}, f"to {m}") for m in ("alpha", "beta", "gamma")))
    got = [say(server, "alpha")]
    server.add(text_for({"userMessage": "delta"}, "to delta"))
    got += [say(server, m) for m in ("delta", "beta", "gamma")]
    show("served", got)
    verdict("2b", got == ["to alpha", "to delta", "to beta", "to gamma"])


def the_same_message(server: Aimock) -> None:
    print("-- 2c: the same message two times, two answers")
    server.add(text_for({"userMessage": "same"}, "first"), text_for({"userMessage": "same"}, "second"))
    without = [say(server, "same") for _ in range(2)]
    show("no number", without)
    server.http.post("/__aimock/reset")
    server.add(*(text_for({"userMessage": "same", "sequenceIndex": i}, t) for i, t in enumerate(["first", "second"])),
               text_for({"userMessage": "other"}, "other"))
    numbered = [say(server, m) for m in ("same", "other", "same")]
    show("numbered for this message only, another message between", numbered)
    server.http.post("/__aimock/reset")
    server.add(*(text_for({"userMessage": "same", "sequenceIndex": i}, t) for i, t in enumerate(["first", "second"])))
    later = [say(server, "same")]
    server.add(text_for({"userMessage": "same", "sequenceIndex": 2}, "third"))
    later += [say(server, "same") for _ in range(2)]
    show("a third for the same message, added after one was served, as number 2", later)
    server.http.post("/__aimock/reset")
    server.add(text_for({"userMessage": "same", "turnIndex": 0}, "first"), text_for({"userMessage": "same", "turnIndex": 1}, "second"))
    talk = [user("same"), {"role": "assistant", "content": "first"}, user("same")]
    turns = [request(server, talk[:1]), request(server, talk), request(server, talk[:1])]
    show("told apart by the turn of one conversation, then a new conversation", turns)
    verdict("2c", without == ["first", "first"] and numbered == ["first", "other", "second"]
            and later == ["first", "second", "status 404"] and turns == ["first", "second", "first"])


def many_at_once(server: Aimock) -> None:
    print("-- 2d: 40 requests at the same time with 40 messages, planned in the opposite order")
    names = [f"message-{i:02}" for i in range(40)]
    server.add(*(text_for({"userMessage": n}, f"to {n}") for n in reversed(names)))
    with ThreadPoolExecutor(40) as pool:
        got = list(pool.map(lambda n: say(server, n), names))
    show("right answers", sum(g == f"to {n}" for g, n in zip(got, names, strict=True)))
    verdict("2d", got == [f"to {n}" for n in names])


def two_tool_results(server: Aimock) -> None:
    print("-- 4, more: two results in one request; the id is compared with the last one only")
    call = {"type": "tool_use", "name": "t", "input": {}}
    talk = [user("notes"), {"role": "assistant", "content": [{**call, "id": "id_1"}, {**call, "id": "id_2"}]},
            {"role": "user", "content": [{"type": "tool_result", "tool_use_id": i, "content": "x"} for i in ("id_1", "id_2")]}]
    server.add(text_for({"toolCallId": "id_1"}, "by the first"), text_for({"toolCallId": "id_2"}, "by the last"))
    got = [request(server, talk)]
    server.http.post("/__aimock/reset")
    server.add(text_for({"userMessage": "notes"}, "the plan for the message"))
    got.append(request(server, talk))
    show("by id, then with the message alone", got)
    verdict("4, more", got == ["by the last", "the plan for the message"])


clean_environment()
with aimock(name="match_http") as running:
    for step in (what_is_compared, two_that_match, served_once, another_order, added_later, the_same_message, many_at_once, two_tool_results):
        step(running)
        assert running.http.post("/__aimock/reset").json() == {"reset": True}
```

#### `match_backend.py`

```python
"""Question 3, and requests that the runtime repeats: through backend/app/agent.py, unchanged."""

import asyncio
import time
from typing import Any

from match_common import error_for, text_for
from trial import Aimock, aimock, ask, backend_agent, clean_environment, show, verdict


def last_text(entry: dict) -> str:
    return "".join(part.get("text", "") for part in entry["requestBody"]["messages"][-1]["content"])


async def two_conversations(server: Aimock) -> None:
    print("-- 3a: one answer is held, a second is added and served, the first goes on")
    server.add(text_for({"userMessage": "Slow question"}, "Slow ", "answer.", hold={"afterFrames": 3}))
    async with backend_agent(server) as agent:
        slow_id, quick_id = await agent.start_conversation(), await agent.start_conversation()
        slow = await agent.begin_answer(slow_id, "Slow question")
        first = (await anext(slow)).text
        server.add(text_for({"userMessage": "Quick question"}, "Quick ", "answer."))
        quick = "".join(text for _, text in await ask(agent, quick_id, "Quick question"))
        held = server.streams(state="held")
        server.release(held[0]["id"])
        rest = [piece.text async for piece in slow]
    show("slow, then quick", [[first, *rest], quick])
    verdict("3a", [first, *rest] == ["Slow ", "answer."] and len(held) == 1 and quick == "Quick answer.")


async def two_messages(server: Aimock) -> None:
    print("-- 3b: one conversation, two messages")
    server.add(text_for({"userMessage": "What colour is the sky?"}, "Blue."), text_for({"userMessage": "And the grass?"}, "Green."))
    async with backend_agent(server) as agent:
        conversation = await agent.start_conversation()
        got = [await ask(agent, conversation, m) for m in ("What colour is the sky?", "And the grass?")]
    entries = server.journal()
    show("served", got)
    show("roles in request 2", [m["role"] for m in entries[1]["requestBody"]["messages"]])
    show("last message as the runtime sent it", last_text(entries[1]))
    verdict("3b", got == [[("text", "Blue.")], [("text", "Green.")]] and len(entries) == 2)


async def changed_texts(server: Aimock) -> None:
    print("-- 3c: messages of the tests with white space at the ends, each in a new conversation")
    texts = ["  What colour\nis the sky?  ", "  Plans\n\nfor   the\tweekend \r\n ", "Two lines:\n  *one* and `two` — 你好"]
    outcome = []
    async with backend_agent(server) as agent:
        for text in texts:
            for match in (text, text.rstrip()):
                server.http.post("/__aimock/reset")
                server.add(text_for({"userMessage": match}, "found"))
                outcome.append([match, await answer_or_error(agent, await agent.start_conversation(), text)])
            print(f"  sent {text!r}; it arrived as {last_text(server.journal()[0]).split('</current_datetime>')[1]!r}")
    show("[match, answer]", outcome)
    verdict("3c", [a for _, a in outcome] == ["ModelProviderError 404", "found", "ModelProviderError 404", "found", "found", "found"])


async def answer_or_error(agent: Any, conversation: str, text: str) -> str:
    try:
        return "".join(piece for _, piece in await ask(agent, conversation, text))
    except Exception as error:
        return f"{type(error).__name__} {getattr(error, 'status_code', '')}".strip()


async def after_an_error(server: Aimock) -> None:
    fails, again = {"userMessage": "This one fails."}, {"userMessage": "Try again."}
    ways = {
        "no number": ([error_for(fails, 400), text_for(again, "Working.")], "ModelProviderError 400"),
        "no number, the later answer planned first": ([text_for(again, "Working."), error_for(fails, 400)], "Working."),
        "the fixed number 0 for both": ([error_for({**fails, "sequenceIndex": 0}, 400), text_for({**again, "sequenceIndex": 0}, "Working.")], "Working."),
    }
    for name, (answers, expected) in ways.items():
        print(f"-- 3d: a message that failed, then another in the same conversation; {name}")
        server.http.post("/__aimock/reset")
        server.add(*answers)
        async with backend_agent(server) as agent:
            conversation = await agent.start_conversation()
            got = [await answer_or_error(agent, conversation, m) for m in ("This one fails.", "Try again.")]
        show("got", got)
        verdict(f"3d, {name}, second answer is {expected!r}", got == ["ModelProviderError 400", expected])
    messages = server.journal()[1]["requestBody"]["messages"]
    show("messages in request 2", [[m["role"], [p["text"] for p in m["content"]]] for m in messages])


async def after_a_stop(server: Aimock) -> None:
    for name, number, expected in (("no number", {}, "one "), ("the fixed number 0 for both", {"sequenceIndex": 0}, "A new answer.")):
        print(f"-- 3e: an answer that is closed early, then another message; {name}")
        server.http.post("/__aimock/reset")
        server.add(text_for({"userMessage": "Count to four.", **number}, "one ", "two ", hold={"afterFrames": 3}),
                   text_for({"userMessage": "Something else.", **number}, "A new ", "answer."))
        async with backend_agent(server) as agent:
            conversation = await agent.start_conversation()
            answer = await agent.begin_answer(conversation, "Count to four.")
            await anext(answer)
            await answer.aclose()
            answer = await agent.begin_answer(conversation, "Something else.")
            # The first answer would be held again, so only its first piece is read then.
            got = (await anext(answer)).text
            if got == "one ":
                await answer.aclose()
            else:
                got += "".join([piece.text async for piece in answer])
        show("the second answer", got)
        verdict(f"3e, {name}, second answer begins with {expected!r}", got == expected)


async def repeated_requests(server: Aimock) -> None:
    failing = {"userMessage": "Same."}
    cases = {
        "404, no number": [error_for(failing, 404)],
        "429, no number": [error_for(failing, 429)],
        "500, no number": [error_for(failing, 500)],
        "500 with the fixed number 0, nothing more planned": [error_for({**failing, "sequenceIndex": 0}, 500)],
        "500 and then an answer, numbers 0 and 1": [error_for({**failing, "sequenceIndex": 0}, 500), text_for({**failing, "sequenceIndex": 1}, "Second try.")],
    }
    for name, answers in cases.items():
        print(f"-- 5: one message; {name}")
        server.http.post("/__aimock/reset")
        server.add(*answers)
        async with backend_agent(server, wait=40) as agent:
            started = time.monotonic()
            got = await answer_or_error(agent, await agent.start_conversation(), "Same.")
        show("got, seconds, status of each request", [got, round(time.monotonic() - started, 1), [e["response"]["status"] for e in server.journal()]])


clean_environment()
with aimock(name="match_backend") as running:
    for step in (two_conversations, two_messages, changed_texts, after_an_error, after_a_stop, repeated_requests):
        asyncio.run(step(running))
        assert running.http.post("/__aimock/reset").json() == {"reset": True}
```

#### `match_tool.py`

```python
"""Question 4: a thinking block and a tool call, then a text, told apart with no numbering.

The start of the SDK is copied from check_2.py, which runs its checks when it is imported.
"""

import asyncio
import secrets
from typing import Any

from copilot import CopilotClient, RuntimeConnection, define_tool
from copilot.rpc import PermissionDecisionApproveOnce
from match_common import planned, text_for
from pydantic import BaseModel
from trial import KEY, MODEL, SYSTEM_PROMPT, TRIAL, Aimock, aimock, clean_environment, message_events, show, thinking_block, tool_block, verdict

MESSAGE = "Please look up a note."


class LookUpNote(BaseModel):
    name: str


async def look_up_note(arguments: LookUpNote) -> str:
    return f"The note called {arguments.name}."


async def one_message(server: Aimock) -> list[Any]:
    client = CopilotClient(
        mode="empty",
        runtime=RuntimeConnection.for_inprocess(base_directory=str(TRIAL / "sessions")),
        github={"use_logged_in_user": False},
    )
    await client.start()
    tool = define_tool("look_up_note", description="Gives back one note.", handler=look_up_note, params_type=LookUpNote)
    provider = {"name": "provider", "type": "anthropic", "base_url": server.address, "api_key": KEY}
    session = await client.create_session(
        session_id=secrets.token_hex(16),
        model=MODEL,
        system_message={"mode": "replace", "content": SYSTEM_PROMPT},
        permissions={"on_request": lambda request, invocation: PermissionDecisionApproveOnce()},
        inference={"default_provider": "provider", "providers": [provider]},
        tools={"available_tools": ["custom:look_up_note"], "definitions": [tool]},
        github={"capi": {"enabled": False}},
        events={"streaming": True},
        working_directory=str(TRIAL / "empty_fixtures"),
    )
    seen: list[Any] = []
    idle = asyncio.Event()
    loop = asyncio.get_running_loop()

    def receive(event: Any) -> None:
        kind = event.type.value
        if kind in ("assistant.reasoning_delta", "assistant.message_delta"):
            seen.append(event.data.delta_content)
        elif kind in ("tool.execution_start", "session.error"):
            seen.append(kind)
        elif kind == "session.idle":
            loop.call_soon_threadsafe(idle.set)

    session.on(receive)
    try:
        await session.send(MESSAGE)
        await asyncio.wait_for(idle.wait(), 40)
    finally:
        await session.disconnect()
        await client.stop()
    return seen


clean_environment()
call = message_events([thinking_block("I need a note."), tool_block("toolu_match_1", "look_up_note", {"name": "travel"})], "tool_use")
first, last = {"userMessage": MESSAGE}, "The note is found."
ways = {
    "a tool result is there or not": [planned({**first, "hasToolResult": False}, call), text_for({**first, "hasToolResult": True}, last)],
    "the id of the tool call, planned before the call": [text_for({"toolCallId": "toolu_match_1"}, last), planned(first, call)],
    "the number of the turn": [planned({**first, "turnIndex": 0}, call), text_for({**first, "turnIndex": 1}, last)],
}
with aimock(name="match_tool") as running:
    for name, answers in ways.items():
        print(f"-- {name}")
        running.add(*answers)
        events = asyncio.run(one_message(running))
        statuses = [e["response"]["status"] for e in running.journal()]
        show("events", events)
        show("status of each request", statuses)
        verdict(f"4, {name}", events == ["I need a note.", "tool.execution_start", last] and statuses == [200, 200])
        running.http.post("/__aimock/reset")
```

#### `match_count_tests.py`

```python
"""Question 5: lists the tests that plan answers. The sorting into kinds was done by reading them."""

import ast
import sys
from pathlib import Path

PLANNING = {"answer", "answer_and_hold", "fail", "stay_silent"}
total = 0
for path in sorted(Path(sys.argv[1]).glob("test_*.py")):
    names = [
        node.name for node in ast.parse(path.read_text()).body
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        and any(isinstance(n, ast.Attribute) and n.attr in PLANNING
                and isinstance(n.value, ast.Name) and n.value.id == "stand_in" for n in ast.walk(node))
    ]
    total += len(names)
    if names:
        print(f"{path.name}: {len(names)}")
print(f"all: {total}")
```
