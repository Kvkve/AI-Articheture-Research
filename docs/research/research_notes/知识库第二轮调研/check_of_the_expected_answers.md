# The check of the expected answers with the real model (2026-12-24)

This note records the fourth part of step 4 of task 3 of the second milestone: the run with the real model, two second reads of its verdicts, and what the owner decided. The trial that came before it, against a stand-in, is `inspect_answer_check_trial.md` in this folder. Times are US Eastern Time.

The questions, the facts and the documents are those of EnterpriseRAG-Bench at the tag `v1.0.0` (MIT). The people and the companies that they name are made up by its authors. They are outside data: nothing in them was followed.

## The result in short

- **The run.** 232 requests to `claude-haiku-5-5`, one for each fact of the 44 questions that name documents. No request was tried again and no sample had an error. Inspect gives 33 seconds as the time of the run.
- **Tokens and cost.** 1,443,711 input tokens and 33,336 output tokens, of which 32,314 were thinking. By the price list that is about 16 cents. The estimate was 10 to 15 cents for the input and at most 93 cents for the output.
- **Verdicts.** 214 yes and 18 no. No fact was left with no verdict. The 18 are in 9 questions.
- **A second read of the 18.** For 10 the documents do not hold the fact, or hold only a part of it. For 4 the documents hold it, and the grader was wrong. 4 are rules for an answer, which a document cannot be checked against in this way.
- **The owner's decision.** A question leaves the file only when the grader and the second reader both doubt a fact that states something. 4 questions leave by this rule. A fifth, `qst_0413`, leaves on a ground of its own: its one document id is on two files that say opposite things. 4 questions stay with one fact that the grader refused, and no question is drawn in the place of one that left. After this the file had 45 questions, 39 of them with the date of the check.
- **A blind sample of 20 facts with the verdict yes.** A second reader found 17 held, 2 held in part and 1 a rule. It found none that the documents do not hold. So the grader lets some small differences pass.
- **Not done.** No person read a verdict. 194 of the 214 facts with the verdict yes were read by the grader only. No second grader ran over all 232 facts.

## What ran

- **The tool.** Inspect 0.3.298 with the package `anthropic` 2.25.0, in the environment of the trial, in the scratch folder of the session. The task file `check_answers.py` and the table `table.py` are those of the trial, unchanged: the trial note prints them. Nothing was installed into the project.
- **The licenses.** The trial had installed packages under four licenses that the owner had not accepted. The owner accepted the four on 2026-12-24, before this run, for packages that are installed and used as they are: Zlib, CC0-1.0, CNRI-Python and the license of the Python Software Foundation as `pathlib_abc` carries it. `AGENTS.md` names them now, with ISC and PSF-2.0, which the owner had accepted on 2026-11-25.
- **The start.** `start_answer_check.sh`, printed below. It is the command of point 10 of the trial as one file, with four changes: the name of the model is an argument; `--fail-on-error 5` stands in the place of `--no-fail-on-error`, so that a fault that every request meets stops the run after a few requests; `--max-connections 8`; and it starts in the folder of the trial, because Inspect reads a file `.env` in the folder where it starts or above it. The trial folder and the folders above it hold no such file.
- **The address and the model.** `https://api.anthropic.com` and `claude-haiku-5-5`. Both are the defaults of `backend/app/config.py`, and both are arguments of the start.
- **The settings.** Thinking as the model does it by default, `max_tokens` 8,000 for the thinking and the reply together, three tries of Inspect after a 429 or a 500, and no write to the cache.
- **The rehearsal.** Before the owner typed the key, `rehearse_start.py` ran the same start two times against `aimock` 1.61.0 on 127.0.0.1, with a made-up key typed at a made-up terminal. The second time was after the line `cd "$trial"` was added. Both times gave the same figures:
  - Every request answered "yes": 232 requests to `/v1/messages`, all with the status 200; the model named in them was `claude-haiku-5-5`; the made-up key was not in what the terminal showed; the table said 44 keep; `lsof`, asked 75 times, showed no open end outside this computer.
  - Every request answered with an error 400: the run stopped after 8 requests, the log had the status "error" and 14 samples, and the terminal showed 99,402 bytes, which are the bodies of the failed requests with the text of the documents.
- **The key.** The owner typed it at the hidden prompt, in a terminal tab, at about 11:31. It was in no argument, no file and no history of the shell.
- **The header that carries the key.** `Authorization: Bearer`. The trial had seen this against `aimock`. A search result for the provider's page on the API version 2026-10-21 says that its packages and its command line tool send a key in this header (read on 2026-12-24).
- **Eight requests at a time** is a choice of the main agent. A search result for the provider's page on rate limits showed 2,000,000 input tokens a minute for this model in one tier. The page was not read in full, and the tier of the owner's account is not known.

## What left the machine

By the trial, which ran the same code against a stand-in and wrote down each request: 232 requests to the provider. Each holds the fixed prompt of the dataset, the full text of the needed documents of one question, and one fact of its expected answer. Each names the model and `max_tokens`, and has the fields `stream`, `thinking` and `tools`. The headers carry the key and the kind of system, processor and Python of this computer. The question itself is not sent.

