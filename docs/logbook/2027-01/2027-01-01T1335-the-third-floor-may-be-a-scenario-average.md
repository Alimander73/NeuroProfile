---
date: 2027-01-01
type: note
refs: [PRD-005, Q-004, Q-011, Q-019, C-1, DS-003, PRD-003, "#195"]
---

# The third floor may be an average across five class scenarios, and two documents in force disagree about it

Preparing `PRD-005` §8 `A` — *seven classes, or a reduced problem* — rather than restating it turned
up a discrepancy about **the 0.269**, which is `Q-004`'s third floor and the only external `C-1`
number this portfolio has.

## What each document says

| Document | Status | What it says the 0.269 is |
| --- | --- | --- |
| [`DS-003`'s datasheet](../../science/datasets/DS-003-arithmetic-8-level.md) | `reviewed` 2026-12-08, written from the publication | The table's own caption: *"Mean best-balanced accuracy, **averaged across five class scenarios**, 6 s windows"* |
| [`Q-011`](../../science/open-questions.md) | closed 2026-12-11 by the owner | *"not comparable with 0.269, **which is a seven-class figure**"* |
| [`Q-004`](../../science/open-questions.md) | closed 2026-12-29 by the owner | *"**0.269** balanced accuracy, leave-two-participants-out five times over"* — the protocol, with no scenario qualifier |

Two further lines of the datasheet, from the same reading, point the same way as the first: the
paper's caution names *"the 60 scenario–dataset–protocol cells"* and says the Bonferroni survivors
are concentrated in *"the within-participant protocol and the **lower-cardinality scenarios**"*.

**Observation:** two documents in force characterise the same number differently, and the one
carrying the scenario qualifier is the one that was read from the publication.

**Inference, and labelled as only that:** a figure averaged across five class scenarios is **not** a
single seven-class figure, so at most one of the two characterisations can stand.

**Unknown, and recorded nowhere in this repository:** *what the five scenarios are.* The phrase
occurs **exactly once in the whole documentation**, in that caption — `grep` over `docs/` returns one
hit outside an unrelated logbook entry. The publication was read **in full** on 2026-12-08, by the
review that put `DS-003` first, and the scenario table was not carried across.

## Why it matters, and exactly how far

It was `PRD-005` §8 `A`'s **recommendation** that rested on it. That recommendation reads *the reason
is floor 3 and nothing else*: keep seven classes, because reducing the problem makes the 0.269
incomparable. If the 0.269 is a scenario average, **our seven-class figure was never like-for-like
with it either**, and the argument does not transfer to the other option — a reduction is not made
worse by a number that was never matched to begin with.

So `A` is **held** rather than answered, and the hold is written at the question with the one
sentence that lost its basis struck. `PRD-005` §1 carries the same discrepancy, because that is where
this PRD states the class count to whoever reads it first.

**What this does not touch, stated so the hold is not read as wider than it is:**

- **Seven classes is unaffected.** `Q-011` settled the label on a measurement — no
  `difficulty_range` value is `baseline`, in any of the 18 events files — and not on the 0.269. The
  comparability sentence was that closure's *consequence*, not its ground.
- **The third floor is not withdrawn.** A result that fails 0.269 still fails 0.269. What is in
  question is how the figure is **characterised** when it is cited, which `Q-004`'s own
  qualification already made a live matter when it attached `Q-019` to it.
- **`Q-004` and `Q-011` are not reopened**, and nothing in them is edited. They are the owner's.
- **`D`, `B` and `C` are unaffected.** None of the three rests on the 0.269's cardinality.

## What would settle it

**The publication's scenario table, read first-hand and recorded with its digest** — Booth, Mehmood
and Zeinali (2026), *Bioengineering* 13(7), 820, open access via `PMC13405904` — in the shape
`stage2`, `stage4` and `stage5` were read, and the shape `PRD-003` §8 `A` stated as a limit and
**discharged before its answer rather than after**: *read it first, record what it does with its
command, and then adopt.*

Three things follow from what it says, and none can be settled without it:

1. whether a **seven-class** group-holdout figure exists, which would give `A1` a single-cardinality
   floor;
2. whether a **reduced-contrast** group-holdout figure exists, which would reverse `A`'s whole
   premise and make `A2` the comparable option;
3. whether `Q-004`'s third floor should be cited as a scenario average rather than as a figure —
   **the owner's**, since `Q-004` is his.

And one thing the reading would also settle that `A2` needs anyway: collapsing seven ordered bands
into two or three means choosing **where to cut**, a choice that would be ours and would enter every
number, with no published basis unless that table supplies one.

## What was not done

**Nothing was fetched.** The publication was not re-read for this entry, no command touched the
network, and the three quotations above are this repository's own documents quoted from disk. No
number changed, no requirement moved, and nothing in `src/` was touched.

**And no mechanism is proposed here that would have caught it.** Like `2027-01-01T1202`'s wrong
sentence about the regions, this was caught by preparing a question instead of repeating it. Two in
one day is the honest measure of how much of this repository's discipline is still a person looking.
