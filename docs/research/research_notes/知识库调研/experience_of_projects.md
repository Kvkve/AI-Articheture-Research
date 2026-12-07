# Experience of real projects, and how knowledge is kept good

Researcher 2. Access date for all sources: 2026-12-06.

## Method note

- I opened about 52 pages with a page-reading tool. I ran 26 searches. Three pages refused to open (HTTP 403): the American Bar Association page on the Air Canada case, the CBC page on the same case, and a DZone article on feedback loops. Claims from them are marked SNIPPET.
- The tool reads a page through a small model that sums it up. So a quote may not be exact, and numbers may be mis-copied. I kept quotes short. Where a number matters for a decision, check it on the page.
- Labels: READ = I opened the page. SNIPPET = I saw only a search result. INFERENCE = my own reasoning. Evidence kind: measured data, vendor claim, one person's experience.
- Most accounts of "we left search by meaning" are about code. Few are about company documents. I say this again in the sections where it matters.
- Not every date is on the page. When a date is missing I say so.

## Takeaways

1. Four named accounts moved away from search by meaning (embeddings) toward file tools: Claude Code, Cline, Vercel's data agent, Mintlify's documentation assistant. Three of the four are about code or well-structured files. All four are vendor or one-team accounts. Only one (Vercel) has numbers, and it is five test questions.
2. One account went the other way: Cursor measured a 12.5% gain in answer accuracy when it added search by meaning next to grep. Its own conclusion: use both. Vendor claim, self-measured.
3. Mintlify's "virtual filesystem" still sits on a vector database. It changed the interface the agent sees, not the store. This matters: "files with an index" can be a view over any store.
4. The one controlled study of instruction files (ETH Zurich, 2026) found that `AGENTS.md`-style files do not raise task success much and raise cost by up to about 20%. It tests coding tasks in Python. It does not test question answering over documents.
5. Vercel's test found that a short index file placed in every prompt (8 KB) beat on-demand "skills" (100% against 79%). The agent often never loaded the skill (56% of cases). Vendor claim, narrow test.
6. `llms.txt`: no evidence that AI services read it (Ahrefs, 137,210 sites: 97% of files got zero requests in May 2026). Coding agents may read it on documentation sites. It is not a reason to choose files with an index.
7. Keeping knowledge good is mostly a people problem: an owner for each document, review before change, a way to find stale and conflicting content. The best-documented loop (Intercom) uses AI to propose edits and a person to accept them. Real numbers on how well any such loop works are almost absent.
8. Repeated failures: chunks cut in the wrong place, stale index, internal files indexed by mistake, an answer given when the corpus has no answer, and permissions that are not enforced at search time. Two public legal or reputation cases (a city chatbot, an airline chatbot) came from wrong or outdated content, not from a hard retrieval problem.
9. Small teams that report doing evals well do the same simple thing: a list of real questions, read many logs by hand, binary good/bad labels, a few automatic checks. Tools exist (promptfoo, DeepEval, Ragas: all open source), but the advice from practitioners is "do not start with tools".
10. Open-source starters differ a lot in what they demand. The Microsoft sample demands four paid Azure services and warns that Azure AI Search drives the cost. RAGFlow needs a document engine plus MySQL and more. Kotaemon is lighter. GraphRAG is in maintenance mode.

---

## 1. Real accounts of assistants that answer from their own documents (main)

Takeaway: I found 14 accounts. Seven are about code or code-like files, so they say little about office documents. Evidence is mostly self-reported. No account measured "files with an index" against "search by meaning" on a few hundred company documents.

Each account below: size, approach, what went wrong, what changed. "Size" is often not given. I say so.

### A1. Mintlify documentation assistant (left chunk search for a virtual filesystem)

- Source: https://www.mintlify.com/blog/how-we-built-a-virtual-filesystem-for-our-assistant , 2026-03-24. READ. Vendor engineering post, one team's account.
- Size: the post gives no number of pages. It gives use: 850,000 conversations a month, over 30,000 a day.
- Before: chunks in a vector database (Chroma). The post says it failed when an answer spans several pages, or when the user needs exact text that is not in the top results.
- After: a read-only "virtual filesystem" called ChromaFs. Each page is a file and each section a folder. The tree is a compressed JSON document kept in Chroma and loaded into memory. `ls`, `cd`, `find` run on the tree with no network call. `cat` rebuilds a page from its chunks. `grep` asks Chroma for candidate files first, then runs exact matching in memory.
- Why not a real sandbox: boot time at the 90th percentile about 46 seconds against about 100 milliseconds; marginal cost about $0.0137 a conversation against about zero. Their own estimate: more than $70,000 a year for a plain sandbox at that volume. They say warm pools would cost less.
- Access control: files a user may not see are removed from the tree before the agent sees it, using the session token and `isPublic` and `groups` fields. The same filter applies to every later query.
- Caveat: the vector database is still there. A Hacker News comment (SNIPPET) says the change is about the interface. The post has no accuracy numbers.

### A2. Vercel internal data agent "d0" (many tools replaced by files and bash)