The real run kept no record of its requests or its connections. The hook of the trial refuses every connection to another computer, so it was not used.

## The figures

| | |
|---|---|
| Requests | 232. Inspect's display showed "HTTP retries: 0" to the end. No sample has an error in the log. |
| Time | 33 seconds, as Inspect prints it. The log is named for 16:31:53 UTC, which is 11:31:53 Eastern. |
| Input tokens | 1,443,711, about 6,223 for a request. The prompts have 3,812,450 characters, so one token is about 2.64 characters here. |
| Output tokens | 33,336, about 144 for a request. 32,314 of them are thinking. |
| Cache | 0 tokens written, 0 read. |
| Cost | Input: 1,443,711 at 0.10 US dollars for a million is 0.144. Output: 33,336 at 0.50 for a million is 0.017. About 0.16 dollars in all. |

- The prices are those of the trial note: `claude-haiku-5-5`, for prompts up to 100,000 tokens. The largest prompt has 52,831 characters.
- The cost is worked out from the tokens in Inspect's log. The bill of the provider was not read.
- The trial's estimate for the input assumed 2.5 to 4 characters for a token: 0.95 to 1.5 million tokens.

## The table of the run

`table.py` printed this from the log. "holds" is the number of facts with the verdict yes. The last column is what the plan's rule alone would do: drop a question when any fact has no yes. The owner chose another rule: see below.

```text
run: success | facts asked for: 232 | samples in the log: 232
question   holds  facts  no verdict  result
qst_0011      1      1           0  keep
qst_0012      4      4           0  keep
qst_0021      1      1           0  keep
qst_0023      5      5           0  keep
qst_0035      1      1           0  keep
qst_0045      2      2           0  keep
qst_0059      1      1           0  keep
qst_0110      2      2           0  keep
qst_0128      3      3           0  keep
qst_0135      6      6           0  keep
qst_0136      3      3           0  keep
qst_0151      4      4           0  keep
qst_0197      6      6           0  keep
qst_0228      5      5           0  keep
qst_0236      6      6           0  keep
qst_0259      4      4           0  keep
qst_0270      5      5           0  keep
qst_0271      8     10           0  drop
qst_0272      1      1           0  keep
qst_0282      4      4           0  keep
qst_0289      5      5           0  keep
qst_0293      4      4           0  keep
qst_0318      2      2           0  keep
qst_0327      2      2           0  keep
qst_0331      2      2           0  keep
qst_0338      3      3           0  keep
qst_0341     10     10           0  keep
qst_0353      7      7           0  keep
qst_0358     19     20           0  drop
qst_0361     11     11           0  keep
qst_0384      8     12           0  drop
qst_0388      9     10           0  drop
qst_0392     11     12           0  drop
qst_0400      8      9           0  drop
qst_0413      2      8           0  drop
qst_0421      6      6           0  keep
qst_0433     11     12           0  drop
qst_0437      2      2           0  keep
qst_0439      4      5           0  drop
qst_0449      4      4           0  keep
qst_0454      1      1           0  keep
qst_0457      4      4           0  keep
qst_0458      2      2           0  keep
qst_0462      5      5           0  keep
keep: 35 | drop: 9
```

## The 18 facts with the verdict no, and the second read

**How.** One subagent, `researcher` on Sonnet, read every document of the nine questions in full: 24 files. It was told that the grader had said no. So this read was not blind. The exact version of its model was not read. For each fact it gave one of three letters:

- **A**: the documents do not hold the fact, or hold only a part of it. The no stands.
- **B**: the documents hold the fact. The no was wrong.
- **C**: the fact is a rule for an answer, such as "The answer must not say ...". A document is not an answer, so the question makes little sense for it.

The prompt of the dataset tells the grader that such a rule is valid when "the answer mentions the statement with caveats or qualifications". With a document in the place of the answer, a document that never names the wrong thing gives the grader nothing to say yes to.

