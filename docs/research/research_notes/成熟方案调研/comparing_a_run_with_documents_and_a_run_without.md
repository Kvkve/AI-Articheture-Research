# Comparing a run with documents and a run with no documents

- Date: 2026-12-31 (US Eastern Time).
- Written by: `researcher`, for the main agent.
- For: the plan of step 4 of task 6 of the second milestone. It gives the owner the evidence for two choices. **A**: which figures compare the two runs. **B**: how sure a difference is.
- Nothing was installed or run. No dataset or package was downloaded. One PDF of a paper was saved by the fetch tool and read.

## How to read the marks

Every link was read on 2026-12-31, unless a line says otherwise.

| Mark | Meaning |
|---|---|
| [full] | I read the source in full |
| [summary] | I saw it through a fetch tool that sums a page up, or saw only part of it |
| [snippet] | I saw only a search result |
| [mine] | My own inference or arithmetic. Nothing was run |

Kind of evidence: **measured** (numbers from a study or a file), **vendor claim** (what a maker says of its own thing, documentation included), **one account** (one person's experience or opinion).

## Short result

- The dataset has a headline score of its own: for each question, completeness if the answer is correct, else 0. The project can work it out from the verdicts it has. No new request to a judge.
- I saw no run with no documents on the leaderboard of the dataset or in its paper. So there is no published figure to set the two runs against.
- With 42 questions, only large differences can be told from chance. For right or wrong, at least 6 questions must change in one direction and none in the other (exact McNemar test).
- The plan of step 4 already keeps two groups apart: 23 questions of the set `first` and 19 that also need Jira files. For 17 of the 19, no needed document is in the set. So the group that can gain is smaller than 42, and a difference in it is even less sure.
- A ready interval is already installed: Inspect's metric `ci`. It has published criticism for small right-or-wrong data.

## What the project has today

- `evaluation/runner/compare_runs.py` prints the scores that differ, each question side by side, and the sums of both runs. It prints no difference of the sums, no joined score, no count of questions gained and lost, and no interval. [full] measured (the code).
- `evaluation/runner/scorers.py` keeps, for each answer, the correctness verdict, a verdict for each fact, the class of the SimpleQA grader (the class word is in the metadata), and document recall. [full] measured (lines 150 to 207).
- `evaluation/uv.lock` has `inspect-ai` 0.3.298, `numpy` 2.5.5, `pandas` 3.1.2 and `nltk` 3.10.4. A search found no `scipy` and no `statsmodels`. [full] measured.
- The plan of step 4 (`docs/tasks.md`, "Step 4" of task 6): the two groups above are kept apart. The group of 23 has 20 questions that name documents and 3 that name none (`info_not_found`). [full].

---

## A. Which figures compare the two runs

### What the dataset itself publishes

- Its paper defines the score: "the score is the completeness percentage if the answer is correct and zero otherwise", and the overall score is the average over all questions. https://arxiv.org/html/2605.05253v2 (v2 of 2026-05-19). [summary] vendor claim.
- The dataset card calls the Overall Score the primary ranking metric. A wrong answer counts 0, however complete. Ties are broken by correctness, then completeness, then document recall. https://huggingface.co/datasets/onyx-dot-app/EnterpriseRAG-Bench/raw/main/README.md (no date; branch `main`). [summary] vendor claim.
- `methodology.md` at tag `v1.0.0` defines correctness, completeness, document recall and "invalid extra documents" apart. It gives no joined score. https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/methodology.md (release of 2026-03-29). [summary] vendor claim.
- The leaderboard file has the columns `overall_score, correctness, completeness, recall, invalid_extra_docs`. No system in it is labelled as answering with no retrieval. https://huggingface.co/spaces/onyx-dot-app/EnterpriseRAG-Bench-Leaderboard/raw/main/data/final_display_data/leaderboard.csv (Space last changed 2026-12-19). [summary] vendor claim.
- The paper has three baselines, BM25, vector search and a shell agent. All retrieve. It reports no run without documents, no interval, no test and no repeated runs. Same link as above. [summary] vendor claim.
- The page https://onyx.app/enterpriserag-bench (no date) was summed up as "ranked by average correctness". But its numbers (OpenClaw 68.2) match the column `overall_score` (68.22), not `correctness` (81.6). So take the card and the file. [summary] vendor claim; the match is [mine].
- Questions with no answer in the documents ("Info Not Found", 20 of 500): they have no gold documents, and one fact that checks that the answer says so and makes nothing up. They are part of the 500. Same paper and `methodology.md`. [summary] vendor claim.

### What others do

**"BM25 Wins at Scale"**, https://arxiv.org/html/2607.26497 (v3 of 2026-07-31). [summary] measured.
- Same joined score ("completeness if aligned, else 0"), plus document recall and cost.
- Controls are compared as paired differences over the same question ids, with a 95% interval from 10,000 bootstrap resamples. No p-values. An example: −5.73 [−11.57, 0.15] is called a statistical tie.
- 150 questions for the controls, 500 for the main runs. One run for each question, so run-to-run noise is not measured.
- No run with no documents was seen.

**CRAG** (Meta), https://arxiv.org/html/2406.04744 (June 2024, from the id). [summary] measured.
- Automatic score: accurate +1, missing 0, incorrect −1. The mean is "truthfulness". "Missing" covers "I don't know", an empty reply and a request to clarify.
- It compares a model alone with the same model with retrieval. For GPT-4 Turbo: accuracy 33.5 to 43.6, hallucination 13.5 to 30.1, missing 53.0 to 26.3, truthfulness 20.0 to 13.4. So accuracy alone would have hidden that the score got worse.
- The benchmark's repository is CC BY-NC 4.0 (`does_not_know_and_kappa.md`, read 2026-12-26). Following the formula copies no code and no data. [mine]

**SimpleQA** (OpenAI), https://arxiv.org/html/2411.04368v1 (2024-11-07). [summary] vendor claim.
- Three classes: correct, incorrect, not attempted. Figures: overall correct; correct given attempted; the F-score, the harmonic mean of the two.
- The paper says that two models with close F-scores can attempt very different numbers of questions.

**FRAMES**, https://arxiv.org/html/2409.12941 (September 2024). [summary] measured.
- Compares no retrieval, retrieval and all gold articles, by plain accuracy: 0.408, 0.452 to 0.66, 0.729. No interval was seen.

**AA-Omniscience**, https://arxiv.org/html/2511.13029v1 (November 2025). [summary] vendor claim.
- 100 × (correct − incorrect) / all. Partly correct and abstained answers count 0. No retrieval comparison was read.

**A stated penalty**, "Why Language Models Hallucinate", https://arxiv.org/html/2509.04664 (September 2025). [summary] one account (a proposal).
- Right +1, "I don't know" 0, wrong −t/(1−t), with t stated in the instructions of each question. The project's agent was not told any such rule. [mine]

### Candidates for A

"Now" means: from the scores the project already has, with no new request to a model. All are formulas, not packages. No data leaves the machine and the price is 0. Code needed is a few lines on the table of scores. [mine]

| Candidate | License | Who maintains it, latest release | How widely used | Fit, and whether "now" | What is weak | Cost |
|---|---|---|---|---|---|---|
| 1. The dataset's Overall Score (correct × completeness) | Dataset and leaderboard Space: MIT (card, Space data) | Onyx; tag `v1.0.0` 2026-03-29; Space 2026-12-19 | 50 systems in the leaderboard data; used by the BM25 paper | Best. Now: yes. It removes most of the floor: the run with no documents gets 3/42 = 0.071, not 0.190 (`real_runs_results.md` section 7) | One wrong correctness verdict drops all facts of a question. Not told apart: wrong and "does not know". All of the 0.071 comes from the 3 `info_not_found` questions | One multiplication for each question |
| 2. Plain difference of each figure | None needed | The project | Every source above reports the parts | Now: yes. Simple to read | Completeness has a floor of 0.190: rule facts are met by an empty answer, and a run with documents can lose them. "Not attempted" is no count of refusals | Smallest |
| 3. The BM25 paper's way: score 1, document recall, paired differences | arXiv paper; license not checked | Its authors; v3 2026-07-31 | One paper; citations not checked | Same as 1, plus recall. Now: yes | One run for each question. No no-documents run | As 1 |
| 4. CRAG's +1 / 0 / −1 | Repository CC BY-NC 4.0; only the formula would be followed | Meta; releases not checked | A KDD Cup 2024 benchmark (not read today; unverified) | Rewards honest "does not know". Now: only roughly | "Missing" would be read from the class "not attempted", which is wider. A rule is needed when an answer is both correct and "not attempted". See below | A rule of the project's own for the overlap |
| 5. SimpleQA's figures and F-score | `openai/simple-evals` MIT; `inspect_evals` MIT | OpenAI, repository no longer actively maintained; `inspect_evals` 0.30.0 2026-11-23 | `simple-evals` 4.7k stars (read 2026-12-26) | Now: yes, from the class word alone. Already copied grader text | It is a second correctness, not the dataset's. Made for short single facts. The F-score can reward guessing below 50% accuracy | Small |
| 6. AA-Omniscience index | Paper page says CC BY 4.0 | Artificial Analysis; paper November 2025 | Public index of one firm | Now: roughly, same problems as 4. No partial class here | As 4 | As 4 |
| 7. Document recall alone | MIT (formula followed, no code copied) | Onyx | On the leaderboard | Now: yes. Shows whether search and reading worked | Says nothing without documents: it is 0.000 there by design. So it is no comparison figure | None |

The CRAG-like figure for the run with no documents, worked out from `real_runs_results.md` [mine]:
- Sonnet, first scoring: 3 correct, 33 not attempted, 6 other. (3 − 6)/42 = −0.071.
- Haiku, first scoring: 2 of the 3 correct answers are also "not attempted". If "correct" wins: (3 − 7)/42 = −0.095. If "not attempted" wins: (1 − 7)/42 = −0.143. So the rule for the overlap moves the figure.

---

## B. How sure a difference is

### What the arithmetic says [mine]

The same questions run twice. So each question gives a pair.

**Right or wrong.** Only the questions that change matter. Exact McNemar test, two-sided, level 0.05:

| Questions lost (right without documents, wrong with) | Questions gained needed |
|---|---|
| 0 | 6 |
| 1 | 8 |
| 2 | 10 |

With the "mid-p" form of the test, 5 gained and 0 lost is enough.

**Rough size of a 95% interval** on the difference of a right-or-wrong figure, by 1.96 × square root of (share of questions that change / number of questions):

| Share that changes | 42 questions | 23 questions |
|---|---|---|
| 10% | ± 0.10 | ± 0.13 |
| 25% | ± 0.15 | ± 0.20 |
| 50% | ± 0.21 | ± 0.29 |

This is a rough rule and is weakest at these small numbers. By Miller's formula, to find a true difference 8 times in 10, with 42 questions of which 25% change, the difference must be about 0.22.

So: a jump from 3 right to, say, 20 right is far beyond chance. A step of 2 or 3 questions between two designs, as tasks 7 and 8 may see, is not.

### Sources

- **Miller, "Adding Error Bars to Evals"**, https://arxiv.org/html/2411.00640 (November 2024). [summary] one account (one author's method).
  - Compare paired: the standard error of the per-question differences.
  - Related questions need clustered errors.
  - More runs of a question lower only the model's own noise, not the noise from the choice of questions.
  - It gives a formula for the number of questions, and suggests at least about 1,000 for a new benchmark.
  - It gives no special method for small numbers.
- **Smucker, Allan, Carterette**, CIKM 2007, https://ciir-publications.cs.umass.edu/pub/web/getpdf.php?id=744. [full] measured.
  - Search systems, 50 questions. The randomization test, the bootstrap test and the paired t-test largely agree.
  - Wilcoxon and sign tests should no longer be used for a difference of means.
  - Recommends the randomization test. The bootstrap leans to smaller p-values.
- **Urbano, Lima, Hanjalic**, SIGIR 2019, https://arxiv.org/html/1905.11096v2. [summary] measured (simulation).
  - The t-test and the permutation test keep the stated error rate. The bootstrap-shift test, Wilcoxon and sign tests do not. Figures are given for 50 questions.
- **Bowyer, Aitchison, Ivanova**, "Don't Use the CLT in LLM Evals With Fewer Than a Few Hundred Datapoints", https://arxiv.org/html/2503.01747 (v3 2025-05-28). [summary] measured (simulation) and argument.
  - Usual normal-curve intervals are too narrow at small numbers, and have zero width when all answers agree. t-intervals on right-or-wrong data are very wide. Bootstrap covers too little.
  - For paired comparisons "all non-Bayesian methods severely underperform". They advise a paired Bayesian method.
- **Arawjo**, "evalstats" paper, https://arxiv.org/html/2609.35815 (2026-09-20). [summary], first part only. measured (simulation), one author.
  - For paired right-or-wrong data it recommends the Bonett-Price interval. It strongly advises against bootstrap intervals below 100 items.
- **Kotawala**, https://arxiv.org/html/2605.30315 (2026-05-28). [summary] one account. Report the smallest difference that the set of questions can show, next to the gap. "Not significant" does not show that two systems are equal.
- **Card and others**, "With Little Power Comes Great Responsibility", EMNLP 2020, https://arxiv.org/abs/2010.06595. [summary] measured. Comparisons with too few examples are common, and they also tend to overstate effects.
- **Voorhees and Buckley**, SIGIR 2002, https://www.nist.gov/publications/effect-topic-set-size-retrieval-experiment-error. [summary] measured. Another set of questions of the same size reverses conclusions more often than expected. Measured up to 25 questions, extrapolated above.
- **Fagerland, Lydersen, Laake**, 2013, https://pmc.ncbi.nlm.nih.gov/articles/PMC3716987/ (CC BY). [summary] measured. For McNemar's test, the exact form is too cautious. The mid-p form is better.

### What Inspect offers (installed, 0.3.298, MIT, 2026-12-16)

From `inspect_ai/scorer/_metrics/std.py` in the project's environment. [full] vendor code.
- `stderr` (also clustered), `bootstrap_stderr`, `std`, `var`.
- `ci(level, method="t" or "bootstrap", cluster, seed)`: an interval for a mean.
- `ci_wilson`: an interval for one right-or-wrong share. It is not for a difference.
- All are for **one** run. None compares two. On a list of per-question differences, `ci(method="t")` gives the paired t interval. [mine] Not tried: whether a metric can be called well outside an evaluation.
- Epochs and reducers: a mean over repeated runs gives one value for each question (`inspect_pieces_for_task_5.md`, part H).
- Data frames: `samples_df` gives a row for each sample; comparing is left to the user. https://inspect.aisi.org.uk/dataframe.html (no date). [summary] vendor claim.
- A request for a paired comparison in Inspect (issue 7530, opened 2026-12-22): on 2026-12-27 a collaborator answered that they would rather keep paired significance testing outside the core for now. https://github.com/UKGovernmentBEIS/inspect_ai/issues/7530. [summary] one account.

### Candidates for B

All run on the owner's computer. They ask no model. Price 0. That none sends data out is [mine]; telemetry was not checked.

| Candidate | License | Maintainer, latest release | How widely used | Fit | What is weak | Cost |
|---|---|---|---|---|---|---|
| 1. Inspect `ci(method="t")` on the differences, plus counts of gained and lost | MIT | UK AI Security Institute; 0.3.298 pinned (PyPI showed 0.3.299 as newest; its date was not seen) | Already the project's harness | Works for all three figures. No install | Using it on differences is not a documented use. The t-interval is criticised for right-or-wrong data. Zero width if all differences are equal. No p-value | A few lines of connecting code |
| 2. SciPy: `binomtest` (exact McNemar on gained and lost), `permutation_test(permutation_type="samples")`, `wilcoxon`, `bootstrap(paired=True)` | BSD-3-Clause. Its wheels hold parts under other terms, see below | SciPy developers; 1.18.1, files of 2026-08-21 | 15.4k stars | The permutation test is what Smucker and Urbano support, and takes any score. Exact when all swaps fit | New package. p-values, not an interval, for the permutation test. Bootstrap and Wilcoxon are criticised above | One new pinned package (needs `numpy` only); read its parts before install |
| 3. statsmodels `mcnemar(table, exact=True)` | BSD-3-Clause | statsmodels developers; 0.15.0, 2026-08-27 | 11.8k stars (read 2026-12-26) | McNemar ready by name. Right or wrong only | Brings `scipy`, `patsy`, `formulaic`, `packaging` | More packages than 2, for less |
| 4. evalstats | MIT | Ian Arawjo, one person; 0.3.4, 2026-11-15 | 134 stars | Made for this case; its paper recommends Bonett-Price for paired right or wrong | Young, one maintainer, project says it is still building. I did not see Bonett-Price named on its repository page. Brings `scipy`, `statsmodels`, `matplotlib`, `scikit-posthocs`, `plotext` | Heaviest. Six direct new packages or more |
| 5. bayes_evals (Bowyer) | MIT | One author; no release or commit date seen | 24 stars | The paired Bayesian method of the position paper. Right or wrong only | Not clearly on PyPI: the README says to take the file or clone. Little use | Copying code, or an install from source |
| 6. `inspect-mlflow` `compare_evals` | MIT | Debu Sinha; 0.9.0, 2026-10-07 | 4 stars, 311 downloads a month (read earlier) | Reads two Inspect logs. McNemar (with continuity correction) or bootstrap | Brings `mlflow-skinny`. Registers tracking hooks, active when `MLFLOW_TRACKING_URI` is set. A missing verdict can be hidden | Large dependency |
| 7. `errorbars`, `evalconfidence`, OSEL | MIT, Apache-2.0, MIT | `errorbars` 0.3.0, 2026-11-26; `evalconfidence` 0.1.1, 2026-06-14; `osel` 0.1.0a8 (alpha), 2026-12-24 | `errorbars` and `evalconfidence`: 0 stars. OSEL: not checked | Read Inspect logs or paired scores | Use by others cannot be shown. Not mature by `AGENTS.md` | Not advised |

Sources for the table: https://pypi.org/pypi/scipy/json , https://pypi.org/pypi/scipy/1.18.1/json , https://api.github.com/repos/scipy/scipy , https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html (also `.wilcoxon.html`, `.bootstrap.html`), https://pypi.org/pypi/statsmodels/0.15.0/json , https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html , https://pypi.org/pypi/inspect-ai/0.3.298/json , https://pypi.org/pypi/evalstats/json , https://github.com/ianarawjo/evalstats , https://github.com/sambowyer/bayes_evals , https://pypi.org/pypi/inspect-mlflow/json , https://pypi.org/pypi/errorbars/json , https://github.com/antonsoo/errorbars , https://pypi.org/pypi/evalconfidence/json , https://github.com/stephlinds/evalconfidence , https://pypi.org/pypi/osel/json . All [summary], vendor claim or package data.

**SciPy's parts.** Its PyPI license text names OpenBLAS and LAPACK (BSD kinds), the GCC runtime library (GPL-3.0-or-later with the GCC exception) and `libquadmath` (LGPL-2.1-or-later). Packages of `evaluation/` are "tools" in `AGENTS.md`. For a part inside a tool, the license list does not apply, but the parts are read and recorded before the install. [summary] for the text, [mine] for the reading of the rule.

---

## Criticism and limits

- **42 is small.** It can show a large gain. It cannot rank two close designs. It does not show that two runs are equal.
- **The methods disagree.** Older search-system studies support the t-test and the permutation test at about 50 questions. Newer LLM papers say that usual intervals cover too little for right-or-wrong data. The two look at different kinds of score. I found no study that settles it for 23 to 42 questions.
- **A test covers one kind of chance only:** which questions were picked. It does not cover a second run of the agent, or a second scoring. Seen so far: 1 of 42 correctness verdicts changed between three scorings; in three repeated runs, mean correctness was 0.079 and 4 of 42 were right at least once (`real_runs_results.md`). A run with tools may vary more. [mine]
- **The 42 are not a random sample** of the 500, nor of real use. They were chosen and filtered for this project. An interval does not carry over to "all company questions". [mine]
- **Categories** hold 1 to 12 questions. No test on a category means much. [mine]
- **Many tests.** Three figures, two judges, two groups give many chances for one "significant" result by luck. Name one main figure before the run. [mine]
- **The judges are not checked against people.** No interval fixes a judge that is wrong in the same way each time. [mine]
- **The three `info_not_found` questions** are right with no documents. A run with documents can only keep or lose them. In the headline score they pull the gain down if lost. Show them apart. [mine]
- **The headline score is not a floor of zero by nature.** It is 0.071 here only because of those three. [mine]

---

## Recommendation

The owner chooses. These are my proposals.

**A.** Take the dataset's Overall Score as the one main figure, named before the run. Show next to it correctness (with the counts of questions gained and lost), completeness, "not attempted" under its own name, and document recall. Give both judges. Keep the plan's two groups apart, and the three `info_not_found` questions apart. Do not add a CRAG-like score now.
- Cost: no new request. A few lines that join two scores for each question, and more lines in the printed comparison. The headline score will look harsh: a half-right answer judged wrong counts 0.
- Other options: plain differences only (cheapest; completeness keeps its floor). Or add CRAG's +1 / 0 / −1 (shows a rise in wrong answers; needs a rule of the project's own for the overlap).

