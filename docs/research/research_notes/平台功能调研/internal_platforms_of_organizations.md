# Internal AI platforms of organizations: what they hold, in what order, and what went wrong

Notes of Researcher 9, round 2 of the second research. Written 2026-12-07 (US Eastern Time). Access date of every link: 2026-12-07.

## Method note

- Tools. My fetch tool passes a page through a small model first. Quotes and numbers below may be slightly off. No quote is exact. Check a number in the source before you reuse it.
- READ means I opened the page with the fetch tool. SNIPPET means I saw only a search result summary. INFERENCE means my own reasoning.
- Kinds of evidence: MEASURED (I say who measured), VENDOR CLAIM, ONE ACCOUNT (one team or one person, first party), SECONDARY (a news or podcast page about a first-party post).
- What I read as a page of the organization itself: Shopify (River), Uber (two posts), Walmart, Thomson Reuters (2026 blog), Block (a post by a Block author on DEV Community), Instacart (Ava, 2023), the UK Department for Business and Trade (DBT), the repository of Redbox, the evaluation of the US General Services Administration (GSA), a LangChain customer story about Stripe, the Prosus news page (very thin).
- What I read only as a secondary page: DoorDash (the original posts answered HTTP 403; I read a ZenML summary and two InfoQ news pages), Pinterest (InfoQ; the Medium original gave 403 in the fetch tool? I did not open it), Ramp (the page of a podcast), JPMorgan (Fortune and ITPro, 2024; American Banker only its first lines), the MIT report (Fortune, VentureBeat, Unite.ai pages; I did not open the report).
- What I could not open: McKinsey pages (two fetches timed out; only search summaries), the AWS blog on Thomson Reuters Open Arena (the page came back as a menu only), the HPCwire critique of the MIT report (403), the original DoorDash and Pinterest posts, the Block 12,000-employees article on The New Stack (the body was missing).
- Leads that I dropped, with the reason, are in the last section.
- Cases that rounds 1 hold are not repeated: Uber QueryGPT, LinkedIn SQL Bot, Pinterest text-to-SQL, Swiggy Hermes, Vercel d0, Grab, Shopify River as a data-warehouse agent, DoorDash as a data agent (all in `agents_and_databases.md`); Microsoft 365 Copilot, Glean, Notion, Slack, Rovo, Guru, Moveworks, Stack Internal, Onyx (in `retrieval_for_business_knowledge.md`). Where I add to one of these, I say so.
- Selection bias, stated once. Almost every first-party account here comes from a company with a large engineering staff that blogs about its work. The owner's organization may be unlike them. A failed project rarely writes a post. INFERENCE.
- Checked by the main agent on 2026-12-07. The main agent has a search tool only, so each web check is a search summary (SNIPPET).
  - The GSA evaluation: a summary of the project page gives the same figures (about 35 percent of employees and 3,959 users in the first five weeks; 281 survey answers; 16 percent of users gave feedback; 52 percent named the missing link to the workflow). The page's own title is "Learning about GSA employees' GenAI usage and support needs".
  - The Uber post on the gateway: summaries of the post and of two news pages agree on "disabled by default", on the owner's approval for a change of a description, and on the rollback. They add a size: over 800 servers and over 5,000 tools.
  - The state of four repositories, read from GitHub's public interface for data about repositories (api.github.com), without signing in: `microsoft/azurechat` is archived, last push 2026-10-14, MIT. `i-dot-ai/redbox` is archived, last push 2026-01-09, MIT. `Azure-Samples/ai-hub-gateway-solution-accelerator` is not archived, last push 2026-11-12, MIT. The interface does not give the date of archiving, so the date 2026-10-26 rests on the researcher's reading of the page.
  - The address in 7.2 is a copy (a fork), not the source repository. See the note there.
  - The list prices of Azure API Management in 7.3: the main agent ran the same query and got the same four prices, and added the tiers that the researcher did not query.
  - Azure AI Gateway: the main agent's note in 7.3 gives its release state from search summaries.

## Takeaways

