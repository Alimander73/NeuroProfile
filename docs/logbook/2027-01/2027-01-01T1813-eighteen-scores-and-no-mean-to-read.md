---
date: 2027-01-01
type: milestone
refs: [PRD-005, RF-10, RF-14, CA-6, CA-8, CA-9, Q-005, Q-017, "#198", "#203"]
---

# Eighteen scores, and no mean to read

Story `#203`. `balanced_accuracy` exists for the first time, as **per-participant scores with
their median and interquartile range**, which is the shape `Q-005` closed on 2026-12-29 and the
only shape this project reports.

## The absence is the requirement

`Scores` **has no mean**, and no property that could be read as one. `Q-005` forbids the bare mean
and the mean with a symmetric interval because *eighteen participants is few and a symmetric
interval around a mean asserts a symmetry nobody has checked*. `CA-6` asserts the absence rather
than trusting it, in two directions: no attribute whose name contains `mean`, and a **fixed set of
reported keys**, so a key added later fails the test rather than quietly reaching a reader.

The reasoning is the same one behind `FloorFigure` in `#185`: *a property that can be read off the
object is a property a caller will eventually report*. The absence is in the type.

`RF-10`'s one permitted single interval, the **percentile bootstrap over participants**, is here
with its seed as a required argument. A seed with a default is a seed nobody records, and `CA-8`
needs it in the row `RF-12` writes.

## The metric is written down rather than imported, and that has a price

`sklearn.metrics.balanced_accuracy_score` exists and was **not** used, because `SKLEARN_ALLOWED`
names one module and that set is what `CA-3`'s definition of *a module that fits a model* rests
on. A second name there is a second thing `CA-3` has to order.

Writing a metric down is only defensible while *written down* has not become *drifted*, so a test
asserts the definition here equals `scikit-learn`'s over five cases, the test importing what the
package may not. One decision inside it is ours and is stated: **a class absent from a
participant's held-out set is not a recall of zero**. With about ten test epochs per class per
participant a class can be missing from one fold, and a recall of zero for a class nobody was
asked about is not a recall. `scikit-learn` agrees; the agreement is asserted rather than assumed.

## `QUARTILE_METHOD`, and why a default got written out again

`numpy` offers nine interpolations and they disagree at eighteen points - `0.25 x 17` is `4.25` and
falls between two of them. A test demonstrates the disagreement rather than asserting the
convention matters, so that if some future `numpy` made them agree, the test would say so.

## Two fixtures that would have been true and empty

Both mine, both caught here.

The quartile test first used **thirteen** figures, where `0.25 x 12` is a whole index and every
method agrees - it would have "demonstrated" a disagreement that was not there. It uses eighteen
now, which is also the number this project will really have.

The bootstrap test ended in `!= (low, high) or True`, which is an assertion that cannot fail. That
is the third of this shape today, after the exact-copy participant in `#202`. The pattern is worth
the name: **a test that is right about its subject and empty about its evidence**.

## What is still not true

**A score is not a result.** `CA-4` makes one unreportable without its three floors, and those are
`#204`. What this story produces is, in the epic's own words, *something `RF-7` would refuse to
deliver*. No test asserts the value of any score (`CA-9`), because every figure here is computed
on a generated signal and is a figure about a generated signal.

`RF-14`'s column is written for every participant although **none falls to the floor on `DS-003`**
- measured, the worst footing carries 1.053 % dropped against a 2.3 % limit and the loudest is
50.57 µV against 100. A property that is only true of today's dataset and is not stated becomes a
surprise on the next one.

## A follow-up, reported and not fixed

`folds.footing_of` **refuses** a `normalisation_basis` that names no fixation segment, and a
participant on `RF-10`'s floor has exactly such a basis. On `DS-003` none does, so the condition
does not arise - but the first dataset where one falls to the floor will meet a refusal from the
splitter before it reaches the scorer that knows how to report it. That is `#201`'s module and not
this story's scope.

`uv run pytest`: 1450 passed, 5 skipped. `ruff check`, `ruff format --check` and `mypy` clean.
