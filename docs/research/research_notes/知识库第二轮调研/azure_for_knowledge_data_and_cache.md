# Azure for knowledge, data access and cache: what exists, what it costs, what to request

Researcher 4, round 1. First pass written 2026-12-07 (US Eastern). Second pass written 2026-12-07 (US Eastern). Access date for every source: 2026-12-07.

## Method note

- Marks. READ = I opened the page. SNIPPET = I saw only a search result summary. INFERENCE = my own reasoning. Evidence kinds: MEASURED, VENDOR CLAIM, ONE ACCOUNT. Almost every source here is Microsoft documentation, so it is VENDOR CLAIM about what the product does. A documented limit is still a claim until someone tries it.
- My fetch tool passes each page through a small model. Quotes and numbers may be slightly off. Do not copy a number into a request form without opening the page.
- Prices come from the public Azure Retail Prices API, queried 2026-12-07, region eastus, price type Consumption. These are list prices in US dollars. A month is 730 hours. An organization may have a contract discount. I wrote "not read" where I could not read a price.
- The section "Sources" at the end lists every page with its address, its "last updated" date as the page shows it, and READ or SNIPPET. In the text I use the short names of the pages. A date written "not kept" means that I opened the page in the first pass and did not write the date down.
- Second pass (same day). I added the section "Sources". I read the pages again where the first pass named a page without an address or a date. I took up the open points: consent for the SQL permission, the free offer, full-text search, the AI functions, hybrid search, the gateway and streaming, Redis, embedding regions and prices, and agentic retrieval. A line marked "Second pass" is new or corrected. A request row marked "CHANGED in second pass" changed.
- Only a snippet: the Private Link price (the English price page shows placeholders; the main agent later read it from the Retail API, see 3.7), and Claude through Foundry behind the APIM semantic cache.
- Could not open or did not find: see the last section. One page gave HTTP 404: https://learn.microsoft.com/en-us/azure/api-management/anthropic-api (I guessed that address; it may not exist).
- Report names used below. "The report on the deployment" is `docs/research/reports/Azure 部署调研.md`. "The first report on knowledge" is `docs/research/reports/知识库调研.md`. (The main agent wrote these names out on 2026-12-07; the notes used two short labels before.)
- Words used below, in plain terms (added by the main agent). GA: generally available, the state after a preview. APIM: Azure API Management. DAB: Data API builder, Microsoft's open-source program that puts an API in front of a database. OBO: "on behalf of", the sign-in flow in which the backend acts with the rights of the signed-in user. RLS: row-level security. RRF: reciprocal rank fusion, a way to join two ranked lists. BM25: the usual score of a search by words. SSE: Server-Sent Events, the way the product streams an answer. DML: the statements that change rows (insert, update, delete, merge). ACL: access control list, the list of who may read a file. RBAC: role-based access control. ADLS: Azure Data Lake Storage. NL2SQL: a model writes SQL from a question. LLM: large language model. DacPac: a file that carries the schema of a database for a deployment. DiskANN: the method of the vector index. vCore: one virtual processor core, the unit of the price of a database.

## Takeaways

1. The vector features of Azure SQL Database are GA (generally available). The vector index (`CREATE VECTOR INDEX`, DiskANN) and `VECTOR_SEARCH` are GA in Azure SQL Database. They are preview only in SQL Server 2025. READ, VENDOR CLAIM, page updated 2026-10-19. The first report's statement (section 9, point 3 of the first report on knowledge) can be tightened: the old "read-only table" limit is gone for indexes made with the latest version.
2. A vector index needs at least 100 rows with non-null vectors. It cannot be partitioned, cannot be built from a DacPac, and `TRUNCATE TABLE` does not work with it. READ, VENDOR CLAIM. For a small cache or a small knowledge set, search without an index still works (brute force).
3. Hybrid search in Azure SQL is something you write yourself in T-SQL: full-text (BM25) plus vector, joined by reciprocal rank fusion (RRF). There is no built-in "hybrid" switch. Second pass: the official post is "Enhancing Search Capabilities in SQL Server and Azure SQL with Hybrid Search and RRF Re-Ranking", 2025-04-07, with the sample `07-hybrid-search.sql` (see Sources). READ. The owner knows SQL, so this is a good fit. It is also work that AI Search does for you.
4. For an agent that reads a database, the cleanest Azure pattern is: a managed identity as a database user, put in a user-defined role with grants on named schemas or views. Not `db_datareader`, which is database-wide. READ. A person with `ALTER ANY USER` and an Entra identity must run the SQL. This is a new row to request.
5. Read replicas are only built in for Premium, Business Critical and Hyperscale. The free offer and General Purpose have none. A Premium P1 is 15 USD per day (about 450 per month). A Hyperscale vCore is 0.18266 USD per hour (about 133 per vCore-month). READ, Retail API. For one analyst-sized workload, a replica is usually too costly. Resource limits for one query or one user cannot be set on Azure SQL Database.
6. "On behalf of the user" access to SQL needs an app registration with the delegated permission `user_impersonation` on Azure SQL Database. Row-level security (RLS) and masking then see the real user. READ for the steps. Second pass: Microsoft's own sample script for this flow grants administrator consent, and the prerequisites say that the person needs the right to do so. The App Service tutorial shows no consent step. No page says whether this permission is flagged "admin consent required". So the plan should ask for administrator consent. READ, see 3.3.
7. API Management (APIM) has semantic cache policies (`llm-semantic-cache-lookup` and `-store`). Second pass: the pages say "All API Management tiers", but the Anthropic Messages form is "currently supported in API Management v2 tiers". The cache needs an external Azure Managed Redis with the search module. The streaming guide says to turn response caching off for server-sent events. No page says that a streamed answer is stored. APIM Basic v2 costs about 150 USD per month before calls, and Standard v2 about 700. READ.
8. Azure Managed Redis is cheap to start (B0 is 0.016 USD per hour, about 12 per month) but the modules for vector search (RediSearch) must be chosen when the cache is created. Second pass: high availability is on by default and disabling it lowers the price. Whether the Retail API hourly price is the high-availability price is not stated. A cache in the database (vector column) costs nothing new.
9. Azure AI Search "Free" does not fit production. Serverless billing began on 2026-09-13. The semantic ranker free plan is 1,000 requests a month and agentic retrieval has 50 million free tokens a month (price page, read through my tool; no date on the page). Native document-level access control is GA for several sources in REST version 2026-10-01.
10. The items that take longest and cannot be changed later are in the last part of the request table: region and network type of the first resources, the SQL Server (logical server) Entra admin, AI Search tier and region, Redis modules and clustering policy, and the embedding model dimensions (change means re-embed everything).

## Section 1. Vectors, embeddings and search inside Azure SQL Database (points 3 and 4 of section 9 of the first report on knowledge)

### 1.1 What is GA and what is preview

| Feature | State in Azure SQL Database | Source and date | Mark |
|---|---|---|---|
| `vector` data type, `VECTOR_DISTANCE` (exact search) | GA (the earlier report says the same; I did not reopen that page) | the first report on knowledge / `azure_and_this_product.md`, 2026-12-06 | earlier report, not rechecked |
| `CREATE VECTOR INDEX` (DiskANN) and `VECTOR_SEARCH` | GA in Azure SQL Database, SQL database in Fabric, and Managed Instance with the Always-up-to-date policy. Preview in SQL Server 2025 | CREATE VECTOR INDEX page, updated 2026-10-19 | READ, VENDOR CLAIM |
| `AI_GENERATE_EMBEDDINGS`, `CREATE EXTERNAL MODEL` | Second pass: both pages carry the "Applies to" mark for Azure SQL Database and no preview note. The pages call out the preview state only for local ONNX runtime features of SQL Server 2025. So: available, and I found no preview label for Azure SQL Database. On Azure SQL Database, `external rest endpoint enabled` is on by default (page says so) | AI_GENERATE_EMBEDDINGS and CREATE EXTERNAL MODEL pages, updated 2026-10-19 | READ, VENDOR CLAIM |
| `AI_GENERATE_CHUNKS` | Fixed-size chunks only; needs database compatibility level 170 | AI_GENERATE_CHUNKS page, updated 2026-10-19 | READ, VENDOR CLAIM |
| Full-text search (`FREETEXTTABLE`, `CONTAINSTABLE`) | Available in Azure SQL Database ("Applies to" mark). Ranking is BM25. More than 50 languages (list in `sys.fulltext_languages`). See 1.5 for file types and thesaurus | Full-text search page, updated 2026-10-19 | READ, VENDOR CLAIM |
| Hybrid search | Not a feature. You write RRF in T-SQL. Official post and sample: see Sources | Azure SQL blog posts of 2025-04-07 and 2026-08-18 | READ |

### 1.2 Limits of the vector index (READ, VENDOR CLAIM, updated 2026-10-19)

