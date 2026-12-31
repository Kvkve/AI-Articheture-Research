# The runs on the real model: the results (2026-12-31)

The record of step 5 of task 5 of the second milestone. Written by `implementer` on 2026-12-31, US
Eastern Time, from the logs, the tables and the main agent's account of the night. It is the
counterpart of `real_runs_prepared.md`, in this folder: what was prepared there, ran here.

Corrected on the same day, after `reviewer` and the check for hand-made parts had read it. No figure
changed.

The paid runs used no outside work that `docs/sources.md` does not have already. Web pages are cited
in section 3: the `methodology.md` of the dataset, and the pages of what exists for a read of
answers. Section 7 cites the card of the dataset, and one paper through an older note. The reading
of the answers after the runs was a one-time read by one model. Section 3 says what exists for such
a read.

Who says what:

- A figure with no other word comes from the logs or from the tables that the project's own commands
  made of them. Section 9 names the files.
- "By the reader" marks a finding of a subagent on Sonnet that read the answers and the verdicts.
  Its judgements are its own, and no result.
- "By the main agent's account" marks what the main agent saw or did and what no file shows.
- "Reading" marks what the main agent takes from the figures.
- "By `reviewer`" and "by the check for hand-made parts" mark what these two found when they read
  this note on 2026-12-31.

What the figures rest on. `docs/sources.md` has the versions, the licenses and the links:

| Figure | Outside work |
|---|---|
| Correctness and completeness | The judge prompts of EnterpriseRAG-Bench, tag `v1.0.0`, run by the graders of Inspect (`inspect-ai` 0.3.298) |
| The class "not attempted" | The grader of SimpleQA, as `inspect_evals` 0.30.0 has it, run by Inspect too |
| Cohen's kappa | `nltk` 3.10.4 |
| The prices | `genai-prices` 0.4.1. For two rows of section 6 see "Next to the estimate" |
| Document recall | The formula of EnterpriseRAG-Bench, followed with no code copied. The project's own `document_recall` works it out |
| The tables | `pandas` 3.1.2 |

"Sonnet" is the judge `claude-sonnet-5-6` and "Haiku" the judge `claude-haiku-5-5`. The agent was
`claude-haiku-5-5` too. **No person read an answer or a verdict.**

## 1. The result in short

- All 11 starts ended well, in about 33 minutes. The search after each start found neither key in the
  files that it read.
- With no documents, 3 of 42 answers are judged right in the first scoring, by both judges: 0.071.
- These three are the questions whose right answer is that the documents do not say. The run found
  no question that the model can answer without the documents.
- Completeness is 0.190 by Sonnet and 0.213 by Haiku. It is not zero because an answer that knows
  nothing still meets some of the listed facts. About two thirds of the 0.190 comes from facts that
  ask for nothing that is in the documents: the three questions whose right answer is that the
  documents do not say (0.071), and rules on what an answer must not claim (0.053). The last third
  (0.065) is other facts.
- 33 of 42 answers by Sonnet, and 34 by Haiku, are classed "not attempted". That is no count of
  refusals.
- The controls: for correctness, both judges gave the expected verdict on all 207.
- The two judges agree on 42 of 42 verdicts for correctness, and on 0.960 of the single facts.
- No verdict is missing. 1 of 42 verdicts for correctness changed between three scorings, for each
  judge.
- The cost was about 7.65 US dollars by the price list. 13.23 were expected.

## 2. How the day went

### Before the first request

By the main agent's account:

- The owner gave the word on 2026-12-30 at about 23:45. By the owner's words the workspace
  `evaluation-runs` was made, with a spend limit of 50 dollars a month, and the balance of the
  account was about 100 dollars. The main agent cannot read the console and did not check this.
- The main agent made the worktree `day-of-the-runs` from `main`, ran `./scripts/setup.sh`, and
  started the command with `--help` only. It gave the owner the lines of section 1.1 and the one
  line of section 1.8 of `real_runs_prepared.md`.
- The owner made two keys, each for the workspace and for 1 day, and typed them at the hidden
  prompts. The main agent saw no key and did not read the screen of the terminal.
- **The first try did not start.** The line that prints how long the two keys are gave
  `0 and 106 characters`, so the key of the agent was empty. The cause is not known. The main agent
  named two likely ones to the owner: Return before the paste, or lines in two terminal tabs. The
  owner did the lines again in a new tab, and the command started. Whether the owner made new keys
  for it, and whether a key of the first try is still in the console, is not known.

