# Project rules

A personal research project. It studies and tests the architecture of an AI agent platform. It produces a working proof of concept (PoC) and research notes with sources. The owner is not a professional developer: "the owner understands it" is a goal equal to "the feature works".

These rules apply to every AI tool. The project's purpose, target architecture and scope are in `README.md`. Dates and times use US Eastern Time.

## Hard limits

- **No company content.** No real company names, internal system names, repository names, data or screenshots.
- **Cite sources.** Give the link and access date for anything quoted. Mark unverified claims "unverified". Check the license before borrowing code or using outside data, such as a set of documents for tests: MIT, Apache-2.0 and BSD are fine; ask the owner about any other. A package that is installed and used as it is, with no code copied from it and no file of it changed, may also be under BlueOak-1.0.0, the Unlicense, MIT-0, 0BSD, MPL-2.0, CC-BY-4.0, ISC, PSF-2.0, Zlib, CC0-1.0 or CNRI-Python, and so may the packages that it brings with it. A part that such a package holds inside its installed files, such as a compiled library, may also be under GPL-3.0-or-later with the GCC Runtime Library Exception 3.1, under the Unicode license (Unicode-3.0 or Unicode-DFS-2016), or under Apache-2.0 with the LLVM exception. SQLite, which its authors placed in the public domain, may be used as it is, as Python brings it in its module `sqlite3`, with its full-text search FTS5. This names SQLite only. The packages of the section `main` of Debian that the base image of the product brings, or that the build file of the product installs with `apt`, may be used as they are, under the terms that Debian records for them. They are read one time for each release of Debian that the product uses, and when the build file adds a package, and the research notes name the base image, the packages and the day of the read. A part of such a package whose terms limit who may use it or for what is still asked first. This holds while the image is passed on to nobody: before it is given to others, ask the owner. Do not use anything that has no license. Check the license during the research, before the first use. Record borrowed code and outside data in `docs/sources.md`, with the source, the version, the license and the date it was checked.
  - A tool is a package that runs only on the owner's computer and in the checks, and that the product does not hold: the tools of the checks, and the packages of `evaluation/`. The product is what the image holds and what the page sends to a browser, also code that a build tool leaves in the page.
  - A program that a tool downloads by itself when it is installed or when it runs, and that no lock file names, such as the browser of a test tool, counts as a tool of its own. A package that a package manager installs is not meant here.
  - The tool itself needs a license of the list. A tool that is only run, of which no code is copied and nothing is passed on, may also be under any other free or open-source license, as this file defines it. For a part inside a tool, the list does not apply. Before the install, read which parts the files of the tool hold or name, and under which terms, also a part for which no license is named, and record them in the research notes and in `docs/sources.md`.
  - Ask the owner first when the terms of a part limit who may use it or for what, such as non-commercial use only, or when a part is under terms that are not a free or open-source license, such as a license agreement of a company or of a person.
  - When no license is named for a part, or it is not clear which terms hold, such as a file that says that its content comes from another source: record the part and tell the owner in the next report. The work does not stop for it. A part inside a tool for which no license is named is the one exception to "Do not use anything that has no license".
  - A free or open-source license is one that the Open Source Initiative approves, that the Free Software Foundation marks as free, or that the Blue Oak Council rates; for a text, a picture or data, also a Creative Commons license that allows commercial use and changed copies. A clear statement by the authors or the maintainers of a part that it is in the public domain counts as one too. A file with no notice of its own counts as under the license of its package, unless something points to another source.
  - Before a tool goes into the repository, the image, the page or a package, the list applies to it again.
- **Use mature outside work first.** The project finds mature outside work, records it and uses it. It does not build a part from nothing when a mature option exists. This holds for code and for ways of working. "Mature" means: a license that this file accepts, upkeep that is still active, use by others that can be shown, and documentation.
  - Before a part is designed, research what exists for it: frameworks, libraries, open-source projects and published methods. Start with what the tools already chosen offer for it.
  - Compare three candidates or more where they exist. Do not take the first one that fits. For each, note the license, who maintains it and the date of its latest release, how widely it is used, how well it fits, what data leaves the machine, and the cost. Look for criticism too. The comparison goes into the research notes.
  - Record the choice in `docs/sources.md`: for each part of the product, the framework or project that it uses or follows, with the version, the license, the link and the date.
  - The project's own code is allowed in two cases. One is code that only connects outside parts to each other. The other is a part for which the research found no mature option that fits, when the record names what was read and why each candidate did not fit. Any other hand-made part is reworked.
  - A party that did not design or write the part checks it for hand-made parts, two times: in the plan of a task before the build starts, and in the change before it is merged.
  - Parts built before 2026-12-21 are checked once. The owner chooses which of them are reworked.
- **One writer at a time.** Only one party changes code at any moment: the owner, the main agent, or one subagent.
- **Do not change the checks to pass the checks.** Do not edit or delete tests, check configuration or acceptance criteria to get a pass. If you cannot pass honestly, stop and explain.
- **No new documents outside the document map.** Ask the owner before adding a new kind of document.
- **Do not say "done" without verifying.**

## Ask before deciding