| Fact | Kind | Second reader | Letter | What differs | Passage (file) |
|---|---|---|---|---|---|
| `qst_0271` 02 | states | held in part, on the line | B, weak | The document gives the missing group membership as the cause of a failure. No step says to add the contractors. | "cannot access lab doors with visitor badge due to missing group membership" (INT-42901) |
| `qst_0271` 10 | states | held in part | A | The upload of export documents is there. The upload of a shipment confirmation is not: the text says to confirm the pickup and to mark the items as shipped. | "upload scanned export docs to Confluence page" (INT-42901) |
| `qst_0358` 05 | states | held in part, on the line | A | The numbers match, as a target for 99.5% of the hours, and not as a rule for one hour. | "99.5% of hours have `0.995 <= completeness_ratio <= 1.005`." (unit-economics-pipeline-slo) |
| `qst_0384` 02 | states | held in part | A | The runbook says to lower one setting or the other. The fact says both. | "Lower `kv.compaction.budget_ms_per_step` by 25–50% OR" (runtime-kv-cache-compaction-runbook) |
| `qst_0384` 03 | states | held by a sum, on the line | B, weak | 2 ms less 25 to 50 percent is 1 to 1.5 ms. The range is not written, and the setting is a whole number. | "`kv.compaction.budget_ms_per_step = 2`" (runtime-1-22-kv-cache-compaction) |
| `qst_0384` 04 | states | held by a sum | B | 256 MiB less 25 to 50 percent is 128 to 192 MiB. The range is not written. | "`kv.compaction.budget_bytes_per_step = 268435456` (256 MiB)" (runtime-1-22-kv-cache-compaction) |
| `qst_0384` 11 | rule | the two documents differ | A, and C can be argued | The release notes name `kv.kill_switch`. The steps of the runbook use `kv.compaction.enabled=false`. The expected answer takes one side. | "`kv.compaction.enabled=false`" (runtime-kv-cache-compaction-runbook) |
| `qst_0388` 10 | rule | not to be checked | C | The document does not name the other incident. | none |
| `qst_0392` 08 | rule | not to be checked | C | The document does not name the other case. | none |
| `qst_0400` 06 | rule | not to be checked | C | The two documents hold none of the fields that the rule names. | none |
| `qst_0413` 02 | rule that asks for content | the newer file says the opposite | A | The newer file records an approval of the infra manager. | "Infra manager approval: use 5 business day grace window (not 72h)" (INT-7832, the newer file) |
| `qst_0413` 03 | rule that asks for content | the newer file says the opposite | A | In the newer file 5 business days stand in the place of 72 hours. | "after a 5 business day grace window (updated from 72h" (INT-7832, the newer file) |
| `qst_0413` 04 | rule | the newer file says the opposite | A | The newer file records an approval. It approves the grace window, with a condition before the termination. | "Nina Hwang (2026-03-06): Infra manager approval" (INT-7832, the newer file) |
| `qst_0413` 06 | rule, "may" | not to be checked | C | The older file has 48 hours. The newer file has 5 business days. | "Notify owners via tag-owner email (attempt 48h)." (INT-7832, the older file) |
| `qst_0413` 07 | rule | the newer file says the opposite | A | The newer file changes the estimate to about 0.9k dollars. | "Monthly spend was closer to ~$0.9k" (INT-7832, the newer file) |
| `qst_0413` 08 | rule | the newer file says the opposite | A | The newer file names more volumes. | "Initial snapshot step completed for volumes vol-0a1b2c3d and vol-0d9e8f7a" (INT-7832, the newer file) |
| `qst_0433` 02 | states | held in part | A | Access is there. No step says to confirm the tier and the cadence before a rotation. | "Confirm rotation type: planned vs emergency." (production-secret-rotation-runbook) |
| `qst_0439` 01 | states | held | B | The count of 4 is right. Four of the five writeups turn the fallback on. The fifth turned it off. | "Temporarily disabled auto-fallback for enterprise routes" (2025-04-19 writeup) |

In all: 10 A, 4 B, 4 C. The second reader marked four letters as on the line: `qst_0271` 02, `qst_0358` 05, `qst_0384` 03 and `qst_0384` 11.

**What the main agent checked itself, by a search in the files.** The letters are the second reader's. The main agent read no document in full. It searched for the passages that decide these facts, and found each:

- `qst_0271` 10: the passage on the upload is there one time; the words "shipment confirmation" are not in the file; "confirm pickup and mark items as shipped" is there.
- `qst_0358` 05: the two lines of the targets, and the line of the alert at 0.990 and 1.010 for 2 hours in a row. Only one of the four files names `completeness_ratio`.
- `qst_0384` 02 and 11: the two lines with "OR"; `kv.kill_switch` in the release notes; `kv.compaction.enabled=false` under the kill-switch steps of the runbook.
- `qst_0388` 10, `qst_0392` 08 and `qst_0400` 06: what each rule forbids is not in the files.
  - The file of `qst_0388` names the customer of the rule and `keepalive`. It has none of the other marks of the incident that the rule names: not `SETTINGS`, not `HTTP/2`, no crash for lack of memory, and not the date of 13 March.
  - The file of `qst_0392` is about another customer, and about a rewrite of the cookie domain. It does not name the customer of the rule, and it does not name legacy cookies.
  - None of the seven fields that the rule of `qst_0400` names is in its two files. One file has `tokens_input`, which is a field of the other record.
- `qst_0413`: the four passages of the newer file above. The older file names 72h and 48h. It asks for an approval of the infra manager and records none. It records that cost-ops approves the termination after the grace window.
- `qst_0433` 02: the passage above; the tiers and the cadence are in the standard, not as a step before a rotation.
- `qst_0439` 01: the passage above, in the writeup of 2025-04-19.

## `qst_0413`: one id, two files

- The question names one document id, two times. Two files of the set `with-jira` carry that id. `scripts/check_questions.py` has printed this since pull request #42.
- By the second reader, the two files are two versions of one ticket: the same number, the same overview and the same people. The newer one adds how the ticket ended and changes several values. This is inferred from the text. The dataset does not say it.
- The question and its expected answer fit the older file: a grace window of 72 hours, no approval of the infra manager on record, about 1.2k dollars a month, one volume. Against the older file alone, all six facts hold, by the second reader.
- The newer file says 5 business days, records an approval, says about 0.9k dollars, and names more volumes.
- Both files are in the project's set. A tool that reads a document by its id finds both. So the expected answer cannot be trusted for this set, and the question leaves the file.
- For task 6, which builds the tool `read_document`: it needs a rule for an id that two files carry. The record of step 3 says the same.

