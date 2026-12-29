# Decisions

One line per decision. An "Accepted" decision must be followed. The rules for writing and changing decisions are in `AGENTS.md`.

A decision record is only for a choice about the design of the product that would be costly to change later. Rules about how the work is done are in `AGENTS.md` and `CLAUDE.md`.

Numbers 0001 to 0006 are not used. They held working rules and were removed on 2026-11-23. The next record is 0008.

| No. | Decision | Status | In one sentence |
|---|---|---|---|
| [0007](0007-two-tools-for-knowledge.md) | The agent reaches knowledge through two tools that the application defines: `search` and `read_document` | Proposed | The agent gets two tools that only read, with fixed names, arguments and result fields, and the search library behind them can change |