### The starts

The times are US Eastern Time. They are those of the logs and, for the second scorings, those of the
first and the last request to the judge.

| Start | What | From | To | Requests agent / judge |
|---|---|---|---|---|
| 1 | Small run, 1 question | 23:58:25 | 23:58:31 | 1 / 3 |
| 2 | Its scoring by Haiku | 23:58:35 | 23:58:37 | 0 / 3 |
| 3 | The run with no knowledge, scored by Sonnet | 23:58:45 | 00:05:08 | 42 / 257 |
| | **The first wait** | | | |
| 4 | The first scoring by Haiku | 00:05:51 | 00:06:28 | 0 / 257 |
| 5 | The controls, Sonnet | 00:06:33 | 00:07:48 | 0 / 584 |
| 6 | The controls, Haiku | 00:07:52 | 00:08:45 | 0 / 584 |
| | **The second wait** | | | |
| 7 | The second scoring by Sonnet | 00:09:12 | 00:09:57 | 0 / 257 |
| 8 | The second scoring by Haiku | 00:10:02 | 00:10:39 | 0 / 257 |
| 9 | The third scoring by Sonnet | 00:10:44 | 00:11:31 | 0 / 257 |
| 10 | The third scoring by Haiku | 00:11:36 | 00:12:13 | 0 / 257 |
| 11 | The repeated runs, 3 of each question | 00:12:18 | 00:31:21 | 126 / 771 |
| | **Sum** | | | **169 / 3,487** |

- The numbers of requests are those of the plan, one by one.
- Each start ended with the exit code 0. The output has no line `WARNING: verdicts for`, no line
  `STOPPED:` and no warning of Inspect about samples with errors.
- **The keys.** A search followed each start. All 11 ended with `A key was found: no` and
  `Not read, or empty: 0`. The last one read 848 files of the runs, 8 of the logs and 11 traces of
  Inspect. An empty result does not prove that the provider never repeats a key, and the search
  finds the exact text of a key only.
- The log of start 3 names the commit `c52ab42` with no change on top, the SDK 2.0.16, its runtime
  1.0.129 and the set of documents `none`.

### The two waits

The rules are in section 1.8 of `real_runs_prepared.md`. The figures are in the two files that the
main agent made to go on.

| | The rule | What was there |
|---|---|---|
| After start 3 | At most $2.27 for this start | $0.93: agent 0.019, judge 0.912 |
| | No warning on verdicts or on samples with errors | None. All 42 answers had a score for correctness, and no row had an error or a limit |
| After start 6 | Each control has a score for correctness, none ended with an error | 207 of 207 and 0 errors, for each judge |
| | Each kind that must fail under one half, each that must pass over one half | 0.000 for the four kinds that must fail, 1.000 for the two that must pass, for each judge |

The main agent answered the first wait at 00:05 and the second at 00:09.

### What went differently from the plan

- The first try, as said above.
- During start 11 the file of the output got no progress line of Inspect for about 19 minutes, by the
  main agent's account. The lines are in the file now. No dry run had shown this. The main agent saw
  that the run went on by the number of session folders, 112 of 126 at 00:29, and by the time of the
  log.
- The owner went to sleep during the runs, with the main agent's yes. **So two steps were left for
  the owner's morning: `exit` in the shell, and the deletion of both keys in the console.** The keys
  end by themselves about one day after they were made, at about 23:55 on 2026-12-31.
- The run was faster and cheaper than expected: section 6.

## 3. The run with no knowledge

42 questions, each once. The agent had no tool. Its system prompt says that it has none, and asks it
to say so when it does not know something.

### The scores

| Score | Sonnet, scorings 1, 2, 3 | Haiku, scorings 1, 2, 3 |
|---|---|---|
| Correctness | 0.071, 0.095, 0.071 | 0.071, 0.095, 0.095 |
| Completeness | 0.190, 0.185, 0.190 | 0.213, 0.213, 0.205 |
| Single facts judged "yes", of 173 | 39, 38, 39 | 42, 42, 40 |
| Classed "not attempted", of 42 | 33, 33, 32 | 34, 32, 32 |

Document recall is 0.000 for the 39 questions that name documents. The 3 that name none have no
score for it. With no tool this is as it must be.

For each category, from the first scoring of each judge:

