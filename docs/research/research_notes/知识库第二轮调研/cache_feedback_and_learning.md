# The cache, feedback on answers, and learning from use

Researcher 3, round 1 of the second knowledge research. Written 2026-12-07 (US Eastern Time). Access date of every source: 2026-12-07.

## Method note

- Tools: a web search tool and a fetch tool that passes a page through a small model first. Quotes and numbers may be slightly off. I do not give any quote as exact. Numbers that matter should be checked on the page.
- READ means I opened the page. SNIPPET means I saw only a search-result summary. INFERENCE means my own reasoning.
- Kinds of evidence: MEASURED (I say who measured), VENDOR CLAIM, ONE ACCOUNT.
- READ in full or in the main part: Anthropic pages on prompt caching, pricing, memory tool and data retention (no date shown); Microsoft Learn pages on the API Management semantic cache policy (updated 2026-08-19), the enabling page (updated 2026-08-25), the Azure Managed Redis semantic cache tutorial (updated 2026-11-03), Copilot Studio themes (updated 2026-08-25, preview), feedback in declarative agents for Microsoft 365 Copilot (updated 2026-11-16); VentureBeat (2026-01-12); InfoQ (2025-11-14); abstract pages of arXiv 2502.03771, 2507.23158, 2605.25641, 2610.17544; repository front pages of GPTCache, Mem0, Letta, Graphiti, redis-vl-python, LiteLLM; Redis LangCache page; Langfuse user-feedback page.
- SNIPPET only: Open WebUI, Zendesk, Guru, Glean, Stack Internal, Snowflake and Databricks verified queries, Purview retention of Copilot data, Claude chat memory controls, KCS pages, MINJA, ACE, ICO, tool-result caching guides, the "62 to 92 percent" claim about vCache.
- Could not open: the Open WebUI evaluation page (404), the Glean feedback page (empty), the Azure Retail Prices API for Azure Managed Redis (HTTP 429, so no price). Pages I did not look for: ChatGPT, LibreChat, LangSmith, Arize Phoenix, MLflow, GitHub Copilot Chat feedback, Foundry tracing, LangChain caches. I say "not read" for them.
- Not mine: how an agent uses a database (Researcher 2), weights and retrieval (Researcher 1), Azure details and prices (Researcher 4), SDK facts (Researcher 5). Where I need an SDK fact I say so and leave it.
- Facts about the product (the runtime sets cache markers, the history is sent again when a conversation resumes from disk) come from the brief. I did not check them in the SDK source.

## Takeaways

1. At the price of the product's model, a response cache saves almost no money. Claude Haiku 5.5 costs $0.10 per million input tokens and $0.50 per million output tokens (READ, Anthropic pricing page, no date). INFERENCE: 10,000 questions of 2,000 input and 500 output tokens cost about $4.50. A cache must earn its keep through speed or steady answers, not money.
2. Prompt caching by the provider is the one cache that is safe and cheap to use. A read costs 0.1 times the input price (Haiku 5.5: $0.01 per million tokens). An entry lives 5 minutes, or 1 hour at a 2 times write price. Changing the tool list or system prompt breaks it (READ, VENDOR CLAIM, Anthropic docs).
3. A semantic cache gives wrong answers by design: a near match is not the same question. Microsoft's own page says it can return answers that are "incorrect, outdated, or unsafe" (READ, vendor). One account saw "cancel my subscription" match "cancel my order" at a threshold of 0.85 (READ, ONE ACCOUNT).
4. Measured studies of semantic caches are few and mostly vendor or single-team. The best independent-looking one is a banking FAQ test with 100 questions. Its false-hit rate went from 99 percent to 3.8 percent after cleaning what goes into the cache (READ, MEASURED by one author).
5. API Management can run a semantic cache for the Anthropic Messages API, but only on its v2 tiers, and it needs an embedding deployment plus Azure Managed Redis with the search module chosen at creation (READ, vendor docs). I could not confirm that it works with streaming answers.
6. If a semantic cache is built, the safe shape is narrow: only a first question, no tools, a cache per team, a version of the knowledge in the key, a short life, and a strict threshold. No product I read does more than this with confidence.
7. Ratings are few and biased, and I found no measured rate for them. Implicit signals (rephrasing, "no, I meant...") are real but noisy (READ abstract, EMNLP 2025 paper). The feedback table must store the answer, the knowledge version and the tools used, or a rating cannot be acted on.
8. The products that close the loop from use to knowledge all put a person in front of the change: Intercom, Zendesk, Guru, Stack Internal, Copilot Studio, Snowflake verified queries, Databricks Genie (vendor docs, SNIPPET for most). Glean says feedback does not retrain answers by itself (SNIPPET).
9. I found no measurement that a deployed loop from conversations to a document knowledge base raises answer quality. One 2026 paper claims it in a production test but the abstract gives no numbers (READ abstract). The loop is a plausible practice, not a proven one.
10. Memory that an agent writes by itself is the highest risk. A paper on query-only memory attacks reports up to 98.2 percent injection success by its authors (SNIPPET, earlier version). Another 2026 paper shows stale memories give wrong answers silently (READ abstract). Keep such memory per user, small, visible and deletable.

---

## 1. The kinds of caching, told apart

### 1.1 Prompt caching by the model provider

Evidence: Anthropic documentation, READ, no date shown on the pages. VENDOR CLAIM about its own service.

- What it is. The provider keeps the processed form of the start of a prompt. A later request with the same start is cheaper and faster. It does not store or reuse answers. The model still writes a new answer each time.
- Order of the prompt: tools, then system prompt, then messages. A change at one level breaks that level and every level after it.
- Life of an entry: 5 minutes by default. Every read renews it at no cost. An option gives 1 hour. The clock starts when the request that writes or reads the entry starts.
- Prices, from the pricing page. Multipliers on the input price: 5-minute write 1.25, 1-hour write 2, read 0.1 on most models.
  - Claude Haiku 5.5 for prompts up to 100,000 tokens: input $0.10, 5-minute write $0.125, 1-hour write $0.20, read $0.01, output $0.50, all per million tokens. Above 100,000 tokens in one prompt the prices are five times higher, and the page says cache reads count in that length.
  - Claude Haiku 4.5: input $1, read $0.10. Claude Sonnet 5.5: input $2, read $0.10 (0.05 times).
