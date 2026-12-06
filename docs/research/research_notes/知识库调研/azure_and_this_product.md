# Azure, and this product (Researcher 3)

Access date for all sources: 2026-12-06. Written for the knowledge-source research round. Kind of evidence is named for each claim.

## Method note

- Tool: a page reader that sums a page up with a small model, so quotes may not be exact. Quotes are kept short.
- About 40 pages opened (READ): the Copilot SDK docs and Python source on `raw.githubusercontent.com`, Microsoft Learn pages for Azure SQL, Azure AI Search ("Foundry IQ"), Foundry models, Container Apps and the Azure Architecture Center, one Microsoft devblog, the Anthropic embeddings page, and the Azure Retail Prices API (8 calls, region `eastus`, USD, read on 2026-12-06).
- 5 searches. Two gave only SNIPPET-level facts and are marked.
- Some pages were too long for the reader (`client.py` is 365,000 characters; only the first 100,000 were read). Where a fact needed the rest, it is marked "not verified".
- IMPORTANT: the SDK docs I read are the `main` branch, which is newer than the product's pinned version 2.0.1. The latest stable release is v2.0.8 (release page, December 2026; the page shows no year). Some features below may not exist in 2.0.1. I could not read the 2.0.1 docs. Every SDK claim needs a try-out on 2.0.1.
- No page was opened for pgvector or the Azure Files / Blob price pages beyond the Retail Prices API.
- Prices: Retail Prices API figures are list prices in `eastus`. The tool summed up the JSON, so a row may be missed. Monthly numbers use 730 hours. Marked "computed" where I did the arithmetic.

## Takeaways

1. Three ways give this product knowledge without changing the SDK version: a Python tool the application defines (best fit), a skill folder, or an MCP server. Tools and skills are documented; none was run. (READ, vendor docs)
2. In `mode="empty"` the tool list is a must, and the SDK rejects a session with no `available_tools`. The only built-in tools in the SDK's "isolated" set are 10 session-only ones. File-reading tools are not in that set. Limiting a built-in file tool to one folder has no documented switch; the docs show custom code in a hook. So "files with an index" is safest as two or three small custom tools that the application writes. (READ for the facts, INFERENCE for the advice)
3. The product's permission handler refuses everything. A custom tool will probably ask for permission and be refused. The change is small but real. (INFERENCE from `agent.py` and the docs)
4. Azure Container Apps cannot mount Blob Storage. It can mount an Azure Files share, and a share can be set read-only. Files written to the share appear in running containers; no restart is documented as needed. (READ, vendor)
5. Azure SQL Database: the `vector` type, `VECTOR_DISTANCE`, the DiskANN vector index and `VECTOR_SEARCH` are all generally available in Azure SQL Database (page date 2026-10-19; GA blog 2026-09-29). Full-text search is also available. The same database can hold a first knowledge source. (READ, vendor)
6. Free offer of Azure SQL Database: no page excludes vector features, but it has only 100,000 vCore-seconds a month and 32 GB. By default it pauses at the limit "until next month". If the same database holds users and conversations, running out of free seconds takes the whole product down. (READ for the facts, INFERENCE for the consequence)
7. Azure AI Search is now "Foundry IQ (Azure AI Search)". Agentic retrieval has a GA REST version (`2026-10-01`). Basic costs 0.101 USD per hour, about 74 USD a month (computed). Free tier: 50 MB, 3 indexes, no managed identity, no private endpoint, may be deleted after inactivity. (READ, vendor, Retail API)
8. Anthropic offers no embedding model: confirmed on Anthropic's own page; it points to Voyage AI. On Azure the cheap choice is `text-embedding-3-small` at 0.02 USD per million tokens. For a few hundred documents the embedding bill is cents. The real cost is the approvals: a Foundry resource, a model deployment, quota. (READ, vendor, Retail API)
9. Microsoft's own chat reference design uses Azure AI Search as the grounding store, and lists Azure SQL and Cosmos DB only as alternatives. It warns that AI Search is among the most expensive parts. (READ, vendor)
10. I found almost no failure reports from users (forums, issue trackers) for any Azure option. What I found is vendor-side limits (see each section).

## 1. (main) How the agent layer can be given knowledge

**Takeaway:** a custom Python tool is the most direct fit and needs the fewest new parts. A skill folder is a good fit for an index file. MCP adds a process or a remote service that the product does not need yet. The SDK has no built-in knowledge or retrieval feature that I could find. All of this is on the `main` docs, not on 2.0.1.

### How the product uses the SDK today (READ, `backend/app/agent.py`, 2026-12-06)

- `CopilotClient(mode="empty", runtime=RuntimeConnection.for_inprocess(base_directory=...), github={"use_logged_in_user": False})`.
- Every create and resume passes: `system_message` in `replace` mode, `permissions={"on_request": refuse-all}`, `inference` with one named provider, `tools={"available_tools": []}`, `github={"capi": {"enabled": False}}`, `events={"streaming": True}`.
- Each message: resume the session from disk, send, read events, disconnect. The provider key is given again on each resume.

### What `mode="empty"` means (READ, SDK source `_mode.py`, main branch)

- The client docstring: "coding-agent" for CLI-like defaults, or "empty" to opt into features explicitly.
- Empty mode requires `available_tools` on each session. Error text: "CopilotClient is in mode='empty' but create_session was called without available_tools."
- Empty mode requires explicit storage (a base directory, a session file system, or a TCP runtime).
- Defaults in empty mode: skills off, memory off, cross-session store off, telemetry off, embedding retrieval off, file hooks off, host git operations off, on-demand instruction discovery off, plugins cleared, custom agents local only. (Vendor source code, read via the page reader.)
- `available_tools` and `excluded_tools` take a `ToolSet` or a list of strings. A `ToolSet` builds source-qualified entries: `builtin:<name>`, `mcp:<name>`, `custom:<name>`. A bare `"*"` is rejected; `custom:*` is allowed.
- The set `BUILTIN_TOOLS_ISOLATED` has 10 tools: `ask_user`, `task_complete`, `exit_plan_mode`, `task`, `read_agent`, `write_agent`, `list_agents`, `send_inbox`, `context_board`, `skill`. Its comment says they work only inside one session: no host file access, no network. (READ, vendor source; the Java SDK page shows the same list.) The tool named `skill` is in this set.
- "Embedding retrieval" is listed as a default-off feature of the runtime. What it does is not documented anywhere I read. (Not found: see the last section.)

### 1a. Tools the application defines in Python (READ, vendor docs)