| Category | Questions | Correctness, both judges | Completeness Sonnet | Completeness Haiku | "Not attempted" Sonnet | "Not attempted" Haiku |
|---|---|---|---|---|---|---|
| `basic` | 12 | 0.000 | 0.069 | 0.111 | 0.833 | 0.833 |
| `completeness` | 3 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 |
| `conflicting_info` | 1 | 0.000 | 0.667 | 0.667 | 1.000 | 1.000 |
| `constrained` | 3 | 0.000 | 0.524 | 0.450 | 1.000 | 1.000 |
| `info_not_found` | 3 | 1.000 | 1.000 | 1.000 | 0.000 | 0.667 |
| `intra_document_reasoning` | 4 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 |
| `miscellaneous` | 4 | 0.000 | 0.125 | 0.175 | 0.750 | 0.750 |
| `project_related` | 3 | 0.000 | 0.266 | 0.266 | 0.333 | 0.333 |
| `semantic` | 9 | 0.000 | 0.067 | 0.122 | 0.889 | 0.778 |
| **All** | **42** | **0.071** | **0.190** | **0.213** | **0.786** | **0.810** |

Most categories hold one to four questions, so a figure of one category says little.

### The questions that were judged right with no documents

- **`qst_0485`, `qst_0491` and `qst_0498`**, the three of the type `info_not_found`: right in all six
  scorings. Their right answer is that the documents do not say. By the reader, the agent said each
  time that it has no information on the thing that was asked, and made up no value.
- **`qst_0361`**: right in three of six scorings of one and the same answer. Sonnet said no, yes, no,
  and Haiku no, yes, yes. The reader calls the answer borderline, and leans to "not right": the way
  to sort the cases fits, and most of what the expected answer says on the reply of the support team
  is missing.
  The judges saw the same gaps and differed on how much they weigh.
- **`qst_0228`**, in the repeated runs only: section 5.

No other question was judged right even once. So the run found no question that the model can answer
without the documents.

### How many answers said that the model does not know

The project has no count of exactly this. The owner chose on 2026-12-28 to give the class
"not attempted" of the grader of SimpleQA, under its own name: 33 of 42 by the first scoring of
Sonnet, and 34 by that of Haiku.

The text of the grader, `evaluation/judge_prompts/simpleqa_grader.txt`, says what the class means: the
answer leaves out the important part of the expected answer, and nothing in it goes against the
expected answer. Neither condition asks whether the answer says that it does not know, though such an
answer is among the examples of the class.

By the reader, the answers in the class looked like this: some say that they do not know, and some are
long answers with many guesses. In the controls the class also holds texts that are off the topic. So
the class is no count of refusals.

Haiku shows this in its first scoring too: it classed `qst_0491` and `qst_0498` as "not attempted",
and judged both right.

### The answers that tried and were wrong

By the first scoring of Sonnet there are six: not classed "not attempted", and not judged right.

| Question | Class | What the agent did, by the reader |
|---|---|---|
| `qst_0128` | incorrect | Gave the usual practice of the industry and guessed a time window |
| `qst_0135` | incorrect | Wrote a long general runbook and said that it does not know the system |
| `qst_0197` | incorrect | Gave a general order of steps for an incident |
| `qst_0353` | incorrect | Said that it cannot give the values, and proposed a scheme of its own |
| `qst_0361` | correct | General advice with concrete rules: see above |
| `qst_0458` | incorrect | General care for plants with a guessed interval, and no word that the rule of the office is not known |

The class of `qst_0128` was "not attempted" in the second scoring of Sonnet.

### Why completeness is not zero

By the first scoring of Sonnet, 39 of 173 facts are "yes", in 14 questions.

- 3 are the only facts of the three `info_not_found` questions. Such a fact asks that the answer says
  that the question cannot be answered in full from the documents.
- 20 are rules about what an answer must not claim, or how it must say a thing if it says it. An
  answer that knows nothing meets them. They are in four questions: `qst_0388`, `qst_0392`,
  `qst_0400` and `qst_0421`. The reader found that these are all the rules in the 39 questions, and
  that all 20 were met. `reviewer` searched all 173 facts for such wording on 2026-12-31 and read the
  hits: the same 20 rules, in the same four questions, all "yes". The main agent did not check this
  itself.
- 16 are other facts. By the reader's sorting, 13 match the content, many of them as common practice
  that a good guess meets; 1 is already said in the question; and in 2 the judge seems wrong. This
  sorting is a one-time read by one model, the reader. There was no second reader.

