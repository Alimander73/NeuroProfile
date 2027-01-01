---
date: 2027-01-01
type: decision
refs: [PRD-005, PRD-003, PRD-002, Q-004, Q-007, Q-014, Q-019, C-1, RF-15, DS-003, "#195"]
---

# The estimator is named, and one of the three options turned out to rest on a file nobody here has read

`PRD-005` §8 `B` is answered. **Option B1, taken by the owner on 2027-01-01**, the same day as `D`
and from three labelled options:

> **Multinomial logistic regression, L2, with every value written out rather than inherited.** A
> standardiser fitted inside the fold and then the classifier, two steps and no more — and the same
> two steps, with the same values, fit `RF-1`'s floor on its one feature, so the difference between
> the floor and the result is the feature set and never the machinery.

It is `RF-19`, and `CA-2` is its test. Eight values: `StandardScaler(with_mean=True,
with_std=True)`; `LogisticRegression` with `penalty="l2"`, `C=1.0`, `solver="lbfgs"`, `tol=1e-4`,
`fit_intercept=True`, `class_weight=None`, `max_iter=1000`.

**This completes the freezing that `D` began.** Floor 2 is a feature *and* an estimator, and until
today only the feature was named. Both are now fixed with **no model module in the repository and no
score ever computed here**, which is the condition `Q-004` attaches to that floor.

## The finding that changed how the question was asked

The question was drafted with **B3 — adopt the referent's model stack** as a live option, on the
strength of `stage5` and `stage6` having been read first-hand on 2026-12-29. Checking the record
before putting the question rather than after showed that **this is not what was read.**

What `2026-12-29T1703-stage5-and-stage6-read-first-hand.md` holds is `_build_pipeline`, lines
1262-1271, verbatim: `SimpleImputer(strategy="median")`, `QuantileClipper`,
`RobustScaler(with_centering=True)`, `VarianceThreshold(threshold=0.0)`, a `passthrough` selector,
and then `("model", estimator)`. **The contents of `estimator` are in the 2,970 lines of
`stage6_train_classic_ml.py` that nothing in this repository has quoted.** Its digest is recorded;
its estimators are not.

So B3 was never a decision that could be taken on the day it was asked. It was **a decision plus a
reading**, in exactly the shape `PRD-003` §8 `A` stated as a limit — *read it first, record what it
does with its command, and then adopt* — and discharged **before** the answer rather than after.
The question was put to the owner with that precondition stated, and §8 `B`'s amendment records it,
because offering an option whose precondition is unmet without saying so is how a choice ends up
being made about a file nobody has.

**Nothing was fetched for this entry.** `stage6`'s estimators remain unread, and if B3 is ever
revisited the reading comes first.

## Why B1, and what the other two had

**B3 lost on `Q-014` option B's reason, now used three times in this repository**: matching the
referent in some places and not others weakens the comparison **less visibly** than diverging from
it openly. The dataset version is already not theirs (`Q-019`: they target v1.0.6, whose EEG the
dataset's own `CHANGES` records as scaled by 10⁶; we hold v1.1.0). The preprocessing already
diverges in `PRD-002` §3's three exclusions, recorded and not fixed. The feature object is already
`RF-17`'s log-ratio per channel against their plain subtraction per ROI. Adopting their estimator on
top of that buys a partial resemblance at the price of reporting as ours a stack nobody here chose.

**B2 — linear discriminant analysis — was live and is not discarded as unreasonable.** Its argument
is real: no hyperparameter to declare satisfies `RF-5` by having nothing to state. That is also the
argument against it. The solver and the absence of shrinkage are still values living in a library's
default, and with 95 features over roughly 1,177 training rows and seven classes the work is done by
the within-class covariance estimate — which is precisely what shrinkage would change. **A model
with no hyperparameters does not remove the problem; it moves it somewhere a test cannot see it.**
`RF-15` of `PRD-003` already decided what this repository thinks of a value that holds because a
library's default has not changed.

## The four values that are decisions, and one of them is uncomfortable

- **`C=1.0` is `scikit-learn`'s default written out as our own choice.** It is recorded as what it
  is: a value **picked with no evidence behind it, because `C-1` forbids picking it with evidence**
  — any value chosen by looking at a score is leakage. Writing it down is what makes it a decision a
  later PRD can overturn rather than an accident that travels. This is the least satisfying sentence
  in `PRD-005` and it is left in the requirement rather than smoothed away.
- **`max_iter=1000`, against the default 100.** A `lbfgs` fit that hits its cap emits a
  `ConvergenceWarning` and returns coefficients anyway — a figure produced by an optimiser that gave
  up, reported as a figure. This repository refuses rather than warns, so the cap is raised and a
  fit that still fails to converge is a refusal.
- **`class_weight=None`.** `DS-003` is balanced by design, 180 trials per difficulty band, and
  `Q-007` rejects nearly uniformly, leaving `[177, 178, 178, 178, 178, 178, 180]`. Re-weighting
  classes that are already balanced, under a metric that already corrects for imbalance, is two
  corrections for one problem.
- **The standardiser is ours and not the referent's.** B3 was not taken, so neither is its
  preprocessing; substituting one step of it would be the invisible partial resemblance above.

**Multinomial is asserted, not requested.** `scikit-learn` has deprecated `multi_class` and is
removing it, so passing it would be naming a parameter the library is taking away — an inherited
value coming back through the door `RF-15` closed. `CA-2` asserts the **behaviour** off the fitted
object: one softmax over seven classes, not seven one-against-rest fits. The resolved
`scikit-learn` version goes in the row `RF-12` writes, for `RF-15`'s reason.

## What is left

`A` (seven classes or a reduced problem), `C` (per channel, per region or both) and `E` (where this
PRD stops) are **open**, `CA-10` is **not met**, and `PRD-005` stays **`draft`**. Moving it to
`ready` is `workflow.md` step 3 and the owner's.

**Nothing was measured for this entry and no code was written.** Every figure quoted is from the
document that owns it: the pipeline lines and digests from the 2026-12-29 reading, the surviving
counts from the owner's `CA-9` walk of 2026-12-27, the exclusions from `PRD-002` §3, the dataset
version from `Q-019`. No command was run against `DS-003`, nothing was fetched, and no score exists.
