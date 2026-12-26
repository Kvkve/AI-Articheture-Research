# The pieces of Inspect 0.3.298 that the build of task 5 uses

Date of the research and access date of every link: 2026-12-26.
Researcher note. Nothing was installed, run or tested. Every statement about
behaviour is what the code says on paper, not a measurement.

## How to read the marks

| Mark | Meaning |
|---|---|
| [code] | I read the lines in the installed source of `inspect-ai` 0.3.298 (published 2026-12-16). I read the parts named, not every file in full. |
| [page] | A web page or API answer that I got through a fetch tool that summarizes. I did not read the page word for word. |
| [search] | I saw only a search result summary. Treat as unverified. |
| [trial] | Taken from `inspect_answer_check_trial.md` (2026-12-24). Not checked again. |
| [inference] | My own conclusion. Not tried. |

Kind of evidence: [code] is the source itself. Statements from package pages are
the maker's own claims (vendor claim). Issues are one person's report. There is
no measured data of my own in this note.

Source links have the form `SRC/<path>`, where `SRC` is
https://github.com/UKGovernmentBEIS/inspect_ai/blob/0.3.298/src/inspect_ai
(the tag `0.3.298` resolves; I fetched one file through it [page]). Release
date of 0.3.298: 2026-12-16 (https://pypi.org/pypi/inspect-ai/0.3.298/json,
[page]). License: MIT (same page). The change log lists no version newer than
0.3.298 (first 100,000 characters read, [page]).

## Summary

| Need | Piece | Read in | Verdict |
|---|---|---|---|
| A. Dataset | `json_dataset`, `FieldSpec`; `--limit`, `--sample-id`; `Dataset.filter` | [code] | ready-made (a filter on metadata needs a few lines) |
| B. Solver for outside code | `@solver`, `ModelOutput.from_content`, `state.metadata`, `store_as`, `transcript().info`, time limits, `fail_on_error` | [code] | ready-made with a small wrapper |
| C. Tokens of an outside model into usage | none public | [code] | nothing ready-made |
| D. Correctness | `model_graded_qa(model=get_model(..., config=GenerateConfig(...)))` or a model role | [code], [trial] | ready-made |
| E. Completeness, one request for each fact | none; wrap `model_graded_fact` | [code] | nothing ready-made (small wrapper) |
| F. Document recall | none; custom `@scorer` | [code], [search] | nothing ready-made (small scorer) |
| G. Sums for each category | `grouped` | [code] | ready-made |
| H. Repeated runs | `Epochs`, `at_least`, `max`, `pass_at`, `pass_k` | [code] | ready-made (read the meaning first) |
| I. Score a kept log again | `inspect score`, `score()` | [code] | ready-made |
| J. Agreement of two judges | `krippendorff_alpha` (one scoring pass only); no Cohen's kappa | [code] | ready-made for alpha; nothing ready-made for kappa (use `scikit-learn`) |
| K. Controls | a solver that sets the output | [code], [trial] | ready-made with a small wrapper |
| L. Same answers scored several times | repeated `score()` or epochs; no count of changed verdicts | [code] | ready-made with a small wrapper |
| M. Tables and comparison of two runs | `samples_df`; no comparison in Inspect | [code], [page] | tables ready-made; comparison nothing ready-made in Inspect |
| N. What a log says about its run | git commit, packages, `metadata`, `-T` | [code] | ready-made (the project adds SDK and runtime versions) |
| O. Judge settings, Anthropic | `GenerateConfig` | [code] | ready-made, with two surprises |
| P. Cost of the judges | `--model-cost-config` | [code] | ready-made |
| Q. `cascade`, `majority` | both exist | [code] | ready-made |

## Traps to settle in the plan of the build

1. `pass_at(1)` and `pass_k(1)` are the plain mean, not "at least once" (H).
2. A sample that hits its time limit is still scored, and scoring has its own limit of half the time limit (B).
3. `claude-sonnet-5-6` is not in the model list of 0.3.298 (O, P).
4. A judge on Anthropic gets no temperature, even if one is set (O, L).
5. `samples_df()` without `full=True` drops metadata values over about 1,000 characters (M).
6. `inspect score` asks questions on the keyboard unless the options are given (I).
7. `krippendorff_alpha` cannot read two scores that were added in two runs (J).

## A. The questions as a dataset

`from inspect_ai.dataset import json_dataset, FieldSpec, Sample` [code]
(`SRC/dataset/_sources/json.py`, `SRC/dataset/_dataset.py`).

`json_dataset(json_file, sample_fields: FieldSpec | RecordToSample | None = None, auto_id=False, shuffle=False, seed=None, shuffle_choices=None, limit=None, encoding="utf-8", name=None, fs_options=None, **reader_kwargs)`.
A `.jsonl` name is read line by line.

```python
dataset = json_dataset(path, FieldSpec(
    input="question", target="gold_answer", id="question_id",
    metadata=["answer_facts", "expected_doc_ids", "question_type",
              "source_types", "project"]))
```

