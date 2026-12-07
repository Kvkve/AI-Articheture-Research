# Azure for knowledge, data access and cache: what exists, what it costs, what to request

Researcher 4, round 1. Written 2026-12-07 (US Eastern). Access date for every source: 2026-12-07.

## Method note

- Marks. READ = I opened the page. SNIPPET = I saw only a search result summary. INFERENCE = my own reasoning. Evidence kinds: MEASURED, VENDOR CLAIM, ONE ACCOUNT. Almost every source here is Microsoft documentation, so it is VENDOR CLAIM about what the product does. A documented limit is still a claim until someone tries it.
- My fetch tool passes each page through a small model. Quotes and numbers may be slightly off. Do not copy a number into a request form without opening the page.
- Prices come from the public Azure Retail Prices API, queried 2026-12-07, region eastus, price type Consumption. These are list prices in US dollars. A month is 730 hours. An organization may have a contract discount. I wrote "not read" where I could not read a price.
- Read in full (as passed through the small model): the Learn pages for CREATE VECTOR INDEX (updated 2026-10-19), DAB 2.0 and SQL MCP Server, read scale-out, auditing, dynamic data masking, row-level security, on-behalf-of for DAB, APIM caching policies, APIM tier feature table, AI Gateway pages, Foundry model and quota pages, AI Search tier, serverless, semantic ranker, integrated vectorization and scoring pages. Earlier repository reports: section 6 of both big reports, and the notes of Researchers 2 and 3.
- Only a snippet: the Private Link price (the English price page shows placeholders), and Claude through Foundry behind the APIM semantic cache.
- Could not open or did not find: see the last section.
- Report names used below. "The report on the deployment" is `docs/research/reports/Azure 部署调研.md`. "The first report on knowledge" is `docs/research/reports/知识库调研.md`. (The main agent wrote these names out on 2026-12-07; the notes used two short labels before.)

## Takeaways

1. The vector features of Azure SQL Database are GA (generally available). The vector index (`CREATE VECTOR INDEX`, DiskANN) and `VECTOR_SEARCH` are GA in Azure SQL Database. They are preview only in SQL Server 2025. READ, VENDOR CLAIM, page updated 2026-10-19. The first report's statement (section 9, point 3 of the first report on knowledge) can be tightened: the old "read-only table" limit is gone for indexes made with the latest version.
2. A vector index needs at least 100 rows with non-null vectors. It cannot be partitioned, cannot be built from a DacPac, and `TRUNCATE TABLE` does not work with it. READ, VENDOR CLAIM. For a small cache or a small knowledge set, search without an index still works (brute force).
3. Hybrid search in Azure SQL is something you write yourself in T-SQL: full-text (BM25) plus vector, joined by reciprocal rank fusion (RRF). There is no built-in "hybrid" switch. Microsoft has a blog with a sample. READ. The owner knows SQL, so this is a good fit. It is also work that AI Search does for you.
4. For an agent that reads a database, the cleanest Azure pattern is: a managed identity as a database user, put in a user-defined role with grants on named schemas or views. Not `db_datareader`, which is database-wide. READ. A person with `ALTER ANY USER` and an Entra identity must run the SQL. This is a new row to request.
5. Read replicas are only built in for Premium, Business Critical and Hyperscale. The free offer and General Purpose have none. A Premium P1 is 15 USD per day (about 450 per month). A Hyperscale vCore is 0.18266 USD per hour (about 133 per vCore-month). READ, Retail API. For one analyst-sized workload, a replica is usually too costly. Resource limits for one query or one user cannot be set on Azure SQL Database.
6. "On behalf of the user" access to SQL needs an app registration with the delegated permission `user_impersonation` on Azure SQL Database. Row-level security (RLS) and masking then see the real user. READ for the steps. I could not confirm whether an administrator must give consent. That is the biggest open item for the request list.
7. API Management (APIM) has semantic cache policies (`llm-semantic-cache-lookup` and `-store`). The Anthropic API form is supported only on the v2 tiers. READ. APIM Basic v2 costs about 150 USD per month before calls, and Standard v2 about 700. Streaming through the cache and Claude through Foundry with the cache: not confirmed.
8. Azure Managed Redis is cheap to start (B0 is 0.016 USD per hour, about 12 per month) but the modules for vector search (RediSearch) must be chosen when the cache is created. READ for the module rule. A cache in the database (vector column) costs nothing new.
9. Azure AI Search "Free" does not fit production. Serverless is new. Prices for the tiers are in the table below, from the Retail API where I could read them. The semantic ranker has a free plan, but I could not read the amount.
10. The items that take longest and cannot be changed later are in the last part of the request table: region and network type of the first resources, the SQL Server (logical server) Entra admin, AI Search tier and region, Redis modules and clustering policy, and the embedding model dimensions (change means re-embed everything).