- Smallest size that can be cached: 512 tokens for Haiku 5.5 and Sonnet 5.5. 4,096 tokens for Haiku 4.5. A shorter prompt is processed without caching and no error is returned. The reply shows `cache_creation_input_tokens` and `cache_read_input_tokens`, so the product can see whether it works.
- What breaks it: a change of the tool list breaks all three levels. A change of the system prompt, a switch of citations, or a switch of web search breaks system and messages. A change of `tool_choice` or adding or removing an image breaks the messages. A change of the thinking setting breaks the messages. A cache miss looks back up to 20 blocks for an earlier write.
- Who shares it: caches are not shared between organizations. Workspaces are separate on the Anthropic API and on Microsoft Foundry.
- It is not on Amazon Bedrock in the automatic form (the page says a 400 error). Not relevant here, since the provider is the Anthropic API.
- Data handling: the page on data retention says prompt caching is eligible for zero data retention. The prompts and outputs are not stored. Processed forms and hashes are held in memory for the life of the entry (READ, VENDOR CLAIM).
- Savings reported: the pricing page says a 5-minute write pays back after one read, a 1-hour write after two reads. No measured hit rates from real products were read.
- How it gives a wrong answer: it does not. The risk is only cost and speed. A cache miss costs 1.25 times the input price for the part written.
- For this product (INFERENCE, since the SDK was not checked):
  - A user who answers within 5 minutes gets reads on the whole history. A user who comes back later pays a write on the history again, and 1.25 times costs only a quarter more than no cache. With Haiku 5.5 and a history of 10,000 tokens, that is $0.00125 against $0.001.
  - Money saved is tiny at this price. The gain is speed on long prompts.
  - A system prompt with a date or a user name at the start breaks the cache for everyone. The docs say to put changing text after the last cache marker.
  - Tools: when a later round adds a tool, or lists tools by user, the tool list changes between users and no one shares the start of the prompt. Give every user the same tool list and system prompt, and filter in the tool code.

### 1.2 An exact cache of answers

Evidence: none read. INFERENCE only.

- How: the key is a hash of the whole prompt (system prompt, history, question). A hit returns the stored answer.
- Hit rate: in a chat product with free text and a history, almost zero except for a first question typed the same. One account reports 18 percent exact duplicates among 100,000 queries in a customer-facing system (READ, ONE ACCOUNT, VentureBeat 2026-01-12). That system had many repeated questions. An internal assistant for several teams may differ.
- Wrong answers: the same as a semantic cache for stale answers, but no false hits. The key must hold the knowledge version and the user's team.
- Cost to build: a table in the existing database with a hash column is enough. It needs no embedding and no new Azure resource.

### 1.3 A semantic cache

Covered in section 2.

### 1.4 Reuse inside a conversation and across a user's own conversations

- Inside one conversation: the history is sent again each turn. Prompt caching (1.1) is what makes that cheap. Nothing else is needed. The product's session files already keep the history.
- Across one user's conversations, for a short time:
  - Claude chat products keep memory as a set of topics, not as an end-of-chat summary. Members of Team and Enterprise plans can turn it on or off unless an administrator turned it off. Incognito chats are not saved to memory (SNIPPET, Anthropic help pages and news, 2025). Retention of the memory itself: not found.
  - The Anthropic API has a memory tool. It is client-side: the model asks to read, write, rename or delete files under `/memories`, and the application runs the operation on its own store. Its status on the page is "stable". It works with Haiku 5.5 and with Microsoft Foundry. It is eligible for zero data retention because the application holds the data (READ, VENDOR CLAIM, no date). The page tells the application to guard against path traversal, to cap file size, to expire old files and to remove sensitive data.
  - Whether this works inside the Copilot SDK's runtime is a question for Researcher 5. I did not check.
- Wrong answers: a memory of an old fact. See section 4.4.

### 1.5 A cache of tool results

Evidence: SNIPPET only (AWS Well-Architected agentic lens pages, an OpenReview paper on tool caches, framework docs; all undated in my view). VENDOR CLAIM and one paper.

- How: store the result of a tool call (a database query, a document search) under a key of the tool name and its arguments, with a life.
- Reported advice, the same in every source: a life for each tool by how fast its data changes; never cache real-time data; clear a tool's cache after a write; listen for change events where the source can send them. AWS lists caching tool results with no life and no invalidation as a common mistake that gives answers that look fresh but are old (SNIPPET).
- Wrong answers: stale data; a result that belongs to one user's rights returned to another. The key must include the identity or the rights that the query ran under.
- For this product (INFERENCE): a document search over files in a read-only share needs no cache; reading a file is fast. A database query result cache needs a life of minutes and the identity in the key. Researcher 2 decides whose identity runs the query.

---

## 2. The semantic cache in depth

### 2.1 What the owner asked

"Cache the users' conversations and reuse them in the short term." There are two meanings, and they need different answers.

- Meaning A: reuse the history inside a user's own conversation. That is prompt caching (1.1). It is safe.
- Meaning B: a question from user B gets the answer that was made for user A a few minutes before. That is a semantic or exact cache of answers. It has many ways to fail. The rest of this section is about B.

### 2.2 When it is safe, and when it is not

My reading of the sources (INFERENCE where I say so). The cache is safe to consider when all hold:

| Condition | Why |
|---|---|
| The answer depends only on the question text and on public knowledge | No user rights, no personal data |
| The question has no earlier turns in the conversation | A follow-up like "and for the second one?" has no meaning alone. A gateway with `max-message-count` skips long conversations (READ: API Management attribute). One production gateway reportedly skips the cache after 3 messages (SNIPPET, a vendor write-up) |
| The agent called no tools, or only tools that read stable knowledge | A query result or a "today" answer ages quickly |
| The knowledge has a version that is part of the key | A changed document must not give an old answer |
| The life is short, and set by the kind of content | See the table of lives below |
| A wrong answer costs little | The InfoQ study and Microsoft both warn |

Ways it fails, from the sources:

