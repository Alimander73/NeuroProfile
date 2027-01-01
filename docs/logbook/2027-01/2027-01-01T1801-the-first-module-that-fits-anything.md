---
date: 2027-01-01
type: decision
refs: [PRD-005, RF-4, RF-5, RF-19, RF-20, CA-2, CA-3, C-1, ADR-0002, "#198", "#202"]
---

# The first module that fits anything, and the requirement the library outgrew

Story `#202`. `models/estimator.py` is the first module in this repository that fits a model, which
means **`CA-3`'s real assertion stops skipping today.** It had no second term to compare until now:
`models/floor.py`'s commit `dc7697d` is an ancestor of this file's first commit, read from the
repository's own history, and that is now a fact a test reads rather than an intention.

## The decision: `RF-19` names two values that no longer exist

`scikit-learn` **1.10 removed `penalty` outright** - `TypeError`, not a warning - and **deprecated
`C`**, which leaves in 1.14. Two of the eight values `RF-19` names, approved by the owner as `B1`
and ticked under `CA-10`, are gone or going.

This was **put to the owner and not decided here**: `RF-19` is an approved requirement and the
estimator's regularisation is methodology. He amended it.

**What the code uses now:** `alpha=1.0` and `l1_ratio=0.0` in place of `C=1.0` and `penalty="l2"`,
the other five unchanged.

**The two are the same fit, and that was measured rather than cited.** The library documents
`alpha = 1/C`; a documented claim is not a measured one, so it was measured - coefficients,
intercepts and predictions identical, difference `0.0`, with the command recorded in `RF-19`
itself. **One version and one machine: a measurement, not a proof**, which is why the command is
written down where a later version can be made to repeat it.

### Why amend rather than pin `scikit-learn<1.10`

`C` leaves in 1.14 whatever we do, so the pin defers the decision and freezes the estimator's line
meanwhile. The deciding argument was **this requirement's own**: `RF-19` already refuses to pass
`multi_class` because the library is removing it, and asserts the behaviour over the fitted object
instead. `penalty` sat in exactly that position today, and the same reasoning answers it the same
way.

**What the amendment strengthens.** In 1.10 `solver` defaults to `"auto"` and `max_iter` to `100`.
Two values that were *defaults written out* are now **departures** from what the library would do
unaided, so the premise of the requirement - *a value that holds because a library's default has
not changed is not a value this repository can report* - is better served after the amendment than
before it.

## The dependency

`scikit-learn` 1.10.0, **BSD-3-Clause**, verified against this repository's Apache-2.0 from the
installed `licenses/COPYING`, the way `#58` verified `mne`'s. Declared now and not earlier because
`ADR-0002` point 6 declares a dependency **when it is first needed**, and nothing here fitted a
model until today. `SKLEARN_ALLOWED` keeps it to the one module, as `MNE_ALLOWED` and
`SCIPY_ALLOWED` do - and that set is what `CA-3`'s definition of *a module that fits a model*
rests on, so a second name in it is a second thing `CA-3` has to order.

`ADR-0002`'s macOS trigger list names `numpy`, `scipy`, `torch` and `mne`, and `scipy` is already
in, so nothing about the matrix changes here.

## A test that was true and empty

`test_the_standardiser_sees_the_training_side_only` asserts `RF-4`: the scaler's mean must be the
**training** side's and not the whole matrix's. It failed, and the reason was the test's own: the
synthetic second participant was an **exact copy** of the first, so the two means coincided and the
assertion would have passed with a scaler fitted across the fold. The copy is now **shifted by a
constant**, and the constant is a constant and not a draw so that two runs agree (`RF-18`).

That is the second test this week that was right about its subject and empty about its evidence.
The shape is worth naming: *a fixture that makes the wrong answer and the right answer look the
same*.

## What is still not done

**Nothing is scored.** `fit_inside` fits; no balanced accuracy, no median, no IQR, no floor
comparison exists, and no test asserts the value of anything a model produced (`CA-9`). That is
`#203` and `#204`.

`uv run pytest`: **1423 passed, 5 skipped**, with `CA-3` passing for the first time. The run
before this commit read *1 failed, 1422 passed* - the failure was `CA-3`, correctly, because
the module existed with no commit to order. The skip count is unchanged at five because
`CA-3` stopped skipping and `SKLEARN_ALLOWED` took its place.
`ruff check`, `ruff format --check` and `mypy` clean.
