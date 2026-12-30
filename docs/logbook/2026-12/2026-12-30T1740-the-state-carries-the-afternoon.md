---
date: 2026-12-30
type: note
refs: [current-state.md, "#155", "#175", "#176", PRD-001, PRD-004]
---

# The state file carries the afternoon, including the thing its absence had hidden

`docs/current-state.md` was written at 14:07 and the repository changed three times after that:
`#155` closed, a recording the suite can read appeared, and `#176`'s rule decided what a refusal
means. None of it was in the file, which is a claim about **now**.

Leaving it would have been **the failure mode this day documented twice**: a statement that was
exact when written and that nobody revisited when the thing it described moved. The file exists to
be corrected in place — a correction replaces the claim it corrects instead of sitting beside it
dated — and it has **no ceiling**, so a fact enters without another being deleted to pay for it.
Three paragraphs went in; nothing was removed.

## What was added

- **The command refuses rather than raising** (`#155`), in both places samples are read, with the
  promise *nothing was written* kept by unlinking every partial.
- **What a refusal means** (`#176`): the two bases, and the measurement that made the change
  narrower than the issue promised — ten families counted, three whole refusals and two splits
  read, and **five guards that no file can arrange** and whose traceback is correct. `#175` closed
  on option A with its own measurement: ten `raise KeyError` in five modules.
- **The suite can read a recording**, with the fixture's own figures, and what its absence had
  hidden.

## The last of those is the line worth re-reading in a month

**`EXIT_OK` appeared in no test of `neuroprofile features`.** Every automated test of that command
asserted a *refusal*; its criteria were ticked by running it on the real copy **by hand**, which is
what `PRD-001`'s `CA-6` exists to forbid — the whole suite passes with no network and with
`data/raw/` absent. That was true on 2026-12-28 when `PRD-004` was accepted, and nobody could see it
without going looking, because a suite of 1,238 passing tests looks like coverage.

Writing it into the state is the point: not as blame for a day that is finished, but so that the
next PRD's criteria are not ticked the same way.

## Checked, not assumed

While writing this the citation `CA-6` was almost left bare. **Three PRDs have a `CA-6`** —
`PRD-001`'s is the suite without `data/raw/`, `PRD-002`'s is this layer rejecting nothing,
`PRD-004`'s is the 13 rejected epochs — so the one meant is named with its PRD. A bare criterion id
in a file this size is a reference that resolves to the wrong thing.

Nothing in `src/` changed. **No result, no metric, no split, no model.**
