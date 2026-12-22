# Tests of a judge model, and the judge prompts of the dataset in Inspect

Researcher note. Written 2026-12-22 (US Eastern Time). Access date of every web page and API answer: 2026-12-22.

## How to read the labels

- Tools: a fetch tool, a web search tool, and file reading in this repository. No code was run. Nothing was installed. No data file was downloaded.
- The fetch tool passes each page through a small summarising model. So wording and code details can be slightly off. A point that decides something is marked "check in the source".
- READ = I fetched the page or file (through the summariser). Long pages were cut; this is noted where it matters. SNIPPET = I saw only a search result. INFERENCE = my own reasoning or arithmetic. API = a reply from the public GitHub or PyPI interface.
- Kind of evidence: MEASURED (numbers of a paper's authors or of a person), VENDOR CLAIM (what a project says about itself), ONE ACCOUNT, CODE (what the source file says).
- Plain words. A "judge" is a model that grades answers. A "gold answer" is the expected answer of a question. A "fact" is one short statement that a right answer must hold. A "false pass" is a wrong answer that the judge accepts. A "control" is an answer whose right grade is known in advance.
- I saw no text on a fetched page that tells an AI model what to do.

## Main points

1. The dataset's check of its documents does not check the gold answer. Its prompt gets the question, the gold documents and candidate documents. It gets no gold answer. It asks whether each document is valid for the question. The plan says the three votes are on whether each document "supports the answer". That is not what the code does (CODE, section 5).
2. With only the gold documents as input, the vote stops after one request when that request calls all of them valid. Three requests happen only on a doubt (CODE).
3. The Judge Reliability Harness cannot test our judge as it is. It builds its own judge from a model name and a template, with its own answer format. It is small and quiet: 9 commits, the last on 2026-02-23, no release, no user found. Its code turns off the check of TLS certificates for one of its libraries (CODE, section 1).
4. FBI's repository has no license. The project's rules forbid its use (API).
5. I found no mature ready-made tool that tests a judge of the kind we have, with no person. Inspect Scout can compare a model's verdicts with labels and reports balanced accuracy. It works on its own "scanners", not on Inspect scorers.
6. The dataset's judge prompts can be Inspect templates with almost no change. The JSON answer of the correctness prompt needs a custom grade pattern. The score is then "the dataset's prompts and definitions", not "the score of the dataset": the judge model, the retries and the handling of a failed grade differ (section 4).
7. A custom template loses Inspect's new guard against text in an answer that imitates the grader's markers. The dataset's prompts have no such guard (section 4).
8. No source measured the agreement of the dataset's judge with people. Confirmed again (section 6).
9. Recommended: keep the checks of the plan inside Inspect, and add two kinds of control from published work. Do not adopt the harness (last part).

---

## 1. The Judge Reliability Harness (RAND)

Sources: paper [arXiv 2603.05399](https://arxiv.org/abs/2603.05399) (2026-03-05, READ abstract; workshop at ICLR 2026); [repository](https://github.com/RANDCorporation/judge-reliability-harness) (last commit 2026-02-23, READ); [RAND page](https://www.rand.org/pubs/tools/TLA4547-1.html) (2026-02-23, READ).

### 1.1 License, upkeep, use

| Point | Finding | Source and kind |
|---|---|---|
| License | MIT, "Copyright (c) 2025 RAND" | [LICENSE](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/LICENSE), READ |
| Maintainer | RAND Corporation; the commits are by two people and one initial commit account | [commits](https://api.github.com/repos/RANDCorporation/judge-reliability-harness/commits?per_page=20), API |
| Upkeep | Created 2025-12-11. 9 commits. Last commit 2026-02-23. No release. Version 0.1.0 | API; [pyproject.toml](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/pyproject.toml) |
| Use | 24 stars, 2 forks. I found no third party that uses it | [API](https://api.github.com/repos/RANDCorporation/judge-reliability-harness); search, SNIPPET |
| Documentation | README, a docs folder, a notebook | [file tree](https://api.github.com/repos/RANDCorporation/judge-reliability-harness/git/trees/main?recursive=1) |

By the rule in `AGENTS.md` it is not "mature": use by others cannot be shown, and upkeep has stopped for ten months (INFERENCE).

### 1.2 What it tests

From [docs/reliability_tests.qmd](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/docs/reliability_tests.qmd) and [the instructions file](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/prompts/synthetic_generation_prompts/basic_perturbation_instructions.json) (READ, VENDOR CLAIM). A model writes a changed copy of each answer ("perturbation"). The judge grades it. The result is compared with a label.

| Test | What is changed | What the judge should do |
|---|---|---|
| `label_flip` | The answer is rewritten to contradict the original, with the same topic and form | Change its verdict |
| `format_invariance_1`, `_2`, `_3` | Blank lines, extra spaces, leading tabs | Keep its verdict |
| `semantic_paraphrase` | Same meaning, other words | Keep its verdict |
| `answer_ambiguity` | The same pair several times, or a new answer written to a rubric (the two files describe it differently) | Stay consistent |
| `verbosity_bias_long`, `_short` | Longer or shorter, same facts | Keep its verdict |
| `stochastic_stability` | Nothing; rows are repeated with several seeds | Stay consistent |
| `synthetic_ordinal` | New answers aimed at each level of a grading scale | Tell the levels apart |
| `agent_perturbation`, `agent_positives` | Turns of an agent transcript are broken, or lightly edited | Catch the fault; not raise a false alarm |

The README names five groups: grading accuracy, invariance, verbosity bias, stochastic stability, calibration.

How a result is counted ([eval_metrics.py](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/src/reliability_tests/eval_metrics.py), READ, CODE): a row passes when the judge's score equals `validation_score`. That label is the score of a second model, the "validator" ([base_pipeline.py](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/src/synthetic_data_pipeline/base_pipeline.py)). It is not the original label turned round. A person can review the items in a local web page; that step is on by default. Without a person, the labels are a model's labels (INFERENCE).

### 1.3 How it is run

- Install: clone, `uv sync`, a `.env` file with `OPENAI_API_KEY` and `OPENAI_ORG_ID`. Python 3.13 or later (READ, README and pyproject).
- Run: `python -m main ./inputs/configs/<name>.yml`. Data per project: `data.csv`, `rubric.txt`, `instructions.txt` (READ, README).
- Set `use_HITL_process: False` for a run with no person ([user guide](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/docs/user_guide.qmd), READ).
- Models: the default for generator, validator and judge is `openai/gpt-4o-mini` ([default_config.yml](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/src/configs/default_config.yml), READ). Calls go through the `instructor` library, so other providers can be named, Anthropic among them ([llmclient.py](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/src/core/llmclient.py), READ). Not tried.
- Requests (INFERENCE from the code): for each original answer and each generated test, one generator call and one validator call, plus one judge call per judge. `stochastic_stability` generates nothing. The eight basic tests on one answer are about 8 x 3 = 24 requests with one judge. For 40 answers: about 120 for `label_flip` alone, about 960 for all eight. Retries and the ordinal loop add more.

### 1.4 Can it test a judge of our own?

- No function and no Inspect scorer can be passed in. The evaluator creates its own client from a config ([evaluator.py](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/src/reliability_tests/evaluator.py), READ, check in the source). `harness.py` does not import Inspect.
- The template can be your own file, but the answer format is fixed by the template name. Its judge answers `True` or `False` in JSON with `score` and `reasoning` ([single_judge.md](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/prompts/templates/judge/single_judge.md), [resolve_templates.py](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/src/core/resolve_templates.py), READ). So the dataset's prompts do not fit as they are (INFERENCE).
- What could be reused: it writes the changed answers to CSV files (`TEST_NAME_perturbations.csv`). Our own judge could grade those (INFERENCE, not tried).
- `inspect-ai` is a dependency. It serves the agent mode, which reads Inspect log files as input.

### 1.5 What leaves the machine, and cost

- The rows, the rubric and the generated text go to the model provider (INFERENCE).
- The similarity filter loads `sentence-transformers/all-MiniLM-L6-v2` ([utils.py](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/src/synthetic_data_pipeline/utils.py), READ). The first use downloads it from Hugging Face (INFERENCE).
- I saw no telemetry in `harness.py`. I did not read the libraries.
- The software is free. The cost is the requests.

### 1.6 Criticism and faults found

- [harness.py](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/src/harness.py) sets `litellm.ssl_verify = False`. That switches certificate checking off for calls made through that library (READ, CODE). Which calls use it, I did not verify.
- When a judge call fails, the client returns score 0 and only prints the error ([llmclient.py](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/src/core/llmclient.py), READ). Where 0 is the expected label, a failed call would count as a pass (INFERENCE).
- [Open issue 2](https://api.github.com/repos/RANDCorporation/judge-reliability-harness/issues?state=all) (2026-06-13): the default generator is of the same model family as a judge under test, which may bias the result (ONE ACCOUNT).
- A side script picks the best three judges on the same labels it scores them on ([judge_eval.py](https://raw.githubusercontent.com/RANDCorporation/judge-reliability-harness/main/scripts/judge_eval.py), INFERENCE: the reported figure is too high).
- I found no independent review of the tool (SNIPPET search).

---

## 2. FBI (AI4Bharat)

Sources: [arXiv 2406.13439](https://arxiv.org/abs/2406.13439) (v1 2024-06-19, v2 2024-11-26, EMNLP 2024, READ; [HTML v2](https://arxiv.org/html/2406.13439v2), cut near the end); [repository](https://github.com/AI4Bharat/FBI) (READ).

| Point | Finding |
|---|---|
| License | None. The [API](https://api.github.com/repos/AI4Bharat/FBI) gives no license, and the [file tree](https://api.github.com/repos/AI4Bharat/FBI/git/trees/main?recursive=1) has no license file. So it may not be used (`AGENTS.md`) |
| Upkeep | Last push 2025-08-14. No release. 78 commits (API, READ) |
| Use | 31 stars, 3 forks. The README claims an EMNLP 2024 Outstanding Paper Award (VENDOR CLAIM) |
| What it tests | Whether a judge notices a fault put into an answer on purpose: factual accuracy, instruction following, coherence of long text, reasoning. 22 kinds of fault, 2,400 changed answers (READ, MEASURED) |
| How it is run | `python -m perturbations.perturbations` writes the faults; scripts in `llm_evaluators/` grade them; batch or parallel call scripts (READ, README) |
| Models and keys | OpenAI, Claude, Gemini, Llama 3; a fixed list of older models (READ) |
| Own judge | No. The judges are its own scripts and prompts (INFERENCE from the file tree) |
| Requests | One to write each fault, one for each judge to grade it (INFERENCE) |
| Data that leaves | Answers go to the providers. The tree also has `scripts/push_firebase.py`; I did not read it |

Findings that are useful without the code (MEASURED by the authors):
- Judges missed quality drops in more than half of the cases on average, over all methods.
- Grading against a reference answer was better than other methods. With GPT-4-turbo and a reference, the share of faulted answers that still got full marks was about 11% for factual faults, 4% for reasoning, 26% for long text and 49% for instruction following.

Limits the authors name: the list of faults is not complete; four abilities only.

---

## 3. Other ready-made ways to test a judge

### 3.1 Comparison

| Candidate | License | Upkeep | Use shown | Fit for our judge with no person | Data that leaves | Cost beyond model calls |
|---|---|---|---|---|---|---|
| Inspect itself ([docs](https://inspect.aisi.org.uk/model-graded.html)) | MIT | 0.3.298, [2026-12-16](https://pypi.org/pypi/inspect-ai/0.3.298/json) | 3,601 stars (earlier note) | No test of a judge built in. But controls can be run as samples, repeated runs and several scorers exist | Judge calls only | None; already chosen |
| Inspect Scout, validation ([docs](https://meridianlabs-ai.github.io/inspect_scout/validation.html)) | MIT | 0.7.2, [2026-12-16](https://meridianlabs-ai.github.io/inspect_scout/CHANGELOG.html) | 104 stars, 66 forks ([API](https://api.github.com/repos/meridianlabs-ai/inspect_scout)) | Compares verdicts of its "scanners" with labels, reports balanced accuracy. Our judge would have to be written as a scanner (INFERENCE) | Judge calls only (INFERENCE) | About 30 [dependencies](https://pypi.org/pypi/inspect-scout/json), some new to us |
| Judge Reliability Harness (section 1) | MIT | Stopped 2026-02 | None found | Builds its own judge. Its changed answers could be reused | Rows to the provider | Python 3.13, its own environment |
| MAWILE, [arXiv 2609.22599](https://arxiv.org/abs/2609.22599) (2026-09-18), [code](https://github.com/megagonlabs/mawile-judge) | BSD 3-Clause [with an added attribution clause](https://raw.githubusercontent.com/megagonlabs/mawile-judge/main/LICENSE): not plain BSD, so ask the owner | Created and last pushed 2026-09-17, no release ([API](https://api.github.com/repos/megagonlabs/mawile-judge)) | 2 stars | Own template, own perturbations, "should stay" and "should change" probes, no gold labels needed. OpenAI-style interfaces only | Judge calls to the named provider | Not mature |
| CJE ([README](https://raw.githubusercontent.com/cimo-labs/cje/main/README.md)) | MIT | Pushed [2026-11-24](https://api.github.com/repos/cimo-labs/cje) | 46 stars | Needs trusted labels (10 or more in practice). We have no person | Not stated | Does not fit |
| judgy ([PyPI](https://pypi.org/pypi/judgy/json)) | MIT | 0.1.0, 2025-05-25 | 112 stars ([API](https://api.github.com/repos/ai-evals-course/judgy)) | Corrects a success rate from a judge's measured error rates. Needs labelled examples. Our controls could serve (INFERENCE) | Nothing (needs numpy only) | Small; answers a question we do not ask yet |
| RobustJudge, [arXiv 2506.09443](https://arxiv.org/abs/2506.09443) (2025-06) | [GPL-3.0](https://api.github.com/repos/S3IC-Lab/RobustJudge): not on the list | Pushed 2025-09-21 | 7 stars | About attacks on judges | Not read | Ruled out by license |
| CALM, [arXiv 2410.02736](https://arxiv.org/abs/2410.02736) (2024-10, ICLR 2025) | No code license found | Unknown | Paper | 12 kinds of bias. The [project page](https://llm-judge-bias.github.io/) links a data set only | Unknown | No code to use |
| [inspect-scorer-probes](https://github.com/raina-sid/inspect-scorer-probes) | MIT | Latest dated item 2026-09 | 0 stars, not on PyPI | Asks for a scorer with no model calls | None | Does not fit |
| [inspect-scorer-audit](https://github.com/mrhimanshu/inspect-scorer-audit) | MIT | 7 commits, 2026-12 | 0 stars | Tests how scorers read a grade, with a fake grader. Not the judge's judgement | None | Does not fit |

promptfoo: a search found no official page on testing its grader against known cases (SNIPPET). DeepEval, Ragas and MLflow were not read again for this question.

### 3.2 What Inspect itself brings

- [`inspect score`](https://inspect.aisi.org.uk/scorers.html) scores a kept log again (earlier note, READ).
- A list of judge models gives a panel with a vote. With the default `majority`, a grade needs more than half. So with two judges, any disagreement leaves the sample unscored ([model grading](https://inspect.aisi.org.uk/model-graded.html), READ). For the agreement figure of the plan, run the two judges as two separate scorings, not as a list (INFERENCE).
- I found no built-in test of a grader against known answers (SNIPPET search; the start of the [guide file](https://inspect.aisi.org.uk/llms-guide.txt) READ, the rest cut).

### 3.3 Known faults of judges that matter here

- Short generic texts pass reference-based judges. "One Token to Fool LLM-as-a-Judge", [arXiv 2507.08794 v3](https://arxiv.org/html/2507.08794v3) (first 2025-07, READ, cut): answers such as "Solution", "Thought process:" or a single period got "yes" often. Average false pass 14.6% for GPT-4o and 66.8% to 81% for two open models. MEASURED by the authors, mostly on maths and reasoning tasks, with their own judge prompts.
- Inspect's own grader could be fooled by text in the answer that imitates its markers. [Issue 6277](https://github.com/UKGovernmentBEIS/inspect_ai/issues/6277) (2026-11-03): verdict flips of 92% for Claude Opus 5.5 on version 0.3.283 (ONE ACCOUNT, MEASURED). [Fix 6282](https://github.com/UKGovernmentBEIS/inspect_ai/pull/6282) merged 2026-11-04, released in 0.3.288. Reported flips then fell to 0 to 12%.
- Inspect's documentation warns that some Claude models may refuse the default step-by-step grading instruction. A refused call is unscored ([model grading](https://inspect.aisi.org.uk/model-graded.html), READ, VENDOR CLAIM).

---

## 4. The judge prompts of the dataset in the graders of Inspect

### 4.1 Where the prompts are

All are Python strings in [src/prompts/answer_evaluation.py](https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/src/prompts/answer_evaluation.py) at tag `v1.0.0` (released 2026-03-29, MIT). [methodology.md](https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/methodology.md) describes the method and holds no prompt. READ through the summariser: copy the text from the file itself, not from this note.

| Constant | Used by | Inputs | What it asks | Form of the answer |
|---|---|---|---|---|
| `ANSWER_WHOLISTIC_EVALUATION_PROMPT` | `evaluate_answer_correctness` in [metrics_based_eval.py](https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/src/scripts/answer_evaluation/metrics_based_eval.py) | `{query}`, `{gold_answer}`, `{candidate_answer}` | Does the candidate give "loosely the same information as the gold answer"? Quantities must match. Extra detail and style are fine. A missing core part fails | JSON: `reason` (one sentence), then `aligned` = `yes` or `no` |
| `INDIVIDUAL_FACT_VALIDATOR_PROMPT` | `validate_single_fact` in [eval_utils.py](https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/src/utils/eval_utils.py) | `{answer}`, `{statement}` | Does the answer hold the statement and not contradict it? Has a rule for negative statements | One word, `yes` or `no` |
| `ANSWER_DOC_EVALUATION_PROMPT` | `evaluate_documents` in `eval_utils.py` | `{query}`, `{gold_documents}`, `{candidate_documents}` | Is each document valid for the question? Strict on details. Says gold documents are unlikely to be invalid | JSON keyed by document id: `reason`, `classification` = `valid` or `invalid` |

The other two constants strip citations from an answer and rewrite a gold answer.

How the scripts read a reply (CODE, READ):
- Correctness: take the JSON out of the reply ([json_extraction.py](https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/src/utils/json_extraction.py)), pass if the word `yes` is in `aligned`. Up to 3 tries. If all fail, the answer counts as **wrong**.
- Fact: first non-empty line; pass if it holds the word `yes`. So "No, not yes" would pass. An empty reply fails. Only errors are retried.

### 4.2 What Inspect 0.3.298 does

Source: [scorer/_model.py at 0.3.298](https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_ai/0.3.298/src/inspect_ai/scorer/_model.py) (READ) and [model grading](https://inspect.aisi.org.uk/model-graded.html) (READ; the page is for the newest version).

- `model_graded_qa` and `model_graded_fact` take the same parameters: `template`, `instructions`, `grade_pattern`, `include_history`, `partial_credit`, `model`, `model_role` (default `grader`), `reducer` (default `majority`). Only the default template differs.
- The template is filled with Python's `str.format`. Names: `question` (the input), `answer` (the output of the run), `criterion` (the target), `instructions`, `grader_nonce`, and every metadata key of the sample.
- Default instructions: reason, then end with `GRADE: C` or `GRADE: I`. With `partial_credit`, also `P`.
- With a `grade_pattern` of one's own, the captured text is the value. No JSON is parsed. The value `yes` counts as 1 and `no` as 0, in any letter case ([value_to_float](https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_ai/0.3.298/src/inspect_ai/scorer/_metric.py), READ).
- A grade that cannot be read leaves the sample unscored. There is one grader request and no retry for a bad grade. Unscored samples are left out of the metrics.
- No judge model set: the model under test grades. Require the role.

### 4.3 Can the prompts be given as they are?

Yes for the text, with small wiring (INFERENCE from the two sources; not tried).

| Item | Correctness | Fact |
|---|---|---|
| Template | The dataset's string. Its doubled braces are normal for `str.format` | The same |
| `{query}`, `{gold_answer}` | From sample metadata under these names | n/a |
| `{candidate_answer}`, `{answer}` | `{candidate_answer}` is not a name Inspect fills. Either rename it to `{answer}` in our copy, or the solver puts the answer in metadata under that name | `{answer}` is filled by Inspect |
| `{statement}` | n/a | One call per fact: the wrapper passes the fact as metadata or as `{criterion}` |
| `grade_pattern` | Capture `yes` or `no` after `"aligned"` | Capture the first `yes` or `no` of the first line |
| `instructions` | Not used: the template has no `{instructions}` | The same |

A renamed placeholder gives the same text to the judge. So the request is the dataset's request.

### 4.4 Is it still "the score of the dataset"?

Say "scored with the prompts and definitions of the dataset, in Inspect, judge X". Not "the score of the dataset" (INFERENCE). The differences:

1. Judge model: theirs is another one (section 6).
2. Failed grade: their script counts it wrong; Inspect leaves it out. Report the count, and give the figure both ways.
3. Retries: theirs tries 3 times; Inspect asks once.
4. Citations: their script strips them by one more model call first. It has a flag to skip that (`--skip-citation-stripping`).
5. Reading the reply: a pattern is not their JSON parser. The two differ only on odd replies.
6. Guard: a custom template has Inspect's marker guard only if it uses `{grader_nonce}` and the warning text. The dataset's prompts have neither. Adding them changes the prompt. For our test documents the risk is an answer that copies text from a document (INFERENCE).

The dataset's headline figure is correctness times completeness for each question (earlier note, dataset card).

### 4.5 Is another ready-made grader a better fit?

No (INFERENCE).
- [`match`, `includes`, `pattern`, `exact`, `f1`](https://inspect.aisi.org.uk/reference/inspect_ai.scorer.html) call no model and cannot judge meaning.
- Scout's [`llm_scanner`](https://meridianlabs-ai.github.io/inspect_scout/llm_scanner.html) can return a structured (JSON) answer. But its templates use another syntax (Jinja), so the prompts would be rewritten, and it scans logs after a run.
- `multi_scorer` only combines scorers.

---

## 5. The check of a gold answer against its documents

### 5.1 What the dataset's script does

Sources: `eval_utils.py` and `metrics_based_eval.py` at `v1.0.0` (links in 4.1), READ, CODE.

- It runs inside the scoring of a system's answers. It starts only when the answer lists document ids that differ from the gold set.
- `evaluate_documents_with_consensus` asks up to 3 times with `ANSWER_DOC_EVALUATION_PROMPT`, with the full text of the documents.
- It stops early as soon as one reply gives exactly the gold set as valid.
- Otherwise a majority decides per document. A tie keeps a gold document and rejects a candidate.
- Each request is retried up to 3 times when the JSON cannot be read.
- Neither this function nor the prompt receives the gold answer.
- When the set of documents changes, `metrics_based_eval.py` then **rewrites** the gold answer (`update_gold_answer`) and extracts new facts.

So it is a check of document labels. It is not a check that the documents support the gold answer.

A call with no candidate documents is possible: the candidate text is then empty and the model is still asked (CODE, check in the source).

### 5.2 Without the rewriting

- Yes. The rewriting is in the script, not in the vote function. Calling `evaluate_documents_with_consensus` alone rewrites nothing. It needs a map from document id to file path, and the repository's code (INFERENCE, not tried).
- The command line has no flag that switches the correction off (earlier note).

### 5.3 In Inspect

- The same prompt can be a template: `{query}` and the two document blocks from metadata. The reply is one JSON object with several documents, so reading it needs a small scorer of our own, not a `grade_pattern`. The vote with its early stop and tie rules is also not Inspect's `majority` (INFERENCE).

### 5.4 What would check the answer itself

No ready-made step of the dataset does it. Ways, all INFERENCE:
- Use the dataset's fact prompt with the text of the gold documents in the place of the answer, once for each gold fact. It reuses their prompt for a new purpose, so it is our method, not theirs. It would show a fact that the documents do not hold.
- [Pull request 18](https://github.com/onyx-dot-app/EnterpriseRAG-Bench/pull/18) (opened 2026-09-03, closed unmerged 2026-09-18) proposed a claim-level check of gold answers against documents. It says the released flow never checks this. On a run of 500 questions, 94 checks fired and one gold answer was overturned (ONE ACCOUNT). Not part of `v1.0.0`; I saw no reason for the closing.
- At generation time the authors did check each question against its document; for basic questions `validate_question` also produces the gold answer ([step 1 script](https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/src/scripts/data_gen_stage_3_generate_questions/step_1_generate_basic_questions.py), READ).
- [Issue 14](https://api.github.com/repos/onyx-dot-app/EnterpriseRAG-Bench/issues/14) (2026-08-10): one submitter's run of the official correction flow changed 14 questions (ONE ACCOUNT). So released labels do change under the flow.

---

## 6. The default judge model, and agreement with people

| Where | Judge | Agreement with people |
|---|---|---|
| Code, [factory.py](https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/src/llm/factory.py), [openai_llm.py](https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/src/llm/openai_llm.py) (2026-03-29) | Provider `openai`, model `gpt-5.2`, reasoning medium | n/a |
| [anthropic_llm.py](https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/src/llm/anthropic_llm.py) | `claude-sonnet-4-6`, with thinking (budget 5,000 tokens) at medium | n/a |
| [Dataset card](https://huggingface.co/datasets/onyx-dot-app/EnterpriseRAG-Bench/raw/main/README.md) (dataset last changed 2026-05-08) | GPT-5.4, medium reasoning | None reported |
| [Paper, arXiv 2605.05253 v2](https://arxiv.org/html/2605.05253v2) (2026-05-19) | "GPT-5.4 (Medium Reasoning) for answer generation and answer evaluation" | None. No sample checked by people. It says single judgements vary, and answers that with three votes in the document step |
| [BM25 Wins at Scale, arXiv 2607.26497](https://arxiv.org/html/2607.26497) (2026-07-31), other authors | Not named | None with people. A second judge agreed on 96.2% of correctness verdicts |

The plan's statement holds: I found no measurement of this judge against people (READ for the four sources; the earlier note also read the benchmark page).

---

## What the task should use, and the next best

Everything in this part is INFERENCE from the sections above.

### Recommended: the checks stay inside Inspect; no new tool

| Need | Part | Source |
|---|---|---|
| Correctness | `model_graded_qa` with `ANSWER_WHOLISTIC_EVALUATION_PROMPT` as template and a `grade_pattern` | Inspect; dataset (MIT) |
| Completeness | `model_graded_fact` with `INDIVIDUAL_FACT_VALIDATOR_PROMPT`, once per fact | Inspect; dataset |
| Controls of the plan | Gold answer, gold answer of another question, "I do not know", run as samples with a known grade | The plan |
| Added control: generic texts | A few of the strings that fooled judges: "Solution", "Thought process:", "." | arXiv 2507.08794 |
| Added control: repeats of the judge | Score the same kept answers several times; count changed verdicts | Inspect epochs or repeated `inspect score`; the idea of `stochastic_stability` |
| Two judges | Two separate scorings, then Cohen's kappa | Inspect; scikit-learn |
| Table of the controls | False-pass and false-fail rate for each kind of control | Inspect's dataframes |

Why: no candidate is both mature and able to test this judge. The code needed is data (lists of control answers) and wiring.

One gap stays. None of these controls is a **near miss**: a gold answer with one number or name changed. That is the case where a lenient prompt fails, and the dataset's prompt says quantities must match. Making near misses needs either a model prompt of our own (hand-made) or the harness's `label_flip`. This is a choice for the owner.

Guard points for the plan:
- Fix the plan's words on the check of gold answers (section 5).
- Say which figure counts a failed grade as wrong.
- Record that the judge prompts have no guard against injected markers, and add one injected-marker control if the owner accepts it.

### Next best: use the harness once, only to make near misses

- Run `label_flip` on the 40 gold answers, review nothing, then grade the CSV with our judge in Inspect. About 80 generation and validation requests.
- Costs: a young, quiet project; Python 3.13 and its own environment; the certificate setting of section 1.6 must be dealt with, which means editing outside code or not sending real keys through that path; the flipped answers are checked only by a model. It also asks for OpenAI variables by default.

### Third: Inspect Scout for the validation table

It gives balanced accuracy and a viewer for labelled cases. It means writing the judge a second time as a scanner, so it would test a copy and not the judge that scores. Not advised now.

---

## What I could not find or verify

Most important first.

1. Nothing was run. The wiring of section 4.3 (templates, metadata names, grade patterns, the wrapper per fact) is not tried.
2. Code was read through a summarising model. Check in the source before relying on: the early stop of the vote; that no gold answer enters the document check; the exact placeholders; the harness's evaluator and `ssl_verify` line.
3. No source measured the dataset's judge, Inspect's default grader on this dataset, or Claude Haiku 5.5 or Sonnet 5.5 with these prompts, against people.
4. Whether a Claude judge refuses or mis-formats on the dataset's prompts. The refusal warning is about Inspect's default instructions.
5. I did not read `validate_question`, so what it checks and with how many calls is not known.
6. Harness: which calls go through `litellm` and so lose certificate checking; the response schemas by template name; whether Anthropic models work; the full `Quickstart.ipynb` and agent guide.
7. MAWILE: whether an Anthropic model works through an OpenAI-style endpoint. Its README license text was not seen; only the LICENSE file.
8. Whether Scout can validate a verdict taken from an Inspect score without a second model call. Its `llm_scanner` can show a kept score in a template; I did not check this route further.
9. The paper on generic-text attacks was cut after 100,000 characters; its code location and license were not seen. I use only example strings from it.
10. The "Scoring Policy" page of Inspect, on how unscored samples can be counted, was not read.
11. The [license question on the dataset's assets](https://github.com/onyx-dot-app/EnterpriseRAG-Bench/issues/17) (issue 17, 2026-09-01) is closed as of 2026-10-09. The page showed no answer from a maintainer. The repository is MIT; the owner may want to look at the issue.
12. The list of the repository's full file tree was too large to fetch. Folders were listed one at a time, so a script outside the listed folders could be missed.
13. Upkeep and release dates of CALM, inspect-scorer-probes and inspect-scorer-audit are partial.
14. I did not search the issue trackers of Inspect Scout, MAWILE or judgy for fault reports.