**B.** Show for each figure the difference, the counts of questions that rose, fell and stayed, and an interval from Inspect's `ci` on the per-question differences. Call it rough. Say in the record that fewer than 6 one-way changes of correctness are not told from chance.
- Cost: no install. A few lines of connecting code, with a test. It is an unusual use of a metric, so `reuse-checker` should judge it. The interval has the weaknesses above.
- Other options: (i) add SciPy for an exact McNemar test (`binomtest`) and a permutation test. Better supported by the older studies; one new package and a read of its parts. I would take this if the owner wants a p-value, or for tasks 7 and 8, where differences will be small. (ii) evalstats for intervals made for small paired data: heavier and young. (iii) Counts only, with no interval: cheapest and hard to misread, but it says nothing of how sure.
- Repeats of the run with documents (3 for each question) would show the run-to-run noise. They cost about three times the run and do not replace more questions.

## What was not read

- No PDF of Miller, Urbano, Bowyer, Arawjo, Kotawala, Card, Voorhees or Fagerland. These came through a summarising tool. Bowyer, Arawjo, Kotawala and the hallucination paper were cut before their end.
- The leaderboard's code. I did not check how it computes the overall score or treats `info_not_found`. The formula is from the paper and the card.
- The card's formula line did not come through today's fetch. The same day's earlier read has it (`real_runs_results.md`, section 7).
- Whether the card says the same at tag `v1.0.0`.
- No leaderboard system's own answers were opened, so a system that answered without retrieval but is not labelled so would be missed.
- `ci` and `samples_df` were not run.
- The SciPy and statsmodels wheels, and the licenses of `patsy`, `formulaic`, `scikit-posthocs` and `plotext`.
- Download counts: `pypistats.org` could not be reached.
- The release date of `inspect-ai` 0.3.299.
- The Bonett-Price interval: whether `statsmodels` or SciPy has it ready. I did not find it and did not search fully.
- Issue trackers of SciPy and statsmodels for faults in these functions.
- TREC RAG and other retrieval benchmarks for a no-retrieval comparison. My search for criticism of the +1 / 0 / −1 scoring gave snippets only, and none that I rely on.
- No source on comparing runs when the scores come from a model judge, beyond the notes already in this folder.