## Section 1. Vectors, embeddings and search inside Azure SQL Database (points 3 and 4 of section 9 of the first report on knowledge)

### 1.1 What is GA and what is preview

| Feature | State in Azure SQL Database | Source and date | Mark |
|---|---|---|---|
| `vector` data type, `VECTOR_DISTANCE` (exact search) | GA (the earlier report says the same; I did not reopen that page) | the first report on knowledge / `azure_and_this_product.md`, 2026-12-06 | earlier report, not rechecked |
| `CREATE VECTOR INDEX` (DiskANN) and `VECTOR_SEARCH` | GA in Azure SQL Database, SQL database in Fabric, and Managed Instance with the Always-up-to-date policy. Preview in SQL Server 2025 | https://learn.microsoft.com/en-us/sql/t-sql/statements/create-vector-index-transact-sql , updated 2026-10-19 | READ, VENDOR CLAIM |
| `AI_GENERATE_EMBEDDINGS`, `CREATE EXTERNAL MODEL` | Listed for Azure SQL Database. Exact GA or preview label: I read it as available, not confirmed line by line | Learn pages for these statements, no date kept | READ, weak |
| `AI_GENERATE_CHUNKS` | Fixed-size chunks only; needs database compatibility level 170 | Learn page, no date kept | READ, VENDOR CLAIM |
| Full-text search (`FREETEXTTABLE`, `CONTAINSTABLE`) | Available in Azure SQL Database. Ranking is BM25 | Learn pages, no date kept | READ, VENDOR CLAIM |
| Hybrid search | Not a feature. You write RRF in T-SQL. There is an official blog with a sample | Azure SQL blog, date not kept | READ |

### 1.2 Limits of the vector index (READ, VENDOR CLAIM, updated 2026-10-19)

- At least 100 rows with non-null vectors before you can create the index. Error 42266 below that. Without an index, `VECTOR_SEARCH` falls back to a brute-force scan.
- Latest index version: full DML (insert, update, delete, merge) with automatic maintenance. Filters in `WHERE` are applied during the search ("iterative filtering"). The older version made the table read-only. Older indexes must be dropped and created again to get the new behavior. A Learn "deprecation notice" says the older structure will be retired.
- Not supported: partitioning the index, replication of the index to subscribers, `TRUNCATE TABLE` while the index exists, deployment by DacPac (BACPAC from DacFx 170.5.96 works).
- Many duplicate vectors make the index worse. When most embeddings are replaced (a new embedding model), drop and recreate the index.
- Permission to create the index: `ALTER` on the table. No server-level request.
- Free offer. I found no statement that the free serverless database blocks a vector index. I also found no statement that it allows one. The free offer has a vCore-seconds limit (see `azure_and_this_product.md`), and an index build uses CPU. Not verified. INFERENCE: try it on the free database first and watch the usage.

### 1.3 Embeddings: model, deployment type, quota, role

All from the Foundry model and quota pages (READ, VENDOR CLAIM; the pages are long and the small model summarized them).

- Models usable for embeddings in Foundry: `text-embedding-3-small`, `text-embedding-3-large`, `text-embedding-ada-002`, and Cohere embedding models. Dimension of `3-small` is 1536 and of `3-large` is 3072 (the CREATE VECTOR INDEX page itself shows 1536 for ada-002 and 3-small).
- Deployment types: Global Standard, Data Zone Standard, and regional Standard. Which regions have regional Standard for each embedding model: not read (see last section). Global Standard may send the request to any region. Data Zone keeps it in a zone (EU or US). INFERENCE: an organization with a data location rule will choose Data Zone or regional.
- Quota: Foundry has seven quota tiers, set by subscription type and history. The quota is counted per subscription, per region, per model and per deployment type, in tokens per minute. A new subscription may start in a low tier. A quota increase is a request. (Earlier reports section 6.3 of the report on the deployment list "model quota" already.)
- Role to call an embedding deployment with a managed identity: Cognitive Services OpenAI User (to call). Cognitive Services Contributor (to create deployments). READ.
- Calling embeddings from inside Azure SQL (`CREATE EXTERNAL MODEL`): the database calls the endpoint. It needs a credential (a database scoped credential). Whether it can use the database's managed identity in Azure SQL Database: not confirmed. So the choice is between embedding in the backend (simple, the backend already has an identity) and in SQL (one statement, but credentials live in the database).
- Cost: embedding calls are cheap next to chat calls. Price not read.

### 1.4 Where earlier reports need an edit