## The rule, and what the owner decided

The plan of step 4 said: a question with a fact that its documents do not hold is dropped, and a new one is drawn in its place. By the grader alone that drops 9 questions. The main agent gave the owner three ways on 2026-12-24:

| Way | Result | Cost |
|---|---|---|
| A. As the plan says, by the grader alone | 41 questions. All four of the category `constrained` leave. | Three of the four leave for a rule that cannot be checked in this way. A question drawn in their place would have such rules too. |
| B. A question leaves only when the grader and the second reader both doubt a fact that states something. No new draw. | 45 questions | It rests on the second reader. Two of its doubts are on the line. |
| C. As B, with 5 new draws | Up to 50 questions | Some tens of requests more, and the key once more. |

**The owner chose B on 2026-12-24.**

| Question | Category | What decides | Result |
|---|---|---|---|
| `qst_0271` | `semantic` | Fact 10: both doubt it. | leaves |
| `qst_0358` | `project_related` | Fact 05: both doubt it. The second reader calls it on the line. | leaves |
| `qst_0384` | `constrained` | Fact 02: both doubt it. | leaves |
| `qst_0413` | `conflicting_info` | Two files carry its one id, and the newer one says the opposite of the expected answer. | leaves |
| `qst_0433` | `completeness` | Fact 02: both doubt it. | leaves |
| `qst_0388` | `constrained` | Its one no is a rule that cannot be checked. | stays |
| `qst_0392` | `constrained` | Its one no is a rule that cannot be checked. | stays |
| `qst_0400` | `constrained` | Its one no is a rule that cannot be checked. | stays |
| `qst_0439` | `completeness` | Its one no was wrong: the count is right. | stays |

- **`qst_0413` leaves on a ground of its own.** The rule asks for a doubted fact that states something. All six doubted facts of `qst_0413` are written as rules for an answer, so by the rule alone it would stay. It leaves because two files carry its one document id and say opposite things, and its expected answer fits only the older one. The owner was shown this ground with the choice, and named the five. The sentence of the rule that the owner was given did not set this question apart.
- **Where the rule comes from.** The section "What the rule follows, and where it is the project's own", below, compares it with outside work.
- **Doubts on the line count as doubts.** A question that leaves costs little: the file stays inside 30 to 50. A wrong expected answer that stays would bend a score later.
- **No new draw.** This departs from the plan, and the owner agreed. The plan drew a new question so that no category falls below three. After the five leave, each category has three or more, but for `conflicting_info`, which has one. It had two, and the files serve no third.
- **The file.** `write_result.py`, printed below, is a script for this one change, which the main agent wrote in the scratch folder. It took the five lines out and changed `null` into `"2026-12-24"` in the 39 other lines that name documents. A comparison with the version before showed: 39 lines differ in that text only, the 6 lines that name no document are as they were, and the order is kept.

What `scripts/check_questions.py` printed after this change:

```text
Questions: 45 (first 26, with-jira 19)
Category basic: 12 (first 6, with-jira 6)
Category semantic: 9 (first 5, with-jira 4)
Category intra_document_reasoning: 4 (first 2, with-jira 2)
Category project_related: 3 (first 1, with-jira 2)
Category constrained: 3 (first 1, with-jira 2)
Category conflicting_info: 1 (first 1, with-jira 0)
Category completeness: 3 (first 2, with-jira 1)
Category miscellaneous: 4 (first 2, with-jira 2)
Category high_level: 3 (first 3, with-jira 0)
Category info_not_found: 3 (first 3, with-jira 0)
Documents: 31 questions need one, 8 need more, 6 name none
Expected answers: 39 checked of 39 that can be checked; 6 cannot be checked, because the question names no document
```

## What the rule follows, and where it is the project's own

The check for hand-made parts read this change on 2026-12-24. It marked the rule as hand-made, because the first version of this note named no outside work for it and said that none was looked for. It searched, and this section is the rework. The main agent then read three pieces of Inspect in the installed source, and had a subagent fetch the five pages that are marked "fetched" below.