- A false hit: a near match that is another question. VentureBeat ONE ACCOUNT: with a threshold of 0.85, "cancel my subscription" matched "cancel my order". The team moved to thresholds per type of question (0.94 for FAQ, 0.97 for transactions, 0.88 for product search) set on 5,000 pairs labeled by three people. They report 0.8 percent of hits as wrong and 0.3 percent more complaints. Self-reported, not checked by others.
- InfoQ (READ, 2025-11-14, one author, a test on 100 banking questions): wrong matches such as account closure routed to cancelling an automatic payment (84.9 percent confidence). At a threshold of 0.7 some embedding models gave 99 percent false hits; the best gave 19.3 percent. After loading 100 good questions and 300 near-miss distractors, and after filtering out short, vague or broken queries, false hits fell to 3.8 percent for the best model. The author says the contents of the cache matter more than the search tuning. The test is small and on one subject.
- vCache (READ abstract; Berkeley, TUM and others; first posted 2025-02-06, version 5 on 2026-02-21; accepted at ICLR 2026): it says one global threshold gives no guarantee, and that correct and wrong hits have overlapping similarity scores. It learns a threshold for each cached prompt and lets the user set a highest error rate. The authors report up to 12.5 times more hits and 26 times fewer errors than static thresholds. MEASURED by the authors on benchmarks they release. A search summary says a later paper found vCache's guarantee holds against the model's own answer, not against the true answer, and that 62 to 92 percent of hits were wrong against gold. I could not find that number on the paper's abstract page, so treat it as unverified.
- Stale after the knowledge changed: VentureBeat ONE ACCOUNT used lives of 4 hours for pricing, 1 day for product information, 7 days for policy, 14 days for general FAQ, plus events when a source changes, plus a daily check of a sample whose regenerated answer differs (similarity below 0.90). A 2026 paper (READ abstract, arXiv 2610.17544, submitted 2026-10-13) says reused memories and caches give silent wrong answers after facts change, and that counters of successes and failures notice slowly. Its numbers: counter-based memories served 7.0 to 13.5 times more stale answers than certified ones on edited multi-hop facts; 35 to 73 times on code tasks. The abstract is about reuse in general, not only semantic caches.
- Privacy between users: Microsoft's tutorial says not to share one unpartitioned cache; partition by tenant, user, model, prompt version, tool-set version and safety-policy version (READ, vendor, updated 2026-11-03). The API Management policy has `vary-by` for this.
- The answer depended on who asked: partition the key by the team or the set of rights. A cache for each user has almost no hits across users, so it keeps only repeats by the same person.

### 2.3 What the tools do

| Tool | What it is | Needs | License and state (as I read it) |
|---|---|---|---|
| API Management policies `llm-semantic-cache-lookup` and `llm-semantic-cache-store` | A gateway policy. Checks the cache before the call to the model, stores after | A gateway in front of the model; an embeddings backend; Azure Managed Redis as the external cache with the search module (RediSearch), which "can only be enabled when you create" the cache | Azure service, not a licence. Docs updated 2026-08-19 and 2026-08-25 (READ) |
| Azure Managed Redis with RedisVL `SemanticCache` | The cache is in the application. RedisVL is the client library | Redis with RediSearch, an embedding model, TLS and Entra sign-in | RedisVL: MIT (READ front page); release date not shown. The tutorial says semantic caching is "an application or gateway pattern, not a separate Azure Managed Redis managed feature" (READ, updated 2026-11-03) |
| Redis LangCache | A managed service with a REST API. It makes the embeddings itself | Redis Cloud. The page says it is in preview: public preview on Redis Cloud, private preview for self-managed on Kubernetes with a licence key | Commercial. Not Azure's own. READ, no date. I did not find if it is sold on Azure |
| GPTCache | A Python library, "fully integrated with LangChain and llama_index" | A vector store and an embedding model | MIT (READ). The page shows no release and no commit date. The page says the maintainers no longer add support for new APIs or models (summary of a small model, check it). I treat it as little maintained: INFERENCE |
| LiteLLM | A proxy and library for many model providers | Its front page (READ) does not mention semantic caching at all | The front page did not state the licence. It names a "Commercial License" for enterprise parts. I did not confirm the core licence from the page |
| LangChain caches | Not read | Not read | Not read |

API Management in detail (READ, vendor docs):

- Supported model APIs: OpenAI Chat Completions or Responses, Anthropic Messages ("currently supported in API Management v2 tiers"), Google Vertex AI. The header says "all tiers", so the Anthropic line is the exception to read carefully.
- So yes for the Anthropic Messages API, on v2 tiers. I did not find any page about Claude through Microsoft Foundry in API Management for the cache. Foundry offers Claude (Anthropic pricing page, READ), and the policy matches on the API shape, so it may work for the Anthropic-shaped route: INFERENCE, not confirmed.
- The enabling page's steps use Azure OpenAI models for the chat and for the embeddings. The embedding deployment is always needed, whatever the chat model is.
- Settings: `score-threshold` from 0.0 to 1.0, lower is stricter. The page says to start at 0.05, and that "above 0.2 may lead to cache mismatch". `ignore-system-messages` (recommended true), `max-message-count`, and `vary-by`. The store policy has a `duration` in seconds.
- It warns that a user who can write policies can send embedding calls through any backend using the gateway's identity. A rate limit should follow the lookup.
- Streaming: not found. No page I saw says whether a streamed answer (Server-Sent Events) is stored or served from the cache. This must be tried. A cached answer returned in one piece would also change what the browser sees: the project's own message format expects events.
- Prices of the gateway tier and of Managed Redis: not read. Researcher 4 covers them. The Retail Prices API refused me with HTTP 429.
- The product's runtime calls the Anthropic API directly with the project's own key. To use a gateway the runtime must send its calls to the gateway's address. Whether the SDK allows a custom address for the Anthropic provider is for Researcher 5. INFERENCE: it probably does, since "bring your own key" modes usually have a base URL, but I did not check.

### 2.4 Options for this product

| Option | What it gives | Cost and risk |
|---|---|---|
| A. No answer cache. Use prompt caching only | Safe, nothing new to request | No savings on repeated questions. With this model's price the lost savings are small (takeaway 1) |
| B. Exact cache of first questions in the existing database, per team, with the knowledge version in the key | Cheap, no embedding, no new Azure part | Hit rate unknown, probably low. Needs a version number for the knowledge |
| C. Semantic cache in the application (a table with a vector column in Azure SQL Database, or Redis) | More hits | An embedding deployment; a threshold to tune on real pairs; false hits; a test set of must-match and must-not-match prompts (the Microsoft tutorial says to build one) |
| D. Semantic cache in a gateway (API Management v2 and Managed Redis) | No application code; one place for rate limits and logs | Most new parts to request; streaming unknown; Redis module fixed at creation; the runtime must be pointed at the gateway |

What the evidence favors (INFERENCE): A now. If the owner wants B or C later, measure first how many questions repeat, with a log of questions (the feedback table in section 3.4 gives it). Do not build a semantic cache before there is a log that shows repeats. Money is not the reason at this price.