- A list of metadata names uses `record.get(name)`: a missing field becomes `None` with no error [code] (`SRC/dataset/_util.py`).
- A function `record -> Sample | list[Sample]` can replace `FieldSpec` (`RecordToSample`) [code].
- By limit: `inspect eval ... --limit 10` or `--limit 3-8`; the `limit=` of `json_dataset` is applied after shuffle [code].
- By ids: `--sample-id a,b`. Ids can hold wildcards. `--sample-id` and `--limit` cannot be used together. An unknown id gives a warning; no match at all is an error [code] (`SRC/_eval/task/util.py`).
- By metadata: I found no command option. Use `dataset.filter(lambda s: s.metadata["question_type"] in wanted)` in the task and pass `wanted` with `-T` [code for `filter`; inference for "no option"].

## B. A solver that calls code outside Inspect

```python
@solver
def agent_solver():
    async def solve(state, generate):          # generate is not called
        ... call Agent.start_conversation / begin_answer ...
        state.output = ModelOutput.from_content(model_name, answer_text)
        state.metadata["tool_calls"] = [...]   # or state.store_as(MyRecord)
        transcript().info({...})               # from inspect_ai.log import transcript
        return state
```

Where data goes [code]:

| Place | Log | Viewer | `samples_df` |
|---|---|---|---|
| `state.output` (`ModelOutput.from_content(model, content, stop_reason="stop")`, `SRC/model/_model_output.py`) | yes | answer shown | the graders read it |
| `state.messages` (append a `ChatMessageAssistant`) | yes | Messages tab | `message_count`; full text needs the `SampleMessages` columns |
| `state.metadata[...]` | yes, as sample metadata | Metadata tab [page: https://inspect.aisi.org.uk/log-viewer.html, undated] | `metadata_*` columns (see M for the size limit) |
| `state.store` / `store_as(StoreModel)` | yes | Metadata tab, by the page above [inference] | not a default column; a `SampleColumn(path="store", full=True)` should work [inference] |
| `transcript().info(data)` | yes, an `InfoEvent` | in the event list [inference] | through `events_df` |
| score `metadata` | yes | Scoring tab | columns with `SampleScores` |

- The metadata page text is a vendor claim. I did not open the viewer.
- Do not put the agent's answer only in `messages`. The graders read `state.output` [code].
- `ReportedToolCall` of the product holds name, arguments and success, but no results. So "documents that a search gave back" and "documents that were read" cannot come from the report alone. The tools (or the solver's own test tool) must record them [inference from `backend/app/agent.py`].

Errors [code] (`SRC/_eval/task/run.py`, function `handle_error`):

- An exception in the solver is stored in the sample's `error` field.
- `--retry-on-error N` runs the sample again. That is a new conversation and a new cost [inference].
- `--fail-on-error` sets how many errors stop the run. A value between 0 and 1 is a share; above 1 a count. By default any error fails the run. `--no-fail-on-error` keeps going. In the trial one error stopped the run and the exit code was still 0 [trial].
- `--score-on-error` scores a failed sample anyway.

Time limits [code]:

- `--time-limit` (seconds of wall time) and `--working-limit` (wall time less the waiting that Inspect knows about). For an outside agent the two are likely about the same [inference]. `total_time` and `working_time` are in the log and tables.
- A time limit is recorded as `limit`, not as `error`. The sample is **still scored**, so a half answer goes to the judge. The solver should save its partial data as it goes, and the plan should say how a cut answer is counted.
- Scoring runs under its own limit of `time_limit / 2`. The code comment says a timeout there is an ordinary sample error. With many judge requests in turn (completeness), a short time limit can fail the scoring. Set the limit generously, or run the fact requests at once.

One at a time: `--max-samples 1`. The command help says the default is "all samples in parallel", while the code derives the default from the connection settings [code]. Set it explicitly.

## C. Tokens of a model that Inspect did not call

- No public function records such usage. `record_and_check_model_usage` in `SRC/model/_model.py` is private and not exported. `record_model_usage` in `SRC/util/_limit.py` is not exported from `inspect_ai.util` and counts against limits [code].
- So the agent's tokens stay in sample metadata (or store). `--model-cost-config` does not see them [inference]. The plan already prices them with `genai-prices`.
- One public way exists in theory: register the agent as a model provider (`@modelapi`) so that its usage enters `model_usage` [inference, not tried]. It hides many requests behind one "model call" and changes the design. I do not suggest it.
- Note for any mix of the two: in Inspect's price formula the cache tokens are priced apart from `input_tokens` [code] (`compute_model_cost`). The product's report counts them inside `input`.

## D. Correctness

`model_graded_qa(template=None, instructions=None, grade_pattern=None, include_history=False, partial_credit=False, model=None, model_role="grader", reducer="majority")` [code] (`SRC/scorer/_model.py`). Templates and pattern: taken from [trial].

```python
judge = get_model("anthropic/claude-sonnet-5-6",
                  config=GenerateConfig(max_retries=3, max_connections=4))
model_graded_qa(template=..., grade_pattern=..., model=judge)
```

- `model=` wins over `model_role`. Or leave `model` out and pass `--model-role grader=anthropic/...` [code]. If the role is not set, the scorer falls back to the model under test; with `--model none` that would fail [inference]. So always bind the judge.
- One request. No second try on a bad grade. No match: unscored, with reason `grader_failed` [code].
- Two judges in one task: `Task(scorer=[correctness_main(), correctness_second()])`, two factories with their own `@scorer` names. In 0.3.298 `Task(scorer=...)` takes a list, not a dict [code] (`SRC/scorer/_scorers.py`). Two scorers of the same name get `name` and `name1` [code] (`unique_scorer_name`).
- A list `model=[a, b]` gives one reduced score, and two judges who differ give "unscored" (majority). The votes are kept in the metadata [code].
- Two passes: see I.

## E. Completeness

No ready-made piece scores one answer against each item of a list.

- A `Target` with several items is joined with new lines into one `criterion`, and sent as **one** request [code].
- `multi_scorer(scorers, reducer)` gives every sub-scorer the same target. It does not walk a list of facts [code] (`SRC/scorer/_multi.py`).
- I saw no per-item grader in `inspect_ai/scorer/` by its module names and searches [code].

Smallest wrapper [inference, not run]:

```python
@scorer(metrics=[mean(), grouped(mean(), "question_type")])
def completeness(judge: str):
    grade = model_graded_fact(template=FACT_TEMPLATE, grade_pattern=PATTERN,
                              model=get_model(judge))
    async def score(state, target):
        facts = state.metadata["answer_facts"]
        results = await collect(*(grade(state, Target(f)) for f in facts))
        ...   # value = share of "yes"; keep each verdict in metadata
        return Score(value=share, metadata={"facts": [...]})
    return score
```

- `collect` is `inspect_ai.util.collect`; it runs the calls at once [code].
- The dataset's fact prompt names its field in its own way. In the wrapper the fact arrives as `{criterion}`, so either that one placeholder is renamed in the copied prompt, or a copy of the state gets the fact in its metadata. Do not change `state.metadata` while calls run at once [inference].
- Decide how an unscored fact counts. `mean` over the verdicts would drop it; the dataset counts it as "no" (by my reading of the plan) [inference].
- `model=get_model(judge)` fixes the judge in the log header. For rescoring, a factory argument (`-S judge=...`) or a model role is easier.

Pattern in `inspect_evals` (MIT, copyright UK AI Security Institute, https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_evals/main/LICENSE [page]; 0.30.0 uploaded 2026-11-23, needs `inspect_ai>=0.3.285`, https://pypi.org/pypi/inspect-evals/json [page]): the HealthBench scorer makes one judge request for each rubric item, one after another, up to 3 tries each, and counts a grade that fails as "not met" (https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_evals/main/src/inspect_evals/healthbench/scorer.py, `main` branch, undated [page, summarized]). It is tied to HealthBench points and templates. It is a pattern, not a part to import.

## F. Document recall

- No set recall or precision scorer in `inspect_ai`. `f1()` compares words of two texts, not sets of ids [code] (`SRC/scorer/_classification.py`).
- In `inspect_evals` a web search found none [search]. I did not search that repository file by file.

```python
@scorer(metrics=[mean(), grouped(mean(), "question_type")])
def document_recall():
    async def score(state, target):
        expected = set(state.metadata["expected_doc_ids"] or [])
        if not expected:
            return Score.unscored()
        found = expected & set(state.metadata.get("read_doc_ids", []))
        return Score(value=len(found) / len(expected))
    return score
```

Libraries, if the project does not want its own formula:

| Library | License | Maintainer | Latest release | Brings | Fit |
|---|---|---|---|---|---|
| `pytrec-eval-terrier` | MIT | Terrier team | 0.5.11, 2026-10-16 | numpy, scipy | TREC measures, set recall among them [unverified] |
| `ir-measures` | Apache-2.0 | S. MacAvaney, C. Macdonald | 0.4.3, 2025-11-25 | `pytrec-eval-terrier` | one interface over the above |
| `ranx` | MIT | E. Bassani | 0.3.21, 2025-08-07 | numba, pandas, seaborn and more | ranking measures; heavy |
| `scikit-learn` | BSD-3 | scikit-learn team | 1.10.0, 2026-12-10 | numpy, scipy | needs ids turned into 0/1 vectors |

Sources: https://pypi.org/pypi/pytrec-eval-terrier/json, https://pypi.org/pypi/ir-measures/json, https://pypi.org/pypi/ranx/json, https://pypi.org/pypi/scikit-learn/json [page]. I did not measure how widely the first three are used.
My view [inference]: each still needs a scorer around it, and the sum is one set intersection. The plan's own scorer is fair here. The check for hand-made parts decides.

## G. Sums for each category

`grouped(metric, group_key, *, all="samples" | "groups" | False, all_label="all", value_to_float=..., name_template="{group_name}")` from `inspect_ai.scorer` [code] (`SRC/scorer/_metrics/grouped.py`).

- It gives one metric for each value of the metadata field, plus an overall one by default. `"samples"` weighs each question; `"groups"` averages the categories.
- Every sample needs the key, or it raises. A category called `all` collides.
- Unscored samples are left out before metrics. Their count is in `scored_samples` / `unscored_samples` [code] (`SRC/_eval/task/results.py`).

## H. Each question more than once

`Task(epochs=Epochs(5, ["mean", at_least(1), at_least(5)]))`, or `--epochs 5 --epochs-reducer at_least_1,at_least_5` [code] (`SRC/_eval/task/epochs.py`, `SRC/scorer/_reducer/reducer.py`).

All names the plan gives exist and are exported: `at_least`, `pass_at`, `pass_k`. Also `max_score` (string name `max`), `mean_score`, `mode_score`, `median_score`, `majority_score`, `collect_score` (string name `collect`).

| Wanted | Use | Not |
|---|---|---|
| right at least once | `at_least(1)` or `max` | `pass_at(1)`, which equals the mean |
| right every time (n runs) | `at_least(n)` or `pass_k(n)` | `pass_k(1)`, which equals the mean |

- `pass_at(k)` is "the chance of at least 1 correct in k draws". `pass_k(k)` is "the chance that k draws are all correct". With k equal to n they also give the two wanted answers.
- A difference: `at_least` does not count an unscored run, so `at_least(n)` gives 0 if one run is unscored. `pass_at(n)` and `pass_k(n)` give "unscored" then.
- Read `grouped` and reducers together with a trial: a reducer turns the runs of one question into one score, and the metrics then work on those.
- The log keeps every epoch as its own sample (`id`, `epoch`), with its scores, and the reduced scores in `reductions` [code].
- `epochs` runs the solver again each time, so each one is a new agent run.

## I. Scoring a kept log again

`inspect score LOG_FILE [--scorer NAME|file.py@name] [-S k=v] [--model-role grader=...] [--action append|overwrite] [--overwrite | --output-file PATH]` [code] (`SRC/_cli/score.py`).

In Python: `score(log, scorers, action="append")`; `scorers` can be a dict `{score_name: scorer}`, which names the columns. Write the result with `write_eval_log` [code] (`SRC/_eval/score.py`). The solver is not run again.

```python
log = read_eval_log(path)
log = score(log, {"correctness_haiku": correctness(judge=HAIKU)}, action="append")
write_eval_log(log, new_path)
```

- With no `--action` it asks on the keyboard when scores exist. With no `--overwrite` or `--output-file` it asks too. A run with no person needs both.
- Only one `--scorer` for each command.
- Without `--scorer` it builds the scorers that the log names. The command runs code that the log names, so only use logs you trust.
- A `Model` given to a scorer is stored in the log header with its settings and rebuilt on rescore [code] (`SRC/_util/registry.py`). `--model-role` does not change a scorer that was given an explicit model [inference].
- Append keeps old scores. A second score of the same name is recorded under a numbered name. Append uses the new scorer's own metrics, not metrics set on the task [code; https://inspect.aisi.org.uk/scoring-workflow.html, undated, page].
- An exception in a scorer during a second pass is not caught per sample; I found no `fail_on_error` there [inference from code].

Known reports (one person each):
- https://github.com/UKGovernmentBEIS/inspect_ai/issues/5863 (opened 2026-10-14, open, reported on 0.3.280): a same-named appended scorer can get different names on samples that had no old score, which splits the metric. In 0.3.298 the names are chosen once for the whole log when the header records names [code, `_generated_score_names`], so this may be fixed [inference]. Avoid it anyway: give each judge its own name.
- https://github.com/UKGovernmentBEIS/inspect_ai/issues/7462 (opened 2026-12-18, open): append and retry do not check that an old score came from the same scorer. Distinct names avoid this too.

## J. How far two judges agree

`krippendorff_alpha(level="nominal" | "ordinal" | "interval", to_float=None)` and `collect_score` both exist and are exported from `inspect_ai.scorer` [code] (`SRC/scorer/_metrics/krippendorff.py`).

- Input: each sample's score value must be a **list** of the raters' values. That comes from one scorer: `multi_scorer([judge_a, judge_b], "collect")` with `metrics=[krippendorff_alpha()]` on a wrapper scorer. `accuracy()` on lists is not meaningful.
- It cannot join two score names, such as one score from the run and one appended later [inference from code: a metric sees one scorer's values]. For the plan's "two separate runs", compute from the table.
- Samples with fewer than 2 ratings are skipped. If all ratings are the same it returns 1.0. For 2 raters on categories it equals Scott's pi with a small-sample correction, which is **not** Cohen's kappa (docstring).
- How it treats the words that a grade pattern captures (`true`, `yes`) I did not check.
- No Cohen's kappa anywhere in the package: a search for "kappa" found nothing [code].

The plain share: after `samples_df(..., full=True, columns=... )`, `(df["score_a"] == df["score_b"]).mean()` over rows where both are scored [inference]. Report the number of rows left out.

| Library | Kappa / alpha | License | Latest release | Use | Note |
|---|---|---|---|---|---|
| `scikit-learn` (`cohen_kappa_score`) | kappa | BSD-3 | 1.10.0, 2026-12-10 | about 237 million downloads a month | numpy, scipy, joblib, narwhals, threadpoolctl |
| `statsmodels` (`inter_rater.cohens_kappa`) | kappa | BSD-3 | 0.15.0, 2026-08-27 | about 41 million a month | also needs pandas, patsy; input is a count table |
| `nltk` (`metrics.agreement`) | kappa and alpha | Apache-2.0 | 3.10.4, 2026-10-21 | not measured | input is (rater, item, label) triples; `regex`, `click`, more |
| `irrCAC` | kappa, alpha, others | **no license in the package data** | 0.4.4, 2024-11-05 | about 3,500 a month | do not use |
| `krippendorff` | alpha | **GPL-3.0-or-later** | 0.9.0, 2026-10-07 | not measured | not allowed by `AGENTS.md` |

Sources: `https://pypi.org/pypi/<name>/json`, `https://pypistats.org/api/packages/<name>/recent`, `https://api.github.com/repos/scikit-learn/scikit-learn/releases/latest`, `.../statsmodels/statsmodels/releases/latest` [page]. Download counts include automated installs. The function names in `statsmodels` and `nltk` are from my background knowledge, not checked today.
Proposal [inference]: `scikit-learn`, as the plan says.
A caution on kappa [inference]: with about 42 answers, and most of them on one side, kappa can be low even when the plain share is high. Report both, with the 2 by 2 counts.

## K. Controls with a known score

Least code [inference; the pattern itself was used in the trial]: a solver that sets the output from the sample, and a dataset with one sample for each pair (question, kind of control).

```python
@solver
def fixed_answer():
    async def solve(state, generate):
        state.output = ModelOutput.from_content("control", state.metadata["control_answer"])
        return state
    return solve
```

Run with `--model none` and the judge bound by role or argument [trial]. A `record_to_sample` function returns a list: the gold answer, another question's gold answer, "I do not know", "Solution", ".".

- `precomputed_scores(scores, on_missing="unscored" | "error", metrics=None)` does **not** score a text. It reads a JSON or JSONL file of verdicts made elsewhere (`id`, `value`, optional `epoch`, `answer`, `explanation`, `metadata`) and attaches them to samples by id [code] (`SRC/scorer/_precomputed.py`). Not for controls.
- `mockllm` plans the replies of a model. It is for testing the scorers with a stand-in judge [trial].
- A target field alone does not work: graders read `state.output` [code].

## L. The same answers scored several times

Two ways [inference]:
1. `score()` several times on one kept log with names `correctness_1`, `_2`, `_3`.
2. A control run with `--epochs n`: the fixed-output solver costs nothing, and the judge is asked n times.

Count of changed verdicts: nothing ready-made. It is one line over the table: rows where the n verdict columns are not all equal.

- Caching is off by default: `GenerateConfig.cache` is `None`, and `generate` then uses no cache [code] (`SRC/model/_model.py`). Do not set `--cache`. (`inspect_evals` HealthBench turns caching on for its judge; do not copy that.) Anthropic's own prompt caching is on by default; it saves money and does not reuse replies [code; effect on replies is inference].
- Temperature: see O. It cannot be set for these models. So verdicts can change between passes, and this check measures that.

## M. Tables, and two runs side by side

`from inspect_ai.analysis import evals_df, samples_df, messages_df, events_df` [code]. They need `pandas>=2.1.0` and `pyarrow>=10.0.1`, which `inspect-ai` does not install [code, `SRC/analysis/_dataframe/util.py`; https://pypi.org/pypi/inspect-ai/0.3.298/json].

- `samples_df` columns: `id`, `epoch`, `input`, `target`, `metadata_*`, `score_*`, `model_usage`, `total_tokens`, `total_time`, `working_time`, `message_count`, `error`, `limit`, `limit_reason`, `retries` and more. `SampleScores` adds answer, explanation and score metadata [code].
- `evals_df`: created, tags, git origin and commit, packages, metadata, task arguments, model, model roles, epochs, status, sample counts, headline and all scores [code].
- **Size limit.** By default the sample table reads summaries. A metadata value whose JSON is over 1,024 characters is replaced by "Key removed from summary (> 1k)"; long strings are cut [code] (`SRC/log/_util.py`, `thin_metadata`). Tool calls, facts and verdict lists will pass this. Use `samples_df(logs, full=True)` [https://inspect.aisi.org.uk/dataframe.html, undated, page].
- Tokens and times of the agent are metadata, so they are `metadata_*` columns. `model_usage` and `total_tokens` hold only what Inspect itself called [inference].
- In code: `read_eval_log(path)`, `read_eval_log_samples(path)` (a generator), `read_eval_log_sample(path, id, epoch)` [code] (`SRC/log/_file.py`).
- `pandas` 3.1.2 (BSD-3, 2026-11-30) and `pyarrow` 27.0.0 (Apache-2.0, 2026-12-21) are the latest releases [page]. I did not check that 0.3.298 works with pandas 3.

Comparison of two scored runs. Inspect has none built in: the log viewer page describes no comparison [page], and a paired comparison is only a proposal (https://github.com/UKGovernmentBEIS/inspect_ai/issues/7530, opened 2026-12-22, open [page]).

| Way | What it gives | Cost and limits |
|---|---|---|
| Merge of two `samples_df` on (`id`, `epoch`) with pandas | every column side by side: scores, tokens, times; rows that differ | a few lines; pandas and pyarrow are needed anyway |
| `inspect-mlflow` 0.9.0 `compare_evals` | per-question score changes, McNemar or bootstrap test, total cost, p95 time | see below; **no token columns** |
| `inspect_viz` 0.4.3 (MIT, 2026-12-01, 25 stars) | charts over the data frames | a plotting tool, not a row-by-row diff [inference]; widgets, pandas, pyarrow |
| Two logs opened side by side in the VS Code extension | a look by eye | [search] only (https://github.com/UKGovernmentBEIS/inspect_ai/issues/1327); not a record |
| `inspect-replay` (MIT, 0 stars, 5 commits, partly written by AI agents) | sample diff | too young |
| `inspect-eval-compare` (no license shown, 1 commit) | sample diff | do not use |

About `inspect-mlflow` [page: https://pypi.org/pypi/inspect-mlflow/json, https://github.com/debu-sinha/inspect-mlflow, files `pyproject.toml`, `inspect_mlflow/comparison/_compare.py`, `_alignment.py`, `tracking.py` on `main`, undated]:
- MIT. Version 0.9.0, 2026-10-07. Author Debu Sinha; the repository page also credits Vector Institute / NRC Canada. 4 stars, 16 open issues, pushed 2026-12-25. 311 downloads in the last month. Use by others is hard to show, so it barely meets "mature" in `AGENTS.md` [inference].
- Requires `inspect-ai>=0.3.180` (no upper bound), `mlflow-skinny>=2.20.3,<4`, `numpy>=1.24`.
- The comparison needs no server: it reads two log files. The same package registers tracking and tracing hooks in every Inspect run. They are active only when `MLFLOW_TRACKING_URI` is set; then data goes to that server.
- Aligns on (id, epoch). A score that is not a number gets "unchanged" with no difference. That would hide an unscored verdict.
- The file I read was on `main`, not the 0.9.0 wheel.

Proposal [inference]: the merge of two tables. The acceptance criterion asks for tokens and times side by side, and `compare_evals` gives no tokens. A merge is code that connects outside parts. The plan and the check for hand-made parts should decide, because the plan names `compare_evals` first.

## N. What a log says about its run

- Inspect records by itself [code] (`SRC/_eval/task/log.py`, `SRC/_util/git.py`): the creation time; the git commit (short), the remote address and a "dirty" flag, taken from the **folder the command runs in**; the version of `inspect-ai` (and of an installed task package); the model, task arguments, settings.
- It does not record the versions of the Copilot SDK or its runtime. Add them in `metadata` [code: `packages` holds only those two].
- Add project values with `Task(metadata={...})`, `eval(metadata=...)`, `--metadata k=v`, `--tags`. Task parameters come with `-T k=v` and are stored as `task_args` [code].
- Log folder: `--log-dir` or `INSPECT_LOG_DIR`, default `./logs`. Format: `eval` (default) or `json`, by `--log-format` or `INSPECT_LOG_FORMAT` [code].
- The log holds the git remote address and the provider address [trial]. Keep the folder ignored by git.

## O. Judge settings on the Anthropic provider

- Model ids: `anthropic/claude-sonnet-5-6` and `anthropic/claude-haiku-5-5` [code, by the name form].
- `claude-haiku-5-5` is in the model list. **`claude-sonnet-5-6` is not** (`SRC/model/_model_data/anthropic.yml`) [code]. Two effects:
  - What the provider sends is taken from the rule for Sonnet 5.5 and newer (`named_claude_capabilities`): adaptive thinking; the lowest setting is `between_tools`, not `disabled` [code].
  - A lookup of model facts (context size, and so on) falls back to a near name and would give those of `claude-sonnet-5` [inference from `_fuzzy_match`].
- Thinking [code] (`SRC/model/_providers/_claude.py`, `anthropic.py`):
  - `reasoning_effort` `low`/`medium`/`high`/`xhigh`/`max` sends `thinking: adaptive` with that effort.
  - `none` sends `disabled` (Haiku 5.5) or `between_tools` (the Sonnet rule above).
  - Unset sends adaptive with a "drop block" setting on the direct API [code; trial].
  - `reasoning_tokens` is rejected for these models.
  - Summaries of thinking are asked for (`display: summarized`).
- **Temperature, top_p, top_k are never sent.** The provider only logs a warning: "anthropic models do not support the ... parameter" [code].
- Output tokens: `--max-tokens` / `GenerateConfig(max_tokens=...)`. Unset takes the default of the capability rule [code]. Set it, so that the record shows it [inference].
- Retries and limits: `max_retries`, `timeout` (all tries), `attempt_timeout`, `max_connections` [code]. With no `max_retries`, retries have no limit, and the Anthropic library retries inside each one [trial]. So set `max_retries` and `timeout`.
- Streaming is chosen by itself when the request thinks or `max_tokens` is 8192 or more [code].

## P. The cost of the judges

`--model-cost-config FILE` (or `INSPECT_EVAL_MODEL_COST_CONFIG`; also `eval(model_cost_config=...)`): YAML or JSON, one entry for each model [code] (`SRC/_eval/eval.py`, `SRC/model/_model_data/model_data.py`).

```yaml
anthropic/claude-sonnet-5-6:
  input: 2.0            # US dollars for a million tokens
  output: 10.0
  input_cache_write: ...   # all four fields are required
  input_cache_read: ...
```

- It knows cache writes and reads. A write kept for 1 hour is charged 1.6 times the given write price [code] (`compute_model_cost`).
- No price steps by prompt size (Haiku 5.5 has a higher price above 100,000 tokens, by the plan). Judge prompts are far smaller [inference].
- Inspect ships no prices: no model in its list has a `cost` [code].
- Cost shows as `total_cost` in the usage of the log, per sample and per run; also `--cost-limit` [code].
- `inspect score` has no such option in the lines I read, so a second pass may show no cost unless the prices are set in code with `set_model_cost` [unverified]. Check this in a trial.
- `set_model_cost("anthropic/claude-sonnet-5-6", ...)` should work although the model is not listed, because the lookup finds a near name and stores the price under the new name [inference]. Check in a trial.
- The plan's price numbers are the plan's own; I did not read the provider's page.

## Q. `cascade` and `majority`

- `cascade(threshold=1.0, **scorers)`: runs named scorers in order and stops at the first whose value reaches the threshold; the metadata says who decided [code] (`SRC/scorer/_cascade.py`).
- `majority`: the reducer `majority_score`. Strictly more than half; a tie is "unscored". It is the default when a list of judges is given to a model-graded scorer [code].
- Neither is needed by the plan as it stands.

## What Inspect does not have, and the candidates

| Missing | Candidates | Proposal [inference] |
|---|---|---|
| Public way to add usage of an outside model (C) | none | keep in metadata |
| One judge request per list item (E) | HealthBench scorer as a pattern; Ragas and DeepEval were weighed and set aside in the earlier research | small wrapper around `model_graded_fact` |
| Set recall over ids (F) | `pytrec-eval-terrier`, `ir-measures`, `ranx`, `scikit-learn` | small scorer |
| Cohen's kappa (J) | `scikit-learn`, `statsmodels`, `nltk` | `scikit-learn` |
| Count of changed verdicts (L) | none found | one line over the table |
| Comparison of two runs (M) | pandas merge, `inspect-mlflow`, `inspect_viz`, small young tools | pandas merge |

## Places where the plan in `docs/tasks.md` needs a change

I found **no wrong name** and no named piece that is missing from 0.3.298. These statements need care:

1. "the reducers of Inspect itself, `at_least`, `pass_at` and `pass_k`" for "right every time" and "at least once": the names are right, but the plan should give the numbers. `pass_at(1)` and `pass_k(1)` are the mean (H).
2. "the reducer `collect`": the name works as a string; the Python function is `collect_score`. "Krippendorff's alpha, to weigh before `scikit-learn`": it needs both judges in one scoring pass, and is not Cohen's kappa. The plan's two separate passes cannot feed it (J).
3. `compare_evals`: facts in the plan are right (MIT, 0.9.0 of 2026-10-07, brings MLflow). "one maintainer" fits the package page; the repository credits a second contributor. It gives no tokens, so it does not cover the acceptance criterion alone (M).
4. "`--model-cost-config` of `inspect eval`": right. All four prices are required, and the main judge's id is not in Inspect's list (P).
5. "A second grader over a kept log: `inspect score --action append`" and "`precomputed_scores`": both described rightly (I, K).
6. "The graders are given the judge prompts ... `model_graded_qa` and `model_graded_fact`" for completeness: right only with the wrapper; a list target alone sends one request (E). The plan's "What stays the project's own" already says so.
7. "It reads ... gives the results as tables": the tables need `pandas` and `pyarrow`, which Inspect does not install (M).
8. The plan's line "40 packages" is already corrected further down in the same task.

## What I could not find or verify

- Nothing was run. Every "[inference]" above needs a short trial, above all: the wrapper for facts; cost with `claude-sonnet-5-6`; cost in a second scoring pass; `grouped` with several reducers; `samples_df` with pandas 3; how `krippendorff_alpha` reads word grades.
- `inspect_evals` and `inspect_mlflow` were not installed. I read only web summaries of the files named. I did not search all of `inspect_evals` for a set-recall scorer.
- The log viewer was not opened. What shows in which tab rests on a documentation page.
- I found no independent review of Inspect or of its viewer in one search. Failure reports here are GitHub issues and the earlier trial.
- Issue pages were read through a summarizing tool. I did not check for fixes on `main` after the tag.
- Use by others of `nltk`, `ir-measures`, `ranx`, `pytrec-eval-terrier`, `inspect_viz` was not measured.
- Whether `inspect score` takes the cost file, and whether the CLI applies `--max-samples` or `--fail-on-error` rules to a second pass.
- The exact default of `max_tokens` for the two judges.

## What the main agent checked

On 2026-12-26 the main agent checked a sample of this note against the installed package `inspect-ai` 0.3.298, in an environment of the trial of the same day (`where_inspect_lives_trial.md`, in `docs/research/research_notes/知识库第二轮调研/`).

- Present in `inspect_ai.scorer`: `at_least`, `pass_at`, `pass_k`, `max_score`, `mean_score`, `mode_score`, `collect_score`, `krippendorff_alpha`, `cascade`, `majority_score`, `grouped`, `multi_scorer`, `model_graded_qa`, `model_graded_fact` and `precomputed_scores`. The short names `collect` and `majority` are not attributes there, as the note says.
- Present: `Epochs`, `eval`, `score` and `Task` in `inspect_ai`; `json_dataset` and `FieldSpec`; `read_eval_log`, `read_eval_log_samples` and `transcript`; `samples_df`, `evals_df`, `messages_df` and `events_df`; `store_as` and `StoreModel`; `get_model`, `GenerateConfig`, `ModelOutput` and `ModelUsage`.
- `pandas`, `pyarrow`, `scikit-learn` and `scipy` are not installed with Inspect. `numpy` is.
- The model ids that the package names include `claude-haiku-5-5`, `claude-sonnet-5` and `claude-sonnet-5-5`. `claude-sonnet-5-6` is not among them.
- The Anthropic provider only warns for `temperature`, `top_p` and `top_k`: the lines are in `model/_providers/anthropic.py`.
- `inspect score --help` lists `--scorer`, `--action`, `--overwrite` and `--output-file`, and no `--model-cost-config`. `inspect eval --help` lists `--model-cost-config`, `--limit`, `--sample-id`, `--epochs-reducer`, `--max-samples`, `--time-limit`, `--working-limit`, `--fail-on-error`, `--no-fail-on-error` and `--log-dir`.

Trap 7 and part J say that `krippendorff_alpha` cannot join the scores of two passes. That holds for the metric as a part of one scorer. The check for hand-made parts of 2026-12-26 read that the metric is a plain function over scores whose value is a list, so the two kept verdicts can be paired from a table and passed in. The main agent did not try this. The plan does not take the metric, for another reason: it is not Cohen's kappa.

Nothing else in the note was checked by the main agent. The note says itself that nothing was run: each statement marked "inference" needs a trial in the build.

## Sources

Code: files under `SRC/` as named above (tag 0.3.298, published 2026-12-16).
Earlier notes of the project: `running_and_scoring_questions.md`, `tests_of_a_judge_model.md`, `inspect_answer_check_trial.md`.

Web, all accessed 2026-12-26, all [page] unless marked:
- https://pypi.org/pypi/inspect-ai/0.3.298/json (2026-12-16)
- https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_ai/main/CHANGELOG.md
- https://inspect.aisi.org.uk/scoring-workflow.html, /dataframe.html, /log-viewer.html (undated)
- https://github.com/UKGovernmentBEIS/inspect_ai/issues/5863 (2026-10-14), /7462 (2026-12-18), /7530 (2026-12-22), /1327 (search only)
- https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_evals/main/LICENSE and `.../src/inspect_evals/healthbench/scorer.py` (undated); https://pypi.org/pypi/inspect-evals/json (2026-11-23)
- https://pypi.org/pypi/inspect-mlflow/json (2026-10-07), https://github.com/debu-sinha/inspect-mlflow and its API and raw files (undated), https://pypistats.org/api/packages/inspect-mlflow/recent
- https://pypi.org/pypi/inspect-viz/json (2026-12-01), https://api.github.com/repos/meridianlabs-ai/inspect_viz
- https://github.com/repowazdogz-droid/inspect-replay, https://github.com/ldj7672/inspect-eval-compare (undated)
- https://pypi.org/pypi/scikit-learn/json, /statsmodels/json, /krippendorff/json, /irrCAC/json, /nltk/json, /ir-measures/json, /ranx/json, /pytrec-eval-terrier/json, /pandas/json, /pyarrow/json
- https://api.github.com/repos/{scikit-learn/scikit-learn,statsmodels/statsmodels,pandas-dev/pandas,apache/arrow}/releases/latest
- https://pypistats.org/api/packages/{scikit-learn,statsmodels,irrcac}/recent
