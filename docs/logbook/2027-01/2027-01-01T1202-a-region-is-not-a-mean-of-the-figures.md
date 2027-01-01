---
date: 2027-01-01
type: note
refs: [PRD-005, PRD-003, RF-16, RF-17, RF-19, "#195"]
---

# A region figure is not a mean of the channel figures, and the wrong version was an argument in a decision not yet taken

`PRD-005` §8 `C` — *which features does the model see* — was written on 2027-01-01 with two sentences
that are wrong:

> The region figures are **means of the channel figures** […] so a feature set containing both
> contains the same information twice, and for a linear model each region column is an exact linear
> combination of its channels' columns.

Both are kept in the file with the correction beside them. The option `C3` was discarded in that
section **on the second sentence**, which is why this is worth an entry rather than a quiet edit: an
argument in a decision the owner has not yet taken was false, and it was found **before** he took it
only because the question was being prepared rather than repeated.

## What it actually is, read and not inferred

`src/neuroprofile/signal/bands.py`, line 646, in the branch that builds a region:

```text
power_v2=float(np.mean([powers[channel] for channel in channels])),
```

The mean is over the **channel band powers**. `RF-17` then divides by the footing and takes the
logarithm, and the footing's region power is built the same way. So:

| Object | The figure the table carries |
| --- | --- |
| A channel | `log10(Pᶜ / Fᶜ)` |
| Its region | `log10( Σ Pᶜ / Σ Fᶜ )` |

**A logarithm of a ratio of sums is not a linear function of the logarithms of the ratios.** The
wrong sentence would have been right about the **powers**, where a region is exactly a mean; it is
wrong about the **figures**, which is what a model consumes. `RF-16` and `RF-17` each say their own
half correctly and the error was in reading them as one step.

## What moves, and what survives

- **There is no exact collinearity.** Under `C3` the model's coefficients are not unidentifiable,
  and `C3` is not discarded by arithmetic. The sentence that discarded it is struck.
- **A linear model cannot build the region column from the channel columns.** So under `C3` the 25
  regions add a term the model could not otherwise express: `C3` is **feature engineering**,
  defensible and a modelling claim — not duplication.
- **What survives of the original point**: the region is a **deterministic function of the same 19
  channels' powers and footings**, so it is no new measurement. That is `RF-16`'s own *one object
  and its summary, not two measurements that can disagree*, and it was always the accurate half.
- **And a difference the wrong sentences hid**: a region figure is a **ratio of sums**, dominated by
  the region's loudest channels, while the channel figures weight every channel equally. They
  answer slightly different questions.

The recommendation in §8 `C` is unchanged and its reason is replaced: `C1` on `RF-16` deliberately
leaving the topographic claim to whatever consumes the features, and on interpretability under
`RF-19` — 25 nonlinear summaries of the other 95 make *a weight per feature* unreadable as
topography, since a `frontal` weight and an `Fz` weight both load on `Fz`. **Not on collinearity,
which does not exist here.**

Two things were added to §8 `C` that only became available today. `RF-19`'s **`C=1.0` is frozen
blind**, so the feature count changes the effective strength of the L2 penalty and nothing may be
tuned to compensate — heaviest on `C3`. And `C2`'s comparability argument now has the same shape as
`B3`'s, which lost hours earlier: adopting the referent's **feature object** while rejecting its
estimator and its preprocessing, on another version of the dataset, is the partial resemblance
`Q-014` option B's reason rejects.

## What this does not change, and what it cost

No requirement, no acceptance criterion and no answered decision moves. `D` and `B` are untouched.
Nothing in `src/` changed and nothing was measured: the correction is a reading of two lines of code
this repository already had, and of the two requirements that produce them.

**What it cost is the thing worth writing down.** The false sentence was plausible, it was written
by the same hand that had read `RF-16` an hour earlier, and it survived into a pull request because
nothing checks an argument — tests check behaviour. It was caught by preparing the question instead
of restating it. That is not a mechanism, and there is no test proposed here that would have caught
it; the honest record is that this one was caught by looking.