---

## 3. Feedback on answers

### 3.1 How products and platforms collect it

| Source | What it collects | What is stored or who sees it | Evidence |
|---|---|---|---|
| Microsoft 365 Copilot and its agents | Thumbs, and with policy on: comments, screenshots, log files and content samples such as the prompt and response, contact email | Administrators can turn off sending feedback to Microsoft, and can turn off including logs and content samples; all six policies default to on. A Global Admin can send diagnostic logs for a named user. | READ, Microsoft Learn, updated 2026-11-16, vendor docs |
| Copilot Studio | Thumbs up or down with an optional comment. Per theme: total questions, answered share, sampled quality (Good or Poor with a reason), reactions | Reading the questions needs the role Bot Transcript Viewer and transcripts saved in Dataverse. Preview. | READ, updated 2026-08-25, vendor docs |
| Open WebUI | Thumbs. A leaderboard of models with an Elo score. In a comparison of several models, one rating covers all | Feedback row with a JSON `data` field (rating, model id), a `meta` field and a `snapshot` of the chat. Admins see the leaderboard | SNIPPET; the storage details come from copies of the code on a third-party site, not the official repository |
| Langfuse | A score attached to a trace: name, value (1 or 0 as a true/false type), optional comment. The backend sends the trace id to the browser as the message id | Scores filter traces, for example `user-feedback < 1`. Queues for experts to annotate traces. The page advises a separate key that can only write scores | READ page (no date); licence not stated on the page; annotation queues SNIPPET |
| Glean | Thumbs. Admins can send the feedback to a mailbox or into a ticket system | The docs say ratings are for review and troubleshooting, not for automatic retraining, "since not helpful can have several causes" (summary) | SNIPPET, vendor docs |
| Zapier chatbots, Calabrio, Adobe, IBM watsonx, Streamlit | Thumbs in many flavors | Not read | SNIPPET of search list only |

Not read: ChatGPT, Claude, GitHub Copilot Chat, LibreChat, LangSmith, Arize Phoenix, MLflow, Foundry tracing. I know no fact about them that I can source today.

Signals with no click:

- A 2025 paper (READ abstract: Liu, Zhang, Choi, EMNLP, first posted 2025-07-30) studies feedback inside real chat logs (WildChat and LMSYS). Its title says the feedback is "noisy as a learning signal". Results were mixed: feedback text helped on short questions and not on long, hard ones. It is about training a model, not about improving a document knowledge base.
- An older Amazon paper (arXiv 2010.12251, 2020, older, SNIPPET) lists rephrasing, "no, I said...", and frustrated words as signs of unhappiness.
- A 2026 paper title "Beyond Fluent Responses" (arXiv 2611.13894, SNIPPET) reports about 17.8 percent of English interactions in its data with self-reported dissatisfaction labels. I did not read it, so I do not know the data.
- Copy, regenerate and give up: I found no measured study. INFERENCE: a copy can mean "good" or just "I need the text". Treat each as a weak hint to find chats to read, not as a score.

### 3.2 How many users rate, and the bias

- Rate of rating: I found no measured number. Searches gave only vendor docs. One account says users stop rating if they never see change (a chatbot vendor page, SNIPPET, qualitative). Social Intents says ratings only catch people who bother, and that the worst failures never show up in ratings. Only reading transcripts finds them (SNIPPET, vendor).
- Earlier notes already have: Fiddler's detailed feedback leaned negative (2023); a course page claims visible buttons raise feedback about five times (SNIPPET, marketing, unverified).
- Bias, my reading (INFERENCE): people rate extremes; people who rate are not the users who gave up; a thumbs-up on a fluent but wrong answer is common; with a small team the numbers are too small for statistics. So the first use of feedback is as a list of chats to read, not as a measure.

### 3.3 What teams do with feedback

- Read it, label it, and use failures as test questions: Hamel Husain's advice in the earlier notes (2024-03-29). Copilot Studio gives a button to turn the questions of a theme into a test set of up to 100 questions (READ).
- Send it to a person who owns the content: Glean (mailbox or ticket), Intercom (earlier report).
- Not to retrain automatically: Glean docs, Databricks Genie "does not automatically learn" (SNIPPET).

### 3.4 A small data model in SQL for this product

This is a design I propose (INFERENCE). It stays inside the existing database and needs no new Azure resource.

Today only two tables exist and the text of the conversations is only in session files on an Azure Files share (brief). A rating needs the text of the answer next to it, because the session file may be moved, may grow, and is hard to query. So the first change is to store each answer.

- `messages` (one row for each user message and each answer)
  - `message_id`, `conversation_id`, `user_id`, `role`, `text`, `created_at`.
  - Why: a stable id for the browser to attach a rating to; a text you can read and search. This is a decision on where conversation text lives. It also decides who can read it (section 6).
- `answer_trace` (one row for each answer)
  - `message_id`, `model`, `prompt_version`, `knowledge_version` (for example the commit of the knowledge folder), `tools_called` (JSON text), `documents_read` (JSON text), `input_tokens`, `cache_read_tokens`, `output_tokens`, `latency_ms`, `from_cache` (yes or no).
  - Why: a thumbs-down is useful only if you can tell which document and which version produced the answer. Token counts show whether prompt caching works. Which of these the SDK gives as events is for Researcher 5.
- `answer_feedback`
  - `feedback_id`, `message_id`, `user_id`, `rating` (-1, 0, 1), `reason_code` (a short list: wrong, out of date, missing, too long, other), `comment`, `created_at`. One user, one message, one row, so a change replaces the old row.
  - Why: a list of reasons is quicker for the user than free text and can be counted. The free text is private and is the part to treat with care.
- `usage_signal` (optional, later)
  - `message_id`, `user_id`, `kind` (copy, regenerate, rephrase_next), `created_at`.
  - Why: a list of chats to read; no score.
- `knowledge_proposal` (section 4)
  - `proposal_id`, `kind` (new, change, remove), `target_path`, `draft_text`, `source_message_ids`, `status` (draft, in_review, accepted, rejected, expired), `proposed_by` (person or model), `reviewed_by`, `reviewed_at`, `decision_note`, `change_request_url`.
  - Why: the review step is a row you can count, and nothing reaches the knowledge folder without a reviewer.

Who can read: the user's own rating; the owner of the knowledge area reads the answer, the reason and the documents read, but the user's name should be hidden by default (INFERENCE). Access to full text is a separate right from access to counts.