1. The same parts appear in almost every account: one gateway to several models; a chat page; tools reached through a shared layer (most often servers of the Model Context Protocol, MCP, behind a registry and a gateway); skills or prompts as written-down knowledge; a closed place to run code (sandbox); and a record of every session. The page of chat is the smallest part. The control of tools, identity and audit is the largest part (Uber, Pinterest, DoorDash, Shopify). ONE ACCOUNT each.
2. The order was nearly always: first a chat page with several models (weeks), then shared prompts and templates, then a presence in Slack or Teams, then knowledge and tools, then agents for each team, and last a gateway and a registry when the one-off connections became a mess (Instacart, Thomson Reuters, Uber, Pinterest, Block). The late gateway is the part that most accounts say they needed.
3. The only measured study of use that I found in an organization is the evaluation of the GSA chat tool (2025): in the first five weeks, 35 percent of employees used it, the median user wrote 6 prompts, 82 percent of users never left the default model, and 16 percent gave feedback. The top complaint was that the tool was not part of the workflow (52 percent). MEASURED by the organization's own evaluation office, on a small, self-selected survey (281 answers).
4. Published numbers on adoption are large and come from the organization itself: Stripe Kai 83 percent weekly (vendor-written customer story), Shopify River 7,000+ people in 30 days, Klarna 85 percent, Thomson Reuters 70 percent "use AI tools consistently". No account compares users with non-users. VENDOR CLAIM or ONE ACCOUNT.
5. Many teams: the common design is a shared base that the platform team owns, plus a "bundle" or a "configuration" that each team owns: a profile at Shopify, a configuration layer and 1,000+ federated skills at Stripe, playbooks in YAML at DoorDash, a server-and-tool registry at Uber and Pinterest, "domain teams own their agents" at Walmart. Review is by the owner of the tool (Uber: every tool starts disabled, a change to a tool description needs the owner's approval, rollback exists) and by a security, privacy and legal review (Pinterest).
6. Most-cited cause of failure is not the model. It is too many tools in the context (Block, Uber), too many skills (Stripe: the choice degrades past about 150 skills), output that is not good enough at the first try (GSA), and no link to the daily workflow (GSA). ONE ACCOUNT each.
7. I found no published, first-party report of a leak from an internal assistant. I found two Microsoft solution accelerators for an internal chat that are not the same: `microsoft/azurechat` is archived (2026-10-26, no reason given on the page) and the "chat with your data" accelerator says it is "not intended to be put into production as is". Also the UK Redbox repository is archived (2026-01-09). Two of the three open examples of an internal platform that I found were retired.
8. The MIT report of 2025 ("95 percent of pilots bring no return", "bought tools succeed about 67 percent, internal builds about one third as often") is weak evidence for this project. I read only news pages about it, not the report. The 95 percent applies, by the account of one news page, to "custom enterprise solutions" and its method is described as 150 interviews, 350 survey answers and 300 public cases. A different count (52 organizations, 153 leaders) is given by another page. I could not read a method.
9. On Azure the design that fits "one platform, many teams, cost by team" is the AI gateway of Azure API Management, or the new separate resource "Azure AI Gateway". It adds a gateway resource, roles, a log path and a per-team key. It is not needed for one team. Microsoft says so on its own page. I read no price for Azure AI Gateway. (The main agent's note in 7.3, from search summaries: it is in public preview and no price is announced.)
10. For this product the lesson with the most support is small: write down the platform's ownership rules early (who owns an agent, who may enable a tool, who reads the transcripts) and keep the number of tools and skills small. These cost nothing to request. The evidence for them is ONE ACCOUNT each, from large engineering companies.

## 1. The parts that recur

Table of parts and the forms they take. "Seen in" gives the case. All first-party unless marked.

| Part | Forms seen | Seen in |
|---|---|---|
| Chat page | A web page like ChatGPT with search of past chats and sharing; a Slack bot; a Teams bot; a desktop application; a command line | Instacart Ava (web and Slack, 2023); Shopify River (Slack only, public channels only); Block Goose (desktop and CLI); Redbox (Django web page); Open Arena (web tiles) |
| Gateway to several models | A page that lets the user pick a model; a hosted endpoint that the organization manages | Open Arena (7 providers, 52 models, from the company's 2026 blog); GSAi (3 models, default one; from Wired through a search summary); Block (models hosted in Databricks, per the Block post); Uber (an "AI Gateway" for outbound model calls) |
| Shared prompts and templates | A library where users share and star prompts; templates that start a chat; a "tile" for one task | Instacart Prompt Exchange; Open Arena tiles; McKinsey prompt library (SNIPPET) |
| Tools and connectors | Servers of MCP; one registry that lists approved servers; a gateway that proxies calls and checks rights | Uber (800+ servers, 5,000+ tools); Pinterest (domain servers and a registry); Stripe (500+ MCP tools); Block (60+ then 100+ servers per a search summary) |
| Skills | Written-down know-how in files that an agent loads when needed | Shopify River (skills mined from transcripts); Stripe Kai (1,000+ skills from 100+ teams) |
| Agents of the teams | A profile or bundle; a configuration layer; YAML playbooks; a no-code builder | Shopify (profiles); Stripe (configuration layer); DoorDash Flux (playbooks); Uber (Agent Builder, no-code UI, plus a Python SDK); Walmart (federated agents on a platform) |
| Closed place for code | A sandbox that is thrown away; the loop that decides runs outside it | Shopify Aquifer (harness separate from sandbox); DoorDash Flux (Firecracker microVMs); Stripe Kai (code execution tool); Ramp (sandboxes) |
| Knowledge | Search over documents; the user's own files; a virtual file system | Open Arena (RAG with a retriever and a re-ranker, 2023); Redbox (documents); Stripe Kai (S3-backed virtual file system); the rest is in round 1 |
| Identity and rights | Single sign-on; the tool call carries the user and the agent; short-lived tokens | Uber (identity of the agent plus the human who started it, chain of actors); Pinterest (user token and service identity); Block (OAuth tokens in the machine's key store) |
| Record of use | Every session in a log; public transcripts; dashboards | Shopify (public transcripts and a table of sessions); Uber (a dashboard of sessions with user and agent); DoorDash (full provenance log); GSA (prompts logged) |
| Evaluation | Test sets run again on each change; an LLM as judge | DoorDash (scenarios and a judge); Morgan Stanley (an "eval framework" for each use case, vendor story, SNIPPET) |
| Control of cost | Token limits per team; spend watched by a few big users | Ramp (a few users and features make most of the spend; cheaper tiers at night, from a podcast); Azure designs (section 7) |

### 1.1 Shopify "Under the River" (READ, 2026-05-28, ONE ACCOUNT, first party)

Source: https://shopify.engineering/under-the-river, by Burke Libbey and Javier Moreno. Round 1 used it only as a data-warehouse example. Here is the platform.

- What River is. An agent that lives in the company's Slack. A person types @river in a public channel. It reads code, runs tests, opens pull requests, queries the data warehouse, and reads traces from production. It takes no direct messages. The transcripts are public to other staff by default. The post says "River only works in the open".
- The platform is named Aquifer. Parts the post names:
  - Session: a durable record with an append-only log of events, stored in Postgres. The post says the session "is the thing that must survive".
  - Harness: the loop that reads history, calls the model and issues tool requests. It is cheap to recreate.
  - Sandbox: where code runs. It is thrown away.
  - Session cells: short-lived processes that run the loop and the runtime. A cell may exit when idle. A later message may start a fresh cell on another host while the session stays.
  - A gateway, a durable log, a "credentials proxy" and a pipeline of observability are named but not described.
  - Profiles: a bundle with a system prompt, skills, extensions, a policy for the sandbox and model defaults. River is one profile. A PR review agent is another. A plain headless agent is a third. "Adding a new agent product means adding a bundle, not building a new platform."
- Three ways of use: interactive (River), automation (PR review woken by another system), and jobs (CI, the automatic checks that run on each change of code, and batch).
- Numbers for 30 days: 59,918 sessions; 5,170 channels; 7,000+ people (about 1,200 more than a post of early May); 3,536 pull requests merged with River as co-author; one in eight merged pull requests across the company. Median session: 19 minutes and 50 tool calls. The numbers come from a table that River writes itself.
- Feedback: the team mines the public transcripts and turns recurring fixes into skills, prompts and defaults. The post says this improves the agent without retraining a model. It gives no measure of better answers.
- Not said: cost control, the models, how the tool rights work, the approval of new profiles, build or buy. The post says the platform was built inside the company and does not name the orchestrator.
- Failures and lessons it states: the move of the code into one repository and the move to Nix in 2024 caused real breakage (CI had to scale by ten times, test systems rebuilt). "Every change we made for agents was also the right thing for humans". Agents that run privately on one person's machine learn nothing for others.
- New compared with round 1: the post is mainly about the platform, not about data. The two design choices most useful for another organization are the public default and the profile as a bundle.

### 1.2 DoorDash (secondary only; the two original posts gave 403)

- Post of 2025-11-11 "Beyond Single Agents" (SECONDARY: ZenML summary, https://www.zenml.io/llmops-database/building-a-collaborative-multi-agent-ai-ecosystem-for-enterprise-knowledge-access, dated "2025"; the date 2025-11-11 is from a search summary, SNIPPET). Round 1 saw only snippets, so this is the first time the structure is read, still in a summary:
  - Four steps of agents: fixed workflows (graphs of steps) for audited reports such as finance and strategy; single agents with a think-act-observe loop; "deep agents" with manager, progress, specialist and reflection roles that share a workspace; swarms, called a research frontier.
  - Phases: phase 1 launched; phase 2 (a marketplace of agents, called the "AI Network", and deep agents) in preview; phase 3 (agent-to-agent protocol and swarms) in exploration.
  - Parts: hybrid search with reciprocal rank fusion; a data agent with a DescribeTable tool and cached example values; checks of every generated SQL with EXPLAIN; limits on steps and time and circuit breakers; a log of provenance; evaluation scenarios with a judge; a web page, Slack and an IDE as surfaces; MCP for tools; LangGraph for orchestration.
  - Limits of the source: no usage figures, no failures. The only limits it names are context pollution of single agents and governance of swarms.
- "Flux" (SECONDARY: InfoQ, 2026-08-31, https://infoq.com/news/2026/08/doordash-flux-cloud-agent; original https://careersatdoordash.com/blog/delegating-engineering-work-to-cloud-based-agents/ not opened). A platform that moved engineering agents off laptops into cloud sandboxes (Firecracker microVMs). Agents reach internal systems through an in-house MCP gateway ("Agent Gateway") with scoped rights and a log. Tasks are YAML "playbooks". Numbers (VENDOR CLAIM through InfoQ): 130,000 tasks in one month; 25,000+ automated code reviews a week; 300+ playbooks; 10,000+ invocations a week. Reason to move: laptop limits, reuse of the developer's own credentials, hard to watch. DoorDash moved its Slack use from private channels to public threads so others could watch and learn how other teams delegate. This echoes Shopify's "work in the open".
- "Ask DoorDash" (InfoQ, 2026-07-13) is for customers, not employees. Not used further.

### 1.3 Stripe "Kai" (READ, 2026-08-03; a customer story written by LangChain, so VENDOR CLAIM about its own customer)

Source: https://www.langchain.com/blog/how-stripe-built-their-knowledge-ai-platform-on-deep-agents.

- What it is: a company-wide agent for people who do not write code. Sessions as chat; it makes documents and dashboards that change as the chat goes on; it connects to the data warehouse, Slack and Google's office tools.
- Four layers: an open-source base for the agent loop (LangChain "Deep Agents"); a Stripe harness for security and infrastructure; a configuration layer where teams define their own agents with their own skills, behavior and persona; a web page.
- Many teams: skills are federated. The library has 1,000+ skills from 100+ teams. Skills are tiered by the profile of the user. Foundational skills are pinned so that company policy stays the same.
- Tools: 500+ internal MCP tools. Loading is in two passes: the model picks skills and the skills decide which tools enter the context.
- Numbers: the open preview grew from 296 users to 5,000+ in about four weeks; 83 percent of the company uses it weekly; 60,000+ sessions; highest use in marketing (95 percent) and sales (87 percent), above engineering.
- Limit stated: the choice of skills got worse for top models past about 150 skills plus the system prompt; the front matter of a skill is limited to 1,024 characters; a hybrid choice with a classifier is planned.
- Not said: the access model ("governance guardrails in progress"), a formal evaluation.
- Build or buy: they used an open base and say it saved months of work on the loop. This is "adopt a framework, build the rest".

### 1.4 Uber (READ, 2026-05-21 and 2026-10-01, ONE ACCOUNT, first party)

Round 1 holds QueryGPT only. These are two posts on the platform.

- Gateway of MCP: https://www.uber.com/blog/designing-mcp-gateway/ (2026-10-01). 800+ MCP servers and 5,000+ tools. A registry (control plane: who owns what, what is enabled) and a proxy (data plane). A scheduled crawler scans the registry of service definitions, makes a virtual server for each service, and uses a model to write agent-friendly descriptions. Every server and tool starts disabled. The owning team reviews and enables. A change of a tool description makes a diff that the owner must approve; owners can roll back. Rights are checked for each tool. The gateway tells human, service and agent apart. It removes personal data from tool answers by default. Scale problems the post names: no search across servers, context bloat and token cost. Fixes: one proxy with discovery tools, projection of response fields, and a command line "code mode".
- Identity: https://www.uber.com/blog/solving-the-agent-identity-crisis/ (2026-05-21). An internal agent platform since early 2025 (Python SDK or no-code UI; agents run on Kubernetes). Problem: a pull request by an agent did not show which engineer had started the work. Design: each agent has an identity in an agent registry; a token service issues short-lived tokens for each hop; the token carries a chain of actors (for example user, on-call agent, investigation agent), based on OAuth token exchange (RFC 8693). An "AI Gateway" mediates calls to model providers and applies checks for prompt injection and personal data. "Thousands" of internal agents; the token service answers in under 40 ms at the 99th percentile (chart of four days).
- Not said: failures, a formal list of lessons. Uber tried an open gateway ("agentgateway") and chose to build identity into its own SDK because the context must travel in the application.

### 1.5 Pinterest MCP (SECONDARY: InfoQ, 2026-04-01; original Medium post of 2026-03-19 from a search summary, SNIPPET)

- Hosted (not local) domain servers (for example for query engines and workflow tools) instead of one big server; a central registry as source of truth for what is approved for production, with a page and an interface to discover; clients check the registry before a call.
- Each server needs a security standard and a review for security, legal and privacy, and "GenAI" before production. Dangerous actions need a person to confirm (the elicitation feature of MCP).
- Two layers of identity: the user's token for flows with a person, and a mesh identity for flows between services. Gating by business group for high-rights actions.
- Numbers (VENDOR CLAIM through InfoQ): 66,000 invocations a month, 844 active users, about 7,000 hours saved a month, which are estimates by the tool owners. InfoQ gives "as of January 2025" for the numbers, which does not fit the date of the post; I could not check.

### 1.6 Block (READ the post of 2025-04-22 by a Block author; SNIPPET for the rest)

- Source: https://dev.to/blockopensource/mcp-in-the-enterprise-real-world-adoption-at-block-ci5 (Angie Jones, goose project, 2025-04-22; first party, older than most).
- Block built Goose, an open-source agent (CLI and desktop), and chose MCP to avoid one-off integrations. Employees get default access to a curated bundle of approved servers (data warehouse, GitHub, Jira, Slack, Drive, internal APIs). Models run in a managed endpoint on Databricks with data protections in the contracts. Tools can be marked read-only or destructive; destructive ones need a confirmation. Some servers have lists of allowed models. Tokens are held in the machine's key store; OAuth runs inside local servers, which the post calls "a practical but temporary" solution.
- Adoption support: Goose is pre-installed; default bundles; weekly sessions by the developer relations team; internal channels for help and sharing. Self-reported savings of 50 to 75 percent of time on common tasks (ONE ACCOUNT, survey of those who answered).
- SNIPPET only (The New Stack, Aviator podcast, not opened): about 12,000 employees in eight weeks; new internal MCP servers needed two sign-offs (an MCP engineer and security); servers grew from 60+ to 100+; people switched on every tool "just in case", which made the agent slow. Treat these as unverified here.

### 1.7 Ramp (READ a podcast page of 2026-12-02; SECONDARY)

Source: https://newsletter.pragmaticengineer.com/p/how-ramp-builds-with-ai. Ramp built a cloud coding agent and dev environment ("Inspect"), an agent platform ("Laminar"), a company-wide AI workspace ("Glass") and a model router. It buys tokens from several labs, runs small models itself, and uses cheaper tiers at night. "A small percentage of people or features or models contribute to the vast majority of the spend." Ramp stopped most fine-tuning because each new model needs it again. One extreme case of two agents debating one pull request cost "tens of thousands of dollars" (ONE ACCOUNT, said in a talk). Glass opened to outside companies on 2026-10-13 (SNIPPET).

### 1.8 Walmart (READ, 2025-08-29, first party, almost no numbers)

Source: https://tech.walmart.com/content/walmart-global-tech/en_us/blog/post/wibey-announcement.html. An in-house ML platform "Element" with agent additions (memory, tool calling, observability of decisions). Four "super agents". One developer-facing agent, WIBEY, is an invocation layer in Slack, the command line and an editor. A federated model: domain teams own their agents, the platform handles discovery and reliability, over MCP and agent-to-agent protocols. No adoption figures. A claim of 3 million queries a day for the employee assistant "My Assistant" comes from a secondary blog (SNIPPET) and is not verified.

## 2. The order: what came first, what later, and what they would change

Evidence is spread thin. Each line is one organization's account.

| Case | First | Then | Late, or planned | What they say they would change or fix |
|---|---|---|---|---|
| Instacart Ava (READ, 2023-09-07, older) | Hackathon, a ChatGPT-like page for engineers on GPT-4, GPT-3.5 | Conversation search and sharing, templates, Prompt Exchange, Slack app | Knowledge retrieval and code execution; Ava's APIs for the whole company | Templates lowered the bar for non-engineers; let users write the prompts because a small team could not write them for every function; a Slack app that feels like a colleague mattered more than a clone of the web page |
| Thomson Reuters Open Arena (READ ZenML summary of an AWS blog of 2023; READ company blog 2026-08-05) | A playground of open models built in under 6 weeks on AWS services, after a hackathon; 1,000+ monthly users in month one | Tiles for tasks (ask your document, summary), RAG, later 7 providers and 52 models, workflows, deep research | "2026 focuses on habit-building" | Company blog says governance was built in parallel with the technology; no list of mistakes |
| JPMorgan LLM Suite (READ Fortune 2024-07-26, older; American Banker 2025-05-22 first lines; SNIPPET for the rest) | A ChatGPT-like page for one division; about 50,000 people had access in mid-2024 | 200,000 people by May 2025 (American Banker) | Assistants tied to jobs | Bank first banned consumer chatbots (Fortune). Superusers and trainers, "10 to 20 percent really keen" (a search summary of press, SNIPPET) |
| GSA (READ evaluation, 2025) | A chat page with a default model, March 2025 | A choice of more models | Link to workflows | Users asked for integration into daily tools (52 percent) and for examples and training |
| Uber (READ) | One-off MCP integrations per team | A gateway with registry and proxy; then identity for agents | Cross-server search, response projection | The one-off model "was fragmented and hard to operate" (the post's own words, through the fetch tool) |
| Pinterest (SECONDARY) | A first MCP server and local use | Hosted domain servers with a registry | More servers, deeper integrations, "refine governance" | Governance is the planned work, not a failure report |
| Block (READ post, SNIPPET) | Goose with a curated bundle | More servers, a channel of shared workflows | A less local OAuth pattern | "Temporary" local OAuth; too many tools switched on (SNIPPET) |
| Redbox and DBT (READ, 2026-02-04) | Adopted an open codebase of another department in about a month in 2024 | Task tools such as a submissions checker; citations to the page | Contribute back | The shared codebase was retired in December 2025; DBT had diverged and renamed its product "Assist". The post does not say why the original was retired |

What the order says, as INFERENCE: nobody started with a registry or an identity design. They came after many teams had made their own connections. Two organizations (Uber, Block) say plainly that the one-off connections were the pain. The project does not have this problem yet, but the first tool it adds will be the first one-off.

## 3. Build, adopt or buy

What organizations say. First-party reasons are rare; most accounts state only what was done.

- Build (own code, own platform): Shopify (Aquifer), Uber, DoorDash (Flux, Agent Gateway), Walmart (Element), Ramp, Block (Goose, which is open source), McKinsey (Lilli; snippet: built because no single off-the-shelf model gave the specialisation for the firm's content, and it used models of Cohere and OpenAI on Azure, 2023; the third-party claim of a "zero-trust" design is not in McKinsey's pages), JPMorgan (the "LLM Suite" is in-house, Fortune).
- Adopt a framework or open code: Stripe (an open agent framework; says it saved "months" of work on the loop); DBT in the UK (the open Redbox code, MIT licence, from another department); Block (MCP as an open protocol, and its own open agent).
- Buy: Siemens (an IT support assistant on Moveworks, a vendor blog, SNIPPET); Bosch (agents on a vendor product, vendor case study, SNIPPET); Morgan Stanley (built with a model vendor; an OpenAI customer story, SNIPPET). I did not find a first-party account of an organization that bought a product and wrote why.
- The MIT report (July 2025) says that bought tools or partnerships reach deployment about 67 percent of the time, and internal builds about a third as often. Source: news pages (Fortune 2025-08-18, VentureBeat 2025-08-21, both READ). I did not read the report. A search summary says one number comes from "52 organizations" and another from a survey of 153 leaders. INFERENCE: the sample is small and the "build" group in it is probably not like the companies above, which have large engineering teams.
- What the evidence does not show: any measurement of cost or quality of build against buy for the same task in the same organization. I found none.
- The cost of owning a platform, from the accounts: Shopify and Uber had to rebuild CI, identity and gateways around the agents. Both say the "connective tissue" is the hardest part (Uber). For a small team the same work is likely larger than the model part. INFERENCE.
- Two open platforms that were retired: Redbox (the repository states it was archived by its owner on 2026-01-09; MIT) and `microsoft/azurechat` (archived 2026-10-26, MIT; section 7). An organization that adopts an open platform adopts also the risk that its owner stops. Round 1's note on Vanna (archived 2026-03-29) says the same.

## 4. Many teams

How teams get their own agents, how a catalog works, and who governs it.

| Question | What the accounts say |
|---|---|
| How does a team build an agent? | A bundle on a shared base: a profile (Shopify); a configuration layer with skills and persona (Stripe Kai); a YAML playbook (DoorDash Flux); a no-code builder or a Python SDK (Uber); a federated model where domain teams own their agents (Walmart); a tile (Thomson Reuters, 2023). |
| Is there a catalog? | Yes, for tools: a registry with owner and an enabled flag (Uber, Pinterest, Azure API Center on the Azure side). For agents: an agent registry that records which agent may run on which workload (Uber); a "marketplace" in phase 2 (DoorDash, preview); an agent catalog on Walmart's platform (SNIPPET of a secondary page). For prompts: Prompt Exchange (Instacart). |
| Who governs it? | The owner of a tool enables it and approves a change of its description (Uber). A review by security, legal and privacy and GenAI before production (Pinterest). Two sign-offs (Block, SNIPPET). Skills are owned by teams and the foundational ones are pinned by the platform team (Stripe). |
| How is a change tested or rolled back? | Uber: diff of a tool description, approval, rollback to an earlier version. DoorDash: scenarios and a judge run again (Ask DoorDash reports 2,000+ automated evaluations a day and regression runs cut from six hours to 20 minutes, VENDOR CLAIM via InfoQ). Shopify: no test of skills described; patterns come from transcripts. |
| How are teams kept apart? | Gating by business group (Pinterest); policy by server with overrides by tool (Uber); skills by the profile of the user (Stripe). Tenancy as a database matter is not described. |
| Who may see the results? | Shopify and DoorDash both made agent work public by default. This is a rights decision, and it fits a company where the data is already open to all. The GSA evaluation shows that a user's first question is "what may I use it for" (the top information asked by "GenAI-avoidant" users). |

Agent definitions in depth are for Researcher 6.

## 5. Adoption

What drove use, and what the accounts say about training and the people who promote it.

- Presence where people work. Instacart: a Slack app was worth more than the web page. The GSA study: the top drawback of the chat tool was that it was not integrated into the workflow (52 percent). Shopify and DoorDash: public threads in Slack let people watch and copy.
- A low first step. Instacart: templates against the blank box, and users writing the prompts. Block: pre-installed, default bundles. McKinsey (SNIPPET of its own page): "prompt anxiety" was a main barrier; one hour of prompt training raised use strongly (VENDOR CLAIM, no data seen).
- Training and promoters. JPMorgan: superusers and people placed in groups (SNIPPET of press summaries). Block: weekly sessions and a channel to share working flows. Prosus (READ page of 2025-12-12, thin): training partly in the tool itself. Thomson Reuters (READ, 2026-08-05): managers must coach teams; 2026 is for "habit"; it counts 70 percent as "consistent" users and 450 use cases. GSA (MEASURED): exploratory users want training most, and practical use cases and rules for use are what people ask for.
- Which features? Almost no account gives use by feature. What exists: Stripe says adoption was highest in marketing and sales, not in engineering. Instacart says shared conversations with a preview raised awareness. GSA says 82 percent of users used only the default model, so a choice of models was not what drove use there. The features of chat products as such are for Researcher 8.
- Numbers, to read with care:
  - GSA (MEASURED by its evaluation office, first five weeks, 2025): 3,959 of an estimated 11,452 employees used the chat (35 percent); median 6 prompts; "power" users (daily) about 2 percent of the agency; 16 percent gave feedback. The telemetry says 65 percent never used it; only 26 percent of the survey said so, because the survey drew frequent users. Source: https://oes.gsa.gov/projects/2533-evaluating-gen-ai-chat-tools/ (READ). Later press says nearly half used it daily (Deputy Administrator, through a search summary, SNIPPET). The two do not match, and they measure different weeks. I could not reconcile them.
  - Klarna: 85 percent of staff use the assistant (company press release of May 2024, SNIPPET).
  - Thomson Reuters: 70 percent use AI tools "consistently" (April 2026, company blog, READ). Not only Open Arena.
  - Stripe 83 percent weekly (LangChain story). Shopify 7,000+ people in 30 days.
- Weak points: all are self-reported by the owner of the platform; each counts "used once" or "weekly" differently; none shows that work got better. The GSA evaluation is the one case with a survey of non-users, and it says even there that frequent users were more likely to answer.

## 6. Failures and criticism

What I found, in order of how well it is supported.

1. **A measured disappointment:** the GSA study. Output quality was the top barrier of people who "tried it" (24 percent of the agency): inaccurate content and poor quality, each chosen by 33 percent; 52 percent said the tool was not in their workflow. A press summary says early feedback was "generic and guessable". MEASURED by the evaluation office; self-selected sample.
2. **Retired platforms:** Redbox (archived 2026-01-09; DBT says the central team retired it in December 2025 and does not say why), `microsoft/azurechat` (archived 2026-10-26, no reason on the page). The reasons are not published. I will not guess.
3. **Too many tools or skills:** Uber (context bloat, token cost, from the post); Stripe (skill choice degrades past about 150 skills with the system prompt); Block (everything switched on, SNIPPET). Three accounts, one pattern.
4. **Cost that ran:** Ramp (spend concentrated in few users; one debate between agents on one change cost "tens of thousands of dollars", said in a podcast). Round 1's cache note holds more on cost.
5. **Breakage by the preparation:** Shopify's 2024 move to one code repository and Nix broke CI and test systems before the agent platform could work.
6. **Identity and audit gaps:** Uber found that an agent's pull request did not show who had started it. This is the failure that led to the identity design. No leak is reported.
7. **Leaks and wrong answers:** I found no first-party report of a leak from an employee assistant. A search about failed rollouts returned only Meta's 2026 stories (a program that recorded employee computer activity for AI training was paused after its data was visible to staff; a plan to replace staff with agents was dropped). Both are from secondary pages that I did not open. They are not about an assistant platform, so I do not count them (SNIPPET). Round 1 lists leaks from permission mistakes in sample projects (Dify migration, Kotaemon). I add nothing to it.
8. **The MIT report of 2025.** Check of the lead:
   - It exists. Name used in the press: "The GenAI Divide: State of AI in Business 2025", by the NANDA initiative of MIT, July 2025. I read Fortune (2025-08-18, READ) and VentureBeat (2025-08-21, READ), and Unite.ai (2025-09-12, READ). I did not open the report.
   - The claims in the press: about 5 percent of pilots reach fast revenue growth; the rest bring little measurable effect on profit and loss; bought or partnered tools reach deployment about 67 percent of the time, internal builds about one third as often; workers in 90 percent of surveyed companies use personal AI tools at work, while only about 40 percent of companies hold an official subscription (VentureBeat); the main barrier is a "learning gap" (tools do not keep feedback or adapt).
   - Criticism: VentureBeat says the 95 percent is about custom enterprise solutions, not about general tools (it quotes 40 percent reaching production for general tools, 5 percent for task-specific enterprise tools; this is a reading from a chart). HPCwire (2025-09-04) is described in a search summary as saying the number is given "without much explanation of how it was calculated" (SNIPPET, I could not open it). The Register says only 5 percent of custom tools reach production while other pages say 5 percent show profit effect; these are different measures. Fortune says firms were slow to share failure rates.
   - Use for this project: weak. Sample and definition are unclear; the "failure" is about revenue or profit effect, which a small internal platform may not target. The finding about personal tools used at work (shadow use) and the "learning gap" are the parts that connect to an internal platform: if the sanctioned tool is worse than the personal one, people leave it. The GSA study agrees in a small way: most GSA chat users also used other tools, and 39 "never" users were using another tool. This agreement is INFERENCE from two different sources.

## 7. Reference designs on Azure that section 8 of the Azure report does not hold

Section 8 of `Azure 部署调研.md` holds A (baseline Foundry chat), B (basic Foundry chat), C (`azure-search-openai-demo`), D (`openai-chat-app-quickstart`) and E (the AI gateway pattern as a snippet). New here:

### 7.1 `microsoft/azurechat` (READ GitHub page, 2026-12-07)

- License MIT. Archived by its owner on 2026-10-26, read-only. The page shows 460 commits, no release and no date of the last commit.
- Says: a "private chat tenant in your Azure subscription" with chat over your own files. Uses: Azure OpenAI, Entra ID (with scripts that make the app registration), managed identity and role-based access control (few keys), private endpoints "compliant with" the enterprise landing zone. The page did not name App Service, Cosmos DB or Document Intelligence; I could not confirm them from this page.
- Deploys with `azd up`, or a "Deploy to Azure" button, or GitHub Actions. An identity provider must be configured either way.
- State: archived, so it is a reference to read, not a base to build on. The page does not say what replaces it. I did not find it.

### 7.2 "Chat with your data" solution accelerator (READ GitHub page)

- https://github.com/microsoft/chat-with-your-data-solution-accelerator. MIT for code (the data folder is under CDLA-Permissive-2). Not archived. 1,061 commits, no release, no date seen.
- Resources: App Service, Application Insights, Azure Bot (optional Teams extension), Azure OpenAI, Document Intelligence, a Function App, AI Search, a storage account, Speech, and either Cosmos DB or PostgreSQL for the history.
- Needs: owner access on the subscription; approval for Azure OpenAI; a quota check; only four regions (Australia East, East US 2, Japan East, UK South); for the Teams extension a Microsoft 365 licence and the right to upload custom Teams apps. App authentication must be set after the deploy.
- The README says it is "not intended to be put into production as is". It has a model-version note that contradicts itself.
- Fit: it is closer to a knowledge product than to a platform for teams. It has no team-level agents.
- Added by the main agent on 2026-12-07, from GitHub's public interface for data about repositories. The address above is a fork that was made on 2025-10-14 (1 star, last push 2026-02-14). The source repository is https://github.com/Azure-Samples/chat-with-your-data-solution-accelerator (made 2023-06-06, 1,186 stars, MIT, not archived, last push 2026-12-01). The points above were read from the page of the fork. They may be older than the source repository. Read the count of commits, the four regions and the list of resources again on the source repository before relying on them. The main agent did not read the page.

### 7.3 Gateway in front of models: API Management as an "AI gateway" (READ Learn pages)

- Page "AI gateway capabilities in Azure API Management", date field 2026-05-29 (https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities, READ). Capabilities: a model API in the OpenAI form, the Anthropic Messages form (only in the v2 tiers, the page says), or Vertex form; MCP servers and agent-to-agent APIs; limits of tokens per minute or a quota per hour to a year, for any counter key such as a subscription key; a semantic cache with Azure Managed Redis; load balancing and a circuit breaker; managed identity to the model so no key is in the client; checks with Azure AI Content Safety; logs of prompts and answers to Azure Monitor; token metrics in Application Insights; a catalog in Azure API Center for APIs, MCP servers and skills.
- Page "GenAI gateway reference architecture using APIM" (date field 2026-01-14, READ). Subscriptions give each team its own access; a policy limits tokens per minute for each subscription; a token metric policy sends counts to Application Insights for charge-back; masking of personal data by a function that calls Azure AI Language or Presidio; the Premium tier gives several regions; a note that logging of full prompts and answers is limited by log size, and logs can lag 30 seconds to 15 minutes.
- Solution accelerator "AI hub gateway" (https://github.com/Azure-Samples/ai-hub-gateway-solution-accelerator, READ, MIT, 619 commits, no release date seen): API Management, Microsoft Foundry, Content Safety and Language service, Event Hubs, Cosmos DB, a Logic App, Log Analytics, Application Insights, a virtual network, a managed identity, API Center, Key Vault, optional Managed Redis. It needs Owner, or Contributor plus User Access Administrator, on the subscription. `azd up`; Bicep (Terraform in another repository). Some parts are preview. Usage dashboards in Power BI for cost allocation. Public access is the default for its Logic App.
- A new resource type: "Azure AI Gateway" (READ, two pages: overview ms.date 2026-10-23; Foundry page updated 2026-11-24). A managed gateway for model and MCP traffic, with aliases for models, tools published through gateway endpoints, a catalog, and its own portal and `az aigateway` command. It shares the resource provider `Microsoft.ApiManagement` with API Management but is a different resource type. The Foundry page says the integration is "rolling out gradually". I did not find whether it is generally available, its price, its regions, or whether it takes the Anthropic Messages form. Not read.
  - Added by the main agent on 2026-12-07, from search summaries only (SNIPPET). Microsoft's announcement calls it the "AI Gateway tier of API Management" and says that it is in public preview. The summaries name two regions, East US 2 and Sweden Central, and say that no price is announced. The resource type is `Microsoft.ApiManagement/aigateways`. Its "unified model API" is also a preview. It takes the OpenAI Chat Completions form and the Anthropic Messages form for the model behind it. Pages, not opened: https://techcommunity.microsoft.com/blog/IntegrationsonAzureBlog/ai-gateway-tier-of-api-management-now-in-public-preview/4540170 ; https://learn.microsoft.com/en-us/azure/api-management/ai-gateway-overview ; https://learn.microsoft.com/azure/api-management/unified-model-api
- Microsoft's own statement (READ, Foundry page): "A gateway isn't required"; for one team and one workload Foundry's own controls may be enough and the gateway "might add a runtime dependency and an operational surface".
- Prices read from the public Retail Prices API on 2026-12-07, region eastus, API Management: Developer unit 0.0658 dollars an hour (about 48 dollars a month at 730 hours); Basic v2 unit 0.20548 an hour (about 150); Standard v2 unit 0.9589 an hour (about 700); Premium v2 unit 3.83562 an hour (about 2,800). Calls: Basic v2 has a first tier at 0 and a second tier at 0.03 dollars per 10,000 calls (from 1,000 units of 10,000); Standard v2 0 for the first tier and 0.025 from 5,000 units. Monthly totals are my arithmetic (INFERENCE). Developer is meant for trials (INFERENCE from my general knowledge; not checked on a page today). Original tiers (Basic, Standard, Premium classic) were not queried.
  - Added by the main agent on 2026-12-07, from the same public interface and the same region. The four prices above hold. The older tiers, for one unit: Basic 0.2016 dollars an hour (about 147 dollars a month at 730 hours), Standard 0.9407 (about 687), Premium 3.829 (about 2,795). The Consumption tier has no hourly price: the first 100 units of 10,000 calls are at 0, then 0.035 dollars for each 10,000 calls (the answer does not say for which period the free amount counts). The page in the first bullet says that the Anthropic Messages form needs a v2 tier, so the older tiers matter only for a model in the OpenAI form (INFERENCE).
- Fit with this product (INFERENCE, not tried): the backend calls the model through the SDK with the project's own key and base address. A gateway would change the address and the key. Whether the SDK's Anthropic provider accepts the gateway's address and form is not checked. The first report says that a gateway buffering could harm streaming (Application Gateway); the same question applies to API Management and is untested.

### 7.4 What these designs have in common (INFERENCE from 7.1 to 7.3 and section 8 of the Azure report)

All use: an identity from Entra, a managed identity to the model, an application host, logs in Application Insights, deployment by `azd` with Bicep. Only the gateway design adds a place that holds team keys and token limits. None of them holds agents for several teams as a data model; that part is left to the application.

## What others do

| Who | What they built | What they chose | What went wrong or what they changed | Kind of evidence | Link and date |
|---|---|---|---|---|---|
| Shopify River and Aquifer | Agent in public Slack on a platform with sessions, harness, sandbox, profiles | Session as the durable thing; profiles as bundles; public by default; transcripts mined for skills | 2024 repository and Nix moves broke CI first; no cost, rights or model details given | ONE ACCOUNT, READ | https://shopify.engineering/under-the-river, 2026-05-28 |
| DoorDash (Nov 2025 post) | Platform of agents: workflows, single agents, deep agents, swarms | Start with fixed workflows for audited work; guardrails and provenance as core | No usage figures or failures in the summary; original not opened | ONE ACCOUNT, SECONDARY (ZenML) | https://www.zenml.io/llmops-database/building-a-collaborative-multi-agent-ai-ecosystem-for-enterprise-knowledge-access, 2025 |
| DoorDash Flux | Cloud sandboxes, MCP gateway, YAML playbooks for engineers | Move agents off laptops; public Slack threads | No failures reported; 130,000 tasks in a month (company figure) | VENDOR CLAIM via SECONDARY (InfoQ) | https://infoq.com/news/2026/08/doordash-flux-cloud-agent, 2026-08-31 |
| Stripe Kai | Agent for non-engineers on an open base | Configuration layer; 1,000+ federated skills; 500+ MCP tools; two-pass loading | Skill choice worsens past about 150; access model "in progress" | VENDOR CLAIM (customer story by the framework vendor), READ | https://www.langchain.com/blog/how-stripe-built-their-knowledge-ai-platform-on-deep-agents, 2026-08-03 |
| Uber MCP gateway and agent identity | Registry, proxy, token service, agent registry | Every tool starts disabled; owner approves each change; chain of actors in tokens | Context bloat from hundreds of servers; an agent's pull request hid its human starter | ONE ACCOUNT, READ | https://www.uber.com/blog/designing-mcp-gateway/, 2026-10-01; https://www.uber.com/blog/solving-the-agent-identity-crisis/, 2026-05-21 |
| Pinterest MCP | Hosted domain servers and a registry | Security, legal and privacy review before production; user token plus mesh identity | Time saved is owner estimates; date of numbers unclear | ONE ACCOUNT, SECONDARY (InfoQ) | https://infoq.com/news/2026/04/pinterest-mcp-ecosystem, 2026-04-01 |
| Block Goose | Open agent for all staff with curated MCP bundle | Pre-installed; read-only versus destructive marks; Databricks-hosted models | Local OAuth is "temporary" | ONE ACCOUNT, READ (first party) | https://dev.to/blockopensource/mcp-in-the-enterprise-real-world-adoption-at-block-ci5, 2025-04-22 |
| Ramp | Inspect, Laminar, Glass, router | Mixed models; cheaper tiers at night; stopped most fine-tuning | One agent debate on one change cost tens of thousands of dollars | ONE ACCOUNT, SECONDARY (podcast page) | https://newsletter.pragmaticengineer.com/p/how-ramp-builds-with-ai, 2026-12-02 |
| Walmart Element and WIBEY | Platform for agents; federated agents; MCP and agent-to-agent | Domain teams own agents; platform owns discovery | No numbers, no lessons | ONE ACCOUNT, READ | https://tech.walmart.com/content/walmart-global-tech/en_us/blog/post/wibey-announcement.html, 2025-08-29 |
| Instacart Ava | Chat page, templates, Prompt Exchange, Slack app on GPT models | Let users write and share prompts; Slack as a colleague | Next: knowledge retrieval, code execution | ONE ACCOUNT, READ, older | https://company.instacart.com/tech-innovation/scaling-productivity-with-ava-instacarts-internal-ai-assistant, 2023-09-07 |
| Thomson Reuters Open Arena | Model playground, tiles, RAG; 7 providers and 52 models in 2026 | Serverless on AWS, built in under 6 weeks (2023); governance in parallel | No failures stated; 70 percent "consistent" AI use is for all tools | ONE ACCOUNT, READ (company blog); SECONDARY for 2023 design | https://www.thomsonreuters.com/en-us/blog/how-thomson-reuters-is-using-ai-to-reimagine-how-we-work/, 2026-08-05; ZenML summary of an AWS blog, 2023 |
| JPMorgan LLM Suite | In-house assistant, 50,000 then 200,000 users | Staged access by division; consumer chatbots banned | Early ban on ChatGPT; no failure report | ONE ACCOUNT through press, older | https://fortune.com/2024/07/26/jpmorgan-chatbot-llm-suite-chatgpt-ai-machine-learning-wall-street-banking-finance/, 2024-07-26 (READ); American Banker 2025-05-22 (first lines only) |
| McKinsey Lilli | Firm-wide assistant, launched 2023 | Own knowledge; several model suppliers; prompt library and training | Usage figures vary between pages (72 or 75 percent) | VENDOR CLAIM about itself, SNIPPET | https://www.mckinsey.com/capabilities/tech-and-ai/how-we-help-clients/rewiring-the-way-mckinsey-works-with-lilli, no date seen |
| US GSA chat (GSAi, USAi) | Agency chat tool with a default model and two others | Prompts logged; not treated as federal records (press) | 35 percent used it; median 6 prompts; 52 percent said not in their workflow | MEASURED by the agency's evaluation office, small self-selected survey | https://oes.gsa.gov/projects/2533-evaluating-gen-ai-chat-tools/, 2025 (READ) |
| UK Redbox and DBT Assist | Open code for civil servants, then a department's own tools | Adopted another department's code in a month; moved to task tools with citations | Original retired December 2025; reason not given; no adoption numbers | ONE ACCOUNT, READ | https://digitaltrade.blog.gov.uk/2026/02/04/from-redbox-to-assist-building-ai-tools-that-balance-innovation-and-trust, 2026-02-04; https://github.com/i-dot-ai/redbox (MIT, archived 2026-01-09) |
| Prosus Toqan | Group assistant | Training in the tool; ten models | Page gives no numbers; a 15,000 monthly users figure is from a search summary | ONE ACCOUNT, thin (READ page); SNIPPET for numbers | https://www.prosus.com/news-insights/2025/beyond-the-hype-building-useful-ai-at-prosus, 2025-12-12 |
| Klarna Kiki, Morgan Stanley, Siemens, Bosch | Assistants for staff | Mostly vendor stories | Not checked | VENDOR CLAIM, SNIPPET | search summaries only; not linked as sources |
| MIT NANDA report | Study of pilots | Interviews, survey, public cases | See section 6, item 8 | Press pages READ; report not read | https://fortune.com/2025/08/18/mit-report-95-percent-generative-ai-pilots-at-companies-failing-cfo/, 2025-08-18; https://venturebeat.com/ai/mit-report-misunderstood-shadow-ai-economy-booms-while-headlines-cry-failure, 2025-08-21 |
| Microsoft azurechat, chat with your data, AI hub gateway | Azure accelerators | MIT code; managed identity; gateway with token limits | azurechat archived; chat-with-your-data "not for production as is" | VENDOR CLAIM, READ | https://github.com/microsoft/azurechat (archived 2026-10-26); https://github.com/microsoft/chat-with-your-data-solution-accelerator (a fork; the source repository is https://github.com/Azure-Samples/chat-with-your-data-solution-accelerator); https://github.com/Azure-Samples/ai-hub-gateway-solution-accelerator |

## What must be requested

Rows are for the approaches in these notes: a gateway in front of models, an internal registry of tools, a chat bot for a team chat tool, and the rules around them. Items that the two earlier reports already list are marked "listed" with their section; "new" means not listed there. "Azure report" is `Azure 部署调研.md`; "knowledge report" is `知识库调研.md`. Costs are rough; "not read" means I did not read a price. The column "who approves" is INFERENCE unless a source is named.

| Item | What it is | Which approach needs it | When | Rough cost | Who usually approves (INFERENCE) | What cannot be changed after creation | Listed or new |
|---|---|---|---|---|---|---|---|
| Azure API Management instance (a v2 tier if the Anthropic Messages form is needed) | A gateway between the application and the model that holds limits, keys per team and logs | A gateway for several teams | Later; not for the first build | Basic v2 about 150 dollars a month, Standard v2 about 700, Premium v2 about 2,800 (Retail Prices API, eastus, 2026-12-07; my arithmetic) | Platform team; sometimes a central API team that already runs one | Tier can be changed with limits; network mode is chosen at creation and some modes cannot be changed afterwards (not verified on a page today) | Partly listed: Azure report section 6.2 "later" row "API Management and Azure Managed Redis" (as a cache). The gateway use, tiers and prices are new |
| Azure AI Gateway (new resource type) | A managed gateway for model and tool traffic with aliases | Same as above | Later; check status first | Not read | Platform team | Not known | New. The researcher read no status, region or price. The main agent's note in 7.3, from search summaries: public preview, two regions (East US 2, Sweden Central), no price announced |
| Subscription key for each team or product | One key for each consumer in the gateway so that limits and cost are counted for each team | Charge-back and fair share of the model quota | Later | 0 | Platform owner | Not known | New |
| Roles to set up a gateway | Owner, or Contributor plus User Access Administrator, on the subscription (from the AI hub accelerator page); a role on the model resource for the gateway's identity ("Cognitive Services User" or the OpenAI one) | The accelerator or a hand-built gateway | Later | 0 | Subscription owner | Not applicable | Partly listed: Azure report 6.2 "role assignment right". Roles for the gateway are new |
| Event Hubs, Cosmos DB, Logic App for usage records | Streams and stores usage logs for charge-back dashboards | The AI hub accelerator | Later, optional | Not read | Platform team | Not applicable | New |
| Azure AI Content Safety | A service that checks prompts and answers | A gateway policy for safety | Later | Not read | Security team | Not applicable | New (not in either report) |
| Azure API Center | A catalog of APIs, MCP servers and skills | A registry of tools in the organization | Later | Not read | Platform team | Not applicable | New |
| Azure Managed Redis (semantic cache) | A fast store for a cache | A semantic cache at the gateway | Later, only if a cache is chosen | Not read here; see the cache note | Platform team | The choices of size and tier are limited after creation (not verified) | Listed: Azure report 6.2 "later"; cache notes of round 1 |
| Log Analytics workspace and Application Insights | Logs and token counts for each consumer | The gateway, the audit of tool calls | First build (logs), later (Insights) | First 5 GB a month free in Log Analytics, then 2.30 dollars a GB (Azure report 7.1) | Contributor | Retention rules may be set by policy | Listed: Azure report 6.2 (Log Analytics first build; Application Insights later) |
| Managed identity of the application with a role on the gateway | Lets the application call the gateway without a key | A gateway with identity checks | Later | 0 | Role owner | Not applicable | Listed in kind: Azure report 6.2 (identity and role rows); the role on the gateway is new |
| Virtual network, private endpoints, private DNS | Private paths to model, registry, gateway | A gateway in a private network; the AI hub accelerator lists a virtual network as required | Later, but the choice of network form is made at the start | Azure report 7: environment private endpoint 0.10 dollars an hour; others not read | Network team | Container Apps environment network type cannot change (Azure report 6.3) | Listed: Azure report 6.2 and 6.3 |
| Microsoft Entra app registration, redirect address, admin consent, limit by group | Sign-in by the organization's accounts | A shared platform for many teams; roles of teams by group | Soon | 0 | Entra administrators | Redirect addresses can be changed; the app's tenant type is chosen at creation (not verified) | Listed: Azure report 5.11 and 6.2 "soon" |
| Groups in Entra for each team and role | Groups used to say who may use which agent or tool | Registry rules like Uber's and Pinterest's (gate by group) | Soon | 0 | Identity team | Not applicable | New in this use (the Azure report lists "limit users or groups" for sign-in only) |
| Azure Bot resource and a Microsoft 365 licence, with the right to upload custom Teams apps | The bot that lets a team chat in Teams | A Teams extension (in the "chat with your data" accelerator) | Later, optional | Not read | Microsoft 365 administrator | Not applicable | New |
| Slack app approval (not Azure) | The company's Slack administrators allow a bot app | A Slack bot like River, Ava, Hermes | Later, optional | 0 | Slack workspace owner and security | Not applicable | New |
| Review by security, privacy and legal before a tool goes live | A written review of each new tool (Pinterest) | Any registry of tools | When the first tool is added | People's time | Security, privacy, legal | Not applicable | New. The knowledge report section 6 lists a review for data in a knowledge source, not for tools |
| Policy for what the assistant may be used for | A short page that says what data may be typed in | Any internal platform; asked for by users in the GSA study | At the first build | 0 | Compliance or data owner | Not applicable | New |
| Rules for who may read transcripts | A named group allowed to read logs of conversations | Shopify-style review of use; also needed for feedback | At the first build | 0 | Privacy and the data owner | Not applicable | Partly listed: cache and feedback note, section 6 (rules on keeping conversations) |
| Model quota and a token budget | Tokens per minute and a spend limit | Any shared platform | First build | 0 | Model provider or Foundry admin | Not applicable | Listed: Azure report 6.2 "model quota", 7.4 budget |
| Open-source code review (licence, who owns it) | A check before adopting a repository | Adopting a repository such as Redbox | Before adoption | 0 | Legal | Not applicable | Listed in kind: the project's AGENTS.md rule on borrowed code; the archive status check is new |

## What this means for this product

These are options. The owner decides. Everything about the product rests on the facts in the brief and on INFERENCE from the accounts above.

Today the product has one agent, one system prompt, one user group, no tools. Three questions come from the accounts: how to add tools without a mess, how to give teams their own agents, and how to count cost by team.

### Option A. Keep the current shape and write the rules first

- What: add no gateway or registry. Write on one page who owns an agent, who may enable a tool, who may read transcripts, and what may be typed in. Keep the number of tools and skills small, and write a list of tools in the repository.
- Cost: nearly none in code and Azure. The cost is the owner's time and some talk with a security or privacy person.
- Evidence: Uber, Pinterest and Stripe each had to add rules after growth (ONE ACCOUNT); the GSA study shows that users ask first what is allowed.
- What changes: nothing in the backend, the API, or the database. The repository gets a short rules page (the project's rule about documents needs the owner's approval for a new kind of document).

### Option B. A small registry of tools and a record of use inside the product

- What: a table of tools with owner, enabled flag and a description that needs an approval to change; a table of agents with an owner; a table of sessions with the user and the agent (the Uber and Shopify ideas on the smallest scale). All in Azure SQL Database.
- Cost: backend work (a permission handler in `backend/app/agent.py` that checks the table instead of refusing everything; the SDK notes of round 1 hold how tools are defined), a few tables, a small page for the owner. No new Azure resource.
- What changes: the backend (tool handler, checks), the database (3 to 4 tables), the frontend (an owner page, optional), the API (the agent id in the request; the stream format may need an event for tool use, which the SDK notes of round 1 cover).
- Risk: this is a new build of a part that products sell. The accounts show it is the hard part (Uber: the "connective tissue"). Keep it small.

### Option C. A gateway in Azure in front of the model

- What: API Management or Azure AI Gateway, with a key and a token limit per team, token counts to Application Insights.
- Cost: a monthly cost in the hundreds of dollars for a v2 tier in production (section 7.3), more roles, a new log path, and an untested path for streaming and for the SDK's Anthropic provider (INFERENCE, not tried). Microsoft says a single team may not need it.
- When it pays: when several teams share one model quota and one needs to be charged. Not before. INFERENCE.
- What changes: the base address and key in the backend's model settings; no change to the frontend or the database.

### Option D. Study an open platform for single ideas, do not adopt it

- Redbox (MIT, archived) and azurechat (MIT, archived) can be read for design. Both are archived. Round 1 and Researcher 8 hold the open platforms that are active.
- Cost: reading time. The risk of adoption is the one in section 3 (owner stops, differences to the SDK).

Which one the evidence favors: A first, with B when the first tool is added. The reasons are INFERENCE: the accounts that give lessons describe problems of scale (hundreds of tools, thousands of agents) that the product does not have, and the one cheap thing every account has is ownership and an audit record.

## What can only be learned by trying

- Whether a gateway in front of the model works with the Copilot SDK's Anthropic provider and the project's own key, and whether it keeps streaming of the answer. Not tried.
- Whether a Basic v2 or Standard v2 API Management instance takes the Anthropic Messages form on the owner's tenant and region. The doc says the form is for v2 tiers. Not tried.
- Whether the owner's organization already runs a gateway or an API catalog. If it does, the ask changes from "create" to "get access". Only the organization can answer.
- Whether users in the owner's organization behave like the GSA users: a small number of power users and many who try twice. Only a pilot shows it.
- Whether public conversation (Shopify, DoorDash) is acceptable in the owner's organization. A rights question, not a technical one.
- Whether a skill count or tool count harms a small model. Stripe says about 150 for top models. For a small model no figure was found. INFERENCE: it is lower.

## Not found or not verified

Most important first.

1. No first-party report of a leak or a serious wrong answer from an employee assistant. I searched once for this and found only Meta stories that are about other programs and came from secondary pages I did not open. Absence of a report is not absence of leaks.
2. No measured comparison of use by feature, or of work quality with and without the platform. The GSA study measures use only and is small.
3. Reasons why Redbox and azurechat were archived. Not on the pages I read.
4. The original DoorDash posts (Nov 2025 and Aug 2026) and the original Pinterest post: not opened (403 in the fetch tool). All details of them are second-hand.
5. McKinsey Lilli: only search summaries (two fetches timed out). Adoption figures (72 and 75 percent) differ and the "zero-trust" claim is not on McKinsey's pages.
6. Thomson Reuters Open Arena: the AWS post was not readable; the 2023 design is from a ZenML summary. The current design is not described anywhere I read.
7. JPMorgan LLM Suite: I have only press pages of 2024 and the first lines of 2025. How it is built is not public in what I read.
8. The MIT NANDA report itself. I did not open it. The numbers (95, 5, 67 percent; 150 interviews; 52 organizations; 153 leaders) are from news pages and conflict in places. I did not read the HPCwire critique.
9. Azure AI Gateway: status, regions, price, and whether it takes the Anthropic form. Not read. Classic API Management prices (Basic, Standard, Premium) were not queried. No test of streaming through a gateway. The main agent's two notes in 7.3 give the status, the regions and the missing price from search summaries, and the prices of the older tiers.
10. Block: the numbers 12,000 and "two sign-offs" are from search summaries only.
11. Klarna Kiki, Morgan Stanley, Siemens, Bosch: only search summaries; two are vendor stories.
12. The cases of Stripe Minions (coding agents) and Toolshed: not read, as they are about code. Kai is read.
13. Leads dropped: Airbnb (no assistant post found, in round 1), Genie of Uber (not found; Uber's posts are about QueryGPT, the MCP gateway and the Agent Builder), Wix and Zalando (only customer-facing assistants found), Mercado Libre (only a vendor case study found, not opened), Moody's, Goldman Sachs, Vimeo, Deutsche Telekom (nothing found). Notion and Slack are products and are in round 1.
14. Other public bodies than GSA and the UK were not searched (the GSA reports of the earlier "GSAi" come only from press summaries: Wired, FedScoop).
15. I did not look at the "Humphrey" tools of the UK government, nor at reports of the Australian or Estonian governments. They may hold more.