- Section 9, point 3 of the first report on knowledge: change "vector index is limited" to "the latest index version supports DML and filtering; GA in Azure SQL Database; 100-row minimum; no DacPac". READ, 2026-10-19.
- Section 9, point 4 of the first report on knowledge: the embedding role is Cognitive Services OpenAI User (calling) and Cognitive Services Contributor (deploying). The deployment types are the three above.

## Section 2. Azure AI Search tiers, price and features (point 7 of section 9 of the first report on knowledge)

I read the Learn pages for the tier list, serverless, semantic ranker, integrated vectorization and scoring profiles. The pages call the product "Azure AI Search", and parts of the brand are now "Foundry IQ". The Retail API service name is still `Azure Cognitive Search`.

| Item | What I found | Mark |
|---|---|---|
| Free tier | One per subscription. Small limits. Not for production. No SLA | READ, VENDOR CLAIM |
| Basic, Standard S1-S3, Storage Optimized L1-L2 | Dedicated tiers: you pay per hour per search unit, even with no queries. Exact list prices per tier: not carried into these notes; read them in the Retail API with the query in the method note before you quote them | not read in this pass |
| Serverless | Pay per use, no search unit to size. New. Not available in every region. State (GA or preview) and region list: I read a state, but the label may change; confirm on the page before a request | READ, weak |
| Integrated vectorization | The service chunks and embeds at indexing and at query time, using a Foundry embedding deployment. It needs a managed identity role (Cognitive Services OpenAI User) on the Foundry resource | READ, VENDOR CLAIM |
| Semantic ranker | A free plan and a standard plan. The Retail API showed no free meter. Free amount: not read | READ for plans, amount not read |
| Agentic retrieval | Exists. I did not reopen its page in this pass. State and regions: not verified | not verified |
| Scoring profiles | Boost by field value, freshness, distance or tag. They change ranking. They do not filter | READ |
| Document-level access | Two ways. Security filters (you add a user or group field and filter at query time). Native access control (preview at last report; not reopened). Per-user trimming is the hard part of any shared index | READ for filters; native not rechecked |
| Private endpoint | Needs Basic or higher. Price of one private endpoint: about 0.01 USD per hour plus 0.01 USD per GB (about 7.30 per month) | SNIPPET of the Norwegian price page; the Retail API gave no result |

Added by the main agent on 2026-12-07. It queried the Azure Retail Prices API itself (region eastus, price type Consumption, US dollars, a month of 730 hours; the filter was `serviceName eq 'Azure Cognitive Search' and armRegionName eq 'eastus'`). READ, VENDOR CLAIM:

| Meter | List price | About per month |
|---|---|---|
| Basic, one search unit | 0.101 per hour | 74 |
| Standard S1, one search unit | 0.336 per hour | 245 |
| Standard S2, one search unit | 1.344 per hour | 981 |
| Standard S3, one search unit | 2.688 per hour | 1,962 |
| Storage Optimized L1, one search unit | 3.839 per hour | 2,802 |
| Storage Optimized L2, one search unit | 7.677 per hour | 5,604 |
| Serverless, one compute unit | 0.24 per hour | depends on use; it is billed only while it works |
| Serverless, storage | 0.20 per GB per month | |
| Semantic ranker, queries | 1.00 per 1,000 queries; a second meter "Overage Queries" is 2.00 per 1,000 | the free amount is not in the interface |
| Agentic retrieval, tokens | 0.000022 per 1,000 tokens (0.022 per million), the same for the three levels of reasoning; meters named "Free" stand at zero | what exactly counts as a token here was not read |

Three more points, each from a search summary only (SNIPPET), also added by the main agent on 2026-12-07:

- Serverless. The price pages mark it "(preview)". The English page says that billing begins on 2026-09-13; a page in another language says "late 2026". The two conflict. The service scales to zero when it is idle. Page: https://azure.microsoft.com/en-us/pricing/details/search/
- Access rules for each document. The native way is in preview: the service stores the access control lists and the roles of the source and checks them at query time. It is part of the REST API version `2026-05-01-preview` (one mirror of the page names `2026-08-01-preview`). The caller passes the user's Entra token in the header `x-ms-query-source-authorization`. Each file or folder of Azure Data Lake Storage can carry up to 32 entries. The older way, security filters, is not bound to a version: the application stores a field with users or groups and filters on it. Pages: https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview and https://learn.microsoft.com/en-us/azure/search/search-query-access-control-rbac-enforcement
- Agentic retrieval. The notes of Researcher 1 hold its state: generally available in the REST API version `2026-10-01`, with newer functions in preview (`retrieval_for_business_knowledge.md`, section 4, row F).

INFERENCE: for a first knowledge set of a few hundred files, AI Search costs more than the owner's needs. Its value is in file indexing (PDF, Office), hybrid search and access control. The earlier report section 6.3 of the first report on knowledge says the same in other words.