---

## Added after the first check of the plan, on 2026-12-31

Found by `reuse-checker`, and not by the writer of this note. `implementer` added this part from its
report.

**The interval can contradict the exact test for right or wrong.** The arithmetic is that of
`reuse-checker`, with no question lost. `implementer` ran `ci` of Inspect 0.3.298 on the same four
cases and got the same lower ends:

| Questions in the group | Gained | Lower end of the t interval | Exact McNemar test |
|---|---|---|---|
| 42 | 4 | +0.003 | needs 6 |
| 42 | 5 | +0.017 | needs 6 (5 gives p = 0.0625) |
| 23 | 4 | +0.006 | needs 6 |
| 19 | 4 | +0.009 | needs 6 |

So with 4 or 5 gained the interval leaves out 0, while the test says that this is not told from
chance. The plan prints no interval for correctness and for the class "not attempted". This changes
recommendation B above, which gave each figure an interval.

**One more case of the exact test:** with 3 questions lost, 12 gained are needed (p = 0.035; 11 gives
0.057). The run with no documents has 3 right answers in the main scoring, so no more can be lost.

**The paired interval is a published method.** `reuse-checker` read section 4.2 of Miller raw
(https://arxiv.org/html/2411.00640v1). `ci` on the differences gives the ordinary paired t interval. No
ready paired comparison is installed: Inspect, `nltk`, `pandas` and `numpy` were searched. The nearest is
`approxrand` in `nltk.metrics.scores`, which is for independent lists and does not fit.

**Two packages that this note missed.** By the data of the packages and not by their source:

| Package | License | Latest release | Use | Why not |
|---|---|---|---|---|
| `evalci` 0.1.0 | MIT | 2026-07-05 | 3 stars | Brings SciPy. Not mature |
| `evalsig` 0.1.2 | Apache-2.0 | 2026-05-17 | 2 stars | Brings SciPy. Not mature |