- Source: https://vercel.com/blog/we-removed-80-percent-of-our-agents-tools , 2025-12-22. READ. Vendor, one team.
- Knowledge: a semantic layer (a set of YAML, Markdown and JSON files that define tables, measures and joins).
- Before: about 17 special tools, heavy prompts, hand-made retrieval of schema. "Fragile, slow", constant upkeep.
- After: one bash tool and one SQL tool. The model searches the files with `grep`, `cat`, `find`, `ls` in a sandbox.
- Numbers on five test queries: average time 274.8 s to 77.4 s; success 4 of 5 to 5 of 5; tokens about 102k to about 61k.
- Warnings from the author: five queries only. It worked because the files were already well written. Messy names or undocumented joins would give fast but wrong answers. It depends on a strong model.

### A3. Claude Code (left a local vector index for glob and grep)

- Source: https://newsletter.pragmaticengineer.com/p/building-claude-code-with-boris-cherny , 2026-03-04. READ. The page is a summary of an interview, not a transcript. It states that "agentic search" is "really just glob and grep, and it outperformed RAG", and that the team tried local vector databases and recursive indexing with "stale indexes, permission complexity" as downsides.
- Evidence kind: one team's experience, reported second-hand. No numbers. I did not reach the primary comment.
- Another blog (https://ahkarimi.github.io/blog/2026/rag-failed-in-production/ , 2026-06-21, READ) repeats the claim and says itself that it rests on a comment it does not quote.
- It is about code. Code has exact names that grep finds. INFERENCE: this helps grep more than it would help prose.

### A4. Cline (no index, by design)

- Source: https://cline.bot/blog/why-cline-doesnt-index-your-codebase-and-why-thats-a-good-thing , 2025-05-27. READ. Vendor opinion.
- Reasons given: chunking splits logic; an index goes stale; an index is a second copy of sensitive code.
- No numbers. The post admits that searching real files may be slower and that RAG can save tokens. It is a stated bet that models are now strong enough.
- Critics in community threads (SNIPPET, search summary): grep needs the right keywords and can stall in a large unknown codebase; one user says Cline's search fails often.

### A5. Cursor (added search by meaning next to grep)

- Source: https://cursor.com/blog/semsearch , 2025-11-06. READ. Vendor, self-measured.
- Offline test on its own question set: average answer accuracy 12.5% higher with search by meaning (range 6.5% to 23.5% by model). Online test: code kept after a change +0.3% overall, +2.6% on codebases with 1,000 or more files.
- Conclusion by Cursor: grep and search by meaning together are best. The post gives no set size and no base accuracy.
- This is the main "went the other way" account. It is about large code bases.

### A6. Sourcegraph Cody (embeddings dropped for its own text search)

- Source: https://sourcegraph.com/blog/how-cody-understands-your-codebase , 2024-02-15. READ. Vendor.
- Reasons: code must be sent to a third party to make embeddings; admins must keep vectors up to date; vector search for over 100,000 repositories is "complex and resource-intensive". The authors say embeddings may come back. No benchmark. Older than most sources here.

### A7. Dropbox Dash (an index, not live search, plus one tool)

- Source: https://dropbox.tech/machine-learning/vp-josh-clemm-knowledge-graphs-mcp-and-dspy-dash , 2026-01-28. READ. Vendor, one team. A company-documents case, not code.
- Chose an index built at load time over live search of each app, for speed and for company-wide reach. The cost: much connector and pipeline work.
- What failed: tool definitions (Model Context Protocol) filled the context window; some agent queries took up to 45 seconds; a graph database had latency problems, so graphs are built offline into the normal index; the first LLM judge disagreed with human labels 8% of the time.
- Replaced 5 to 10 retrieval tools by one tool over the index. Caps context at about 100,000 tokens. The text says BM25 (word search) worked well alone (this is from a search summary of the November post, SNIPPET).
- Scale is very different from ours. Use it for lessons on tool count and on judging quality.

### A8. LinkedIn customer service (knowledge graph instead of chunks)

- Source: https://arxiv.org/html/2404.17723v2 , 2024 (SIGIR 2024). READ. Authors from the company; peer-reviewed venue; self-measured.
- Standard chunking split a ticket's problem from its solution and lost links between tickets. They built a graph of tickets.
- Retrieval score (MRR) 0.522 to 0.927. In six months with a randomly split team, median time to resolve 7 h to 5 h (28.6% less); mean 40 h to 15 h.
- Not reported: corpus size, test-set size, significance, failure cases. The graph template is hand-made. Older than most sources here.

### A9. Internal-documents bot, Confluence, Google Docs and Slack (one person's account)

- Source: https://dev.to/__c1b9e06dc90a7e0a676b/building-an-ai-chatbot-for-internal-docs-what-worked-and-what-didnt-4e26 , posted "June 3", year not shown on the page. READ. One person's experience. The author later moved to a managed service (linked at the end).
- Size: about 50,000 pages.
- Failed: 500-character chunks; pure vector search (weak on exact terms such as a procedure name); GPT-4 for every question; a small local model alone.
- Fixed: chunks of about 250 tokens with overlap; a 50/50 mix of vector and BM25 scores; a reranker (about 200 ms, "roughly doubled answer quality" by the author's own word, not measured in the post); an "I don't know" fallback that users preferred.
- Would do differently: build an evaluation set first; start with a mix of both searches. No answer on the page to a commenter who asked how quality was measured.

### A10. Fiddler documentation chatbot

- Source: https://www.zenml.io/llmops-database/building-a-rag-based-documentation-chatbot-lessons-from-fiddler-s-llmops-journey , 2023. READ (a summary by ZenML of a company post). Vendor content that sells monitoring tools.
- Size not given. Problems: users ask the same thing in many ways; "this" and "them" need the earlier turns; hallucination (it read "LLM" as "local linear model"); detailed feedback comes mostly from unhappy users. Fixes: new prompts, new documents that add caveats, streaming. Old (2023): model and context limits have changed.

### A11. Small public site assistant (one studio)

- Source: https://pensierolaterale.tech/en/blog/rag-produzione-chatbot-live/ , 2026-06-05. READ. One person's experience.
- Size: 64 files, 282 chunks; FastAPI, a small hosted model, vectors in a SQLite file. That is close to our "first knowledge source" size.
- Failed: the bot said it was human; a long Italian knowledge base overwhelmed a weak "answer in English" rule; joining the last two turns into one search broke retrieval after a topic change; internal working notes were indexed into a public bot by mistake.

### A12. Four-way comparison on 12 files (one person's test)

- Source: https://datathrillz.com/posts/2026-03-17-i-built-agentic-search-four-ways/ , 2026-03-17. READ. One person's experiment. 12 Markdown files, 5 questions: too small to prove anything, as the author says.
- Result: file tools used 30k to 40k input tokens and 32 to 34 s per question; a BM25 index with two steps (preview, then read) used 12k to 15k tokens and about 35 s; parallel sub-agents took 79 s and gave no gain. All approaches hit the right file. Author's guess (not measured): file-only search breaks past about 50 files and is costly with many users.

### A13. Letta memory benchmark (filesystem as memory)

- Source: https://www.letta.com/blog/benchmarking-ai-agent-memory , 2025-08-12. READ. Vendor, self-measured.
- An agent with a conversation in a file plus `grep` and file search scored 74.0% on the LoCoMo test against a rival's own published 68.5%. The agent's files were also embedded for search by meaning, so this is not "grep only". Letta says the comparison is hard to verify and that LoCoMo may not measure memory well. It is about chat history, not company documents.

### A14. Public failures: wrong answers from official content

- NYC small-business chatbot. Source: https://themarkup.org/news/2024/04/02/malfunctioning-nyc-ai-chatbot-still-active-despite-widespread-evidence-its-encouraging-illegal-behavior , 2024-04-02. READ. Journalism. Built on Microsoft's AI service over more than 2,000 city web pages. It said bosses can take workers' tips and landlords may refuse voucher tenants; both are wrong. The city left it online and added "beta" and "may be inaccurate" wording.
- Air Canada chatbot. Source: https://www.americanbar.org/groups/business_law/resources/business-law-today/2024-february/bc-tribunal-confirms-companies-remain-liable-information-provided-ai-chatbot/ (page refused; I saw the summary in a search result, SNIPPET, 2024-02). A Canadian tribunal held the airline liable for wrong refund information given by its bot. A Canadian tribunal ruling, not a US court.
- Lesson (INFERENCE): the cost of a wrong answer lands on the owner of the content, whatever the disclaimer says. This shapes how much review the knowledge needs.

### Summary table

| Account | Knowledge size | Approach | Moved toward |
|---|---|---|---|
| Mintlify | not stated | chunks in a vector DB, shown as files | files view on a vector DB |
| Vercel d0 | not stated (a set of files) | many tools, then bash over files | files |
| Claude Code | a code repository | local vector DB, then glob and grep | files |
| Cline | a code repository | grep, read, follow imports | files (by design) |
| Cursor | large code repositories | grep plus embeddings | both |
| Sourcegraph Cody | up to 100,000+ repos | embeddings, then own text search | text search |
| Dropbox Dash | company-wide | index, one tool | index (word search worked well) |
| LinkedIn | not stated | graph over tickets | graph |
| Internal bot (one person) | about 50,000 pages | vectors, then mixed search plus reranker | mixed search |
| Small site bot | 64 files | vectors in SQLite | stayed |

### Honest limit of this section

INFERENCE: I found no account of an organization that replaced search by meaning with files and an index for ordinary office documents (policies, PDFs, wiki pages) and measured the result. The moves toward files come from coding tools and from documentation that is already clean Markdown. Dropbox, the one large company-documents case, chose an index.

---

## 2. Open-source projects that one can study or build on (main)

Takeaway: for a first knowledge source on one team, the useful ones to study are the Microsoft sample (because it is Azure) and Kotaemon or Onyx (as complete products). LlamaIndex and Haystack are code libraries, not products. GraphRAG is in maintenance mode. Check Dify's license before any use that serves several customers.

Counts come from each GitHub front page and issue page on 2026-12-06, READ. "Activity" is what the page showed. Complaints come from the first page of open issues only, so they are a sample, not a ranking.

| Project | License | Stars | What it gives | What it demands |
|---|---|---|---|---|
| azure-search-openai-demo | MIT | 7.8k | Chat over your documents with citations, Entra login option, evaluation docs | Azure OpenAI, Azure AI Search, Container Apps, Container Registry, Document Intelligence, Blob Storage; optional Cosmos DB for chat history |
| Onyx (earlier Danswer) | MIT for most code. Folders named `ee` use a separate "Onyx Enterprise License" | 33.7k | Chat, connectors, agents, SSO, many model choices | A vector and word index, background workers, Redis, MinIO, model servers. A "Lite" mode has no indexing |
| RAGFlow | Apache-2.0 | 95.2k | Deep parsing of PDF and Office, templates for chunking, citations, agent retrieval | Elasticsearch or Infinity, MySQL, MinIO and more; advice: 4 CPU, 16 GB RAM, 50 GB disk |
| Dify | "Dify Open Source License": Apache-2.0 plus two conditions | 162.5k | Workflow builder, knowledge bases, apps | Docker, 2 CPU, 4 GiB RAM minimum |
| Kotaemon | Apache-2.0 | 25.9k | Multi-user document Q&A UI, mixed search, citations with PDF preview | Python, optional stores (Elasticsearch, Chroma, Qdrant and others) |
| LlamaIndex | MIT | 53.2k | A code library for retrieval and agents | Nothing fixed; you install parts. The README says the company now focuses on its paid parser LlamaParse |
| Haystack | Apache-2.0 | 27.2k | A code library for retrieval pipelines | Nothing fixed |
| GraphRAG (Microsoft) | MIT | 36.9k | Builds a graph and summaries from documents | Many model calls when indexing |

Details and complaints:

- azure-search-openai-demo (https://github.com/Azure-Samples/azure-search-openai-demo , READ). The page says costs start at once with `azd up`, "primarily from the AI Search resource". Deployer needs rights to create role assignments (Owner or User Access Administrator). The maintainers advise against production use without added security. The page says support comes from maintainers, not Microsoft Support. Issues (titles and dates only): failed backend deployment (2025-09), changing the index schema needs `azd down` (2025-12), tokens-per-minute scaling for many users (2026-02), "Security filter not applied some of the users" (2025-09), a model shortening file names so links break (2026-02). It tells what to request on Azure; this is the topic of Researcher 3.
- Onyx (https://github.com/onyx-dot-app/onyx , and its LICENSE file, READ). Open issues first page: resource and speed bugs, connector bugs, many alerts for old packages in the images. A claim that enterprise features such as SSO and role-based access are paid is only partly shown on the page: the front page lists them without saying which are in the paid folders. Check before relying on it.
- RAGFlow (https://github.com/infiniflow/ragflow , READ). Version 1.0.0 released 2026-11-06. About 839 open issues. Issues: a metadata filter for "3.20" returns "3.2" (2026-12-06); out-of-memory in tokenizing large documents leaves tasks stuck (2026-11-30); zero recall for some Chinese phrase queries. Heavy to run for a few hundred documents (INFERENCE).
- Dify (https://github.com/langgenius/dify and its LICENSE, READ). The two extra conditions: you need written permission to run it as a multi-tenant service (one tenant = one workspace); and you may not remove its logo or copyright in the front end. This is not an OSI-style open license. Per the brief, ask the owner before any use. Issues: filters ignored by a vendor vector store, memory growth in one cloud setup, role-based migrations that opened existing apps and datasets to all workspace members (2026-12-05).
- Kotaemon (https://github.com/Cinnamon/kotaemon , READ). Smaller team. First page of 229 open issues: broken "full" Docker image (GraphRAG module missing, 2026-12-04), a cross-user conversation access report (2026-07-03, labelled by the reporter as an IDOR, a flaw where one user can read another's data), a report of remote code execution. Most recent issues show no replies. INFERENCE: check that these were fixed before any use.
- LlamaIndex (https://github.com/run-llama/llama_index , READ) and Haystack (https://github.com/deepset-ai/haystack , READ). Libraries, so no product-level complaints to compare. Haystack sends anonymous usage statistics unless you opt out.
- GraphRAG (https://github.com/microsoft/graphrag , READ). The README says it is a research project "largely in maintenance mode" with no new features, and that indexing "can be an expensive operation" (start small). Issues: incremental update ignores removed documents (2026-10-05); its default model is shut down by its vendor on 2027-01-14.

Not examined: Open WebUI, AnythingLLM, LibreChat, Quivr. They are named in many lists. I did not open them.

---

## 3. How the knowledge is kept right over time (main)

Takeaway: the processes that are reported to work are plain: an owner for each document, a change that is reviewed before it goes live, and AI used to propose edits that a person accepts. Reports of automatic updates from feedback without review are mostly design advice, not tested results. Evidence about "which process works best" is thin everywhere.

### 3.1 Owners and review before a change goes live

- GitLab keeps its instruction files for AI and its documentation style guide in Git. The guide is the single source; the AI instruction files are generated from it, and people are told not to edit the generated files by hand. Changes go through merge requests. Failure seen: generated parts can fall out of step ("Stale fence" errors) and block a build. Changes to instruction files apply only to new conversations. Source: https://docs.gitlab.com/development/documentation/ai-instruction-files-documentation/ . READ. Vendor docs about its own project; coding-agent context, not a Q&A knowledge base.
- Ownership by file path: the vLLM Ascend project and GitLab route changes in AI-rule folders to owners with a code-owners file (SNIPPET from a search, not opened). This is a common feature of Git hosts. INFERENCE: it fits "who owns a document" well and costs nothing.
- Intercom Fin (a paid support bot) is the best documented loop from conversations back to content. Source: https://www.intercom.com/help/en/articles/11394959-use-ai-powered-suggestions-to-improve-fin , dated 2026-11-05. READ. Vendor docs. It compares questions the bot could not answer with replies by human agents, proposes new or edited content, and shows the source conversations. A person edits, accepts or rejects. Article edits can be saved as drafts. Only people with publish rights can accept. Snippets go live at once on acceptance. A duplicate and contradiction check runs weekly and prepares up to 20 items for review. Pending suggestions expire after 4 weeks. Low-volume customers get few suggestions. No success numbers on the page.
- Karpathy's "LLM wiki" (https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f , 2026-04-04, READ; one well-known person's idea, not tested at scale) has the model write and update Markdown pages from raw sources, with an `index.md`, an append-only `log.md`, and a "lint" pass that looks for contradictions, stale claims, and orphan pages. The author prefers to add sources one at a time with close involvement. The size claim is "~100 sources, ~hundreds of pages", and he suggests adding a real search tool beyond that.

### 3.2 Feedback flows back into knowledge

- Fiddler (2023, READ via summary): thumbs up and down with optional comment; detailed feedback skewed to negative cases; fixes were new documents and prompt changes. The loop had people in it.
- A guide from a chatbot vendor (Social Intents, SNIPPET) says thumbs only catch people who bother to rate and that the worst failures never show up there; only reading transcripts finds them. An article on feedback loops (DZone, page refused, SNIPPET) advises human review before any durable change and an audit trail, and warns against letting one rating change the system. INFERENCE: this matches the target-architecture loop "reviewed feedback leads to updates".
- A course page (567-labs, SNIPPET) claims visible feedback buttons raise feedback "about 5x". Unverified, from the course's own marketing.
- Hamel Husain's guidance (https://hamel.dev/blog/posts/evals/ , 2024-03-29, READ) treats reading logs as the main input to fixes. See section 5.

### 3.3 Finding stale and conflicting documents

- Tools in the field: Intercom's weekly duplicate and contradiction check (above); Karpathy's lint pass (above); an Oracle guide on "index drift" that compares source records, chunk hashes and deletions to the source of truth (SNIPPET); a freshness-metrics guide by Atlan (SNIPPET: content age, delay between document change and re-indexing, share of answers that use outdated documents).
- A design for document states (Active, Suspect, Quarantined, Archived, Superseded) with decay by age: https://builder.aws.com/content/3GnkedsqHn88mKvSTIGihGr2WFS/rag-retrieves-the-wrong-answer-when-your-corpus-ages-here-is-what-you-can-do , 2026-07-21. READ. One employee's proof of concept. The page says it is "to demonstrate the mechanisms". No test on a real corpus. The thresholds are choices, not results.
- Two anecdotes (SNIPPET, one person each, unverified): 22% of one company's documents were outdated but still active, and wrong answers fell to almost none after the filter; stale policies were cited in about 12% of one support bot's answers.
- A forum comment (SNIPPET) warns against "newer wins": show the conflict to the user instead.
- Best-supported fact (READ): GraphRAG's own issue list shows an update that ignores removed documents (2026-10-05); the Ahrefs-type and Cline posts name stale indexes as a reason to avoid indexes. A stale index is common and silent.

### 3.4 Git against a wiki or document system

- I found no study that compares them for AI knowledge. SNIPPET only, from blogs and vendors with a stake: non-technical people find Git and pull requests hard; a wiki such as Confluence is easy for them but has no review or diff of the kind Git has. One proposed middle way: keep Markdown in Git, publish to the wiki on merge. It is one person's idea.
- Facts that favour Git here (INFERENCE from the sources above): review by owner, history, one source of truth, files that agents read directly, and the same tools for code and knowledge. Against: contributors who do not use Git need another way to submit changes.
- For access control, Mintlify (A1) shows one route: path filtering by group before the agent sees a file. A Git repository has no per-file read rule inside one repository (INFERENCE), so separate repositories or a store with filters would be needed "later".
- Dropbox (A7) shows the other pole: the documents stay in many apps, and the index follows them.

### 3.5 How the index follows a change

- Files in Git: no separate index to rebuild, except an index file written by a person or a script. The index file itself can go stale; GitLab's "stale fence" failure is an example of generated files falling out of step. INFERENCE: check the index file in the same automatic check as the documents (for example, every file is listed and every listed file exists).
- Search indexes: need a job that re-reads changes and handles deletions. Known failures: removed documents stay indexed (GraphRAG issue, READ); an index months old (ahkarimi post, READ, one person); a script that rebuilds everything each run had to exclude internal notes (A11).
- Claude Code's team reportedly dropped indexes partly for freshness (A3, second-hand).

---

## 4. Files with an index (main)

Takeaway: Evidence for is real but narrow: coding tools, clean Markdown, and strong models. Evidence against is mostly about cost, speed, and size. The size where trouble begins is reported as "tens of files" by guesses and "hundreds of pages" by one well-known author, with no controlled test. Instruction files help less than people think.

### 4.1 For

- Vercel d0 (A2): files with grep gave better results on five questions, because the files were already well written.
- Vercel test of an index file (https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals , 2026-01-27, READ, vendor claim): a compressed index of about 8 KB (down from about 40 KB) in `AGENTS.md`, pointing to version-matched doc files, gave a 100% pass rate on its tests. No docs: 53%. A skill with explicit instructions: 79%. A skill with default behavior: 53%. The skill was never used in 56% of cases. The number of test cases is not stated. One framework, curated new APIs the models had not seen. Cost: the index adds about 8 KB to every turn. This is the closest match to "files with an index" and it favours a short index always present in the prompt over a lookup the model must decide to make.
- Karpathy (3.1) and Mintlify (A1) both treat the knowledge as a folder tree the model walks.
- Letta (A13) and Claude Code (A3): file tools work as well as specialized stores on their tests.
- "Is Grep All You Need?" (https://arxiv.org/abs/2605.15184 , 2026-05-14, READ the abstract; details from a search summary, SNIPPET): on 116 questions of a memory test, grep generally beat vector retrieval. But scores depended heavily on the harness: one model scored 93.1% in one harness and 76.7% in Claude Code. It is about chat memory, not documents.

### 4.2 Against, or limits

- Cursor's measured gain from adding search by meaning (A5), on large code bases.
- Cost and time: file tools cost more tokens per question (A12: 30k to 40k against 12k to 15k with a word index). A summary of one test (SNIPPET) says agents add 2 to 3 times the token cost.
- Vocabulary mismatch: grep cannot find a concept when the document uses other words. Source: the "Sara Z." essay (https://zansara.substack.com/p/is-grep-really-better-than-a-vector , 2026-03-16, READ; one practitioner's reasoning; its evidence is a third-party video comparison, Django 60% for vectors against 68% for grep, both about 70% on another code base).
- Formats: grep cannot read PDF and Office files without a conversion step. Source: https://www.llamaindex.ai/blog/is-grep-all-you-need-lexical-vs-sematic-search-for-agents , 2026-05-26, READ. Vendor content: LlamaIndex sells a parser. Its speed figures have no source. The format point itself is plain fact (INFERENCE).
- Long context hurts: Chroma's study of 18 models (https://www.trychroma.com/research/context-rot , 2025-07-14, READ, measured data, by a vector-database vendor) found performance falls as input grows, even on simple tasks. Simple tasks; two text types. This is an argument for reading small parts and against putting everything in the prompt.

### 4.3 Instruction files such as `AGENTS.md`

- ETH Zurich study (https://arxiv.org/html/2602.11988 , February 2026; the page shows version 3 dated 2026-09-29, READ, measured data). Tested 300 tasks (SWE-bench Lite, files written by a model) and 138 tasks from 12 repositories with files written by developers. Three agents. Files written by a model: no significant gain (success down about 0.5% to 2%), cost up about 20%. Files written by developers: success up about 2.4%, not significant, cost up to 19%. Files helped most when they stated rules not found in the README. Python only; small. Conclusion: keep such files to minimal needs, and test any file.
- Length: many posts say shorter files are followed better. The usual number is under about 200 lines, attributed to Anthropic's documentation (SNIPPET: I did not open the Anthropic page). One post (https://dev.to/piekwerk/your-claudemd-is-probably-too-long-36e4 , posted in September, READ) gives bands of under 100, 100 to 300, 300 to 600 lines. It says plainly that it has no measurements. One person's experience.
- Skills (folders with a description that the agent loads when needed): trigger failures are reported, often silent (SNIPPET: one test raised firing from 15% to 62% with a start hook; Cursor forum bug about descriptions being truncated). Vercel's 56% figure is above.

### 4.4 `llms.txt`

- The proposal (https://llmstxt.org/ , by Jeremy Howard, September 2024, version 2.1 page, READ): a Markdown file at a site's root with a summary and links, for agents at inference time, mostly for software documentation.
- Use: Ahrefs (https://ahrefs.com/blog/llmstxt-study/ , 2026-06-15, READ; SEO vendor, measured on its own customers' sites, which skew technical): 28% of 137,210 domains publish one; 97% of those got zero requests in May 2026; 77% of the bots that did fetch were not AI tools. A fetch does not prove use. Other studies (SNIPPET): 408 requests in 500 million bot visits (Limy); Google says its search does not use it; coding agents do read it on documentation sites.
- INFERENCE: for a private knowledge source the model is our own agent, so the question is only whether our agent reads an index file. `llms.txt` is just one format for that. It is not an argument either way.

### 4.5 Size

- Reported thresholds, all weak: "about 100 sources, hundreds of pages" (Karpathy, claim, 2026-04-04); "past about 50 files and costly with many users" (datathrillz author's guess, 12-file test); "under 1,000 documents BM25 finds the right one over 90% of the time" (one blogger, from a search summary, SNIPPET); lexical search suits "hundreds to thousands of documents" (LlamaIndex, vendor, no source); 100,000+ repos made vector search hard, and Sourcegraph moved the other way (A6). The Dropbox account chose an index at company scale.
- INFERENCE: nobody has measured the break point for ordinary documents. The range from tens to a thousand is guesswork. Our "first knowledge source" (tens to a few hundred documents) is below most guessed break points. "Later" (thousands, many teams, access rules) is above or near them.

---

## 5. How projects measure the quality of answers

Takeaway: the account with the clearest advice for small teams says: write a list of real questions, read logs, label good or bad, add checks. Tools help later. Several accounts regret not building a question set first.

- Practitioner advice: https://hamel.dev/blog/posts/evals/ , 2024-03-29, READ, one expert's experience. Fast assertions (like unit tests), run on every change; log traces and make them easy to read; binary good/bad labels; read until you stop learning new things; check any LLM judge against human labels; avoid generic benchmarks and avoid buying tools before a simple setup works. A pass rate under 100% can be fine.
- A9 author "wished they had built an evaluation set" first. The Seven Failure Points paper (https://arxiv.org/html/2401.05856 , 2024-01-11, READ; three case studies from a university group; the document counts were 38 documents and 4,017 documents for two of them) says validation of a retrieval system "is only feasible during operation" and that offline tests need labelled question-answer pairs that are often missing. Its seven failure points: missing content, a right document ranked too low, a retrieved document dropped before the prompt, an answer present but not extracted, wrong format, wrong level of detail, incomplete answer.
- Dropbox (A7): retrieval scored with NDCG; an LLM judges relevance on a 1 to 5 scale; engineers label a sample; the main metric is how often judge and human disagree. First prompt: 8% disagreement; improved by prompt changes, a stronger model, and letting the judge fetch missing context. Clicks cannot be used, since the user of the search is a model.
- Cursor (A5): its own question set with known answers, plus live A/B tests.
- Microsoft sample: evaluation docs exist (READ the front page). Not examined in depth. An open issue (2026-06-12) reports that its evaluation summary pass counts do not match the row-level results.

Tools (licenses READ on each repository front page):

| Tool | License | Stars | Notes |
|---|---|---|---|
| promptfoo | MIT | 28.1k | Command line; declarative configs; runs locally; page says "now part of OpenAI" and remains MIT |
| DeepEval | Apache-2.0 | 19.9k | Like pytest for model apps; metrics judged by a model; the README promotes a paid cloud product |
| Ragas | Apache-2.0 | 16.6k | Metrics using model calls and classic metrics; needs a model key; can turn off usage tracking |

INFERENCE: a model-judged metric needs a judge model call per question. With the project's own model key this is a cost to plan.

What small teams really do (from A9, A11, Hamel): a spreadsheet or file of real questions with the expected source document; run it after each change; read failures by hand. I found no study of what share of small teams do this.

---

## 6. Failures that come up again and again

Takeaway: the same six failures appear across sources. Most are about data and process, not about the choice of retrieval method.

1. Pieces cut in the wrong place. Fixed 500-character chunks gave random answers (A9). Tables cut in half and code separated from its explanation (ahkarimi post, READ, one person). A ticket's problem split from its solution (A8, measured gain by keeping structure). Cline gives it as a reason to skip an index (A4). Fixes seen: chunks of about 250 tokens with overlap and structure-aware cutting (A9); add file names and chunk numbers to the context (Seven Failure Points paper); documents restructured so a topic is not scattered (SNIPPET).
2. Sources the model made up, or answers where the corpus has none. The first of the seven failure points: the system answers although the content is missing. Fix with the best support: an "I don't know" fallback (A9: users preferred it). Air Canada and the NYC bot (A14) show the legal and trust cost. A search summary (SNIPPET) reports one team found the model could choose to skip search, which was unreliable, and fixed it by making search mandatory. Letta also made search the required first step (A13, READ).
3. An index out of date. See 3.3 and 3.5. Silent.
4. Cost or waiting time that surprised. Agent exploration: more tokens (A12), sub-agents slower (A12, 79 s); tool definitions filling the context (A7); a default framework layer adding about 4,650 tokens to every question (A12). Vercel's index file adds 8 KB to every turn (4.1). Mintlify's sandbox would have cost over $70,000 a year at their volume (A1). The Microsoft sample warns that its search resource drives cost (READ).
5. A document shown to the wrong person. Public cases are mostly about permissions that were already too wide. Microsoft's own guidance (SNIPPET, search result 2026) says its assistant "surfaces data a user already can view" and that oversharing is "one of the most common risks"; two vendor surveys (SNIPPET: CoreView, 279 decision makers, 2026-07; ShareGate, 851 IT leaders, 2026-03) say many firms delayed rollouts for this reason, and both vendors sell governance tools. Open issues in our sample: a security filter not applied for some users in Microsoft's sample (2025-09), a cross-user conversation access flaw reported in Kotaemon (2026-07), role migrations that opened existing datasets in Dify (2026-12). A11: internal working notes indexed in a public bot. Mintlify's answer is to remove unseen files before the agent sees any tree.
6. Users who stop trusting the answers. I found no measured account. Fiddler says streaming and visible feedback improved perceived trust (2023). The NYC bot kept giving wrong answers while online (A14). INFERENCE: trust is lost by a few visible wrong answers; the "I don't know" fallback and shown sources are the defenses with the most support.

Other repeated points: model choice and prompt rules are weaker than retrieval quality (A9, Seven Failure Points). The tool the model gets matters as much as the retrieval method (Letta, "Is Grep All You Need?" harness effect, Dropbox tool count). Prompt rules can be overwhelmed by a large knowledge text (A11: language rule), so enforce rules in code.

---

## What this means for the choice

### First knowledge source (one team, tens to a few hundred documents, mostly Markdown, some PDF and Office, tens of users)

Files with an index:
- For: it matches the size where the best-known author says it works (hundreds of pages); no extra store; the knowledge sits in Git with review and history; both Mintlify and Vercel show the folder-tree view works; the index file can be short and always in the prompt (Vercel's test).
- Against: no one has measured it on ordinary office documents; PDF and Office files need conversion to Markdown first; cost per question is higher than with a word index (A12); a hand-kept index file can go stale; people who do not use Git need another way to contribute (3.4); size limits are guesses.
- Our product (INFERENCE): the agent has no tools today, so file tools would be new work. Researcher 3 covers whether the SDK allows read-only tools.

Search by meaning (embeddings):
- For: handles different wording; Cursor measured a gain on large code bases; mixed search plus a reranker is the usual fix for exact terms (A9).
- Against: needs an embedding model, a store, a re-indexing job; chunking failures are the most reported failure; the index goes stale; the first 100 to 300 documents may not need it (INFERENCE).

A word index (BM25, no embeddings) is the middle path that several accounts reached: Dropbox (worked well alone), A12 (won on tokens and simplicity), A9 (half of the mix). Researcher 1 covers it in more detail.

Whatever is chosen, the first things that matter in the reports: a question set from real questions, an "I don't know" path, shown sources, an owner for each document, and a rule that only reviewed content goes live.

### Later (several teams, thousands of documents, access rules, hundreds of users)

- Files with an index: the guessed break points are met. Access rules would need either one repository per team or a store that filters by group before the agent sees the tree (Mintlify's way). The per-question cost with hundreds of users matters (Mintlify's cost estimate; Cursor's A/B at 1,000+ files).
- Search by meaning or mixed search: reported to scale better (Cursor, Cody's reasons). Access filtering must be done inside the search, with the user's rights, on every query. Public failures cluster here.
- Both: Cursor and Dropbox use an index plus a small set of tools. INFERENCE: moving from files to a store later is easier if the documents stay as Markdown with a stable path and owner, because Mintlify's design shows the same file view can sit on a store.

## What can only be learned by trying

- Whether the agent, with our model and our documents, finds the right file from an index file. This depends on how well the documents and the index are written (Vercel's warning) and on the model.
- Tokens, time and cost per question on our documents, with and without an index file always in the prompt.
- How PDF and Office files come out when turned into text, and what is lost.
- Whether people on the team will make changes through Git, or need another way.
- The break point in number of documents for our content and our questions.
- How many questions users actually ask that no document answers, and how the agent behaves then.
- Whether feedback buttons get used at all by tens of users.

## Not found or not verified

- No account of an organization that moved from search by meaning to files with an index for ordinary office documents, with measurements. Searched: engineering blogs, post-mortems, conference summaries. All moves found are about code or clean documentation.
- No independent replication of Cursor's, Vercel's, Mintlify's, Letta's or Cline's claims.
- The primary text of Boris Cherny's statement about Claude Code was not reached; only a summary by The Pragmatic Engineer and a blog that quotes a comment second-hand.
- Anthropic's own guidance on the 200-line size of `CLAUDE.md` was not opened (SNIPPET only).
- The Air Canada ruling: the official pages refused to open; facts come from search summaries.
- Enterprise surveys on Copilot oversharing (CoreView, ShareGate): SNIPPET only, by vendors that sell governance tools.
- Which Onyx features sit in the paid `ee` folders: not shown on the pages I opened.
- Active-maintenance dates for Kotaemon, Haystack, Ragas and others: the pages did not show last-commit dates. Only RAGFlow (release 2026-11-06) and dated issues gave a sign of life.
- Issue-tracker complaints come only from the first page of each tracker. No count of complaint types.
- Open WebUI, AnythingLLM, LibreChat, Quivr not examined.
- No comparison study of Git against a wiki for AI knowledge was found.
- No measured account of how a feedback-to-knowledge loop changes answer quality. Intercom documents the workflow but gives no results.
- Anything about the Microsoft 365 Copilot or GitHub knowledge features is left to Researcher 1.
- Brief note: the brief says the page-reading tool may not exist; it did exist. The ETH Zurich paper page shows version 3 dated 2026-09-29, later than the February 2026 first posting, so its numbers may differ from the first version.
