# How an agent can use a database: notes of Researcher 2, round 1 of the second research

Access date of every source: 2026-12-07. Written for the owner's question "how to let the agent use a database".

## Method note

- Tools: a web search tool (it returns a short summary, not the page) and a fetch tool (it passes the page through a small model first). Quotes, numbers and dates may be slightly off. No quote below is exact.
- Marks: READ = I opened the page. SNIPPET = I saw only a search summary. INFERENCE = my own reasoning, or my general knowledge, not checked in a source.
- Kinds of evidence: MEASURED, VENDOR CLAIM, ONE ACCOUNT.
- READ in full or in large part: Microsoft Learn page on SQL MCP Server; Learn page on user-delegated (on-behalf-of) sign-in in Data API builder; Learn page on SQL sources of the Fabric data agent; Learn page on Entra sign-in for Azure SQL; Learn page of Azure MCP Server tools for Azure SQL; Uber QueryGPT post; LinkedIn paper (abstract page only); dbt Labs post of 2026-04-07; the arXiv abstract pages 2601.08778, 2606.29733, 2501.12372; InfoQ on Swiggy Hermes; Vercel post; the GitHub pages of Spider 2.0, Data API builder, Vanna, WrenAI, Dataherald, SQL-AI-samples (page text only, no release dates).
- SNIPPET only: Pinterest posts (the original refused my fetch, error 403), Snowflake pages (the blog refused my fetch, 403), Databricks Genie pages, BIRD leaderboard, Supabase incident write-ups, LangChain security text, the 2026 VLDB workshop paper on enterprise ablation, the arXiv paper 2609.04641 (the PDF could not be read), failure-mode papers of 2026.
- Not opened at all: Grab, DoorDash, Airbnb, Shopify accounts; DB-GPT; LlamaIndex SQL agents; the Microsoft pages on assistant features in Azure SQL and SSMS; Microsoft Foundry database tools; the SDK source (Researcher 5 reads it).
- I did not read prices. No price is given here. Researcher 4 covers prices.

## Takeaways