- At least 100 rows with non-null vectors before you can create the index. Error 42266 below that. Without an index, `VECTOR_SEARCH` falls back to a brute-force scan.
- Latest index version: full DML (insert, update, delete, merge) with automatic maintenance. Filters in `WHERE` are applied during the search ("iterative filtering"). The older version made the table read-only. Older indexes must be dropped and created again to get the new behavior. A Learn "deprecation notice" says the older structure will be retired.
- Not supported: partitioning the index, replication of the index to subscribers, `TRUNCATE TABLE` while the index exists, deployment by DacPac (BACPAC from DacFx 170.5.96 works).
- Many duplicate vectors make the index worse. When most embeddings are replaced (a new embedding model), drop and recreate the index.
- Permission to create the index: `ALTER` on the table. No server-level request.
- Free offer (second pass, READ, Free tier page and Free tier FAQ, both updated 2026-11-18). Allowance each month for each database: 100,000 vCore seconds, 32 GB of data, 32 GB of backup storage. Up to 10 free databases for each subscription. Only for a new database; you cannot convert or restore an existing one. No SLA. It is General Purpose serverless. It pauses after 15 minutes without activity, and that delay cannot be changed. With "auto-pause until next month" the database is limited to 4 vCores and 32 GB; long-term backup retention is not available, point-in-time restore is limited to seven days, backup storage is locally redundant. Data Sync, Elastic Jobs and DNS aliases are not available. A free database cannot be in an elastic pool or a failover group. The page lists "explore vector similarity search" as a use, and says "model hosting and inference aren't included". It says "feature and configuration restrictions apply" and does not name the vector index among them. So: the vector type and search are allowed; whether an index build fits inside 100,000 vCore seconds: not stated. Try it on the free database and watch the "Free amount remaining" metric.

### 1.3 Embeddings: model, deployment type, quota, role

All from the Foundry model, region and quota pages (READ, VENDOR CLAIM; the pages are long and the small model summarized them).

- Models usable for embeddings in Foundry: `text-embedding-3-small`, `text-embedding-3-large`, `text-embedding-ada-002`, and Cohere embedding models. Dimension of `3-small` is 1536 and of `3-large` is 3072 (the CREATE VECTOR INDEX page itself shows 1536 for ada-002 and 3-small). The page says you cannot upgrade between embedding models: to move from ada-002 to 3-large, you must make new embeddings. The third generation models accept a `dimensions` setting that makes the vector smaller.
- Deployment types: Global Standard, Data Zone Standard, and regional ("Standard/Regional"). Global Standard may send the request to any region. Data Zone keeps it in a zone (US, EU or Asia Pacific): "data processed anywhere within the US". INFERENCE: an organization with a data location rule will choose Data Zone or regional.
- Where to read regions (second pass). The page "Region availability for Foundry Models sold by Azure" (updated 2026-10-19) has one table for each deployment type, with a tab for the Americas. For the United States regions it shows:
  - Data Zone Standard, US table (columns central, east, east 2, north central, south central, west, west 3 US): `text-embedding-3-small` and `text-embedding-3-large` are marked available in all seven.
  - Standard/Regional, Americas table: `text-embedding-3-large` in Canada East, East US, East US 2 and West US 3 only. `text-embedding-3-small` in Canada East, East US, East US 2 and West US only. Not in Central US, North Central US or South Central US for either model. (Note: West US has `3-small` but not `3-large`; West US 3 has `3-large` but not `3-small`.)
  - Global Standard: many regions; I did not copy the list.
- List price for one million tokens (second pass, Retail API, 2026-12-07, eastus, service "Foundry Models", product "Azure OpenAI", price per 1,000 tokens in the API): `text-embedding-3-small` global 0.00002 per 1K, so 0.02 USD per million; regional 0.000022 per 1K, so 0.022 per million. `text-embedding-3-large` global 0.00013 per 1K, so 0.13 per million; regional 0.000143 per 1K, so 0.143 per million. No Data Zone meter was listed. READ, VENDOR CLAIM. One short chunk of 500 tokens costs about 0.00001 USD with 3-small, so embedding is small money next to chat.
- Quota: Foundry has seven quota tiers, set by subscription type and history. The quota is counted per subscription, per region, per model and per deployment type, in tokens per minute. A new subscription may start in a low tier. A quota increase is a request. (Section 6.3 of the report on the deployment lists "model quota" already.)
- Role to call an embedding deployment with a managed identity: Cognitive Services OpenAI User (to call). Cognitive Services Contributor (to create deployments). READ.
- Calling embeddings from inside Azure SQL (`CREATE EXTERNAL MODEL`), second pass: the database calls the endpoint. It needs a database master key and a database scoped credential. The page shows two credential forms: an API key in `HTTPEndpointHeaders` (`{"api-key": ...}`), and `IDENTITY = 'Managed Identity'`. The managed identity example is written for SQL Server 2025 connected to Azure Arc ("applies to SQL Server Azure Arc and Azure VM deployments") and needs `allow server scoped db credentials`. The pages give no managed identity example for Azure SQL Database. So: for Azure SQL Database, only the API key form is shown. Whether the database's own managed identity can be used: not confirmed. The credential name must be the URL of the endpoint (rules on the page). To use a model a principal needs `GRANT EXECUTE ON EXTERNAL MODEL::name`, and to create it `CREATE EXTERNAL MODEL`. So the choice is between embedding in the backend (simple, the backend already has an identity) and in SQL (one statement, but a key lives in the database).

### 1.4 Where earlier reports need an edit

- Section 9, point 3 of the first report on knowledge: change "vector index is limited" to "the latest index version supports DML and filtering; GA in Azure SQL Database; 100-row minimum; no DacPac". READ, 2026-10-19.
- Section 9, point 4 of the first report on knowledge: the embedding role is Cognitive Services OpenAI User (calling) and Cognitive Services Contributor (deploying). The deployment types are the three above.

### 1.5 Full-text search: files, languages, thesaurus (second pass)

READ, VENDOR CLAIM. Pages: Full-text search, Configure and manage filters, Configure and manage thesaurus files (all updated 2026-10-19).

- Languages. "More than 50 diverse languages, such as English, Spanish, Chinese, Japanese, Arabic, Bangla, and Hindi". The full list is in the view `sys.fulltext_languages`. Each indexed column has one language.
- Column types. A full-text index may use `char`, `varchar`, `nchar`, `nvarchar`, `text`, `ntext`, `image`, `xml` and `varbinary(max)`. For `varbinary(max)`, `image` or `xml` you must give a "type column" that holds the file extension (`.doc`, `.pdf`, `.xls`). So the design allows files stored in the table, not only text columns.
- Which file types. The filters page applies to Azure SQL Database, but it describes the filters by SQL Server version, not by Azure product. Version 1 (SQL Server 2022 and earlier): built-in filters cover plain text, HTML and XML; Office and other formats need filters installed on the operating system or the Office Filter Pack. Version 2 (SQL Server 2025 and later): built-in filters cover Microsoft Office, OpenDocument, OneNote, Outlook, HTML and XML. PDF is named only as an example of an extension, not in either list of built-in filters. The page does not say which version Azure SQL Database runs. You can query `sys.fulltext_document_types` to see what is installed. So: indexing the text inside PDF files in Azure SQL Database is NOT confirmed. Office files: confirmed only for version 2, and I do not know that Azure SQL Database uses version 2. A customer cannot install filters in a managed service (INFERENCE).
- Thesaurus. The overview page lists thesaurus matching (`FORMSOF(THESAURUS, ...)`) as a feature and says "Thesaurus files: The Database Engine also installs a thesaurus file for each full-text language, and a global thesaurus file. The installed thesaurus files are empty." The how-to page for editing the files carries the "Applies to" mark for SQL Server only, not Azure SQL Database. It says the files are XML files in the `FTDATA` folder on the server, that only system administrators can edit them, and that you load them with `sp_fulltext_load_thesaurus_file`. In Azure SQL Database a customer has no file system and no sysadmin right (INFERENCE). So: a custom thesaurus in Azure SQL Database is NOT confirmed, and probably not possible. This agrees with Researcher 1's doubt. A workaround that stays in SQL (INFERENCE): keep a synonym table and expand the query terms in the backend before the full-text call.
- A server with full-text search in the cloud service has no `fdhost` to manage; Microsoft runs it. The page does not give limits on index size for Azure SQL Database.

## Section 2. Azure AI Search tiers, price and features (point 7 of section 9 of the first report on knowledge)

I read the Learn pages for the tier list, serverless, semantic ranker, integrated vectorization and scoring profiles. The pages call the product "Azure AI Search", and parts of the brand are now "Foundry IQ". The Retail API service name is still `Azure Cognitive Search`.

| Item | What I found | Mark |
|---|---|---|
| Free tier | One per subscription. Small limits. Not for production. No SLA. Shared across tenants, may be deleted after a time of inactivity; no private endpoint, no IP firewall, no customer-managed keys, no availability zones (Choose a pricing model and service tier, updated 2026-11-30) | READ, VENDOR CLAIM |
| Basic, Standard S1-S3, Storage Optimized L1-L2 | Dedicated tiers: you pay per hour per search unit, even with no queries. Prices: see the table added by the main agent below. Existing services can switch only between Basic and S1-S3; for any other change you build a new service. Private endpoint (inbound) not on Free. | READ, VENDOR CLAIM |
| Serverless | Pay per use (Compute Units and storage). Second pass: the Learn pages (updated 2026-11-30 and 2026-12-04) say "Billing for the Serverless tier began on September 13, 2026" and do not use the word "preview". No migration to or from other tiers. No private indexer execution and no outbound shared private links. Inbound private endpoint: called "a separate consideration", not stated. Every Serverless service has a read/write SLA. In the United States it is offered in Central US, East US, North Central US, South Central US, West US, West US 2, West US 3, West Central US (not East US 2) | READ, VENDOR CLAIM |
| Integrated vectorization | The service chunks and embeds at indexing and at query time, using an embedding deployment (Azure OpenAI `text-embedding-ada-002`, `-3-small`, `-3-large`, or a custom skill). Available in all regions and tiers. Embedding quota is per model per subscription and can throttle an indexer. It needs a managed identity role (Cognitive Services OpenAI User) on the Foundry resource | READ, VENDOR CLAIM (page updated 2026-11-24) |
| Semantic ranker | A free plan and a standard plan. Second pass: the Learn page (updated 2026-11-17) gives no number. The price page, read through my tool (no date on the page), says "First 1k requests free per month". After the free amount, semantic requests return a billing error until you switch to the standard plan, which needs Basic tier or higher. Billing consent is separate for the semantic ranker and for agentic retrieval from REST version 2026-04-01 | READ for plans; amount from the price page |
| Agentic retrieval | Second pass: see 2.1 | READ |
| Scoring profiles | Boost by field value, freshness, distance or tag. They change ranking. They do not filter | READ |
| Document-level access | Second pass: see the check below the main agent's points. Native access control is GA for several sources in REST version 2026-10-01 | READ |
| Private endpoint | Needs Basic or higher. Price of one private endpoint: about 0.01 USD per hour plus 0.01 USD per GB (about 7.30 per month); read from the Retail API by the main agent, see 3.7 | SNIPPET in the first pass; confirmed by the main agent's query |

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