- Decorator `@define_tool(description=...)` with a Pydantic model for the parameters (the JSON schema is made from it). Low-level `Tool(name, description, parameters, handler)` also exists. (SDK Python README and getting-started, main branch.)
- Passed as `tools={"definitions": [my_tool]}`. The getting-started example returns a plain `dict`. Whether a handler may return a string or a `ToolResult` in Python is not stated.
- `skip_permission=True` on a tool skips the permission prompt. (Python README.)
- `session.set_tools(...)` replaces the custom tools of a live session (experimental). (READ, `changing-tools.md`.)
- A custom tool with the name of a built-in tool raises an error unless `overrides_built_in_tool=True`. (SNIPPET from a search summary of the SDK instructions page, plus README.)
- How it would work here (INFERENCE): a tool `search_knowledge(query)` that runs a query against Azure SQL, Azure AI Search or a folder; the handler returns text with a document name. The application sets `available_tools` to include `custom:search_knowledge` (exact string form not verified), and the permission handler must allow it, or the tool must carry `skip_permission=True`. Today the handler refuses every request, so this must change. The permission request kinds are not documented on the pages I read (the hooks page says so), so the exact kind name for a custom tool is not known.
- Because tools run in the product's own process, the user's identity can be passed in (for example the session's user) so that the tool filters documents by team. This is INFERENCE; it is the main advantage over an MCP server for the "later" size.

### 1b. Model Context Protocol servers (READ, `docs/features/mcp.md`, main branch)

- Two kinds: local (stdio, a child process: `command`, `args`, `env`) and remote (`type: "http"` or `"sse"`: `url`, `headers`, optional OAuth fields).
- A `tools` list filters the tools of one server. `[]` disables all. `deferTools` can hide tools behind tool search.
- MCP tool names show as `<server-key>-<tool-name>`; to allow them in empty mode: `ToolSet().add_mcp("<server>-<tool>")` or `mcp:...` (Python README).
- Limits stated: stdio frames over 1 MiB make prompt requests fail; diagnostics keep 1,024 records and 4 MiB; startup is lazy; servers can still be "pending" when the first message is sent. The docs call the feature "evolving" and the list APIs "experimental".
- The page does not say how a permission check applies to MCP calls.
- On Azure: a knowledge base of Azure AI Search can be queried "using the retrieve action or MCP endpoint" (READ, link title on the agentic retrieval overview, 2026-11-24). I did not open that page, so its auth method and GA status are not verified. The SDK page says BYOK supports keys only, not Entra ID or managed identities; that is about the model provider, not MCP. A remote MCP server takes `headers`, so a key could go there. INFERENCE.
- Cost for this product: a stdio server is a second process inside the single container; a remote server is a second service to run and secure.

### 1c. Skills, custom instructions and the system message (READ, `skills.md`, Python README, main branch)

- A skill is a folder with `SKILL.md` (YAML front matter, then the body). The body is injected into the session context when the skill loads. The runtime scans the given directories recursively. Folders that already contain a `SKILL.md` are not scanned deeper; their other files are that skill's resources.
- In empty mode skills are off. Turn on with `skills={"enabled": True, "directories": [...]}`; your own skills work. Built-in skills stay off unless named. (Python README, skills.md.)
- Edits are "not picked up automatically"; the `skills.reload` call is needed. The product resumes the session for each message, which may re-scan; not verified.
- "Provider skills" (experimental): implement `SkillProvider` with `list_skills()` and `read_skill(name)`; this lets skills come from storage you own (a database or Blob). Limits: 1,024 skills per catalog, 1 MiB of metadata, each skill body 1 MiB, each description 1,024 characters, a provider call must end in 30 seconds; supporting files are read with ordinary file tools. The provider is not stored, so it must be given again on resume. (READ.)
- Meaning for "files with an index": a skill folder is close to it. The index file is a `SKILL.md` or a document the tool returns. But the model needs a way to open the other files: a file tool or a custom tool. The docs say supporting files of provider skills are read with "ordinary file tools", which empty mode may not give. INFERENCE.
- System message modes: `append`, `customize` (sections: replace, remove, append, prepend, preserve, or a transform callback), `replace`. Replace "removes all SDK guardrails including security restrictions". (READ, Python README.) The product already uses `replace`. The simplest knowledge source of all is to put an index file or short rules into this prompt text. INFERENCE.
- Custom instruction files (for example `AGENTS.md`-style files) are controlled by `SessionInstructionOptions` (`skip_custom_instructions`, `on_demand_discovery`). Both are off or restricted in empty mode. What they read from is not verified. (READ for names, "not verified" for behavior.)

### 1d. Built-in file tools: can an application allow only read tools, limited to one folder?

- Not documented as a switch. What the docs give:
  - `available_tools` can name built-in tools by `builtin:<name>`. Names of the read tools: not found on an official page. A third-party list names `view`, `grep`, `glob` and `read_file`; the sources disagree. (SNIPPET, search result summary, not official.)
  - A pre-tool-use hook can deny a call. The docs example checks `toolArgs.path` with a prefix test, and the page itself says path normalization is left to the code. So a folder limit is custom code. (READ, `hooks.md`.)
  - Each session has `working_directory` (session level), default is the process directory. The client-level `working_directory` is "unsupported" with the in-process runtime; "set working directories on individual sessions". (READ, `client.py` first 100,000 characters.) Whether a working directory limits the file tools to it is not stated.
- Conclusion (INFERENCE): do not rely on built-in tools for a one-folder limit. Write `list_knowledge_files`, `search_knowledge_files`, `read_knowledge_file` as custom tools; each checks that the resolved path stays under the knowledge folder. This is a few dozen lines of Python and can be tested.

### 1e. Built-in knowledge or retrieval features

- None found in `docs/features/` (24 pages listed on 2026-12-06): agent loop, hooks, custom agents, tools, fleet, MCP, skills, plugins, customization locations, session limits, citations, image input, provenance, streaming, usage, client info, task analytics, steering, shell prompts, context clearing, persistence, auto-mode recovery, remote and cloud sessions.
- Cloud sessions and the GitHub "search_code" replacement (`lexical_code_search`, v2.0.8) need GitHub; they do not apply here. (READ, release page.)
- Citations: "link assistant responses to their supporting sources". The provider makes the citations; the SDK passes them on in the final `assistant.message` event. Tool results can carry an experimental `citableSources` array (id, content, title, url or path), and those sources then count as provider `client`. Experimental; "coverage depends on the model provider". Whether the Anthropic BYOK route gives citations is not stated. (READ, `citations.md`.)

### 1f. Limits

- Size of a tool result: no limit stated in the Python docs. A "large output" option exists in `SessionToolOptions` (name `large_output`). In the Java SDK it is documented as: results above a byte threshold go to a file, and the model sees a shortened preview. The default threshold was not found. (SNIPPET from a search summary of the Java API page, plus a READ of the option name.) Risk (INFERENCE): in empty mode with no file tool, the model could not open that file, so keep each result small.
- Permission requests: `permissions.on_request` is optional; if it is not set, requests stay pending as events. Decisions: approve once, reject with feedback, user not available (the default). (READ.)
- BYOK with no GitHub sign-in: documented. `github.capi.enabled: false` turns off Copilot inference. The model parameter is required. Anthropic models always use the Messages API. BYOK usage is not counted against Copilot quotas. (READ, `byok.md`.) The BYOK page does not say whether custom tools, MCP or citations work on the Anthropic route. The product's tests use a stand-in server, so the real path is untested. Not verified.
- Session storage: `events.jsonl` in each session folder; no built-in locking; "concurrent access to the same session is undefined"; the guide names an Azure Files share as the way to persist. (READ, `session-persistence.md`.)

### 1g. Version 2.0.1 against newer versions

- Pinned: 2.0.1. Latest stable on the release page: v2.0.8; pre-releases 2.0.9-preview.0 and .1. (READ, `github.com/microsoft/copilot-sdk/releases`.)
- Changes listed on that page that touch these points: v2.0.8 adds `allowRequestRewrites` for BYOK providers (stops the runtime from compacting or changing requests) and experimental `session.sendMessages` on BYOK routes; v2.0.8 changes MCP `listTools` fields; v2.0.9-preview.0 keeps launch MCP servers on reload; v2.0.9-preview.1 adds `permissions.checkSamplingApproval` for MCP sampling; v2.0.7 removed the built-in task agent. v2.0.9-preview.0 lists a breaking change for Python: "positional constructors for decision options". A pre-release is not for a pinned product.
- The repository `CHANGELOG.md` has nothing for 2.0.2 to 2.0.8 (it stops at 1.0.x). So there is no complete list of what changed since 2.0.1. Not found.
- `agent.py` already imports `SessionToolOptions`, `SessionPermissionOptions`, `SystemMessageReplaceConfig` and `PermissionDecisionReject`; these exist in 2.0.1. Other names (`ToolSet`, `skills=`, `citations`) are not known to exist in 2.0.1. Try them.

## 2. (main) Files with an index, on Azure Container Apps

**Takeaway:** the best fit is a separate, read-only Azure Files share next to the session share. A change of a document is then visible to the running container with no new revision. Blob Storage cannot be mounted. The image and a Git checkout both need a new revision or a restart for each change.

| Where | How a change reaches the running container | What it needs | Evidence |
|---|---|---|---|
| Inside the image | Build a new image, create a new revision. Documents change only with a release. | Container registry (already needed), a build step that copies the folder. | INFERENCE |
| Azure Files share (SMB), mounted read-only | The share is "available via the mount location"; "files written by any other container or method" are visible. No restart is documented as needed. SMB caching delay: not verified. | A storage account with a classic file share; a storage definition in the Container Apps environment with `accessMode ReadOnly`; a volume and a volume mount in the app. Sub path lets one share hold many folders. Key auth works; managed-identity auth for SMB is labelled preview on the page; its role is "Storage File Data SMB MI Admin" on the storage account and `SMBOAuth` must be enabled. | READ, vendor, page `ms.date` 2026-10-13 |
| Azure Blob Storage | Cannot be mounted: "Azure Container Apps doesn't support mounting file shares from Azure NetApp Files or Azure Blob Storage." The application would download files itself (for example at start, or on a timer, checking the blob's change marker) into ephemeral storage. | Storage account and container; a role such as Storage Blob Data Reader for the app's identity (INFERENCE); code to sync. | READ for the mount limit; INFERENCE for the rest |
| Git checkout at start | Changes arrive only when a replica starts (or when code pulls again). | Outbound access to the Git host; a read token or deploy key in a secret; ephemeral storage 1 to 8 GiB by CPU size (READ); something to restart the app after a merge. | READ for ephemeral sizes; INFERENCE for the rest |

Other facts (READ, same page):
- Only classic file shares work; the newer `Microsoft.FileShares` resource type does not.
- NFS needs a custom virtual network and does not support encryption in transit; ports 445 and 2049 must be open in the subnet security group.
- Several containers or apps can mount the same share, also in other revisions.
- The product's session files are already planned on an Azure Files share. Two risks of sharing one share (INFERENCE): a wrong permission could let the agent's tools reach session files of other users; so mount knowledge on its own share and read-only, and keep the session share out of the tools' reach.

Also, for the later size: a knowledge folder per team can be a sub path or its own share (INFERENCE). Rules about which team may see which file then live in the application's tool, not in the share.

## 3. (main) Search by meaning on Azure

### 3a. Azure SQL Database (main)

**Takeaway:** yes, the same database can hold a first knowledge source. Vector type, distance functions, DiskANN index and full-text search are available in Azure SQL Database. The first source (some hundreds of documents, perhaps a few thousand chunks) needs no vector index at all: exact search is advised below 50,000 vectors.

Status and limits (READ, vendor, pages dated 2026-10-19 unless noted):

| Feature | Status in Azure SQL Database today | Limits and notes |
|---|---|---|
| `vector` data type | Generally available ("generally available in SQL Server 2025, Azure SQL Database, Azure SQL Managed Instance, and SQL database in Fabric") | `float32` up to 1,998 dimensions; `float16` up to 3,996, and `float16` is "generally available in Azure SQL Database... No preview configuration is required". A vector column cannot be a key, and has no default or check constraint. Not usable in memory-optimized tables, Always Encrypted, or alias types. Drivers without native support see the vector as JSON text. |
| `VECTOR_DISTANCE` (exact search) | Generally available | "Recommended when you don't have many vectors to search on (less than 50,000 vectors as a general recommendation)"; filters can reduce the set to that size. |
| `CREATE VECTOR INDEX` (DiskANN) and `VECTOR_SEARCH` | Generally available in Azure SQL Database (page: "generally available (GA) in Azure SQL Database..."; GA blog dated 2026-09-29). Preview only in SQL Server 2025 and one Managed Instance policy. | The table needs at least 100 rows with non-null vectors before the index can be created (error 42266). No partitioning; cannot `TRUNCATE`; cannot deploy with DacPac (BACPAC works); metrics `cosine`, `dot`, `euclidean`. Newest index version allows insert, update, delete and filtering during the search. Older index versions made the table read-only; they are being retired, so a drop and recreate may be needed. Dropping the index disables approximate search at once. A mass replace of embeddings needs a rebuild. |
| `AI_GENERATE_EMBEDDINGS` and `CREATE EXTERNAL MODEL` | Appears under the same date; the page for Azure SQL Database has no preview label. The page says it is "available in Azure SQL Managed Instance with the Always-up-to-date policy". Not a GA statement I could confirm for Azure SQL Database by name, so treat as unverified. | Calls a REST endpoint (Azure OpenAI, OpenAI or Ollama); the database needs a master key and a database-scoped credential; with a key the key sits in the database. The managed-identity variant is stated for "SQL Server Azure Arc and Azure VM deployments" and its status for Azure SQL Database is not clear. Not needed: the application can call the embedding endpoint itself. |
| `AI_GENERATE_CHUNKS` | Appears on the same page (fixed-size chunks). Status not verified. | A product could cut text in Python instead. |
| Full-text search (`CONTAINS`, `FREETEXT`) | Listed as "SQL Server and Azure SQL Database"; no preview label. | One full-text index per table; needs a unique non-null key column; more than 50 languages; a type column is needed for binary columns (PDF, Word). Whether the PDF filter exists in Azure SQL Database: not verified. For chunked plain text this does not matter. |
| Hybrid (full-text plus vector in one query) | Not described on the pages I read. The Azure SQL pages show filters inside `VECTOR_SEARCH`, not rank fusion. | INFERENCE: it can be done with two queries and a merge step in Python or SQL. Not tested. |

Free offer (READ, `free-tier`, `ms.date` 2026-10-30, updated 2026-11-18):
- Per database per month: 100,000 vCore-seconds, 32 GB of data, 32 GB of backup storage; up to 10 free General Purpose databases per subscription. Must be a new database; an existing one cannot be converted. No SLA.
- It pauses automatically after 15 minutes of idle time (fixed). At the monthly limit you choose: pause until next month (the database is "inaccessible until the allowance resets") or pay overages at serverless rates (cannot be switched back).
- The page names the vector prototype as a use case but says "These are learning resources, not a validated free tier AI sample". No exclusion of the vector type, vector index or full-text search is stated anywhere on it. The FAQ page was not opened. So: no restriction found, not proven.
- 100,000 vCore-seconds is about 27.8 vCore-hours (computed). Vector work, index builds and a chatty tool on the same database spend it. If the owner picked the free offer for the two tables (not known), a knowledge source in the same database makes outage at the monthly limit more likely. INFERENCE.

Paid reference (Retail Prices API, `eastus`, 2026-12-06): General Purpose serverless, Gen5, 0.521758 USD per vCore-hour (READ). Storage meter for the database not found in my queries.

How Python would query it:
- Driver choice: `mssql-python` (Microsoft's driver; the vector page shows `cursor.execute("INSERT ... VALUES(100, ?)", json.dumps([1,2,3]))` and reading back with `json.loads`). (READ.) Native vector transport needs ODBC Driver 18.7.1 or later for `float16`, or `Microsoft.Data.SqlClient` 6.1 in .NET; for others the vector arrives as text. The earlier notes record that the async API of `mssql-python` is preview; I did not recheck.
- Query shape (READ, the page's own examples, adapted): `SELECT TOP (5) ... VECTOR_DISTANCE('cosine', @qv, embedding) AS distance ... ORDER BY distance` for exact search. For the index: `SELECT TOP (N) WITH APPROXIMATE ... FROM VECTOR_SEARCH(TABLE = ..., COLUMN = ..., SIMILAR_TO = @qv, METRIC = 'cosine')`.
- Dimension trap (READ plus computed): `text-embedding-3-large` returns 3,072 dimensions by default, above the 1,998 limit of `float32`. Use `text-embedding-3-small` (1,536 dimensions), ask the model for fewer dimensions (the `AI_GENERATE_EMBEDDINGS` page shows a `dimensions` parameter), or use `float16`.
- Access rules by team (INFERENCE): a `team_id` column and a `WHERE` before the vector search. The newest index version applies filters during the search ("iterative filtering", READ), so a team filter does not starve the result. This is a real advantage for the "later" size.

### 3b. Azure AI Search (now "Foundry IQ (Azure AI Search)")

**Takeaway:** the name changed. It is the most complete option and the only one with ready-made file ingestion, ranking and per-document access control. It adds a service, a fixed monthly price (Basic about 74 USD) and more approvals.

Name (READ, `ms.date` 2026-11-24): every page is titled "Foundry IQ (Azure AI Search)". The page says Foundry IQ "provides direct indexing and query APIs alongside higher-level knowledge source and knowledge base APIs for managed retrieval". The Retail Prices API still lists the service as "Azure Cognitive Search / Azure AI Search". So: one service, a new umbrella name, the older API names stay.

Pricing models (READ, `search-sku-tier`, 2026-11-24):
- Dedicated: fixed hourly price by tier and search units (replicas times partitions): Free, Basic, S1 to S3, S3 HD, L1, L2.
- Serverless: pay for Compute Units and indexed storage. Billing began on 2026-09-13. "Doesn't support migration to or from other pricing tiers." Serverless has no private indexer execution and no outbound shared private links; inbound private endpoints and IP firewall rules are supported. Per-index limits: 10 GB index, 3 GB vector index, 50 queries a second read throttle per index, 5 indexing requests a second per index; indexer runs at most 2 hours, with 48 hours a day shared (READ, `search-limits-quotas-capacity`, 2026-11-24).
- Prices (Retail API, `eastus`, READ): Free 0; Basic 0.101 per hour; S1 0.336; S2 1.344; S3 2.688; L1 3.839; L2 7.677; serverless compute 0.24 per Compute-Unit hour; serverless storage 0.20 per GB-month; semantic ranker 1.00 per 1,000 queries (overage meter 2.00); agentic retrieval reasoning tokens 0.000022 per 1,000 (the "Free" variants cost 0). Basic per month: 0.101 times 730 = 73.73 USD (computed). How many Compute Units a small workload uses: not found (the "serverless cost optimization" page was not opened).

Free tier (READ): one per subscription; storage limited to 50 MB; 3 indexes; shared hardware; "might be deleted after extended periods of inactivity"; no managed identity for outbound access, no IP firewall, no private endpoint, no customer-managed keys, no availability zones; indexer runs of 1 to 3 minutes (3 to 10 with a skillset); 16 MB source file limit; 20 free enrichment transactions a day. So it is a learning tier. For a team that must use managed identity and a private network it does not work.

Basic limits (READ): 15 GB per partition on new services; 5 GB vector index per partition; up to 15 indexes; 3 partitions and 3 replicas on services created after 2024-04-03; 16 MB source file size; 512,000 characters extracted per file; up to 5 knowledge sources per knowledge base. Private endpoints: yes for indexers without a skillset; with a skillset that has no embedding skill: not on Basic.

Agentic retrieval (READ, 2026-11-24):
- A pipeline where a language model splits a hard question into sub-queries, runs them in parallel with semantic reranking, and merges the result with references. It needs a "knowledge base" and at least one "knowledge source".
- GA part: REST `2026-10-01` (minimal, low, medium effort; model-backed planning and answer synthesis; citations; SSE). Preview: `2026-11-01-preview` adds "Microsoft Retriever 1", named tools, asynchronous file ingestion; `auto` effort is preview only. (Vendor claim.)
- It "adds latency compared to a single-query pipeline". `minimal` effort needs no chat model. Billing: search tokens (free monthly allowance, then pay as you go), plus Azure OpenAI tokens for planning and answer synthesis. For the planning cost of a model such as `gpt-4o-mini`, the page's own example is 2,000 input tokens and 350 output tokens per question.
- Region availability is limited ("select regions"); list not read.

Integrated vectorization (READ in passing): the blob indexer page says a skillset can include "integrated vectorization, which adds data chunking and embedding". The page on it was not opened, so its GA status and its price are not verified.

Blob indexer (READ, 2026-11-26): reads one container; formats include PDF, DOCX, XLSX, PPTX, HTML, Markdown, CSV, JSON, plain text, EML, ZIP; finds new and changed blobs by the last-modified time; can detect deletions by soft delete or by a metadata flag; minimum schedule 5 minutes; with Microsoft Entra, the service's managed identity needs Storage Blob Data Reader; a connection string with the account key works too. "By default, both search and storage accept requests from public IP addresses." Document-level security: container RBAC scopes ingestion and query filtering are GA in `2026-10-01`; ADLS ACLs are not included. The page warns that the document key is not an access boundary and that anyone who can write to the index or to blob metadata can choose a target record. (Vendor.)

Roles (READ, `search-security-rbac`, updated 2026-12-05): Search Index Data Reader (query indexes and retrieve from knowledge bases), Search Index Data Contributor (load documents and query), Search Service Contributor (manage objects; can read admin keys; needs a data role in addition to manage some skillsets). Key-based authentication is the default; roles are optional but recommended. A backend that only queries needs Search Index Data Reader; a person or job that loads needs Search Index Data Contributor. A role for the search service to call the embedding model (for example Cognitive Services OpenAI User): not found in the page text I searched; INFERENCE only.

Private network: inbound private endpoints are not on Free; outbound shared private links are not on Free, S3 HD or Serverless; Basic with a skillset has limits (see above). Each private endpoint adds a price and DNS work (from the earlier Azure notes).

Problems and criticism found: not user reports. The Azure Architecture Center chat design (2026-08-18) says its most expensive parts are "Cosmos DB, AI Search, and DDoS Protection", and advises Standard tier or higher and at least three replicas for zone spread (one replica if the chat has no file upload). The sample `azure-search-openai-demo` (MIT, 7.8k stars, 482 open issues on the page; content of issues not read) says deploying "will incur immediate costs, primarily from the AI Search resource", and defaults to Basic, one replica. (READ, vendor and repository pages.)

### 3c. Azure Database for PostgreSQL with pgvector (short)

- The repository's earlier notes (page date 2026-07-13, read by the earlier researcher; not reopened): extension named `vector`, added to the `azure.extensions` allow list, then `CREATE EXTENSION vector;` in each database; distance operators `<->`, `<#>`, `<=>`. Index types and limits were not on the page they read. (Secondhand READ, vendor.)
- It is relevant only if the two tables had been put in PostgreSQL. The owner chose Azure SQL Database on 2026-12-06, so this is a comparison only. Not researched further.

### 3d. Azure Cosmos DB with vector search (short)

- READ, `ms.date` not shown, `updated_at` 2026-11-17. Vector indexing "enabled by default"; the page uses "now offers" and gives no GA or preview label; the page has no label that says preview for the three index types. (I could not find a plain GA statement.)
- Index types: `flat` (exact, at most 505 dimensions), `quantizedFlat` and `diskANN` (at most 4,096). The two compressed and ANN types need at least 1,000 vectors, else a full scan. `quantizedFlat` is advised up to 50,000 vectors. Not supported on accounts with shared throughput; once enabled on a container it cannot be disabled; the settings cannot be changed in place.
- The Cosmos DB route would add a new database kind to the product. Free tier support of Cosmos DB for vectors: not found.

## 4. (main) Embeddings

**Takeaway:** the lead is true. Anthropic's page says: "Anthropic does not offer its own embedding model", and points to Voyage AI. On Azure, search by meaning adds three requests beyond the store: a Foundry (Azure OpenAI) resource, a model deployment, and quota; plus a role for the app. The price is small.

- Anthropic (READ, `platform.claude.com/docs/en/build-with-claude/embeddings`, page date not shown): no embedding model; recommends Voyage AI (now by MongoDB), keys made in MongoDB Atlas; `voyage-4`, `voyage-4-lite`, `voyage-4-large`; `voyage-4-nano` is open-weight under Apache 2.0 for self-running. Using Voyage means an outside vendor, an outside key and outside network access, which an organization may refuse. (Vendor claim.)
- Azure models (READ, `models-sold-directly-by-azure`, `ms.date` 2026-09-21, updated 2026-11-24): `text-embedding-3-large` (3,072 dimensions), `text-embedding-3-small` (1,536), `text-embedding-ada-002` (1,536); each input up to 8,192 tokens; up to 2,048 inputs per call. "You can't upgrade between embedding models": changing the model means embedding everything again. Cohere `embed-v-4-0` and two Cohere Embed V5 models (marked preview) are also listed.
- Price (Retail API, `eastus`, 2026-12-06, READ), per 1,000 tokens, so times 1,000 for a million: `text-embedding-3-small` global 0.00002 (0.02 USD per million); regional 0.000022; `text-embedding-3-large` global 0.00013 (0.13 USD per million); regional 0.000143; `ada` 0.0001 (0.10 USD per million).
- Quota (READ, `quotas-limits`, `ms.date` 2026-08-20): quota is by subscription tier. Tier 1 table for embeddings, Global Standard: 1,000,000 tokens per minute and 1,000 requests per 10 seconds; Tier 2: 2,000,000; Tier 3: 4,000,000. How the tier of a given subscription is set and how to get a raise: the page has a "how do I check my tier" section that I did not read in full. Quota is probably not a limit for a first source.
- What to request (READ for the resource and project; INFERENCE for the role): a Microsoft Foundry resource (`Microsoft.CognitiveServices/accounts`, kind not read) and project in an allowed region; the person who creates it needs a role "that allows you to complete role assignments, such as Owner" (page `create-resource-template`, 2026-11-17). Then a deployment of one embedding model (type Global Standard or Data Zone Standard; capacity set in tokens per minute). Then a role for the backend's identity to call it; the usual role name is "Cognitive Services OpenAI User" (INFERENCE, not on a page I read). Quota can differ by region, and the deployment type decides where data is processed: a data-location policy of the organization may rule out Global Standard. INFERENCE.
- Cost size (computed, INFERENCE for the document size): 300 documents of 3,000 tokens each is 0.9 million tokens: 0.02 USD with `text-embedding-3-small`, 0.12 USD with `-large`. A question costs a few tokens. Even doing it ten times a month, it is under 1 USD.
- What search by meaning adds to the list of requests: the Foundry resource and project; the model deployment and its quota; a role; outbound network access from the container to the Foundry endpoint; and, for a private organization, a private endpoint and DNS for it. Files with an index (without any search by meaning) adds none of these.

## 5. Turning documents into text on Azure

**Takeaway:** for Markdown and text, no conversion is needed. For PDF and Office files, the Azure AI Search blob indexer reads them without extra services, while Document Intelligence is for scans, tables and layout. A first source of mostly Markdown does not need it.

- Azure AI Search blob indexer: extracts text from PDF, Office, HTML, Markdown and more (READ list above). Limits per file: 16 MB and 512,000 characters on Basic; 128 MB and 4 million on S1. It is included in the service price. Image-based content needs "AI enrichment", which calls other services.
- Document Intelligence (READ, Retail API prices, `eastus`; note the tool listed this under "Foundry Tools"): Read 1.50 USD per 1,000 pages (0.60 after the first 1,000 units of the tier); batch Layout 10.00 per 1,000 pages; pre-built models 10.00 per 1,000 pages; a Free meter exists (0 USD; its monthly page count was not shown). For 500 pages through Layout: about 5 USD once (computed). Layout keeps tables and headings; Read gives text only. When needed: scanned PDFs, tables, forms. A separate Azure resource, and a request item. The sample `azure-search-openai-demo` uses it at tier S0 with the pre-built layout model, priced per page (READ).
- Azure SQL: full-text search can read binary columns with a type column, but whether the Office and PDF filters exist in Azure SQL Database is not verified. The application would, in practice, convert files to text in Python before storing.
- Loss of information (INFERENCE, general): tables and figures lose structure in plain extraction.

## 6. Microsoft's own designs for knowledge in a chat application

**Takeaway:** both designs use Azure AI Search. Both warn about its cost. Neither is small.

- Baseline Microsoft Foundry chat reference architecture (READ, Azure Architecture Center, `updated_at` 2026-08-18, the last 5,621 characters unread):
  - Grounding store: Azure AI Search with vector search and semantic ranking. Foundry Agent Service also uses AI Search for its own file-search index; "your workload shouldn't share it". Alternatives named: "Cosmos DB, Azure SQL, or other OLTP stores".
  - Components include Foundry Agent Service, Cosmos DB (conversation state), Storage, AI Search, Application Gateway with WAF, Key Vault, a virtual network with Private Link and Azure Firewall, App Service.
  - Cost warnings: the most expensive are Cosmos DB, AI Search and DDoS Protection; also the gateway and compute. For AI Search: turn off the semantic ranker if not needed, right-size replicas and partitions. Standard tier or higher and three replicas for zone redundancy; one replica if there is no file upload. "Nondeterministic tool invocation can add unexpected API costs." Delete unused agents and conversations.
  - It is a production design with firewalls; the owner's first deployment is far smaller. (INFERENCE.)
- Sample `azure-search-openai-demo` (READ, the repository page; MIT licence; 7.8k stars; 482 open issues; last commit date not shown): defaults to AI Search Basic with one replica and the free semantic ranker level, Document Intelligence S0 with the layout model, Container Apps on the Consumption plan (1 CPU, 2 GB, minimum 0 replicas), Container Registry Basic, Blob Storage (ZRS), Azure Monitor. "will incur immediate costs, primarily from the AI Search resource". The agentic retrieval overview says the sample "has been updated to use agentic retrieval" (READ). The cost document at `docs/deploy_costs.md` returned 404; the numbers above came from the main page.

## 7. Rough monthly cost for a first knowledge source of a few hundred documents

All figures are list prices for `eastus` from the Retail Prices API, read on 2026-12-06, unless said. They leave out what the deployment already pays (Container Apps, the sessions share, the two-table database), network, Key Vault, logs and the model provider's tokens.

| Path | Extra fixed cost | Variable cost | Total extra for one month (rough) |
|---|---|---|---|
| (i) Files with an index (read-only share) | A second file share: 1 GB at 0.06 USD per GB-month (Files v2 Standard LRS) is 0.06 USD. Reads and writes: 0.0015 USD per 10,000 reads. | More model tokens per question: the agent lists, searches and opens files. No number found; INFERENCE says this is the main cost. | Under 1 USD for storage; model tokens depend on use. |
| (ii) Azure SQL Database, search by meaning | 0 USD if the existing database has room. If it needs more compute: 0.521758 USD per vCore-hour (serverless, General Purpose, Gen5). A few thousand chunks of 1,536 `float32` values are about 6 KB each, so under 100 MB for a first source (computed). | Embeddings: about 0.02 USD once for a few hundred documents; a question a fraction of a cent. Model tokens for the passages put into the prompt: small and bounded. | About 0 to a few USD; the risk is vCore seconds on the free offer (see 3a). |
| (iii) Azure AI Search, Basic | 0.101 USD per hour is 73.73 USD per month (computed); Free tier 0 USD but unusable under managed identity or private rules. Serverless: 0.24 USD per Compute-Unit hour and 0.20 USD per GB-month; the Compute Units used by a small workload: not found. | Embeddings as above; semantic ranker 1.00 USD per 1,000 queries after a free amount (the free monthly amount was not verified); agentic retrieval adds Azure OpenAI planning tokens; Document Intelligence only if needed. | About 74 USD plus small variable cost (Basic). |

Notes: the Foundry resource has no fixed fee that I could see (pay per token; INFERENCE). Blob Storage Hot LRS is 0.0208 USD per GB-month, 0.05 USD per 10,000 writes, 0.004 USD per 10,000 reads (READ). A Standard tier or three replicas, as the reference design advises for production, would be a multiple of the Basic number: S1 is 0.336 USD per hour, 245 USD per month (computed).

## What must be requested

Terms: "approval" means what an organization usually asks for; this is INFERENCE about typical practice unless a source is named. Cost is rough and monthly unless said. The "when" column: A = with the first deployment, B = with the first knowledge source, C = later.

### Path (i): files with an index

| Item | What it is | Why this path needs it | When | Rough cost | Usual approval | Source |
|---|---|---|---|---|---|---|
| Storage account with a second classic file share (`knowledge`) | A place for the document files, next to the sessions share | Files must live where the container can read them | A | Under 1 USD | Same as the storage account already needed | Container Apps storage page, 2026-10-13 |
| Second storage definition in the Container Apps environment, `ReadOnly`, plus a volume and mount | Tells the platform to mount that share read-only | The agent's tools read a folder; read-only keeps the agent from changing documents | A (the environment is made in A; a later change needs an environment edit) | 0 | Contributor on the environment | same |
| Way to put files on the share | A person or a pipeline that copies reviewed files (for example a GitHub workflow with a federated credential, or a person with a file-share role) | Documents must reach the share | B | 0 | A role on the storage account for a person or a service principal; a pipeline identity needs an app registration | INFERENCE |
| If SMB managed-identity mount is chosen: system identity on the environment, `SMBOAuth` on the storage account, role "Storage File Data SMB MI Admin" | Keyless mount | Avoids a stored storage key; the feature is labelled preview | A | 0 | Owner or User Access Administrator to assign the role | same page |
| Optional: Blob container | Source of truth for files if the app downloads them | Blob cannot be mounted | C | 0.0208 USD per GB-month | Same storage account | same page, Retail API |
| Optional: Git read token or deploy key in a secret, outbound to the Git host | For a checkout at start | Only the Git option | B | 0 | Secret management, firewall rule | INFERENCE |
| No new Azure resource for search or models | | | | | | |

### Path (ii): Azure SQL Database as the store

| Item | What it is | Why this path needs it | When | Rough cost | Usual approval | Source |
|---|---|---|---|---|---|---|
| The Azure SQL database already planned | Holds users, conversations, and the chunk and vector tables | The store | A | already planned | already planned | Azure SQL vector pages, 2026-10-19 |
| Database size and compute with room for knowledge | Extra vCore time, more than the free offer if it is used | Vector queries and index builds use compute; the free offer pauses at its limit | B | 0.521758 USD per vCore-hour serverless; free offer 100,000 vCore-seconds | Cost approval if it leaves the free offer | free-tier page, Retail API |
| Microsoft Foundry resource and project | The Azure service that hosts embedding models | An embedding model is needed | B | no fixed fee found | Rights to create a Cognitive Services account; region and tag policies; the creator needs a role that can assign roles | create-resource-template, 2026-11-17 |
| Embedding model deployment (`text-embedding-3-small`) with capacity | A named deployment the app calls | Turns text and questions into vectors | B | 0.02 USD per million tokens | Quota; allowed regions; data-location policy | models page 2026-09-21; quotas page 2026-08-20; Retail API |
| Role for the backend's identity on the Foundry resource | Permission to call the model (usual role "Cognitive Services OpenAI User"; not verified on a page) | The app calls the model with Entra rather than a key | B | 0 | Role assignment rights | INFERENCE |
| Outbound path from the container to the Foundry endpoint | A firewall or network rule | The app calls the model | B | 0 | Network team | INFERENCE |
| Optional: SQL external model, master key, credential | Lets SQL itself call the embedding endpoint | Only for `AI_GENERATE_EMBEDDINGS`; not needed if Python does it | C | 0 | DBA | `ai-generate-embeddings` page |
| Optional: Document Intelligence resource | PDF and Office text, tables | Only for scans and layout | C | 1.50 to 10.00 USD per 1,000 pages | Resource creation | Retail API |

### Path (iii): Azure AI Search

| Item | What it is | Why this path needs it | When | Rough cost | Usual approval | Source |
|---|---|---|---|---|---|---|
| Search service, dedicated Basic (or serverless) | The search service | The store and engine | B | Basic 73.73 USD; Free 0 but not usable with private rules or managed identity | Create rights; SKU and region policy; possibly public network restrictions | search-sku-tier, limits page, 2026-11-24; Retail API |
| Roles: backend identity gets Search Index Data Reader; loader gets Search Index Data Contributor; admin gets Search Service Contributor | Who may query and load | Security of the index | B | 0 | Role assignment rights | search-security-rbac, 2026-12-05 |
| Blob container for documents | Where the indexer reads files | The blob indexer reads from Blob, not from a file share (INFERENCE from the indexer pages; an Azure Files indexer also exists: it is named in the limits page) | B | 0.0208 USD per GB-month | Storage account | blob indexer page, 2026-11-26 |
| Search service managed identity with Storage Blob Data Reader on the storage | Lets the indexer read blobs without a key | Needed when keys are not allowed; not available on the Free tier | B | 0 | Role assignment rights | blob indexer page |
| Foundry resource, embedding deployment, role and outbound path | Same as path (ii) | Integrated vectorization or the app's own embedding | B | 0.02 USD per million tokens | Same as path (ii) | as path (ii) |
| Chat model deployment for planning and answer synthesis | A language model for agentic retrieval at low or medium effort | Not needed at `minimal` effort | C | tokens at the model's price | Quota and region approval | agentic retrieval page, 2026-11-24 |
| Semantic ranker | Reranker built into the service | Better order of results | C | 1.00 USD per 1,000 queries beyond a free allowance (amount not verified) | None | Retail API |
| Private endpoint plus DNS zone for the search service | Private network access | If public access is banned; not on Free; outbound links not on serverless | C | adds an hourly price and per-GB price (earlier notes, not verified) | Network and DNS team | limits page; earlier Azure notes |
| Region where Search, Foundry and the database are all allowed | The same region avoids cross-region traffic | The reference design says to keep dependencies in one region | A | 0 | Governance team | baseline chat design, 2026-08-18 |

### What the owner should request now, with the first deployment, so that no path is closed

1. Rights to create a Microsoft Foundry (Cognitive Services) resource and a model deployment in an allowed region, with quota for one embedding model. Ask now even if unused for a while: this is the item with the longest approval time and the only one that every search-by-meaning path shares. It costs nothing until used. (INFERENCE about lead time.)
2. Rights to create an Azure AI Search service (the SKU Basic, and serverless if allowed). Do not create it yet. (INFERENCE.)
3. In the storage account, a second file share and a Blob container, and in the Container Apps environment a second storage definition set to read-only. This costs cents and keeps the files-with-an-index path and the Blob and Search paths open.
4. A system-assigned identity on the Container Apps environment and on the app, and the right for the owner to assign roles on the resource group (or a named person who does it). All three paths end in role assignments.
5. Do not put the knowledge store on the free offer of Azure SQL Database. If the free offer is used for the two tables, plan for the pause at the limit. (INFERENCE.)
6. Choose the Container Apps network type with the knowledge needs in mind: the earlier notes say it cannot be changed afterwards; NFS needs a custom virtual network. Private Search endpoints are a later reason for a custom network. (Earlier Azure notes, READ; the NFS fact READ on the storage page.)
7. Check the organization's policies on region, tags, public access and data location before picking the region, so Foundry, Search and SQL all exist there.
8. Outbound rules: the Foundry endpoint and the Search endpoint (and Voyage only if chosen) added to the allow list.

## What this means for the choice

For the first knowledge source (one team, tens to a few hundred documents, mostly Markdown, some tens of users):

- Files with an index: the lowest cost and the fewest approvals (cents, one share). It fits the SDK: tools or a skill, with the agent opening files. It needs custom tools to limit paths. The costs are on the model side (more tokens, more turns); I found no Azure-side limit that stops it. A change of a file on the share needs no restart. The weak points: no ranking, no per-document access rules except the folder layout, and no measurement here of how it behaves as files grow (Researcher 1 covers sizes).
- Azure SQL Database: no new service; the knowledge store can sit next to the two tables; GA features; the exact search is enough up to about 50,000 vectors. It needs the embedding resource (the biggest new approval). It uses the one thing already chosen. Risks: the free offer limit and compute shared with the users table. Access rules per team are easy to write in SQL. Hybrid ranking is code the owner writes.
- Azure AI Search: the most complete and most Microsoft-recommended for grounding; but 74 USD a month before any use, a new service, and more roles. Free tier is not usable under organizational rules. For a first source of a few hundred documents it is more than needed. INFERENCE.

For later (several teams, thousands of documents, per-team access rules, hundreds of users at once):
- Files with an index: access control is by folders and custom code; no source in this note shows it at that size. Researcher 1 and 2 cover this.
- Azure SQL Database: the DiskANN index with filtering during the search, and DML on the table, are GA; the 50,000-vector exact-search guide marks where an index is needed. A team filter in `WHERE` suits team rules. Concurrent users on one small database sharing compute with the two product tables is the risk. Not tested.
- Azure AI Search: built for this size. It has document-level security, indexers, reranking and agentic retrieval (GA REST version), and roles. Serverless limits (10 GB per index, 3 GB vectors, 50 queries a second per index) and the missing private indexer path may rule it out for some teams; Dedicated tiers have no such limit.

## What can only be learned by trying

- Whether `ToolSet().add_custom(...)` or the string `custom:name` makes a custom tool visible in `mode="empty"` on version 2.0.1, and which permission kind a custom tool raises so the handler can allow only it.
- Whether skills, `skills={"enabled": True, ...}` and `citations` exist and work on 2.0.1, and whether the Anthropic BYOK route returns citations or runs custom tools correctly.
- Whether the built-in read tools can be listed in empty mode, what they are called on 2.0.1, and whether a session `working_directory` limits them.
- How a large tool result is handled (threshold, truncation, file redirect) on 2.0.1.
- Whether a share update shows in the container at once on a read-only SMB mount, and whether a skill folder on the share is re-read at each resume.
- The vCore seconds that a first knowledge source uses on the free offer or on a small serverless database; the real cost of a few hundred chunks and queries.
- The Compute Units of a small Azure AI Search serverless service.
- How well exact vector search, with and without full-text, answers real team questions; chunk size and answer quality. Needs a test set.
- Which embedding deployment types and regions an organization allows.

## Not found or not verified

- The SDK docs for 2.0.1: only `main` was read. No changelog for 2.0.2 to 2.0.8.
- The exact names of the built-in read tools, and whether they can be limited to one folder by a setting; the permission request kind of a custom tool; the default threshold of `large_output`; whether `large_output` and `ToolSet` exist in 2.0.1. The last 265,000 characters of `client.py` were not read.
- What the runtime's "embedding retrieval" feature is.
- User reports of failure: I searched for issues about the SDK with Anthropic BYOK, tools and MCP, and for Azure SQL vector problems. Nothing from issue trackers or forums was found; only vendor pages and one third-party blog.
- Azure SQL: whether `AI_GENERATE_EMBEDDINGS`, `AI_GENERATE_CHUNKS` and the PDF and Office filters are available in Azure SQL Database (the pages are shared with SQL Server and Managed Instance); whether the free offer excludes any vector feature (its FAQ was not opened); the price of database storage; hybrid search guidance.
- Azure AI Search: GA status and price of integrated vectorization; the free monthly semantic ranker allowance; the Compute Units cost of serverless; region list for agentic retrieval; the auth and GA status of the MCP endpoint of a knowledge base; the role that lets the search service call an embedding model; private endpoint prices (the earlier notes say the page shows "$-").
- Embeddings: the process for a given subscription's quota tier and for a quota raise; the "Cognitive Services OpenAI User" role name on a page; whether embedding calls can use Entra authentication from Python.
- Container Apps: SMB cache delay on a read-only mount; Container Apps price (not re-queried; it is in the earlier Azure notes).
- pgvector index types and limits (the earlier note did not have them). Cosmos DB: GA wording and free-tier support for vectors.
- Document Intelligence free tier page count; Layout price for non-batch calls (the API output showed batch meters only).
- Document sizes for the cost estimate are my assumption (300 documents of 3,000 tokens); the owner has not stated them.
