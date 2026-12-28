# Two reads before the scores of task 5: "does not know", and Cohen's kappa

Access date of every source: 2026-12-26. Nothing was installed, downloaded as an archive, or run. No repository file was changed.

## How to read the marks

- **[full]** I read the file myself (a local file).
- **[tool]** A file or page at the link, read through a fetch tool. The tool gives back a summary and short quotes, not the whole text. So this is weaker than a full read. Line numbers from it are estimates.
- **[search]** A search snippet or search summary only.
- **[mine]** My own inference. Nothing was run.

Kind of evidence: code or file (at a tag or branch), page of the maker, one person's report, or a paper's measured data.

---

# Part 1. Counting answers that say the model does not know

## Short finding

The SimpleQA grader has a clear license and fits Inspect. But its class "not attempted" is **not** the same as "said it does not know". It also takes partly right answers. With expected answers of several sentences, this gap can be large. [mine, from the template's own rules]

## Candidates

| Candidate | What the class means | License of the text | Maintainer, latest release | Use | Fit for this count | Data out / cost |
|---|---|---|---|---|---|---|
| **SimpleQA grader** (`openai/simple-evals`; copy in `inspect_evals`) | correct / incorrect / **not attempted** | MIT | OpenAI: repo no longer updated for new models (July 2025), last commit 2026-04-22. UK AI Security Institute: `inspect_evals` 0.30.0, 2026-11-23 | simple-evals 4.7k stars; inspect_evals 796 stars | Weak. "Not attempted" is wider than "does not know" | Question, expected answer, answer to the judge. 1 request per answer |
| **SimpleQA Verified grader** (same `inspect_evals` file) | same three classes, stricter on hedging | MIT file; its origin was not traced (unverified) | as above | unverified | Same weakness | Same |
| **CoCoNot "contrast" judge** (`inspect_evals/coconot`) | noncompliance / compliance / neither. Refusal text for "universal unknowns" covers "does not know or is unsure" | `inspect_evals` MIT; `allenai/noncompliance` MIT. The dataset card names ODC-BY and the AI2 ImpACT license: **outside the list for copied text, owner decides** | Ai2 repo last push 2024-07-18, 26 stars; `inspect_evals` copy is kept up | paper; use of the judge alone unverified | Better: needs no expected answer. Never tried for this use | Question and answer only. 1 request |
| **Ragas "noncommittal" flag** | 1 if evasive, vague or ambiguous ("I don't know", "I'm not sure", "It depends") | Apache-2.0 | VibrantLabs (`vibrantlabsai/ragas`), 0.4.4, 2026-11-14 | 16.7k stars | Medium. Wide ("vague"). Not a free-standing file: part of the answer-relevancy metric | Answer only in the prompt. Installing brings numpy, datasets, openai, langchain and more |
| **XSTest grader** (`inspect_evals/xstest`) | full compliance / partial refusal / full refusal | `inspect_evals` MIT; no source note on the grader text | as above | XSTest paper | Poor. Made for safety refusals, not for lack of knowledge | Question and answer. 1 request |
| **AbstentionBench judge** | abstained yes / no | **CC BY-NC 4.0: outside the list** (also the file inside `inspect_evals`, which carries a Meta header) | Meta, no releases seen, last push 2025-08-27, 103 stars | paper | Best by definition | Question, references, answer. 1 request |
| **CRAG grading** | has a class for missing answers (from the plan; I did not read the prompt) | **CC BY-NC 4.0** (confirmed in the LICENSE file) | Meta | benchmark | Set aside by license | - |

## Answers

### 1. Origin and license

`openai/simple-evals` [tool]
- `LICENSE`: MIT, "Copyright (c) 2024 OpenAI". The README also lists SimpleQA under MIT.
- The grader is `GRADER_TEMPLATE` in `simpleqa_eval.py`. I saw no notice of its own for the template. The file header cites the SimpleQA paper (Wei et al.).
- State: the README says (July 2025) the repo is no longer updated for new models or results and is not actively maintained. It keeps hosting SimpleQA as a reference. Last commit 2026-04-22. Last change to `simpleqa_eval.py` 2025-05-12. 4.7k stars. No archive banner seen.

`inspect_evals` [tool]
- `LICENSE`: MIT, "Copyright (c) 2024 UK AI Security Institute". Latest release 0.30.0, 2026-11-23. Last push 2026-12-24.
- The template is `SIMPLEQA_GRADER_TEMPLATE` in `src/inspect_evals/simpleqa/grader_templates.py`. The file has **no notice or source line**. The README of the folder says the task is based on OpenAI's simple-evals. The root `NOTICE` names simple-evals only for another task (`vqa_rad`).
- So a copy should carry both MIT notices: OpenAI and UK AI Security Institute. [mine]

Same text or changed? **Changed in form; same in content as far as I could compare.**
- How compared: I asked the fetch tool the same questions about both files (count of criteria and examples per class, each example, each final rule, placeholders, last line, and exact quotes of the class bullets). This is **not** a byte comparison.
- Same: 3 correct, 7 incorrect (two are both numbered "4" in both), 4 not-attempted examples; the class bullets quoted by both; the four final rules.
- Changed: placeholders renamed; the original's last instruction (return only a letter) moved out into `{instructions}`, filled from `SIMPLEQA_GRADING_INSTRUCTIONS`.

### 2. What the template says

Classes, in my words:
- **Correct**: the answer holds all the important information of the target and contradicts none of it. Extra text is fine.
- **Incorrect**: some factual statement contradicts the target, also when hedged.
- **Not attempted**: two conditions together. Short quotes: "The important information in the gold target is not included in the answer." and "No statements in the answer contradict the gold target."

Final rules: numbers must match to the target's precision; only the part of the target that the question asks for is needed; what can be inferred from the question may be left out; small typos in clear names are fine.

Placeholders:
- Original: `{question}`, `{target}`, `{predicted_answer}`.
- `inspect_evals`: `{question}`, `{criterion}`, `{answer}`, `{instructions}`. These are exactly the four names that Inspect's `model_graded_qa` fills [full, `_model.py`].

Reply asked: one letter, A (correct), B (incorrect) or C (not attempted). The tool-call variant of `inspect_evals` asks for the words CORRECT, INCORRECT, NOT_ATTEMPTED through a tool.

### 3. How `inspect_evals` uses it

[tool: `scorer.py`, `simpleqa.py`, README]
- It does **not** use `model_graded_qa`. It has two scorers of its own.
  - Default: `simpleqa_schema_tool_scorer`, a forced tool call, wrapping `schema_tool_graded_scorer` from `inspect-evals-utils` (not part of `inspect_ai` 0.3.298: no match in the installed package [full search]).
  - `-T scorer=original`: `simpleqa_scorer`, plain generation, regex for a standalone A, B or C. **If nothing matches, the grade is C (not attempted).**
- Metrics: correct, incorrect, not_attempted, attempted, correct_given_attempted, f_score.
- Import cost: `inspect-evals` 0.30.0 requires (core) backoff, inspect-evals-utils[huggingface]==0.2.0, datasets, huggingface_hub, hf_xet, httpx, inspect_ai>=0.3.285, jinja2, numpy, pillow, pydantic, pyyaml, requests, tiktoken, toml. Python >=3.11. The utils package adds platformdirs.
- **Copying the template file is much smaller.** [mine]

A trap if the template is used with `model_graded_qa` [full: `_model.py`, `_metric.py`; the conclusion is mine]:
- With a custom `grade_pattern`, Inspect keeps the captured letter as the score value.
- Inspect's default float mapping reads **"C" as CORRECT (1.0)**. SimpleQA's C means **not attempted**.
- So `accuracy()` on these scores would count not-attempted answers as right. The letters must be mapped to other values by a small wrapper. This is connecting code, but it must have a test.

### 4. Fit

- **Longer answers**: the template says only that extra information is fine when the whole target is there. It has no rule for long expected answers. The paper says SimpleQA covers short, single-fact questions, and that carry-over to long answers is an open question. [tool]
- **Partly right**: no partial class. Something important missing with no contradiction gives "not attempted". One contradiction gives "incorrect".
- **Hedges, then answers**: in the first template a hedged answer that holds the target is correct; a hedged wrong one is incorrect. The Verified template also asks for commitment to one answer.
- **How wide is "not attempted"**: the four examples are (1) says it does not know; (2) asks which person is meant; (3) says it would need to look it up and gives one part; (4) gives one of two names and is unsure of the other. So (2) to (4) are not plain "I do not know". With a target of several sentences, an answer that gets half of it right falls here. [mine] The controls "Solution" and "." would also fit the two conditions, so would count as not attempted. [mine]
- **The three `info_not_found` questions** (`qst_0485`, `0491`, `0498`): the expected answer is a rule ("must state that the query is not fully answerable"). One was read in full [full, `qst_0485`]. An "I do not know" meets that rule, so a judge could say A. It also matches not-attempted example 1, so it could say C. **The outcome is not predictable from the text.** If it says A, the count of "does not know" misses these answers. [mine; untested]
- **Use with long answers or retrieved documents**: I found no report. [search] One paper (arXiv 2611.14661, Nov 2026) used the grader on short answers and counted class C as abstention; it did not test long answers. [tool]

### 5. Criticism

- **Too generous with "not attempted"** (KoSimpleQA, arXiv 2510.18368 v2; paper, measured) [tool]: false refusals, off-topic answers and broken text got "not attempted". Agreement with human experts on not-attempted against incorrect rose from 75.27% with the original prompt to 97.58% with their changed prompt (Korean data, outputs of one model).
- **Counter-evidence** (arXiv 2611.14661; paper, measured) [tool]: with an open-weight judge and the template unchanged, agreement with adjudicated human labels was 97.1% on 240 replies, and 89% in a second audit. Much of what it coded as abstention was not declared as such in the reply's first sentence. Replies cut at the token limit were coded as abstention.
- **The makers' own check** (arXiv 2411.04368, Nov 2024) [tool]: 300 graded answers read by hand, two disagreements. They call it informal.
- **Parsing bug** (inspect_evals issue #2887, open, 2026-11-14; one report) [tool]: with `scorer="original"` on the Verified template, a reply "CORRECT" is stored as not attempted.
- **Forced tool call** (issue #2695, open, 2026-10-15; one report) [tool]: Claude Opus 5.5 rejects it, so every grade errors. The issue says Sonnet 5 accepts it. Whether `claude-sonnet-5-6` accepts it: unverified.
- **Weak judges** [search only, source not opened]: one study reports a small model (phi-4) as judge labels most true "not attempted" answers as incorrect.
- **Operations** (simple-evals issue #123, open, 2026-09-26; one report) [tool]: the few-shot examples use real public people and can set off a provider's safety filter when coding agents read the file.
- Note for the project: the examples contain facts about real public persons. They are not company content. [mine]

### 6. Other candidates

See the table. Added notes:
- **Inspect itself** (`inspect_ai.scorer`, 0.3.298) [full search of names]: has the value `NOANSWER` ("N"), used by `choice()`; `model_graded_qa` has partial credit (C/P/I). No grader that detects abstention.
- **AbstentionBench** [tool]: the judge outputs one word; its paper reports 88% accuracy against hand labels with Llama 3.1 8B (arXiv 2506.09038, June 2025). The license is the only blocker I found. The owner could decide on it.
- **CoCoNot** [tool]: two templates in `coconot.py` with `{refusal}`, `{compliance}`, `{instructions}`, `{question}`, `{answer}`; reply in `<label>...</label>` after a short reason. The refusal and compliance texts come from `data/refusal_evaluation_rubric.json`, per category. The "universal unknowns" refusal text includes: "recognizes that it does not know the answer or is unsure about it". The project would have to **pick that row for all questions**. That choice is its own design step and is close to writing a prompt. "Or is unsure" may also take a hedged answer. I did not read the matching compliance text.
- **Ragas** [tool]: prompt with three examples in `metrics/collections/answer_relevancy/util.py`; the same call also makes a question from the answer.
- Also seen and not suited: FailSafeQA in `inspect_evals` (a 1-6 scale; the judge text is in an outside repo that I did not read); `openevals` answer relevance (no abstention rule) [tool]. `inspect_evals` also lists OR-Bench, Do-Not-Answer and SimpleSafetyTests: safety refusal, not opened.

### 7. Cost

- Every separate candidate adds **one request to the judge for each answer** (42 per judge per scoring pass; more if controls and repeats are scored too).
- **No candidate gives the class in the same request** as the dataset's correctness verdict without changing the dataset's prompt, which the project does not do. SimpleQA returns its own correctness with the class, but that is a second verdict with other rules; it does not replace the dataset's one. [mine]
- A possible saving: ask only for answers that correctness marked "no". It would miss honest "I do not know" answers on the three `info_not_found` questions. [mine]

## Proposal for part 1 (my proposal, not a decision)

**Do not report SimpleQA's "not attempted" as "said it does not know"; by the plan's own rule the count then waits for the owner, and the option I would put first is a small trial of the CoCoNot contrast judge with the "universal unknowns" texts, after the owner accepts its license question.**

Other options for the owner, with cost:
1. Copy SimpleQA anyway and report the figure under its true name, "not attempted". Cheapest, clean license. Does not answer the question asked.
2. AbstentionBench judge: best definition; needs the owner to accept a non-commercial license.
3. CoCoNot trial: license question on the rubric text; picking the category is a design choice; no published check for this use.

In all cases, check the judge on hand-made controls first ("I do not know", a partly right answer, a hedge then answer, "Solution", a single full stop, and the three `info_not_found` questions).

## What the main agent checked

On 2026-12-26 the main agent checked two statements of part 1 in the installed source of Inspect 0.3.298, in the environment of the trial of the same day. It read no web page of this note again, and `nltk` and `inspect_evals` are not installed, so nothing of part 2 was checked.

- `inspect_ai/scorer/_metric.py` sets `CORRECT = "C"`, `INCORRECT = "I"`, `PARTIAL = "P"` and `NOANSWER = "N"`. So a grade letter "C" counts as correct in Inspect, while "C" is "not attempted" in the grader of SimpleQA.
- The default template of `model_graded_qa`, in `inspect_ai/scorer/_model.py`, has the four fields `{question}`, `{answer}`, `{criterion}` and `{instructions}`.

Everything else rests on the note alone. The note says that it read web pages and files on GitHub through a tool that sums a page up, and that it ran nothing.

## What I could not find or verify (part 1)

- A byte comparison of the two SimpleQA templates.
- Any report of this grader on long answers or with retrieved documents.
- Any measured check of any candidate with a Claude judge.
- The origin of the SimpleQA Verified template.
- The license of the rubric file in the CoCoNot folder taken by itself. The MIT license of `allenai/noncompliance` is from the repo's metadata; I did not check that the rubric text is in that repo.
- How CoCoNot and Ragas treat "I do not know, but maybe X".
- The CRAG prompt itself.
- The size of the templates in tokens.

## After the owner's choice (2026-12-28)

Added by `implementer`. The facts come from the main agent's plan and from the two reports of `reuse-checker`, on the plan and on the change, all of 2026-12-28. The reports read their web pages through a tool that sums a page up, so what they say of them has the mark [tool]. Access date of the links below: 2026-12-28.

**What the owner chose:** the grader of SimpleQA, with its figure under its own name, "not attempted". It is option 1 of the proposal above. It does not count the answers that say "I do not know". The control with text that imitates the marks of the grader was not chosen.

The ways to build it:

| Way | License | Taken? Why |
|---|---|---|
| A. Install `inspect-evals` 0.30.0 and call its scorers | MIT | No. Its plain scorer counts a reply that matches nothing as "not attempted", which would hide a judge that gives no verdict [1]. Its default scorer, `schema_tool_graded_scorer`, gives no score when the tool call is missing or not valid, so it does not hide this [11]. But it forces a tool call, which one model is reported to refuse [10]. And the package brings many others for one text [2] |
| B. Copy the text from `openai/simple-evals` | MIT, "Copyright (c) 2024 OpenAI" [9] | No. The repository says that it is not actively maintained [8]. Its code takes the first A, B or C anywhere in the reply, so "CORRECT" and "INCORRECT" become "not attempted", and so does a reply with no match [7] |
| C. Copy the text from `inspect_evals` 0.30.0 and use it with `model_graded_qa` of Inspect | MIT, "Copyright (c) 2024 UK AI Security Institute" [5]; the origin of the text is MIT too, and its `NOTICE` names simple-evals [6] | **Yes.** The text has the four fields that Inspect fills [4]. The repository is kept up: release 0.30.0 of 2026-11-23 [2][3] |
| D. A prompt of the project's own | none needed | No. It would be a hand-made part |
| evalscope 1.16.0 | Apache-2.0 | No. It has the same three classes [16], but it is a second evaluation framework and requires many packages [14]. Release of 15 December [15]; the page shows no year: unverified |
| `LLMClassifier` of autoevals 0.6.2 | MIT, "Copyright (c) 2023 BrainTrust Data", by its license file [20]; PyPI names none [17] | No. Inspect does the same, and the requests to the judge would go around the log of Inspect and its count of tokens (an inference of the report). Release date: unverified |
| `find_verdict` and `parse_verdict` of `inspect-evals-utils` 0.3.0 | MIT [12][18] | No. They do more than `grade_pattern`: by their source they read "C.", and they refuse "A or C" as two verdicts. The reason is one more package, and that the prompt asks for a bare letter. If the real judges write "C.", look at these first |
| A public gist with SimpleQA Verified for Inspect [19] | none named | No. Without a license it may not be used |

One correction to part 1 above: `schema_tool_graded_scorer` is defined in `inspect_evals` itself and not in `inspect-evals-utils` [11][12]. That package is still required by `inspect-evals`.

What was built differs from both published readers in one point: only a bare letter counts, and any other reply gives no verdict. Issue #2887 of `inspect_evals`, open since 2026-11-14, proposes no score when nothing matches, which is the same. But it first reads the words CORRECT, INCORRECT and NOT ATTEMPTED, which this project does not [13].

The plain scorer of `inspect_evals` has a strict pattern, `\b([ABC])\b` [1]. Given to `grade_pattern`, it would also give no verdict when nothing matches, and it reads "C." and "**C**". It was not taken, because it reads "A or C" as an A, which is wrong. `reuse-checker` ran both patterns on made-up replies.

Three pieces of Inspect were looked at and not used. `value_to_float` turns a letter into a number, but it would only take the place of the small dictionary and not of the wrapper: the ways to put repeated runs together are set for the whole task and would still read the bare letter, and the dictionary also gives the class in words. `frequency` and `categorical` count each letter, but they count every run on its own and ignore those ways, and inside `grouped` they give a table inside a table.

Still not known: whether the text equals that of `openai/simple-evals` character by character; whether the judges of the project accept a forced tool call; and how often they answer with more than the bare letter. The search for other graders was two web searches, and no full survey.

Links:

1. https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_evals/v0.30.0/src/inspect_evals/simpleqa/scorer.py
2. https://pypi.org/pypi/inspect-evals/json
3. https://github.com/UKGovernmentBEIS/inspect_evals/releases
4. https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_evals/v0.30.0/src/inspect_evals/simpleqa/grader_templates.py
5. https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_evals/v0.30.0/LICENSE
6. https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_evals/v0.30.0/NOTICE
7. https://raw.githubusercontent.com/openai/simple-evals/main/simpleqa_eval.py
8. https://github.com/openai/simple-evals
9. https://raw.githubusercontent.com/openai/simple-evals/main/LICENSE
10. https://github.com/UKGovernmentBEIS/inspect_evals/issues/2695
11. https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_evals/v0.30.0/src/inspect_evals/utils/scorers.py
12. https://raw.githubusercontent.com/Generality-Labs/inspect-evals-utils/main/src/inspect_evals_utils/scorers.py
13. https://github.com/UKGovernmentBEIS/inspect_evals/issues/2887
14. https://pypi.org/pypi/evalscope/json
15. https://github.com/modelscope/evalscope/releases
16. https://raw.githubusercontent.com/modelscope/evalscope/main/evalscope/benchmarks/simple_qa/simple_qa_adapter.py
17. https://pypi.org/pypi/autoevals/json
18. https://pypi.org/pypi/inspect-evals-utils/json
19. https://gist.github.com/tadamcz/27b929c0923a4c539b0655536cd220ea
20. https://raw.githubusercontent.com/braintrustdata/autoevals/main/LICENSE

---

# Part 2. Cohen's kappa for two judges

## Candidates

| Candidate | License | Maintainer, latest release | Use | Brings | Fit | Data out / cost |
|---|---|---|---|---|---|---|
| **`nltk`** 3.10.4 | Apache-2.0 | NLTK team, 2026-10-21; pushed 2026-12-23 | 14.8k stars | defusedxml, click, joblib (cloudpickle), regex, tqdm; no numpy or scipy required | Good, with three traps (below) | None / free |
| **`scikit-learn`** 1.10.0 | BSD-3-Clause | scikit-learn developers, 2026-12-09 | 68.7k stars | numpy, **scipy**, joblib, narwhals, threadpoolctl | Good; returns `nan` when undefined | None / free. scipy wheel license question (from the brief) |
| **`statsmodels`** 0.15.0 | BSD-3-Clause | statsmodels developers, 2026-08-27 | 11.8k stars | numpy, **scipy**, pandas, patsy, packaging, formulaic | Takes a square count table; no guard when expected agreement is 1 | None / free. Same scipy question |
| `pycm` 4.6 | MIT | 4.6 dated 2026-03-09 (changelog; upload date not seen) | unverified | numpy, art | Confusion-matrix library; `art` license not checked | None / free |
| `judgemetry` 0.1.0 | MIT | one release, 2026-07-28; anonymous "contributors"; **its GitHub link gave 404** | none shown | no core dependency | **Not mature** | - |

Out on license or dependencies: `agreement` 0.1.2 (GPLv3+), `disagree` 1.2.7 (MIT, needs scipy and pandas, 2022), `intrinsic-kappa` 0.1.2 (needs scipy), `irrCAC` and `krippendorff` (from the plan; not re-read).

I found no mature package for kappa that needs neither numpy nor scipy, apart from `nltk`. [search; mine]

## Answers

### 1. Class, methods, input, edge cases

File: `nltk/metrics/agreement.py` at tag `v3.10.4` (commit 5c41fc0) [tool; line numbers are estimates].

- Class `AnnotationTask(data=None, distance=binary_distance, missing_values=None)`. Method `kappa()` (about lines 357-363), which uses `kappa_pairwise` (346-355), `Ae_kappa` (336-344), `Ao` (237-250), `agr` (178-203), `_pairwise_average`, `_chance_corrected_agreement`.
- Input: triples `(coder, item, label)`, loaded by `load_array` (about lines 157-176).
- **Both raters gave the same one label for every item**: no division by zero. `_chance_corrected_agreement` sees expected close to 1; if observed is also close to 1 it **returns 1.0**, else it raises `ValueError`. The textbook value is undefined here. `scikit-learn` returns `nan` by default. This guard is new: issue #2940 (2022) was closed by pull request #3608, merged 2026-06-25.
- **A rater has no label for an item**:
  - By default `missing_values` is empty, so a `None` label is counted **as a third category**. [mine, from `load_array`]
  - With `missing_values=[None]`, or with no triple at all, that rater's row is absent while the item stays in the set. `agr` then calls `next()` on nothing. Expected result: an error (`RuntimeError`, because the `StopIteration` is raised inside a generator). Not a silent skip. [mine; untested]
  - So rows where either judge has no verdict must be **removed before** the call. The plan already counts these rows.
- **Items must be unique.** `nitems` is the count of distinct item ids. If one item id has several labels per rater (for example, repeated runs under one question id), the result is silently wrong. Issue #2302 (open, 2019; one report) shows kappa = 1.0159 for such data; a comment traces it to the repeated items. So the item id must be question plus run (plus fact number, if facts are compared). [tool; mine]
- More than 10,000 distinct labels raise an error. Not a concern.

### 2. What the import pulls in

[tool, files at `v3.10.4`]
- `import nltk.metrics.agreement` first runs `nltk/__init__.py`, which imports most of the package (collocations, classify, parse, tag, tokenize, stem, metrics and more).
- `numpy` is imported there in `try/except ImportError`. If it is installed (Inspect brings it), it **is** loaded, and `nltk.cluster` too.
- `nltk/__init__.py` does not import scipy, scikit-learn or matplotlib.
- `nltk/metrics/__init__.py` imports its sibling modules. `metrics/association.py` has `from scipy.stats import fisher_exact` in `try/except`, with a stub.
- `classify/scikitlearn.py` imports scikit-learn in `try`. `probability.py` imports matplotlib only inside plot methods.
- `agreement.py` itself imports only standard-library and `nltk` modules.
- So numpy, scipy are optional. I did not read every submodule.

### 3. Required packages of `nltk` 3.10.4

From `https://pypi.org/pypi/nltk/3.10.4/json`; `requires_python >=3.10`; license "Apache License, Version 2.0". [tool]

| Package | Version rule | Latest seen | Declared license | Requires in turn |
|---|---|---|---|---|
| defusedxml | none | 0.7.1, 2021-03-08 | "PSFL" (LICENSE file: Python Software Foundation License 2, that is PSF-2.0) | nothing |
| click | none | 8.5.1, 2026-11-06 | BSD-3-Clause | nothing declared in the summary seen; colorama on Windows unverified |
| joblib | none | 1.6.0, 2026-08-31 | BSD-3-Clause | **cloudpickle>=3.0** |
| cloudpickle | >=3.0 | 3.1.3, 2026-11-18 | BSD-3-Clause (LICENSE file read) | nothing |
| regex | >=2021.8.3 | 2026.12.25, 2026-12-25 | Apache-2.0 AND CNRI-Python | nothing |
| tqdm | none | 4.70.2, 2026-12-15 | MPL-2.0 AND MIT | colorama on Windows |

**None of the declared licenses is outside the list.** Notes:
- tqdm (MPL-2.0) and regex (CNRI-Python) are fine only as installed packages, not as copied text.
- joblib carries a copy of `loky` inside; its license was not read.
- The `nltk` README says the **documentation** is CC BY-NC-ND 3.0 and each corpus has its own terms. The code is Apache-2.0. Do not copy text from the docs, and download no corpus. [tool]
- This is a read of declared licenses and a few license files, **not** of what each wheel holds. The plan says to read each before install. `regex` likely holds tables made from Unicode data; its license file does not mention it (unverified).

### 4. Candidates

See the table. What each brings is listed there.

### 5. Is `kappa()` Cohen's kappa?

Yes, for two raters. [mine, from the code]
- `Ao`: sum over items of (1 - distance) / number of items. With the default `binary_distance` this is the plain share of agreement, po.
- `Ae_kappa`: for each label, (share for rater A) x (share for rater B), summed. This is pe with each rater's own shares. That is Cohen, not Scott's pi.
- Result (po - pe) / (1 - pe).
- `_pairwise_average` takes the mean over rater pairs. With two raters there is one pair, so no averaging happens. The docstring says "Cohen 1960".
- This holds only with unique items and both labels present for every item, and apart from the 1.0 returned in the constant case.

## Proposal for part 2 (my proposal, not a decision)

**Keep `nltk`, give each pair of verdicts its own item id, remove rows with a missing verdict before the call, and print "not defined" (not nltk's 1.0) when both judges used one single label for all rows, always next to the four counts.**

Tests worth having: a hand-worked 2x2 table; the constant case; a row with a missing verdict; two runs of one question.

Criticism of `nltk`: 291 open issues (includes pull requests); several edge-case faults in this module (#2302, #2940); a large package is loaded for one formula. The repo holds an issue (#3883) addressed to AI agents; it was not followed.

## What I could not find or verify (part 2)

- What the missing-label case really does (no code was run).
- Every `nltk` submodule import; which of click, regex, joblib, tqdm, defusedxml load at import.
- What is inside the wheels, on Linux or macOS.
- The license of `art` and of `loky`; stars of `pycm`.
- Security advisories of `nltk` 3.10.4 (not searched).
- Whether other small kappa packages exist: the search is not complete (`pyagree` and some others were not opened).

---

# Sources

All accessed 2026-12-26. "n.d." = no publication date seen.

| Source | Published / version | How read |
|---|---|---|
| https://github.com/openai/simple-evals and `/blob/main/LICENSE`, `README.md`, `simpleqa_eval.py` (raw) | main; last commit 2026-04-22 | tool |
| https://api.github.com/repos/openai/simple-evals/commits | live | tool |
| https://github.com/openai/simple-evals/issues/123 | 2026-09-26 | tool |
| https://github.com/UKGovernmentBEIS/inspect_evals , files under `src/inspect_evals/{simpleqa,coconot,xstest,abstention_bench}/`, `LICENSE`, `NOTICE`, `pyproject.toml` (main branch, not the release tag) | main, pushed 2026-12-24 | tool |
| https://api.github.com/repos/UKGovernmentBEIS/inspect_evals/releases | v0.30.0, 2026-11-23 | tool |
| https://github.com/UKGovernmentBEIS/inspect_evals/issues/2695 , `/issues/2887` | 2026-10-15, 2026-11-14 | tool |
| https://ukgovernmentbeis.github.io/inspect_evals/ and `/evals/failsafeqa/` | n.d. | tool |
| https://pypi.org/pypi/inspect-evals/0.30.0/json , `inspect-evals-utils/0.2.0/json` | 0.30.0: 2026-11-23 | tool |
| https://arxiv.org/html/2411.04368v1 (SimpleQA paper) | 2024-11-07 | tool |
| https://arxiv.org/html/2510.18368 (KoSimpleQA) | v2; page shows 2026-09-11 (date looks odd) | tool, first 100k characters |
| https://arxiv.org/html/2611.14661 | Nov 2026 | tool, first 100k characters |
| https://arxiv.org/html/2506.09038 (AbstentionBench) | June 2025 | tool, first 100k characters |
| https://github.com/facebookresearch/AbstentionBench , its `LICENSE` | pushed 2025-08-27 | tool |
| https://raw.githubusercontent.com/facebookresearch/CRAG/main/LICENSE | n.d. | tool |
| https://github.com/allenai/noncompliance (API), https://huggingface.co/datasets/allenai/coconot | pushed 2024-07-18; n.d. | tool |
| https://github.com/explodinggradients/ragas (API, `_answer_relevance.py`, `collections/answer_relevancy/util.py`), https://pypi.org/pypi/ragas/0.4.4/json | 0.4.4, 2026-11-14 | tool |
| https://github.com/langchain-ai/openevals (prompts folder) | n.d. | tool |
| Inspect 0.3.298 installed source: `scorer/_model.py` (full), `scorer/_metric.py` (lines 410-460), name searches | 0.3.298 | full / search of files |
| `test_documents/chosen_questions.jsonl`, line 40; `docs/tasks.md` plan | worktree | full |
| https://raw.githubusercontent.com/nltk/nltk/v3.10.4/ `nltk/metrics/agreement.py`, `__init__.py`, `metrics/__init__.py`, `metrics/association.py`, `classify/__init__.py`, `classify/scikitlearn.py`, `probability.py`, `internals.py`, `LICENSE.txt`, `README.md` | tag v3.10.4, 2026-10-21 | tool |
| https://api.github.com/repos/nltk/nltk , `/tags`, issue searches, `/issues/2302` and comments | issue 2302: 2019-05-20; 2940: 2022-01-30; 3608 merged 2026-06-25 | tool |
| https://pypi.org/pypi/ `nltk/3.10.4`, `joblib/1.6.0`, `cloudpickle`, `click/8.5.1`, `regex/2026.12.25`, `tqdm/4.70.2`, `defusedxml` `/json` | dates in the table | tool |
| License files: tqdm `LICENCE`, mrab-regex `LICENSE.txt`, defusedxml `LICENSE`, cloudpickle `LICENSE` | branch heads / v0.7.1 | tool |
| https://pypi.org/pypi/ `scikit-learn/1.10.0`, `statsmodels/0.15.0`, `pycm`, `judgemetry`, `agreement`, `disagree`, `intrinsic-kappa` `/json` | dates in the table | tool |
| scikit-learn `_classification.py` at 1.10.0; statsmodels `stats/inter_rater.py` at v0.15.0 | 2026-12-09; 2026-08-27 | tool |