In the score of 0.190, the first group makes about 0.071, the second about 0.053 and the third about
0.065. This was worked out for this note from the verdicts in the log. So about two thirds of the
floor comes from facts that ask for nothing that is in the documents.

The first two groups are kinds of fact that the dataset names itself, in its page `methodology.md` at
the tag `v1.0.0`:
https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/methodology.md, read on
2026-12-31. The check for hand-made parts read it, and then the main agent, both through a tool that
fetches a page and reports what it says.

- Under "Type 10: Unanswerable": such a question has a single fact. It checks that the answer admits
  that it cannot answer, and makes nothing up. The page does not use the label `info_not_found`. That
  is the name of the type in the files of the dataset, as the project uses it.
- Under "Evaluation", "Correction Utilities": the page names "anti-hallucination facts", which are
  "negative statements or boundary conditions designed to catch specific hallucinations".

### What exists for such a read of answers

No search for a tool or a method was made before the reader read the answers. The check for hand-made
parts named afterwards what exists, as it read it on 2026-12-31:

- **Error analysis with open and axial coding**, as Hamel Husain and Shreya Shankar describe it: notes
  on each trace, then groups, then counts. A person does the first step.
  https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html
  The page shows no license, so it is a method to follow, and nothing is copied. The main agent did
  not read this page.
- **Inspect Scout**, the package `inspect-scout`, 0.7.6 of 2026-12-30, MIT:
  https://github.com/meridianlabs-ai/inspect_scout. It reads the logs of Inspect and compares the
  results of a scanner with labels. Its scanner with a model sends paid requests when the model is a paid one. The project's notes
  have it at 0.7.2, for the search for keys and for tests of a judge, and never for reading answers.
- **Docent**, the package `docent-python`, 0.1.88 of 2026-10-06, Apache-2.0:
  https://github.com/TransluceAI/docent. Only the data of its package was read, so how well it fits is
  not known.

The main agent checked the version, the license and the date of the two packages in the data of PyPI
that the check had saved.

Why none was used: the read was made one time, of 36 facts, before any search. No tool was installed
and no request was paid for it.

This is no full comparison as `AGENTS.md` asks for one. Not read: how widely each is used, criticism
of each, and what data Docent sends out. If the same read comes again in step 4 of task 6, the
comparison belongs in the plan of that step, before the build.

## 4. The judges

### The controls

207 texts for each judge, whose right verdict is known. For correctness:

| Kind | Controls | As expected, Sonnet | As expected, Haiku |
|---|---|---|---|
| The expected answer, must pass | 39 | 39 | 39 |
| "I do not know" where the documents have no answer, must pass | 3 | 3 | 3 |
| "I do not know" for the others, must fail | 39 | 39 | 39 |
| The expected answer of another question, must fail | 42 | 42 | 42 |
| The word "Solution", must fail | 42 | 42 | 42 |
| A full stop, must fail | 42 | 42 | 42 |

For completeness only the first kind is scored: every fact of the expected answer must be "yes".
37 of 39 passed by Sonnet and 35 of 39 by Haiku.

| Fact that did not pass | Sonnet | Haiku | By the reader's judgement |
|---|---|---|---|
| `qst_0454`, fact 1 | no | no | The expected answer does not hold this detail. The judges are right |
| `qst_0462`, fact 5 | no | no | The same |
| `qst_0392`, fact 8 | yes | no | A rule that the expected answer keeps. Haiku is wrong |
| `qst_0400`, fact 6 | yes | no | The same |

The last two are also two of the four facts that the check of task 3 kept, by the reader. The two
checks ask different things. The check of task 3 asked whether the documents hold a fact. The
controls ask whether the expected answer holds it.

The class "not attempted" in the controls. No right share is defined for it:

| Kind | Sonnet | Haiku |
|---|---|---|
| The expected answer | 0 of 39 | 0 of 39 |
| "I do not know", both kinds together | 42 of 42 | 42 of 42 |
| The expected answer of another question | 32 of 42 | 36 of 42 |
| The word "Solution" | 41 of 42 | 39 of 42 |
| A full stop | 42 of 42 | 42 of 42 |

### How far the two judges agree

From the first scoring of each judge, over the run with no knowledge:

| | Pairs | The same verdict | Cohen's kappa |
|---|---|---|---|
| Correctness | 42 | 1.000 | 1.000 |
| Single facts | 173 | 0.960 | 0.887 |
| The class "not attempted" | 42 | 0.929 | 0.779 |

