---
date: 2026-12-30
type: decision
refs: [CLAUDE.md, ADR-0003, Q-004, Q-016]
---

# The canon keeps the rules, and the state gets a file of its own

## What the owner decided

**Separate them**, after the measurement that was taken when he asked why the 8,000-byte ceiling
exists: **rules 3,147 bytes, *Current state* 4,804** — the canon was 60 % state. This is a structural
change, which `CLAUDE.md` reserves to him, and he took it the morning after an evening in which
**three separate edits each had to delete a fact to afford another**.

## What was wrong, stated as a mechanism and not as a size

The ceiling was doing its job. *Rules and history have opposite life cycles, so the file that is
always loaded carries only the rules* — and the file that is always loaded had been carrying both.
Every squeeze was therefore a false trade: a fact about the referent paid for with a fact about the
factory, neither of them a rule, both of them in the file whose cost is paid in **every session**.

The ceiling could not catch that, and no higher number would have. **A ceiling bounds a file's size;
it says nothing about what kind of text is inside it.** That is the failure this change fixes, and
raising 8,000 to 12,000 would have postponed it by about three weeks.

## What was done

**`docs/current-state.md`** now holds the section, **moved unedited** — not one figure was rewritten
in the move, so nothing in it needs re-verifying. Its own header states the rule that keeps it
honest: *a rule found here is in the wrong file.*

**`CLAUDE.md`'s `Current state` is now a pointer plus the constraints that bind an agent who reads
nothing else**: nothing is a result; the three floors and the metric; the network boundary; where
rejection starts; that a result on one label is not evidence about another; and that `Q-016` is open.
Six lines, each of them an instruction rather than a fact.

| | Before | After |
| --- | --- | --- |
| `CLAUDE.md` | **7,937 B** | **4,637 B** |
| Headroom against the 8,000 ceiling | 63 | **3,363** |
| `docs/current-state.md` | — | 5,895 B, no ceiling |

**The reading order gained it as step 2**, before the logbook, so the order is now map → position →
history → product → decisions → questions → process. `docs/README.md`'s own reading order and map
gained it too.

## The part that is not cosmetic: a second ceiling

Moving the text would have decayed on its own. With 3,363 bytes free, the next agent with a fact to
record has every incentive to write it in the canon, and in two weeks the file is 60 % state again
with no test having failed.

So `tests/test_canon_size.py` gained two assertions:

- **`test_the_state_lives_outside_the_canon`** — the file exists and the canon links it. The state is
  only safe outside the canon while the canon says where it went.
- **`test_the_canons_state_section_stays_a_pointer`** — that section stays under
  **`STATE_SECTION_CEILING_BYTES = 2_000`**. It is **1,320** today.

This asserts the **shape** of the fix and not only its size, which is what the original ceiling could
not do.

## What was deliberately not done

**`CEILING_BYTES` was not lowered.** With the canon at 4,637 it could be 5,000 or 6,000, and lowering
it would lock the gain in. It is left at 8,000 for the same reason the comment beside it gives for
raising it: **it is a decision, and it has to happen where it is visible** — which means the owner's,
not an agent's, on a morning when he has already made one structural decision.

**Nothing in the moved text was edited.** Where a figure in `docs/current-state.md` disagrees with the
PRD, datasheet or logbook entry that owns it, that document wins and the state file is corrected —
which is now written in its header.

## What did not change

No code, no requirement, no criterion, no metric, and not one figure of the state itself. Every rule
that was in `CLAUDE.md` is still in `CLAUDE.md`.