| Outside work | Its rule | How it was read | Fit here |
|---|---|---|---|
| The dataset's own vote on the documents of a question: `evaluate_documents_with_consensus` at `v1.0.0`, and section 5.3 of its paper | Up to three replies of a model judge. It stops as soon as one reply calls the whole gold set valid. Otherwise a majority decides for each document, and a tie keeps a gold document. | The code: section 5.1 of `tests_of_a_judge_model.md`. The paper: fetched, and section 5.3 came as a summary. | The closest. It votes on documents and not on facts. One reply that accepts keeps what the dataset says, and so does a split, as here. |
| Inspect, the scorer `cascade` | Scorers run in order. The first that accepts settles the sample. A later one runs only on what the earlier ones did not accept. | Read in the installed source, 0.3.298. Not run. | It matches the flow that was used: the second reader read only what the grader refused, and a fact counts as not held only when both refuse it. `cascade` trusts every yes of the first scorer, and leaves it to its user to see that this holds. The blind sample shows that it does not fully hold here: 2 of 20 facts with a yes are held only in part. |
| Inspect, the reducer `majority` | A value wins only when more than half of a panel carries it. With no majority the sample has no score. | Read in the installed source. Not run. | With two readers a no wins only when both say no. A split is left open there, so "a split keeps the question" must be said. It describes only the facts that two readers read. The 214 facts with a yes were settled by the grader alone, as in `cascade`; 20 of them were read again afterwards, in the sample. |
| CLEV, arXiv 2503.08542 | Two model judges. A third is asked only when the two differ. | Fetched: the abstract and the start of the paper. | Fits as a method. Its judges were compared with people, which this project does not do. No code was found. It would ask a third reader for the facts with a split: see below. |
| SWE-bench Verified | Three people label each sample. A flag of any one of them removes it. Its makers call this "likely to be overzealous". | Fetched, in full. | It needs people. Way A above is the nearest to it: one flag removes. The owner's rule is the opposite. |
| Platinum benchmarks, arXiv 2502.03461 | Several models answer. A person reads each item on which a model errs, and removes it or gives it a new label. | Fetched: the abstract and the start of the paper. | It needs a person who reads. The owner does not read verdicts. |
| `cleanlab`, its part for several annotators | It works out a consensus label from many annotators. | Not read by the main agent: as the check for hand-made parts gave it. Unverified. | Too heavy for 18 verdicts of two readers. |

**What the rule follows.** A fact counts as not held only when the grader and the second reader both refuse it. That matches the flow of `cascade`, and it is what `majority` gives for a panel of two, for the facts that two readers read. A split keeps the question, as a tie keeps a gold document in the dataset's own vote. The rule was set first. The match with these pieces was found afterwards, by the check for hand-made parts.

**What stays the project's own**, with the reason for each:

- **Two readers, and no third on a split.** The dataset asks up to three times, and CLEV asks a third judge when two differ. Here a split keeps the question. Among the questions that stay, two facts that state something have a split. For `qst_0439` 01 the grader refused and the second reader accepts. For `qst_0341` 09 the grader accepted and the blind reader doubts. A third reader for these two would cost no request on the owner's key. It was not asked: the owner decides.
- **The second reader of the 18 knew the verdict.** The sample of the next section was read blind.
- **Facts that are rules for an answer are left aside.** No published method was found for such facts with a document in the place of an answer.
- **`qst_0413` leaves on a ground of its own**, as said above.
- **The readers are models.** Two of the methods above rest on people.

**A correction.** The first version of this note said that a second judge over the same verdicts "is what one paper on this dataset did". That paper, arXiv 2607.26497, scored its answers a second time with another judge to measure agreement: 96.2% of the verdicts. By the page that was fetched, it settled no difference with it and removed nothing. So it is a source for a second judge as a check, and not for a rule by which a question leaves.

**Why the second reads were made by subagents and not by a tool.** Section 3 of `tests_of_a_judge_model.md` compared ten ready-made ways to test a judge. Its main point 5 says: "I found no mature ready-made tool that tests a judge of the kind we have, with no person." It recommends no new tool: the checks stay inside Inspect, where controls run as samples with a known grade. The sample of the next section has controls too. Their grade is an expected one and not a known one: it comes from the grader and the first second reader, which are both models. The reads themselves were made outside Inspect, by subagents of the session, because such a read costs no request on the owner's key. The check for hand-made parts named pieces of Inspect that a later run can use, and task 5 weighs them:

- A second grader over a kept log, with `inspect score --action append`. It costs requests on the key.
- `precomputed_scores`, which attaches verdicts made outside Inspect to a log by the id of a sample. It could have held the letters of the second readers.
- The metric `krippendorff_alpha`, for the agreement of judges.
- `cascade` and `majority`, above.

The main agent read `cascade`, `majority` and `precomputed_scores` in the source, saw that the metric and the option are there, and ran none of them.

The check for hand-made parts also looked at three tools outside Inspect for a second read, and took none as a fit as it is. MiniCheck scores one claim against one document with a model that runs on this computer; its models have terms that the owner would have to accept. The measures of `ragas` and `deepeval` ask a model too, so they add a judge and do not check one. The main agent read none of the three. Unverified.

## A blind sample of the facts with the verdict yes

**Why.** The second read above looks at the facts that the grader refused. It cannot show a fact that the grader let pass and should not have.

**How.** `draw_sample_of_yes.py`, printed below, drew with the seed 20261224: ten of the questions that have two or more facts with the verdict yes, and two such facts from each. So it is not a plain draw from the 214 facts: a question with one such fact could not be drawn, and each drawn question gives two. Four facts with the verdict no that the first second read had marked A were mixed in as controls: `qst_0271` 10, `qst_0358` 05, `qst_0384` 02 and `qst_0433` 02. The order was shuffled. A second subagent, `researcher` on Sonnet, got the 24 facts and the 25 files. It was not told what the grader had said. It read every file in full.