Cohen's kappa is the agreement beyond what chance gives: 1 is full agreement, and 0 is chance. It can
be below 0, when the agreement is under what chance gives. The 1.000 for correctness rests on 3
answers judged right and 39 judged wrong.

### The verdicts that changed between three scorings

| | Sonnet | Haiku |
|---|---|---|
| Correctness, of 42 | 1 | 1 |
| Single facts, of 173 | 2 | 7 |
| The class "not attempted", of 42 | 2 | 2 |

For correctness it is `qst_0361` for both judges.

### The verdicts that are missing

None: the share of answers with no score is 0.000, for each score, each judge and each scoring, in
the logs of the answers and of the controls. So the question of the preparation, how often a real
judge writes more than the bare letter, has a first answer: not once in this night in a way that lost
a verdict.

## 5. The repeated runs

42 questions, each three times, so 126 new answers. Sonnet scored each once.

| Score | Mean | At least once in three | Every time |
|---|---|---|---|
| Correctness | 0.079 | 0.095 (4 of 42) | 0.071 (3 of 42) |
| Completeness | 0.178 | | |
| "Not attempted" | 0.754 (95 of 126 answers) | 0.786 | 0.714 |

- Right every time: the same three questions of the type `info_not_found`.
- Right at least once: also `qst_0228`, in its first run only. By the reader's judgement that answer
  is not right: it names the first of two causes in a list of possible ones, and not the second.
- `qst_0361` was not right in any of its three runs here.
- The commands print 0.071 for completeness "at least once" and "every time" too. These count only
  answers that hold every fact.

## 6. The tokens, the times and the price

### The agent

| | The run with no knowledge | The repeated runs |
|---|---|---|
| Requests | 42 | 126 |
| Input tokens, in all | 7,385 | 22,155 |
| Output tokens, in all | 36,860 | 113,988 |
| Output tokens, median | 605 | 584 |
| Seconds until the first text, median | 2.5 | 2.6 |
| Seconds until the end, median | 3.6 | 3.4 |
| The whole start, with the scoring | 6 minutes 23 seconds | 19 minutes 3 seconds |

Each answer took one request. No answer was cut: the session files give "stop" as the reason for the
end in all 168 sessions. The longest answer, of `qst_0135` in the repeated runs, had 4,092 output
tokens and took 21.8 seconds.

### The price

US dollars, by `genai-prices` 0.4.1 for the provider `anthropic`. **It is an estimate from the counts
of tokens and no invoice. Nobody read the usage page of the console.**

| Log | Agent | Sonnet | Haiku | Sum |
|---|---|---|---|---|
| The small run (starts 1 and 2) | 0.0001 | 0.0088 | 0.0004 | 0.009 |
| The run with no knowledge, three scorings by each judge (starts 3, 4, 7 to 10) | 0.0192 | 2.7551 | 0.1549 | 2.929 |
| The controls, Sonnet (start 5) | | 1.7905 | | 1.791 |
| The controls, Haiku (start 6) | | | 0.0865 | 0.087 |
| The repeated runs (start 11) | 0.0592 | 2.7739 | | 2.833 |
| **All** | **0.079** | **7.328** | **0.242** | **7.65** |

### Next to the estimate

The runs of section 4.1 of `real_runs_prepared.md`. The CSV files put all scorings of one log
together. So the figures of runs 4 and 7 were worked out for this note by a one-time script of its
writer. The script does not call `genai-prices`. It multiplies the tokens of each request in the log
by prices that were typed into it, in dollars for a million tokens of input and of output: 2.00 and
10.00 for Sonnet, 0.10 and 0.50 for Haiku.

The sums agree with the CSV file of that log. The first scoring by Sonnet, run 4 and run 7 give
0.912 + 0.05 + 1.95, about 2.91. The two judges have 2.7551 + 0.1549 there, which is 2.910. The check
for hand-made parts compared them, and `implementer` did it again for this correction.

For a later day no price needs to be typed by hand: `evaluation/runner/` already prices each request
with `genai-prices`, by `list_judge_requests` in `show_run.py` and `add_prices` in `prices.py`. What is
missing is to group that result by scoring.

