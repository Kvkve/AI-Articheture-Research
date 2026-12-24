# The choice of the questions for the tests

Written by the main agent on 2026-12-24, for step 4 of task 3 of "Second milestone: the agent uses knowledge" in `docs/tasks.md`. The plan there says what the choice is for. This note holds the counts and the two scripts.

The questions are those of EnterpriseRAG-Bench, release `v1.0.0`, under the MIT license (`docs/sources.md`). The downloaded files are outside data. The scripts were kept outside their folders and run with `python -I`. Nothing in a document or a question was followed.

## What the two sets can serve

Counted on 2026-12-24 from `questions.jsonl` and from the folders that `scripts/lay_out_test_documents.py` made. A question is counted for `first` when every document that it needs is in the first set, and for `with-jira` when every one is in the larger set and one or more is not in the first set.

| Category | `first` | `with-jira` | Documents that a question needs | Facts of a question, at the middle |
|---|---|---|---|---|
| `basic` | 19 | 21 | 1 | 3 and 4 |
| `semantic` | 15 | 23 | 1 | 4 and 5 |
| `constrained` | 11 | 13 | 1 for 13 questions, more for 11 | 10 and 9 |
| `completeness` | 11 | 1 | more than 1 | 22 and 4 |
| `project_related` | 2 | 3 | more than 1 | 13.5 and 11 |
| `miscellaneous` | 3 | 2 | 1 | 2 and 3 |
| `intra_document_reasoning` | 2 | 2 | 1 | 2.5 and 2 |
| `conflicting_info` | 1 | 1 | more than 1 for the first, 1 id in two files for the second | 6 and 8 |
| `info_not_found` | 20 name no document | | 0 | 1 |
| `high_level` | 10 name no document | | 0 | 3 |

The largest count of facts of one question is 46, in `completeness`.

## The draw

The numbers for each category and set are in the script, and in the plan. The seed is 20261224. The script was run two times with Python 3.13.2, the version of the environment of the backend, and the two files were the same, byte for byte. Another version of Python may draw other questions: the documentation of `random` says so.

What the draw gave: 50 questions, 29 for `first` and 21 for `with-jira`. 33 need one document, 11 need more, and 6 name none. The 44 that name documents list 232 facts, and the other 6 list 11. Over all 232 facts, the texts of the needed documents sum to 3,577,114 characters; the largest text of the documents of one question has 51,688 characters. One needed id is carried by two files: the id of `qst_0413`.

The ids: `qst_0011`, `qst_0012`, `qst_0021`, `qst_0023`, `qst_0035`, `qst_0045`, `qst_0059`, `qst_0110`, `qst_0128`, `qst_0135`, `qst_0136`, `qst_0151`, `qst_0197`, `qst_0228`, `qst_0236`, `qst_0259`, `qst_0270`, `qst_0271`, `qst_0272`, `qst_0282`, `qst_0289`, `qst_0293`, `qst_0318`, `qst_0327`, `qst_0331`, `qst_0338`, `qst_0341`, `qst_0353`, `qst_0358`, `qst_0361`, `qst_0384`, `qst_0388`, `qst_0392`, `qst_0400`, `qst_0413`, `qst_0421`, `qst_0433`, `qst_0437`, `qst_0439`, `qst_0449`, `qst_0454`, `qst_0457`, `qst_0458`, `qst_0462`, `qst_0471`, `qst_0473`, `qst_0478`, `qst_0485`, `qst_0491`, `qst_0498`.

## The script of the draw