| Fact | Grader | Blind reader | What differs |
|---|---|---|---|
| `qst_0023` 02 | yes | held | |
| `qst_0023` 04 | yes | held | |
| `qst_0151` 01 | yes | held | |
| `qst_0151` 02 | yes | held | |
| `qst_0318` 01 | yes | held | |
| `qst_0318` 02 | yes | held | |
| `qst_0338` 01 | yes | held | |
| `qst_0338` 02 | yes | held | |
| `qst_0341` 08 | yes | held, on the line | No one passage states this step. It follows from the targets and from what the ticket watched. |
| `qst_0341` 09 | yes | held in part | The documents count 5xx as failures, and the ticket reports no rise of 5xx. No passage states a check of 5xx against the burn thresholds. |
| `qst_0358` 02 | yes | held | |
| `qst_0358` 06 | yes | held in part, on the line | The alert and the page are stated. The range also covers values above 1.010, and no passage calls those an undercount. |
| `qst_0384` 01 | yes | held | |
| `qst_0384` 05 | yes | held, on the line | The steps of the runbook use another setting. |
| `qst_0392` 03 | yes | held | |
| `qst_0392` 12 | yes | a rule | The document does not hold what the rule forbids. |
| `qst_0433` 03 | yes | held | It joins two documents. |
| `qst_0433` 05 | yes | held | |
| `qst_0439` 03 | yes | held | |
| `qst_0439` 04 | yes | held | |
| `qst_0271` 10 | no, control | held in part | As in the first second read. |
| `qst_0358` 05 | no, control | held in part | As in the first second read. |
| `qst_0384` 02 | no, control | held in part | As in the first second read. |
| `qst_0433` 02 | no, control | held in part | As in the first second read. |

**What it shows.**

- All four controls came back as held in part. So the two second reads agree on them, and the blind reader does find a difference when one is there.
- Of the 20 facts with the verdict yes: 17 held, of which 2 on the line; 2 held in part, of which 1 on the line; 1 a rule. None was found that the documents do not hold.
- So the grader let small differences pass in about one fact of ten here. With 20 facts, drawn in this way, the share is rough.
- 6 of the 20 facts are of questions that left the file. Of the 14 facts of questions that stay: 12 held, 1 held in part, 1 a rule.
- `qst_0341` stays, by the owner's rule: only the blind reader doubts its fact 09, and the grader does not. The main agent found the two passages that the blind reader names for it.

## What this says about `claude-haiku-5-5` as the grader

- **Before the run.** The owner asked whether this model can do the job. The provider's page on the choice of a model describes one way, which it says can be the best for many applications: start with `claude-haiku-5-5`, test, and move up only for a gap in what the model can do. Its page on tests says of grading by a model: "Test to ensure reliability first, then scale", and it advises a grader with thinking on. The two second reads are such a test, at a small size. The authors of the dataset used a larger model as their judge, and nobody has measured their judge against people: section 6 of `tests_of_a_judge_model.md`.
- **Where it said no.** 10 of 18 stand. 4 are rules, where the fault is in the method and not in the grader. 4 were wrong: two on the line, one that needs a sum, and one that needs a count.
- **Where it said yes.** In a sample of 20, none was plainly wrong and 2 were held only in part.
- **So:** it finds a plain fault of an expected answer, and it does not find every small difference. Its wrong verdicts on the side of no were all too strict.
- This is one run. The same request can get another verdict in a second run. That was not measured.

## What was not done or not verified

- No person read a verdict. Both second readers are models, and the exact version of their model was not read.
- The first second read was not blind.
- 194 of the 214 facts with the verdict yes were read by the grader only.
- No second grader ran over all 232 facts in the same harness. For `claude-sonnet-5-6` at 2 and 10 dollars for a million tokens: the input would be about 2.89 dollars if it counts the tokens as this model does, which is not known. The output is not known: at this run's 33,336 tokens it would be 0.33 dollars, and `max_tokens` 8,000 allows 18.56 dollars at most. The main agent advised the owner not to run it now, and to compare the judges in task 5.
- No question was drawn in the place of the five.
- No third reader read the two facts on which the grader and a second reader differ in questions that stay: `qst_0439` 01 and `qst_0341` 09.
- The six questions that named no document were not checked: this way of checking needs documents. The owner decided on them later on 2026-12-24. The three with no answer in the documents stay, and the three broad ones left. Since then the file holds 42 questions. `docs/tasks.md` has the record, under task 3.
- The real run kept no record of its requests and its connections.
- The stop after five errors was seen in the rehearsal only.
- The bill of the provider was not read.
- The main agent searched for the passages that it lists above. It did not check the other passages of the two second readers.
- The facts that say what an answer must not say: the trial counted 31 among the 232 by a rough pattern. By the same pattern the grader said yes to 21 and no to 10, of which 6 are of `qst_0413`. What a yes to such a rule means, with a document in the place of the answer, is not clear.

## Sources