- Ask the owner first, and do not choose yourself, when:
  - an instruction can be read in more than one way and the readings lead to different work;
  - something the owner did not mention would change what gets built;
  - a design or technology choice has more than one workable option;
  - an action is hard to undo.
- Small details inside an approved plan that have a common default can be done directly. List the assumptions you made when you report.
- When you ask, give the options, the cost of each, and a recommendation.
- A subagent cannot ask the owner. In the cases above it stops and reports to the main agent.

## What needs the owner's approval

Design decisions, milestone plans, changes to this file and to `CLAUDE.md`, and actions that cannot be undone, such as deleting data or rewriting git history. Work inside an approved plan does not need item-by-item approval.

## Branches and merging

- `main` holds approved work. Do not push to `main` directly.
- Do each piece of work on its own branch. When it is ready, open a pull request to `main`.
- A pull request is merged only when the owner agrees. The owner merges it, or tells the main agent in the conversation to merge it.
- One agreement covers one pull request. The owner may say that pull requests are merged without a question for a time, and under which conditions. `docs/status.md` records those words, what they cover and when they end.
- Before asking the owner to agree, the main agent says in Chinese what the pull request changes.
- The main agent does not merge while an automatic check fails.

## Language

Files in this repository are in English. Two kinds are in Chinese: the owner's learning notes in `docs/learning/`, and research reports written for the owner to read. Conversation with the owner is in Chinese. Explain each rule or decision to the owner in Chinese before asking for approval. Write English in short sentences with common words. Do not make up abbreviations or short labels for stages, tasks or parts of the system. Use plain names.

## Document map

| When | Read | What it holds |
|---|---|---|
| Starting a session | `docs/status.md` | Where the work stands, the next step, how to run and verify |
| Choosing what to do next | `docs/tasks.md` | Milestones and the task list |
| You need the purpose, target architecture or scope | `README.md` | Project background |
| You need to know what is built now and where its code is | `docs/architecture.md` | One diagram of every component that is built and how they connect; a table of where the code of each component is |
| Making or changing a design choice | `docs/decisions/README.md` | Index of decisions; each decision is a file in the same folder |
| You need evidence or want to cite something | `docs/research/reports/` | Research reports; raw notes are in `docs/research/research_notes/` |
| Choosing or borrowing outside work, or checking what a part is built on | `docs/sources.md` | What each part of the product uses or follows; third-party sources and licenses |
| Explaining to the owner or reviewing a lesson | `docs/learning/` | The owner's learning notes (created at first use) |

## Keeping documents in order

- Rewrite `docs/status.md` in full at the end of each session. Do not append. Git keeps the history.
- Prune this file and `CLAUDE.md` at the end of each milestone. Rule files grow over time.
- Decision records:
  - Write one only for a choice about the design of the product that has real alternatives and would be costly to change later. Small choices do not get one. Rules about how the work is done are not decisions: change the rule in this file or in `CLAUDE.md`, and give the reason in the commit message.
  - One decision per file, numbered in order. Update the index in `docs/decisions/README.md` in the same change.
  - Status is one of three. "Proposed" is for reference only. "Accepted" must be followed. "Superseded" is history only. Only the owner can make a decision "Accepted".
  - A new decision that changes an old one marks the old one "Superseded" in the same change. Each links to the other.
  - If a task conflicts with an accepted decision, or two accepted decisions conflict, stop and ask. Do not pick one.
  - The owner can change any decision at any time. Record the change as a new decision and list the finished work it affects.
  - Review all accepted decisions at the end of each milestone.
- Lessons do not get their own file. Turn a lesson into an automatic check, a line in this file, or an edit to an existing document. If none fits, do not record it.
- `docs/learning/` records the owner's understanding, with dates. It is not a set of rules.

## Code conventions

- Comments say why, not what the code does.
- No hard-coded configuration values (addresses, keys, model names, limits). Read them from configuration.
- No placeholder implementations and no TODOs. If something cannot be finished, record it in `docs/tasks.md` and say so.

Check commands:

- `./scripts/setup.sh` installs the dependencies of the backend, the frontend and the evaluation from their lock files, and the browser that the browser test needs.
- `./scripts/check.sh` runs every check and stops at the first failure. It checks the document map and the paths in `docs/architecture.md`, then the Python code in `backend/` and `scripts/` (ruff, mypy, pytest), then `evaluation/` (its lock file, the same package versions as in the backend, ruff, mypy, pytest), then the code in `frontend/` (ESLint, the TypeScript compiler, Vitest), then one test that runs the whole product in a browser.
- The same command runs on every pull request, and before the main agent ends a turn in Claude Code.

The rules for each language are in the tool settings: `backend/pyproject.toml` and `evaluation/pyproject.toml` for Python, and `frontend/eslint.config.js` with the `tsconfig` files for TypeScript.

## Definition of done

A task is done when all four hold: it meets the acceptance criteria written for it in `docs/tasks.md`; all automatic checks pass; a party that did not write it has reviewed it; the check for hand-made parts found none, or each one it found was reworked.

A milestone is done when, in addition, the owner has read its changes and every question the owner asked about them has been answered.
