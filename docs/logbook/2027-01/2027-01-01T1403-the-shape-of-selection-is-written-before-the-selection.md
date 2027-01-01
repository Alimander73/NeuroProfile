---
date: 2027-01-01
type: decision
refs: [Q-005, C-1, PRD-005, RF-21, CA-12, RF-19, RF-12, "#195"]
---

# The shape of selection is written here, because `Q-005` sent the question here and nobody had noticed

**The owner answered `PRD-005` §8 `E` with an option the document had not written.** `RF-21` and
`CA-12`: **the shape of hyperparameter selection is specified in this PRD, and nothing in this PRD
selects anything.**

## What preparing the question found, which is why there was a third option at all

§8 `E` offered two: **E1**, one baseline with no selection, recommended, described in §3 as *out of
scope*; and **E2**, a nested selection executed here. Reading `Q-005`'s closure before restating the
recommendation turned up a sentence that changes which question `E` is:

> It does not decide the **shape** of hyperparameter selection: that a hyperparameter may not be
> chosen by looking at scores is already `C-1`'s own rule, and whether the selection is a nested
> cross-validation or something else **belongs to the PRD that first fits a model**.

**This is that PRD.** So `E` was never a scope question. **E1 would have deferred a question assigned
here**, while §3 described it as excluded — and *park it one PRD further*, the PRD's own
recommendation, was written without that sentence in view. The third option separates the two things
the first two conflated: **answering the question** and **running the thing**.

## `RF-21`, and why none of its four clauses is new

1. **Selection inside a fold, never across folds.** Pooling scores over the eighteen to pick one
   value is the *hyperparameter chosen by looking at scores* `C-1` names as leakage — leakage whether
   or not the inner split is honest.
2. **The inner split is grouped over participants**, the seventeen on the training side. An inner
   split that puts one participant's epochs on both of its sides reintroduces inside the fold exactly
   what the outer split exists to prevent.
3. **Whatever selection the result gets, `RF-1`'s floor gets the same.** `RF-19` says the same two
   steps with the same values fit the floor *so that the difference between the floor and the result
   is the feature set and never the machinery*. A tuned result against an untuned floor makes that
   sentence false and inflates the result **against its own floor**.
4. **The selected value is reported per fold.** `RF-12`'s rule applied to a value that does not exist
   yet: eighteen values read as eighteen, never as one constant.

**Clause 3 is the only one that is not obvious, and it exists only because `B` was answered before
`E`.** Until `RF-19` tied the floor's machinery to the result's, there was nothing for a tuned result
to contradict. Had `E` been answered first, this clause would not have been available to write —
which is the second time today that the order of these questions turned out to carry a cost nobody
had priced.

## What was not taken, and not because it was weak

**E2 gained an argument from the same day's reading**: floor 3 is **the best of eleven models with
per-fold inner selection**, so one frozen model against it is asymmetric, and `RF-8` writes that
asymmetry down rather than correcting it. It was not taken because **a grid over `C` is not eleven
model families** — it narrows a large asymmetry slightly and buys an inner split in *two* places,
since clause 3's obligation applies to whoever executes it. **That obligation is the part of E2 worth
keeping, and it survives as clause 3.**

**E1's good argument survives too**: nothing here selects, so the first result carries the least
machinery that can be wrong. E3 keeps it and pays in **text instead of code**.

## The risk, which is in the requirement and not only here

A rule written before anything has been fitted **can be a rule decided ahead of the evidence** — the
defect that kept `Q-014` asleep from 2026-12-11 to 2026-12-22. The defence is not that the rule is
obviously right. It is that **none of the four clauses is new**: three restate `C-1` and `RF-19` at
the exact place selection would break them, and the fourth is `RF-12`'s own rule. A later PRD that
finds a clause wrong **amends `RF-21` visibly** instead of writing a fresh rule around it.

`CA-12` is what keeps it from being prose: each clause is expressed against a **deliberately wrong
selector** — one pooling across folds, one splitting a participant's epochs, one tuning the result
and not the floor, one reporting a selected value as a constant — and each test is **seen to fail**
against it. Until a PRD selects something, that stub is the only thing these tests have to judge, and
**a rule with nothing judging it is the shape `RF-1` exists to refuse**.

## Where this leaves the PRD

**Four of the five answered** — `D`, `B`, `C`, `E`. **`A` alone is open**, and the reading took its
original argument away without supplying an answer: no scenario matches seven Q-value bands without a
baseline class, so no cardinality makes the comparison like-for-like and what is left to decide is
construct, not comparability. `CA-10` is not met, `PRD-005` stays `draft`, and nothing is merged.

`RF-19`'s `C=1.0` is **not revoked**: it stays frozen for this PRD's single baseline. §3's exclusion
**narrows rather than lifts** — no selection runs here.