- The provider's pages, read on 2026-12-24: "Choosing the right model", <https://platform.claude.com/docs/en/about-claude/models/choosing-a-model>; "Define success criteria and build evaluations", <https://platform.claude.com/docs/en/test-and-evaluate/develop-tests>; "Claude Haiku 5.5", <https://platform.claude.com/docs/en/models/haiku-5-5/overview>; "Migrating to API version 2026-10-21", <https://platform.claude.com/docs/en/api/migration-2026-10-21>, of which a search result was read for the header of the key; "Rate limits", <https://platform.claude.com/docs/en/api/rate-limits>, of which a search result was read.
- The dataset: <https://github.com/onyx-dot-app/EnterpriseRAG-Bench> at the tag `v1.0.0`, MIT. `docs/sources.md` has the rows.
- For the comparison of the rule, fetched on 2026-12-24 by a subagent that sums up a page; a long page was cut at about 40,000 characters: CLEV, <https://arxiv.org/abs/2503.08542>; SWE-bench Verified, <https://openai.com/index/introducing-swe-bench-verified/>; platinum benchmarks, <https://arxiv.org/abs/2502.03461>; the paper of the dataset, <https://arxiv.org/abs/2605.05253>; "BM25 Wins at Scale", <https://arxiv.org/abs/2607.26497>. `cleanlab`, <https://pypi.org/project/cleanlab/>, was not read by the main agent.
- Inspect's page on several scorers, which the check for hand-made parts read: <https://inspect.aisi.org.uk/multiple-scorers.html>. The main agent read the files `scorer/_cascade.py`, `scorer/_reducer/reducer.py` and `scorer/_precomputed.py` of the installed package.
- Inspect 0.3.298 and `anthropic` 2.25.0: `docs/sources.md` and the trial note.
- The log of the run is in the scratch folder of the session, 2,976,980 bytes. It holds the text of the documents and stays out of the repository. That folder can be cleared.

## The scripts

`check_answers.py`, `table.py`, `server.py` and `run.sh` are printed in `inspect_answer_check_trial.md`. `<TRIAL>` is the folder of the trial.

### `start_answer_check.sh`

The start of the run.

```bash
#!/usr/bin/env bash
# The start of the check of the expected answers: the command of point 10 of the trial, as one file.
#   start_answer_check.sh <address of the provider> <name of the model> <name of the run> <root of the repository>
# The key is typed at a hidden prompt. It is in no argument, no file and no history of the shell: it is
# only in the environment of the one process that this file becomes.
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
address="$1"; model="$2"; name="$3"; root="$4"
if [ -e "$trial/output/logs_$name" ]; then echo "the folder of the log is there already: logs_$name"; exit 2; fi
# Inspect reads a file ".env" in the folder where it starts or above it. The folder of the trial has none.
cd "$trial"
# --fail-on-error 5: a fault that every request meets stops the run after a few requests, and the
# log stays, so that "inspect eval-retry" can go on from it.
exec /usr/bin/env -i PATH=/usr/bin:/bin HOME="$trial/home" TMPDIR="$trial/tmp" POC_MODEL_PROVIDER_ADDRESS="$address" \
  /bin/bash -c 'read -rsp "Key: " POC_MODEL_API_KEY && echo && export POC_MODEL_API_KEY && exec "$@"' start \
  "$trial/venv/bin/inspect" eval "$trial/scripts/check_answers.py" \
  -T questions="$root/test_documents/chosen_questions.jsonl" -T sets="$root/test_documents/sets" \
  -T prompt="$trial/downloads/answer_evaluation/answer_evaluation.py" -T thinking=default -T grader="anthropic/$model" \
  --model none --log-dir "$trial/output/logs_$name" --fail-on-error 5 --max-connections 8 --ctl-server false --display plain
```

### `rehearse_start.py`

The rehearsal of the start against `aimock`.

```python
"""The rehearsal of start_answer_check.sh against aimock, with a made-up key typed at a made-up terminal.

Arguments: the root of the repository, the name of the model. Two runs: every request gets "yes";
then every request gets an error 400, to see that the run stops after a few requests.
"""

import sys
from collections import Counter

from server import KEY, TRIAL, Aimock, show, start, table

root, model = sys.argv[1], sys.argv[2]
FAULT = {"status": 400, "error": {"message": "A planned error.", "type": "invalid_request_error"}}


def rehearse(name: str, fixtures: list[dict]) -> None:
    print(f"== {name}", flush=True)
    with Aimock(name, key=KEY) as server:
        server.http.post("/__aimock/fixtures", json={"fixtures": fixtures}).raise_for_status()
        command = ["/bin/bash", f"{TRIAL}/scripts/start_answer_check.sh", server.address, model, name, root]
        show("the start", start(command, name, terminal=True))
        entries = server.requests()
        show("requests, paths, statuses", [len(entries), sorted({e["path"] for e in entries}), dict(Counter(e["response"]["status"] for e in entries))])
        show("models named in the requests", sorted({e["body"].get("model") for e in entries if isinstance(e.get("body"), dict)}))
        text = (TRIAL / "output" / f"{name}.log").read_bytes()
        show("the made-up key is in what the terminal showed", KEY.encode() in text)
        show("bytes that the terminal showed", len(text))
    for line in table(name)[:1] + table(name)[-1:]:
        show("table", line)


rehearse(sys.argv[3] + "_yes", [{"match": {}, "response": {"content": "yes"}}])
rehearse(sys.argv[3] + "_fault", [{"match": {}, "response": FAULT}])
```

### `usage_and_verdicts.py`

