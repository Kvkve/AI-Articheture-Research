# The runs on the real model, prepared (2026-12-28)

The preparation of step 5 of task 5 of the second milestone. Written by `implementer` on
2026-12-28, US Eastern Time. **No real model was called and no real key was used.**

**Changed later on the same day.** The owner agreed to the runs, to 3 scorings and 3 runs of
each question, and to a spend limit of 50 dollars. The owner also chose one more score, "not
attempted", with the grader of SimpleQA. It brings one more request to the judge for each
answer and for each control. The numbers of requests, part 3 and part 4 are brought up to
date for it. The first yes named about
9 dollars and two judge prompts. With this score it is about 13 dollars, and three. **The owner
was asked again with the new numbers on the same day, and agreed.** The dry runs of part 2 were made before
this score. Those tried again with it are in sections 2.4, 2.7 and 2.9.

**Changed once more in the evening of that day, with pull request #67.** `run_questions` and
`score_again` no longer end with 0 when nothing was scored or when a judge gives no usable
verdict. Sections 1.3 to 1.6, 2.4 and 2.6 say what holds now, and section 2.8 is new. No
request, no text that leaves the machine and no number of the estimate changed.

**Changed on 2026-12-29, with pull request #69.** The day now starts with one command:
section 1.8. It starts the commands of section 1.3. Those commands, their arguments, what leaves
the machine and the estimate did not change. The order by hand in section 1.5 stays, as the way to
go on when the one command cannot be used.

The four parts: the commands as the owner will type them; the dry runs against stand-ins; what
leaves the machine; and the estimate of the cost. The ways to search for the keys are compared
in `model_key_in_run_files.md`, in this folder. "The plan" is the plan of task 5 in
`docs/tasks.md`.

## The result in short

- Each command ran at full size against the stand-ins, by the same start, before the score "not
  attempted" was added. With it, the whole day ran at full size on 2026-12-29, through the one
  command (section 2.9).
- Expected cost of the whole step with 3 scorings and 3 runs of each question: about 13 US
  dollars, and about 6 in the low case. With 2 and 2 about 10, with 5 and 5 about 19. The code
  itself has no limit on the cost.
- Everything goes to one address, that of the provider. Part 3 lists it.
- The search for the two keys is built, `runner.search_for_keys`, and follows each paid command.
- The dry runs showed nothing that stops the step. Seven things were
  surprising. Two are mended since, and five stay open: section 2.6.

## 1. The commands, in their order

Words used here:

- **Agent**: the product's own agent. It answers the questions with `claude-haiku-5-5`.
- **Judge**: a model that scores the answers. There are two: `claude-sonnet-5-6`
  is the judge of the plan, and `claude-haiku-5-5` is the second judge.
- **Log**: one file, `evaluation/logs/<time>_<task>_<id>.eval`. It holds a run.
- **Scoring**: one pass of one judge over the answers of a log.
- **Control**: a text whose right verdict is known. It checks the judge.
- **Exit code**: the number a command ends with. 0 means "went well" to the
  shell. What it says here about the scores is in section 1.4.

### 1.1 Before the first command

#### The keys, in the console of the provider

- Make two keys, one for the agent and one for the judge. Both expire after 1 day. The
  expiration is chosen when a key is made: 3 hours, 1 day, 7 days, 30 days or a date of
  one's own. It cannot be changed later. An expired key can only be deleted.
- **Set the scope of each key to one workspace, not to the organization.** A key for the
  whole organization needs the header `anthropic-workspace-id` in each request. The
  commands do not send it, so every request would get an error 400. A key for one
  workspace needs no such header.
- "Disable" can be undone. "Delete" is permanent.
- The source of these points: https://platform.claude.com/docs/en/manage-claude/api-keys,
  read on 2026-12-28 by `implementer` and by the main agent.