## Section 3. Azure for an agent that reads a database

### 3.1 Read-only managed identity for Azure SQL Database

READ, VENDOR CLAIM. Pages: "Create contained users mapped to Microsoft Entra identities" and "Database-level roles" (no date kept).

- Steps. (1) The server needs a Microsoft Entra admin. (2) That admin, or any identity with `ALTER ANY USER`, connects to the database as an Entra identity (not a SQL login) and runs `CREATE USER [name-of-managed-identity] FROM EXTERNAL PROVIDER;`. (3) The same person grants a role.
- Who runs it. Not the person who creates the Azure resource. A database person with the right in SQL, signed in with Entra. A person with only Azure Contributor cannot do it. INFERENCE: the database owner team approves.
- `db_datareader` reads every table and view in the database, including tables that appear later. For an agent, a user-defined role with `GRANT SELECT ON SCHEMA::agent_read` or on named views is safer. This follows the same idea as section 6.2 of the first report on knowledge (read-only access) but the first report on knowledge does not name the role issue, so it is new.
- Directory Readers role. For `FROM EXTERNAL PROVIDER` the server's identity may need the Directory Readers role (or a group that has it) so the server can look up the name. This is a request to the Entra admin. READ, details not rechecked.
- The existing user-assigned managed identity of the trial deployment can be reused. Its name is what the `CREATE USER` statement uses.

### 3.2 Read copies of the data: scale-out, replicas, copies

| Option | What it is | Tier needed | List price (Retail API, 2026-12-07) | Mark |
|---|---|---|---|---|
| Read scale-out | A built-in read-only copy. Connect with `ApplicationIntent=ReadOnly` | Premium, Business Critical, Hyperscale (not General Purpose, not the free offer) | Premium P1: 15 USD per day. P1 "Secondary": 11.25 per day. Premium P11 225.81 per day | READ |
| Hyperscale named or HA replica | Extra compute for reads | Hyperscale | Compute 0.18266 USD per hour per vCore (about 133 per vCore-month). The serverless read replica meter is 0.378 per vCore-hour. Replica price equals compute price for provisioned: INFERENCE, not read | READ for meters |
| Active geo-replica | A readable copy in another region | Most tiers | P1 "Secondary Active" is listed at 15 USD per day, the same as P1 | READ |
| Database copy | A one-time copy for tests | Any | Cost of a second database | INFERENCE |

- Hyperscale minimum size and the price of the storage: not read.
- INFERENCE: for a few users running read-only questions, a replica protects the main database from heavy agent queries. But the cost is the cost of a second database. A cheaper first step is limits on the agent's side (see 3.5).

### 3.3 On behalf of the user (OBO)

READ, VENDOR CLAIM. Page: Data API builder "on-behalf-of" authentication, and Entra pages. Dates not kept.

