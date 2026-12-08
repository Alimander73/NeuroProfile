---
date: 2026-12-08
type: note
refs: [Q-003]
---

# An identifier series that existed everywhere except in the conventions

## What was wrong

`C-1`, `C-2` and `C-3` — the three generalisation claims of the validation protocol — were
introduced on 2026-12-08 and used immediately. Measured the same day:

```
grep -rln "C-1\|C-2\|C-3" docs/ src/ tests/   # 10 files
grep -ro  "C-[123]"       docs/ src/ tests/   # 61 occurrences
```

Among those ten files: `validation-protocol.md`, which is **accepted**; `open-questions.md`, where
`Q-003` is **closed** on the strength of it; two datasheets; and six logbook entries.

And `docs/README.md`'s Conventions said:

> Identifier series are never reused and never renumbered: `PRD-`, `ADR-`, `Q-`, `DS-`.

A fifth series was in use and that line did not mention it. The line was not merely silent — it was
**incomplete as a statement of fact**, in a repository whose first rule is that the documentation is
the contract.

## What was done, and what was deliberately not

`C-` is now on that line, with what it means and where it lives.

**The rename was not decided.** The near-collision with `CA-n` — acceptance criteria inside a PRD —
was raised with the owner twice and deferred both times, and it is a permanent naming convention, so
it stays the owner's. What is recorded instead is the information needed to decide it later:

- They never appear in the same document. `C-` belongs to the validation protocol, `CA-` to a PRD.
- They are one letter apart, which is a reading hazard in a pull-request description that cites both.
- The cost of renaming, **measured rather than guessed**: 61 occurrences, 10 files, including an
  accepted document and a closed question. It was three files this morning.

## Why this entry exists at all

The defect was not that the question was open. It was that the question was open **only in a
conversation**. `docs/logbook/README.md` opens with the reason: *"The conversation is not the record:
if a decision only exists in a chat, it does not exist."*

This was its mirror image — an *undecided* thing existing only in a chat, which is worse, because a
decision at least leaves a trace in the code. An open question with no file disappears when the
session does, and the next session inherits a convention nobody remembers was provisional.

That is the sixth instance in eleven days of the same shape: the artefact looked complete. A
Conventions list reads as exhaustive precisely because it is a list.

## What was measured

| Claim | Command |
| --- | --- |
| 61 occurrences across 10 files | `grep -ro "C-[123]" docs/ src/ tests/ \| wc -l`, `grep -rln` |
| `C-` absent from the Conventions line | `grep -n "Identifier series are never reused" docs/README.md` |
| The suite and contract pass | `uv run --frozen pytest -q` — 116 passed |

Also checked, and all already recorded in the logbook rather than only in conversation: `mypy`,
branch protection, the `actions/checkout@v4` pin, and the licence. `C-` was the only thread that
existed nowhere but the chat.

## Pending

| Pending | Owner |
| --- | --- |
| Whether to rename `C-n` away from `CA-n`'s neighbourhood, now priced at 61 occurrences | the owner |