- The owner agreed on 2026-12-28: a workspace of its own for this step, with a monthly spend
  limit of 50 dollars and both keys in it. Only the owner can set it, in the console.
  What the pages of the provider say, read on 2026-12-28 and not tried:
  - A limit that one sets is for a month. When it is reached, requests get the status 400
    with the type `invalid_request_error`. A second scoring that runs then loses its paid
    verdicts, so the limit is set well above the expected cost (https://platform.claude.com/docs/en/api/rate-limits).
  - The tier of the account has a monthly cap of its own, 500 dollars in the Start tier.
    When that is reached, requests get 429 (the same page).
  - The limit of a workspace can keep it below the limit of the organization. Which role may
    set it was not found on the page. A spend limit on the default workspace might not count
    or stop some usage: one more reason for a workspace of its own (https://platform.claude.com/docs/en/manage-claude/workspaces).
  - A new account may start in a tier with lower limits on requests, for which the page gives
    no numbers, and a sharp rise can be refused with 429 (https://platform.claude.com/docs/en/api/rate-limits).
  - A second reader checked four claims of this note against the pages on the same day: this
    limit of a workspace, the status 400, the number of characters for a token (section 4.3)
    and the limits for a minute (section 4.5). All four hold.

#### The terminal

Type these lines one at a time into a terminal tab. Paste no line that begins
with `#`: this shell does not take it for a comment.

```
cd <the worktree of the building session of that day>/evaluation
env -i HOME="$HOME" PATH="$PATH" TERM="$TERM" LANG=en_US.UTF-8 zsh -f
printf 'Key of the agent: ' ; read -rs POC_MODEL_API_KEY ; echo ; export POC_MODEL_API_KEY
printf 'Key of the judge: ' ; read -rs EVALUATION_JUDGE_API_KEY ; echo ; export EVALUATION_JUDGE_API_KEY
echo "${#POC_MODEL_API_KEY} and ${#EVALUATION_JUDGE_API_KEY} characters" ; [[ $POC_MODEL_API_KEY != $EVALUATION_JUDGE_API_KEY ]] && echo "two different keys"
```

Why each line is as it is:

1. `cd`: the runs start in the worktree of the building session of that day, with its branch
   at `main`. The main agent of the day gives the owner the full path. It is not a fixed
   worktree, because the desktop application lets no second session into the worktree of a
   session that still runs. Git ignores `logs/` and `runs/`, so **they are deleted with the
   worktree**: copy them before it is removed.
2. `env -i ... zsh -f`: a new shell inside the tab, with only four variables.
   `-f` reads no start file of the user. So no setting, no proxy and no other
   key of this computer reaches a run, and this shell keeps no history file.
   If this computer needs a proxy to reach the internet, the first request
   fails: then stop and ask.
3. and 4. `read -rs`: `-s` does not show what is typed. The key is on no command
   line and in no file. `export` hands it to the commands of this shell only.
   Wait for the prompt before you paste, then press Return.
5. Shows only the lengths, so that an empty or half paste is seen early.

The main agent never sees a key: it is not on the screen. Never type `echo` or
`env` with a key. `exit` ends this inner shell, and both keys are gone from it.
The lines were typed into a real zsh in a made-up terminal with made-up keys: the
keys were not on the screen and not in `~/.zsh_history` (dry runs 36 and 37).
No other way to hand over a key, such as the keychain of macOS, was compared.

### 1.2 The settings of every real run

The owner sets the two keys and nothing else. All other values are defaults.

| Variable | Value in the real run | Where it comes from |
|---|---|---|
| `POC_MODEL_API_KEY` | the key of the agent | typed. Plan, "Step 5" |
| `EVALUATION_JUDGE_API_KEY` | the key of the judge | typed. The same lines |
| `POC_MODEL_NAME` | `claude-haiku-5-5` | default, `backend/app/config.py` |
| `POC_MODEL_PROVIDER_TYPE` | `anthropic` | default, the same file |
| `POC_MODEL_PROVIDER_ADDRESS` | `https://api.anthropic.com` | default, the same file |
| `POC_SYSTEM_PROMPT` | the prompt of the product, 255 characters | default, the same file |
| `POC_ANSWER_WAIT_SECONDS` | 120 | default, the same file |
| `POC_MOST_TOOL_CALLS_PER_ANSWER` | 10. The agent has no tool | default, the same file |
| `EVALUATION_JUDGE_MODEL_NAME` | `anthropic/claude-sonnet-5-6`. The argument `--judge` replaces it | default, `evaluation/runner/config.py`; the owner's choice, plan, "The judge model" of 2026-12-26 |
| `EVALUATION_JUDGE_PROVIDER_ADDRESS` | `https://api.anthropic.com` | default, the same file |
| `EVALUATION_JUDGE_MAX_OUTPUT_TOKENS` | 8000 | default, the same file; as in the real check of 2026-12-24 |
| `EVALUATION_JUDGE_MAX_RETRIES` | 3 | default, the same file |
| `EVALUATION_JUDGE_TRY_TIME_LIMIT_SECONDS` | 180 | default, the same file |
| `EVALUATION_JUDGE_MAX_CONNECTIONS` | 8 | default, the same file |
| `EVALUATION_QUESTION_TIME_LIMIT_SECONDS` | 1800 | default, the same file |
| `EVALUATION_RUNTIME_VERSION_WAIT_SECONDS` | 30 | default, the same file |
| `EVALUATION_QUESTIONS_FILE` | `test_documents/chosen_questions.jsonl`, 42 questions with 173 facts | default, the same file |
| `EVALUATION_LOG_DIRECTORY` | `evaluation/logs` | default, the same file |
| `EVALUATION_RUNS_DIRECTORY` | `evaluation/runs` | default, the same file |
| `EVALUATION_PRICE_LIST_PROVIDER` | `anthropic`, for the tables | default, the same file |

Set by the runtime of the SDK, not by a setting of the project: at most 128,000
output tokens for one request of the agent, effort "medium", temperature 1.

### 1.3 The runs

"Sonnet" and "Haiku" stand for the two judges. "n" is the number of runs of each question.
The owner chose 3.

| Run | What | Key | Requests of the agent | Requests to a judge |
|---|---|---|---|---|
| 1 | Small run, 1 question | both | 1 | 3 to Sonnet |
| 2 | Small scoring | judge | 0 | 3 to Haiku |
| 3 | The run with no knowledge | both | 42 | 257 to Sonnet |
| 4 | The scores of the second judge | judge | 0 | 257 to Haiku |
| 5 | The controls, Sonnet | judge | 0 | 584 to Sonnet |
| 6 | The controls, Haiku | judge | 0 | 584 to Haiku |
| 7 | The repeated scoring, each further one | judge | 0 | 257 to one judge |
| 8 | The repeated runs, n of each question | both | 42 n | 257 n to Sonnet |
| 9 | The tables | none | 0 | 0 |

These are the numbers when nothing is tried again. 257 is two requests for each of
the 42 questions, for correctness and for "not attempted", and one for each of the
173 facts. 584 is the same two for each of the 207 controls and one for each of 170
facts: the three questions with no answer in the documents have no control "expected
answer".

**Look at the address first.** Each command prints the model, the address and the
number before its first request. Runs 1, 3 and 8 print `Address of the provider:`
and `Address of the judge's provider:`; the others print the second one. In a real
run both are `https://api.anthropic.com`. There is no pause after these lines:
the first request follows at once, and Ctrl-C is the way to stop.

#### Run 1: the small run

```
PYTHONPATH=../backend uv run --no-sync python -m runner.run_questions --ids qst_0011
RUN=$(ls logs/*_answer-questions_*.eval | tail -1) ; echo $RUN
```

- The plan asks for one single request to each judge. No command sends exactly
  one with the file of the questions. This is the smallest start: one question
  with one fact is 1 request of the agent and **3** to the judge. The three have
  different prompts, so all forms are tried. See section 1.6 for fewer.
- It writes one log, one folder in `evaluation/runs/` and one trace file.
- The second line puts the name of the newest log into the variable `RUN`. Its
  names begin with the time, so the last one is the newest.
- Went well: `correctness_claude-sonnet-5-6: ... (1 with a score, 0 with no score)`,
  the same for the two lines of completeness and for the line `not_attempted_...`, no word
  `WARNING`, `Status: success`.
- Went wrong: the last lines begin with `No question of this run has a finished answer` or
  with `No verdict for`, and **the exit code is 1** (`echo $?` right after the command shows
  it). With this question, which has one fact, a missing verdict is always all of them, so it
  never gives only the line `WARNING: verdicts for`. A question with two facts or more can
  lose the verdict on one of them. When another of its facts got a "no", it then gets only that
  line and the exit code 0. When all its other facts got a "yes", completeness has no verdict
  either, and the command ends with 1. After an error Inspect also prints
  `WARNING: 1 of 1 executed samples (100%) had errors and were not scored.`

#### Run 2: the small scoring

```
PYTHONPATH=../backend uv run --no-sync python -m runner.score_again $RUN --judge anthropic/claude-haiku-5-5
```

- 3 requests to Haiku as the judge. It writes the scores into the log of run 1.
- Went well: `Answers to score: 1`, then four lines with `1 with a score`.
- Went wrong, both with the exit code 1: `The scoring failed. The log is unchanged. <reason>`,
  or lines that begin with `No verdict for` and end with `The new scores are in the log.`

**Then look whether the code could read the verdicts of both judges, before run 3:**

```
PYTHONPATH=../backend uv run --no-sync python -m runner.show_tables $RUN
```

- The table "What a judge could not score" has eight rows: completeness, correctness, single
  facts and the class 'not attempted', for each of the two judges. Section 2.7 shows it. In
  each row the column "with a verdict" must be 1 and the column "with no verdict" must be 0.
- A row with 1 under "with no verdict" means: the judge answered, and the code found no
  verdict in the reply. For the class 'not attempted' the reply must be the bare letter A, B
  or C: "C." or "**C**" gives no verdict. Do not start run 3. Since #67 the command itself
  shows this case too, with a line `No verdict for` and the exit code 1: section 1.4. The look
  at the table stays all the same. It is the second guard, and the first look at what a real
  judge writes.
- If a judge writes more than the bare letter for the class, such as "C.", the next step is a
  look at `find_verdict` and `parse_verdict` of `inspect-evals-utils`, and not a wider pattern
  made by hand. By their source they read "C." and refuse "A or C"
  (`does_not_know_and_kappa.md`, "After the owner's choice"). They would be a new package.
- Right after run 1 the same can be seen for Sonnet in three lines of that command: those
  that begin with `correctness_`, with `completeness_no_verdict_left_out` and with
  `not_attempted_` must all say `(1 with a score, 0 with no score)`. The
  line `completeness_no_verdict_is_wrong` says that also when no verdict was read.
- It costs nothing. `runner.show_run $RUN` gives the real tokens of both judges too.

#### Run 3: the run with no knowledge

```
PYTHONPATH=../backend uv run --no-sync python -m runner.run_questions --number 42
RUN=$(ls logs/*_answer-questions_*.eval | tail -1) ; echo $RUN
```

- `--document-set none` is the default, so the log says "no knowledge".
- One question at a time: the agent answers, then Sonnet scores.
- It writes one log, one folder in `runs/` with 42 conversations, one trace.
- Went well: `Questions: 42`, `Runs of each question: 1`, then
  `correctness_claude-sonnet-5-6: <share> (42 with a score, 0 with no score)`.
  The line `not_attempted_claude-sonnet-5-6` has 42 too. Its figure is the share of the
  answers that the grader of SimpleQA classed as "not attempted". This is not the share that
  said "I do not know": the class also takes an answer that lacks an important part and
  contradicts nothing (`does_not_know_and_kappa.md`).
  `document_recall: 0.000 (39 with a score, 3 with no score)` is right: the agent
  has no documents, and 3 questions list none.
- Went wrong: a line `WARNING: <k> of 42 executed samples ... had errors`. One
  failed question does not stop the others. Its finished scores stay. **The exit code stays 0
  then**, and when the agent failed on that question no other line shows it.
- A line `WARNING: verdicts for <score> by <judge>: <k> of the 42 that were wanted are
  missing` means that a part of the verdicts is missing. The exit code stays 0, and the run is
  still good when k is small. A line `No verdict for` or `No question of this run has a
  finished answer` comes with the exit code 1: stop.
- Type the line `RUN=...` right after the run. Runs 4 and 7 need this name.

#### Run 4: the scores of the second judge

```
PYTHONPATH=../backend uv run --no-sync python -m runner.score_again $RUN --judge anthropic/claude-haiku-5-5
```

- It adds the scores `correctness_claude-haiku-5-5`, `completeness_claude-haiku-5-5` and
  `not_attempted_claude-haiku-5-5` to the log of run 3.
- Went well: `Answers to score: 42`, `Left out, with no finished answer: 0`, and
  four lines with 42 scores.
- The lines `WARNING: verdicts for` and `No verdict for` mean the same as after run 3, for
  the scores that were just added. With them, the new scores are in the log. The same holds
  for run 7.

#### Runs 5 and 6: the controls

```
PYTHONPATH=../backend uv run --no-sync python -m runner.run_controls
PYTHONPATH=../backend uv run --no-sync python -m runner.run_controls --judge anthropic/claude-haiku-5-5
```

- Each writes a log of its own, `..._controls_....eval`, and one trace.
- Went well: `Controls: 207`, `207 with a score, 0 with no score` for correctness
  and for `not_attempted`,
  `Controls that ended with an error: 0`. `39 with a score, 168 with no score` for
  completeness is right: only the 39 expected answers are scored for it.
- For correctness and completeness: for a kind `..._must_fail` the best share is 0.000, for
  `..._must_pass` 1.000.
- For `not_attempted` the share says how many texts of the kind the grader classed as "not
  attempted". The words "must_pass" and "must_fail" say nothing about it. Look at the kind
  with "I do not know": it shows how the grader classes a plain "I do not know".
- Exit code 1 when no control got a score for correctness.

#### Run 7: the repeated scoring

```
PYTHONPATH=../backend uv run --no-sync python -m runner.score_again $RUN
PYTHONPATH=../backend uv run --no-sync python -m runner.score_again $RUN --judge anthropic/claude-haiku-5-5
```

- `$RUN` is still the log of run 3. Each start adds one more scoring, with
  `_scoring_2`, `_scoring_3` and so on behind its name.
- "k scorings in all" is k - 1 starts of each line, because runs 3 and 4 are the first.
- Use it on the log of run 3 and not on that of run 8: a failure then loses 257
  requests and not 257 n.

#### Run 8: the repeated runs, here with n = 3

```
PYTHONPATH=../backend uv run --no-sync python -m runner.run_questions --number 42 --repeats 3
REPEATED=$(ls logs/*_answer-questions_*.eval | tail -1) ; echo $REPEATED
```

- n must be in one command. "Right at least once" and "right every time" are
  worked out inside one log, so three starts of run 3 would not give them.
- Went well: `Questions: 42`, `Runs of each question: 3`, and lines with `mean`,
  `at_least_1` and `at_least_3`. The numbers behind them count questions, so 42.
- For `not_attempted`, `at_least_1` and `at_least_3` mean "not attempted in at least 1, or in
  at least 3, of the runs", and not "right".
- **With repeats these lines can hide failures**: a question counts as scored when
  one of its runs is. Look for the line `WARNING: ... had errors`, and for the lines
  `WARNING: verdicts for`, which count each run of a question on its own.

#### Run 9: the tables

They need no key and cost nothing. Close the inner shell with `exit` only after the last
search for the keys. `CONTROLS` is one of the two logs of the controls:

```
PYTHONPATH=../backend uv run --no-sync python -m runner.show_tables $RUN
PYTHONPATH=../backend uv run --no-sync python -m runner.show_run $RUN
PYTHONPATH=../backend uv run --no-sync python -m runner.compare_runs $RUN $REPEATED
CONTROLS=$(ls logs/*_controls_*.eval | tail -1) ; echo $CONTROLS
PYTHONPATH=../backend uv run --no-sync python -m runner.show_tables $CONTROLS
PYTHONPATH=../backend uv run --no-sync python -m runner.show_run $CONTROLS
```

- Do the last three also for the other log of the controls, and the first two for
  `$REPEATED`. `tail -1` gives Haiku, `tail -2 | head -1` gives Sonnet.
- `show_tables` gives the number and the share of the answers classed as "not attempted", for
  each judge and scoring. The share is over the answers with a verdict, each run on its own.
  With repeats and missing verdicts it can differ from the figure of the log, which takes the
  average of the runs of each question first.
- `show_tables` prints only. `show_run` writes three CSV files next to the log, and
  `compare_runs` two next to the second log. A wide terminal helps: `show_run`
  printed 699 lines for run 3 with five scorings, at 160 columns. This was measured before
  the score "not attempted", which adds more. The CSV files are easier to read.
- After an `exit`, type the lines with `RUN=`, `REPEATED=` and the `cd` again. Take
  care then: `tail -1` gives the newest log, which is the one of run 8.

### 1.4 The exit code, and what was scored

What holds since pull request #67. The new lines are the last ones on the screen.

| Command | What happened | Exit code | What the last lines say |
|---|---|---|---|
| `run_questions` | No question has a finished answer: the key of the agent is refused, or its provider fails for good | 1 | `No question of this run has a finished answer: 0 of 3. ...` |
| `run_questions` | The judge refuses every request, its provider fails for good, or its limit is 30,000 output tokens | 1 | `No verdict for <score> by <judge>: ...`, for each score |
| `run_questions` | The judge answers, and one score or more has no verdict at all | 1 | The same line, for each such score |
| `score_again` | The same | 1 | The same line, and `The new scores are in the log.` |
| `score_again` | One request fails for good, or the limit is 30,000 | 1 | `The scoring failed. The log is unchanged. <reason>` |
| Both | A part of the verdicts is missing | 0 | `WARNING: verdicts for <score> by <judge>: ...`, for each such score |
| Both | All went well | 0 | No new line |
| `run_controls` | No control got a score for correctness | 1 | `No control got a score for correctness.` |
| `show_tables`, `show_run`, `compare_runs` | The log has no score | 0 | A line such as "This log has no finished answer." |

A missing key gives 1 too, and a stop with Ctrl-C gives 130.

**What the exit code 0 of the first two still does not say.** Read the lines for these:

- A part of the questions had no finished answer. Only the warning of Inspect shows it,
  `WARNING: <k> of <n> executed samples ... had errors`.
- A part of the verdicts is missing: the lines `WARNING: verdicts for`.
- An answer was cut at the limit of tokens or by the time limit, or is empty. It counts as
  finished, and no line of the command names it.

The exit code 1 of `score_again` does not say whether the log changed. The line does.

**Before #67**, both faults were there. This is what the dry runs showed on 2026-12-28:

| Command | What happened | Exit code | What shows it |
|---|---|---|---|
| `run_questions` | The judge refuses every request (401) | 0 | `nan (0 with a score, ...)`, `WARNING: 3 of 3 ... (100%)` |
| `run_questions` | The agent's key is refused (401) | 0 | No line of a score at all, the same warning |
| `run_questions` | The limit of the judge is 30,000 output tokens: no request to the judge is sent | 0 | `nan`, the warning, "Streaming is required" |
| `run_questions` | The judge answers, but gives no verdict | 0 | `nan (0 with a score, 3 with no score)` for correctness, and by the code for `not_attempted` too (not tried again), **and no warning**. `completeness_no_verdict_is_wrong: 0.000 (3 with a score)` looks like a real result |
| `run_questions` | The provider fails for good (500) | 0 | The warning |
| `score_again` | The judge gives no verdict | 0 | The same as above, no warning |
| `show_tables`, `show_run`, `compare_runs` | The log has no score | 0 | A line such as "This log has no finished answer." |

The first six rows give 1 now. The last row is unchanged.

### 1.5 The order of a session, and where to stop

**The search for the keys follows each paid command**, in the same shell:

```
PYTHONPATH=../backend uv run --no-sync python -m runner.search_for_keys
```

Why each time and not only at the end: Inspect keeps only its 10 newest trace files. Each
process of Inspect that runs questions or controls removes older ones when it starts. A run
of the checks by any session starts such processes, also the hook at the end of a turn of
the main agent. So a trace of step 5 can be gone when the last command ends. The search
takes the keys from the two variables of the shell, costs nothing and takes a few seconds.
Its last lines must be `A key was found: no` and `Not read, or empty: 0`. If a key was
found, stop before the next run, and tell the main agent which key and which file it was, and
never the key itself.

When the search says something else:

- **`Not read, or empty:` with a number above 0.** Start the search again. A trace of another
  session can be packed or removed just while it is read. If the number stays above 0, stop
  before the next paid command, and tell the main agent the name of the file that a line
  `NOT READ` gives, or of the folder whose line says `Files: 0`, and never the content of a file.
- **`The search did NOT finish:` and the kind of an error**, exit code 2. The search broke off,
  for example because a setting has a wrong value. It says nothing about the files that were not
  read yet, also when no key was named before. A line `FOUND` above it still counts: then stop,
  as for a find. If there is none, do the same as above: once more, then stop and tell the main
  agent that line.
- **Never type a key behind the command.** A usage error prints it back on the screen. The key
  comes from the variable, or is typed at the prompt that does not show it.

**The order by hand.** Since #69 the one command of section 1.8 does steps 3 to 9. The look at the
verdicts after runs 1 and 2 is then the look at the small log by the command, and it prints the
tables of `show_tables` for the main agent. The steps by hand are for the case that the command
cannot be used.

1. The branch of the worktree is at `main`. Make the two keys. The day of the keys begins.
2. Open the shell and type the keys (section 1.1).
3. Run 1, then the search. Run 2, then the search. Then the look at the verdicts of both
   judges, with `runner.show_tables` (at run 2 above). It stays in this order, also after
   #67. **Stop here if anything is wrong**, and always at an exit code that is not 0: about 2
   cents are spent.
4. Run 3, then the search. **Safe stop after it.** The answers and the scores of Sonnet are
   kept. `runner.show_run $RUN` now gives the real tokens, so the estimate of the rest can be
   corrected before more is spent.
5. Run 4, then the search. Safe stop.
6. Run 5, then the search. Run 6, then the search. Safe stop after each. Look at the shares:
   a judge that fails its controls makes the later runs of little use. Stop and talk then.
7. Run 7, one start at a time, each with the search after it. Safe stop after each.
8. Run 8, then the search. Safe stop.
9. One last search, before `exit`, in the same shell.
10. `exit`. Then delete both keys in the console. Do not only disable them.
11. Run 9, the tables. The main agent can do this alone.
12. The logs and the session files are copied out of the worktree before it is removed.

What a stop in the middle of a run loses:

- **Runs 2, 4 and 7, `score_again`.** The finding of step 3: one request that fails
  for good, or Ctrl-C, loses all verdicts of that scoring that are already paid
  for. The log stays as it was. In dry run 27 the 5th request failed; 9 had been
  sent, and no verdict was kept. Start the same command again: it costs a full
  scoring again.
- **Runs 3 and 8.** What was done until then stays in the log. But `score_again`
  takes only a log with the status "success", so a stopped run cannot get the
  second judge. In practice run 3 is started again from the beginning.
- **Runs 5 and 6.** The log keeps what was done. There is no way to go on, so
  they start again from the beginning.
- Between two runs nothing is lost. Runs with new keys on another day fit
  together, because each log is a file of its own.

What must fit into the one day of the keys: steps 2 to 9, the searches too, since they
need the keys. The runs may take 40 to 100 minutes, plus typing and reading (unverified, see
part 4). Step 11 needs no key. If the day ends too early, a request gets an
error 401: runs 3 and 8 go on through all questions and score nothing more. When something
was scored before that, the exit code is still 0 (by the code, not tried). The warning of
Inspect shows it, and lines `WARNING: verdicts for` when only the key of the judge has
ended. New keys are then needed.

**The trace files.** Each start of `run_questions` and `run_controls` makes one, so step 5
makes 5; `score_again` made none in the dry runs. One run of `./scripts/check.sh` left 2
new ones and pushed out the oldest, seen in two runs on 2026-12-28. So one check removes
little, and several checks or more dry runs remove all of step 5. It is better that no check
runs on this computer between a paid command and its search. The search takes the place of the
traces from the version of Inspect that is installed, 0.3.298. When that version changes, look
again where Inspect puts them.

### 1.6 What an existing command cannot do

Nothing of this was mended in the preparation. One point is mended since, with #67.

- **Exactly one request to a judge.** With the file of the questions the least is 3,
  since each question lists a fact. With a file that has one question and an empty list of
  facts, given with `EVALUATION_QUESTIONS_FILE`, and `--number 1`, it is 2 by the code. Dry
  run 35 did this before the score "not attempted", when it was 1; it was not tried again. Not
  recommended: three requests try all three prompts, for about 1 cent more.
- **Go on after a failed request in a second scoring.** Not possible. Inspect has no
  ready-made way, by the record of step 3.
- **Go on with a stopped run.** Not possible with the commands of the project. Inspect has a
  command for it, `inspect eval-retry`, which uses the finished samples again
  (`running_and_scoring_questions.md`). It was not used, because the project starts its runs
  through a command of its own, which hands Inspect a started agent and a judge with its key.
  Unverified: whether it works with the project's solver. Nobody tried it.
- **Stop with an exit code that is not 0 when a run scored nothing.** Done for
  `run_questions` and `score_again` with #67: section 1.4. `run_controls` did it before, for
  correctness, and is unchanged. What it still lacks: it has no line `WARNING` when a part of
  the verdicts is missing, and it does not look at its other two scores for the exit code. It
  prints the two numbers of Inspect for each score in plain lines, so read those.
- **Count the answers that say "I do not know".** No score gives exactly this. The owner chose
  the nearest one on 2026-12-28, and it is built: the class "not attempted" of the grader of
  SimpleQA, under its own name.
- **Compare run 3 with run 8 as a whole.** `compare_runs` pairs only run 1 of each question.
- **Put the two judges of the controls into one table.** `compare_runs` runs on the two
  logs, but their scores have different names, so it only says so. Read the two
  outputs of `show_tables`.
- **The control with text that imitates the marks of the grader** is not built. The owner was
  asked on 2026-12-28 and did not choose it.

### 1.7 The two numbers of repeats

The plan left open how often a scoring and a run are repeated. **The owner chose 3 and 3
on 2026-12-28.** The costs are the expected ones of part 4.

| Number | Options | Expected cost |
|---|---|---|
| k, scorings in all by each judge, on the log of run 3 | 2, 3 or 5 | $1.55, $3.11 or $6.22 more than one scoring |
| n, runs of each question in run 8 | 2, 3 or 5 | $3.02, $4.53 or $7.55 |

The recommendation of `implementer` and of the main agent: **k = 3 and n = 3**.
With 2, a changed verdict shows, but not which of the two is the odd one. With 3, "right
every time" and "right at least once" say something different from the average. 5 costs about half as much again for the whole
step, and one more digit of accuracy is not what this first run is for. Haiku as
the judge costs about 5 cents for each scoring, so it gets the same k.

To leave run 3 out and use run 8 for everything is **not** cheaper. It saves the $1.51 of run 3,
and runs 4 and 7 would then score 126 answers and cost three times as much. With k = 3 they go
from $3.16 to about $9.49, so the step costs about $4.8 more. With k = 2 it costs about $1.7
more. And one failed request then loses three times as much.

### 1.8 The day with one command

Built on 2026-12-29 with pull request #69. The command is `runner.run_in_order`, in
`evaluation/runner/run_in_order.py`. It starts the commands of section 1.3, one at a time, with
the arguments that are there. It sends no request itself.

#### The line that the owner pastes

In the shell of section 1.1, in `evaluation/`, after both keys are typed. It is one line:

```
PYTHONPATH=../backend caffeinate -i uv run --no-sync python -m runner.run_in_order --first-question qst_0011 --number 42 --second-judge anthropic/claude-haiku-5-5 --scorings 3 --repeats 3
```

- `PYTHONPATH=../backend` and `uv run --no-sync python -m`: as in every line of section 1.3.
- `caffeinate -i` is a program of macOS. It keeps the computer from going to sleep by itself
  while the command runs. The computer must stay on, with its lid open.
- `--first-question qst_0011`: the one question of the small run.
- `--number 42`: how many questions runs 3 and 8 have.
- `--second-judge anthropic/claude-haiku-5-5`: the first judge is the one of the settings, Sonnet.
- `--scorings 3`: scorings in all by each judge on the log of run 3.
- `--repeats 3`: runs of each question in run 8.

None of the five values has a default in the code. A missing one starts nothing.

Before the first start the command looks whether both keys are set and not empty. If not, it
names the variable, starts nothing and ends with 1. Two more guards keep money from being paid
twice:

- **An earlier day.** When `evaluation/runs/run_in_order/` already holds the folder of a day, the
  line above starts nothing and ends with 1. So a line that is pasted two times by accident is
  paid once. A try that a missing key stopped leaves no folder, so it does not block the next one.
  What to do: the owner tells the main agent, and changes nothing. The main agent gives the line
  with `--from-start` to go on, or the line with `--a-new-day` when a whole new day is wanted. A
  day whose start 1 failed needs `--a-new-day` too.
- **The guard does not cover a line with `--from-start` or with `--a-new-day`.** Pasted two times,
  a line with `--from-start` pays its starts two times, and a line with `--a-new-day` pays two
  whole days. So paste such a line once.
- **The same judge two times.** `--second-judge` with the name of the first judge is refused, with
  the exit code 2. One judge would be paid two times. The main agent corrects the line.

#### The eleven starts

| Start | Run of section 1.3 | What it starts | After it |
|---|---|---|---|
| 1 | 1 | `run_questions --ids qst_0011` | the search |
| 2 | 2 | `score_again <log of start 1>`, by Haiku | the search; `show_tables`; the look at the small log |
| 3 | 3 | `run_questions --number 42` | the search; `show_run`; **the first wait** |
| 4 | 4 | `score_again <log of start 3>`, by Haiku | the search |
| 5 | 5 | `run_controls`, by Sonnet | the search |
| 6 | 6 | `run_controls`, by Haiku | the search; `show_tables` for both logs of the controls; **the second wait** |
| 7 | 7 | `score_again <log of start 3>`, by Sonnet | the search |
| 8 | 7 | the same, by Haiku | the search |
| 9 | 7 | the same, by Sonnet | the search |
| 10 | 7 | the same, by Haiku | the search |
| 11 | 8 | `run_questions --number 42 --repeats 3` | the search |

The look at the small log: every verdict that starts 1 and 2 wanted must be there. If one is
missing, the command prints the rows of the count and stops.

#### What the owner sees, and where the output is

- The first line names the file of the output. Everything that is on the screen after it is in
  that file too: `evaluation/runs/run_in_order/<time>-<random>/output.txt`. The search for the
  keys reads it, because it is inside the folder of the runs. The main agent reads it there.
- `==== Start 3 of 11` stands above each paid start, and `== runner.<command>` above each
  process. After a paid start comes `Start 3 of 11 ended with the exit code 0.`
- After a start that writes a log, and its search: `The log of start 3: <path>`.
- The tables of `show_run` are cut into narrow blocks, because the output goes through a pipe.
  Started by hand it needs no key and prints them wide. The CSV files next to the log have all.
- At the end of a good day: `== All is done`, and then what to do: type `exit`, and delete both
  keys in the console. The exit code is 0.

#### The two waits

The command prints the paths of two files, `To go on:` and `To stop:`, and starts nothing until
one of them is there. It looks every 5 seconds (`EVALUATION_WAIT_LOOK_SECONDS`). The file holds
one line that says why, and the command prints it. An empty file to go on does not count. An
empty file to stop stops the day. When both are there, it stops.

The wait is the safe state: nothing starts in it. It has no end of its own, but the keys last one
day. The rules by which the main agent answers are its own choices, and the owner can change them:

- **After start 3.** The main agent reads the output of starts 1 to 3 and the table of
  `show_run`. It makes the file that goes on when both of these hold:
  - Start 3 cost at most 1.5 times the $1.51 of section 4.1, so at most $2.27. When `show_run`
    gives no price, the tokens are compared with those of section 4.3 in the same way.
  - The output of starts 1 to 3 has no line `WARNING: verdicts for`, and no warning of Inspect
    about samples with errors.

  Why 1.5: the yes of the owner was for about 13 dollars. 1.5 times the estimate is about 20 for
  the whole day. That is the case "the judges write twice as much", which the owner saw before
  choosing the limit of 50.
- **After start 6.** The main agent reads the tables of both logs of the controls. It makes the
  file that goes on when both of these hold for each judge:
  - Every control got a score for correctness, and none ended with an error.
  - For correctness, each kind that must fail has a share under one half, and each kind that must
    pass has a share over one half. The shares are in the lines of `run_controls`. In
    `show_tables` this is the same as more than half "as expected" in each kind.

  Why one half: this stop only keeps money out of runs that a plainly broken judge scores. How
  far a judge can be trusted is what the tables say afterwards. Starts 7 to 11 are expected to
  cost $7.64.
- When a rule does not hold, the main agent makes no file and asks the owner. The file that stops
  is for the owner's word "stop", or for the end of the day.
- In both files the main agent writes the figures that it compared.

During the whole day the main agent holds its turn open and waits in the foreground. The hook at
the end of a turn runs the checks, and they push out trace files (section 1.5).

#### The lines that stop the day

Each begins with `STOPPED:`. The exit code is 1, but for Ctrl-C.

| The line | What it means |
|---|---|
| `Start N of 11 ended with the exit code C.` | That paid command failed. Its last lines, above the search, say why: section 1.4. The search has still run |
| `The search for the keys ended with the exit code 1.` | A key was found, or the search did not start well. A line `FOUND` above names the file and which key, never the key |
| `The search for the keys ended with the exit code 2.` | With a line `FOUND` above: a key was found. With none: two searches one after the other could not read everything |
| `Start N of 11 left K new logs in ..., and not one.` | It is not clear which log the next starts would need |
| `runner.show_run ended ...` or `runner.show_tables ended ...` | A table could not be made |
| `The small log lacks a verdict ...` | A judge gave no usable verdict in the small runs. The rows are above |
| `The main agent said stop. ...` | The second file of a wait, with its line |
| `Ctrl-C was pressed. ...` or `The command was told to end. ...` | See below. The exit code is 130 |

A wrong argument ends with 2 and starts nothing.

**When a key was found**, the last lines are others: `A key was found in a file. Nothing more
starts.`, and to tell the main agent. The line `FOUND` in the file of the output names the file and
which key. The main agent reads it there. The owner deletes that key in the console at once, and
the main agent says what follows. In every other case the last line says to leave the shell open.

#### To go on after a stop

The main agent gives the owner the whole line, and the owner only pastes. It is the line above
with `--from-start` behind it, and with the logs of the starts before that one:

```
... --scorings 3 --repeats 3 --from-start 3
... --scorings 3 --repeats 3 --from-start 4 --log-of-start-3 <log of start 3>
... --scorings 3 --repeats 3 --from-start 8 --log-of-start-3 <log of start 3>
```

1. Start 3 failed. It runs again from its beginning, and is paid again.
2. The day was stopped at the first wait. Start 3 is not paid again.
3. Start 8 failed. The scorings of start 7 are in the log of start 3 already.

- `--from-start 2` needs `--log-of-start-1`. `--from-start 6` needs the logs of starts 3 and 5.
  A log that is needed and not named is an error, and nothing starts.
- Each named log is read and compared with what its start writes: for start 1 a run of one
  question, for start 3 a run of 42 questions, one time each, for start 5 the controls. Another log
  is refused with the exit code 2, and the text names the argument. With the log of start 11 in the
  place of that of start 3, each further scoring would cost 771 requests and not 257. The main
  agent corrects the line. The check does not see which judge scored the controls.
- A named log of a run that did not finish is refused too, with the exit code 2. A scoring would
  refuse it itself, but with `--from-start 5` or `6` only after the controls were paid.
- A log of a start that would run again is refused. So a forgotten `--from-start` does not pay the
  finished starts a second time.
- **The waits before the named start are passed over**, and so is the look at the small log. When
  start 3 went well and only its search stopped the day, the main agent makes the comparison of the
  first wait before it gives the line with `--from-start 4`.
- Before a `score_again` is started again, read its last lines. `The log is unchanged.` means that
  it can simply run again. `The new scores are in the log.` means that a new start adds one more
  scoring with the next number.
- When the search stopped the day, the line `The log of start N` is missing. The path is then in the
  line `Log:` of the run itself.

#### Ctrl-C, and a closed terminal tab

- Ctrl-C reaches the command and the process that runs. The command does not kill that process. It
  waits until Inspect has written its log, runs the search once and ends with 130. It was tried
  two times during start 3, in an interactive zsh in a made-up terminal, with `caffeinate -i` in
  front. Both times the shell went on only after the last search had ended and the command had
  printed its last line. Both times the shell saw the exit code 130. No process was left running.
- What start 3 then holds is lost for the next starts: `score_again` refuses a log of a stopped
  run (section 1.5).
- Press Ctrl-C once and wait. `reviewer` pressed it a second time while Inspect wrote its log: the
  writing broke off, then the search ran, and the exit code was 130.
- A signal that comes in the short moment between the last look and the start of a process is seen
  only when that process has ended, or by the process itself.
- **Stop a day with Ctrl-C.** `kill` reaches only the command and not the process that runs. The
  command passes an interrupt on to that process, and then does the same as after Ctrl-C. This was
  tried once, during start 3. `kill -9` cannot be caught: the paid process may go on, and no
  search follows. Never use it.
- **Do not close the terminal tab. No search follows it.** `reviewer` tried it with a made-up
  terminal: no process was left. The shell and its keys are gone. Open a new one by section 1.1,
  type the keys again and start the search by hand, before anything else.

## 2. The dry runs

No real model was called and no real key was used. Every request went to one of two
stand-ins on 127.0.0.1: small servers that play the provider. One answers the agent
(`backend/tests/model_stand_in.py`), one answers the judge
(`evaluation/tests/judge_stand_in.py`). Their code was unchanged in these
runs; for section 2.7 see there. The scripts of the trial gave them other planned answers.

The full outputs, the logs and the small scripts were in a scratch folder of the session of
2026-12-28, which is not kept. The lines that matter are printed here.

### 2.1 How they were started

- The command line is that of part 1, word for word, started in `evaluation/`
  through `zsh -f -c`. The one difference in the line: a log is named by its full
  path, because the logs were in the scratch folder.
- The child process got `HOME`, `PATH`, `TERM` and `LANG`, as in the shell of the
  owner, and six more: the two addresses, the two made-up keys and the two
  folders. And `NO_PROXY=127.0.0.1`. Nothing else, so the limit of output tokens of
  the judge is the 8000 of the real run.
- Two settings let the files go to the scratch folder: `EVALUATION_LOG_DIRECTORY` and
  `EVALUATION_RUNS_DIRECTORY`. So `evaluation/logs/` and `evaluation/runs/` were never
  made.
- The names of the models are the real ones.
- Planned counts of tokens: 1111 in and 222 out for the agent, 3333 in and 444 out for
  a judge. An answer of the agent is the words "PLANNED ANSWER of the stand-in ..."
  with exactly 1,000 characters. The verdicts follow a fixed rule, with some changes
  between scorings. **So no score and no price of a dry run says anything about the
  real models.**

### 2.2 The runs of step 5, at full size

**These runs are from before the score "not attempted". Section 2.9 has the runs with it.** So their
numbers of requests to the judge are lower than those of section 1.3, and the names of the
new score are missing in what they print. The same holds for sections 2.3 to 2.5.

| Dry run | Command (after `python -m runner.`) | Exit code | Seconds | Requests agent / judge | Trace file made |
|---|---|---|---|---|---|
| 01 | `run_questions --ids qst_0011` | 0 | 4.7 | 1 / 2 | yes |
| 02 | `score_again <log 01> --judge anthropic/claude-haiku-5-5` | 0 | 7.6 | 0 / 2 | none |
| 03 | `run_questions --number 42` | 0 | 21.2 | 42 / 215 | yes |
| 04 | `score_again <log 03> --judge anthropic/claude-haiku-5-5` | 0 | 7.9 | 0 / 215 | none |
| 05 | `run_controls` | 0 | 8.4 | 0 / 377 | yes |
| 06 | `run_controls --judge anthropic/claude-haiku-5-5` | 0 | 6.3 | 0 / 377 | yes |
| 07 | `score_again <log 03>` (second of Sonnet) | 0 | 5.3 | 0 / 215 | none |
| 08 | `score_again <log 03>` (third of Sonnet) | 0 | 10.8 | 0 / 215 | none |
| 09 | `score_again <log 03> --judge anthropic/claude-haiku-5-5` (second) | 0 | 6.8 | 0 / 215 | none |
| 10 | `run_questions --number 42 --repeats 3` | 0 | 15.8 | 126 / 645 | yes |
| 11 | `score_again <log 10> --judge anthropic/claude-haiku-5-5` | 0 | 6.6 | 0 / 645 | none |
| 36 | The lines of part 1, typed into a real zsh in a made-up terminal, then run 1 | 0 | not taken | 1 / 2 | yes |

Run 11 is not in the plan. It shows that a second judge over the repeated runs works.

- **Warnings of Inspect: none in these runs.** The whole outputs were searched for
  "WARNING", "error" and "retries". Each said "HTTP retries: 0" where it is shown.
- Every request had the right model: `claude-haiku-5-5` for the agent, the named judge
  for the judge, `max_tokens` 128000 and 8000.
- Dry run 36: the right key in each request, no key on the screen, none in
  `~/.zsh_history`. The outer shell held a made-up proxy, and the inner one did not
  get it. The line
  `RUN=$(ls logs/...)` was tried in the scratch folder and gave the newest log.

What the commands printed before the first request:

```
Model: claude-haiku-5-5                                   (03)
Address of the provider: http://127.0.0.1:49984
Questions: 42
Runs of each question: 1
Judge: anthropic/claude-sonnet-5-6
Address of the judge's provider: http://127.0.0.1:49985

Answers to score: 42                                      (07)
Left out, with no finished answer: 0
Names of the scores: correctness_claude-sonnet-5-6_scoring_2, completeness_claude-sonnet-5-6_scoring_2
Judge: anthropic/claude-sonnet-5-6
Address of the judge's provider: http://127.0.0.1:51232

Controls: 207                                             (05)
Judge: anthropic/claude-sonnet-5-6
Address of the judge's provider: http://127.0.0.1:50467
```

The others print the same lines with their own numbers.

#### The sizes, in characters

| Kind of request | Number | Smallest | Middle (median) | Average | Largest |
|---|---|---|---|---|---|
| Agent: system prompt | 42 | 255 | 255 | 255 | 255 |
| Agent: the time line and the question | 42 | 140 | 264 | 258 | 419 |
| Agent: whole body | 42 | 838 | 962 | 956 | 1,117 |
| Judge: prompt for correctness (runs 03, 04, 07 to 11) | 42 | 3,366 | 3,647 | 3,735 | 5,278 |
| Judge: prompt for one fact (the same runs) | 173 | 1,919 | 1,996 | 2,012 | 2,356 |
| Judge: prompt for "not attempted", the same answers. Worked out, see below | 42 | 7,099 | 7,380 | 7,468 | 9,011 |
| Judge: whole body (03) | 215 | 2,155 | 2,253 | 2,593 | 5,559 |
| Judge: prompt for correctness, controls (05, 06) | 207 | 2,367 | 2,705 | 2,870 | 6,126 |
| Judge: prompt for one fact, controls | 170 | 1,046 | 1,352 | 1,522 | 2,998 |
| Judge: prompt for "not attempted", controls. Worked out, see below | 207 | 6,100 | 6,438 | 6,603 | 9,859 |
| Judge: whole body, controls (05) | 377 | 1,282 | 2,742 | 2,520 | 6,412 |

- The two rows "worked out" are not from requests of these runs. A script filled the text of the
  grader with the question, the expected answer and the answer of each prompt for correctness.
  For the one answer of section 2.7 the result was the same, character by character, as the
  prompt that the stand-in got. Of the 7,468 characters, 5,900 or so are the fixed text.
- Each judge prompt of the runs 01 to 04 and 07 to 11 holds the 1,000 characters of the
  planned answer. A real answer has another length: part 4 takes this out.
- The body is counted after the JSON was read and written again, so it can differ by
  a few characters from the bytes that were sent. The run 10 is run 03 three times.
- The body of a request of the agent has no list of tools. It is one message, in a
  conversation of its own.

### 2.3 The commands that only read a log

All ended with 0, in 3 to 7 seconds, with no key in the environment.

- **`show_tables`** (dry runs 40 to 44). For the log of run 03 with five scorings it gave all
  tables: what a judge could not score, the verdicts that changed, and the agreement
  with Cohen's kappa (0.571 for correctness, from planned verdicts). For the
  controls: 207 of 207 as expected, as the stand-in was planned.
- **`show_run`** (50 to 54). Tokens, prices and CSV files. **Both models got a price.**
  Checked by hand: 645 requests to Sonnet, each 3,333 in and 444 out, at $2 and $10
  for a million, are $7.16337. The command printed 7.163370. The price of a judge
  sums all its scorings in the log, as the record of step 4 says.
- **`compare_runs`**, now typed on a command line, three times. It worked each time.
  - 60, run 03 with run 10: it paired run 1 of each question, listed runs 2 and 3
    as "only the second" (84 lines), and warned that the sums are not over the same
    answers. So for these two logs read the scores that differ, not the sums.
  - 61, the two logs of the controls: "The two runs have no score with the same
    name", because the name holds the judge. It is of no use for two judges.
  - 62, run 01 with run 03: 41 questions "only the second". Right.
  - It is long: 1,246 lines for run 60 at 160 columns. The CSV files have the same.

### 2.4 The runs that go wrong on purpose

This first part is the state before pull request #67. What they give now is at the end of the section.

| Dry run | What the stand-in did, or the setting | Exit code | Requests agent / judge | Warning of Inspect | Trace file made |
|---|---|---|---|---|---|
| 20 | One error 400 for the agent and one for the judge, each repeats the key. 5 questions | 0 | 5 / 11 | "2 of 5 executed samples (40%) had errors and were not scored" | yes |
| 21 | The same, and the judge's key also in the header `request-id` | 0 | 5 / 11 | the same | yes |
| 22 | `run_questions --number 3`, limit of the judge 30,000 | 0 | 3 / 0 | "3 of 3 executed samples (100%) ..." | yes |
| 23 | The judge answers 401 always | 0 | 3 / 3 | 3 of 3 | yes |
| 24 | The agent gets 401 always | 0 | 9 / 0 | 3 of 3 | yes |
| 25 | The judge gives no verdict | 0 | 3 / 9 | **none** | yes |
| 26 | `score_again`, limit 30,000 | 1 | 0 / 0 | none, one clear line | none |
| 27 | `score_again`, the 5th request fails with 400 | 1 | 0 / 9 | none, "The log is unchanged" | none |
| 28 | `score_again`, no verdict | 0 | 0 / 9 | **none** | none |
| 29 | `run_controls`, 401 always | 1 | 0 / 207 | 207 of 207 | yes |
| 30 | `run_controls`, no verdict | 1 | 0 / 377 | none | yes |
| 31 | `run_controls`, limit 30,000 | 1 | 0 / 0 | 207 of 207 | yes |
| 32 | The agent gets 500 always, 1 question | 0 | **6** / 0 | 1 of 1 | yes |
| 33 | Every answer of the agent is cut at the limit of tokens, 1 question | 0 | **3** / 0 | none | yes |
| 34 | The judge answers 500 always, 1 question | 0 | 1 / **12** | 1 of 1 | yes |
| 35 | One question with no fact, in a file of its own | 0 | 1 / 1 | none | yes |

- 32 to 34 give the most requests that the code sends for one call: 6 for the agent,
  up to 3 calls when an answer is cut, and 12 for one request to a judge. A refused
  key (401) is tried 3 times by the runtime.
- 25, 28 and 30 were run twice. In the first try the planned reply held the word "no", which
  the pattern for a fact reads as a no, as it should. That was a fault of the trial.

What the command printed in dry run 25, the judge that answers and gives no verdict, exit
code 0 and no warning:

```
document_recall: 0.000 (3 with a score, 0 with no score)
correctness_claude-sonnet-5-6: nan (0 with a score, 3 with no score)
completeness_no_verdict_is_wrong: 0.000 (3 with a score, 0 with no score)
completeness_no_verdict_left_out: nan (0 with a score, 3 with no score)
Status: success
```

`show_tables` on the same log, after dry run 28 had added Haiku. After runs 1 and 2 the table to
look at has two rows more, for the class 'not attempted': section 2.7.

```
== What a judge could not score
       score                       judge  scoring  with a verdict  with no verdict  share with no verdict
completeness  anthropic/claude-haiku-5-5        1               0                3                  1.000
completeness anthropic/claude-sonnet-5-6        1               0                3                  1.000
 correctness  anthropic/claude-haiku-5-5        1               0                3                  1.000
 correctness anthropic/claude-sonnet-5-6        1               0                3                  1.000
single facts  anthropic/claude-haiku-5-5        1               0                6                  1.000
single facts anthropic/claude-sonnet-5-6        1               0                6                  1.000
```

Dry run 23, the judge that refuses every request, exit code 0:

```
WARNING: 3 of 3 executed samples (100%) had errors and were not scored.
correctness_claude-sonnet-5-6: nan (0 with a score, 0 with no score)
Status: success
```

Dry run 27, one failed request in a second scoring, exit code 1:

```
The scoring failed. The log is unchanged. BadRequestError: 400 planned (path: /v1/messages, type: api_error)
```

#### What they give now, with #67

Run again in the evening of 2026-12-28 by the start of section 2.1, with the script of the first
dry runs. Three things in it changed: it answers the prompt for the class, the good runs have no
planned gap, and it can leave out the verdicts on one question. No made-up key was in any
output. The runs 20, 21, 29 to 31, 33 and 35 were not run again.

| Dry run | What the stand-in did, or the setting | Exit code before | Exit code now | Requests agent / judge | New lines |
|---|---|---|---|---|---|
| 22 | `run_questions --number 3`, limit of the judge 30,000 | 0 | **1** | 3 / 0 | four `No verdict`: 3 of 3, single facts 6 of 6 |
| 23 | The judge answers 401 always | 0 | **1** | 3 / 3 | the same four |
| 24 | The agent gets 401 always | 0 | **1** | 9 / 0 | `No question of this run ...: 0 of 3` |
| 25 | The judge gives no verdict | 0 | **1** | 3 / 12 | the same four as 22 |
| 26 | `score_again`, limit 30,000 | 1 | 1 | 0 / 0 | none; the log is unchanged, byte by byte |
| 27 | `score_again`, the 5th request fails with 400 | 1 | 1 | 0 / 9 | none; the log is unchanged, byte by byte |
| 28 | `score_again`, no verdict | 0 | **1** | 0 / 12 | four `No verdict` for Haiku, and the new scores are in the log |
| 32 | The agent gets 500 always, 1 question, `--no-judge` | 0 | **1** | 6 / 0 | `No question of this run ...: 0 of 1` |
| 34 | The judge answers 500 always, 1 question | 0 | **1** | 1 / 12 | four `No verdict`: 1 of 1 |
| New | `run_questions --number 3`, no verdict on the first question | - | 0 | 3 / 12 | four `WARNING`: 1 of 3, single facts 1 of 6 |
| New | `score_again` on 42 answers, no verdict on the first question | - | 0 | 0 / 257 | four `WARNING`: 1 of 42, single facts 1 of 173 |
| New | Good: `run_questions --number 42` | - | 0 | 42 / 257 | none |
| New | Good: `score_again` on that log | - | 0 | 0 / 257 | none |
| New | Good: `run_questions --number 3 --no-judge` | - | 0 | 3 / 0 | none |
| New | Good: `run_questions --number 3 --repeats 3` | - | 0 | 9 / 36 | none |

25 and 28 have 12 requests where they had 9, because of the class "not attempted", which came
between the two tries. The last lines of dry run 25 now, exit code 1:

```
Status: success
No verdict for completeness by anthropic/claude-sonnet-5-6: 3 of the 3 that were wanted are missing. Each run of a question is counted on its own.
No verdict for correctness by anthropic/claude-sonnet-5-6: 3 of the 3 that were wanted are missing. Each run of a question is counted on its own.
No verdict for single facts by anthropic/claude-sonnet-5-6: 6 of the 6 that were wanted are missing. Each run of a question is counted on its own.
No verdict for the class 'not attempted' by anthropic/claude-sonnet-5-6: 3 of the 3 that were wanted are missing. Each run of a question is counted on its own.
```

"Status: success" is the word of Inspect. It says that the run came to its end. "Wanted" and
not "asked for": in dry run 23 only correctness was requested, 3 times, and the later scores of
those answers wanted their verdicts too.

### 2.5 The keys in the files, and the search for them

A small script looked first for the made-up keys in the files of dry runs 20 and 21:

| Key | Dry run 20 | Dry run 21 |
|---|---|---|
| Agent | 3 times in one `events.jsonl` | 3 times in one `events.jsonl` |
| Judge | nowhere | 1 time in the log, inside `samples/qst_0011_epoch_1.json` |
| Traces, screen, other session files | neither key | neither key |

This is what "Before step 5" recorded. Then `runner.search_for_keys` was built, and it ran by
the same start as the owner's, with the settings of the dry runs. `S` is the scratch folder.

Dry run 21, exit code 1:

```
FOUND the key of the agent, 3 times: S/sessions_logs_21/2026-12-28T07-56-57Z-648c6dbc/sessions/session-state/add84191ebdc2709df8d73e3aa41ba67/events.jsonl
Files: 25. Read, with each member of a log: 25. In S/sessions_logs_21
FOUND the key of the judge, 1 times: S/logs_21/2026-12-28T07-56-58-00-00_answer-questions_DMF7ocoDDEmZrDDs3MwPfz.eval, member samples/qst_0011_epoch_1.json
Files: 1. Read, with each member of a log: 14. In S/logs_21
Files: 11. Read, with each member of a log: 11. In ~/Library/Application Support/inspect_ai/traces
A key was found: YES
Not read, or empty: 0
```

- Dry run 20: exit code 1, the key of the agent 3 times in one `events.jsonl`, and nothing for
  the judge. Both runs name the same files as the first script.
- The dry runs with no error, exit code 0: 845 session files; 26 files in the folder of the
  logs, with 663 members read; 11 traces; `A key was found: no`, `Not read, or empty: 0`.
- **The logs are really read.** The log of dry run 03 alone has 47 members, all packed with
  zstd, the zip method 93. The `unzip` and `tar` of macOS cannot open them, and neither can
  the `zipfile` of Python 3.13 alone: it raises `NotImplementedError`.
- **The search removes no trace.** There were 11 trace files before each start, so one more
  than Inspect keeps. After it the same 11 were there, with the same names and times. No new
  one was made. The search imports Inspect, and does not start its logger, which is what
  removes and makes traces.
- **A log that a killed process left behind.** Inspect writes a log first as
  `.inspect_tmp_<random>.writing`, by its source. After the first review the log of dry run 21 was
  copied under such a name: the key of the judge is found in it, with 14 members read. A half one
  is named as not read, with the exit code 2. That a killed run really leaves such a file was not
  tried.
- Dry run 37, one shell from the beginning to the end, in a made-up terminal: both keys typed
  with `read -rs`, a run of 3 questions whose stand-ins repeat both keys, then the search. It
  found both. Then `unset EVALUATION_JUDGE_API_KEY` and the search again: it asked "Type the
  key of the judge:" and found the same. No key was on the screen or in `~/.zsh_history`.

### 2.6 What was surprising, and stays open

None of it stops step 5, and none was mended in the preparation. **The first two are mended
since, with #67**: section 1.4. The others stay open. In the order of weight:

1. Mended. `run_questions` and `score_again` ended with 0, and with no warning, when a judge
   answers and gives no usable verdict (25, 28). `completeness_no_verdict_is_wrong: 0.000 (3 with a score)`
   then looks like a real result. It follows its definition. So the owner looks at the table
   of `show_tables` after runs 1 and 2.
2. Mended. `run_questions` ended with 0 also when nothing was scored because of errors (22, 23, 24, 32,
   34). Only the warning and the word `nan` showed it.
3. No way to go on after a failed second scoring (27) or with a stopped run.
4. Inspect keeps 10 traces. The runs of this trial pushed out all older ones, and those of its
   own first runs too.
5. A log cannot be opened by the usual tools, so a careless search says "no key".
6. After a cut answer (33) nothing in the output says that it was cut, and three requests are
   paid.
7. `compare_runs` pairs only run 1 of each question of run 3 with run 8 (60), and is of no use
   for the two logs of the controls (61).

### 2.7 Tried again with the score "not attempted"

On 2026-12-28, by the same start and with the same scripts. The only change in them: the
stand-in for the judge answers the new prompt with the planned letter "C".

| Dry run | Exit code | Seconds | Requests agent / judge |
|---|---|---|---|
| Run 1, `run_questions --ids qst_0011` | 0 | 3.7 | 1 / 3: correctness, one fact, the class |
| Run 2, `score_again <log> --judge anthropic/claude-haiku-5-5` | 0 | 2.7 | 0 / 3, the same |
| `show_tables <log>` | 0 | 3.6 | 0 / 0 |

Run 1 and run 2 each print one more line:

```
not_attempted_claude-sonnet-5-6: 1.000 (1 with a score, 0 with no score)
not_attempted_claude-haiku-5-5: 1.000 (1 with a score, 0 with no score)
```

`show_tables` prints, among the rest:

```
== Answers that the grader of SimpleQA classed as "not attempted"
                      judge  scoring  with a verdict  not attempted  share
 anthropic/claude-haiku-5-5        1               1              1  1.000
anthropic/claude-sonnet-5-6        1               1              1  1.000
The share is over the answers with a verdict, each run of a question on its own.
The figure in the log takes the average of the runs of each question first.

== What a judge could not score
                    score                       judge  scoring  with a verdict  with no verdict  share with no verdict
             completeness  anthropic/claude-haiku-5-5        1               1                0                  0.000
             completeness anthropic/claude-sonnet-5-6        1               1                0                  0.000
              correctness  anthropic/claude-haiku-5-5        1               1                0                  0.000
              correctness anthropic/claude-sonnet-5-6        1               1                0                  0.000
             single facts  anthropic/claude-haiku-5-5        1               1                0                  0.000
             single facts anthropic/claude-sonnet-5-6        1               1                0                  0.000
the class 'not attempted'  anthropic/claude-haiku-5-5        1               1                0                  0.000
the class 'not attempted' anthropic/claude-sonnet-5-6        1               1                0                  0.000
```

On that day no run at full size, no run of the controls and no run that goes wrong was tried
again. Sections 2.4 and 2.9 have those that came later. The
tests in `evaluation/tests/` cover the controls, repeated runs, a failed request and a reply that is no bare letter.

### 2.8 Ready-made ways to fail a run that scored nothing

The search by `reuse-checker`: before the fix of #67 on 2026-12-28, and again on the finished
change on 2026-12-29, which corrected the first. **It found no ready-made way that does this
job.** So the rule is the project's own: the exit code 1 when no answer is finished or a score
has no verdict at all, and a line `WARNING` when a part is missing. The count under it is not: it is
the table of `show_tables`, from `samples_df` of Inspect and `pandas`.

In Inspect 0.3.298, read in the installed source, with a small trial with judges of `mockllm`:

- `fail_on_error`, `continue_on_fail` and `score_on_error` look at errors of a sample only. In the
  trial, a judge with no verdict left no such error.
- An ordinary error that a hook raises becomes a warning of the Python logger, and the run goes
  on. One kind is raised again, also at the end of a run: `LimitExceededError`
  (`hooks/_hooks.py`, lines 1238 to 1241). So a hook could fail a run with it. Read and not
  tried. It fits badly, because the run would then report a limit that was not reached.
- "Not a number", the mark of a missing verdict, is taken out before the metrics, and the
  ready-made reducers pass over it.
- `inspect_ai.analysis` gives tables. No check and no threshold was seen in it.
- Of the commands of `inspect`, only `eval-set` was found to have an exit code from the status of
  its tasks.
- A scorer that raises an error on "not a number", with `fail_on_error`: read and not tried. It
  fits badly. The error ends the later scores of that answer, and `score_again` refuses a log
  whose status is not "success".
- The two numbers of Inspect in the results, `scored_samples` and `unscored_samples`: with repeated
  runs they count a question and not a run, and they do not show a single fact with no verdict.

Published ways of working. The pages of promptfoo and of Inspect were read through a tool that
sums a page up, on 2026-12-28 and again on 2026-12-29, so what is said of them is close and not
exact.

- No standard was found for "a run must not report success when the grader gave no verdict".
- **The closest published example is the documentation of NVIDIA NeMo Helix**, the page on a
  judge model (https://docs.nvidia.com/nemo-helix/documentation/evaluate-models/metrics/llm-as-a-judge).
  Its part on limits of tokens says that a job in which no row got a score that can be used
  keeps its result files and is reported as failed. That is close to the rule here, also in
  that the scores are kept. The page does not state it for each score on its own. The main
  agent and `reuse-checker` read this sentence in the page itself on 2026-12-29. By
  `reuse-checker`, from PyPI and not checked by the main agent: Apache-2.0, latest release
  0.12.1 of 2026-12-17. It is a second framework for evaluations, so it is not installed and
  nothing is taken from it. It supports the rule.
- promptfoo is the second example. A reply of a grader with neither a verdict nor a number is an error of
  the grader there (https://www.promptfoo.dev/docs/configuration/expected-outputs/model-graded/),
  and one failed test gives an exit code that is not 0, 100 by default, with a threshold that can
  be set (https://www.promptfoo.dev/docs/usage/command-line/). It is stricter than the rule here,
  and a whole other framework. It supports the rule and does not replace it. Nothing is taken from it.
  By `reuse-checker` on 2026-12-29: MIT, latest release 0.128.0 of 2026-12-13.
- Against a part of the rule: an article of a vendor (https://oneuptime.com/blog/post/2026-08-31-llm-evaluation-ci-regression-gate/view)
  advises to fail the job when the cover that was asked for stays incomplete. That is stricter,
  and speaks against the exit code 0 when a part of the verdicts is missing. Read by
  `reuse-checker` on 2026-12-29, and not by the main agent.
- The page "Scoring Policy" of Inspect (https://inspect.aisi.org.uk/scoring-policy.html) says how
  samples with no score are counted. It names no rule that fails a run.

Not checked, or not settled:

- The source code of NeMo Helix, and how widely it is used.
- DeepEval, Ragas and lm-eval: searched, with no clear answer.
- The issues of Inspect on GitHub: one web search, and nothing that fits.
- arXiv 2612.06967: its abstract names no such rule, and its full text was not read.

### 2.9 The dry runs of the one command

On 2026-12-29, with `runner.run_in_order` of pull request #69, at full size and with the class
"not attempted". No real model and no real key.

How they were started:

- In an interactive `zsh -f` in a made-up terminal, with the line of section 1.8, word for word,
  `caffeinate -i` included.
- The shell got the same variables as in section 2.1: four of the owner's shell, the two addresses
  of the stand-ins, two made-up keys, the two folders and `NO_PROXY`.
- A second process made the files of the waits. Ctrl-C was typed into the terminal.
- The stand-ins counted each request under the start that ran.

| Dry run | Exit code | Seconds | Requests agent / judge | Searches | Traces |
|---|---|---|---|---|---|
| No stop | 0 | 103 | 169 / 3,487 | 11 | 5 |
| The 5th request of start 8 fails with 400 | 1 | 79 | 43 / 1,953, of which 0 / 8 in start 8 | 8 | 4 |
| Goes on, `--from-start 8` | 0 | 32 | 126 / 1,542 | 4 | 1 |
| The file that stops, at the first wait | 1 | 36 | 43 / 263 | 3 | 2 |
| Goes on, `--from-start 4` | 0 | 186, with a wait for a file made by hand | 126 / 3,224 | 8 | 3 |
| Ctrl-C at the 10th question of start 3 | 130 | 20 | 11 / 44 | 3 | 2 |
| The agent gets 401, and the stand-in repeats the key | 1 | 11 | 3 / 0 | 1 | 1 |
| Ctrl-C at the 5th question of start 3, on the last code of the first form | 130 | 20 | 6 / 25 | 3 | 2 |

After the round of fixes, on the last code, on the same day. The traces were not counted, because
tests ran at the same time:

| Dry run | Exit code | Seconds | Requests agent / judge | Searches |
|---|---|---|---|---|
| No stop, and the same line pasted two times | 0, then 1 | 110 together | 169 / 3,487, and none for the second line | 11 |
| Goes on from the day above, `--from-start 10` with its log of start 3 | 0 | 24 | 126 / 1,028 | 2 |
| `kill` of the command at the 10th question of start 3 | 130 | 23 | 11 / 44 | 3 |
| The agent gets 401, and the stand-in repeats the key | 1 | 11 | 3 / 0 | 1 |

The requests of the day with no stop, for each start. They are those of section 1.3:

| Start | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Agent | 1 | 0 | 42 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 126 |
| Judge | 3 | 3 | 257 | 257 | 584 | 584 | 257 | 257 | 257 | 257 | 771 |
| Which judge | Sonnet | Haiku | Sonnet | Haiku | Sonnet | Haiku | Sonnet | Haiku | Sonnet | Haiku | Sonnet |

- The two parts of the day that was stopped at the wait add up to 169 / 3,487. So do the two parts
  of the day that failed, without the 8 requests of the failed start.
- The last lines. No stop: `== All is done`, with what the owner does next. Failure:
  `STOPPED: Start 8 of 11 ended with the exit code 1.` The wait:
  `STOPPED: The main agent said stop. Planned line 1: stop.` Ctrl-C:
  `STOPPED: Ctrl-C was pressed. The search for the keys ended with the exit code 0.`
- No made-up key was on a screen or in a file of the output. Every search was clean, but for the
  run with 401. There it found the key of the agent in one `events.jsonl`, 6 times, and the last
  line named both: the failed start and the search.
- After Ctrl-C, Inspect wrote the log of what was done, and no process was left running.
- The last code of the first form differs from the other runs of the first table in one printed
  line, the one that names the file.
- With real logs, four named logs of a wrong start and a second judge that is the first one were
  each refused before anything started. After the find in the run with 401 the last lines were those
  of a found key.

Two faults of the script that drove these runs, and not of the command. It hung after the first day
with no stop, because it did not read the made-up terminal to its end; the script was mended and
the day was run again, and the table has the second try. And in the run from start 4 its second
process took the wait of the earlier part for the new one, so the file of the second wait was made
by hand.

`reviewer` ran the line of the owner too, on the first form, with a slow stand-in: one Ctrl-C, two of
them, and a closed terminal. Section 1.8 has what it saw.

Not tried: a real provider, a day as long as a real one, and `kill -9`.

## 3. What leaves the machine in a real run

Taken on 2026-12-28 from the 3,980 requests that the stand-ins got in the dry runs, and from the
seven of section 2.7 for the score "not attempted". A real run sends the same, by the same start,
to `https://api.anthropic.com`.

### In one list, for the question to the owner

To one address, the provider Anthropic at `https://api.anthropic.com/v1/messages`, go:

1. the two keys, each in a header;
2. the system prompt of the product;
3. the 42 test questions;
4. the 42 expected answers and the 173 facts (to the judges only);
5. the answers that the agent wrote (to the judges);
6. three judge prompts: the two of the dataset, and since the score "not attempted" the grader
   of SimpleQA, a published text whose examples name real public persons;
7. the short texts of the controls: "I do not know", "Solution" and a full stop;
8. the local time of this computer with its distance from UTC, in front of each question;
9. headers that name the kind of system, the kind of processor, and the versions of
   Python, of the runtime and of the package;
10. a random id for each conversation, and one for each request to a judge.

As with every request, the provider also sees the internet address of the connection.

**Not sent**: no document of the test set, since this run has no knowledge; no file name,
no path, no name of the computer or its user; no ids of questions or documents.

### 3.1 The agent, `claude-haiku-5-5`

| What | Where it comes from | License |
|---|---|---|
| System prompt, 255 characters | `DEFAULT_SYSTEM_PROMPT` in `backend/app/config.py` | the project's own |
| `<current_datetime>...</current_datetime>`, the local time to the millisecond and the distance from UTC | the runtime of the SDK adds it | - |
| One question, 72 to 351 characters | `test_documents/chosen_questions.jsonl`, 42 of the 500 questions of EnterpriseRAG-Bench | MIT |
| Settings: the name of the model, 128,000 output tokens, temperature 1, thinking "adaptive" with a summary, effort "medium", stream, two marks for the cache | the runtime | - |

Each question is a conversation of its own, so no question carries another. If an answer
is cut at the limit of tokens, the runtime sends the cut answer again with a short
request to go on.

Headers, and the kind of value:

| Header | Kind of value |
|---|---|
| `x-api-key` | **the key of the agent** |
| `x-client-session-id` | a random id, one for each conversation. It is also the name of the folder in `evaluation/runs/` |
| `user-agent` | the name and version of the runtime, `copilot-agent-runtime/...` |
| `anthropic-version`, `anthropic-beta` | the version of the interface, and two switches of it |
| `x-initiator` | `user`, or `agent` when the runtime goes on by itself |
| `x-interaction-type` | a fixed word |
| `accept`, `accept-encoding`, `content-type`, `content-length`, `host` | the usual ones of a web request |

No header of the agent names the system or the processor with this version of the runtime.

### 3.2 The judges, `claude-sonnet-5-6` and `claude-haiku-5-5`

Each request is one message with a filled prompt. No system prompt, no mark for the
cache, no local time.

| What | In which request | Where it comes from | License |
|---|---|---|---|
| The prompt for correctness | correctness | `evaluation/judge_prompts/correctness.txt`, from EnterpriseRAG-Bench | MIT |
| The prompt for one fact | each fact | `evaluation/judge_prompts/one_fact.txt`, the same source | MIT |
| The grader of SimpleQA with its instructions, 5,964 characters | the class "not attempted" | `evaluation/judge_prompts/simpleqa_grader.txt` and `simpleqa_instructions.txt`, from `inspect_evals` 0.30.0, by origin from `openai/simple-evals` | MIT |
| The question and the expected answer | correctness, the class | `chosen_questions.jsonl` | MIT |
| One fact | each fact | `chosen_questions.jsonl` | MIT |
| The answer of the agent | all three | written by the model in the run | - |
| In the controls, in the place of an answer: the expected answer, that of another question, or a short text | all three; one fact only for the expected answer | `chosen_questions.jsonl`, and three texts in `runner/run_controls.py` | MIT; the project's own |
| Settings: the model, 8000 output tokens, no stream, thinking "adaptive", an empty list of tools | all three | the settings and Inspect | - |

`docs/sources.md` has the rows of the dataset. The people and companies in it are made up
by its authors.

Headers, and the kind of value:

| Header | Kind of value |
|---|---|
| `authorization` | **the key of the judge**, behind the word "Bearer" |
| `user-agent` | the name of the package and its version |
| `x-stainless-os`, `x-stainless-arch` | **the kind of system and of processor**, such as macOS and an Apple chip |
| `x-stainless-lang`, `-runtime`, `-runtime-version`, `-package-version`, `-async` | the language, the version of Python and of the package |
| `x-stainless-retry-count`, `-timeout`, `-read-timeout`, `-raw-response` | how often it was tried, the time limits, a fixed word |
| `x-irid` | a random id for each request; what it is for was not read |
| `anthropic-version`, `anthropic-beta` | the version of the interface, and a switch |
| `accept`, `accept-encoding`, `connection`, `content-type`, `content-length`, `host` | the usual ones |

### 3.3 Does anything go to another address?

This preparation did not capture network traffic. Earlier trials of the project say:

- **The agent with the real model**, 2026-12-24 (`sdk_2_0_16_trial.md`, "The conversation
  with the real model"): 2 requests to the provider, and none to another address. A
  second listener stood in the place of a proxy and would have recorded one.
- **The same runtime against a stand-in**, the same note, part 8: about 190 looks at the
  open connections in each of two runs, only connections to the stand-in. The runtime
  says of itself `"errorReporting": "enabled"`. What it would send, and when, is not
  known. Nothing was seen.
- **The whole command of the evaluation**, 2026-12-26 (`docs/tasks.md`, record of step 1 of
  task 5): all 42 questions ran with every connection to another computer refused.
  This shows that none is needed, and not that none was tried.
- **Both judges** the same way (record of step 2): 18 requests each, all answered.
- **Inspect**: its telemetry is off unless the variable `INSPECT_TELEMETRY` is set, by a
  search of its source (the same record). The inner shell does not set it.
- The price list is inside `genai-prices`. The part that fetches newer prices is never
  started (`runner/prices.py`).

So: no request to another address was ever seen. That none can happen is not proved.

What the provider does with the texts after it got them was not looked at here.

### 3.4 What stays on this computer

| Files | What they hold |
|---|---|
| `evaluation/logs/*.eval` | The questions, expected answers, facts, answers, the full prompts and replies of the judges, tokens, times, the settings without the keys, the address of the provider, **the address of the git remote, and paths of this computer with the user's name** |
| `evaluation/logs/*.csv` | The tables of `show_run` and `compare_runs` |
| `evaluation/runs/<time>-<id>/sessions/session-state/<id>/` | One folder for each conversation: `events.jsonl` with the question, the time line, the answer and the tokens; `workspace.yaml`; an index; lock files. Paths of this computer too. **The key of the agent, if the provider repeats it in an error** |
| `~/Library/Application Support/inspect_ai/traces/` | One file for each start of a run or of the controls: names, times, ids of questions, texts of errors. The newest 10 only |
| `~/Library/Application Support/inspect_ai/view/last-eval-result` | The path of the last log |
| The terminal tab | What the commands print. No key |

Git ignores `evaluation/logs/` and `evaluation/runs/`. They are plain text or can be
unpacked by anybody who can read them. They go when the worktree is removed.
Do not hand on a log without a look: it names the user's folder.

## 4. The estimate of the cost

Made on 2026-12-28 by a small script; section 4.3 says how it worked. It was worked out again on
the same day with the score "not attempted", by a changed copy of the script, `count_estimate.py`,
which is not in the repository. Without the new score the copy gives the old figures again, digit
by digit. **Everything here is an estimate.** No tokenizer was used and no real model was asked. US dollars.

The provider can count the tokens of a prompt itself, free of charge, for both models
(https://platform.claude.com/docs/en/build-with-claude/token-counting, read on 2026-12-28; it
calls its own result an estimate). The installed package `anthropic` has it as
`messages.count_tokens`. It was not used, because it needs a real key and sends the prompts to
the provider, and this preparation does neither. It would take the place of the assumed ratio.
It cannot say how long an answer is, which is the weak point here. Not tried. A caution from the
check for hand-made parts: the function of Inspect for the same falls back to 4 characters for a
token when the call fails.

A **token** is a piece of text of about 2 to 3 characters. The provider is paid for each
token that it reads (input) and writes (output). What a model thinks before it answers
counts as output.

### 4.1 The result

With the numbers that the owner chose: 3 scorings in all by each judge, and 3 runs of each
question in the repeated runs.

| Run | Requests agent / judge | Low | **Expected** | Every answer at its limit, nothing tried again | Upper bound |
|---|---|---|---|---|---|
| 1 and 2. Small run and small scoring | 1 / 6 | $0.01 | **$0.02** | $0.39 | $44 |
| 3. The run with no knowledge, scored by Sonnet | 42 / 257 | $0.61 | **$1.51** | $28.96 | $2,860 |
| 4. The scores of Haiku | 0 / 257 | $0.03 | **$0.05** | $1.31 | $656 |
| 5. The controls, Sonnet | 0 / 584 | $2.01 | **$3.86** | $48.96 | $588 |
| 6. The controls, Haiku | 0 / 584 | $0.10 | **$0.14** | $2.45 | $29 |
| 7. Two more scorings by each judge | 0 / 1,028 | $1.26 | **$3.11** | $55.17 | $6,555 |
| 8. The repeated runs, 3 of each question | 126 / 771 | $1.82 | **$4.53** | $86.88 | $8,580 |
| 9. The tables | 0 / 0 | $0 | **$0** | $0 | $0 |
| **Sum** | **169 / 3,487** | **$5.83** | **$13.23** | **$224** | **$19,312** |
| Sum before the score "not attempted" | 169 / 2,693 | $3.34 | $9.11 | $178 | $16,166 |

The new score adds 794 requests and about $4.12. Nearly half of it is in the controls, $1.79:
207 of the requests of each judge there. Each prompt is long, about 3,000 tokens, because the
text of the grader is.

How to read it:

- **Expected: about 13 dollars.** Sonnet as the judge is about 97 percent of it. The agent
  itself costs about 5 cents in all.
- **The upper bound is no forecast.** It is what the code does not forbid: every request at
  its limit of output tokens, every request sent as often as the code can send it, and
  every answer three times 128,000 tokens long and then read by the judge for each fact.
  All of that together would have to happen in each of 3,656 requests. The time limits of
  the code would stop most of it, and they are not counted here.
- The column before it is the same with nothing sent twice and an answer of 20,000
  characters. It is also far from likely: the real judge wrote 144 tokens for a request on
  2026-12-24, and its limit is 8,000.
- **The code has no limit on the cost.** What stops the spending is a spend limit in the console
  of the provider, and far above it the monthly cap of the account's tier: see section 1.1. The
  owner chose **50 dollars** for the workspace of this step. If the judges write twice as much as
  expected, the sum is about $20; at four times, about $35. So 50 still leaves room in both cases.
- Inspect has a limit of its own, `cost_limit`, for each sample. `prices_for_token_counts.md`
  calls it a useful guard and no hard cap. It was not used: it needs prices that are set in
  Inspect by hand, and the requests of the agent do not go through a model of Inspect, so it would
  probably cover only the judge. Unverified: that, and whether it holds during a scoring.

### 4.2 The options for the two numbers of repeats

| | Low | Expected | At the limits, nothing twice | Upper bound |
|---|---|---|---|---|
| Fixed part: runs 1 to 6 | $2.75 | $5.59 | $82 | $4,177 |
| Scorings in all by each judge: 2 | + $0.63 | + $1.55 | + $28 | + $3,278 |
| 3 (chosen) | + $1.26 | + $3.11 | + $55 | + $6,555 |
| 5 | + $2.53 | + $6.22 | + $110 | + $13,110 |
| Runs of each question: 2 | + $1.21 | + $3.02 | + $58 | + $5,720 |
| 3 (chosen) | + $1.82 | + $4.53 | + $87 | + $8,580 |
| 5 | + $3.03 | + $7.55 | + $145 | + $14,300 |
| **Whole step with 2 and 2** | $4.59 | **$10.17** | $168 | $13,174 |
| **Whole step with 3 and 3** | $5.83 | **$13.23** | $224 | $19,312 |
| **Whole step with 5 and 5** | $8.31 | **$19.36** | $337 | $31,587 |

### 4.3 How it was worked out

**The number of requests** comes from the dry runs. Each request was priced on its own, with its
own size, and the prices were added up. The requests for the class "not attempted" were not sent
at full size: there is one for each prompt for correctness, filled by the script (section 2.2).

**Input.** The characters of the real prompts, as the stand-ins got them. The 1,000
characters of the planned answer are taken out and an assumed length is put in. For each
request 20 tokens are added for what stands around the text (assumed).

| | Low | Expected | At the limits | Upper bound |
|---|---|---|---|---|
| Characters for one token | 2.8 | 2.5 | 2.0 | 2.0 |
| Length of an answer of the agent | 300 characters | 1,000 characters | 20,000 characters | 384,000 tokens |

Where the ratio comes from:

- 2.5: the provider says that 1 million tokens is about 2.5 million characters with the
  tokenizer of its models since Claude Opus 4.7. https://platform.claude.com/docs/en/models/overview,
  read on 2026-12-28. It is a statement of the vendor for text in general.
- 2.64: measured by this project on 2026-12-24 with `claude-haiku-5-5`, over 232 real requests
  with a prompt of the same dataset (`check_of_the_expected_answers.md`: 3,812,450
  characters, 1,443,711 tokens). It lies between "low" and "expected".
- That Sonnet 5.6 counts like Haiku 5.5 is assumed from the first source.

**Output**, in tokens for one request. A stand-in says nothing about it, so these are
assumptions.

| | Low | Expected | Why |
|---|---|---|---|
| Agent | 120 | 500 | Real answers of the product with this model had 15 to 531 tokens, and 989 to 1,066 for a puzzle (`sdk_trial_run.md`). With no knowledge the model may say in a few words that it does not know, or explain at length |
| Each judge, the class "not attempted" | as one fact | as one fact | **Never measured.** The reply is one letter, after the thinking. That the longer prompt brings no more thinking is assumed |
| Haiku, one fact | 30 | 150 | 144 on average in the real run of 2026-12-24, nearly all of it thinking |
| Haiku, correctness | 100 | 250 | A longer prompt, and a reply in JSON with a sentence |
| Sonnet, one fact | 40 | 300 | **Never measured here.** Its thinking is always on. Taken as twice that of Haiku |
| Sonnet, correctness | 120 | 450 | The same reason |

The figure for Sonnet is the weak point of the whole estimate. Run 1 shows it after three
requests, and run 3 after 257: `runner.show_run` gives the real tokens. So the estimate can be
corrected before run 5 starts.

**The limits and the retries**, for the upper bound:

| | Value | Where it comes from |
|---|---|---|
| Output tokens of one request of the agent | 128,000 | the runtime; seen in each request |
| Calls for one answer | 3 | the runtime goes on two times after a cut answer; dry run 33 |
| Tries of one call of the agent | 6 | one and five more; dry run 32. That each of the three calls gets six is assumed |
| Output tokens of one request to a judge | 8,000 | `EVALUATION_JUDGE_MAX_OUTPUT_TOKENS` |
| Tries of one request to a judge | 12 | 4 of Inspect (`EVALUATION_JUDGE_MAX_RETRIES` = 3), and 3 of the package `anthropic` in each; dry run 34 |
| Not counted | | 180 seconds for one try, 900 for the scoring and 1800 for a question, 120 with no event from the agent |

The upper bound also counts every failed try as fully paid. Whether a failed try is paid at
all is unverified.

**The cache.** The provider can keep a prompt for five minutes: writing it costs 1.25 times
the input price, reading it a tenth or less.

- The agent: the runtime puts two marks for the cache into each request. This model keeps
  nothing below 512 tokens (the provider's page of the model, as `sdk_2_0_1_tool_trial.md`
  read it). The largest prompt here has 674 characters, about 270 to 340 tokens. So no write
  and no read is expected in a first call. A call that goes on after a cut answer is
  long enough. The two high columns count all input of the agent at the price of a write.
- The judges: no request had a mark for the cache, because `judge.py` switches it off, and the
  real run of 2026-12-24 with the same switch had 0 written and 0 read. So no write is possible.

**The prices**, by `genai-prices` 0.4.1 in `evaluation/.venv`, with `price_of` of
`evaluation/runner/prices.py`, for 2026-12-28 and the provider `anthropic`. **Both names of the
settings got a price.** US dollars for a million tokens:

| Model | Input | Write to the cache | Output |
|---|---|---|---|
| `claude-sonnet-5-6` | 2.00 | 2.50 | 10.00 |
| `claude-haiku-5-5`, prompt up to 100,000 tokens | 0.10 | 0.125 | 0.50 |
| `claude-haiku-5-5`, prompt over 100,000 tokens | 0.50 | 0.625 | 2.50 |

The higher price of Haiku is only in the upper bound. No real prompt is near it.

### 4.4 Compared with the earlier estimate of the plan

The plan told the owner about $0.7 for one pass of both judges over the 215 requests, on
guessed sizes. For the same requests it is now $1.16 expected and $0.40 low. With the class "not
attempted" one pass has 257 requests and costs $1.55 expected and $0.63 low.

| | Earlier guess (`running_and_scoring_questions.md`) | Now |
|---|---|---|
| Input, correctness | 1,000 tokens | about 1,510: the real prompt is longer |
| Input, one fact | 800 tokens | about 825 |
| Output, correctness | 150 tokens | 450 Sonnet, 250 Haiku |
| Output, one fact | 150 tokens | 300 Sonnet, 150 Haiku |
| Questions, facts for each | 40, 4 | 42, 4.1 |

So the rise comes mostly from the thinking of Sonnet, which is an assumption. With the earlier
150 tokens the pass would cost about $0.77. New in this step and not in the $0.7: the controls,
the class "not attempted", the repeated scorings and the repeated runs.

### 4.5 What this estimate cannot know

- How long real answers are, and how much Sonnet thinks.
- How often the provider fails and a request is sent again.
- Whether a limit on requests or tokens for a minute is met. By the provider's page the lowest
  standard tier allows 4,000 requests, 2,000,000 input and 400,000 output tokens a minute for
  each of the two models (https://platform.claude.com/docs/en/api/rate-limits, read on
  2026-12-28). The runs stay far below. A new account can have less, and a sudden rise can be
  refused too. The tier of the owner's account is not known.
- The invoice. A price list is no invoice. Taxes are not in it.

### 4.6 How long each run may take: unverified

From two real figures: 232 requests to Haiku, 8 at a time, took 33 seconds; an answer of the agent
took 1 to 5 seconds. Sonnet is taken as three to five times as slow as Haiku. For the score "not
attempted" the times were raised by the share of requests that it adds. All unverified.

| Run | Time |
|---|---|
| 1 and 2 | under 1 minute each |
| 3 | 6 to 18 minutes, one question after the other |
| 4 | about 1 minute |
| 5 | 5 to 10 minutes |
| 6 | 1 to 2 minutes |
| 7, for 3 scorings in all | 6 to 12 minutes for the four starts |
| 8, for 3 runs | 18 to 54 minutes |
| Together | 40 to 100 minutes, plus typing and reading |
