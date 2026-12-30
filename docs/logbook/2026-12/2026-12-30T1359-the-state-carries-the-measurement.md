---
date: 2026-12-30
type: note
refs: [Q-019, Q-004, C-1, DS-003, PRD-002]
---

# The state carries the measurement, and the referent paragraph shrinks to what is true

## What changed

[`docs/current-state.md`](../../current-state.md) held a referent paragraph written across three
days, by accretion: a reading on the 29th, a correction on the 30th, each appended to the last. It
had reached the point where **the most prominent fact in it was one that had since been measured
false** — *"the referent rescales 15 of 18 participants"* — with the correction trailing behind it.

The paragraph is now three, and each says one thing:

1. **What was read**, first-hand with digests, including the two leak checks on `stage6` that had
   never reached this file: the feature selection is a **denylist**, so the absolute band-power
   columns do reach its model, and the preprocessing stack is fitted **per split with no participant
   axis**.
2. **The one divergence that stands** — `PRD-002` §3's exclusion of notch, interpolation and average
   reference — which used to be introduced as one of *"two divergences"*. It is now the only one.
3. **The one qualification that travels with the third floor** — the published 0.269 was computed on
   `ds007262` **v1.0.6**, whose amplitudes its maintainers have since corrected.

And then `Q-019`'s own arc, stated as what it is: **opened, corrected, measured, and what it feared
did not happen.**

## Why this is not just tidying

**A state file that keeps its corrections as appendices reads, to a new agent, as a file where the
first claim is the live one.** This is the same failure as the 299 bytes on the 29th and the stale
*"`Q-019` is open"* lines on the 30th — a fact stated once, then overtaken, with the overtaking
written next to it instead of through it. The convention that earns its keep in
[`open-questions.md`](../../science/open-questions.md), where a dated note must never edit the rule
above it, is **exactly wrong for the state file**: open questions are a record of what was believed
when, and the state is a claim about now.

That difference is already written at the top of `current-state.md` — *"it is state and not rules"*
— and this is the first edit to take it seriously. The history is not lost: it is in
[`Q-019`](../../science/open-questions.md), in `DS-003`'s datasheet, and in five logbook entries
from the 29th and the 30th, each dated.

## What did not change

**No number was restated from memory.** Every figure here was copied from
[`2026-12-30T1345-the-factor-is-measured.md`](2026-12-30T1345-the-factor-is-measured.md), which
carries the programs and their unedited output.

`CLAUDE.md` is **untouched at 4,637 bytes**, which is the point of the split made this morning: the
state can now grow by 1,209 bytes without anyone having to decide what rule comes out to pay for it.
Before today that was not true, and this entry would have been about which sentence to delete.

No code, no requirement, no criterion, no metric.