---

## 4. From use to better knowledge

### 4.1 Finding gaps and grouping questions

- Copilot Studio themes (READ, preview, updated 2026-08-25): once a week it groups the last week's questions that triggered a generated answer into up to 10 themes, and each day files new questions into them. It needs at least 50 questions from 50 sessions in 7 days. A theme shows total, answered share, sampled quality and thumbs. The page itself notes that "triggered a generated answer" is not "has an answer". Needs the role Bot Transcript Viewer and transcripts in Dataverse. Drill-down shows the last 30 days and up to 100 questions for each theme. Vendor docs; no accuracy number.
- Zendesk (SNIPPET, Zendesk help center, dates not seen): a report of "knowledge gaps" counts tickets the AI agent could not answer from the help center; a button creates an article draft; after publication the article is re-indexed in minutes. A newer knowledge assistant suggests articles from common ticket topics and saves them as drafts for editing. Some pages are marked early access. Humans publish.
- Intercom (earlier report, section 5.4): compares unanswered questions with human replies, proposes edits, a person with rights accepts; weekly check; 4-week expiry.
- A 2026 paper (READ abstract, arXiv 2605.25641, Hazoom, Patel, Talmor, Hope, submitted 2026-05-25): turns user corrections in deployed business assistants into short "nuggets" and rewrites each one until the assistant can retrieve it. It says it improves how well corrections are found and used, and that a controlled production test measured user satisfaction. The abstract gives no figures. Not read in full.

### 4.2 A model drafts, a person reviews

- Guru (SNIPPET, Guru help center and blog): Slack threads can be turned into drafts that go to a subject-matter expert for verification. Verification is by an assigned person or group. "Knowledge agents" run each night and can verify or unverify content by rules, with unverify rules run first; a rule can look for dates in text. I found no fixed expiry of verified status.
- Stack Internal (SNIPPET, Stack Overflow blog, 2025-11-12 and 2025-11-18): "Knowledge Ingestion" turns content from Confluence, Teams, Slack and ServiceNow into questions and answers, "AI plus human validation". A Teams app turns a thread summary into a question and answer. It has an MCP server for tools to read the verified knowledge. Details of the review step: not read.
- Glean (SNIPPET): a person marks a document as verified; verified results show a badge; owners can see what users want verified. A patent filing mentions verification and its age as a ranking input (a patent is not a product description).
- Karpathy's "LLM wiki" (earlier notes, 2026-04-04): the model writes pages with a lint pass; one person's idea.
- INFERENCE for this product: the model drafts a change as a file diff in the knowledge folder; a person in the owner role accepts it in a pull request. This is the loop in the target design and the same shape as Intercom and Zendesk.

### 4.3 Knowledge-centered service (KCS)

- What it is: a practice for support teams run by the Consortium for Service Innovation. In the Solve loop, people write or improve an article while they solve a case, and link the article to the case. In the Evolve loop, the team looks at patterns in the use and links and improves the process (SNIPPET, KCS v6 guide pages and Salesforce Trailhead).
- Metrics named: reuse (using an existing article as is), improve, create, link accuracy, and a "Solve Loop Index" that adds them. A worked example reaches 63 percent (SNIPPET).
- Evidence: I found no published before-and-after numbers or case studies on the public pages. The worked examples are in a members-only workbook. So KCS gives the habits (write the article at the moment you solve; link the article to the case; review by how much an article is reused), not proof.
- Fit: KCS assumes a support team where each case ends with a person fixing content. In this product the "case" is a chat and the person is a knowledge owner. INFERENCE: take the idea of links between an answer and the article that served it (our `documents_read`) and of counting reuse.

### 4.4 Memory the agent writes by itself

- Claude chat memory (SNIPPET): topics saved as you chat; user and administrator controls; reset is permanent; no retention rule found for memory itself.
- Claude memory tool (READ, see 1.4): client-side files that the application stores. Advice on the page: validate paths, cap size, expire old files, strip sensitive data.
- Mem0: Apache-2.0 (READ front page). 70.1k stars. It states LoCoMo scores of 71.4 for the old method and 92.5 for a new one, 7.0K tokens per retrieval, 0.88 s median. The page says these come from its managed platform with "proprietary optimizations not available in the open-source SDK", and it runs the benchmark itself. VENDOR CLAIM. Latest release: not shown.
- Letta: Apache-2.0 (READ). 25.7k stars. "Platform for stateful agents". Latest release: not shown. An earlier note of the first research had a Letta file-based memory test (A13).
- Zep and Graphiti: Graphiti is Apache-2.0 (READ), 33.4k stars; it builds temporal knowledge graphs. The page says Zep is the managed service and Graphiti is the part you host yourself. I could not tell if a free Zep edition still exists.
- ChatGPT memory and memory files of coding agents: not read.
- Risks:
  - A wrong fact that stays: a 2026 paper (READ abstract) says memories give silent wrong answers after the facts change and that simple counters notice late. See 2.2.
  - Poisoning by a user: MINJA (SNIPPET; arXiv 2503.03704, first posted 2025-03, revised 2026-02; NeurIPS 2025 and ICLR 2026 listings). An attacker with only the normal chat can plant records in memory. The authors report 98.2 percent injection success and 76.8 percent attack success in an earlier version. Results are from the authors; no independent check found. It matters when memory is shared between users.
  - A private fact of one user reaching another: shared memory or a shared cache with no partition. Scope memory by user, and keep team knowledge in the reviewed folder, not in agent-written memory (INFERENCE).
- Roles each design needs (INFERENCE):
  - Per-user memory: no reviewer; the user can see, edit and delete it; an expiry; an administrator off-switch.
  - Team knowledge drafted by a model: a named owner for each area with the right to accept, plus a backup.
  - A cache: an owner who can clear it.

### 4.5 Does the loop help? Measured evidence

I looked again, as the brief asks. Result: I found no study that measures, on a deployed document knowledge base, the answer quality before and after a loop that turns conversations or feedback into knowledge edits.

