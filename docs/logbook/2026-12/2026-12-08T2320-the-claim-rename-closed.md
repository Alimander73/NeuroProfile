---
date: 2026-12-08
type: decision
refs: [Q-003]
---

# `C-n` keeps its name, and the question stops being re-measured

## The decision

Taken by the owner on 2026-12-08, on the agent's recommendation: **`C-n` is not renamed.** The
conventions in `docs/README.md` record it as closed, and the hazard is handled by a rule about how
the identifiers are written rather than by touching 70 occurrences.

> **An identifier of either series carries its noun beside it on first use in any pull request,
> issue or commit message:** *claim `C-1`*, *criterion `CA-3`*.

## Why not rename, with both numbers that decided it

The question has been open since `C-1` to `C-3` were introduced this morning, and it was raised
with the owner three times. Two measurements settled it, taken the same evening:

| Measurement | Command | Result |
| --- | --- | --- |
| The cost of renaming | `grep -ro "C-[123]" docs/ src/ tests/ \| wc -l`, `grep -rl … \| wc -l` | **70 occurrences across 12 files**, from 61 across 10 this morning |
| Whether the collision is realised anywhere | `grep -rl "C-[123]"` ∩ `grep -l "CA-[0-9]"` | **no file contains both series** |

The first number is the one that was already on the record, and on its own it argues both ways: a
cost that grows by nine occurrences in fourteen hours is a cost that will never be lower, which is
an argument for renaming *now*. The second number is the one that was never measured before, and it
is decisive: **the collision does not exist in this repository today.** Two identifier series that
never appear in the same file are not confusable in the files; they are confusable in the prose that
cites both, and no amount of renaming reaches prose that has not been written yet — whereas a rule
about how to write them does.

Against that: 70 occurrences in 12 files including `validation-protocol.md`, which is **accepted**,
and `Q-003`, which is **closed**. Renaming would mean a mechanical sweep through an accepted
document and a closed question for a hazard with no instance.

## Where the hazard is real, because it is not nowhere

One place, and it is coming rather than hypothetical: **a pull request implementing a story of a
PRD that touches the split.** It will cite `CA-n` for what the story must satisfy and `C-n` for
what the split licenses, in the same body, and that is the one context where a reader meets both
one letter apart. The rule is aimed exactly there, which is why it binds pull requests, issues and
commit messages and says nothing about the documents.

## Why closing it matters as much as the answer

This question had become a recurring tax. It appeared in the 15:00 pending table, in the 17:30
entry — which existed *because* it had been deferred twice while living only in a chat — and in
tonight's inventory, and each appearance cost a fresh `grep` and a fresh paragraph. The 17:30 entry
diagnosed the first failure correctly:

> An open question with no file disappears when the session does.

It then got the fix half right. Writing the question down stopped it disappearing, but a written
question that is re-measured every session and never answered is its own cost. **A permanent naming
convention is better decided wrongly than left open**, because the cost of the wrong name is one
rule in a conventions list and the cost of the open question is paid every time someone reads it.

## Alternatives discarded

- **Rename to `CLM-n` now.** The honest case for it: 70 is cheaper than 300, and if the collision
  ever bites, this evening was the cheapest moment it will ever be. Rejected on the second
  measurement — the collision is realised in zero files — and because it would sweep an accepted
  document and a closed question.
- **Rename only in future documents, leaving `C-` where it is.** Rejected outright: two names for
  one concept is strictly worse than either name, and the series convention says identifiers are
  never renumbered and never reused.
- **Leave the question open and decide it when a pull request actually cites both.** Rejected. That
  is the status quo, it has cost three conversations, and the moment it describes — a pull request
  mid-flight citing both series — is the worst possible moment to rename 70 occurrences.
- **A test asserting that no file contains both series.** Considered and rejected: it would freeze
  a property that is true by accident of where the identifiers currently live, and the first
  legitimate document that discusses both — this kind of entry, for instance — would fail it. The
  17:30 entry already reached the same conclusion about asserting prose agreement, and it holds
  here: not every rule should become a check.

## What was measured

| Claim | Command |
| --- | --- |
| 70 occurrences across 12 files | `grep -ro "C-[123]" docs/ src/ tests/ \| wc -l`, `grep -rl … \| wc -l` |
| No file holds both series | `for f in $(grep -rl "C-[123]" docs/ src/ tests/); do grep -q "CA-[0-9]" "$f" && echo "$f"; done` → no output |
| Suite and contract pass, **116 passed** | `uv run --frozen pytest -q` |
| Lint and format clean | `uv run --frozen ruff check .`, `uv run --frozen ruff format --check .` |

## What was deliberately not done

- **No occurrence of `C-1`, `C-2` or `C-3` was touched**, anywhere. That is the decision, not an
  omission.
- **No check was added.** See the fourth discarded alternative.
- The rule binds pull requests, issues and commit messages. **It is not enforced by anything**, and
  it is not the kind of thing a test can reach. Stated plainly rather than implied, because this
  repository has spent the day finding rules with nothing behind them.

## Pending

Nothing. This question is closed, and it is the point of the entry that it stops being carried.