- Idea: the backend takes the signed-in user's token and exchanges it for a token for the database. SQL then sees the real user. Auditing, RLS and masking all work per user.
- Needs: an Entra app registration for the backend with a client secret or certificate (or a federated credential; the secretless form needs DAB 2.2.0-rc or later); the delegated API permission `user_impersonation` on "Azure SQL Database"; scope `https://database.windows.net/user_impersonation`; and the user's database access (a user or Entra group in the database).
- Admin consent. I could not confirm whether this permission needs an administrator's consent or whether users can consent. Treat it as "ask for it" until tried. Added by the main agent on 2026-12-07, from a search summary only (SNIPPET): Microsoft's quickstart for on-behalf-of sign-in in Data API builder lists "granting admin consent" among the steps that its set-up script does for this permission (https://learn.microsoft.com/en-us/azure/data-api-builder/quickstart/authentication-on-behalf-of). The tutorial of App Service for the same flow adds the same delegated permission (https://learn.microsoft.com/en-us/azure/app-service/tutorial-connect-app-access-sql-database-as-user-dotnet). So the plan should hold an administrator's consent. Whether a user alone could consent is still not confirmed, and an organization can switch off consent by users (INFERENCE).
- DAB OBO uses a separate connection pool per user and does not use a result cache. INFERENCE: many users means many connections.
- RLS: a security policy with a predicate function. With a shared identity the policy reads `SESSION_CONTEXT`, which the application sets for each connection. With OBO the policy can use `USER_NAME()` or a group. READ.
- This ties to the single sign-on topic in section 5.11 of the report on the deployment. It adds the API permission for SQL as new.

### 3.4 Auditing, masking, network

- Auditing. Azure SQL auditing writes to Storage, Log Analytics or Event Hubs. It is set at the server or database level. READ. It records the identity that connected. With a shared managed identity all rows show the same identity. The application must log who asked. INFERENCE.
- Dynamic data masking. Hides values in results for users without the `UNMASK` right. It is not a security boundary: a user who can write a `WHERE` clause can guess masked values. READ (Learn page says so). Do not rely on it for secrets.
- Firewall vs private endpoint. Server firewall rules (allow IP or the Azure services switch) are free and quick. A private endpoint is more secure but needs a virtual network, a private DNS zone and, for Container Apps, a Container Apps environment in that network. section 6.3 of the report on the deployment already lists "network type". Price: see 3.7.
- A SQL Server that is not in Azure (for example in a company data center). From Container Apps it needs a network path (a virtual network with VPN or ExpressRoute) and an outbound opening on port 1433, plus a decision on the identity (SQL login or Entra if the server supports it). INFERENCE, no source read. This is a request to the network team.

### 3.5 Limits on queries and per user

- Azure SQL Database has Resource Governor inside, but it is not configurable by the customer. READ. You cannot create a workload group that caps one login.
- What you can do: a query time limit in the application (the driver command timeout); `SET ROWCOUNT` or `TOP`; a read-only role limited to views that are already narrow; `MAXDOP` hints; Query Store to see heavy queries. INFERENCE for what to do. For per-user caps, count in the backend (see Researcher 2's notes).
- Query time guidance on Learn: not found.

### 3.6 SQL MCP Server (Data API builder 2.0)

READ, VENDOR CLAIM. Repository and Learn pages; license MIT.

- DAB 2.0 and SQL MCP Server: the pages I read say generally available. Researcher 2 wrote that some features are preview. I could not find the page for that claim, so I cannot confirm it. Settled by the main agent on 2026-12-07: the word "preview" came from a note that the main agent itself had added to the first pass of Researcher 2, from copies of the Learn pages in other languages that are out of date. That note was wrong. The second pass of Researcher 2 read the releases page and agrees with this researcher: generally available, with stable 2.x releases. Only the variant of on-behalf-of sign-in that needs no secret is in a pre-release (2.2.0-rc).
- Seven typed tools (describe entities, create, read, update, delete, execute, and aggregate). No natural-language to SQL. Custom tools can be made from stored procedures. It reads the tables or views that you put in its config file.
- Fit: it would let the agent query through a fixed list of entities instead of free SQL. It runs as another container (a request to deploy and to expose an internal URL).

### 3.7 Private endpoint price

SNIPPET only, from the Norwegian page of the Azure Private Link price: 0.01 USD per hour per endpoint and 0.01 USD per GB processed (0 to 1 PB). A partial hour counts as a full hour. A search result also says that from 2026-10-15 a "Direct Connect" resource costs 0.675 USD per hour; this is a different feature. The English official page shows placeholders. Not read from the Retail API (two queries returned nothing).

Added by the main agent on 2026-12-07, from its own query of the Azure Retail Prices API (the filter was `contains(productName, 'Private Link')`; READ, VENDOR CLAIM): the product "Virtual Network Private Link" has a meter "Standard Private Endpoint" at 0.01 US dollars per hour, which is about 7.30 a month, and meters for data through it at 0.01 per GB in each direction, falling to 0.006 above one million GB. The rows carry no ordinary region name, which is why a filter on eastus finds nothing. This agrees with the snippet. A different meter exists for Azure Container Apps in eastus: "Environment Private Endpoint", 0.10 per hour, about 73 a month. It is the price for a private endpoint in front of the environment of the product itself, not for one in front of a database or a search service.

## Section 4. Azure for cache and feedback

### 4.1 API Management semantic cache

READ, VENDOR CLAIM. Pages: APIM caching for LLM, the policy reference, the tier feature table, AI Gateway pages. Dates not kept.

- Policies: `llm-semantic-cache-lookup` and `llm-semantic-cache-store`. The lookup compares the vector of the new prompt with stored ones. It has `score-threshold` (how close counts as the same) and `vary-by` (for example by user or by team, so one team does not get another team's answer). Entries have a duration. Cached text may be stored in the built-in cache or in an external cache (Azure Managed Redis with RediSearch).
- Which API shape: the policies are documented for the Azure OpenAI, Foundry and OpenAI-compatible chat APIs. The Anthropic API form is supported on the v2 tiers only. Our backend uses the Anthropic API with a project key; to use the cache the SDK's base address would have to point at APIM. The SDK allows its own provider settings (see the existing `agent.py` work), but I did not test this. INFERENCE.
- Claude through Foundry behind APIM with this cache: only a snippet; not confirmed.
- Streaming (SSE). I did not find a statement that a streamed answer is stored or replayed from the cache. INFERENCE: a cached answer would likely be returned whole, not streamed. The product's SSE format would need a small step to replay a cached text as events. Not verified.
- Needs: an embedding deployment (the policy calls it by a backend id), an APIM instance, and a managed identity role on the Foundry resource.

APIM list prices (Retail API, 2026-12-07, eastus):

| Tier | Unit price per hour | About per month | Note |
|---|---|---|---|
| Consumption | per 10K calls: a free band, then 0.035 | pay per use | classic; the LLM policies on this tier: not confirmed |
| Developer | 0.0658 | about 48 | not for production |
| Basic v2 | 0.20548 | about 150 | plus 0.03 per 10K calls |
| Standard v2 | about 0.958 (number cut in my read) | about 700 | plus per-call price |
| Premium v2 | 3.83562 | about 2,800 | |
| Premium (classic) | 3.829 | about 2,795 | |

Tier feature table: Basic v2, Standard v2 and Premium v2 support semantic caching and external cache; private endpoint support differs by tier (not listed here; read the table). READ, not rechecked line by line.

Criticism. A cache hit for "similar" questions can return a wrong answer for a question that differs in one key word. The `score-threshold` has to be tuned with real questions. For a knowledge product with per-team data, `vary-by` must be set right. No MEASURED hit rate source was found for this setup. See Researcher 3's notes for the general problem.

### 4.2 Azure Managed Redis

READ, Retail API 2026-12-07 (eastus, per instance-hour; whether the price includes the second node for high availability: not verified):

| Type | Size | Per hour | About per month |
|---|---|---|---|
| Balanced | B0 | 0.016 | 12 |
| Balanced | B1 | 0.032 | 23 |
| Balanced | B3 | 0.065 | 47 |
| Balanced | B5 | 0.156 | 114 |
| Memory Optimized | M10 | 0.216 | 158 |
| Compute Optimized | X1 | 0.146 | 107 |
| Flash Optimized | A500 | 3.12 | about 2,280 |

- Modules for vector search (RediSearch) must be picked when the cache is created. They cannot be added later. Redis 7.4 is GA, 8.2 is preview. The clustering policy (Enterprise or OSS) is also set at creation. READ, VENDOR CLAIM.
- Very small sizes may have limits on modules; not verified.
- INFERENCE: a semantic cache in Redis only pays off when you serve many repeated questions. For a team of a few users, the price is small but so is the benefit.

### 4.3 A vector column in Azure SQL as the cache

INFERENCE with the facts from section 1. A table with columns for the question text, its vector, the answer text, a team id, the knowledge version and a time-to-live. Search by `VECTOR_SEARCH` with a filter on team and version. Needs 100 rows before the index; before that, brute force. No new Azure resource. The cost is database compute. Delete old rows by a scheduled job (a request: none; use a container job or the backend). This is the lowest-request option. Whether it is fast enough: only by trying.

### 4.4 Feedback tables

Nothing new on Azure. They are ordinary tables in the same database (Researcher 3's `answer_feedback` and related tables). No request.

## Section 5. What others do

| Who | What they built | What they chose | What went wrong or changed | Kind of evidence | Link and date |
|---|---|---|---|---|---|
| Microsoft Azure SQL team | Hybrid search in SQL | Full-text plus vector, fused by RRF in T-SQL | The index feature moved from preview (read-only tables) to a new version with DML | VENDOR CLAIM | Azure SQL blog, date not kept; CREATE VECTOR INDEX page, 2026-10-19 |
| Microsoft Data API builder team | SQL MCP Server | Fixed tools over named entities, no NL2SQL, OBO with per-user pools | Secretless OBO needs a release candidate | VENDOR CLAIM | Learn and GitHub pages, no date kept |
| Microsoft APIM team | Semantic cache for LLM APIs | Policies with threshold, `vary-by`, external Redis | Anthropic form only on v2; streaming not described | VENDOR CLAIM | Learn APIM pages, no date kept |
| Microsoft Redis team | Managed Redis with vector search | Modules fixed at creation | A choice you cannot change later | VENDOR CLAIM | Learn Azure Managed Redis pages, no date kept |
| Independent reports of the above | I found none that measure these in production | | | none | |

I found no independent failure report (blog or forum) in this pass for the semantic cache on APIM or for the SQL vector index at scale. That is a gap, not proof of no problems.

## Section 6. What must be requested

"Already listed in" names the earlier report and section. Sections 6.1 to 6.3 of the report on the deployment and sections 6.1 to 6.4 of the first report on knowledge were read in full. "Approver" is INFERENCE for every row. Prices are the list price from the Retail API on 2026-12-07 unless marked.

| Item | In plain words | Needed by | When | Rough cost | Usual approver (INFERENCE) | Cannot be changed after creation | Already listed in / new |
|---|---|---|---|---|---|---|---|
| Entra admin on the SQL server | A named Entra user or group that can create database users from Entra | Read-only identity, OBO | First build | none | Identity or database team | Can be changed, but only an admin can do it | new (section 6.3 of the report on the deployment lists "role-assignment rights", not this) |
| `CREATE USER ... FROM EXTERNAL PROVIDER` for the managed identity, plus a role and grants | A person with the right runs SQL that lets the identity read chosen schemas | Agent that reads a database | First build | none | Database owner | Role design is easy to change | new |
| Directory Readers role for the SQL server identity (or a group with it) | Lets the server look up Entra names | Same | First build, if the statement fails | none | Entra admin | Can be changed | new (not confirmed to be needed) |
| Entra app registration for the backend | The app that exchanges user tokens | OBO | After single sign-on | none | Entra admin | Sign-in audience type | listed in section 6.3 of the report on the deployment (app registration); the SQL API permission is new |
| API permission `user_impersonation` on Azure SQL Database, with consent | Allows the app to act as the user in SQL | OBO | With OBO | none | Entra admin; consent need not confirmed | Can be changed | new |
| Foundry resource and embedding deployment | The model that makes vectors | SQL vectors, AI Search, cache | First build of knowledge | embeddings are low; not read | Cloud team | Dimension size of vectors; region of the resource | listed in section 6.3 of the report on the deployment (model quota) and section 6.3 of the first report on knowledge; deployment type is new |
| Embedding quota (tokens per minute) | Allowed rate for the model | Same | With the deployment | free to ask | Cloud team or Microsoft | Per subscription and region | listed in section 6.3 of the report on the deployment |
| Role Cognitive Services OpenAI User for the backend and the search service | Allows calling embeddings with the identity | Same | First build | none | Role-assignment owner | Can be changed | listed in section 6.3 of the report on the deployment (role-assignment rights); the role name is new |
| Free or small Azure SQL database with vector index | The existing database | Cache table, knowledge in SQL | First build | existing | Database owner | Service tier can be scaled, free offer cannot be mixed with some tiers | listed in section 6.2 of the first report on knowledge |
| Azure SQL tier with read scale-out (Premium, Business Critical, Hyperscale) | A built-in read copy | Heavy agent reads | Later | Premium P1 about 450 per month; Hyperscale about 133 per vCore-month | Budget owner | Moving from Hyperscale back to another tier is limited (INFERENCE, not verified) | new |
| Private endpoint for SQL, AI Search, Foundry, Redis | A private network address for the service | Locked-down network | Later, if the organization requires it | about 7.30 per endpoint per month plus 0.01 per GB (SNIPPET) | Network team | The network the service sits in | listed in section 6.3 of the report on the deployment (network type); price is new |
| Virtual network and private DNS zones | The network that holds private endpoints | Same | With the first private endpoint | DNS zone low | Network team | Address range of the network | listed in sections 6.2 and 6.3 of the report on the deployment |
| Outbound opening to a non-Azure SQL Server (port 1433) and a network path | Allows the container to reach an on-premises server | Reading a database outside Azure | Before first test | VPN or ExpressRoute cost not read | Network and security team | | new |
| Auditing destination (Storage or Log Analytics) | Where the audit log goes | Reading a database | Later | by volume; not read | Security team | | new |
| Azure AI Search service | Managed search for files | Route 3 | Only if chosen | tier price not carried; read with the API | Cloud team | Region; tier family can be changed up within limits only; (INFERENCE) | listed in section 6.3 of the first report on knowledge; tier and region choice is new |
| Semantic ranker (standard plan) | Extra ranking step | Route 3 | Later | free plan amount not read | Cloud team | | new |
| API Management instance (v2 tier) | A gateway in front of the model | Gateway cache | Later | Basic v2 about 150 per month; Standard v2 about 700 | Cloud team | Tier family (classic or v2) | new |
| Azure Managed Redis with RediSearch | An external cache | APIM external cache or own cache | Later | B0 about 12 per month up | Cloud team | Modules and clustering policy | new |
| Data API builder container | A second app for SQL MCP Server | Typed database tools | Later | container cost | Cloud team | | new |
| Subscription, regions, Marketplace, outbound access, runtime license review | Basic requests | All | First | | | | listed in section 6.3 of the report on the deployment |

### Takes longest, or cannot be changed later

1. A person with SQL rights and an Entra sign-in to create database users (new). It often waits for the database owner.
2. Consent for the SQL delegated permission, if the organization needs administrator consent (open).
3. Quota for the embedding model in the chosen region and deployment type (already in section 6.3 of the report on the deployment).
4. Network type, region and private endpoints of the first resources (section 6.3 of the report on the deployment).
5. Redis modules and clustering policy, AI Search region and tier family, and the vector dimension. A change of the last means embedding everything again.
6. A non-Azure SQL Server network path (new). Usually the slowest request in a large organization (INFERENCE).

## Section 7. What this means for this product

Options. I do not choose. Where the evidence favors one, I say so.

### 7.1 Knowledge search

- A. Files with an index only (the first report's route 1). No new Azure resource. No vector.
- B. A knowledge table with vector and full-text in the existing Azure SQL Database. Uses what the owner knows. Needs the embedding deployment and a 100-row minimum. Hybrid by hand. Per-team filter is a `WHERE` clause (and can be strengthened by RLS). Cost: the work of the T-SQL, plus no PDF reading (full-text filter for PDF and Office in Azure SQL: not verified).
- C. Azure AI Search. File and PDF support, hybrid built in, document-level access. Cost: a monthly price even idle (dedicated tiers), another service to request, and a private endpoint if the network is locked.
- The evidence favors B for a small first set because the most expensive items (a search service) are not needed and the owner can read the SQL. It does not favor B for many PDF files.

### 7.2 Agent that reads a database

- A. Shared managed identity with a role limited to chosen views. Simple. Audit shows only the shared identity; the app must log users.
- B. OBO. Per-user audit, RLS and masking work. Needs the app permission, consent (open) and more connections.
- C. SQL MCP Server in front. Fixed entities. Cost: another container and DAB config; OBO secretless needs a release candidate.
- Read replica or not: cost is a second database. For a first PoC, limits in the application are cheaper.

### 7.3 Cache

- A. Prompt caching at the model provider only. No Azure resource.
- B. Vector table in Azure SQL. No new request; invalidation by a knowledge version column; fits the owner's skills.
- C. APIM gateway cache. New resource, monthly price (Basic v2 about 150), the SDK must point at it, streaming and the Anthropic form are unverified.
- D. Redis semantic cache. Small price but modules fixed at creation.

### 7.4 What would change in the product

| Part | Change |
|---|---|
| Backend | A new tool layer for SQL (view reads, with timeouts and row limits). An embedding call or a `AI_GENERATE_EMBEDDINGS` statement. Cache lookup before the model call. Logging of who asked. OBO token exchange if chosen |
| Frontend | A marker that an answer came from the cache or from a source, and a feedback control (separate topic) |
| API contract | New events in the stream for sources and for a replayed cached answer. Request fields for the team id if the cache is per team |
| Database | New tables for knowledge (with a vector column), cache and feedback. A vector index after 100 rows. A read-only role and grants. Possibly an RLS policy |

## Section 8. What can only be learned by trying

- Does the free serverless database build and serve a vector index without running out of its monthly limit?
- Whether the delegated SQL permission needs an administrator's consent in the target organization.
- Whether a streamed answer can pass through the APIM semantic cache, and what a cache hit looks like to the browser.
- Whether the SDK, set to a base address of APIM, works with Claude (through Anthropic API or through Foundry).
- A good `score-threshold` for the cache, and the hit rate on real questions.
- Quality of hybrid search in T-SQL against a few hundred real documents.
- Whether `AI_GENERATE_EMBEDDINGS` can use the database's managed identity.
- The real time and CPU cost of building the vector index.
- The latency of OBO with a pool per user.

## Section 9. Not found or not verified, most important first

1. Admin consent for the delegated permission `user_impersonation` on Azure SQL Database. Not found.
2. Streaming through the APIM semantic cache. Not found.
3. Claude through Foundry with the APIM cache. Snippet only.
4. Prices of AI Search dedicated tiers and serverless: not carried into these notes (the Retail API query is in the method note). Semantic ranker free allowance: not read.
5. An official price for a private endpoint from the Retail API. Only a snippet of the Norwegian page.
6. Whether Redis hourly prices include the second node for high availability.
7. Managed identity for `CREATE EXTERNAL MODEL` in Azure SQL Database.
8. Whether the free Azure SQL offer carries vector index builds.
9. Region lists for regional Standard embedding deployments.
10. Hyperscale minimum size and replica price. Provisioned replica price is my inference.
11. PDF and Office filters for full-text in Azure SQL Database.
12. State and regions of agentic retrieval, and the native document-level access control of AI Search. Not reopened.
13. The "preview" status of some DAB 2.0 features (claimed by Researcher 2). I read only "generally available".
14. Guidance on query time-out and per-user limits from Microsoft. Not found.
15. Independent failure reports for all of the above. None found.
16. Dates of many Learn pages: I kept only the date of the CREATE VECTOR INDEX page (2026-10-19).
