---
date: 2027-01-01
type: milestone
refs: [PRD-005, RF-7, RF-8, RF-9, CA-4, CA-5, CA-9, Q-004, Q-007, Q-019, "#196", "#198", "#204"]
---

# A score can no longer be written alone

Story `#204`. This is the one that turns eighteen numbers into a **result**: `Result` cannot be
constructed without all three of `Q-004`'s floors, and no floor can be constructed without the
**split it was obtained under**. `CA-4` is therefore a property of the type and not of a
reviewer's attention - the same reasoning `RF-11`'s field list uses, and the same as `#185`'s
`FloorFigure`.

## Floor 3 is 0.201, with its sentence

`RF-8` does not ask for a number. It asks for **seven clauses** - EEG alone; group-holdout
(leave-two-participants-out x 5); a seven-class scenario including a `baseline` class with one
difficulty band dropped; best of eleven models with per-fold inner selection; 13 of 18
participants; 153 features; 6 s windows - **and `Q-019` with them**, because the qualification
carries the referent's unit heuristic and the dataset-version correction.

`PROTOCOL_CLAUSES` is a tuple and the test is parametrized over it, so **each clause is dropped in
turn** and each omission fails on its own. A single test over the whole sentence would have passed
with six clauses.

**The two costs are written into the floor**, not beside it: `0.201` is a maximum over eleven
models and `RF-19` fits one, frozen; and no scenario matches seven Q-value bands without a
`baseline` class. The floor is **the nearest honest number, not an equivalent one**, and a result
that clears it **has not matched the referent**.

## The collision with `#196`, avoided on purpose

`features.py` and `provenance.py` still name the **0.269** in caveats on every reported row, and
`CA-5` fails on 0.269 *appearing as floor 3*. Those caveats are **not floor 3 and are not wrong
about what they say.** A check written across the repository's text would have caught them and
turned this story into `#196`.

So the check reads `Floor.figure` and `Floor.basis` of the **tier-3 floor** and nothing else, and
a test builds a result whose floor 2 mentions the 0.269 in prose and asserts it is **accepted**.
`#196` stays `#196`.

## Floor 1 is one floor with two figures

Counting floors by **name** made three floors look like four: chance and the majority class are
both floor 1. `Floor` now carries a `tier`, `Result` counts tiers, and a floor whose tier and name
disagree is refused - otherwise a mislabelled one would count as the wrong floor and a result
missing floor 2 could look complete.

The reported keys are `floor_1_1`, `floor_1_2`, `floor_2`, `floor_3`. **There is no `floor_4`**,
and a test says so.

`RF-9`'s reason travels in the basis of both: *floor 1 catches a pipeline that is broken, not one
that is empty, and clearing it is not an achievement.* Chance and the majority are 0.14 points
apart on the survivors because `Q-007`'s rejection is nearly uniform, and they are **computed over
the evaluated set** here rather than quoted from the PRD, so the next dataset gets its own.

## Floor 2 under the same folds, as a fact about the call

`frozen_feature_floor` takes **the same `Split` object** the result was scored with, so *fitted and
evaluated under the same eighteen folds* is something the signature enforces rather than something
a docstring promises. It fits `RF-19`'s two steps with `RF-19`'s values on one column, so the
difference between the floor and the result is **the feature set and never the machinery**.

## What is still not true

**Nothing has been run on `DS-003`.** No result exists, no row is written to `ops/experiments/`,
and no figure from this repository may be reported. `CA-9` holds: no test asserts the value of any
score, because every figure here is computed on a generated signal.

`uv run pytest`: 1486 passed, 5 skipped. `ruff check`, `ruff format --check` and `mypy` clean.