- The closest: arXiv 2605.25641 (above), claims a production test of satisfaction. No numbers read. Authors and the vendor of the system are unclear.
- Pistis-RAG (arXiv 2407.00072, SNIPPET): accuracy from 49.6 to 52.6 in one setting and 77.9 to 83.4 in another, with simulated feedback on open data. Not a live deployment.
- ACE, "Agentic Context Engineering" (arXiv 2510.04618, ICLR 2026, SNIPPET): a growing playbook of lessons in the prompt. On the AppWorld benchmark of tasks with apps, about 78.3 against 70.7 for the base model (my reading of a figure from a summary; the exact mapping is unconfirmed). Measured by the authors on agent tasks, not on a document knowledge base.
- 2610.17544 (READ abstract): shows the danger, not the gain.
- Vendors give no numbers: Intercom, Glean, Zendesk, Guru, Copilot Studio (earlier report and this section).

So: use the loop because it is a normal, cheap practice with a person in it. Do not expect a measured gain. Measure it yourself with the test questions of the earlier report (section 5.5): run them before and after each accepted change.

---

## 5. Using the work itself

- Verified queries. Snowflake Cortex Analyst (SNIPPET, Snowflake docs): the system suggests common questions from usage and query history; a person checks the SQL and adds the pair to a list of verified queries; the model uses the list. The docs warn that wrong verified queries hurt accuracy. Databricks Genie (SNIPPET, Databricks docs): "does not automatically learn or change its behavior" from feedback; feedback is visible to people with manage rights; positive feedback on a response with a join or expression can prompt a suggested SQL snippet that space managers approve. A Microsoft engineering blog (2026-05-07, SNIPPET) describes using Genie's feedback to save and reuse correct SQL patterns. All vendor docs; no numbers on gain here. Accuracy of text-to-SQL is Researcher 2's.
- INFERENCE for this product: a "checked query" is a row or a file: question, SQL, the tables used, who checked it, the date, the schema version. It is a knowledge entry of the same kind as any other, and goes through the same review. It expires when the schema changes.
- Skills and playbooks learned from solved tasks: ACE (above) and the second 2026 paper show gains on benchmarks and the danger of stale lessons. Agent Skills of Anthropic are stored files and are not eligible for zero data retention, by the data page (READ). Nothing here is tested on business documents.
- A document that was written, or a correction in the next message: the paper 2605.25641 is about corrections. The loop is the same: capture, draft, review, accept.
- Risks: a checked query that is right today is wrong after a schema change; a lesson from one user's special case spreads to all; the model drafts an entry that sounds right. Each accepted entry needs an owner, a date of review and a way to find it again (fields at the top of the file, see Researcher 1).

---

## 6. Rules on keeping conversations for these purposes

This is not legal advice. Sources are general. I read no statute text. The points below are the usual themes, and each needs a check with the organization's privacy or legal people.

- Notice and consent. People should be told that chats are stored, who can read them, and for what (for example to improve answers). Some organizations need a basis other than consent for staff data; I did not research that. The UK data protection authority's workplace monitoring guidance (2023-10, SNIPPET) says monitoring must be necessary and proportionate, and a data protection impact assessment is expected for high-risk cases. It is about monitoring staff, which reading chats can be. Its guidance on AI is under review (SNIPPET, commentary).
- How long. Public examples: one authority's own chatbot notice keeps chat contents 12 months for training and analysis (SNIPPET, example not a rule). A university notice says prompts and history count as personal data and follow its retention schedule (SNIPPET). A fixed life with automatic deletion is the common pattern. INFERENCE: pick the life before the first user.
- Who reads. In Microsoft's products: reading content needs a role (Copilot Studio: Bot Transcript Viewer, READ; Copilot diagnostic logs: Global Admin, READ). Audit logs record that an interaction happened but not its text, as a Microsoft community post of May 2026 says (SNIPPET). Retention policies and eDiscovery holds did not yet apply to Copilot memory items in that post (SNIPPET). In Claude chat products, administrators set organization retention (the data page, READ) and can turn memory off (SNIPPET).
- Removing personal data. I found no tested method. The memory tool page says to strip sensitive data before writing (READ). Redaction before storing a rating's text or a cache entry is INFERENCE and is not free: it needs a service or a step to be built or requested (for example a text-analytics service for personal data; I did not check one).
- What the model provider keeps. For the Anthropic API: conversation content is not retained by default except for models that need 30 days, and zero data retention is a contract on request (READ summary of the data page; the wording may be off and the page has no date). Prompt caching and the memory tool are eligible. Content flagged by safety systems may be kept up to 2 years even under zero retention (READ). Haiku 5.5 is not listed there as a model with the 30-day rule, but check the contract. These are Anthropic's rules for the API; the organization's own copy of the chats is a separate matter.
- What chat products for organizations let an administrator set: Microsoft 365 Copilot has six feedback policies, all on by default, including whether users may send logs and content samples (READ). Purview can set retention and deletion for Copilot prompts and responses, and these are stored in a hidden mailbox folder; retention is not retroactive (SNIPPET). Claude: organization retention and memory off-switch (READ and SNIPPET).
- For this product (INFERENCE): this is the design question the owner will meet first in an organization. Before storing conversation text and feedback comments, get a written answer on notice, life, who may read, and deletion on request.

---

## What others do