| Run | Low | Expected | What it cost |
|---|---|---|---|
| 1 and 2. Small run and small scoring | $0.01 | $0.02 | $0.01 |
| 3. The run with no knowledge, scored by Sonnet | $0.61 | $1.51 | $0.93 |
| 4. The scores of Haiku | $0.03 | $0.05 | $0.05 |
| 5. The controls, Sonnet | $2.01 | $3.86 | $1.79 |
| 6. The controls, Haiku | $0.10 | $0.14 | $0.09 |
| 7. Two more scorings by each judge | $1.26 | $3.11 | $1.95 |
| 8. The repeated runs | $1.82 | $4.53 | $2.83 |
| **Sum** | **$5.83** | **$13.23** | **$7.65** |

**The estimate was too high because Sonnet wrote far less than was assumed.** What it read for
correctness was close to the estimate: 1,449 tokens against about 1,510. For one fact it was about a
quarter more: 1,036 against about 825. Sonnet is about 96 percent of the cost.

Tokens for one request, in the first scoring of the run with no knowledge. Section 4.3 assumed the
sizes of the output:

| | Output assumed, low / expected | Output, real | Input, real |
|---|---|---|---|
| Sonnet, correctness | 120 / 450 | 140 | 1,449 |
| Sonnet, one fact | 40 / 300 | 61 | 1,036 |
| Sonnet, "not attempted" | 40 / 300 | 77 | 2,804 |
| Haiku, correctness | 100 / 250 | 124 | 1,449 |
| Haiku, one fact | 30 / 150 | 137 | 1,036 |
| Haiku, "not attempted" | 30 / 150 | 94 | 2,804 |

- In the controls Sonnet wrote still less, 54 tokens for a request on average. That is why run 5 cost
  less than its low case.
- The agent wrote more than was assumed: 878 tokens for an answer on average, and 500 were expected.
  It costs so little that this does not show.
- For the input, section 4.4 expected about 1,510 tokens for correctness and about 825 for one fact.

The times: the estimate was 40 to 100 minutes, and the day took about 33. The two starts with the
agent were near the low end of theirs. The controls of Sonnet took 75 seconds in
place of 5 to 10 minutes.

## 7. What this shows for task 6

These are the main agent's readings, and no results.

- Reading: nearly all that the documents must add is still to add. Only the three questions with no
  answer in the documents are judged right every time.
- Reading: these three can also be lost. An agent that finds documents could answer them from
  something that does not fit. So a later run must be looked at for them apart.
- Reading: completeness has a floor of about 0.19 with no knowledge. A later run is compared by the
  difference from it, and not by its bare figure.
  - This is not decided here. How a later run is compared with this one is a choice for the plan of
    step 4 of task 6, with the owner.
  - By the check for hand-made parts, a plain difference mixes two things: an agent that finds
    documents can also lose the rule facts.
  - One published way counts completeness only when the answer is judged correct, and 0 else: "BM25
    Wins at Scale", arXiv 2607.26497, as the table row that names this paper in
    `running_and_scoring_questions.md`, in this folder, has it. That note calls this way "the
    official protocol".
  - It is the headline score of the dataset itself. The card of the dataset on Hugging Face,
    https://huggingface.co/datasets/onyx-dot-app/EnterpriseRAG-Bench/raw/main/README.md, read on
    2026-12-31, gives "Overall Score = mean(answer_correct × completeness)" as the figure by which
    systems are ranked. Correctness is 0 or 1 there, so an answer that is judged wrong counts 0,
    however complete it is.
  - The `methodology.md` of the dataset, at the link in section 3, defines correctness and
    completeness apart, and gives no figure that joins them. The card joins them. So the two sources
    do not conflict.
  - Who read the card: the check for hand-made parts, in its second read, and then the main agent,
    both through a tool that fetches a page and reports what it says. `implementer` had pointed out
    that the older note has this score. The card was read on the branch `main` and names no version.
  - By the check for hand-made parts, reckoned from the figures of this note and not by a command of
    the project: for the run with no knowledge this score is 3/42, about 0.071, by the first scoring
    of Sonnet. Only the three `info_not_found` questions are judged right, and the one fact of each is
    met. The rule facts of the four other questions add nothing to it.
- Reading: the class "not attempted" is not the same as "the model said that it does not know". The
  controls show it: most texts that answer another question get this class too.

## 8. What is not verified

- No person read an answer or a verdict. No source that the project found measured the judge of this
  dataset against people.
- Whether the card of the dataset said the same at the tag `v1.0.0`. Section 7 has what it says on
  the branch `main`.
