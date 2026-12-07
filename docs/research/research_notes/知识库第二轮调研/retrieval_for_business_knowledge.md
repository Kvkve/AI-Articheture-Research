# Is "files with an index" enough for business knowledge, and how is knowledge weighted

Researcher 1 of round 1, second research on knowledge. Access date for all sources: 2026-12-07 (US Eastern Time).

## Method note

- I opened about 35 pages with the fetch tool and ran about 22 searches. The fetch tool passes a page through a small model first. So quotes, numbers and table cells may be slightly off. I give numbers "as the tool reported them". Check any number that matters on the paper itself.
- Labels. READ: I opened the page (or its abstract page). SNIPPET: I saw only a search result summary. INFERENCE: my own reasoning. Evidence kinds: MEASURED (with who measured), VENDOR CLAIM, ONE ACCOUNT.
- Two PDFs came back as unreadable binary (arXiv 2605.05538 and 2506.23139). For those I have only the abstract page. Details are marked.
- I did not re-open pages that the first report already used (Anthropic, Vercel, Mintlify, Cursor, Dropbox, Chroma). I cite the first report for them.
- I read the two earlier notes files and the first report (`docs/research/reports/知识库调研.md`) first. Where this round changes something in them, I say so.
- Could not open or did not find: see the last section.

## Takeaways

1. **The strongest new evidence is a scaling study, and it says: files-walking agents win only on small collections.** On a synthetic company corpus, an agent that lists, greps and reads files led at 1,144 documents (77.4 against 74.7 for plain BM25). BM25 overtook it at about 10 million tokens and led by about 20 points at 512,000 documents. The agent also used 39 to 60 times more tokens per question. (READ, MEASURED by academic authors, 2026-07-29/31. One reader model, 27 billion parameters, synthetic data.)
2. **This corrects the first report in one place.** The first report said nobody had measured where file agents stop working. One study now has (see 1). It is synthetic, uses one model and does not test an index file kept in the prompt. So it is a strong hint, not a rule.
3. **A search by words (BM25) is the best-supported middle path.** It beat a vector search and a file agent on a second benchmark (68.8% against 51.4% and 60.6% correct, GPT-5.4 as reader, benchmark made by Onyx, a vendor). Putting BM25 inside the same agent loop lifted a file agent from 36.9 to 69.4 at full scale, at about one ninth of the tokens (READ, MEASURED).
4. **The owner's guess is supported for the first kind of knowledge, but only weakly.** Questions with fixed names ("Basic" questions) did best with BM25 (79.4%) and worst with vectors (50.3%). A glossary or data dictionary has fixed names, so this fits. But the evidence is by question type on synthetic documents, not by kind of knowledge, and the one real case (Vercel) has five test questions.
5. **There is no measured evidence for the other kinds as a group.** Long reports, slides, spreadsheets and loose chat text each have separate studies with different set-ups. The best number on office files is bad for everyone: the best system got about 59% on a 2026 office-file benchmark (READ, abstract only).
6. **The famous numbers on long documents are self-reported.** 98.7% on FinanceBench for a tree index (the vendor's own product) and 92% for a keyword-and-tools agent (the authors' own system) were not repeated by anyone I could find. The one cross-check with a plain keyword agent scored 32.7% against 24.2% for RAG, with an old model (Claude 3 Sonnet).
7. **Weights: nobody I found has measured whether a "verified" boost helps.** Glean, Guru, Moveworks and Stack Internal all show trust signals. Only Moveworks says it gives a "small ranking boost". Glean says that ranking by last-modified date is a mistake, and that archiving old pages helps faster than tuning scores (VENDOR CLAIM, 2026-11-17).
8. **Old content that stays in the index hurts even when the new version is also found.** The HoH benchmark reports this (READ abstract, 2025). Models are poor at choosing between conflicting sources unless told to reason about the conflict (CONFLICTS benchmark, READ abstract, 2025).
9. **Azure AI Search can carry weights without a rebuild.** Scoring profiles (text weights, freshness, magnitude, tag) work with keyword, vector, hybrid and semantic reranking. The fields must be filterable. Up to 100 profiles per index, one per query (READ, Microsoft Learn, updated 2026-11-19).
10. **All middle paths except a tree walk can sit behind the same two tools, `search` and `read_document`.** A tree or table of contents needs the result of `search` to carry section names, and probably a way to read one section. The tools should return status, owner, date and a short snippet, so that weights and sources can show without a change later (INFERENCE).

---

## 1. Kinds of knowledge, and what is reported to work

### 1.1 What the evidence can and cannot say

No study I found tells apart "kinds of knowledge" in the sense of the owner's list. What exists:

- **Benchmarks by question type.** EnterpriseRAG-Bench has ten question types (Basic, Semantic, Intra-Doc Reasoning, Project Related, Constrained, Conflicting Info, Completeness, and others). It does not split by document kind.
- **Studies by document kind**, each with its own method: long financial filings (FinanceBench), legal text (LegalBench-RAG), chat history (LongMemEval), office files (Office Comprehension Benchmark), tickets and meeting notes (HERB).
- **Product accounts**, which are mostly about one kind each.

So the table below is a map of scattered evidence. It is not a ranking. Where I join sources, that is INFERENCE.

### 1.2 Table: kind, what is reported to work, what is reported to fail