| Who | What they built | What they chose | What went wrong or changed | Kind of evidence | Link and date |
|---|---|---|---|---|---|
| A lead engineer (one team, customer-facing product) | Semantic cache before an LLM | Thresholds by type (FAQ 0.94, transactions 0.97, search 0.88); lives by content (4 h to 14 d); event invalidation; daily sample check; no cache for personal or time-bound answers | A single 0.85 threshold matched "cancel my subscription" with "cancel my order"; wrong hits 0.8 percent after tuning | ONE ACCOUNT, self-reported; READ | https://venturebeat.com/orchestration/why-your-llm-bill-is-exploding-and-how-semantic-caching-can-cut-it-by-73 , 2026-01-12 |
| One author, banking FAQ test (100 questions) | Semantic cache test with several embedding models | Fill the cache with good questions and near-miss distractors; filter bad queries; tune thresholds second | Wrong hits 99 percent at threshold 0.7 for some models; best reached 3.8 percent after the fixes | MEASURED by the author, small test; READ | https://www.infoq.com/articles/reducing-false-positives-retrieval-augmented-generation , 2025-11-14 |
| vCache authors (Berkeley, TUM and others) | A cache with a learned threshold per entry and a set error limit | User sets the highest error rate | Single global thresholds give no guarantee. A later paper reportedly disputes the base of the guarantee (unverified) | MEASURED by the authors on their own benchmarks; abstract READ | https://arxiv.org/abs/2502.03771 , first 2025-02-06, v5 2026-02-21 |
| Microsoft (Azure Managed Redis tutorial) | Guide for a semantic cache in the app (RedisVL) or in API Management | Partition by tenant, user, model, prompt version, tool version; test set of must-match and must-not-match; do not cache personal, regulated, time-sensitive or tool-side-effect answers | It warns of wrong, old or unsafe hits | VENDOR CLAIM; READ | https://learn.microsoft.com/en-us/azure/redis/tutorial-semantic-cache , updated 2026-11-03 |
| Microsoft Copilot Studio | Themes of questions, reactions, quality sampling, test sets from a theme | Weekly grouping, daily filing; role to read transcripts | Needs 50 questions in 7 days; preview; "triggered a generated answer" is not "answered" | VENDOR CLAIM; READ | https://learn.microsoft.com/en-us/microsoft-copilot-studio/analytics-themes , updated 2026-08-25 |
| Microsoft 365 Copilot | Feedback policies for agents | Six policies, default on; admin can switch off logs and content samples | Not stated | VENDOR CLAIM; READ | https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/declarative-agent-enable-feedback , updated 2026-11-16 |
| Zendesk | Gap report and article drafts from tickets | Draft, then a person publishes | No numbers; some pages early access | VENDOR CLAIM; SNIPPET | https://support.zendesk.com/hc/en-us/articles/9877546283930 , no date seen |
| Guru | Verification by named people, nightly rules, drafts from Slack | Expert verifies; rules unverify first | I found no fixed expiry | VENDOR CLAIM; SNIPPET | https://help.getguru.com/docs/verifying-and-unverifying-cards , no date seen |
| Stack Internal (was Stack Overflow for Teams) | Ingestion of other tools into questions and answers | AI plus human validation; MCP server for reading | Review details not read | VENDOR CLAIM; SNIPPET | https://stackoverflow.blog/2025/11/18/introducing-stack-internal-powering-the-human-intelligence-layer-of-enterprise-ai/ , 2025-11-18 |
| Glean | Verification badges, feedback to a mailbox or ticket system | Feedback is for review, not automatic retraining | Not stated | VENDOR CLAIM; SNIPPET | https://docs.glean.com/administration/assistant/configuration/user-feedback , no date seen |
| Snowflake, Databricks | Verified queries; Genie spaces with approved snippets | People verify; no automatic learning | Wrong verified queries hurt accuracy (Snowflake docs) | VENDOR CLAIM; SNIPPET | https://docs.snowflake.com/user-guide/views-semantic/verified-query-repository , no date seen |
| Authors of 2605.25641 | Turn user corrections into retrievable "nuggets" in business assistants | Rewrite until found by the production agent | Abstract gives no numbers | Authors' claim; abstract READ | https://arxiv.org/abs/2605.25641 , 2026-05-25, v2 2026-10-19 |
| Mem0, Letta, Graphiti/Zep | Memory layers for agents | Open-source cores, Apache-2.0 | Mem0's top numbers are from its managed platform | VENDOR CLAIM; READ front pages | https://github.com/mem0ai/mem0 , https://github.com/letta-ai/letta , https://github.com/getzep/graphiti ; no release dates visible |
| Authors of MINJA | Attack on agent memory by queries only | Not a product | 98.2 percent injection success (earlier version) | MEASURED by the authors; SNIPPET | https://arxiv.org/abs/2503.03704 , 2025-03, revised 2026-02 |

## What must be requested

"Listed in" names the earlier report (知识库调研 = the first knowledge report) and its section. "New" means it is not in the two earlier reports as far as I read. I read section 6 of the first report in full. I did not re-read the deployment report, so "new" is relative to the first report and the brief. Costs marked "not read" were not found. Researcher 4 holds the Azure prices.

| Item | What it is, in plain words | Approach that needs it | When | Rough cost | Who usually approves (INFERENCE) | What cannot be changed after creation | Listed in or new |
|---|---|---|---|---|---|---|---|
| Anthropic API key, already used | Pays for the model; prompt caching is on by default in the runtime (brief) | Prompt caching | Already | $0.01 per million cached read tokens for Haiku 5.5 | Existing | Nothing | In place; no new item |
| Zero data retention or a data processing agreement with the model provider | A contract term so the provider keeps no chats | Any approach that sends chats to the model; privacy approval | First build, if the organization asks | Not read; by contract | Privacy and legal; procurement | A new organization needs its own agreement on zero data retention (data page, READ) | New |
| Embedding model deployment (Microsoft Foundry) | The model that turns text into numbers for similarity | Semantic cache (C, D) | Later (only if a semantic cache is built) | $0.02 per million tokens for `text-embedding-3-small` (first report); cache lookups add a call per question | Cloud admins; quota; region and data-location rules | Region and deployment type are hard to change (INFERENCE) | Listed in 知识库调研 §6.2 and §6.3 for retrieval; the cache reuses it |
| Foundry resource and role to call the embedding without a key | The account and the permission | Same | Later | 0 | Whoever assigns roles | — | 知识库调研 §6.2 |
| Azure Managed Redis with the RediSearch module | A fast store for cached answers and vectors | Semantic cache in the app (C) or gateway (D) | Later | Not read (Retail Prices API refused with HTTP 429) | Cloud admins; cost approval | The search module can be turned on only when the cache is created. The clustering policy must be one that supports it (READ) | New |
| Azure API Management on a v2 tier | A gateway in front of the model with cache policies | Gateway cache (D) | Later | Not read | Cloud and network admins; cost approval | Tier family decides Anthropic support (v2 only for the Messages API, READ). The runtime must be sent to the gateway address | New |
| External cache link inside API Management | Connecting the gateway to Redis | D | Later | 0 | Cloud admins | — | New |
| A table with a vector column in Azure SQL Database | A cache in the database already used | Semantic cache in the app (C) | Later | Database compute; plus embeddings | Database owner | — | Same database as 知识库调研 §6.2. Vector features' state is Researcher 4's |
| A cache table without vectors | Hash of the question and the knowledge version | Exact cache (B) | First build (cheap) | Tiny | Database owner | — | New, but no new resource |
| Tables `messages`, `answer_trace`, `answer_feedback`, `usage_signal`, `knowledge_proposal` | Where the answers, ratings and proposals live | Feedback and learning | First build of feedback | Tiny | Database owner; privacy sign-off (next rows) | Naming the columns that hold text is easy to change; deciding to keep text is a policy step | New; "no new Azure resource" |
| Approval to keep conversation text and to let named people read it | A written yes from privacy or legal | Feedback, any review of chats | Before the first stored text | 0 | Privacy, legal, sometimes staff representatives (INFERENCE) | A promise to users is hard to take back | New |
| Notice to users and a life for stored chats | What users are told and when rows are deleted | Same | Before the first stored text | 0 plus a scheduled delete job | Privacy; product owner | — | New |
| A role: knowledge owner (reviewer) for each area | A named person who accepts or rejects a proposed change | Learning from use | When the first proposal is made | People's time | Team leads | — | Partly in 知识库调研 §5.4 (owner for each document, review by merge request) |
| Repository rights to review and merge changes to the knowledge folder | Code-owner file and branch rule | Learning from use | When the first proposal is made | 0 | Repository administrators | — | 知识库调研 §5.4 |
| A role to read transcripts (like Bot Transcript Viewer) | Separate right to read chat text, not just counts | Feedback review | With the feedback tables | 0 | Product owner; security | — | New |
| A service to remove personal data from text before storing it | Redaction | Cache entries, stored comments | Only if privacy asks | Not read | Privacy; cloud admins | — | New; not researched |
| Application Insights or another trace store | Logs of runs and costs | Tracing the feedback loop | Later | Not read | Cloud admins | — | Not in the first report's route lists; the deployment report may list logging. Not checked |
| Langfuse or similar (self-hosted) | A tool to look at traces and scores | Optional | Later | Not read | Cloud admins and security for a new service | — | New; open-source licence not confirmed by me |
| Redis Cloud account for LangCache | A managed cache outside Azure | Optional; preview | Later | Not read | Procurement; security (data leaves Azure) | — | New; not recommended while in preview (INFERENCE) |

