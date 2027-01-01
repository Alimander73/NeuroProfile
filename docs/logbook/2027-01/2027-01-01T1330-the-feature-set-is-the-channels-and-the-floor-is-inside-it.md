---
date: 2027-01-01
type: decision
refs: [PRD-005, PRD-003, RF-16, RF-17, RF-19, RF-20, Q-014, C-1, DS-003, "#195"]
---

# The feature set is the 95 channels, and the floor turned out to be inside it

`PRD-005` §8 `C` is answered. **Option C1, taken by the owner on 2027-01-01**, the third decision of
the day and from three labelled options:

> **The model sees `RF-16`'s 95 per-channel figures and no region figure.** Nineteen channels × five
> frequency bands, each as `RF-17`'s `log10(power / footing)`. The 25 region figures are read from
> the table and **dropped**, named in the row `RF-12` writes so that which of the 120 columns reached
> the model is a recorded fact rather than something to re-derive from the code.

It is `RF-20`. With `D` (the floor's feature) and `B` (the estimator), **three of the five decisions
are answered and `A` and `E` remain**; `CA-10` is not met and the PRD stays `draft`.

## It was answered on the corrected reading, which is the point of having corrected it

This question was asked an hour after `2027-01-01T1202` corrected two false sentences in this very
section — that a region figure is a mean of the channel figures, and that a region column is an exact
linear combination of its channels'. The second had **discarded option `C3`**.

So `C3` was live at the moment the question was answered and had not been live as the section was
first written. **That is the whole value of catching the error before the decision rather than
after**: the owner chose between three options instead of two, and the reason `C1` carries is one
that survives the correction.

**What `C3` lost on is weaker than what it had been losing on, and that is said rather than hidden.**
Arithmetic would have settled it; interpretability does not settle anything, it weighs. `RF-19`'s
decision is **one weight per feature** — the property that won `B1` hours earlier — and under `C3`
25 nonlinear summaries of the other 95 make those weights unreadable as topography, because a
`frontal` weight and an `Fz` weight both load on `Fz`. That is a real cost and it is not a proof.

**`C2` lost on consistency with a decision taken the same morning.** Its argument was comparability:
the referent models per ROI and emits no per-channel band power at all, so 25 region figures are the
object closest to the published 0.269. `B3` made the same argument about the estimator and lost on
`Q-014` option B's reason — matching the referent in some places and not others weakens the
comparison **less visibly** than diverging openly. Taking `C2` after refusing `B3` would have bought
a resemblance in the feature object while the estimator, the preprocessing and the dataset version
all stayed ours.

## The thing worth recording, and it is luck

**`C1` and `D1` are consistent, and nobody arranged it.** Floor 2 is `theta` at `Fz`, which is one of
the 95 per-channel figures, so the floor and the result are figures of the same kind over the same
object. Had `C` landed on `C2`, the floor would have had to be `D3` — the region-scoped variant —
or the floor and the model would have been computed on two different objects, and a floor that is not
of the same kind as what it floors is a weaker floor.

`D` was answered **first and blind**, before `C` was even asked, precisely because `Q-004` gives it a
deadline the others do not have. So this agreement is luck and not design, and it is written down as
luck. What it suggests for a later PRD is that the order of these questions has a cost nobody
priced: `D` must come first for a reason that is not negotiable, and answering it first means
answering it without knowing the feature set it will live in.

## What was not measured, and why that is the requirement rather than a gap

**The three feature sets have never been compared on this data.** No score exists for 95, for 25 or
for 120, and `RF-20` states in its own text that nothing here claims 95 is better than the others.
Comparing them would be selection by score, which `C-1` forbids in its own words and §3 excludes.

This is a choice of **object**, taken before any evidence could exist, and the reason it is not
evidence-based is that evidence-based is exactly what it may not be. The same sentence covers
`RF-19`'s `C=1.0`, and the two interact: **the count 95 fixes the effective strength of the L2
penalty and nothing may be tuned to compensate.** A later PRD that changes the feature set changes
the regularisation with it, and that is now written in the requirement rather than left to be
discovered.

The regions stay **derivable**: they are in `PRD-004`'s table, `RF-16`'s derivation is exact, and a
later PRD that wants them has been shut out of nothing.

## What is left

`A` (seven classes or a reduced problem) and `E` (where this PRD stops) are **open**. `CA-10` is
**not met**, `PRD-005` is **`draft`**, and moving it to `ready` is `workflow.md` step 3 and the
owner's.

**Nothing was measured for this entry and no code was written.** The 95, the 25 and the exactness of
the derivation are `RF-16`'s, read there; `bands.py` line 646 was read for the correction this
answer rests on; no command was run against `DS-003` and no score exists.
