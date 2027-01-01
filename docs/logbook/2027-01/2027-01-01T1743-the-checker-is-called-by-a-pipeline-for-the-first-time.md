---
date: 2027-01-01
type: milestone
refs: [PRD-005, RF-2, RF-3, CA-1, C-1, Q-012, Q-016, "#60", "#63", "#198", "#201"]
---

# `validation.py` is called by a pipeline for the first time

Story `#201`. The checker was written on 2026-12-13 by `#60` and `#63`, `tests/test_validation.py`
asserts every rule in both directions, and **until today no pipeline had ever built a fold with
it.** It was a checker waiting for something to check.

`split_of` now builds one fold per participant with `leave_one_group_out` - **not a splitter of its
own**, which `RF-2` forbids - and puts every fold through `assert_clean` and the footing through
`assert_admissible` **before any caller sees them**. `RF-3`: the check is not advice a caller may
take.

## The trap found on the way, and closed

`validation.Epoch` requires `session` and `device`, and **`DS-003` has neither**: no session level
in any of its 18 participants, measured 2026-12-13, and no per-recording device. So the epochs
carry a constant for both, spelled as a sentence saying what is missing rather than a plausible
`"1"`.

That constant is a trap and the guard is not decoration. `CLAIMS["unseen-session"]` groups on
`(participant, session)`, so with a constant session it groups **exactly as `unseen-participant`
does**. A leave-one-participant-out fold therefore passes `assert_clean` for `unseen-session`
cleanly - correctly, since nothing is on both sides - and a caller reading that as licence would be
reporting a claim about unseen sessions from a split that never varied one.

**The checker is not wrong; the claim was never the split's to make.** So `split_of` refuses any
claim but `C-1`'s, and a test demonstrates the trap rather than asserting it: it shows
`assert_clean` passing for `unseen-session` over every fold, and shows the two claims producing
**identical folds**. `Q-016` is open and nothing downstream of an open question is settled.

The first version of that test was **wrong in my hands**: it split one participant's epochs and
expected a clean result, and the checker correctly found leakage, because every epoch shared the
participant. The trap is real; my first demonstration of it was not. Rewritten to build the real
split first.

## What this layer does not decide

**The footing is read, not judged.** The marker is parsed out of the table's own
`normalisation_basis` and handed to `assert_admissible`, so a table normalised against something
else is refused **by the module that owns the rule**, with `Q-012`'s reason, rather than by a rule
restated here. `labelled_trials` is `0` because the fixation window is the one segment `Q-012`
established carries no condition - established there, **not measured here**, and said so.

## `CA-1` over real folds

The criterion asks for the leakage assertion *over folds this pipeline actually builds, not over a
fixture*. `DS-003` has 18 participants and the synthetic fixture has one, so the tests make a
second by **relabelling a copy of the real participant's rows**. The rows are real and the split is
this pipeline's; what is synthetic is the participant id, and that is stated in the test module's
own docstring rather than implied.

## What is not done

**Nothing is fitted and nothing is scored.** `RF-1`'s ordering check still skips: `main` carries no
module that imports the estimator, which is `#202`.

The state change is in **this** commit, which is what `#210` and `#212` both argued for and what
neither of the two story commits before it did.

`uv run pytest`: 1368 passed, 5 skipped. `ruff check`, `ruff format --check` and `mypy` clean.