## What this means for this product

Choices to put to the owner. I do not choose.

1. Cache.
   - Option A: prompt caching only. Costs nothing to request. Backend change: check that the cache fields in the usage events show reads; log them in `answer_trace`. Frontend: none. Contract: none. Database: none for caching.
   - Option B or C later: only after the log shows repeated questions. Backend: a lookup before the call; a branch for a streamed answer to send a stored answer as events in the project's message format. Contract: a flag on a message that says "from cache", so the browser can show it and offer "ask again". Database: a cache table with hash, team, knowledge version, expiry.
   - Option D: needs the runtime to call a gateway address, and I could not confirm streaming. Try it on a trial before any request.
   - The evidence favors A now and a measured B later.
2. Feedback.
   - Cheapest useful shape: thumbs plus a reason from a short list plus an optional comment, stored with the answer text, the knowledge version and the documents read.
   - Backend: an endpoint to save a rating; store each answer in the database, not only in session files; message ids that the stream sends to the browser. Frontend: two buttons and a reason list under each answer. Contract: a message id in the streamed message format. Database: the tables in 3.4.
   - Option with no stored text: store only counts and message ids. Cost: no one can read why an answer failed.
3. Learning from use.
   - Option 1: read feedback by hand and edit the files. No build. Works for one team.
   - Option 2: a model drafts a proposed change from a thumbs-down and its sources; a person accepts it in a pull request. Needs the proposal table, a job, a reviewer role. Matches Intercom and Zendesk in shape.
   - Option 3: memory written by the agent. Highest risk; do not start here. If wanted, per user only, small, visible and deletable.
4. Conversation rules first. Whatever is chosen, the written approval to store and read chats (section 6) gates the feedback and learning work. It is the item most likely to take long.

## What can only be learned by trying

- Whether API Management on a v2 tier accepts the project's calls (Anthropic Messages shape) through a custom address, and what it does to a streamed answer.
- The real share of repeated or near-repeated questions among the product's users. Without it the value of any answer cache is a guess.
- The rate of thumbs and reasons in this user group, and how many comments are written.
- Whether users want a "report" or a reason list, and how many give up silently.
- The right threshold for a semantic cache on this team's questions (needs labeled pairs from their own log).
- Whether a model-drafted proposal is good enough that the owner accepts it with small edits, or edits it so much that hand writing is quicker.
- Whether the SDK's runtime keeps the cache start stable across turns and resumes (Researcher 5 can read the source; only a run shows the cache fields).

## Not found or not verified

Most important first.

1. No measured result that a loop from conversations or feedback to document knowledge raises answer quality in a deployed system. Only a claim in an abstract with no numbers (arXiv 2605.25641), simulated feedback (Pistis-RAG), and benchmark gains for agent playbooks (ACE).
2. Whether API Management's semantic cache works with a streamed (Server-Sent Events) answer. No page I saw says. Also whether it works with Claude through Microsoft Foundry: only the Anthropic Messages shape on v2 tiers is stated.
3. Prices of Azure Managed Redis and API Management v2: not read (HTTP 429 from the price service). Left to Researcher 4.
4. The measured share of users who rate answers, in chat products or in organizations. Not found.
5. Independent measurement of semantic cache hit rate and wrong-hit rate on real multi-turn traffic. Only one team's account and one small test. The claim that 62 to 92 percent of vCache hits were wrong against gold came from a search summary and is unverified.
6. Whether Guru's verified status expires, and how Glean uses verification in ranking. Not found. Zendesk, Guru, Glean and Stack Internal pages were seen as snippets only; their dates were not shown.
7. ChatGPT, Claude, GitHub Copilot Chat, LibreChat, LangSmith, Arize Phoenix, MLflow and Foundry tracing: how they collect and store feedback. Not read.
8. The licence of Langfuse and of the core of LiteLLM, and the dates of latest releases of GPTCache, Mem0, Letta, Graphiti, RedisVL: not shown on the pages I got. GPTCache's maintenance state rests on a small model's summary of its README.
9. What the SDK gives as events (token counts, cache fields, tools used, documents read), whether its Anthropic provider can point to a custom address, and whether its runtime sets cache markers and keeps them across resumes: for Researcher 5. I took the second from the brief.
10. Legal rules. I read no statute or regulator text, only commentary and examples. Notice, consent basis, retention and subject access rules for staff chats must come from the organization's privacy people.
11. Redaction of personal data in stored chats: no tool or accuracy figure researched.
12. The exact figures of the ACE paper (78.3 against 70.7) come from a summary of a figure and may be mismapped. MINJA numbers are from an earlier version. The memory-feature details of Claude chat products are from search summaries.
13. Haiku 5.5 prices look very low next to Haiku 4.5. I read them from the pricing page ($0.10 and $0.50 per million). They match the caching page. Recheck before relying on the cost argument.