1. Free text-to-SQL is far less accurate on real enterprise databases than on classic benchmarks. The Spider 2.0 paper (ICLR 2025) reports about 21% for an o1-preview agent against 91% on Spider 1.0 (SNIPPET, MEASURED by the benchmark's authors). LinkedIn's production bot got 53% "correct or close" on its own internal set (READ abstract, ONE ACCOUNT).
2. Two things lift accuracy most, and both are about what people write down, not about the model: descriptions of tables and columns (data dictionary), and a controlled layer between the model and the SQL. Pinterest reports table-finding hit rate 40% to 90% when table documentation was added to the search text (SNIPPET of secondary pages, ONE ACCOUNT). dbt Labs reports 90% to 98% (Claude Sonnet 4.6) and 84% to 100% (GPT-5.3-Codex) with a semantic layer, on only 11 questions and by a vendor of that layer (READ, MEASURED by its own vendor).
3. A wrong answer that looks right is the main danger, and no source gave a cheap fix. Methods exist (show the SQL, ask back when unsure, compare several candidate queries, a golden question set), and each only reduces the risk. Uber lists a validation agent for invented tables as "not yet fully solved" (READ, 2024).
4. The benchmarks themselves are shaky. A January 2026 paper finds annotation error rates of 52.8% (BIRD Mini-Dev) and 62.8% (Spider 2.0-Snow) and shows that leaderboard ranks move by up to 9 places after correction (READ abstract, MEASURED by independent researchers). Treat any single accuracy number as rough.
5. Small models are weak at this. On BIRD dev, Qwen2.5-Coder gets 42.6% (7B), 52.0% (14B), 54.9% (32B); only self-correction by running the query gave a steady gain, 1.2 to 4.4 points (READ abstract, MEASURED by one author, open models of 2025, not Haiku-class models). There is no measurement for Claude Haiku 5.5 in my sources.
6. The strongest practice among the real organizations is the same everywhere: narrow the choice before the model writes SQL. Uber (domains called "workspaces", a table agent, a column-pruning agent), Swiggy (one knowledge set for each business unit), Pinterest (search for tables first) all did this after their first version failed at scale (READ for Uber and Swiggy, SNIPPET for Pinterest).
7. For the owner's guess that "files with an index" fits database mapping: it is plausible and Vercel's data agent does exactly this (files of a semantic layer, searched with grep and cat, plus one SQL tool; READ, 2025-12-22, only 5 test questions). But no source measures it against the alternatives for SQL Server. The size limit is unknown. Uber and Pinterest both moved to search because their table counts grew.
8. Safety: the database's own permissions are the only barrier that does not depend on the model. LangChain's own documentation tells users to use narrowly scoped permissions and to validate SQL, and says this reduces, not removes, the risk (SNIPPET). The Supabase case of July 2025 shows what happens when a database key that bypasses row-level security is given to an agent that also reads user-written text (SNIPPET, ONE ACCOUNT of a security firm plus a blog).
9. Microsoft's own SQL MCP Server (part of Data API builder, an open-source tool under the MIT license) deliberately has no free SQL. It offers seven typed tools over entities that people configure, with roles, and it can pass the user's own Entra identity to Azure SQL (READ, pages updated 2026-05-15 and 2026-11-27). Whether it counts as released or preview is not clear in my sources.
10. The "Azure MCP Server" has Azure SQL tools only for managing resources (databases, servers, firewall rules), not for reading data (READ, page updated 2026-10-16). It is not a way to query rows. The Fabric data agent works on data in Fabric (including mirrored databases), not directly on an Azure SQL Database (READ, updated 2026-09-10; "mirrored" use is my reading of the page).

## 1. The ways to let an agent answer from a database

Ordered from free to controlled. "Prepare" means what people must write and keep current.

### 1.1 Plain text-to-SQL (schema in the prompt, model writes SQL)

- How: the model gets the table and column names (maybe sample rows) and writes SQL. The application runs it.
- Prepare: almost nothing. Someone must keep the schema text current (it can be generated from the catalog).
- Accuracy: classic benchmarks say 70 to 90% (BIRD human level 92.96 on dev, SNIPPET; Spider 1.0 91.2%, SNIPPET). Harder, enterprise-like sets say much lower: Spider 2.0 o1-preview agent about 21% in the paper (SNIPPET, 2025). A snapshot of the Spider 2.0-Snow leaderboard of May 2026 shows the best entry at 73.13% (SNIPPET, as quoted in a later arXiv paper, 2609.04641, which I could not read). On the dbt Labs benchmark (11 questions, one insurance dataset) plain text-to-SQL scored 90.0% with Sonnet 4.6 and 84.1% with GPT-5.3-Codex when the models were remodeled; 64.5% before remodeling (READ, 2026-04-07, MEASURED by its own vendor).
- Where it fails: wrong table choice, invented tables or columns, wrong filter values (a status "closed" is stored as 'C'), wrong grain (counting twice after a join), a plausible answer to an unclear question. Failure modes named in a NeurIPS 2026 paper: invented schema, wrong filter values, aggregation errors, confident answers to under-specified questions (SNIPPET).
- Fit for this product: only for a very small, clean schema, and only with a read-only login.

### 1.2 Text-to-SQL with added knowledge

- What is added: descriptions of tables and columns, join paths, business rules, codes and their meanings, and pairs of a question and its SQL as examples (retrieved by similarity to the new question).
- Evidence for each part:
  - Descriptions. Pinterest: hit rate of table search 40% with no documentation, up to 90% when documentation got more weight (SNIPPET of secondary summaries, 2024, ONE ACCOUNT). A 2026 VLDB workshop paper on an enterprise case study reports that schema annotations gave the largest single gain (SNIPPET, numbers not seen).
  - Examples. Microsoft Fabric data agent uses the top similar example queries from a library (READ). The Google "long context" paper reports that hints had the largest effect, then sample column values, then self-correction, and that many similar examples did not reliably help on the enterprise set BEAVER (SNIPPET of a search summary on arXiv 2501.12372; the abstract page I read does not show this, so the claim is not confirmed by me; ONE ACCOUNT, vendor research team). A financial-data system reports -11 and -25 points when few-shot retrieval was removed (SNIPPET, arXiv 2610.03524).
  - Swiggy reports 54% to 93% with metadata, few-shot retrieval from indexed past queries, and a conversation memory. The InfoQ article says plainly that it does not explain how this was measured (READ, 2026-01-02, VENDOR CLAIM, no method).
- Prepare: a data dictionary that someone owns; a set of good questions with checked SQL. Both need upkeep. Pinterest and Swiggy both reported that most tables had no useful description, so they generated descriptions with a model, from the SQL that people had already run (READ for Swiggy; SNIPPET for Pinterest).
- Where it fails: the knowledge goes out of date silently; too many examples can hurt (see above, SNIPPET); the model may follow an example too closely or ignore it (Microsoft says its single-pass tool "doesn't always follow" examples, READ).

### 1.3 Semantic layer (metrics layer)

- What: people define measures (revenue), dimensions (region) and joins once. The model picks measures and dimensions. Code writes the SQL. Examples: dbt Semantic Layer (MetricFlow), Cube, WrenAI's model language.
- Evidence: the dbt Labs benchmark above (READ, MEASURED by its own vendor, 11 questions, one dataset, 20 runs per model). With the layer 98.2% and 100%. But questions that need many joins ("hops") scored 0% in all years until extra models were built, and the layer returns an error for what it does not cover. The authors also say the plain text-to-SQL case was given the whole schema, "impractical for larger datasets", which may flatter it (READ).
- Prepare: the highest of all options. Someone must model every measure. That is a data-engineering job and it must be kept in step with the database.
- Fit: the owner is a SQL analyst, so writing measures is within reach. The cost is breadth: only the questions that were modeled can be answered.
- Vercel's d0 agent uses a Cube semantic layer stored as YAML, Markdown and JSON files, and lets the agent read the files with grep and cat, then write SQL itself through one SQL tool (READ, 2025-12-22). So it is a mix: the layer is used as documentation, not as a code generator. New against the first report: the first report counts only the numbers; the post also says the agent works inside a sandbox and that the earlier guard-rail logic was removed. It does not say how data permissions are handled (READ).

### 1.4 Fixed queries with parameters, or stored procedures, as tools

- What: the application (or the database) owns the SQL. The model picks a tool and fills parameters. No free SQL.
- Evidence: Microsoft's SQL MCP Server argues for this style: it "intentionally doesn't support NL2SQL" because complex queries "are the most likely to produce subtle errors" (READ, updated 2026-05-15, VENDOR CLAIM). It can register a stored procedure as a named tool (`custom-tool`, DAB 2.0, READ). Databricks "trusted assets" are the same idea: a parameterized query is marked "Trusted" only when its exact text is used (SNIPPET).
- Prepare: one tool or procedure for each question type. Easy to test. Does not scale to open questions.
- Fit: best for the few questions that must be exactly right (a standard report), and a good first step for a team.

### 1.5 Hosted products

| Product | What it does | State and limits | Evidence |
|---|---|---|---|
| Snowflake Cortex Analyst | Semantic model or "semantic view", plus a Verified Query Repository (question and SQL pairs); evaluations use verified queries as ground truth | Works on Snowflake data only. Snowflake's engineering blog claims 90%+ SQL accuracy and says GPT-4o scored 51% on its internal set (SNIPPET) | VENDOR CLAIM, own test data. Docs warn that wrong verified queries hurt accuracy (SNIPPET) |
| Databricks Genie (now also called "Genie Agent") | Space with instructions, example SQL, "trusted assets", and a benchmark of up to 500 questions that does not feed the agent's context | Works on Databricks data. Docs advise a small, focused set of instructions (SNIPPET). One Databricks example: 0 of 13 benchmark questions right before any context was added (SNIPPET) | VENDOR CLAIM |
| Microsoft Fabric data agent | Schema selection, source instructions, example queries; a single-pass NL2SQL tool (generally available) and "Advanced NL2SQL" (preview) with several reasoning steps, clarifying questions, schema descriptions, and "topics" up to 1 million characters (READ, updated 2026-09-10) | Sources: Fabric lakehouse, warehouse, Fabric SQL database, mirrored databases. Read-only. Up to five sources; English only; cannot change the model (SNIPPET of the concept page). Access restriction for classified assets is in preview (SNIPPET) | VENDOR CLAIM. No accuracy number was found |
| Azure SQL / SQL Server assistant features, Microsoft Foundry database tools | Not read | Not verified | None |

Plain reading: all three hosted products use the same recipe as the open options: a curated description, verified question-SQL pairs, and a benchmark of your own questions. None of them is available for a plain Azure SQL Database without moving or mirroring data into Fabric (my reading of the Fabric page; INFERENCE for the conclusion). For a private organization the Fabric route would need a Fabric capacity and a mirroring set-up. That is a larger request than a database login.

## 2. How good is text-to-SQL really?

| Study | Data and size | Who measured | Result | What it does not show |
|---|---|---|---|---|
| Spider 2.0 (arXiv 2411.07763, ICLR 2025 oral) | 547 tasks each for Lite and Snow; 68 tasks for the dbt setting; BigQuery, Snowflake, SQLite, DuckDB; MIT license (READ GitHub page) | Benchmark authors | o1-preview agent about 21.3% (SNIPPET), against 91.2% on Spider 1.0 and 73.0% on BIRD | Not SQL Server. Not Claude Haiku class. Snow results from May 2026 reach 73.13% at the top (SNIPPET, via a later paper). The Snow evaluation account was suspended in 2026-08 (READ, GitHub news) |
| Annotation errors (arXiv 2601.08778, 2026-01) | BIRD Mini-Dev, Spider 2.0-Snow, 16 open agents re-run | Independent authors (Jin, Choi, Zhu, Kang) | Error rates 52.8% and 62.8%; relative scores shift -7% to +31%; ranks shift up to 9 places (READ abstract) | It does not say which method is best after correction |
| BIRD with open models (arXiv 2606.29733, 2026-06, v2 2026-10) | BIRD dev, n=1534 | One author | Qwen2.5-Coder 42.6 / 52.0 / 54.9% at 7B / 14B / 32B; CodeLlama 23.7 / 26.3% at 7B / 13B. Self-correction by executing: +1.2 to +4.4 points at 1.1 to 1.9 times the tokens. Schema linking and self-consistency: no steady gain (READ abstract) | Older open models; not Haiku 5.5 |
| dbt Labs semantic layer test (2026-04-07) | 11 questions, one insurance data set, 20 runs per model | dbt Labs, which sells the semantic layer | See 1.3 | One data set, only 11 questions |
| LinkedIn (arXiv 2507.14372, 2025-07, KDD workshop) | Internal benchmark, expert review | LinkedIn's own team | 53% correct or close; over 300 weekly users; ablations said a knowledge graph and modeling parts mattered most (the abstract does not say which) (READ abstract) | The benchmark is not public; one company |
| Knowledge graph study (arXiv 2311.07509, 2023, older) | Insurance enterprise schema | Research authors | GPT-4 zero-shot about 16.7%; with a knowledge graph about 54.2% (SNIPPET, older) | Old model |
| Uber QueryGPT (2024-09-19) | Logs of real questions; golden sets | Uber | No overall accuracy given in text; about 300 daily users in the limited release; 78% said it saved time (READ) | No accuracy number at all |

What raises accuracy, from these sources (each is partly SNIPPET, so ONE ACCOUNT level):
1. Descriptions and data dictionary. Strongest, and the most repeated.
2. Narrowing tables before generation (Uber, Pinterest, Swiggy). Needed once the schema is large: Uber saw accuracy fall as tables were added, and large schemas used 40 to 60 thousand tokens (READ).
3. A semantic layer, if the question is inside its coverage (READ, vendor measurement).
4. Run the query and correct the error. A steady, small gain (READ abstract). It fixes errors the database reports. It does not fix a query that runs and is wrong.
5. Few-shot examples. Helpful when picked well. The research is mixed.
6. Asking the user back. Microsoft's preview tool does it (READ). A VLDB 2026 workshop paper compares two black-box signals for finding ambiguity: ask the model to flag unclear terms, and sample several queries and check whether they disagree (SNIPPET). I found no figure for the gain.

Detecting "wrong but looks right" (what projects do, from my sources):
- Show the SQL and the assumptions to the user. Swiggy's explanation layer shows assumptions and a confidence score (READ). Uber lets the user accept or edit the chosen tables (READ). Vanna showed the SQL to admin users only by default (READ, project archived).
- A list of golden questions with checked SQL, and a score for each step: Uber scores intent, tables, run success, non-empty output and query similarity (READ).
- Translate the SQL back into words and compare with the question (GBV-SQL, ACL 2026, SNIPPET).
- A trained error detector: SQLens reports +25.78% F1 over model self-evaluation for semantic errors (SNIPPET, 2025).
- No source I read gives a rate of silent errors in production. A secondary page claims "about 97%" of wrong generated SQL runs cleanly; I could not trace it to a study. Do not use it.

Small model: the evidence is only for open 7B to 32B models. I found no number for a Haiku-class model. INFERENCE: the choice among options 1.3 and 1.4 matters more for a small model, because they leave less for the model to get wrong.

## 3. Published accounts of organizations

See the table "What others do" below. Short notes:

- Uber (READ, 2024-09-19): the first version retrieved 3 of 7 core tables and 7 of 20 examples by similarity. It broke as tables grew. Fixes: an intent step that maps a question to a business domain ("workspace"), a table agent whose list users can edit, a column-pruning agent, a prompt enhancer for short questions. They state invented tables and columns still happen.
- LinkedIn (READ abstract, 2025-07): a knowledge graph built from metadata, query logs, wikis and code; an agent that ranks context, writes the query, and fixes syntax errors; 53% on its set.
- Pinterest (SNIPPET, 2024-04, plus a 2026-03 follow-up seen only in a secondary summary): table search over embeddings of table summaries and query summaries; documentation made the largest difference; the follow-up adds model-written documentation and usage-aware ranking (secondary, unverified).
- Swiggy Hermes (READ InfoQ, 2026-01-02): V1 failed on derived metrics, had no conversation context, gave different answers to similar questions, and had no way to check SQL. V3 indexes past Snowflake queries after turning each into a plain-language question; has memory; shows assumptions; works with RBAC, SSO and audit logs.
- Vercel d0 (READ, 2025-12-22): a Cube semantic layer as files, a sandbox with bash, one SQL tool. 5 test questions. Already in the first report; new here: the semantic layer is the source of the files.
- Not found or not opened: Grab, DoorDash, Airbnb, Shopify.

Open-source projects:

| Project | What | License | State (from its page, read 2026-12-07) |
|---|---|---|---|
| Vanna | Text-to-SQL with a web component and FastAPI | MIT | Archived by the owner on 2026-03-29, read-only; no more fixes (READ) |
| WrenAI | A semantic layer (a modeling language) with query planning and checking | Apache 2.0 for core, AGPL-3.0 files also in the repo, and paid cloud parts; the page does not say which part is which (READ) | No release shown. SQL Server not named among the sources (READ); 22+ sources claimed, the list was not complete in what I saw |
| Dataherald | Natural language to SQL engine | Apache-2.0 | No release listed, no commit date seen; maintenance not confirmed (READ) |
| Data API builder with SQL MCP Server | See section 6 | MIT | No release listed on the page (READ). Docs say DAB 2.0 |
| LangChain SQL agent, LlamaIndex, DB-GPT | Not read in detail | Not read | LangChain's own text says its SQL agent examples are not meant for production and need narrow permissions and checks (SNIPPET) |

## 4. The knowledge about a database (the "mapping")

What the sources say should be written down (each point comes from at least one of the sources above):

- A page for each table, or for each subject area: its purpose; its grain ("one row per order line"); keys; what is not in it.
- Each column: meaning, unit, allowed values and codes (a code table next to the column), whether it can be null, and sensitivity. Databricks and Microsoft both offer a place for this (schema object descriptions, READ for Fabric).
- Join paths: which tables join on which keys, and which joins duplicate rows. Wren's model language and Microsoft's "relationships" in entity config exist for this (READ for DAB).
- Known traps: soft-deleted rows, test accounts, time zones, a column that changed meaning on a date.
- Metric definitions: one definition for each metric, with its SQL. This is the semantic layer in text form.
- Example questions with checked SQL. Swiggy keeps "verified reference queries" for key metrics (SNIPPET and READ).

Who keeps it current:
- Generated from the catalog: names, types, keys, row counts, sample values. A script can do this. SQL Server's own metadata (extended properties, system views) can fill the first draft (INFERENCE).
- Written by people: meaning, traps, metric definitions. Nobody else knows these.
- Model-drafted and human-reviewed: both Pinterest (SNIPPET) and Swiggy (READ) generated descriptions from existing SQL because few tables had any. Pinterest reports about 70% less manual documentation work in a secondary summary I could not verify.
- No source reports who owns the upkeep in the long run. Uber's "custom workspaces" suggest a team owns its own set (READ).

How large before a search is needed:
- Uber: a few dozen tables per domain was workable after splitting by domain; the full set failed (READ). Fabric topics allow 1 million characters of guidance with retrieval of the relevant part (READ). The dbt post says putting the whole schema in the prompt is "impractical for larger datasets" (READ).
- No source gives a number of tables where files with an index stop working. INFERENCE: since a table page is short (a few hundred words), a hundred tables is perhaps tens of thousands of tokens as an index plus pages read on demand, which a tool-using agent could handle. This is my reasoning, not a measurement.

Evidence that such files help: descriptions are the most repeated finding (Pinterest, Swiggy, Fabric, the VLDB workshop ablation, all SNIPPET or ONE ACCOUNT except Fabric's own advice, READ). Evidence that files with an index, searched by the agent, beat a search over embeddings for database knowledge: only Vercel's 5 questions (READ). Uber and Pinterest chose search over embeddings and domain splits at larger scale. So the owner's belief fits a small, well-kept set, and is not tested for a large one.

## 5. Safety and control

Each item gives what it does, the cost, and the source if any.

| Control | What it does | Cost or limit | Source |
|---|---|---|---|
| Read-only database user, least rights | The database refuses writes and other tables, whatever the model writes | Needs a request to the owner of the data. Does not stop reading what the user may not see. Does not stop an expensive query | LangChain text (SNIPPET); `CREATE USER ... FROM EXTERNAL PROVIDER` for a managed identity needs an Entra admin on the server and a user with the `ALTER ANY USER` right (READ, Learn updated 2026-10-12) |
| Read replica or copy | Moves the load and any mistake away from the main database | Extra cost and a data delay. Which Azure SQL tiers offer it: Researcher 4 | Not read here; Azure MCP page shows a "read scale" setting on Azure SQL (READ) |
| Views or a schema for the agent | Only chosen columns and rows are visible; sensitive columns left out | Someone must build and keep the views | INFERENCE; DAB does this with entities and roles (READ) |
| Row-level security | The database filters rows by who asks | Works only when the database knows who asks (see identity below) | READ (DAB OBO page) |
| Limits on time, rows, cost | Stops a runaway query | Azure SQL's own tools for this: Researcher 4. The application can add a timeout and a row cap | INFERENCE; DAB has "query timeouts" in its tool settings (READ mention) |
| Parse and check SQL before run (SELECT only, allowed tables) | Blocks writes and other tables | A parser can be fooled; it is a second wall only. LangChain says to add checks as well as permissions | SNIPPET |
| No free SQL at all | The safest design: fixed queries or typed tools | Cannot answer new questions | READ (SQL MCP Server) |
| Log of every query with the asking user | Audit and debugging | Must be built in the application or in database auditing; if the database sees only the app's identity, the log in the database does not show the user | DAB OBO table lists "per-user database access logs" as a reason for user identity (READ) |
| Sensitive columns | Keep out of views, or mask | Dynamic data masking and Always Encrypted exist in Azure SQL; not checked here | INFERENCE; Fabric preview "access restriction policies" for classified assets (SNIPPET) |
| Prompt injection through returned rows | Text in a row can give orders to the model | No full fix. Supabase says even read-only mode leaves it as the main concern | SNIPPET, below |
| Show the SQL to the user | Lets a skilled user catch an error | Only helps users who read SQL; Vanna showed it to admins only by default | READ (Vanna), READ (Uber: users edit tables) |

Prompt injection through data. The Supabase case of July 2025: researchers showed that an agent connected to a database through the Supabase MCP server, using a key that bypasses row-level security, read a support ticket with hidden orders, then selected private token rows and wrote them into the ticket thread, which the customer could see. Simon Willison called it a case of the "lethal trifecta": private data, untrusted text, and a way out (SNIPPET of his post, 2025-07-06, and of secondary posts; ONE ACCOUNT by a security firm). Supabase says it is a property of how models use tools, not of its server, and added project-scoped mode and feature groups (SNIPPET). For this product: if a user-written column (comments, names, ticket text) can reach the model, the agent must not also hold write rights or a way to send data out. A read-only login removes the write path only.

Whose identity runs the query:

| Option | How | What you gain | What it costs |
|---|---|---|---|
| The application's own identity (a managed identity with a database user) | One database user with read rights | Simple; one thing to request; works with pooling; caching is allowed | The database cannot tell users apart. Row rules and per-user audit must be done in the application. A mistake in the application exposes everything the identity can read |
| The signed-in user's identity (on-behalf-of) | The application exchanges the user's token for a token for Azure SQL ("https://database.windows.net"), so the database sees the user | Database permissions, row-level security and audit apply per user (READ, DAB OBO page, updated 2026-11-27) | An Entra app registration for the API with permission to request tokens for Azure SQL; a client secret or a federated credential on a managed identity (secretless needs DAB 2.2.0-rc or later, READ); each user (or a group) needs a database user; one connection pool per user; result caching must stay off (READ). Not supported for on-premises SQL Server with Entra ID, per the App Service tutorial (SNIPPET) |
| Application identity plus user claims put into the database session (`sp_set_session_context`) | The app tells the database who the user is; filters read `SESSION_CONTEXT` | Row filters per user without a database user for each person | The database trusts the application's word. The pattern is described as "simulated" per-user authorization (SNIPPET of a GitHub issue and Learn) |

What I could not confirm: whether an administrator must give consent to the API permission for Azure SQL in every organization (the DAB page says "appropriate API permissions" only; READ), and the exact steps of the registration. Researcher 4 covers this. INFERENCE: consent for delegated permission on Azure SQL is usually something an organization's identity administrators control.

## 6. How it connects to this product

Option A: a tool that the application defines in the Copilot SDK (for example `list_tables`, `describe_table`, `run_query`).
Option B: an MCP server for databases that the SDK connects to.
I did not read the SDK. Researcher 5 does. The points that decide between the options:

| Point | A: own tools in `backend/app/agent.py` | B: an MCP server |
|---|---|---|
| Control of the SQL | Full. The application checks, limits, logs and chooses the identity | Depends on the server |
| Identity of the user | The application knows the signed-in user and can pass it to its own database code. Whether a tool can see the session's user is a question for Researcher 5 | A separate process or service must be told the user. DAB's OBO takes the user's Entra token (READ) |
| Work to build | Python code the owner must understand and keep | Configuration file (DAB) |
| Extra things to run and request | None beyond the database login | A container or service to host, its own network path and identity (READ: DAB runs as a container or on App Service per Microsoft blogs, SNIPPET) |
| Free SQL | You decide | SQL MCP Server: none. Other servers: often yes |

Microsoft servers (names checked on Learn):

| Server | What it is | Status and license | Sign-in to the database | Notes |
|---|---|---|---|---|
| SQL MCP Server (in Data API builder, versions 1.7 and later; 2.0 recommended) | Seven typed tools: `describe_entities`, `create_record`, `read_records`, `update_record`, `delete_record`, `execute_entity`, `aggregate_records`; custom tools from stored procedures; self-hosted; HTTP and stdio; protocol version 2025-06-18 (READ, updated 2026-05-15) | MIT (READ, GitHub). A search summary said "preview"; the page I read does not say it, and an April 2026 Microsoft blog calls DAB 2.0 "production-ready" without saying the MCP part is released (READ). So: unclear | Connection string, managed identity or Key Vault values (READ); on-behalf-of user tokens (READ, DAB 2.0) | Enabled by default for all entities, so restrict it. Caches `read_records` results; the cache must be off with on-behalf-of. Roles apply to every tool. Stdio mode defaults to the role `anonymous` and uses a simulator provider, for local work only (READ) |
| Azure MCP Server, Azure SQL tools | Manage resources: create, update, delete databases, servers, firewall rules, list Entra admins (READ, updated 2026-10-16) | Not read | Azure resource roles, not database logins | No tool that reads rows. Several tools are destructive, so a general tool-list import would add dangerous tools. Not a data-access route |
| "MSSQL MCP Server" sample (Azure-Samples/SQL-AI-samples, `MssqlMcp`) | A sample with a `READONLY` setting, default false (SNIPPET of a June 2025 blog) | MIT (READ GitHub page). The repository's front page still links a `MssqlMcp` folder, but the folder was not visible in the file list. A single secondary listing says it was removed in June 2026 as an "unsafe sample". I could not confirm this | Not read | Treat as a sample, not a product |
| Fabric data agent | See 1.5 | Preview and GA parts | Fabric identity | Not a route to Azure SQL Database without Fabric |

Evidence on how the SDK mode "empty" (no built-in tools) fits: the SDK is configured with no tools, and the permission handler refuses everything (the owner's own brief). A custom tool that the application defines is one the application can allow by name. INFERENCE only; Researcher 5 checks it.

What I can say for the choice between A and B, from my sources: with A, the security design lives in code the owner controls and can test. With B (DAB), the entity file is the whole design and Microsoft keeps the code, but a service must be hosted and requested, and the SDK side was not checked.

## 7. What must be requested for an agent to read a database

Names checked on Microsoft Learn: `CREATE USER [name] FROM EXTERNAL PROVIDER` for a managed identity or service principal; the server needs a Microsoft Entra admin set first; the person who runs it needs at least `ALTER ANY USER` and signs in as a user, not as a service principal (the page says a service principal fails with an error about pre-authorization) (READ, Learn updated 2026-10-12). New users get `CONNECT` by default; give rights to roles, not to users (READ). Roles such as `db_datareader`: not verified on this page, general knowledge (INFERENCE). Details by Researcher 4.

See the table "What must be requested" below.

## What others do

| Who | What they built | What they chose | What went wrong or changed | Kind of evidence | Link and date |
|---|---|---|---|---|---|
| Uber QueryGPT | Text-to-SQL for about 1.2 million monthly queries | Domains ("workspaces") with curated tables and SQL examples; intent, table and column-pruning agents; golden question sets | Accuracy fell as tables grew; wrong table picks; invented columns; large schemas over token limits; validation agent still planned | ONE ACCOUNT (READ) | [Uber blog](https://www.uber.com/blog/query-gpt), 2024-09-19 |
| LinkedIn SQL Bot | Chatbot for a data lake | Knowledge graph of metadata, logs, wikis, code; agent fixes syntax errors | 53% correct or close on an internal set | ONE ACCOUNT (READ abstract) | [arXiv 2507.14372](https://arxiv.org/abs/2507.14372), 2025-07-18 |
| Pinterest | Text-to-SQL with table search | Embeddings of table and query summaries in a vector store; documentation weighted up | Table hit rate 40% to 90% with documentation; later model-written docs and usage-aware ranking (secondary) | ONE ACCOUNT (SNIPPET, original unreadable) | [Pinterest Engineering](https://medium.com/pinterest-engineering/how-we-built-text-to-sql-at-pinterest-30bad30dabff), 2024-04 (not opened) |
| Swiggy Hermes | Slack text-to-SQL | Knowledge set per business unit; verified reference queries; vector search over past queries turned into questions; memory; explanation layer | V1 weak on derived metrics, no context, inconsistent; "54% to 93%" with no method given | ONE ACCOUNT (READ, secondary news) | [InfoQ](https://www.infoq.com/news/2026/01/swiggy-hermes-conversational-ai), 2026-01-02 |
| Vercel d0 | Internal data agent | Semantic layer as files; sandbox with bash; one SQL tool | 17 tools cut; 5 test questions only | VENDOR CLAIM (READ) | [Vercel](https://vercel.com/blog/we-removed-80-percent-of-our-agents-tools), 2025-12-22 |
| dbt Labs | A test of semantic layer against text-to-SQL | 11 questions, insurance dataset, 20 runs | Layer 98.2 and 100%; hop-heavy questions 0%; tested by a seller of the layer | MEASURED by its own vendor (READ) | [dbt blog](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026), 2026-04-07 |
| Supabase MCP incident | A developer's agent reading a database through MCP | Service key that bypasses row-level security | Private tokens copied into a visible ticket by hidden text in a ticket | ONE ACCOUNT (SNIPPET) | [Simon Willison](https://simonwillison.net/2025/Jul/6/supabase-mcp-lethal-trifecta), 2025-07-06 |
| Microsoft SQL MCP Server | Tool for agents on SQL databases | No NL2SQL; typed tools over configured entities | Design choice from "subtle errors" in complex generated queries | VENDOR CLAIM (READ) | [Learn](https://learn.microsoft.com/en-us/azure/data-api-builder/mcp/overview), updated 2026-05-15 |
| Vanna (open source) | Text-to-SQL library | Direct LLM tool with admin-only SQL display | Project archived 2026-03-29 | READ (GitHub page) | [GitHub](https://github.com/vanna-ai/vanna), page read 2026-12-07 |
| Snowflake, Databricks, Fabric | Hosted data agents | Semantic model or instructions plus verified queries | Snowflake claims 90%+ on its own set; Fabric notes the tool does not always follow examples | VENDOR CLAIM | [Snowflake docs](https://docs.snowflake.com/en/user-guide/views-semantic/verified-query-repository), [Fabric](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-sql-sources), 2026-09-10 for Fabric |

## What must be requested

"Listed in" refers to the two earlier reports, `知识库调研.md` and `Azure 部署调研.md`. I only grepped the first (its section 6 on requests and its sections 8 and 9). I did not read the second in full. So "new" below means "not in the first report as far as I saw, and not checked against the second".

| Item | What it is | Approach that needs it | When | Rough cost | Who usually approves (INFERENCE) | Cannot be changed later |
|---|---|---|---|---|---|---|
| Permission from the owner of each database's data | A written yes, with the purpose, the tables and the users allowed | Every approach | Before the first build | No Azure cost; time | The data owner, data governance, privacy | The scope can be narrowed later; trust is hard to win back |
| Microsoft Entra admin set on the SQL server | Needed before any Entra login works on the server | Managed identity or user identity | First build, if not set | None | Database or Azure admin | Setting can change; removing disables Entra sign-in (READ) |
| A person who can run `CREATE USER ... FROM EXTERNAL PROVIDER` | A signed-in user with `ALTER ANY USER` on the database, not a service principal | Managed identity login | First build | None | Database administrator | Name must be unique in the database; the app's identity name is used (READ) |
| Database user for the app's managed identity, read-only role, or rights only on views/schema | The agent's login | A, B (SQL MCP Server with managed identity) | First build | None | Database administrator, data owner | Can be changed any time |
| Views or a separate schema for the agent | A narrow surface of data | Every approach, best for any | First build | None, or small | Data owner | Can be changed any time |
| Network opening: firewall rule or a private endpoint | Lets the container reach the database | Every approach | First build | Firewall: none. Private endpoint: a price (not read) | Network team | Private endpoint needs a network set-up |
| Network path to a SQL Server that is not on Azure | A virtual network, VPN or ExpressRoute, or a gateway | Only if the data is on-premises | Late; long lead time | Not read | Network and security teams | Hard to change |
| Read replica or a copy of the data | A place for the agent's queries away from the main database | Heavy use or sensitive systems | Later | Not read | Database owner, finance | Tier choice may need a move |
| Entra app registration for the API, the permission to call Azure SQL as the user, and consent | Lets the app act for the signed-in user | User identity (on-behalf-of) | Only if chosen; before build, because identity teams are slow | None | Identity team (consent) | App identifiers are fixed once users depend on them |
| A database user or group for each person or team (Entra group) | Needed for row-level security by user | User identity | Later | None | Database administrator | Can change |
| Auditing on the database | Records of who read what | Any, required for sensitive data | Before real data | Storage cost, not read | Security, compliance | Can be turned on later; past reads are not recorded |
| Data classification or privacy review | Check of which columns are sensitive | Every approach | Before real data | Time | Privacy, security | None |
| A host for an MCP server (container or App Service) | Another running service | B | Only if chosen | Small (not read) | Platform team | None |
| Fabric capacity and mirroring of the database | Needed by the Fabric data agent | Hosted Fabric agent | Only if chosen | Not read | Fabric admin, finance | Capacity size can change |
| A set of golden questions with checked SQL | Test list | Every approach | Early | People time | The data owner or the team | None |

Already in the first report on knowledge sources: its line 237 mentions Azure SQL tables, and its section 6 lists three paths of requests for knowledge sources (I read only the matching lines; I did not read section 6). Everything on database access above is NEW for this round as far as I found.

## What this means for this product

Three options. The evidence favors the second for a first step. This is not a decision.

1. Fixed queries only (option 1.4). The application owns a few parameterized queries or stored procedures and gives them as tools. Cost: every new question needs new work. Needs: a read-only login on views, tools in `backend/app/agent.py`, no new service. Contract of the API: unchanged. Database: the agent's login and views. Risk of silent wrong SQL: almost none. Breadth: small.
2. Tools for exploring the mapping plus a checked, read-only `run_query` (options 1.2 with files). Knowledge files (table pages, join paths, metric definitions, checked example queries) live in the repository, found with the same two tools as the other knowledge. One new tool runs SQL on a read-only login, with a row cap, a timeout, an allow-list check, and a log. Show the SQL in the answer. Cost: careful work on the mapping files and on the checks. A small model will make errors, so a list of test questions is needed before real use. Backend: new tools, a logging table in the database. Frontend: a place to show the SQL and the table list (the stream format needs a new event type or can send it as text; Researcher 5 checks tool events). API contract: probably one new kind of event.
3. A semantic layer or the SQL MCP Server in front of the database (options 1.3 and B). Cost: someone defines the measures and entities and a service is run. Gains: no free SQL, role-aware, and user identity possible. Breadth: only what is modeled; hop-heavy questions failed in the dbt test.

The choice of identity (section 5) changes the requests the most: the application's own identity needs one database user; the user's identity needs an app registration, consent and a user for each person or group, and rules out result caching. Choose it early because identity requests are slow.

The two-tool plan of the first report ("search" and "read") still holds for the mapping files. A `run_query` tool is a third kind: it has side effects on cost and data, so it needs its own permission handling (INFERENCE; check with Researcher 5).

## What can only be learned by trying

- How a Haiku-class model does on the team's own schema, with and without mapping files, measured on a list of real questions with checked SQL.
- Where the number of tables or the length of the index makes the agent miss the right table.
- Whether the model uses the mapping files before writing SQL, or guesses.
- How slow and how costly a query cycle is (read pages, write SQL, run, correct) in tokens and seconds.
- Whether SQL MCP Server works from the SDK in the mode "empty" and with the chosen sign-in.
- Whether the data owners accept the read-only login, the views and the audit.
- How often a wrong answer looks right to the real users.

## Not found or not verified

1. No accuracy figure for Claude Haiku 5.5 or any small hosted model on SQL tasks. Only open 7B to 32B models on BIRD (READ abstract).
2. No benchmark on SQL Server or Azure SQL schemas. Spider 2.0 uses BigQuery, Snowflake, SQLite, DuckDB.
3. No measurement of "files with an index" against a search over embeddings for database mapping, except Vercel's 5 questions. No size limit.
4. The release state of SQL MCP Server: one page says "version 1.7 and later", one search summary said "preview", Microsoft's blog says DAB 2.0 is "production-ready". Not settled. Also no release date seen on the GitHub page. Added by the main agent on 2026-12-07, from a search summary only (SNIPPET): the Learn page on the tools of SQL MCP Server says that the functions of its version 2.0 are in preview and may change before general availability, and that `aggregate_records` exists from the 2.0 preview on (https://learn.microsoft.com/en-us/azure/data-api-builder/mcp/data-manipulation-language-tools). Microsoft's post that introduces SQL MCP Server is dated 2026-04-08 (https://devblogs.microsoft.com/azure-sql/introducing-sql-mcp-server).
5. I could not open the original Pinterest post and the Snowflake accuracy blog (HTTP 403), nor the PDF of arXiv 2609.04641 or the VLDB workshop paper (binary). Their numbers come from search summaries.
6. Not opened: Grab, DoorDash, Airbnb, Shopify accounts; DB-GPT and LlamaIndex SQL agents; Microsoft assistant features in Azure SQL and SSMS; Foundry database tools; Databricks and Snowflake pages beyond summaries.
7. A claim that the `MssqlMcp` sample was removed in June 2026 rests on one secondary listing. Not confirmed.
8. The full app-registration steps and whether consent needs an administrator for the Azure SQL permission were not read. Researcher 4 covers it.
9. The roles `db_datareader`, read scale-out tiers, query limits, dynamic data masking, private endpoint prices: not checked here (Researcher 4).
10. The "about 97% of wrong SQL runs clean" claim and the "about 70% less documentation work" claim at Pinterest come from secondary pages and were not traced. Not used as evidence.
11. I did not read `docs/research/reports/Azure 部署调研.md` in full, so "new" in the request table is not checked against it.
12. The date of the Pinterest follow-up (2026-03) comes from a secondary wiki page, not from Pinterest.