Second pass: check of the three points above (READ the Learn pages named; the main agent's points came from summaries).

- Serverless. Partly wrong. The Learn pages say billing began on 2026-09-13 (it is in the past on 2026-12-07), not "begins". They do not use the word "preview". My read of the English price page (https://azure.microsoft.com/en-us/pricing/details/search/, no date) found no "preview" mark and no billing date; my tool may have dropped small marks, so I cannot say the main agent's snippet is wrong, only that two readings disagree. The Learn pages are newer (2026-11-30 and 2026-12-04). Use "billing began 2026-09-13; preview label not confirmed".
- Access rules for each document. Out of date. The Learn page "Document-Level Access Control" (updated 2026-11-26) says: "SharePoint ACL ingestion and query-time permission filtering, ADLS Gen2 ACL/RBAC, and standard Blob container RBAC are generally available with the 2026-10-01 data plane REST API. Push ACL ingestion is also generally available. Microsoft Purview sensitivity label enforcement remains in preview." OneLake permissions are preview. The header `x-ms-query-source-authorization` is right. The figure "32 entries" I did not find on this page. Version `2026-05-01-preview` is not on this page.
- Agentic retrieval. Confirmed: the Learn overview (updated 2026-11-24) says to use `2026-10-01` for the GA contract and `2026-11-01-preview` for preview items.

Settled by the main agent on 2026-12-07. It opened two of the Learn pages itself (READ): "Choose a pricing model and service tier" (updated 2026-11-30) and "Document-Level Access Control" (updated 2026-11-26). The check of the second pass holds, and the first two of the main agent's three points above were out of date. Use the second pass:

- Serverless. Billing began on 2026-09-13. The Learn page carries no mark "preview". It says that the Serverless tier "doesn't support migration to or from other pricing tiers", and that existing services can switch only between Basic and Standard S1 to S3.
- Access rules for each document. Generally available in the REST API version `2026-10-01` for: the access control lists and role scopes of Azure Data Lake Storage Gen2, the role scopes of a container of ordinary Blob Storage, the access control lists of SharePoint, and permissions that the application pushes itself. In preview: the sensitivity labels of Microsoft Purview, and the permissions of OneLake.
- Four more points of the same page that a design must know:
  - Ordinary Blob Storage gives rules for a whole container only, not for each file. Rules for each file need Azure Data Lake Storage Gen2, SharePoint, or permissions that the application pushes.
  - A query carries two tokens. The header `Authorization` holds the token of the application, which needs a role such as "Search Index Data Reader". The header `x-ms-query-source-authorization` holds a token of the signed-in user, and the service checks the documents against it. So this way also needs the user's token in the backend, as in 3.3.
  - The stored rules are a copy. A changed access control list is refreshed about once a day, or by a resync that someone starts. The page says that this "doesn't provide immediate revocation".
  - With these rules switched on, only the default way of parsing a file is supported. The page lists the special parsing modes for Markdown, plain text, JSON and CSV as not supported. A Markdown file can still be indexed with the default parsing.

### 2.1 Agentic retrieval (second pass, READ)

- State. GA in REST version `2026-10-01`: minimal, low and medium effort; model-backed planning and answer synthesis; citations; SSE; per-request source controls. Preview in `2026-11-01-preview`: "Microsoft Retriever 1", named knowledge base tools, more model identifiers, asynchronous file ingestion; also `auto` effort and query hints. Source: Agentic Retrieval Overview, updated 2026-11-24.
- Freshness. The page "Configure Freshness-Aware Retrieval" (updated 2026-11-19) says "Public Preview". It needs REST `2026-11-01-preview` or a preview SDK; not in the Azure portal or the Foundry portal. It adds a ranking bias for newer documents (for example `boostingDuration` of 90 days). It is a bias, not a filter. You cannot remove the policy from a knowledge source; you must delete the source and create it again. It applies only to content ingested after the policy exists.
- Regions. The page "Supported regions" (updated 2026-11-26) marks agentic retrieval and the semantic ranker for these United States regions: Central US, East US, East US 2, North Central US, South Central US, West US, West US 2, West US 3, West Central US. "Microsoft Retriever 1 (preview)" only in West US 3 and West Central US (and North Europe, Japan East).
- Planning model. The components table names the LLM as "Azure OpenAI", and says that "at low and medium effort, a configured LLM plans queries". A model other than an Azure OpenAI model: in preview only. One route is "Microsoft Retriever 1", a planning model hosted inside the service. The other is an OpenAI-compatible model configuration routed through APIM with REST `2026-11-01-preview`. The pages I read do not name Claude or another provider. Minimal effort needs no planning model.
- Billing. Agentic retrieval bills tokens in the search service (free plan has a monthly allowance), plus the model tokens on the Azure OpenAI bill. On the price page (my tool, no date): "First 50M tokens free per month for minimum, low and medium reasoning effort". The Learn page gives no number.
- Confidential computing disables agentic retrieval and the semantic ranker (Supported regions page).

## Section 3. Azure for an agent that reads a database

### 3.1 Read-only managed identity for Azure SQL Database

READ, VENDOR CLAIM. Pages: Database-level roles (updated 2026-11-18), the App Service tutorial (updated 2026-11-25; its FAQ shows `CREATE USER [name] FROM EXTERNAL PROVIDER` and `ALTER ROLE db_datareader ADD MEMBER`), the service-principal tutorial and Logical servers (both updated 2026-10-19). In the first pass I also named a page "Create contained users mapped to Microsoft Entra identities"; I cannot show that I opened it, so treat that name as not read.

- Steps. (1) The server needs a Microsoft Entra admin. (2) That admin, or any identity with `ALTER ANY USER`, connects to the database as an Entra identity (not a SQL login) and runs `CREATE USER [name-of-managed-identity] FROM EXTERNAL PROVIDER;`. (3) The same person grants a role.
- Who runs it. Not the person who creates the Azure resource. A database person with the right in SQL, signed in with Entra. A person with only Azure Contributor cannot do it. INFERENCE: the database owner team approves.
- `db_datareader` reads every table and view in the database, including tables that appear later. For an agent, a user-defined role with `GRANT SELECT ON SCHEMA::agent_read` or on named views is safer. This follows the same idea as section 6.2 of the first report on knowledge (read-only access) but the first report on knowledge does not name the role issue, so it is new.
- Directory Readers role. For `FROM EXTERNAL PROVIDER` the server's identity may need the Directory Readers role (or a group that has it) so the server can look up the name. This is a request to the Entra admin. Not rechecked in the second pass: treat as "may be needed".
  - Settled by the main agent on 2026-12-07, which opened https://learn.microsoft.com/en-us/azure/azure-sql/database/authentication-aad-directory-readers-role (updated 2026-10-19). The page says that the role is not required on the server identity of Azure SQL Database when a Microsoft Entra admin is set for the logical server. It is required, or lower-level Microsoft Graph permissions in its place, when Entra users are created on behalf of an application: without it, "creating Microsoft Entra users in Azure SQL will fail". An application here means a service principal, for example the identity of an automatic deployment. The page does not say that the role is needed when a person who is signed in as an Entra user runs the statement. To assign the role, a Privileged Role Administrator or higher is needed. The role can be given once to a group, and the owners of the group can then add members, so the administrator is asked only once. The report on the deployment already hints at this in section 6.2, in the row on the database user for the managed identity ("Azure SQL 某些做法要 Privileged Role Administrator 授 Graph 权限").
- The existing user-assigned managed identity of the trial deployment can be reused. Its name is what the `CREATE USER` statement uses.

### 3.2 Read copies of the data: scale-out, replicas, copies

| Option | What it is | Tier needed | List price (Retail API, 2026-12-07) | Mark |
|---|---|---|---|---|
| Read scale-out | A built-in read-only copy. Connect with `ApplicationIntent=ReadOnly` | Premium, Business Critical, Hyperscale (not General Purpose, not the free offer) | Premium P1: 15 USD per day. P1 "Secondary": 11.25 per day. Premium P11 225.81 per day | READ (Read queries on replicas, updated 2026-10-19) |
| Hyperscale named or HA replica | Extra compute for reads | Hyperscale | Compute 0.18266 USD per hour per vCore (about 133 per vCore-month). The serverless read replica meter is 0.378 per vCore-hour. Replica price equals compute price for provisioned: INFERENCE, not read | READ for meters |
| Active geo-replica | A readable copy in another region | Most tiers | P1 "Secondary Active" is listed at 15 USD per day, the same as P1 | READ |
| Database copy | A one-time copy for tests | Any | Cost of a second database | INFERENCE |

- The read scale-out page (second pass) says: in Premium and Business Critical the replica has the same compute as the primary, read scale-out is "at no extra cost" there, and only one read-only replica is reachable at a time. Reads on a replica use snapshot isolation, and a long query can be ended by the system (errors 1219, 3947, 3948) when it blocks the replica from catching up. Replica data can lag by "tens of milliseconds to single-digit seconds", with no upper bound.
- Hyperscale minimum size and the price of the storage: not read.
- INFERENCE: for a few users running read-only questions, a replica protects the main database from heavy agent queries. But the cost is the cost of a second database. A cheaper first step is limits on the agent's side (see 3.5).

### 3.3 On behalf of the user (OBO)

READ, VENDOR CLAIM. Pages: Data API builder "on-behalf-of" concept and quickstart (both updated 2026-11-27), App Service OBO tutorial (2026-11-25), the Entra pages on consent (2026-02-19 and 2026-08-04).

- Idea: the backend takes the signed-in user's token and exchanges it for a token for the database. SQL then sees the real user. Auditing, RLS and masking all work per user.
- Needs: an Entra app registration for the backend with a client secret or certificate (or a federated credential; the secretless form needs DAB 2.2.0-rc or later); the delegated API permission `user_impersonation` on "Azure SQL Database"; scope `https://database.windows.net/user_impersonation`; and the user's database access (a user or Entra group in the database).
- Admin consent. I could not confirm whether this permission needs an administrator's consent or whether users can consent. Treat it as "ask for it" until tried. Added by the main agent on 2026-12-07, from a search summary only (SNIPPET): Microsoft's quickstart for on-behalf-of sign-in in Data API builder lists "granting admin consent" among the steps that its set-up script does for this permission (https://learn.microsoft.com/en-us/azure/data-api-builder/quickstart/authentication-on-behalf-of). The tutorial of App Service for the same flow adds the same delegated permission (https://learn.microsoft.com/en-us/azure/app-service/tutorial-connect-app-access-sql-database-as-user-dotnet). So the plan should hold an administrator's consent. Whether a user alone could consent is still not confirmed, and an organization can switch off consent by users (INFERENCE).
- Second pass: what the pages say about consent (READ, VENDOR CLAIM).
  - DAB quickstart (updated 2026-11-27). Prerequisites: "Permission to create Microsoft Entra app registrations, create an API app client secret, add Azure SQL Database delegated `user_impersonation` permission, and grant admin consent." The deployment script `azure-up.ps1` "runs Microsoft Entra setup, creates the API app client secret, adds the Azure SQL Database delegated `user_impersonation` permission, grants admin consent". The file `azure-infra/entra-setup.ps1` does this. So: the person who runs the script grants consent, with the script's own command (the exact command is not shown on the page). The page does not say that consent is required; it shows that the sample does it. The same page lists "A Microsoft Entra user or group that can become the Azure SQL Microsoft Entra admin" as a prerequisite. The troubleshooting text says: "OBO token exchange fails: verify the API app has Azure SQL Database delegated `user_impersonation` permission and admin consent."
  - App Service tutorial (updated 2026-11-25). Step 3: in the app registration, "API permissions", "Add a permission", "APIs my organization uses", search "Azure SQL Database", "Delegated permissions", tick `user_impersonation`, "Add permissions". There is no step for "Grant admin consent" and no sentence about consent. The app asks for the scope at sign-in (`loginParameters` with `https://database.windows.net/user_impersonation`). INFERENCE: in that tutorial each user gives consent at first sign-in, but the page does not say so.
  - Entra, "Overview of user and admin consent" (updated 2026-02-19). Delegated permissions can be consented by users "only in organizations where user consent is allowed for the application and for the set of permissions the application requires". An administrator can (a) disable user consent, (b) allow users to consent only to apps from verified publishers or your own tenant and only for permissions classified "low impact", or (c) allow users to consent to all apps for "any permissions that don't require admin consent". Admin consent is for permissions that an app needs for all users, and the page names "full user impersonation" among the sensitive examples. An "admin consent workflow" lets a user ask an administrator.
  - Entra, "Configure how users consent to applications" (updated 2026-08-04). By default users may consent "for permissions that don't require administrator consent". Changing the setting needs the Privileged Role Administrator role (Global Administrator for the admin center). Also: apps that "require users to be assigned" must be consented by an administrator.
  - What is confirmed: the Microsoft sample for this flow uses admin consent; user consent is a tenant setting and may be off or limited to "low impact" permissions; admin consent is a Privileged Administrator action. What is NOT confirmed: whether Entra flags `user_impersonation` on Azure SQL Database as "admin consent required" (the pages do not list permissions or their flags), and whether the tenant of an organization allows user consent. Advice that follows from this (INFERENCE): put "tenant-wide admin consent for `user_impersonation` on Azure SQL Database" in the request. It costs one approval and removes the risk.
  - Added by the main agent on 2026-12-07, from its own knowledge and not from a page read today (unverified): the page "API permissions" of an app registration in the Microsoft Entra admin center shows a column "Admin consent required" for each permission that is added. The person who adds `user_impersonation` there can read the flag in that column in a minute.
- DAB OBO uses a separate connection pool per user and does not use a result cache. The sample config "disables cache". INFERENCE: many users means many connections.
- RLS: a security policy with a predicate function. With a shared identity the policy reads `SESSION_CONTEXT`, which the application sets for each connection. With OBO the policy can use `USER_NAME()` or a group. READ (Row-level security, updated 2026-07-20).
- This ties to the single sign-on topic in section 5.11 of the report on the deployment. It adds the API permission for SQL as new.

### 3.4 Auditing, masking, network

- Auditing (Auditing overview, updated 2026-10-08). Azure SQL auditing writes to Storage, Log Analytics or Event Hubs. It is set at the server or database level. READ. It records the identity that connected. With a shared managed identity all rows show the same identity. The application must log who asked. INFERENCE. The read scale-out page says auditing on read-only replicas is automatic.
- Dynamic data masking (updated 2026-11-25). Hides values in results for users without the `UNMASK` right. It is not a security boundary: a user who can write a `WHERE` clause can guess masked values. READ (Learn page says so). Do not rely on it for secrets.
- Firewall vs private endpoint. Server firewall rules (allow IP or the Azure services switch) are free and quick. A private endpoint is more secure but needs a virtual network, a private DNS zone and, for Container Apps, a Container Apps environment in that network. section 6.3 of the report on the deployment already lists "network type". Price: see 3.7.
- A SQL Server that is not in Azure (for example in a company data center). From Container Apps it needs a network path (a virtual network with VPN or ExpressRoute) and an outbound opening on port 1433, plus a decision on the identity (SQL login or Entra). The App Service tutorial and the DAB quickstart both say Entra ID is "not supported for on-premises SQL Server" / "local SQL Server can't accept Microsoft Entra tokens" (READ). So per-user OBO to an on-premises server through Entra does not work; a SQL login or Windows authentication is needed (INFERENCE). This is a request to the network team.

### 3.5 Limits on queries and per user

- Azure SQL Database has Resource Governor inside, but it is not configurable by the customer (Resource limits for logical servers, updated 2026-10-26). READ. You cannot create a workload group that caps one login.
- What you can do: a query time limit in the application (the driver command timeout); `SET ROWCOUNT` or `TOP`; a read-only role limited to views that are already narrow; `MAXDOP` hints; Query Store to see heavy queries. INFERENCE for what to do. For per-user caps, count in the backend (see Researcher 2's notes).
- Query time guidance on Learn: not found.

### 3.6 SQL MCP Server (Data API builder 2.0)

READ, VENDOR CLAIM. Pages: DAB MCP overview (updated 2026-05-15), DAB 2.0 what's new (2026-11-27), GitHub releases (date not kept); license MIT.

- DAB 2.0 and SQL MCP Server: the pages I read say generally available. Researcher 2 wrote that some features are preview. I could not find the page for that claim, so I cannot confirm it. Settled by the main agent on 2026-12-07: the word "preview" came from a note that the main agent itself had added to the first pass of Researcher 2, from copies of the Learn pages in other languages that are out of date. That note was wrong. The second pass of Researcher 2 read the releases page and agrees with this researcher: generally available, with stable 2.x releases. Only the variant of on-behalf-of sign-in that needs no secret is in a pre-release (2.2.0-rc).
- Seven typed tools (describe entities, create, read, update, delete, execute, and aggregate). No natural-language to SQL. Custom tools can be made from stored procedures. It reads the tables or views that you put in its config file.
- Fit: it would let the agent query through a fixed list of entities instead of free SQL. It runs as another container (a request to deploy and to expose an internal URL).

### 3.7 Private endpoint price

SNIPPET only, from the Norwegian page of the Azure Private Link price: 0.01 USD per hour per endpoint and 0.01 USD per GB processed (0 to 1 PB). A partial hour counts as a full hour. A search result also says that from 2026-10-15 a "Direct Connect" resource costs 0.675 USD per hour; this is a different feature. The English official page shows placeholders. Not read from the Retail API (two queries returned nothing).

Added by the main agent on 2026-12-07, from its own query of the Azure Retail Prices API (the filter was `contains(productName, 'Private Link')`; READ, VENDOR CLAIM): the product "Virtual Network Private Link" has a meter "Standard Private Endpoint" at 0.01 US dollars per hour, which is about 7.30 a month, and meters for data through it at 0.01 per GB in each direction, falling to 0.006 above one million GB. The rows carry no ordinary region name, which is why a filter on eastus finds nothing. This agrees with the snippet. A different meter exists for Azure Container Apps in eastus: "Environment Private Endpoint", 0.10 per hour, about 73 a month. It is the price for a private endpoint in front of the environment of the product itself, not for one in front of a database or a search service.

## Section 4. Azure for cache and feedback

### 4.1 API Management semantic cache

READ, VENDOR CLAIM. Pages: Enable semantic caching (updated 2026-08-25), `llm-semantic-cache-lookup` (2026-08-19), `llm-semantic-cache-store` (2026-06-26), Server-Sent Events guide (2026-06-25), Tier comparison (2026-06-25), AI Gateway concepts (2026-11-18).

- Policies: `llm-semantic-cache-lookup` (inbound) and `llm-semantic-cache-store` (outbound). Each can be used once in a section and they must be used as a pair. The lookup compares the vector of the new prompt with stored ones. Attributes: `score-threshold` (0.0 to 1.0; "lower values require higher semantic similarity"; the page says start low, such as 0.05, and "score threshold above 0.2 may lead to cache mismatch"), `embeddings-backend-id` and `embeddings-backend-auth` (must be `system-assigned`, so APIM needs its own managed identity with a role on the embedding deployment), `ignore-system-messages` (page recommends true), `max-message-count`, and the element `vary-by` (an expression that partitions the cache; "control cross-user access to cache entries by specifying vary-by with specific user or user-group identifiers"). Store: `duration` in seconds; `cache-response` (without it, only status 200 is cached). If the cache lookup fails, the call goes on without error.
- Second pass, correction. My first pass said the text may be kept "in the built-in cache or in an external cache". The pages say otherwise: the lookup policy "cache lookup of responses ... from a configured external cache", and the enabling page requires "An Azure Managed Redis instance with the RediSearch module enabled" set up as an external cache in APIM. The built-in cache is not named for this policy. So semantic caching in APIM needs a Redis with RediSearch (see 4.2).
- Both policy pages warn: "semantic caching returns responses based on similarity (not exact match), it can surface responses that are incorrect, outdated, or unsafe for the current request". They advise a `rate-limit` policy straight after the lookup, and an `llm-content-safety` policy with prompt shield. A security note: a user who can write a policy can use any backend through `embeddings-backend-id`, because linked access is not checked.
- Tiers (second pass). Both policy pages say "APPLIES TO: All API Management tiers", and list gateways "classic, v2, consumption, self-hosted". The correction for the table below: the first pass said the Consumption tier was "not confirmed"; the policy pages do list it. Two limits apply. The Anthropic Messages API is "currently supported in API Management v2 tiers". Server-sent events are not supported on the Consumption tier (SSE guide). The tier table shows "External cache" as supported in all tiers.
- API shapes. The policies work with: OpenAI Chat Completions or Responses; Anthropic Messages (v2 tiers); Google Vertex AI. The enabling page shows the steps for Azure OpenAI in Foundry models, and says "similar steps" work for the Azure AI Model Inference API and OpenAI-compatible models.
- Claude in Foundry behind this cache. No Microsoft page that I read says that it works. The only statements are the line above (Anthropic Messages on v2 tiers) and a search snippet: Claude in Foundry answers at `https://<resource>.services.ai.azure.com/anthropic/v1/messages` (Anthropic documentation, SNIPPET, no date). INFERENCE: it is the Anthropic Messages shape, so it would be covered by the v2 line, but nobody documents it. The search result also named a third-party instruction file that says the same; it is not an official source and I did not open it. The page "AI Gateway concepts" (new resource type `Microsoft.ApiManagement/aigateways`) says a model provider holds the endpoint for "Microsoft Foundry or a compatible custom model service"; it does not mention the cache or Anthropic. Our backend uses the Anthropic API with a project key; to use the cache the SDK's base address would have to point at APIM. I did not test this. INFERENCE.
- Streaming (second pass). Does a streamed answer pass through the gateway? Yes, on Developer, Basic, Basic v2, Standard, Standard v2, Premium and Premium v2 (not Consumption), if you follow the SSE guide: set `buffer-response="false"` on the `forward-request` policy; avoid policies that buffer the response (`validate-content` is the example); do not log the request or response body to Azure Monitor, Application Insights or Event Hubs; keep idle connections alive (the load balancer ends a connection after 4 minutes idle). Which policies to avoid: the SSE guide names `validate-content`, body logging, and "response caching". Its words: "To ensure that notifications to the client are timely, verify that response caching isn't enabled." The guide does not name the LLM semantic cache policies. Neither policy page mentions streaming. So: whether the store policy keeps a streamed answer, and how a cache hit is sent (one JSON body, or as events), is NOT documented. INFERENCE: a store step in the outbound section needs the whole body, which clashes with `buffer-response="false"`; the safe plan is to expect no cache for streamed requests, or to test it with the trace tool in the portal. A hit is returned by the lookup policy in the inbound step, before the backend is called; the page gives no detail on its format.
- Needs: an embedding deployment (the policy calls it by a backend id), an APIM instance (v2 for Anthropic), an APIM system-assigned identity with a role on the Foundry resource, and an Azure Managed Redis with RediSearch as the external cache.

APIM list prices (Retail API, 2026-12-07, eastus):

| Tier | Unit price per hour | About per month | Note |
|---|---|---|---|
| Consumption | per 10K calls: a free band, then 0.035 | pay per use | policies listed for it; no SSE; no Anthropic form |
| Developer | 0.0658 | about 48 | not for production; no SLA |
| Basic v2 | 0.20548 | about 150 | plus 0.03 per 10K calls. No inbound private endpoint; cannot reach backends inside a virtual network (tier table) |
| Standard v2 | about 0.958 (number cut in my read; 0.9589 in the main agent's query of the same day) | about 700 | plus per-call price. Inbound private endpoint yes; can reach backends in a virtual network |
| Premium v2 | 3.83562 | about 2,800 | Inbound private endpoint yes; deploy into a virtual network yes |
| Premium (classic) | 3.829 | about 2,795 | |

Added by the main agent on 2026-12-07: the older tiers Basic (0.2016 per hour, about 147 a month) and Standard (0.9407, about 687) are in section 7.3 of `docs/research/research_notes/平台功能调研/internal_platforms_of_organizations.md`. The same section holds the gateway as a place for keys and token limits for each team, and the state of the new resource "Azure AI Gateway" (public preview).

Second pass, from the tier table (Feature-based comparison of Azure API Management tiers): "Private endpoint support for inbound connections": yes for Developer, Basic, Standard, Standard v2, Premium, Premium v2; no for Consumption and Basic v2. "Connect to backends isolated in virtual network": yes for Developer, Standard v2, Premium, Premium v2; no for Consumption, Basic, Basic v2, Standard. "Built-in cache": 250 MB on Basic v2, 1 GB on Standard v2. So a network-locked organization that wants the cache needs Standard v2 or higher, not Basic v2 (INFERENCE from the table).

Criticism. A cache hit for "similar" questions can return a wrong answer for a question that differs in one key word. The `score-threshold` has to be tuned with real questions. For a knowledge product with per-team data, `vary-by` must be set right. No MEASURED hit rate source was found for this setup. See Researcher 3's notes for the general problem.

### 4.2 Azure Managed Redis

READ, Retail API 2026-12-07 (eastus, per instance-hour), plus the pages Azure Managed Redis overview and Redis modules (both updated 2026-11-17) and the price page (amounts blank in my tool):

| Type | Size | Per hour | About per month |
|---|---|---|---|
| Balanced | B0 | 0.016 | 12 |
| Balanced | B1 | 0.032 | 23 |
| Balanced | B3 | 0.065 | 47 |
| Balanced | B5 | 0.156 | 114 |
| Memory Optimized | M10 | 0.216 | 158 |
| Compute Optimized | X1 | 0.146 | 107 |
| Flash Optimized | A500 | 3.12 | about 2,280 |

- Modules for vector search (RediSearch) must be picked when the cache is created. They cannot be added later ("With Redis 7.4, you must enable modules when you create an Azure Managed Redis instance. You can't add or change modules after creation."). Redis 7.4 is the default and GA; Redis 8.2 is preview, includes all modules on Memory Optimized, Balanced and Compute Optimized, and cannot be set on an existing instance. RediSearch supports the `EnterpriseCluster` and `NoCluster` clustering policies, not `OSSCluster`. READ, VENDOR CLAIM.
- High availability (second pass). The overview says that with high availability on, "an Azure Managed Redis instance is deployed with primary and replica shards distributed across at least two nodes", and that you "can disable high availability... Disabling high availability lowers the price but results in data loss and downtime. Only disable high availability for dev/test scenarios." The price page (amounts blank in my tool) has two columns, "PAYG One Node (Non-High Availability)" and "PAYG Two Node (High Availability)", and says to run production with high availability. The Retail API rows are named "Cache Instance" per size. NOT stated: whether that meter is for one node or for the pair. INFERENCE: the two-column price page suggests that the meter may be the per-node rate and high availability may double it. Treat the monthly figures above as a floor. Check on the Azure portal price shown at creation. Checked by the main agent on 2026-12-07 with the same query: the price interface has one meter for each size, named "Cache Instance", for one hour, and no second meter for high availability. So the interface does not settle whether the price is for one node.
- Search module in the smallest sizes (second pass). The overview table says search functionality (including vector search) is available on Memory Optimized, Balanced and Compute Optimized, and not on Flash Optimized. It makes no exception for B0 or B1; the only B0 and B1 note is that they "don't support active geo-replication". But the price page has a footnote that B0, B1 and Flash Optimized "may not have access to all features and capabilities". So: by the feature table B0 and B1 have RediSearch; the price page footnote leaves a doubt. Not confirmed. Also, B0 holds 0.5 GB (sizes listed on the overview page).
- INFERENCE: a semantic cache in Redis only pays off when you serve many repeated questions. For a team of a few users, the price is small but so is the benefit.

### 4.3 A vector column in Azure SQL as the cache

INFERENCE with the facts from section 1. A table with columns for the question text, its vector, the answer text, a team id, the knowledge version and a time-to-live. Search by `VECTOR_SEARCH` with a filter on team and version. Needs 100 rows before the index; before that, brute force. No new Azure resource. The cost is database compute. Delete old rows by a scheduled job (a request: none; use a container job or the backend). This is the lowest-request option. Whether it is fast enough: only by trying.

### 4.4 Feedback tables

Nothing new on Azure. They are ordinary tables in the same database (Researcher 3's `answer_feedback` and related tables). No request.

## Section 5. What others do

| Who | What they built | What they chose | What went wrong or changed | Kind of evidence | Link and date |
|---|---|---|---|---|---|
| Microsoft Azure SQL team (D. Mauri) | Hybrid search in SQL, with a sample file | Full-text (`FREETEXTTABLE`, BM25) plus vector (`VECTOR_DISTANCE`), fused by RRF in plain T-SQL | The index feature moved from preview (read-only tables) to a new version with DML; the 2025 sample uses exact distance, not the index (INFERENCE) | VENDOR CLAIM | https://devblogs.microsoft.com/azure-sql/enhancing-search-capabilities-in-sql-server-and-azure-sql-with-hybrid-search-and-rrf-re-ranking/ , 2025-04-07; CREATE VECTOR INDEX page, 2026-10-19 |
| Microsoft Azure SQL team (J. Nixon) | Post on the two kinds of hybrid search | Full-text plus `VECTOR_SEARCH`, fused by RRF; RAG in SQL | The page shows short snippets only; no RRF code and no sample link | VENDOR CLAIM | https://devblogs.microsoft.com/azure-sql/two-hybrid-search , 2026-08-18 |
| Microsoft Data API builder team | SQL MCP Server and a sample for OBO | Fixed tools over named entities, no NL2SQL, OBO with per-user pools; the sample script grants admin consent | Secretless OBO needs a release candidate | VENDOR CLAIM | DAB quickstart and concept pages, 2026-11-27 |
| Microsoft APIM team | Semantic cache for LLM APIs | Policies with threshold, `vary-by`, external Redis with RediSearch | Anthropic form only on v2; streaming not described; both pages warn that hits can be wrong or unsafe | VENDOR CLAIM | Policy pages, 2026-08-19 and 2026-06-26 |
| Microsoft Redis team | Managed Redis with vector search | Modules fixed at creation | A choice you cannot change later | VENDOR CLAIM | Redis modules page, 2026-11-17 |
| Independent reports of the above | I found none that measure these in production | | | none | |

I found no independent failure report (blog or forum) in this pass for the semantic cache on APIM or for the SQL vector index at scale. That is a gap, not proof of no problems.

## Section 6. What must be requested

"Already listed in" names the earlier report and section. Sections 6.1 to 6.3 of the report on the deployment and sections 6.1 to 6.4 of the first report on knowledge were read in full. "Approver" is INFERENCE for every row. Prices are the list price from the Retail API on 2026-12-07 unless marked. A row marked "CHANGED in second pass" changed in the second pass; the other rows are as in the first pass.

| Item | In plain words | Needed by | When | Rough cost | Usual approver (INFERENCE) | Cannot be changed after creation | Already listed in / new |
|---|---|---|---|---|---|---|---|
| Entra admin on the SQL server | A named Entra user or group that can create database users from Entra | Read-only identity, OBO | First build | none | Identity or database team | Can be changed, but only an admin can do it | new (section 6.3 of the report on the deployment lists "role-assignment rights", not this) |
| `CREATE USER ... FROM EXTERNAL PROVIDER` for the managed identity, plus a role and grants | A person with the right runs SQL that lets the identity read chosen schemas | Agent that reads a database | First build | none | Database owner | Role design is easy to change | new |
| Directory Readers role for the SQL server identity (or a group with it) | Lets the server look up Entra names | Same | Only if an application, and not a signed-in person, creates the database users (settled by the main agent, see 3.1) | none | Privileged Role Administrator or higher | Can be changed | Hinted at in section 6.2 of the report on the deployment; when it is needed is new |
| Entra app registration for the backend | The app that exchanges user tokens | OBO | After single sign-on | none | Entra admin | Sign-in audience type | listed in section 6.3 of the report on the deployment (app registration); the SQL API permission is new |
| API permission `user_impersonation` on Azure SQL Database, with tenant-wide admin consent (CHANGED in second pass) | Allows the app to act as the user in SQL. Microsoft's own sample script grants admin consent; user consent may be off in the tenant | OBO | With OBO | none | Entra admin (a Privileged Role Administrator or Global Administrator acts; the specific role depends on the permission) | Can be changed | new |
| Foundry resource and embedding deployment (CHANGED in second pass) | The model that makes vectors. Choose the deployment type with the region table: for the US, Data Zone Standard has both models in all seven US regions; regional Standard has `3-large` only in East US, East US 2, West US 3 and `3-small` only in East US, East US 2, West US. List price per million tokens: 0.02 (3-small global), 0.13 (3-large global); regional 0.022 and 0.143 | SQL vectors, AI Search, cache | First build of knowledge | cents for a small set | Cloud team | Dimension size of vectors; region of the resource; you cannot upgrade an embedding model in place (new vectors needed) | listed in section 6.3 of the report on the deployment (model quota) and section 6.3 of the first report on knowledge; deployment type is new |
| Embedding quota (tokens per minute) | Allowed rate for the model | Same | With the deployment | free to ask | Cloud team or Microsoft | Per subscription and region | listed in section 6.3 of the report on the deployment |
| Role Cognitive Services OpenAI User for the backend, the search service and APIM | Allows calling embeddings with the identity | Same | First build | none | Role-assignment owner | Can be changed | listed in section 6.3 of the report on the deployment (role-assignment rights); the role name is new |
| Database master key and a scoped credential with a model key (CHANGED in second pass: new row) | For `CREATE EXTERNAL MODEL`, the database holds the key of the embedding endpoint. Managed identity form shown only for SQL Server 2025 with Arc | Embedding inside SQL | If chosen | none | Database owner, and whoever hands out the key | Credential name must equal the endpoint address | new |
| Free or small Azure SQL database with vector index (CHANGED in second pass) | The existing database. Free offer: 100,000 vCore seconds, 32 GB, pause after 15 min, no SLA, cannot convert an existing database; no failover group or elastic pool | Cache table, knowledge in SQL | First build | existing | Database owner | A free database must be created new; cannot be copied | listed in section 6.2 of the first report on knowledge |
| Azure SQL tier with read scale-out (Premium, Business Critical, Hyperscale) | A built-in read copy | Heavy agent reads | Later | Premium P1 about 450 per month; Hyperscale about 133 per vCore-month | Budget owner | Moving from Hyperscale back to another tier is limited (INFERENCE, not verified) | new |
| Private endpoint for SQL, AI Search, Foundry, Redis (CHANGED in second pass: price now read) | A private network address for the service | Locked-down network | Later, if the organization requires it | 0.01 per hour (about 7.30 per month) plus 0.01 per GB; read from the Retail API by the main agent. Not on the AI Search Free tier, and not stated for AI Search Serverless | Network team | The network the service sits in | listed in section 6.3 of the report on the deployment (network type); price is new |
| Virtual network and private DNS zones | The network that holds private endpoints | Same | With the first private endpoint | DNS zone low | Network team | Address range of the network | listed in sections 6.2 and 6.3 of the report on the deployment |
| Outbound opening to a non-Azure SQL Server (port 1433) and a network path | Allows the container to reach an on-premises server. Entra sign-in does not work for on-premises SQL Server (pages say so), so OBO is not possible there | Reading a database outside Azure | Before first test | VPN or ExpressRoute cost not read | Network and security team | | new |
| Auditing destination (Storage or Log Analytics) | Where the audit log goes | Reading a database | Later | by volume; not read | Security team | | new |
| Azure AI Search service (CHANGED in second pass) | Managed search for files. Dedicated: Basic about 74 per month per unit up to L2 about 5,600. Serverless: 0.24 per compute unit-hour plus 0.20 per GB-month; billing began 2026-09-13; no migration to or from other tiers; not offered in East US 2. Only Basic and S1 to S3 can be switched into each other | Route 3 of the first report on knowledge (Azure AI Search) | Only if chosen | see the main agent's price table in section 2 | Cloud team | Region; Serverless versus Dedicated; tier family (Basic and S1-S3 can switch; others need a new service) | listed in section 6.3 of the first report on knowledge; tier and region choice is new |
| Semantic ranker (standard plan) (CHANGED in second pass) | Extra ranking step. Free plan: 1,000 requests a month (price page); after that requests fail until the standard plan is on (needs Basic or higher). 1.00 USD per 1,000 queries | Route 3 of the first report on knowledge (Azure AI Search) | Later | 1.00 per 1,000 queries | Cloud team | The plan can be switched back | new |
| API Management instance (v2 tier) (CHANGED in second pass) | A gateway in front of the model. The Anthropic form needs a v2 tier. Basic v2 has no inbound private endpoint and cannot reach backends inside a virtual network; Standard v2 can. SSE needs a non-Consumption tier | Gateway cache | Later | Basic v2 about 150 per month; Standard v2 about 700 | Cloud team | Tier family (classic or v2) | new |
| APIM system-assigned identity and role on the embedding deployment (CHANGED in second pass: new row) | The cache policy calls the embeddings backend with the gateway's own identity ("must be system-assigned") | Gateway cache | With APIM | none | Role-assignment owner | | new |
| Azure Managed Redis with RediSearch (CHANGED in second pass) | An external cache, required by the APIM semantic cache. Choose Redis 7.4 with the module, or Redis 8.2 preview (all modules). Clustering policy `EnterpriseCluster` or `NoCluster` (not `OSSCluster`) for search. High availability is the default | APIM external cache or own cache | Later | B0 about 12 per month up (floor; high availability may double it, not verified) | Cloud team | Modules, version, clustering policy | new |
| Data API builder container | A second app for SQL MCP Server | Typed database tools | Later | container cost | Cloud team | | new |
| Subscription, regions, Marketplace, outbound access, runtime license review | Basic requests | All | First | | | | listed in section 6.3 of the report on the deployment |

### Takes longest, or cannot be changed later

(Changed in second pass: item 2 and the new items 7 and 8.)

1. A person with SQL rights and an Entra sign-in to create database users (new). It often waits for the database owner.
2. Tenant-wide admin consent for the SQL delegated permission. Microsoft's own sample grants it with a script run by a privileged person; ask for it in the first request (second pass: no longer "open", but still not confirmed whether users could consent alone).
3. Quota for the embedding model in the chosen region and deployment type (already in section 6.3 of the report on the deployment). The region of the Foundry resource decides which of the two embedding models you can have as regional Standard.
4. Network type, region and private endpoints of the first resources (section 6.3 of the report on the deployment).
5. Redis modules, version and clustering policy, AI Search region, pricing model and tier family, and the vector dimension. A change of the last means embedding everything again.
6. A non-Azure SQL Server network path (new). Usually the slowest request in a large organization (INFERENCE).
7. The choice of the APIM tier (new): the Anthropic form needs a v2 tier, and a locked network needs Standard v2 or higher. Classic and v2 cannot be switched into each other (INFERENCE from the tier table).
8. AI Search Serverless: not in East US 2 and cannot be switched with Dedicated (new).

## Section 7. What this means for this product

Options. I do not choose. Where the evidence favors one, I say so.

### 7.1 Knowledge search

- A. Files with an index only (the first report's route 1). No new Azure resource. No vector.
- B. A knowledge table with vector and full-text in the existing Azure SQL Database. Uses what the owner knows. Needs the embedding deployment and a 100-row minimum. Hybrid by hand (an official sample exists). Per-team filter is a `WHERE` clause (and can be strengthened by RLS). Cost: the work of the T-SQL. Second pass: PDF text is not confirmed for Azure SQL full-text, a custom thesaurus is probably not possible, so the files would be turned into text before they are stored (by the backend).
- C. Azure AI Search. File and PDF support, hybrid built in, native document-level access (GA for some sources), free semantic ranker amount. Cost: a monthly price even idle on Dedicated tiers (Basic about 74), or Serverless (pay per use, region limits), another service to request, and a private endpoint if the network is locked.
- The evidence favors B for a small first set because the most expensive items (a search service) are not needed and the owner can read the SQL. It does not favor B for many PDF files.

### 7.2 Agent that reads a database

- A. Shared managed identity with a role limited to chosen views. Simple. Audit shows only the shared identity; the app must log users.
- B. OBO. Per-user audit, RLS and masking work. Needs the app permission, admin consent (plan to ask) and more connections. Not possible against an on-premises SQL Server through Entra.
- C. SQL MCP Server in front. Fixed entities. Cost: another container and DAB config; OBO secretless needs a release candidate.
- Read replica or not: cost is a second database. For a first PoC, limits in the application are cheaper.

### 7.3 Cache

- A. Prompt caching at the model provider only. No Azure resource.
- B. Vector table in Azure SQL. No new request; invalidation by a knowledge version column; fits the owner's skills.
- C. APIM gateway cache. New resource, monthly price (Basic v2 about 150, Standard v2 about 700), a Redis with RediSearch as well, the SDK must point at it; streaming is not documented to work with it, and Claude in Foundry behind it is not documented.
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
- Whether the delegated SQL permission is flagged "admin consent required" in the target organization, and whether user consent is allowed there.
- Whether a streamed answer can pass through the APIM semantic cache, whether the store policy keeps it, and what a cache hit looks like to the browser.
- Whether the SDK, set to a base address of APIM, works with Claude (through Anthropic API or through Foundry).
- A good `score-threshold` for the cache, and the hit rate on real questions.
- Quality of hybrid search in T-SQL against a few hundred real documents.
- Whether `AI_GENERATE_EMBEDDINGS` can use the database's managed identity in Azure SQL Database.
- Whether PDF files can be indexed by Azure SQL full-text (`sys.fulltext_document_types`).
- Whether Redis B0 or B1 accept the RediSearch module, and what the hourly price is with high availability.
- The real time and CPU cost of building the vector index.
- The latency of OBO with a pool per user.

## Section 9. Not found or not verified, most important first

1. Whether Entra flags `user_impersonation` on Azure SQL Database as "admin consent required", and the exact command of the sample script. The pages say the sample grants admin consent and the App Service tutorial shows no consent step; no page settles the flag.
2. Whether the APIM semantic cache stores a streamed answer, and how a hit is sent. No page says; the SSE guide says to turn response caching off.
3. Claude in Foundry behind the APIM cache. Only a snippet and the general line on the Anthropic Messages API on v2 tiers. The Learn page for adding an Anthropic API to APIM gave HTTP 404 at the address I guessed.
4. Whether `AI_GENERATE_EMBEDDINGS` and `CREATE EXTERNAL MODEL` can use a managed identity in Azure SQL Database (the managed identity example is for SQL Server 2025 with Arc). Whether the pages' "GA" is stated line by line: I found the "Applies to" mark and no preview label, no explicit "GA" sentence.
5. Whether Redis hourly prices include the second node for high availability. Whether B0 and B1 have RediSearch (feature table says yes; price page footnote says "may not have access to all features").
6. Whether the free Azure SQL offer carries a vector index build (the page does not name the vector index among restrictions).
7. Full-text search: whether PDF text can be indexed in Azure SQL Database (not confirmed); whether Azure SQL Database uses the version 2 filters (not stated); whether a custom thesaurus is possible there (the how-to page applies to SQL Server only).
8. The semantic ranker free amount and the agentic retrieval free tokens come from the AI Search price page read through my tool (no date on the page, amounts of other price pages show "$-"). The Learn pages give no number. Check in the Azure portal.
9. Serverless: whether it carries a "preview" label (two readings disagree) and whether inbound private endpoints work on it.
10. Hyperscale minimum size and replica price. Provisioned replica price is my inference.
11. The "32 entries" limit for ADLS ACLs; I did not find it on the page I read.
12. Region lists for the Global Standard embedding deployments (not copied). Data Zone Standard price meter for embeddings (none listed).
13. The page "Create contained users mapped to Microsoft Entra identities" (not shown as opened). The need for the Directory Readers role is settled by the main agent, see 3.1.
14. Guidance on query time-out and per-user limits from Microsoft. Not found.
15. Independent failure reports for all of the above. None found.
16. Dates: the first-pass pages marked "not kept" in Sources. The two price pages on azure.microsoft.com carry no date.

## Sources

All accessed 2026-12-07. "Updated" is the `updated_at` value shown at the top of the page as my tool returned it (UTC), unless I write otherwise. READ = I opened the page (through the small model). SNIPPET = search summary only. "not kept" = opened in the first pass, date not written down.

### Azure SQL and SQL Server pages

| Name in the text | Address | Updated | Mark |
|---|---|---|---|
| CREATE VECTOR INDEX | https://learn.microsoft.com/en-us/sql/t-sql/statements/create-vector-index-transact-sql?view=azuresqldb-current | 2026-10-19 | READ |
| AI_GENERATE_EMBEDDINGS | https://learn.microsoft.com/en-us/sql/t-sql/functions/ai-generate-embeddings-transact-sql?view=azuresqldb-current | 2026-10-19 | READ |
| AI_GENERATE_CHUNKS | https://learn.microsoft.com/en-us/sql/t-sql/functions/ai-generate-chunks-transact-sql?view=azuresqldb-current | 2026-10-19 | READ (first pass) |
| CREATE EXTERNAL MODEL | https://learn.microsoft.com/en-us/sql/t-sql/statements/create-external-model-transact-sql?view=azuresqldb-current | 2026-10-19 | READ |
| Full-text search | https://learn.microsoft.com/en-us/sql/relational-databases/search/full-text-search?view=azuresqldb-current | 2026-10-19 | READ |
| Configure and manage filters | https://learn.microsoft.com/en-us/sql/relational-databases/search/configure-and-manage-filters-for-search?view=azuresqldb-current | 2026-10-19 | READ |
| Configure and manage thesaurus files | https://learn.microsoft.com/en-us/sql/relational-databases/search/configure-and-manage-thesaurus-files-for-full-text-search?view=azuresqldb-current | 2026-10-19 | READ |
| Free tier | https://learn.microsoft.com/en-us/azure/azure-sql/database/free-tier?view=azuresql | 2026-11-18 | READ |
| Free tier FAQ | https://learn.microsoft.com/en-us/azure/azure-sql/database/free-tier-faq?view=azuresql | 2026-11-18 | READ |
| Read queries on replicas (read scale-out) | https://learn.microsoft.com/en-us/azure/azure-sql/database/read-scale-out?view=azuresql | 2026-10-19 | READ |
| Database-level roles | https://learn.microsoft.com/en-us/sql/relational-databases/security/authentication-access/database-level-roles?view=azuresqldb-current | 2026-11-18 | READ (first pass) |
| Service-principal tutorial | https://learn.microsoft.com/en-us/azure/azure-sql/database/authentication-aad-service-principal-tutorial?view=azuresql | 2026-10-19 | READ (first pass; little used) |
| Logical servers | https://learn.microsoft.com/en-us/azure/azure-sql/database/logical-servers?view=azuresql | 2026-10-19 | READ (first pass; little used) |
| Auditing overview | https://learn.microsoft.com/en-us/azure/azure-sql/database/auditing-overview?view=azuresql | 2026-10-08 | READ (first pass) |
| Dynamic data masking | https://learn.microsoft.com/en-us/sql/relational-databases/security/dynamic-data-masking?view=azuresqldb-current | 2026-11-25 | READ (first pass) |
| Resource limits for logical servers | https://learn.microsoft.com/en-us/azure/azure-sql/database/resource-limits-logical-server?view=azuresql | 2026-10-26 | READ (first pass) |
| Row-level security | https://learn.microsoft.com/en-us/sql/relational-databases/security/row-level-security?view=azuresqldb-current | 2026-07-20 | READ (first pass) |
| Hybrid search blog, Mauri | https://devblogs.microsoft.com/azure-sql/enhancing-search-capabilities-in-sql-server-and-azure-sql-with-hybrid-search-and-rrf-re-ranking/ | April 7, 2025 (date in the post) | READ |
| Sample file named by that post (I did not open it) | https://github.com/Azure-Samples/azure-sql-db-openai/blob/main/vector-embeddings/07-hybrid-search.sql | no date | SNIPPET (address from the post, via my tool) |
| Hybrid search blog, Nixon ("The Two Hybrid Searches in Microsoft SQL") | https://devblogs.microsoft.com/azure-sql/two-hybrid-search | August 18, 2026 (date in the post) | READ |

### Data API builder, Entra and App Service

| Name in the text | Address | Updated | Mark |
|---|---|---|---|
| DAB MCP overview | https://learn.microsoft.com/en-us/azure/data-api-builder/mcp/overview | 2026-05-15 | READ (first pass) |
| DAB what's new in 2.0 | https://learn.microsoft.com/en-us/azure/data-api-builder/whats-new/version-2-0 | 2026-11-27 | READ (first pass) |
| DAB on-behalf-of (concept) | https://learn.microsoft.com/en-us/azure/data-api-builder/concept/security/authenticate-on-behalf-of | 2026-11-27 | READ (first pass) |
| DAB quickstart, on-behalf-of | https://learn.microsoft.com/en-us/azure/data-api-builder/quickstart/authentication-on-behalf-of | 2026-11-27 | READ |
| DAB GitHub releases | https://github.com/Azure/data-api-builder/releases | not kept | READ (first pass) |
| App Service tutorial, SQL on behalf of the user | https://learn.microsoft.com/en-us/azure/app-service/tutorial-connect-app-access-sql-database-as-user-dotnet | 2026-11-25 | READ |
| Entra, overview of user and admin consent | https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/user-admin-consent-overview | 2026-02-19 | READ |
| Entra, configure how users consent | https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/configure-user-consent | 2026-08-04 | READ |

### Foundry (models, regions, quota, roles)

| Name in the text | Address | Updated | Mark |
|---|---|---|---|
| Foundry Models sold by Azure | https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure | 2026-11-24 | READ |
| Region availability for Foundry Models sold by Azure | https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability | 2026-10-19 | READ |
| Deployment types | https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types | 2026-08-12 | READ (first pass) |
| Quotas and limits | https://learn.microsoft.com/en-us/azure/foundry/openai/quotas-limits | 2026-08-20 | READ (first pass) |
| Role-based access control for Azure OpenAI (address I requested redirected to foundry-classic) | https://learn.microsoft.com/en-us/azure/foundry-classic/openai/how-to/role-based-access-control | 2026-11-17 | READ (first pass) |
| Claude in Foundry (Anthropic documentation) | https://platform.claude.com/docs/en/build-with-claude/claude-in-microsoft-foundry | no date | SNIPPET |
| Claude in Microsoft Foundry is now generally available (blog) | https://azure.microsoft.com/en-us/blog/claude-in-microsoft-foundry-is-now-generally-available/ | no date | SNIPPET (title only) |

### Azure AI Search ("Foundry IQ")

| Name in the text | Address | Updated | Mark |
|---|---|---|---|
| Choose a pricing model and service tier | https://learn.microsoft.com/en-us/azure/search/search-sku-tier | 2026-11-30 | READ |
| Optimize costs for the Serverless service | https://learn.microsoft.com/en-us/azure/search/serverless-cost-optimization | 2026-12-04 | READ |
| Supported regions | https://learn.microsoft.com/en-us/azure/search/search-region-support | 2026-11-26 | READ |
| Semantic ranker billing | https://learn.microsoft.com/en-us/azure/search/semantic-how-to-enable-disable | 2026-11-17 | READ |
| Integrated vectorization | https://learn.microsoft.com/en-us/azure/search/vector-search-integrated-vectorization | 2026-11-24 | READ |
| Agentic retrieval overview | https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-overview | 2026-11-24 | READ |
| Freshness-aware retrieval | https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-how-to-configure-freshness | 2026-11-19 | READ |
| Document-level access control | https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview | 2026-11-26 | READ |
| Security filters (trimming results) | https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search | 2026-11-26 | READ (first pass) |
| Similarity and scoring (scoring profiles) | https://learn.microsoft.com/en-us/azure/search/index-similarity-and-scoring | not kept | READ (first pass) |
| Query-time ACL enforcement (named by the main agent) | https://learn.microsoft.com/en-us/azure/search/search-query-access-control-rbac-enforcement | not read by me | not opened |
| Azure AI Search price page | https://azure.microsoft.com/en-us/pricing/details/search/ | no date on the page | READ through my tool (amounts for the free semantic ranker and agentic retrieval were returned as text; other amounts show "$-") |

### API Management and AI Gateway

| Name in the text | Address | Updated | Mark |
|---|---|---|---|
| Server-Sent Events guide | https://learn.microsoft.com/en-us/azure/api-management/how-to-server-sent-events | 2026-06-25 | READ |
| `llm-semantic-cache-lookup` | https://learn.microsoft.com/en-us/azure/api-management/llm-semantic-cache-lookup-policy | 2026-08-19 | READ |
| `llm-semantic-cache-store` | https://learn.microsoft.com/en-us/azure/api-management/llm-semantic-cache-store-policy | 2026-06-26 | READ |
| Enable semantic caching | https://learn.microsoft.com/en-us/azure/api-management/azure-openai-enable-semantic-caching | 2026-08-25 | READ |
| Feature-based comparison of tiers | https://learn.microsoft.com/en-us/azure/api-management/api-management-features | 2026-06-25 (page also shows ms.date 2026-06-05) | READ |
| AI Gateway concepts | https://learn.microsoft.com/en-us/azure/ai-gateway/concepts | 2026-11-18 | READ |
| APIM "manage models and tools" (AI Gateway) | https://learn.microsoft.com/en-us/azure/api-management/ai-gateway-manage-models-tools | not kept | READ (first pass; nothing on Anthropic caching that I could use) |
| APIM Anthropic API page (guessed address) | https://learn.microsoft.com/en-us/azure/api-management/anthropic-api | none | HTTP 404, not opened |

### Redis

| Name in the text | Address | Updated | Mark |
|---|---|---|---|
| Azure Managed Redis overview | https://learn.microsoft.com/en-us/azure/redis/overview | 2026-11-17 | READ |
| Redis modules | https://learn.microsoft.com/en-us/azure/redis/redis-modules | 2026-11-17 | READ |
| Azure Managed Redis price page | https://azure.microsoft.com/en-us/pricing/details/managed-redis/ | no date on the page | READ for footnotes only (amounts show "$-") |

### Prices (Azure Retail Prices API, queried 2026-12-07, region eastus)

All addresses start with `https://prices.azure.com/api/retail/prices?$filter=`. READ, VENDOR CLAIM.

- `contains(productName,'Azure Managed Redis') and armRegionName eq 'eastus' and priceType eq 'Consumption'` (Redis; 45 items). A first filter `serviceName eq 'Azure Managed Redis'` returned nothing.
- `serviceName eq 'API Management' and armRegionName eq 'eastus' and priceType eq 'Consumption'` (APIM tiers).
- `serviceName eq 'SQL Database' and armRegionName eq 'eastus' and priceType eq 'Consumption' and contains(productName,'Single Premium')` (27 items) and the same with `contains(productName,'Hyperscale') and contains(meterName,'vCore')` (14 items).
- `contains(meterName,'text-embedding-3') and armRegionName eq 'eastus' and priceType eq 'Consumption'` (5 items; service "Foundry Models", product "Azure OpenAI"; second pass).
- `serviceName eq 'Azure Cognitive Search' and armRegionName eq 'eastus'` (main agent, 2026-12-07; I did not repeat it). My query for a semantic ranker free meter found none.
- Private Link: my queries `serviceName eq 'Virtual Network' ... contains(meterName,'Private Endpoint')` and `serviceName eq 'Azure Private Link'` returned nothing. Price page in Norwegian, https://azure.microsoft.com/nb-no/pricing/details/private-link/ : SNIPPET. The main agent's later query is in 3.7.
