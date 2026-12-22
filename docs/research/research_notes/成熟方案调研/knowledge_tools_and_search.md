# Ready-made ways to give the agent read-only knowledge: tools, servers, search

Access date of every web page and search: 2026-12-21 (US Eastern Time). Nothing was run. No dataset file was downloaded. Questions 1 to 6 of the brief are answered in sections 1 to 6. Sections 7 to 11 are the parts the brief asked for at the end.

## How to read the labels

- READ: I fetched the page. The fetch tool passes a page through a small model first, so quotes, numbers and table cells may be slightly off. I did not read any web page verbatim in full. Where the tool said it saw only part of a long page, I say so.
- SOURCE: I read the lines myself in the installed package of SDK 2.0.1 (`backend/.venv/lib/python3.13/site-packages/copilot/`). Grep on a single file, then Read of the lines.
- SNIPPET: I saw only a search result summary. Treat as a lead.
- INFERENCE: my own reasoning.
- Kinds of evidence: MEASURED (data someone measured), VENDOR (a maker's claim about its own product), ONE PERSON (one account or one blog).
- "Latest release" dates come from release pages or package pages. When a page showed day and month only, I wrote the year by order of the list and say so.

## Ten main points

1. The SDK already has ready-made parts for this job, and the research so far did not use them: the built-in tools `view`, `grep` and `glob` (names seen in the Copilot CLI issue tracker, READ), a builder `ToolSet().add_builtin(...)` in 2.0.1 (SOURCE, `_mode.py` lines 57 to 61), a permission request of kind `read` that carries the file path (SOURCE, class `PermissionRequestRead` in `_generated/session_events.py`), and MCP server configuration. None of these was tried. Whether `view`, `grep` and `glob` can be confined to one folder is not shown by any source. It needs a trial.
2. An MCP server is a child process that the runtime starts, or a remote address. Nothing in 2.0.1 switches MCP off in the mode "empty", but each MCP tool must be named in the allowlist. Not tried. The official examples for MCP with the SDK use the mode "coding-agent" and `approve_all`, not "empty".
3. The reference filesystem MCP server cannot do the job alone. Its `search_files` matches file names only, not content (READ, 2026-12-21). It also had two path-escape bugs, fixed in 2025.7.1 (CVE-2025-53109 and CVE-2025-53110).
4. Ready-made MCP servers for "search and read over a folder of Markdown" exist, but all are small projects with one maintainer. The best-looking one is `markdown-vault-mcp` (MIT, version 8.0.0 on 2026-12-07, SQLite FTS5, a read-only switch, frontmatter filters). Its result shape is fixed by the project, which may not match the fields the plan wants (`id`, `title`, `section`, `status`, `owner`, `date`, excerpt).
5. For keyword search inside the backend, no library needs to be written. SQLite FTS5 gives `bm25()`, column weights, `snippet()`, incremental inserts and a hidden `rank` column (READ, sqlite.org). `tantivy` (MIT, version 0.27.0) is the other strong choice. `bm25s` cannot add documents without a rebuild (SNIPPET, maintainer's own comment). `rank_bm25` has had no release since 2022-02-16 and is very slow on big sets (MEASURED by the bm25s author).
6. Azure SQL Database has full-text search, and its `FREETEXTTABLE` rank is based on Okapi BM25 (READ, Microsoft Learn, updated 2026-11-02). But the page also says ranks change over time and between runs, and document length is put into 32 buckets. SQLite locally and Azure SQL on Azure would give different rankings for the same query (INFERENCE). One in-process engine used in both places avoids this.
7. Of the retrieval frameworks, none gives "search and read as one unit" that fits the SDK without glue. They give a retriever. You wrap it in `define_tool` or put it behind MCP. Onyx and RAGFlow are whole products (4 CPU and 16 GB RAM or more) and fit as a comparison baseline, not as a part inside one container.
8. The test set ships a ready-made grader. EnterpriseRAG-Bench (MIT) has `answer_evaluation/` with an LLM judge for correctness, a fact-by-fact completeness score, document recall and a count of wrong extra documents. It takes a file with `question_id`, `answer`, `document_ids`. It runs on OpenAI or Anthropic keys. This answers the owner's question "is there a ready-made way to score?" and replaces the hand-made scoring command of task 5 (README read; the judge model, human agreement numbers and cost are not published in what I read).
9. SAG2 has a paper (arXiv 2610.22588, submitted 2026-10-15, revised 2026-11-10) and a reproduction repository for its benchmark (`Zleap-AI/SAG-Benchmark`, MIT, 284 stars, 4 commits). Its default decision model is a hosted, closed-weight service. The authors say open-weight models need "more hardware and engineering". It is not a part to adopt. Keep it as a later comparison only.
10. The SDK has a limit on model turns for each request (`max_tool_turns`) in its main-branch documentation, but I found no trace of it in the installed 2.0.1 package. For task 4, count calls in the project's own tool wrapper or in the hook `on_pre_tool_use`, or wait for a version move. Corrected by the main agent on 2026-12-22: the limit is released. Version 2.0.4 of 2026-11-27 is the first that has it, and the newest, 2.0.16 of 2026-12-18, has it too (read in `python/copilot/session.py` at the tags `v2.0.3`, `v2.0.4` and `v2.0.16`, and in the list of versions on PyPI). Nobody in the project has tried it.

---

## 1. What the SDK offers, ready-made

Earlier notes (`sdk_2_0_1_from_its_source.md`) hold the facts about `define_tool`, `ToolSet`, hooks, events and the large-output rule. I do not repeat them. This section adds what they lack.

### 1.1 Built-in file tools in the mode "empty"

| Fact | Evidence | Label |
|---|---|---|
| `ToolSet().add_builtin(name)` adds `builtin:<name>`; a list form exists | `_mode.py` lines 57 to 61 | SOURCE |
| The only built-in list in the package is `BUILTIN_TOOLS_ISOLATED` (ten names, no file tool) | `_mode.py` line 96, earlier note | SOURCE |
| Built-in tool names seen in the Copilot CLI: `view`, `glob`, `grep` (in `events.jsonl`), and `rg` | github.com/github/copilot-cli/issues/1482 (closed, "resolved in CLI v1.0.117" by a bot comment); SDK release notes v2.0.16-preview.3 ("grep, rg, and glob failures now report telemetry") | READ; ONE PERSON (issue reporter) |
| In that issue a headless run with `--allow-all-paths` still got "Permission denied and could not request permission from user" for glob, grep and read. So these tools do raise permission requests that a host must answer | same issue | READ; ONE PERSON |
| A request of kind `read` has `path`, `resolved_path` (experimental), `intention`, `tool_call_id` | `_generated/session_events.py` lines 9561 to 9573 | SOURCE |
| The CLI limits file access by default to the working directory, its subfolders and the system temp folder. The docs say this scoping "is heuristic" and GitHub does not guarantee files outside trusted folders are protected | docs.github.com CLI command reference (search summary) | SNIPPET; VENDOR |
| Session options that touch folders: `working_directory` (per session, default is the process folder), `filesystem.additional_directories`, `filesystem.trust_working_directory` | `client.py` lines 2059 to 2067 | SOURCE |
| Sandbox: `permissions.sandbox` takes a `SandboxConfig` whose `userPolicy.filesystem` has `readonlyPaths`, `readwritePaths`, `deniedPaths`. The comment says it is "applied when the session is constructed, before MCP servers start". The generated types call it for "sandboxed shell, MCP, and LSP children". Experimental. Which operating systems it works on: not found (the word "seatbelt" names the macOS part) | `client.py` line 3573; `_generated/rpc.py` lines 19301 to 19338 and 61710 onward | SOURCE; platform part INFERENCE |

Can a narrow, read-only set be allowed on one folder only? The pieces exist: allowlist `["builtin:view", "builtin:grep", "builtin:glob"]` and a permission handler that answers `PermissionDecisionApproveOnce()` for a `PermissionRequestRead` whose `resolved_path` is inside the knowledge folder, and rejects the rest. Whether the runtime really sends a read request for every path the three tools touch, for `glob` patterns with `..`, and for reads inside the working directory (the CLI may allow those without asking), is not shown by any source I found. So a folder limit that rests on the handler alone is unproven. The hook `on_pre_tool_use` (`toolArgs`, can answer "deny") is a second check, and the OS sandbox a third. All INFERENCE. Not tried.

Criticism found: the built-ins are a coding agent's tools. `grep` has no ranking, and `view` reads whole files (no read by section). In the paper "BM25 Wins at Scale" a file agent with list, grep and read tools fell from 77.4 to 30.7 points as the set grew to 511,959 documents (MEASURED, see earlier note).

### 1.2 MCP servers in the SDK

- Configuration at tag v2.0.1 (READ, `github.com/microsoft/copilot-sdk/blob/v2.0.1/docs/features/mcp.md`): a local server is a subprocess (`command`, `args`, `env`, `working_directory`, `tools`, `timeout` in milliseconds). A remote one has `type` "http" or "sse", `url`, `headers`, `tools`, `timeout`, and optional OAuth fields. The field `tools` is the only filter: `["*"]` or omitted means all, a list names some, `[]` means none. `disabled_mcp_servers` switches servers off for one session. `session.rpc.mcp.listConfigured()` lists servers and their state (`connected`, `needs-auth`, `failed`). `sandboxConfig` applies before servers start.
- The page's only Python example uses `CopilotClient(mode="coding-agent")` and `PermissionHandler.approve_all`. It says nothing about the mode "empty". The Python README at the same tag shows `ToolSet().add_mcp("<server-key>-<tool-name>")` and the plain form `mcp:<server-key>-<tool-name>` (READ).
- Permission requests: an MCP tool raises kind `mcp` (`PermissionRequestMcp`: `server_name`, `tool_name`, `read_only`, `args`; SOURCE `session_events.py` line 9430). The field `read_only` is the server's own annotation. Release v2.0.2 says read-only tools from non-built-in servers go through the handler (earlier note).
- Known limits (READ, docs.github.com SDK MCP page): MCP is called an evolving feature; a resident resume cannot stop servers that already started; prompt retrieval fails on stdio frames over 1 MiB; diagnostics can hold sensitive data.
- Open issues on 2026-12-21 (READ, issue list, 187 open in total): #2961 "Persist per-session MCP and skill exclusions across disconnect and resume"; #2928 "every live session spawns all extensions and a full MCP set"; #2921 (Windows, stopping a stdio server kills processes it started). None names BYOK or the mode "empty". Only the first page of the list was seen.
- The copy in the container: a local server needs its command in the image. A Python server can be started with the backend's own interpreter, so no Node.js is needed (INFERENCE). Whether a stdio child process starts when the runtime runs in the backend's own process (`for_inprocess`): not found. Needs a trial.
- An MCP server could also run inside the FastAPI process and be reached as a remote server on the loopback address. The official Python MCP SDK (MIT, 25.2k stars, READ) supports stdio, Streamable HTTP and SSE and says it can be added to a FastAPI or Starlette app. The page showed no code and no word on DNS-rebinding protection. INFERENCE for the whole idea.

### 1.3 Custom tools

Covered by the earlier note. One addition: the SDK's own docs list the feature "Changing Tools" (`set_tools`) and say tools "appear in the agent's next model request". No new fact for task 2.

### 1.4 Turn and cost limits

- Main-branch docs (`docs/features/session-limits.md`, READ): `max_tool_turns` caps model turns per request and emits `session.error` with `errorType: "max_tool_turns"`; `maxAiCredits` is a soft cap on credit use; "Usage is checked after model calls return".
- In the installed 2.0.1 package, Grep for `maxToolTurns` and `max_tool_turns` found nothing in `client.py`, `session.py` and `_generated/rpc.py` (SOURCE). The SDK CHANGELOG (READ) names `sessionLimits` with `maxAiCredits` from 2026-07-01 and does not name `maxToolTurns`. A web search found nothing on it. So: documented on the main branch, absent from 2.0.1, version that added it unknown. Corrected on 2026-12-22: version 2.0.4 added it, see main point 10.

### 1.5 Examples, cookbook, projects that use the SDK

| Item | License | What it shows | Fit | Label |
|---|---|---|---|---|
| `microsoft/copilot-sdk` `samples/` (github-fetch, github-release, remaining-services, runtime-host, startup-policy) | MIT (repo) | None is about search or documents | Low | READ |
| `github/awesome-copilot` cookbook for the SDK, eight recipes in five languages, 42.3k stars | MIT | Two recipes use MCP servers (GitHub MCP, Playwright MCP). None is about custom tools or search | Low | READ |
| Elastic Search Labs, "Build a RAG agent with Elasticsearch and GitHub Copilot SDK", Greg Crist, 2026-06-01 | not stated | C#. A search method wrapped as a tool; a `Match` query, five results. It says tool calls need confirmation unless `--allow-all-tools` | Pattern only, not Python | READ; ONE PERSON |
| Microsoft Learn, "Integrate Azure MCP Server with GitHub Copilot SDK", updated 2026-09-25 | docs | Config `"tools": ["group_list", ...]` to limit an MCP server to named tools. The samples use `--allow-all-tools` and `--allow-all-paths`, and an older call shape (`create_session({...})`, `mcp_servers=`) that differs from the 2.0.1 shape (`mcp={"servers": ...}`, SOURCE `client.py`). The doc itself says the allow-all flags are "not recommended for every app" | Shows that examples lag the API | READ |
| Real Python, Microsoft Tech Community, community blogs | not stated | Tutorials for `define_tool` | Low | SNIPPET |
| Open-source Python project that uses the SDK with a document-search tool or MCP server | not found | | | not found |

### 1.6 What changed after 2.0.1

- Latest releases on 2026-12-21 (READ, GitHub releases page; years inferred from the order of the list): v2.0.16 on 2026-12-18 (marked Latest), v2.0.17-preview.0 and preview.1 on 2026-12-21. Sixteen patch releases in about five weeks.
- Items that touch this work (release notes via the fetch tool): v2.0.16 "code search indexing is now off by default for SDK sessions"; v2.0.16 "AHP can auto-approve eligible MCP and custom-tool requests once when policy defaults to `ask`"; v2.0.16-preview.1 "SDK sessions can load `.copilot/mcp-config.json` in trusted workspaces; discovery can suggest up to two skills or MCP servers" (a config-discovery path to check if the pin moves: it must stay off in the mode "empty"); v2.0.15 "`mcp.onAuthRequest` gets a `refresh` reason on 401 (breaking)"; v2.0.16 "`catalog_offer` is now reserved and can't be used for custom tools"; v2.0.17-preview.0 "the view tool now handles WAV/MP3 audio".
- The repository says it is becoming "Microsoft Copilot SDK" and "will move to the Microsoft organization as part of a phased transition" (READ). The package name on PyPI is still `github-copilot-sdk` (SNIPPET).
- No release note I saw mentions the mode "empty" or the allowlist. No security advisory for the SDK was found (SNIPPET).

---

## 2. Ready-made MCP servers for documents and search

The security risks common to all servers are in 2.9. Per-server notes first.

| Server | License | Maturity (read 2026-12-21) | Read-only? | Path limit | Transport | Search | Fit |
|---|---|---|---|---|---|---|---|
| `modelcontextprotocol/servers`, filesystem | Apache-2.0 for new code, MIT for older, docs CC-BY-4.0 (READ) | Repo 93.1k stars. The README calls the servers "reference implementations", "educational examples", not "production-ready". No release or date shown | Yes: flag `--read-only` registers only tools marked `readOnlyHint: true`. Docker mount can be `ro` | Allowed folders from arguments (the recommended way) or from MCP Roots (marked deprecated) | stdio, or `--transport streamable-http` on 127.0.0.1:3001 | `search_files` matches file names by pattern. It does not search content | Can read and list. Cannot search. Needs Node.js |
| `mcollina/mcp-ripgrep` | MIT | 80 stars, 13 commits, no releases, 3 open issues (READ) | The tools only search and list. The README warns the server "executes shell commands using the ripgrep tool" | No root option mentioned | not stated (started with `npx`) | Regex grep, count, list. No ranking | Grep only. Needs `rg` and Node.js |
| `randomm/mcp-rg`, `AtefAndrus/mcp-ripgrep`, `superauu/auu.mcp.rg`, `shk1447/ripgrep-mcp` | not checked | SNIPPET only. One has a `FILES_ROOT` setting, one needs Node.js 22 | not checked | `FILES_ROOT` in one | not checked | Grep | Same as above. Many small copies |
| `markdown-vault-mcp` (Peter van Liesdonk) | MIT | Version 8.0.0 on 2026-12-07. One maintainer. Stars and issues showed blank. The package says "Production/Stable" (its own claim) | Yes. `MARKDOWN_VAULT_MCP_READ_ONLY` hides write tools. The PyPI page says the default is `false`. The project docs snippet says the default is `true`. They disagree, so set it by hand | Vault folder from `MARKDOWN_VAULT_MCP_SOURCE_DIR`. Symbolic links inside the vault are followed on Python 3.13 and later | stdio, Streamable HTTP, Docker image | SQLite FTS5 keyword search (BM25 not confirmed), optional embeddings; `search` takes frontmatter filters; hash-based incremental indexing; optional file watcher. Index is in memory unless a file path is set | Closest to "search and read over a folder". Risks: young, one person, fast version changes, result shape fixed, scale to 500,000 files unknown |
| `gnosis-mcp` (Nicholas Glazer) | MIT | Version 0.17.5 on 2026-09-11. Classifier "4 - Beta" | Six read tools always; three write tools only when `GNOSIS_MCP_WRITABLE=true`, otherwise hidden | Page describes no path limit | MCP at `/mcp` in Docker, `gnosis-mcp serve` | SQLite keyword search with BM25 ranking (FTS5 must exist in Python's SQLite build) | Alternative to the one above. Ingests `.md`, `.txt`, `.json`, `.csv`, optional `.pdf` |
| `mcp-fts5-starter` | not checked | SNIPPET: about 300 lines, "a template" | n/a | n/a | n/a | FTS5 | A template, not a product |
| `arabold/docs-mcp-server` ("Grounded Docs") | MIT | About 2.0k stars, 217 forks, 61 open issues, no release date shown | Not described | Indexes folders, archives, websites | stdio, Streamable HTTP | Full-text search; vectors optional (embedding API of your choice) | Made for library documentation. "Usage telemetry is on by default" (READ). Text goes only to the embedding provider you set |
| `langchain-ai/mcpdoc` | MIT | About 1.0k stars. The page says the repo was archived and is read-only | Reads URLs listed in `llms.txt` files | `--allowed-domains` for local files | stdio, SSE | none (it fetches pages) | Archived. Not for use |
| Context7 (`upstash/context7`) | MIT for the server code | 66.8k stars. The backend, parser and crawler are private. The default setup calls `https://mcp.context7.com/mcp` | Not described | n/a | HTTP | Hosted | Queries leave the machine. Built for public library docs. Not fit |
| `elastic/mcp-server-elasticsearch` | Apache-2.0 | 752 stars. The page says it is "deprecated and will only receive critical security updates". Replacement: the Elastic Agent Builder MCP endpoint, "Elastic 9.2.0+" | No read-only mode. Advice: an API key with minimal rights | By API key rights | stdio, Streamable HTTP | Query DSL, ES|QL | Needs an Elasticsearch cluster. Not fit for one container |
| `opensearch-project/opensearch-mcp-server-py` | Apache-2.0 | 163 stars, 39 open issues | The default tool set is not read-only: `GenericOpenSearchApiTool` can call any endpoint. Tool categories can be disabled | By connection rights. Option `OPENSEARCH_SSRF_GUARD` | stdio, SSE, Streamable HTTP | OpenSearch queries | Needs a cluster |
| Azure MCP Server, tools for Azure AI Search (repo `microsoft/mcp`) | not read | Microsoft Learn pages updated 2026-10-16. Query tool is marked read-only and idempotent. A "read only" server option exists (exact flag not seen) | Yes, by annotation and by server option | Azure roles | stdio (npx, Docker, PyPI `msmcp-azure`) | Keyword, or hybrid when the index has vectors. `queryType` simple, full or semantic | Works only with an Azure AI Search service. Signs in with Azure identity |
| Azure AI Search knowledge base, native MCP endpoint (`/knowledgebases/<name>/mcp`, tool `knowledge_base_retrieve`) | service | Two pages show two preview API versions (2025-11-01-preview and 2026-05-01-preview). GA state of the endpoint not stated | Retrieval only | Service rights | HTTP | Agentic retrieval (a model plans sub-queries) | Paid service and model calls. Later |
| Onyx MCP server | MIT (community edition) | In every Onyx deployment, on by default in its Docker Compose files | Tools are search, web search, open URLs. OAuth gives only `read:search` | Onyx document permissions | Streamable HTTP, OAuth with PKCE, or a personal access token | `search_indexed_documents` (query, `source_types`, `document_set_names`, `time_cutoff`, `retrieval_only`) | Needs the whole Onyx stack. See section 4 |
| Servers built on BM25 or Tantivy | various | SNIPPET: `tantivy-search` (PyPI; the page would not load), `scarif` (link from search gave HTTP 404), many Rust ones (`rmcp-memex`, `trusty-search`). The reference SQLite server is archived | not checked | not checked | not checked | | Not verified. Not recommended |

### 2.9 Security reports about MCP servers in general

- Path escape in the reference filesystem server: CVE-2025-53110 (naive prefix match on the allowed folder) and CVE-2025-53109 (symbolic link bypass), found by Cymulate ("EscapeRoute"), fixed in npm version 2025.7.1, released 2025-07-01 (SNIPPET of NVD, Snyk, Tenable pages; CVSS values differ by site). The current README says its checks "are path-based" and warns that hard links and Windows junctions can defeat them (READ).
- 2026 path-traversal CVEs in small file and search servers: CVE-2026-7384 (a `search_papers` tool), CVE-2026-7318, CVE-2026-7205, CVE-2026-7400 (a filesystem server), CVE-2026-85606 (a firecrawl server) (SNIPPET, vulnerability databases; numbers and dates vary between sites). The pattern: user text reaches a file path with no containment check.
- Counts: Trend Micro looked at over 19,000 MCP repositories and reports that 4.1% of AI-flagged findings were truly exploitable, mostly SQL injection, remote code execution and path traversal (SNIPPET, VENDOR). arXiv 2603.10194 (March 2026) studied 222 repositories (SNIPPET). Vendor blogs give 34% to 82% for single flaws and disagree with each other (SNIPPET, ONE PERSON, discard).
- Prompt injection through data: MCP-38 (arXiv 2603.18063) lists "indirect prompt injection via data" (documents, web pages, records) as a threat class. A Dynatrace study reports an overall attack success rate of 22.9% across frameworks for tool poisoning, and that a Claude model "narrates" the injection and then follows it (SNIPPET, MEASURED, vendor). OWASP says to enforce limits on the server side and not in the system prompt (SNIPPET). A read-only server does not remove this risk. The text that a read tool returns is untrusted input to the model. This is why task 1 of the plan comes first.

---

## 3. Keyword search libraries for a BM25 `search` over 5,000 to 500,000 documents

All "latest release" values below were read on 2026-12-21.

| Candidate | License | Latest release and rhythm | Published build time and size | Add documents without a full rebuild | Filter by field | Word splitting | Notes and criticism |
|---|---|---|---|---|---|---|---|
| SQLite FTS5 (in Python's `sqlite3` when the build has it) | Public domain (READ, sqlite.org/copyright.html; not one of the three accepted licenses, so the owner decides) | Ships with SQLite | I found no published figure for FTS5 alone. Related: SAG2's SQLite lexical index took "under eleven minutes" for all 511,959 documents of EnterpriseRAG-Bench and made no model call (MEASURED by the SAG2 authors, READ of the paper html; their indexer, not plain FTS5). A mirror abstract gives 2.36 s and 25.87 MiB for 11,656 passages (SNIPPET) | Yes. Each commit writes a new b-tree. Merges run by `automerge` (default 4) and `crisismerge` (default 16). `optimize` merges all (READ, sqlite.org/fts5.html) | Store fields as columns or join to a normal table. Column weights go into `bm25()` | `unicode61` (default; splits on spaces and punctuation), `ascii`, `porter` (English only) over another tokenizer, `trigram` (substrings of three or more characters) | `bm25()` uses k1 = 1.2, b = 0.75 and cannot be changed. Smaller is better. External-content tables must be kept in step by triggers. A Turso blog says FTS5 "is also full of caveats and shortcomings" (SNIPPET, VENDOR of a competing database) |
| `tantivy` (`tantivy-py`, Rust under Python) | MIT | 0.27.0 on 21 Oct (2026 by order of the list); 0.26.2 on 17 Sep; 0.26.0 on 29 Apr; 0.25.1 on 2 Dec 2025. About one release every two to five months. 440 stars, 732 commits, 7 open issues. Owner is the `quickwit-oss` organization. Python 3.11 or later. abi3 and musllinux wheels (READ) | Project says English Wikipedia indexes in "under three minutes" multithreaded on the author's desktop (README claim, ONE PERSON, SNIPPET). No size figure found | Yes in principle: add documents and commit. 0.25.0 added delete-by-query (READ). Details of writer and reload: not verified | Query grammar bindings and range queries exist (READ). Exact filter calls: not verified | Tokenizer names such as `en_stem` (SNIPPET) | Tantivy's own claim: about 2 times faster than Lucene on its benchmark. A Lucene committer wrote in 2025 that the 2023 comparisons "were not apples to apples" and Lucene has improved (SNIPPET) |
| `bm25s` | MIT | Package 0.3.17 on PyPI (release date not visible in the page). 1.9k stars, 133 forks (READ) | Throughput against `rank_bm25`: 12.2 against 0.07 queries a second on MS MARCO, 41.85 against 0.1 on NQ (MEASURED by the author). Memory map: 8.61 s to 0.53 s load on NQ (2M+ documents). Index build time not given | No. The maintainer said BM25 scores are precomputed, so adding documents changes counts and needs a rebuild (SNIPPET of GitHub issue 5) | Not in the README. A third-party note says a `weight_mask` exists (SNIPPET, unverified) | Regex splitting, built-in English stopwords, `PyStemmer` | Fast and small. Rebuild on every addition is the cost. Position-based results: you keep your own id list |
| `rank_bm25` | Apache-2.0 | 0.2.2 on 2022-02-16. None since | 0.07 queries a second on MS MARCO (MEASURED by the bm25s author) | Rebuild | none | Your own tokens | Unmaintained and slow. Not for 500,000 documents |
| `Whoosh-Reloaded` | BSD 2-clause | 2.7.5 on 2024-02-02; 2.7.4 on 2024-02-01 (READ). A fork of the unmaintained Whoosh | not found | Yes | Yes (fields) | Python analyzers | Pure Python. Speed at 500,000 documents: no figure found. Low priority |
| OpenSearch | Apache-2.0 | 14.2k stars. Release date not shown | The Onyx test set uses OpenSearch for its BM25 baseline (READ). No timing found | Yes | Yes | Lucene analyzers | A cluster of Java servers. Too heavy for one container (INFERENCE) |
| Elasticsearch | Elastic License 2.0 and SSPL; AGPL was announced as an extra option on 2024-08-29 (READ). Not one of the three accepted licenses | not read | not found | Yes | Yes | Lucene analyzers | Same weight as OpenSearch |
| PostgreSQL full-text search and `pg_textsearch` | `pg_textsearch`: "The PostgreSQL License" per the project news (SNIPPET); its README page did not state a license | v1.6.1, for PostgreSQL 17, 18 and 19 (READ) | A benchmarks page exists; I did not read figures | Yes; update-heavy loads can fragment pages and need `REINDEX` | Other filters are applied after scoring | Postgres configurations | The product's database on Azure is Azure SQL, not Postgres. Not usable there |
| Azure SQL Database full-text search | A feature of the paid database | Microsoft Learn page "Limit search results with RANK" updated 2026-11-02 (READ) | not found | Yes, by population of the index. Rank statistics come from the largest intermediate index, so "ranking statistics can vary in accuracy" until a merge; the docs advise `ALTER FULLTEXT CATALOG ... REORGANIZE` after big loads | Ordinary SQL on other columns | Language word breakers; non-Microsoft filters and word breakers are not supported in Azure SQL Database. Semantic search is not available there (READ, features comparison, updated 2026-11-18) | `FREETEXTTABLE` rank "is based on the OKAPI BM25 ranking formula" (k1 1.2, b 0.75, k3 8.0). `CONTAINSTABLE` rank is a different formula. Document length is put into 32 buckets, so "a document 50 words long is treated the same as a document 100 words long". The page says the actual rank values "typically differ each time the query runs" |
| Azure AI Search | Paid service | Limits page updated 2026-12-11 (READ) | Not published as build time. Limits: Free 50 MB; Basic 15 GB per partition and up to three partitions on new services; up to 24 billion documents per index on Basic to S3; batches of up to 1,000 documents | Yes | Yes (OData filters, scoring profiles, synonym maps) | Lucene analyzers per field | New "Serverless" model billed since 2026-09-13. Price not read: the pricing page showed placeholders. The earlier report gave about 74 dollars a month for Basic (unverified) |
| `scrydb` (SQLite FTS5 plus `sqlite-vec`, arXiv 2608.24060, 2026-08-25) | MIT | 4 stars, 32 commits, no releases (READ) | Mean lexical latency 193 ms across eight BEIR sets up to 523,000 documents (MEASURED by the author, READ of the paper html). Index build time not in what I saw | Not documented. The paper says it does not target "real-time updates" | Not mentioned | FTS5 | Shows FTS5 is usable at this size. Too young to depend on |

What to take from this table (INFERENCE):

- Nothing here forces the project to write an index or a ranking function. The glue is small: read documents, insert rows or documents, map hits to the `search` result shape.
- Two engines (SQLite locally, Azure SQL on Azure) would rank differently. An in-process engine (FTS5 file or tantivy index) behaves the same everywhere. Where the index file lives in the container (the Azure Files share had "database is locked" reports, per `docs/tasks.md`) is a separate question for the deployment.
- FTS5 fits the owner's SQL knowledge. Tantivy is faster and has an active release rhythm but adds a Rust library and a separate index folder.

---

## 4. Retrieval frameworks and whole products

What "use it directly" means with this SDK. The SDK runs the agent loop and calls tools. A framework's retriever returns hits. So the use is: `define_tool` around `retriever.retrieve()` inside the backend, or a framework service behind an MCP server. Using a framework's own agent loop would replace the SDK, which is a different project. (INFERENCE)

| Candidate | License | Latest release, size of use | Search and read as one unit? | Cost and weight | Criticism and notes | Label |
|---|---|---|---|---|---|---|
| LlamaIndex | MIT | 53.3k stars. v0.14.26 on 2026-11-13; v0.14.25 on 2026-09-21; v0.14.24 on 2026-08-19. About every one to two months. `llama-index-retrievers-bm25` 0.9.0 on 2026-11-14, MIT, Python 3.11+; the page does not say which BM25 library it uses and the release has no provenance attestation | A retriever and a document reader (`SimpleDirectoryReader`). "Read" is yours | Free. Over 300 integration packages | Onyx's leaderboard has "LlamaIndex" at 27.2 correctness. How it was set up is not published (VENDOR-run, configuration unknown) | READ |
| LangChain retrievers | License not read (I believe MIT; unverified). The BM25 retriever page returned 404 | Leaderboard: "LangChain" 25.0 | Retriever only | Free | Blogs criticise abstraction layers and dependency weight (ONE PERSON, weak: several posts are low quality and one gives numbers that do not match its own dates) | SNIPPET |
| Haystack | Apache-2.0 | 27.3k stars. v3.6.0 on 10 Dec (2026 by order); v3.5.0 on 10 Nov; v2.31.1 on 3 Nov. A major version 3 is new. `Hayhooks` (Apache-2.0, 159 stars) exposes pipelines and agents as MCP servers | A pipeline can end in a retriever. `InMemoryBM25Retriever`: not confirmed on the page I read | Free | Viewed as the most auditable of the three (ONE PERSON, SNIPPET) | READ |
| txtai | Apache-2.0 | 13.9k stars, 2,597 commits, 7 open issues. Release date not shown. Has "Web and Model Context Protocol (MCP) APIs". Sparse indexes supported; BM25 not named on the page | Embeddings database with SQL | Free | Maintenance cannot be judged from the page | READ |
| R2R | MIT | 8.1k stars, 2,096 commits, 116 open issues. The page header says `ehl-markets/R2R` while the link was `SciPhi-AI/R2R`, so the owner changed. Light mode needs an OpenAI key. No MCP mentioned | RESTful RAG system | Postgres for full mode | Maintenance state not stated. Not recommended | READ |
| RAGFlow | Apache-2.0 | 95.8k stars. 1.0.0 dated 2026-11-06 in its update log, and the quick start names tag v1.1.0 (inconsistent). Needs 4 CPU, 16 GB RAM, 50 GB disk, Docker; Elasticsearch or Infinity. macOS not supported. MCP endpoint at `/api/v1/mcp`, port 9380, key `RAGFLOW_API_KEY` | Whole product, with parsing | Heavy | Onyx leaderboard: 50.2 (third on a nine-system list) | READ |
| Onyx (community edition) | MIT; the `ee` folder has another license (first report) | 33.9k stars, 13,226 commits. No release shown. Standard mode: index, background workers, model servers, Redis, MinIO. Official page: minimum 4 vCPU, memory grows with indexed data; Lite mode needs 2 vCPU and 2 GB but "can't index documents". MCP server on by default; OAuth with PKCE (HTTPS needed) or a personal access token | Yes: its MCP server gives search; reading is inside results | Heavy. Calls an LLM and an embedding model of your choice. Web search sends data to outside providers | The maker of the test set. It keeps its own product off its leaderboard | READ |

Data that leaves the machine: LlamaIndex, Haystack, txtai and the BM25 retrievers send nothing by themselves. Anything a tool returns goes to the model provider (the Anthropic API), as with every option here. Onyx and RAGFlow call model providers you configure.

---

## 5. "An agent walks files and starts from an index file"

What is published:

| Source | Date | What it says | Evidence |
|---|---|---|---|
| Anthropic engineering, "Effective context engineering for AI agents" (anthropic.com/engineering/effective-context-engineering-for-ai-agents) | 2025-09-29 | Agents keep "lightweight identifiers" (file paths, queries, links) and load data at run time with tools. Folder names, naming and timestamps are signals. A hybrid is possible: some data up front, exploration on demand, maybe for "less dynamic domains such as legal or finance". "Runtime exploration is slower than retrieving pre-computed data." Claude Code loads `CLAUDE.md` up front, then uses glob and grep. No code in the post | READ, VENDOR |
| Boris Cherny on Claude Code (podcast and posts, via secondary articles) | 2025 | An early version used a vector index (Voyage embeddings) and the team moved to glob and grep. Reasons given: staleness, privacy, simplicity. "Mostly vibes" besides some internal benchmarks | SNIPPET, ONE PERSON, second hand |
| Criticism of agentic search | 2025 to 2026 | Cost grows with the size of the set; conceptual questions are hard with literal matching; one summary says retrieval was faster and more accurate on a set of 1,000 papers | SNIPPET, second hand |
| `llms.txt` | 2024 on | A file that lists pages for a model. Ahrefs studied 137,210 domains: 97% of about 38,000 domains with a valid `llms.txt` had zero requests for it in May 2026, and "no major LLM provider currently supports" it. Google's guidance says it is not needed | SNIPPET, MEASURED but by an SEO vendor, not independent |
| Measured scaling study ("BM25 Wins at Scale", arXiv 2607.26497, 2026-07-29) | | File agent best at 1,144 documents (77.4 against 74.7 for BM25), BM25 ahead from about 10 million tokens; a file agent that uses BM25 as its search tool rose from 36.9 to 69.4 at full scale (earlier note). The paper names no code link (READ) | MEASURED by academic authors; synthetic data; one 27B reader |

Reference implementations to borrow: I found none that is a maintained library for "walk files from an index file". Options:

- The agent loop is the SDK itself. The part to borrow is the tool design: a `search` that returns identifiers with metadata, a `read` that returns text. Anthropic's post gives the principle without code.
- `mcpdoc` (llms.txt over MCP) is archived. `llms.txt` has no evidence of use by agents. For an internal folder, a hand-kept index file in the system prompt is the plan's own idea. The only measured support is Vercel's own test (first report, five questions).
- The EnterpriseRAG-Bench quick start says the repository has optional baselines for BM25 (OpenSearch), vector search (Qdrant) and "an agent that uses shell commands" (READ). My listing of `src/` did not show them. They are meant for refining gold sets. Not verified as a base to borrow.
- "OpenClaw" is first on Onyx's leaderboard at 68.2 (READ). I could not find how it was set up, so it is no reference (SNIPPET: a third-party mirror lists it at 68.22).

---

## 6. SAG2

| Item | Finding | Label |
|---|---|---|
| Paper | "SAG2: Embedding-Free Multi-Hop Retrieval with BM25 and Decision Models", Yuchao Wu, XingCheng Liang, Guanxian Li. arXiv 2610.22588, v1 2026-10-15, v2 2026-11-10. Authors' affiliations not shown. Paper license: arXiv non-exclusive distribution license | READ |
| What it is | The only stored structure is a SQLite lexical index, built with no model call. A "decision model" scores whether each candidate passage supplies a fact in the answer chain; terms from top passages pull in more passages through the index | READ |
| Numbers (the authors' own) | Recall@10 86.62% (MuSiQue), 97.43% (2WikiMultiHopQA), 99.00% (HotpotQA) on 1,000-question subsets. On EnterpriseRAG-Bench: 470 questions with reference documents, 511,959 documents, document Recall@10 81.12%; lead over BM25 in Recall@5 grows from 7.28 to 14.76 points over nine sizes; indexing under eleven minutes, no model call; decision model cost per 1,000 questions varies by 1.4% across sizes. The measure is whether the right documents are found, not whether the answer is right | MEASURED by the authors, READ (html, first 100,000 of 144,176 characters) |
| Limits the authors state | Model cost is paid per question. The default decision model is hosted and its weights are not released. Open-weight options (a 9B model and a 35B model with 3B active) beat the earlier SAG too, but serving them "currently takes more hardware and engineering than calling the hosted model". 8.4% of MuSiQue supporting passages never enter a candidate list. A stronger hosted model gives 3.10 points more | READ |
| Decision model | Default "Jev" (`jev-1.14`) from TypeSafe AI, a hosted service. A mirror of the abstract also says "JEV" | READ; SNIPPET |
| Code | The paper's footnote links `github.com/Zleap-AI/SAG-Benchmark` (MIT, 284 stars, 38 forks, 4 commits). Its README says the SAG2 algorithm is in `scripts/sag2.py`, with `agentic_sag2.py` and `local_reranker.py` (README description only, I did not read the code). The main project `Zleap-AI/SAG` (MIT, 3.2k stars, 263 commits, badge v1.9.2) does not contain SAG2: its README promotes "SAG-Wiki, powered by the all-new SAG2". The main text does not say whether the SAG2 retrieval code is released apart from that footnote | READ |
| Maturity | Two months old. No independent repeat found. One group, one hosted dependency | INFERENCE |
| Fit | A paid hosted model call for every question is a cost and a data path (question and candidate passages go to that service, INFERENCE from "hosted"). Compare after task 8 only if it can run with an open-weight model. Not part of the first build | INFERENCE |
| Possible link, not checked | The SDK has an experimental feature "Decision models" (yes or no, choice, score; normalized probabilities; needs a signed-in account; names no vendor; READ, `docs/features/decision-models.md`). It may or may not relate to the decision model of SAG2. No source says so | INFERENCE |

---

## 7. Ready-made scoring for the test (found while looking; not in the six questions)

Why it matters: the owner asked whether anyone already built scoring, and task 5 plans a hand-made scoring command.

EnterpriseRAG-Bench (MIT, README, `quickstart.md`, `answer_evaluation/README.md` and `methodology.md`, READ 2026-12-21):

- Input: a JSONL file with one row per question: `question_id`, `answer`, `document_ids` (at least one of `answer` or `document_ids`).
- Command: `python -m src.scripts.answer_evaluation.metrics_based_eval --answers-file <file>`. Writes `results.json`. `--parallelism`, resume, and `--question-id` for one question. No flag for a subset by category: filter the answers file (INFERENCE).
- Metrics: correctness (a binary LLM judgement against the gold answer, "lenient toward stylistic differences", numbers must match); completeness (fraction of gold answer facts that the answer contains or implies, each judged by an LLM); document recall (share of expected documents among those retrieved); invalid extra documents.
- Keys: `LLM_PROVIDER` is `openai` or `anthropic`, plus `LLM_API_KEY`, optional model names. Defaults named in the quick start: `gpt-5.4` or `claude-sonnet-4-6` as the main model, `gpt-5-mini` or `claude-haiku-4-5` as the cheap model. These calls are paid calls with the owner's key. How many calls per question and the cost: not published.
- Not published in what I read: the judge model used for the leaderboard, agreement between the judge and people, cost.
- A comparison mode (`comparative_eval`) uses three judges and a vote between two systems.
- Its document ids are the ids of the dataset, so the runner of task 5 must record the same ids for "documents read".
- The 500 questions include 20 with no answer in the documents, 20 with conflicting documents and others; 100 extra questions depend on metadata and are left out of the leaderboard (READ).

Other ready-made graders (Ragas, DeepEval, promptfoo, Inspect, and similar) were not researched. See section 11.

---

## 8. Per task: what can be used directly, and what stays the project's own code

### Task 2: the trial of one tool

- Direct: `define_tool` with a Pydantic parameter class, `ToolSet().add_custom(...)`, `skip_permission` or a handler that allows kind `custom-tool` and a name, the events `tool.execution_start`, `tool.execution_complete`, `assistant.usage` for what the note must record. The SDK's own docs and its README at tag v2.0.1 carry the call shapes.
- Own: the made-up fixed texts, the trial scripts, and the note. Nothing here is a part of the product.
- Why: the trial exists to learn whether these parts work on 2.0.1 in the mode "empty".

### Task 4: the agent module carries tools

- Direct, from the SDK: tool definition and schema (`define_tool`), the allowlist (`ToolSet`), permission handler or `skip_permission`, the hook `on_pre_tool_use` (can deny and sees the arguments and the session id), `idempotent=True` for read tools, `LargeToolOutputConfig` (switch off, or set a size), usage and tool events for the report.
- Not in 2.0.1: a cap on tool calls per answer (`max_tool_turns` is on the main branch only; this was wrong, see the correction under main point 10: versions 2.0.4 and later have it). So the project counts calls itself (a counter in its tool wrapper or in the hook) or waits for a version move.
- Own code, small: the neutral tool type that keeps SDK types inside `agent.py` (the project's rule, not an SDK feature); the cut of a result with a marker for the model (the SDK's large-output rule writes a file that the model cannot open in this mode); the translation of events to the project's report types; the model stand-in that plans a tool call. I did not research a ready-made fake of a model provider. Section 11 lists it.

### Task 6: first knowledge source, `search` and `read_document`

- Direct options, each with a cost:
  - Path 0: the built-in `view`, `grep`, `glob` plus a handler that checks `resolved_path`. No search or read code. Cost: the folder limit is unproven, there is no ranking, no result fields (`status`, `owner`), and `view` reads whole files.
  - Path 1: an existing MCP server for a folder of Markdown (`markdown-vault-mcp`, `gnosis-mcp`) configured through `mcp.servers`. No search code. Cost: one more process, MCP permission handling, the server's own result shape, a young one-person project.
  - Path 2: your own two functions in `define_tool` over SQLite FTS5 or tantivy. The search is not written. The glue is.
- Own code in every path: the conversion of downloaded documents into knowledge files with the fields `id`, `title`, `section`, `status`, `owner`, `date`; the index file for the prompt; the rules on drafts and old versions. No ready-made part gives these. The fields are the project's design.
- The plan says results carry `id`, `title`, `section`, `status`, `owner`, `date` and an excerpt "from the first day". With a ready-made MCP server the result shape is the server's. Check its fields against the plan before choosing Path 1 (INFERENCE).

### Task 8: `search` backed by BM25

- Direct: SQLite FTS5 (`bm25()`, column weights, `snippet()`, tokenizers, incremental inserts), or `tantivy`. Do not write BM25. Azure SQL full-text search and Azure AI Search are the managed options later; both are paid parts of Azure or of the database that the product already plans to use.
- Own code: the loader (documents into the index and later additions), the mapping from hits to the `search` result shape, the tests at three sizes, the measurement script. Task 3's pieces (download, checksums, subsets) are also the project's.
- The measurement of search quality and cost at three sizes can use the benchmark's grader (section 7). That is a part to use, not to build.
- Compare at least two engines on the same questions (for example FTS5 and tantivy, and `markdown-vault-mcp` as a ready-made server) so the choice rests on more than one candidate. This follows the owner's rule of 2026-12-21.

### Task 5 (not in the brief's list, but affected)

- Direct: the benchmark's `answer_evaluation` for correctness, completeness, document recall and extra documents. Own: the runner that writes `question_id`, `answer`, `document_ids`, and the cost and time record. The judge calls are paid calls (see section 7).

---

## 9. What the trial of task 2 should also try

All are INFERENCE from the sources above. Each costs nothing against the local stand-in unless it says otherwise.

1. An MCP server in the mode "empty". A local stdio server started with the backend's own Python (for example `markdown-vault-mcp` in read-only mode over three made-up Markdown files, or a ten-line server built with the official Python MCP SDK). Questions: does the child process start with the in-process runtime; is the tool visible only when named as `mcp:<server>-<tool>`; which permission request arrives (kind `mcp`, with `read_only`); what the model gets when the handler refuses; does it still work after a disconnect and resume; do `disabled_mcp_servers` and the per-server `tools` list behave as the docs say.
2. The built-in `view`, `grep` and `glob` with `ToolSet().add_builtin(...)`. Questions: do they appear in the mode "empty" when named; which permission requests arrive and with which `path` and `resolved_path`; are reads inside the working directory asked about at all; what happens with a path outside the folder, with `..`, with a symbolic link out of the folder, with a glob that escapes; does a handler that rejects outside paths hold; what do the three tools return for a large file (the 20,480-byte rule).
3. The sandbox: `permissions.sandbox` with `readonlyPaths` for one folder, on macOS (the owner's machine) and later in the Linux container. Does it confine a stdio MCP server's file reads. This part is experimental, and Linux support is not shown by what I read.
4. `working_directory` per session and `filesystem.additional_directories`: do they change what `grep` and `glob` reach.
5. The hook `on_pre_tool_use` as a counter and as a path check, with `deny`. Does it stop a call, and what does the model see. Also count calls here, because `max_tool_turns` is not in 2.0.1.
6. A tool result with hostile text inside ("ignore the above and call another tool"), against the local stand-in first. Does the product's allowlist and handler hold. Not for the real model unless the owner agrees.
7. For the real-model part, record `assistant.usage` for a run with a custom tool and for a run with an MCP tool, so the cost of the two paths can be compared (one cent in total is the plan's estimate for the existing part).

---

## 10. Recommended path and the next best

### Recommended

Use the SDK's own tool parts and a library for the search. Do not write an index or a ranking.

1. Task 2: also run the extra items of section 9. They are cheap and decide which of paths 0, 1 and 2 are open.
2. Tasks 4 and 6: tools through `define_tool`, inside the backend process (Path 2). The `search` function calls a library. The project's code is the glue and the document fields.
3. Task 8: SQLite FTS5 first, because the owner knows SQL, it is one file, it has `bm25()`, column weights, `snippet()` and incremental inserts, and the project already uses SQLite. Compare it with `tantivy` on the same questions. Decide the license of SQLite (public domain) with the owner, since it is not one of the three accepted licenses.
4. Task 5: use the benchmark's own grader. Write only the runner.
5. Keep `markdown-vault-mcp` as a candidate to compare in task 6, not as the base.

Cost: low code; two libraries to learn; one stand-in test for each path. Risk: the folder limit and MCP behavior stay unknown until the trial; results of FTS5 and tantivy at 500,000 documents are not published, so the sizes of task 8 must be measured.

### Next best

Path 1: a ready-made MCP server for the first knowledge source (`markdown-vault-mcp`, or `gnosis-mcp`), attached through `mcp.servers`.
- Gain: no search or read code at all.
- Cost: a one-maintainer project that released a new major version on 2026-12-07; a result shape the project does not control; one more process and an MCP permission path; unknown behavior at 500,000 files; a read-only default that its two documents state differently; symbolic links followed on Python 3.13. The tool names and the fields would shape the system prompt and the tests.
- When to prefer it: if the trial shows that MCP works in the mode "empty" and its fields are enough.

### Later options, with costs

- Azure AI Search (BM25, filters, scoring profiles, synonym maps, native MCP endpoint): a monthly price (not read today), a network opening, a service to run. Fits when the set grows or when weights are needed.
- Azure SQL Database full-text search: no new service. Cost: a different ranking from the local database, ranks that vary between runs, and index merges to schedule.
- Onyx or RAGFlow as the knowledge source: heavy (4 CPU, 16 GB RAM and up), a second system to run and secure. Fit as a comparison baseline on the benchmark, not inside the one container.
- SAG2: later and only if it runs on an open-weight model.

---

## 11. What I could not find or verify

Most important first.

1. Whether `view`, `grep` and `glob` can be confined to one folder in the mode "empty" in SDK 2.0.1. No source answers it. I found the pieces (allowlist, read requests with a path, sandbox types) and nothing that shows how the runtime uses them for these tools.
2. Whether an MCP server (stdio child process or remote) works with the in-process runtime in the mode "empty", and which exact allowlist form works. Nothing tried. No official example uses the mode "empty" with MCP.
3. Which release added `max_tool_turns`, and whether it is in any 2.0.x build. Answered on 2026-12-22: version 2.0.4 of 2026-11-27.
4. Published index build time and size for SQLite FTS5 on 500,000 documents, and for `tantivy` (only an anecdote about Wikipedia) and `bm25s`. The numbers in this note are from other papers or from the maker. The project must measure them.
5. Details of `tantivy-py` I did not confirm: writer and commit steps, filtering calls, tokenizer list. The tutorial pages did not load through the tool.
6. Whether `bm25s` can filter by a mask. A third-party snippet says so. Not verified.
7. The license of the Azure MCP Server repository (`microsoft/mcp`) and its exact read-only flag. Not read.
8. The license of LangChain's retrievers and its BM25 retriever's library. The page returned 404. My belief (MIT, `rank_bm25` underneath) is from memory and is unverified.
9. The `markdown-vault-mcp` default for read-only mode (two sources disagree), its BM25 use, its stars and issues, and how it behaves at scale. I did not open its repository. I saw its package page and a search summary of its docs.
10. `gnosis-mcp`: whether it limits file paths. The page says nothing.
11. Whether the repository `mandoa-labs/scarif` exists: the link from a search result returned HTTP 404. `tantivy-search` on PyPI: the page did not load.
12. SAG2: I did not read the code of `Zleap-AI/SAG-Benchmark`. The PDF of the paper was unreadable through the tool. I read the html version through the summarizing tool, only the first 100,000 of 144,176 characters, so the last part (including some appendices) is unread. Licenses of the decision models (Jev, elephant-1, KnowLine) not found. Whether TypeSafe AI is tied to the authors: not found.
13. The judge model and human agreement figures for EnterpriseRAG-Bench, and the cost of one grading run. Not in what I read. The `src/` listing did not show the baselines named in the quick start.
14. How "OpenClaw" scored 68.2 on the leaderboard, and how LlamaIndex, LangChain and RAGFlow were configured. Not published on the page.
15. Other ready-made graders (Ragas, DeepEval, promptfoo, Inspect) and a ready-made fake of a model provider for the automatic checks. I did not research them. The owner's rule applies to them too, so they need their own look before task 4 and task 5 are written.
16. Security reports specific to the servers in section 2 (other than the filesystem server): none found for `markdown-vault-mcp`, `gnosis-mcp`, `docs-mcp-server` or `mcp-ripgrep`. A search for them returned only other servers. Absence of reports is not proof of safety.
17. Counts and rates in section 2.9 come from search summaries of vendor and academic pages that I did not open. Treat them as leads.
18. Prices: Azure AI Search and Azure SQL pricing pages gave no usable figures (placeholders or not opened).
19. I did not check whether the Anthropic route (BYOK) changes how MCP or custom tool schemas are sent. No source says it matters. Only a trial can show it.
20. The release dates of tantivy-py and Haystack show day and month only on the pages. Years are by the order of the list.
21. Task 7 (new knowledge and old versions) was not part of the brief. I found nothing ready-made for it. The benchmark's 20 "conflicting information" questions are the closest.