| Kind | Reported to work | Reported to fail or weak | Evidence and its kind |
|---|---|---|---|
| **Reference with fixed names** (data dictionary, metric definition, glossary) | Files read with grep and cat. Vercel's data agent, over a set of YAML, Markdown and JSON files that define tables, measures and joins: 4/5 to 5/5 correct, 274.8 s to 77.4 s (first report, 5 questions, VENDOR, self-measured). Word search: "Basic" questions at 79.4% for BM25 against 50.3% for vectors (READ, MEASURED, benchmark by Onyx, 2026-05). | The question uses the user's words and the file uses other words ("revenue recognition" against "ASC 606"). On "Semantic" questions all three systems fell: BM25 44.8%, bash agent 42.4%, vector 32.8% (same benchmark). Messy names make an agent fast and wrong (Vercel's own warning). | The Vercel result is five questions. The benchmark is synthetic. The fit is plausible, not shown. |
| **Rules and procedures** (policies, how-to pages) | "Intra-Doc Reasoning" questions: BM25 85.0%, bash agent 75.0%, vector 57.5%. "Conflicting Info": BM25 90%, bash 80%, vector 60% (20 questions only). | Several versions of one policy in different places. A consultancy says the failure is mostly ownership and retirement of old versions, not the search method (ONE ACCOUNT by a vendor of consulting, 2026-09). "Completeness" (all the steps, all the cases) was the hardest type: 40% BM25, 40% vector, 35% bash. | Same synthetic benchmark. Small counts per type. |
| **Long documents** (reports, contracts, PDF and Office) | Two reported routes. (a) A tree of the document that a model walks (PageIndex, RAPTOR). (b) An agent with search, find and open tools over the document (AgenticRAG). Both report high numbers on FinanceBench. | In the original FinanceBench paper, GPT-4-Turbo with a retrieval system answered wrongly or refused 81% of questions (VENDOR-made benchmark, 2023, older). In legal text, studies disagree: BM25 beat a dense retriever in one study; dense, fine-tuned on legal data, did better in another (SNIPPET). Local PageIndex handles only PDFs with real text. | Self-reported numbers, see section 2.4. No independent repeat found. |
| **Slides and spreadsheets** | Nothing reported as good for retrieval. Plain text converts reliably. | Charts and diagrams lose information when a deck is turned into Markdown (arXiv 2508.15817, READ abstract only, 2025-08). The best system scored about 59.3% on domain questions over native Word, Excel and PowerPoint files; a higher product tier gave "modest" gains (arXiv 2607.01245, READ abstract, EMNLP Findings 2026). | No test compares ways of finding the file here. A table or a sheet is probably better handled as data (a query) than as text (INFERENCE, not tested; Researcher 2's topic). |
| **Loose text by many authors** (meeting notes, chat threads, tickets, email) | Grep over chat history won in a harness where results returned inline (arXiv 2605.15184, 116 questions, first report). BM25 over a mixed corpus (Slack, email, tickets, meeting transcripts) led at scale. | HERB, a Salesforce benchmark of 39,190 artifacts (documents, meeting transcripts, Slack, GitHub), reports that the best agentic methods reached an average of 32.96, and that finding all the evidence is the main weakness (READ abstract, 2025-06). Misfiled and near-duplicate items are added as noise in EnterpriseRAG-Bench. | Synthetic data in both. The grep paper says its answers often appear word for word in the chat. |
| **Questions with one known answer** (frequent questions) | I found no measured comparison. A hybrid that matches a known question first and falls back to RAG for the rest is reported in one paper (Beyond-RAG, SNIPPET). | A practitioner blog says a curated answer avoids the model re-wording it (ONE ACCOUNT, SNIPPET, 2025). | Almost nothing. |

### 1.3 Check of the owner's guess

The owner's guess: files with an index fit the first kind and may not fit the others.

- **Supports it.** Names are fixed and few, so grep and BM25 both work (Basic questions). The only real case, Vercel, is of this kind. A short index in the prompt is also what Vercel's own second test favored (first report, 5.1).
- **Contradicts it, in part.** The new scaling study did not split by kind. It found that size, not kind, decides when a file-walking agent stops working. The kind that is hardest for it in the benchmark is "Completeness" (all items of a list), which is common in rules and procedures, not in a data dictionary.
- **Adds a point.** A BM25 search tool beat the file-walking agent on almost every question type at large scale. So for kinds 2 to 5 the first step up from plain files is probably a word search tool, not a vector pipeline (INFERENCE from READ, MEASURED data).
- **No evidence.** Slides, spreadsheets and frequent-question lists. For these the question is the format and the matching of the user's words, and nothing was compared.
- **A correction to the wording of the guess.** In the studies, "an index" is a search index (BM25 or vectors). In the first report, "an index" is a short list of files in the prompt. These are two different things. Only the first has numbers. The second has Vercel's five questions and one 100%-against-79% test (first report).

---

## 2. Measured evidence on ordinary documents, not code

All studies below are about documents, chat, tickets or reports. For each: data, size, who measured, what was compared, numbers, and what it does not show.

### 2.1 "BM25 Wins at Scale" (the most useful one)

- Source: https://arxiv.org/abs/2607.26497 (and the html version). Submitted 2026-07-29, revised to v3 on 2026-07-31. READ. MEASURED by academic authors (University of Science and Technology of China and others). No sign that a vendor sells a tested product.
- Added by the main agent on 2026-12-07, from search summaries only (SNIPPET): the paper exists under this number, and an earlier version had the title "Which RAG Paradigm Wins at Scale?". The summaries agree with these numbers: 50.5, 30.7 and 29.9 at full scale; the crossover at about 10 million tokens; 39 times the tokens; 36.9 to 69.4 with BM25 inside the loop; the collection is EnterpriseRAG-Bench. The summaries do not name the reader model, so that detail rests on this researcher's reading alone.
- Data: EnterpriseRAG-Bench (section 2.2): a synthetic company, 511,959 documents, about 601 million tokens, nine sources, 500 questions. The study makes 28 nested sub-collections.
- Compared: BM25; dense retrieval (a small 0.6 billion parameter embedding model); four graph methods; a "File-System Agent" with list, grep and read tools, limited to 80 model calls per question. Reader: Qwen3.6-27B, served by the authors. Hybrid and reranking were not tested as their own method.
- Numbers (official combined score, %), as the tool reported them:

| Documents | 1,144 | 21,614 | 42,587 | 131,876 | 511,959 |
|---|---|---|---|---|---|
| BM25 | 74.7 | 64.9 | 61.2 | 55.2 | 50.5 |
| File-System Agent | 77.4 | 62.6 | 58.9 | 50.9 | 30.7 |
| Dense retrieval | 58.1 | 44.2 | 40.7 | 36.0 | 29.9 |

- Cost: BM25 about 5.8 thousand tokens per question and flat. The file agent about 226 thousand tokens at the smallest tier and 343 thousand at 21,614 documents. Its budget of 80 calls ran out in 31% of questions at full scale.
- Crossover: about 10 million tokens. My calculation: 601 million tokens over 511,959 documents is about 1,175 tokens per document, so 10 million tokens is about 8,500 documents of that size. With documents of 4,000 tokens it would be about 2,500 documents (INFERENCE, calculation).
- A follow-up in the same paper: the same agent with BM25 as its search tool went from 36.9 to 69.4 at full scale, with about one ninth of the tokens. The authors' conclusion: "agentic reasoning works best after ranked discovery".
- What it does not show:
  - Synthetic documents, short (about 1,175 tokens each). Real documents are longer and messier.
  - One reader model of mid size. Not a small Claude model. The authors say the harness changes the file agent's score a lot (86.3 against 43.9 across implementations).
  - The file agent has no index file in the prompt. "Files with an index" as the first report means it was not tested.
  - The gold answers were refined by pooling BM25, dense and file-agent results. This may favor those three. The authors tested the sensitivity.
  - Not repeated by anyone yet (it is four months old).

### 2.2 EnterpriseRAG-Bench (the data set)

- Source: https://arxiv.org/abs/2605.05253 (abstract READ, May 2026); the benchmark page https://onyx.app/enterpriserag-bench (READ); the repository https://github.com/onyx-dot-app/EnterpriseRAG-Bench (READ, MIT license, 18 commits, no dates shown).
- Made by Onyx, a company that sells an assistant for company knowledge. Onyx says it keeps itself off the leaderboard. A table of the results was read through a small model, so treat it as approximate.
- Added by the main agent on 2026-12-07, from a search summary only (SNIPPET): the authors are from Onyx and the University of California, Berkeley. The paper is marked as a draft, and the page of Onyx says that the final paper is still to come, so the numbers may change. The summary agrees with the numbers for correctness and completeness below, and adds the share of the right documents found: 68.4% (BM25), 46.0% (vector), 55.8% (bash agent).
- Data: about 500,000 synthetic documents of a fictional technology company; nine sources (Slack, Gmail, Linear, Google Drive, HubSpot, Fireflies, GitHub, Jira, Confluence); 500 questions in ten types; noise on purpose: 8% of documents misfiled, near-duplicates with conflicting facts, informal files.
- Compared in the paper (from a fetch of the html page): BM25 on OpenSearch; vector search with text-embedding-3-large on Qdrant; a bash agent with GPT-5.4 at low reasoning effort. No hybrid.
- Numbers: correctness 68.8% (BM25), 51.4% (vector), 60.6% (bash agent). Completeness 56.0 / 42.9 / 61.1%. The bash agent cited the fewest wrong extra documents (2.0 against 9.0 and 9.3). The bash agent took up to 10 minutes per question.
- Leaderboard (read through a small model; some bars approximate): an entry "OpenClaw" 68.2; OpenAI File Search 61.0; RAGFlow 50.2; Amazon Q (Kendra) about 49; Azure AI Search 48.4; Vertex AI Search 41.9; AnythingLLM 35.6; LlamaIndex 27.2; LangChain 25.0; Open WebUI 24.9. I did not find what "OpenClaw" is, or how each system was configured.
- Another vendor (Unblocked) published a page on the same benchmark with its own product at 88.5. That is a VENDOR CLAIM about its own product on a benchmark made by a third vendor. I did not find a reproduction.
- What it does not show: real company data; hybrid search; reranking; a small model; a files-with-index set-up. The "Azure AI Search 48.4" line is a default-looking set-up, I could not see its settings. It is not a ceiling for a tuned Azure AI Search (INFERENCE).

### 2.3 "Keyword search is all you need" (arXiv 2602.23368)

- The first report named it and read only the abstract. I read the html page through the tool. READ. Submitted 2025-12-19 (the arXiv number suggests February 2026; the page shows the earlier date). Authors Subramanian and others. The tool did not show their employer. The test used Amazon Bedrock, so Amazon is likely involved (INFERENCE).
- Data: Paul Graham essays, the Llama 2 paper, an AlexNet history, Solana documents, an LLM survey (all from LlamaHub), and FinanceBench. Corpus sizes are not given.
- Compared: Amazon Bedrock Knowledge Base RAG (300-token chunks, top 5, Titan embeddings, Claude 3 Sonnet) against a Claude 3 Sonnet agent with ripgrep and pdfgrep.
- Numbers: the agent reached 94.5% (faithfulness), 88.1% (context recall) and 91.5% (answer correctness) of the RAG score. On FinanceBench answer correctness: RAG 24.24%, agent 32.71% (the text says 30.40%, the table says 32.71%; the tool noted the mismatch).
- What it does not show: "over 90%" is an average of ratios, not an absolute score. The FinanceBench scores for both are low. The model is old. No business collection of hundreds of documents. The authors list limits: large documents, multimedia, weak on ambiguous queries.
- **Correction to the first report.** The first report put this paper next to "Is Grep All You Need?" as support. It is weaker than that: mostly essays and papers, old model, no sizes.

### 2.4 FinanceBench and long financial documents

- FinanceBench: https://arxiv.org/abs/2311.11944 (READ, 2023-11-20, authors from Patronus AI by the dataset host). 10,231 questions on public company filings; 150-question sample reviewed. GPT-4-Turbo with a retrieval system wrongly answered or refused 81%. VENDOR-made benchmark, older.
- AgenticRAG: https://arxiv.org/abs/2605.05538 (READ abstract only, 2026-05-07). Four tools (search, find, open, summarize) over an existing enterprise search. 92% answer correctness on FinanceBench, "within 2 points" of an oracle with the true evidence. 0.96 factuality on WixQA. The biggest factor in its own ablation was moving from single-shot retrieval to tool use (5.9 times better). MEASURED by its own authors. I could not read the body: corpus, models and costs are unknown to me.
- PageIndex (vectorless tree index): https://github.com/VectifyAI/PageIndex (READ, MIT license, 620 commits, no releases listed). The page says 98.7% on FinanceBench, against about 50% for vector RAG. The 98.7% is for Mafin 2.5, the company's own product built on PageIndex, measured by the company (search summary, SNIPPET, so the product detail is less sure). Local mode handles text PDFs only. Cost depends on the chat model. A review says 30 to 120 seconds per question (ONE ACCOUNT, SNIPPET).
- RAPTOR: https://arxiv.org/abs/2401.18059 (READ, 2024-01-31, Stanford authors). A tree built by clustering and summarizing chunks. With GPT-4, +20 points absolute on the QuALITY benchmark (long stories). Repository https://github.com/parthsarthi03/raptor is MIT license, 20 commits, no dates shown. Older. Not a business-document test.
- FinSAgent (arXiv 2607.18102, SNIPPET): long-context 10-K in the prompt got 44.8% strict-correct on FinanceBench, below its own multi-agent retrieval. One team's result.
- A separate evaluation over 1,200 SEC filings reports a 68% win rate for a vector-based agentic RAG over hierarchical node systems (SNIPPET only, 2025). This points against tree indexes. I could not open it.
- What the whole group does not show: a repeat by someone with no product to sell. FinanceBench questions are about one filing at a time, which suits a table of contents. Absolute numbers differ by 3 times between papers, so the grading and set-ups differ (INFERENCE).

### 2.5 "Is Grep All You Need?" and the first report's other studies

- arXiv 2605.15184, submitted 2026-05-14, one version only (READ, abstract page). I add only: the page lists no later version and no author comments. The first report's numbers stand: chat history, 116 questions, grep beat vectors inline in all 10 model and harness pairs, and the order flipped when results came back as files.
- Link to the new study: both studies say the harness (how tool results are passed back) changes a file agent's score by tens of points. That is a risk for a product that uses its own SDK runtime, because the harness is not under the project's control (INFERENCE).

### 2.6 Vocabulary mismatch

- No study I found measures vocabulary mismatch for an agent that can retry its own searches. The nearest proxies:
  - "Semantic" questions in EnterpriseRAG-Bench are the hardest type except "Completeness". No system passed 45%. This is the same effect, seen from outside (INFERENCE).
  - A 2025 survey of query expansion with large models (arXiv 2509.07794, SNIPPET): users write general terms, documents write domain terms.
  - arXiv 2505.12694 (READ abstract, SIGIR 2025 short paper): expanding a query with a model "can significantly degrade" retrieval when the model's knowledge is insufficient or the query is ambiguous. This matters for a small model that does not know an organization's terms (INFERENCE).
- Not shown: how often an agent with grep fixes the mismatch by trying again, and at what cost. The datathrillz test (first report) had five questions.

### 2.7 Results for small models

- BM25 Wins at Scale: one 27-billion-parameter open model. Not small in the sense of Haiku. The authors say the file agent's score depends on the harness more than on this.
- "Is Grep All You Need?": included Claude Haiku 4.5 and Gemini Flash-Lite. Flash-Lite inline grep 86.2% against vector 62.9% (first report, from the tool's summary). A narrow chat-history task.
- LaRA (first report, SNIPPET): weaker models gain more from RAG. That contradicts the first two lines. No resolution.
- So: no study tests "a small model finds the right file by an index". This stays the top "only by trying" item (see section 7).

---

## 3. What products for company knowledge are built on

What each maker says in public. "Index kind" is what the maker says; the exact internals are mostly not public.

| Product | Index kind | Freshness | Access rules | Numbers | Source |
|---|---|---|---|---|---|
| **Microsoft 365 Copilot** | A "lexical and semantic" index built from Microsoft Graph content, plus signals from the user's network (personalization). Vectors ("billions of vectors" is the page's own phrase). Tenant-level index from text-based SharePoint files; user-level index of mailbox in some cases. | New SharePoint documents visible to two or more users: indexed daily. A changed document that is already indexed: "immediately". Mailbox: near real time. | Shows only what the user can already access; role-based control. Admins can exclude sites. Cannot be turned off. | Files up to 512 MB. No retrieval quality numbers. | READ, Microsoft Learn, updated 2026-08-18; the overview page, updated 2026-11-30, says the semantic index is generated for users with the paid Premium license. VENDOR CLAIM. |
| **Glean** | Hybrid: meaning, a word method tuned for short text, and an "enterprise graph" of people and documents (a blog, SNIPPET). Ranking uses freshness, popularity, personalization (SNIPPET). | Not described in what I read. | Source permissions on every result (SNIPPET). | None. A 2023 interview: embeddings alone "not sufficient", ranking quality comes from slow tuning (READ through ZenML summary, older). | Glean blog, updated 2026-11-17 (READ). VENDOR CLAIM. |
| **Notion** | Vector search: each page cut into "spans", each embedded. Keyword mix not mentioned. | A real-time path with "sub-minute latency" and a batch path. Only changed spans are re-embedded (hash of each span). | Authors and permissions stored on every span; how they are enforced at query time is not described. | 10 times scale, about 90% lower cost over two years; 70% less data by page-level change detection. | READ, Notion blog, 2026-02-19. ONE ACCOUNT, first party. |
| **Slack** | For outside sources: no index at all. Search goes to each partner's API at query time. | "Staleness simply isn't possible" (the post's words) because nothing is stored. | The user's own OAuth grant; the LLM only sees what the user can see. | None. | READ, Slack engineering, 2025-03-07, updated 2025-07-17. VENDOR CLAIM. |
| **Atlassian Rovo** | A "Teamwork Graph", a common data model over Atlassian apps and 50+ connected tools. The post does not say whether words, meaning or both. | Not stated. | The graph "respects permissions" (SNIPPET). | In its own A/B test, 60% more successful results than "the next leading enterprise search tool". Its main quality measure counts long clicks and answer engagement; +10% since January 2025. | READ, Atlassian blog, 2025-07-24. VENDOR CLAIM, vendor-measured. |
| **Google Gemini Enterprise** (earlier Agentspace) | "Semantic search" and knowledge graph ideas, data stores for each source. | The access control lists (the lists of who may see each item) are synced "in real time" from connected apps (SNIPPET). | Access control lists. | None. | SNIPPET only; I opened no Google page. |
| **Guru** | Cards with a named verifier, a verification interval (30, 60, 90 days, 6 months, 1 year, none), a trust score, and agents that check cards daily. | Cards become "unverified" when the interval passes. Not removed. | Collections. | None. | READ, Guru help, 2026-11-17. VENDOR CLAIM. |
| **Moveworks** | Enterprise search with "vetted content" that admins choose and give a lifetime. | Set per item. | Not covered. | The boost is "small" and has no stated value. | READ, Moveworks docs, page date uncertain (May 2026 image). VENDOR CLAIM. |
| **Stack Internal** (earlier Stack Overflow for Teams) | A human-verified question and answer store, offered to AI tools through an MCP server. Trust labels sent with each answer: expert author, validation state, "corroboration level", source. | Expiry is not described. | Scopes with roles. | Only survey numbers, none on quality. | READ, Stack Overflow blog, 2026-12-02. VENDOR CLAIM. |
| **Onyx** (open source) | Hybrid index and connectors (first report). Made the benchmark in 2.2. | Not checked. | Not checked. | Keeps off its own leaderboard. | First report; repository MIT, folder `ee` other license. |

What the table shows (INFERENCE): the big products that run a real index all keep an index and apply permissions at query time. Slack is the exception and avoids the index to avoid staleness and a second copy of permissions. None of them publishes a measured comparison of "files with an index" against its own index.

Published accounts by an organization that built its own assistant on business documents. I searched for these and found few. New to this round:

- Notion (above), a product maker, not a user organization.
- Thinklytics (https://thinklytics.com/insights/internal-knowledge-assistant-2026, READ, 2026-09): a data consultancy says assistants fail on ownership, conflicting versions and retirement of old content, more than on retrieval. It cites the Onyx benchmark. ONE ACCOUNT with a commercial interest. Its advice: first answer 50 common questions by hand and track the questions that got no answer.

The rest are in the first report (Mintlify, Vercel, Dropbox, LinkedIn and others). I found no new account by an organization that moved from one retrieval method to another and measured it, for ordinary office documents.

---

## 4. Middle paths between "files with an index" and a full pipeline

Fixed idea for this section: the agent sees two tools. `search(query)` returns a short list. `read_document(id)` returns the text. What is behind them can change (first report 5.3).

| Path | What it is | What it needs | Evidence | Can it sit behind the same two tools? |
|---|---|---|---|---|
| **A. A search by words (BM25) over the files** | A ranked search over words. No model for the index. | Option 1: a small library inside the backend, over the files (INFERENCE, not verified which library). Option 2: SQL full-text search in Azure SQL Database (Researcher 4 verifies the state and limits). Option 3: Azure AI Search keyword mode. | Strongest of all the paths: sections 2.1 and 2.2. Dropbox also reports BM25 alone worked well (first report, SNIPPET). The first report named it a "middle path" in Researcher 2's notes. | Yes. `search` calls it. `read_document` is unchanged. The index file in the prompt can stay. |
| **B. A tree of summaries or a table of contents the model walks** | RAPTOR: clusters of chunks summarized up a tree. PageIndex: the document's own structure as a tree, a model navigates it. | A model to build the summaries (a "basic" model per PageIndex), a place to store the tree, a strong model to walk it. | Only self-reported (2.4). One snippet points the other way. PageIndex local mode: text PDFs only. Cost and time per question are higher (a review: 30 to 120 s, ONE ACCOUNT). | Partly. `search` can return section titles and ids. A third tool or a section argument on `read_document` is probably needed so the agent can read one section. This changes what the agent sees a little. |
| **C. A sentence of context added to each chunk before indexing** | A model writes a short context for each chunk. (Anthropic, 2024-09-19.) | A chunking pipeline and a model call per chunk, and an index. | Anthropic, on its own test sets: failure rate in the top 20 from 5.7% to 3.7% (with embeddings), 2.9% (plus BM25), 1.9% (plus reranker). MEASURED by its own vendor, older. | Yes, it lives inside the search. But it only helps if there are chunks. With whole-file reads it adds nothing. |
| **D. Rewriting the question, or several searches for one question** | A model writes other forms of the question, or the agent searches again. | Model calls. | AgenticRAG's own ablation: multi-query search and in-document navigation gave better quality and efficiency (abstract; the body is unread). Query expansion can hurt when the model lacks the knowledge (SIGIR 2025 abstract). | Yes. Inside `search`, or by the agent calling `search` several times. The second needs a system-prompt rule and a limit on calls (Microsoft suggests 5 to 10, first report). |
| **E. A glossary or list of synonyms** | A map from the users' words to the documents' words. | Someone who writes and keeps it. In Azure AI Search: a synonym map (rules in Solr format; up to 5,000 rules on the free tier and 20,000 per map on other tiers; applies to text queries on string fields, not to filters; changes need no reindex; READ, Microsoft Learn, updated 2026-11-17). In SQL Server: a full-text thesaurus file (SNIPPET). I could not verify that Azure SQL Database supports it. | I found no measured effect of a glossary on answer quality. Glean says its query handling expands synonyms and acronyms (2023 interview, older). | Yes, in two forms: inside `search` (expansion), or as a file the agent reads first (visible). The second needs no service. |
| **F. Hosted agentic retrieval (Azure AI Search, now "Foundry IQ")** | A knowledge base that plans sub-queries with a model, runs them in parallel, reranks each and merges. | An Azure AI Search service, a model deployment for planning, an index. | The generally available contract is REST version `2026-10-01`: minimal, low and medium effort, citations, streaming. Newer features in preview (`2026-11-01-preview`). Page says it "adds latency compared to a single-query pipeline" and gives no quality numbers. Billing in tokens: retrieval tokens plus model tokens (READ, Microsoft Learn, updated 2026-11-24). | Yes. `search` calls its `retrieve` action. Whether Claude can do the planning is not stated on the page (the table names an Azure OpenAI model). Researcher 4 covers the details. |

Which can be added later without a change for the agent: A, C, D, E and F. B needs a small change (section reads). If the result of `search` already carries `id`, `title`, `section`, `status`, `owner`, `date` and a short snippet from the first day, nothing changes later (INFERENCE).

One more point from the new data. The best result of 2.1 comes from putting the agent loop after the ranked search (BM25, then the agent reads and decides). That is the same as "files with an index plus a search tool". It is not a different design (INFERENCE).

---

## 5. Weights

### 5.1 What systems use, and what the evidence says

| Signal | Who uses it | Evidence it helps | What goes wrong |
|---|---|---|---|
| **Who wrote or approved it** | Glean: "source authority", ownership, approval state, canonical flags (READ, 2026-11-17). Moveworks: "vetted" with a small boost. Guru: a named verifier. Stack Internal: expert author in the trust label. | Only vendor statements. No measured gain found for any of them. | An approver who never reviews. Guru's default for new collections created after January 2026 is "does not expire" (READ), so a card can stay "verified" for ever (INFERENCE). |
| **How new it is, decay with age** | Azure AI Search freshness function. Weaviate time decay, Snowflake Cortex Search time decay (SNIPPET). Recency prior in one paper (SNIPPET, a single author). | HoH benchmark: outdated passages lower accuracy "even when current information is also retrieved" (READ abstract, 2025). Time as a hard filter is called "brittle" in the Re2Bench paper (SNIPPET, ACL 2026). | Glean: "Ranking by last-modified date is a common freshness mistake". A new draft beats an old valid policy. A typo fix makes an old rule look new. |
| **Kind of document** | Field weights: a title match counts more than a body match (Azure text weights). Tags. | Documented as a feature. No measured study found. | Weights are guesses. Azure's own tip: start with boosts of 1.25 to 2.0 and test with a data set. |
| **"Verified" or "golden" answers and expiry** | Guru (interval, "verified only" mode for an agent), Glean (verified, unverified, deprecated; reminders), Stack Internal (validation state), Moveworks (lifetime for vetted items). | None measured. Glean's docs page (updated 2026-10-29) does not say whether verification changes ranking or answers. | With "verified only" an agent ignores everything unverified, so it can say it does not know when the answer sits in an expired card (INFERENCE). |
| **Use and feedback: clicks, thumbs, citations** | Rovo (long clicks, answer engagement) for measuring quality. Glean uses popularity as a signal. | Click signals are biased by position; methods to correct them "struggle to consistently improve ranking" on a Baidu data set (SNIPPET, 2024). | Glean's warning: internal documents get few views, so "whatever a large team touched recently" is not the same as "correct". An old popular document stays on top (INFERENCE). Thumbs reward agreeable answers: preference data favors agreeing answers over correct ones "a non-negligible fraction of the time" (Anthropic, READ via search summary, 2023, about training, so only an analogy). Feedback itself is Researcher 3's topic. |
| **Reranker models** | Azure semantic ranker. Anthropic's example. | Anthropic: failure 2.9% to 1.9% with a reranker (vendor-measured, older). Microsoft 2023: with the semantic ranker 49.0 to 63.4 on one set (first report, SNIPPET, vendor-measured, older). | It reorders only the candidates it receives. It reads relevance, not authority or age (INFERENCE from the Azure order of steps). |
| **Clean-up instead of scoring** | Glean. | Glean says: "Archiving obsolete pages can improve relevance faster than ranking adjustments, since it removes the competition rather than re-scoring it." VENDOR CLAIM. Thinklytics says the same (ONE ACCOUNT). | The work is people's work: someone must decide what is obsolete. |

Summary of the evidence (INFERENCE): signals that mark a document as approved, current and canonical are widely used, and all vendors warn against date or popularity alone. I found no measurement that a weight improves answers. The one measured warning is about harm from old content (HoH).

### 5.2 Two documents that disagree

- Benchmarks (READ abstracts only): the CONFLICTS benchmark (arXiv 2506.08500, 2025) finds that models "often struggle" to resolve conflicts between sources, and that telling the model to reason about conflicts "significantly improves" quality. EnterpriseRAG-Bench has 20 "Conflicting Info" questions where BM25 scored 90% and a bash agent 80%, so conflicts in a small, planted form are solvable.
- Products: Stack Internal shows "corroboration level" to the model. Moveworks lists vetted sources first in its answer text ("From vetted sources" before others). A forum comment warns against "newer wins" and says to show the conflict to the user (SNIPPET, from the first round).
- Instructions to the model about which source wins (INFERENCE, not tested): write the rule in the system prompt in plain words, for example "an approved policy beats a draft; a policy with a later effective date beats an older one only when both are approved; when two approved sources disagree, show both with their owners and say so." Return `status`, `effective_date` and `owner` in the tool result so the rule has something to use. Enforce the hard part in code: do not return drafts or archived files unless asked. The first report's finding that rules in the prompt can be drowned by large knowledge text applies here (first report, 3.2).

### 5.3 How weights could be carried in each of the three stores

**Files with an index.** (INFERENCE for all of this.)
- Fields at the top of each file (front matter): `owner`, `status` (draft, approved, deprecated), `effective_date`, `review_by`, `supersedes`, `audience`.
- The index file lists status and date on each line, for example `[approved, 2026-09] policy/expenses.md: travel and expense rules`. Put approved files first. The order of the list is a weight, because a small model reads from the top.
- Keep drafts and old versions out of the folder the tools can reach (an `archive` folder outside the tool's root). This is "remove the competition" in Glean's words.
- Automatic checks: a file past `review_by` fails a check; every file is in the index; `supersedes` points to a real file. A check is a weight that nobody can forget.
- The search tool reads the same fields and returns them. A ranking rule in the tool is a few lines: filter on status, then sort.
- Cost: weights are written by people. The agent cannot tell if the fields are wrong.

**Azure SQL Database.**
- Columns on the document table: `status`, `authority_rank` (for example 1 official, 2 team, 3 personal), `effective_date`, `review_by`, `team_id`, and later `times_cited`.
- Hard filters in WHERE: `status = 'approved'`, `review_by >= today`, the user's teams. Soft weights in ORDER BY: a formula such as relevance rank times an authority factor times an age factor. The shape is a choice. I found no source for a good formula.
- The two relevance numbers (full-text rank and vector distance) are on different scales. A common way to join them is reciprocal rank fusion, which uses only rank positions (first report, 2.1). Whether SQL Server's full-text rank is usable in a formula is for Researcher 4 to confirm.
- Benefit: the formula is plain SQL that the owner can read, change and log. Each result can show why it ranked where it did.

**Azure AI Search.** (READ, Microsoft Learn, updated 2026-11-19.)
- A scoring profile has text weights per field, and functions: freshness (needs a datetime field and a `boostingDuration`), magnitude (a number such as a rank or a count), tag (a match on a list of tags, for example `approved`), distance. Functions are aggregated by sum by default; "product" is preview.
- Works with keyword, vector, hybrid and semantic reranking. Field-based profiles apply to non-vector fields. One profile per query; up to 100 per index; a profile can be added without a rebuild. A function needs the field to be filterable. Semantic ranking is the last step unless a scoring profile is applied after it.
- Synonym maps (4.E) are separate and also need no rebuild.
- Azure's own tips: boost 1.25 to 2.0 at first; durations of 30, 90, 180 or 365 days by how fast the content ages; work with a data set that proves or disproves the profile.
- Access rules for each document are a different feature and are Researcher 4's.
- Costs: the index must carry the fields, so the loading job must read the front matter or the database columns. A boost cannot be explained to a user unless the query logs the parts (INFERENCE).

---

## 6. Size, in short

- New measurement: BM25 Wins at Scale (2.1). On short synthetic documents, a file-walking agent was best below about 10 million tokens in the collection, and BM25 was best above it. At 1,144 documents (about 1.3 million tokens, my calculation) the agent led by 2.7 points and used about 39 times more tokens than BM25.
- The first source in this project (tens to a few hundred documents, a few hundred thousand to a million tokens) is below the smallest tier of this study. "Later" (thousands of documents) is around or above the crossover if documents are long (INFERENCE, calculation in 2.1).
- Cost of the agent at the smallest tier: about 226 thousand tokens per question. At a price of 0.10 dollars per million input tokens (the first report's figure for Claude Haiku 5.5, which I did not check), that is about 2.3 cents of input per question, before caching (INFERENCE, calculation). The first report estimated 30 to 40 thousand tokens per question in a 12-file test. The two are far apart because the benchmark's files are more numerous.
- What is missing: the same test with a short index file in the prompt, with a small Claude model, and with real documents. Without them the crossover cannot be moved to this product with confidence.
- The first report's rules of thumb (100 to 1,000 files) are consistent with this new result.

---

## What others do

| Who | What they built | What they chose | What went wrong or changed | Kind of evidence | Link and date |
|---|---|---|---|---|---|
| Authors of "BM25 Wins at Scale" | A scaling test of five ways to retrieve | BM25 as the strong default; agent after ranked search | File agent fell from 77.4 to 30.7 as the corpus grew; with BM25 inside the loop, 36.9 to 69.4 | MEASURED, academic, synthetic data, one 27B reader | https://arxiv.org/abs/2607.26497, 2026-07-29/31 (READ) |
| Onyx | EnterpriseRAG-Bench and a leaderboard | Published a benchmark with planted noise and conflicts | Most hosted and open-source systems scored 25% to 68% | MEASURED by a vendor that sells a product (keeps off the board) | https://onyx.app/enterpriserag-bench, Nov 2026 (READ); https://arxiv.org/abs/2605.05253, 2026-05 (READ abstract) |
| Unblocked | A "Context Engine" | Claims 88.5 on the benchmark above | Compares itself with Azure AI Search 48.4 | VENDOR CLAIM about its own product | https://getunblocked.com/benchmarks/context/, Nov 2026 (READ) |
| Microsoft 365 Copilot | Tenant-level lexical and semantic index over Graph content | One index for the whole tenant, results trimmed by the user's rights | Daily indexing for new shared SharePoint items; cannot be turned off; admins exclude sites | VENDOR CLAIM | https://learn.microsoft.com/en-us/microsoftsearch/semantic-index-for-copilot, 2026-08-18 (READ) |
| Glean | Hybrid enterprise search with a graph and signals | Ranking by authority, approval, freshness, popularity | Warns against date-only and popularity-only ranking; says to archive obsolete pages | VENDOR CLAIM | https://www.glean.com/blog/how-to-optimize-enterprise-search-for-better-workplace-answers, 2026-11-17 (READ); https://community.glean.com/public/resources/why-do-results-improve-after-we-clean-up-source-data-2026-04-23 (READ) |
| Notion | Vector search over spans, with real-time updates | Hash of each span so only changes are re-embedded; own embedding service | Moved from pods to serverless, then to another vector store; 10 times scale, about 90% lower cost | ONE ACCOUNT, first party | https://www.notion.com/blog/two-years-of-vector-search-at-notion, 2026-02-19 (READ) |
| Slack | Enterprise search over outside apps | No index. Query the partner's API with the user's OAuth grant | Avoids staleness and a copy of the permissions; depends on each partner's search | VENDOR CLAIM | https://slack.engineering/how-we-built-enterprise-search-to-be-secure-and-private/, 2025-03-07 (READ) |
| Atlassian Rovo | Search over a Teamwork Graph | Ranking with views, sharing and comments by the user and collaborators | Quality measured by long clicks and answer engagement | VENDOR CLAIM, vendor-measured | https://www.atlassian.com/blog/artificial-intelligence/rovo-search-quality, 2025-07-24 (READ) |
| Guru | Verified cards with a verifier and interval | A "verified only" mode for an agent | Default "does not expire" for new collections; unverified cards still appear unless the mode is set | VENDOR CLAIM | https://help.getguru.com/docs/verifying-and-unverifying-cards, 2026-11-17 (READ) |
| Moveworks | "Vetted content" in enterprise search | Admin picks items and a lifetime; small ranking boost | The boost "isn't a fixed placement" and has no stated size | VENDOR CLAIM | https://docs.moveworks.com/ai-assistant/enterprise-search/vetted-content, 2026 (READ) |
| Stack Overflow | Stack Internal, with an MCP server | Trust labels sent with each answer; agents can draft a verification ticket, a person confirms | Expiry of knowledge is not described | VENDOR CLAIM | https://stackoverflow.blog/2026/12/02/closing-the-knowledge-loop/, 2026-12-02 (READ) |
| VectifyAI | PageIndex, a tree index (MIT) | Model walks the document tree, no vectors | 98.7% on FinanceBench is its own number for its own product | VENDOR CLAIM | https://github.com/VectifyAI/PageIndex (READ, no date) |
| Authors of AgenticRAG | An agent with search, find, open, summarize | Tools over an existing enterprise search | 92% on FinanceBench, 0.96 on WixQA; biggest gain from tool use | MEASURED by its own authors; body unread | https://arxiv.org/abs/2605.05538, 2026-05-07 (READ abstract) |
| Authors of "Keyword search is all you need" | A keyword-tool agent against Bedrock RAG | Claude 3 Sonnet with ripgrep and pdfgrep | 91.5% of RAG's answer correctness; both low on FinanceBench | MEASURED by its own authors, old model | https://arxiv.org/abs/2602.23368, 2025-12-19 (READ) |
| Thinklytics | An opinion on why internal assistants fail | Ownership, version control and retirement first | Quotes the Onyx benchmark | ONE ACCOUNT, consultancy | https://thinklytics.com/insights/internal-knowledge-assistant-2026, 2026-09 (READ) |

Other examples (Mintlify, Vercel, Dropbox, LinkedIn, Cursor, Claude Code, Cline) are in the first report, section 3.1.

---

## What must be requested

"Listed" means the first report (`知识库调研.md`) already has it in that section. "New" means it is not there. Costs are rough and mostly from the first report. I did not query prices. Approval column is INFERENCE.

| Item | What it is, in plain words | Which approach needs it | When | Rough cost | Who usually approves | Cannot be changed after creation | Already listed or new |
|---|---|---|---|---|---|---|---|
| A read-only file share for knowledge files | A folder in a storage account that the container mounts read-only | Files with an index; BM25 over files | First build | Under 1 dollar a month | Storage and platform team | Not checked | Listed, 6.1 |
| A way to copy files to the share | A person or a pipeline job with rights on the storage account | Same | First build | 0 | Storage owner | Not checked | Listed, 6.1 |
| A rule for who writes `status`, `owner`, `review_by` | A named role that approves documents as "official". Not an Azure item | Weights in all three stores | First build | People's time | The business owner of the knowledge | Nothing technical | New |
| Approval from document owners to copy their documents into the store | Written agreement that the documents may be copied and shown | All approaches that copy documents | First build | 0 | Each document owner; data classification | Nothing technical | New |
| Azure SQL Database full-text search | A full-text catalog on the tables that hold document text | BM25 in SQL | First build, if chosen | Inside the database's compute | Database owner | Not verified; Researcher 4 | Partly listed (6.2 says full text works; the catalog and its rights are new) |
| Embedding model deployment and quota | A deployed model that turns text into vectors | Search by meaning; hybrid; contextual chunks | Later | The first report: 0.02 dollars per million tokens for the small model | Cloud AI team | Embedding size fixes the vector column | Listed, 6.2 and 6.3 |
| Azure AI Search service | A search service with scoring profiles, synonym maps, semantic ranker | Weights in Azure AI Search; hosted agentic retrieval | Later | The first report: Basic about 74 dollars a month | Platform and cost owner | Not verified | Listed, 6.3 |
| A chat model deployment for query planning | A model the search service calls to split a question | Hosted agentic retrieval | Later | Per token | Cloud AI team | Not verified; Whether Claude is allowed there is not stated on the page | Listed, 6.3 ("用于检索规划的聊天模型") |
| Semantic ranker free allowance or billing | A reranker inside Azure AI Search | Weights, reranking | Later | The first report: 1 dollar per 1,000 queries after a free allowance (unverified) | Cost owner | None | Listed, 6.3 |
| A log of each search with the fields returned | A table or log that stores the query, the results and their status | Weights; checking why a source ranked first | First build | Small | Data owner | None | New (the table itself is Researcher 3's feedback table) |
| Document Intelligence or a converter | Text from PDF and Office files | Long documents, slides | When needed | The first report: 1.50 to 10 dollars per 1,000 pages | Cloud AI team | None | Listed, 6.2 |
| A Microsoft 365 Copilot Premium license and its retrieval interface (lead only) | Use the organization's own Copilot index through its retrieval interface instead of building one | An alternative to all of the above | Only if the organization has it | Per user license | Licensing owner and the Microsoft 365 admin | None | New. SNIPPET only; I did not open the page for the interface. The overview page (READ) says the semantic index is made for users with the paid license |
| Network opening to the search service or model endpoint | A firewall rule or private endpoint | Azure AI Search; embedding | When used | Per hour for a private endpoint (price unread) | Network team | The container environment's network type cannot change (first report, 6.4) | Listed, 6.4 |

Not needed for files with an index or for BM25 in the backend: any search service, any model deployment, any embedding quota.

---

## What this means for this product

Options for the first knowledge source, with the cost of each. The evidence favors one of them for "later", not for "first".

| Option | What it is | Cost | What changes in the product |
|---|---|---|---|
| **1. Files with an index in the prompt, two tools** | The first report's recommendation. | Per question: many model steps. The new study shows 226 thousand tokens per question for a file agent at 1,144 short documents, with no index in the prompt. With an index in the prompt it is probably less (INFERENCE, not tested). Weights by hand: front matter and the order of the index. | Backend: two tools with read-only rights, a rule on what the model may open. Frontend: show sources with title, status and date. API contract: the source list in the stream gets `status` and `date` fields. Database: nothing. |
| **2. The same two tools, with BM25 behind `search`** | Keeps the index file as the table of contents. Adds a ranked word search that returns a few files with a snippet. | A small search code or a database full-text index. The new data says this is cheaper and better than the file agent once the collection grows (about 5.8 thousand against 226 thousand tokens per question, different corpora so only a guide). A glossary file or synonym list for the vocabulary mismatch. | Same as 1. The search tool reads the front matter and returns it. If the documents move into Azure SQL later, `search` changes and nothing else does. |
| **3. Hybrid search with a reranker (Azure SQL or Azure AI Search)** | The vendor-standard path. | A new service or a new pipeline: embeddings, chunking, sync jobs. Scoring profiles carry the weights. No independent test shows it beats option 2 at the first source's size. | Backend: loading job and a client. Database: a document table and columns for weights, or a search index. Requests: embedding model, search service (see the table above). |

What the evidence says (INFERENCE): below the size of the first source, options 1 and 2 are both inside the range where the file agent is as good as BM25. Above it, option 2 is better supported than option 1. Option 3 has strong vendor support and weak independent support. Hosted agentic retrieval adds a model and billing in tokens for a gain that the page does not quantify.

What would have to be decided early, because it is costly to change (INFERENCE):
- The shape of the result of `search`: id, title, section, status, owner, effective date, snippet. This lets weights and sources work later without changing the API.
- Where the weight fields live: in the front matter of the files first. If they move to Azure SQL later, the front matter is the import.
- A rule that drafts and archived files are not reachable by the tools.

Not part of this section: the cache, feedback and database use (other researchers), and Azure roles in detail (Researcher 4).

---

## What can only be learned by trying

1. Whether a small Claude model finds the right file from a short index, on the real documents, and in how many steps. All studies above use other models.
2. Where the project's own crossover is: the same questions at 100, 500 and 2,000 documents, with and without a BM25 search tool. The new study's crossover is for synthetic, short documents.
3. How often the user's words and the documents' words differ, and whether a glossary file fixes it.
4. Whether a status and date in the tool result changes which source the model trusts, and whether the model follows a written source-priority rule when two documents disagree. A test with two planted conflicting documents is cheap.
5. How much of the real collection is PDF, slides and spreadsheets, and what the conversion loses.
6. Whether the people who own documents will keep `status` and `review_by` right.
7. Whether the harness of the SDK changes the score of a file agent as much as the papers say.

---

## Not found or not verified

1. **No test of "an index file in the prompt plus file tools" at any size on ordinary documents.** The new scaling study tested a file agent without such an index. Vercel's test (first report) is five questions.
2. **No study with a small Claude model on business documents.** The nearest are one 27B open model (scaling study) and Haiku 4.5 on chat history (first report).
3. **No independent repeat of the FinanceBench claims** (PageIndex 98.7%, AgenticRAG 92%). I read the abstract of AgenticRAG only, and the PDF body of AgenticRAG and HERB was unreadable. HERB's method and per-method numbers are unknown to me beyond "best average 32.96".
4. **No measured effect of a "verified", "vetted" or authority weight on answer quality.** Glean's page says verification does not (on the page I read) affect ranking. I could not confirm that any product ranks verified items higher except Moveworks ("small boost", no size) and Guru ("verified only" mode).
5. **Whether Azure AI Search's default settings explain its 48.4 on the Onyx benchmark.** I did not see the configuration. I do not know what "OpenClaw" is.
6. **Azure SQL Database and thesaurus files.** I could not confirm that full-text thesaurus support exists in Azure SQL Database. Researcher 4 should check.
7. **Whether Claude models can plan queries in Azure AI Search's agentic retrieval.** The page I read names an Azure OpenAI model.
8. **Pages I did not open:** Glean's technical docs (I used a blog, a community page and a 2023 summary), Rovo's internals (only a quality blog), any Google page (SNIPPET), the Microsoft 365 Copilot retrieval interface page (SNIPPET), Onyx docs on ranking (nothing found), the full text of HoH, CONFLICTS, LegalBench-RAG follow-ups, the arXiv 2605.05538 body, the FinSAgent paper, the 1,200-filing study of hierarchical systems, Office Comprehension numbers beyond the abstract, ParseBench.
9. **Maintenance state of open-source projects.** PageIndex, RAPTOR and EnterpriseRAG-Bench pages showed no commit dates or releases. Licenses: PageIndex MIT, RAPTOR MIT, EnterpriseRAG-Bench MIT (all READ).
10. **FAQ lists.** No head-to-head test of matching known questions against RAG over the same answers.
11. **Spreadsheets and slides.** No test of ways to find or read them. Only studies of how well a model understands a file once it has it.
12. **Real incidents of old documents winning.** Only vendor warnings and one benchmark (HoH, abstract). I found no account of an organization that measured stale-document harm in its own assistant.
13. **Position of the owner's own guess about "the mapping of a team's database".** That is Researcher 2's question. I only note that the one real case (Vercel) was a set of files that define tables and joins, and that it is five questions.
14. **A correction to the first report.** Its statement that nobody has measured the size at which file agents stop working needs this edit: one synthetic, one-model study now has (2.1). Its description of arXiv 2602.23368 as support for grep-style agents needs the limits in 2.3.
15. **A lead that the main agent saw in a search on 2026-12-07 and did not open.** Microsoft Learn has a page on setting freshness for agentic retrieval in Azure AI Search (https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-how-to-configure-freshness). It may change row F of section 4, and section 5.3.