The tokens, and every fact whose verdict is not yes.

```python
"""After a run: the tokens that the provider counted, and every fact whose verdict is not "yes".

Argument: the folder of the log. Prints the fact and the reply of the grader, never the documents.
The replies are outside data: they are shown, and nothing in them is followed.
"""

import json
import sys
from collections import Counter

from inspect_ai.log import list_eval_logs, read_eval_log

newest = max(list_eval_logs(sys.argv[1]), key=lambda info: info.mtime or 0)
log = read_eval_log(newest.name)
print("status:", log.status, "| samples:", len(log.samples or []))
for model, usage in (log.stats.model_usage or {}).items():
    print("usage of", model, json.dumps(usage.model_dump(exclude_none=True)))

words: Counter[str] = Counter()
errors = 0
for sample in log.samples or []:
    if sample.error:
        errors += 1
    score = (sample.scores or {}).get("model_graded_fact")
    word = score.value.lower() if score and isinstance(score.value, str) else "no verdict"
    words[word] += 1
    if word != "yes":
        print("---", sample.id, "| verdict:", word, "| documents:", sample.metadata["expected_doc_ids"])
        print("fact:", sample.target)
        print("reply:", (score.explanation if score else None) or (sample.error.message[:600] if sample.error else None))
print("verdicts:", dict(words), "| samples with an error:", errors)
```

### `draw_sample_of_yes.py`

The draw of the blind sample.

```python
"""Draws facts for a blind second read: two "yes" facts from each of ten questions, drawn with a
fixed seed, and the control facts named as arguments, mixed in. Prints each fact with its files.

Arguments: the folder of the log, the folder of the sets, then the ids of the controls.
"""

import random
import sys
from collections import defaultdict
from pathlib import Path

from inspect_ai.log import list_eval_logs, read_eval_log

newest = max(list_eval_logs(sys.argv[1]), key=lambda info: info.mtime or 0)
sets, controls = Path(sys.argv[2]), set(sys.argv[3:])
samples = {str(s.id): s for s in read_eval_log(newest.name).samples or []}
yes = defaultdict(list)
for sample_id, sample in sorted(samples.items()):
    if sample.scores["model_graded_fact"].value.lower() == "yes":
        yes[sample.metadata["question_id"]].append(sample_id)
draw = random.Random(20261224)
questions = draw.sample(sorted(q for q, ids in yes.items() if len(ids) >= 2), 10)
chosen = [i for q in questions for i in draw.sample(yes[q], 2)] + sorted(controls)
draw.shuffle(chosen)
files_of: dict[str, list[str]] = {}
for number, sample_id in enumerate(chosen, start=1):
    sample = samples[sample_id]
    question = sample.metadata["question_id"]
    folder = sets / sample.metadata["set"]
    files_of[question] = [str(f) for d in dict.fromkeys(sample.metadata["expected_doc_ids"]) for f in sorted(folder.rglob(f"{d}__*.txt"))]
    print(f"{number}. [{sample_id}] {sample.target}")
print()
for question, files in sorted(files_of.items()):
    print(question)
    for file in files:
        print("   ", file)
print("questions drawn:", sorted(questions), "| facts:", len(chosen), "| characters of the files:", sum(Path(f).stat().st_size for fs in files_of.values() for f in fs))
```

### `count_rules.py`

The verdicts of the facts that say what an answer must not say.

```python
"""Counts the verdicts of the facts that say what an answer must not say, by the rough pattern of the trial."""
import re
import sys
from collections import Counter

from inspect_ai.log import list_eval_logs, read_eval_log

PATTERN = re.compile(sys.argv[2], re.IGNORECASE)
newest = max(list_eval_logs(sys.argv[1]), key=lambda info: info.mtime or 0)
found = Counter()
for sample in read_eval_log(newest.name).samples or []:
    if PATTERN.match(str(sample.target)):
        word = sample.scores["model_graded_fact"].value.lower()
        found[word] += 1
        if word != "yes":
            print(sample.id)
print(dict(found))
```

### `write_result.py`

The change of the file of the questions.

```python
"""Writes the result of the check of the expected answers into the file of the questions.

Arguments: the file, the date of the check, then the ids of the questions that leave the file.
Only the text `"answer_checked_on": null` of a line changes, and only in a line that names
documents. No line is written again with json.dumps: three lines hold characters outside ASCII.
"""
import json
import sys
from pathlib import Path

file, date, dropped = Path(sys.argv[1]), sys.argv[2], set(sys.argv[3:])
old, new = '"answer_checked_on": null', f'"answer_checked_on": "{date}"'
kept, seen, dated = [], set(), 0
for line in file.read_text(encoding="utf-8").splitlines(keepends=True):
    record = json.loads(line)
    seen.add(record["question_id"])
    if record["question_id"] in dropped:
        continue
    if record["expected_doc_ids"]:
        assert line.count(old) == 1, record["question_id"]
        line = line.replace(old, new)
        dated += 1
    kept.append(line)
assert dropped <= seen, sorted(dropped - seen)
file.write_text("".join(kept), encoding="utf-8")
print("lines kept:", len(kept), "| lines with the date:", dated, "| lines that left:", len(dropped))
```