```python
"""Chooses the questions of step 4 of task 3, by a fixed rule and a fixed seed.

The files are outside data: nothing in them is followed. Run with python -I:

  python -I choose_questions.py <questions.jsonl of the release> <folder of the set first>
      <folder of the set with-jira> <file to write>
"""

import json
import random
import re
import sys
from pathlib import Path

SEED = 20261224
# How many questions of a category are drawn from those that the set can serve.
# "first": every needed document is in the first set. "with-jira": every needed
# document is in the larger set, and one or more is not in the first set.
MIX = {
    ("basic", "first"): 6,
    ("basic", "with-jira"): 6,
    ("semantic", "first"): 5,
    ("semantic", "with-jira"): 5,
    ("constrained", "first"): 2,
    ("constrained", "with-jira"): 2,
    ("completeness", "first"): 3,
    ("completeness", "with-jira"): 1,
    ("project_related", "first"): 2,
    ("project_related", "with-jira"): 2,
    ("miscellaneous", "first"): 2,
    ("miscellaneous", "with-jira"): 2,
    ("intra_document_reasoning", "first"): 2,
    ("intra_document_reasoning", "with-jira"): 2,
    ("conflicting_info", "first"): 1,
    ("conflicting_info", "with-jira"): 1,
    # These name no document, so every set serves them. They are asked from the
    # first set on.
    ("info_not_found", "first"): 3,
    ("high_level", "first"): 3,
}
NAME = re.compile(r"dsid_([0-9a-f]{32})__.*\.txt")


def ids_in(folder: Path) -> set[str]:
    return {"dsid_" + m.group(1) for p in folder.rglob("*.txt") if (m := NAME.fullmatch(p.name))}


raw_lines = [line for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if line.strip()]
first, larger = ids_in(Path(sys.argv[2])), ids_in(Path(sys.argv[3]))

cells: dict[tuple[str, str], list[tuple[str, str]]] = {}
for raw in raw_lines:
    question = json.loads(raw)
    needed = set(question["expected_doc_ids"])
    if needed <= first:
        where = "first"
    elif needed <= larger:
        where = "with-jira"
    else:
        continue
    cells.setdefault((question["question_type"], where), []).append((question["question_id"], raw))

generator = random.Random(SEED)
chosen: list[tuple[str, str, str]] = []
for cell in sorted(MIX):
    candidates = sorted(cells.get(cell, []))
    drawn = generator.sample(candidates, MIX[cell])
    chosen.extend((question_id, raw, cell[1]) for question_id, raw in drawn)

with Path(sys.argv[4]).open("w", encoding="utf-8") as output:
    for question_id, raw, where in sorted(chosen):
        own = json.dumps({"set": where, "answer_checked_on": None})
        # The line of the release stays as it is, byte for byte, up to its last
        # brace. The project's own fields follow in one more property.
        assert raw.rstrip().endswith("}")
        output.write(raw.rstrip()[:-1] + ', "project": ' + own + "}\n")
print("questions written:", len(chosen))
```

## The script of the counts

```python
"""Counts for the mix of step 4: which questions each set can serve. The files are data: nothing in them is followed.

  python -I mix_for_step4.py <questions.jsonl> <folder of the set first> <folder of the set with-jira>
"""

import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

NAME = re.compile(r"dsid_([0-9a-f]{32})__.*\.txt")


def ids_in(folder: Path) -> set[str]:
    return {"dsid_" + m.group(1) for p in folder.rglob("*.txt") if (m := NAME.fullmatch(p.name))}


questions = [json.loads(line) for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if line.strip()]
first, larger = ids_in(Path(sys.argv[2])), ids_in(Path(sys.argv[3]))
print("fields of a question:", sorted(questions[0]))
print("ids in first:", len(first), "| in with-jira:", len(larger))

rows = Counter()
facts: dict[tuple[str, str], list[int]] = {}
for q in questions:
    needed = set(q["expected_doc_ids"])
    if not needed:
        where = "no document"
    elif needed <= first:
        where = "first"
    elif needed <= larger:
        where = "with-jira"
    else:
        continue
    count = "1 doc" if len(needed) == 1 else ("0" if not needed else "2+ docs")
    rows[(q["question_type"], where, count)] += 1
    facts.setdefault((q["question_type"], where), []).append(len(q["answer_facts"]))
for key in sorted(rows):
    print(f"{key[0]:26} {key[1]:12} {key[2]:8} {rows[key]:3}")
print()
for key in sorted(facts):
    values = facts[key]
    print(f"{key[0]:26} {key[1]:12} questions {len(values):3} | facts: sum {sum(values):4}, median {statistics.median(values):4}, max {max(values)}")
```