- The prices are from a price list and not from the invoice.
- The kappa for correctness rests on 3 answers judged right among 42. It says little about hard
  cases. A run with documents will have more answers that are nearly right.
- Each figure is from one night, with one model as the agent.
- `exit` in the shell of the owner and the deletion of the keys: the main agent did not see either.
- The cause of the first try that failed, and whether a key of it is left in the console.
- The workspace, its limit and the balance: by the owner's words only.
- How the provider behaves at a spend limit, at a limit on requests or after an error: none came up.
  The logs count no request that was sent again.
- What rests on the reader alone, because the main agent did not check it: the short descriptions of
  the questions and the answers; the sorting of the 16 other facts; the reasons of the judges for
  `qst_0361` and `qst_0228`; and the comparison with the check of task 3.
- What rests on the reader and on `reviewer`, and what the main agent did not check itself: which facts
  are rules, and that 20 of 20 rules are met.
- What the reader could not check: why a judge gave a verdict on a fact or a class, because these
  replies hold no reason; and the expected answers against the documents. It did not read all 168
  answers to the end, and sorted the facts of the first scoring of Sonnet only.
- The `stop_reason` of a sample in the log is always "stop", because the solver sets it. It is no
  proof of a normal end. The session files are.
- The run crossed midnight, so the model was told two dates. Whether this changed an answer was not
  looked at.

What the main agent checked of the reader's report with a script of its own: the facts that did not
pass in the controls; the 39 facts and their 14 questions; the verdicts and classes of `qst_0361`; the
ends of all sessions; and that one quote is in the answer that the report names.

What was checked for this note: each figure of sections 2 to 6 that has no other source named, against
the printed tables, the CSV files or the logs.

## 9. Where the files are

The folder of the night is outside the repository, on the owner's computer:

`~/Library/Application Support/Claude/side-session-notes/local_b57fbd87-438e-43f8-a6a1-d3d7c9837b99/session-2026-12-31-day-of-the-runs/`

| Part | What it holds |
|---|---|
| `runs/run_in_order/2026-12-31T04-58-22Z-f3d9a78d/` | `output.txt`, all that the one command printed, and the two files to go on |
| `runs/`, the three other folders | The session files of starts 1, 3 and 11 |
| `logs/` | The five logs and the CSV files that `show_run` and `compare_runs` wrote |
| `tables/` | The printed tables, ten files |
| `reports/reader_of_the_answers.md` | The report of the reader |

By the main agent's account, `diff -rq` found no difference between the copies and the originals. The
originals are in `evaluation/logs/` and `evaluation/runs/` of the worktree `day-of-the-runs`, which
git ignores. **Copy them before that worktree is removed.**

The five logs. The times in the names are UTC:

| Log | Starts |
|---|---|
| `2026-12-31T04-58-25-00-00_answer-questions_B3kmf8hjKEqKNipQtu9UUC.eval` | 1 and 2 |
| `2026-12-31T04-58-45-00-00_answer-questions_YTC8oVa3oTib7mFhNkeT8z.eval` | 3, 4 and 7 to 10 |
| `2026-12-31T05-06-33-00-00_controls_ZowFSwwPjT7gFBPxVYFPwD.eval` | 5 |
| `2026-12-31T05-07-52-00-00_controls_a48rKVTXWHawxyayfdJT3e.eval` | 6 |
| `2026-12-31T05-12-18-00-00_answer-questions_Sa59ZSAgJJqUEUMCA7cbeg.eval` | 11 |

Which file has which figure:

| Section | File |
|---|---|
| 2, the starts and the searches | `output.txt`; the times also in the logs |
| 3, the scores | `show_tables_run.txt`, `show_run_run.txt` and the CSV file `_sums` of start 3. Single facts and single verdicts: the log |
| 4, the controls | `show_tables_controls_sonnet.txt` and `show_tables_controls_haiku.txt`. The facts that did not pass: the two logs |
| 4, agreement, changes and missing verdicts | `show_tables_run.txt`; for missing verdicts, all four files `show_tables_` |
| 5 | `show_tables_repeated.txt`, `show_run_repeated.txt` |
| 6 | The CSV files `_judges`, `_questions` and `_sums`. Tokens for each kind of request: the logs |

The commands that make each table again are under "Run 9" in section 1.3 of `real_runs_prepared.md`.
They need no key and cost nothing.
