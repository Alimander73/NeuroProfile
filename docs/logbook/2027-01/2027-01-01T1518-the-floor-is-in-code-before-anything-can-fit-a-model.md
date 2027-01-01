---
date: 2027-01-01
type: milestone
refs: [PRD-005, RF-1, CA-3, RNF-2, Q-004, Q-014, "#198", "#199", "#202", "#205"]
---

# The floor is in code, and nothing here can fit a model yet

Story `#199`, the **first implementation commit of `PRD-005`** and of epic `#198`. `src/` still
computes no metric; what it has now is a **declaration** and a **guard**, and that is the whole
story on purpose.

`FLOOR` is `theta` at `Fz`, per channel, as `PRD-003`'s `RF-17` log-ratio: the owner's `D1` of
2027-01-01, answered on the day it was asked and **before any module in this repository could fit a
model or had ever computed a score**. That is the condition `Q-004` attaches to floor 2 and the only
one here that cannot be satisfied retrospectively.

## Why a constant and not a parameter

`RF-1` part 1 says *not an argument any caller passes*, and the module keeps that literally: it
exposes `FLOOR` and `FloorFeature` and **no factory**. A test asserts there is no third public
callable, because **a floor feature that can be produced by a call is one that can be chosen at run
time, after a score** — and `Q-004`'s whole point is that such a choice is invisible afterwards. A
floor of 0.18 looks the same whether it was named in advance or picked from four candidates once the
model had scored 0.24.

## Four refusals, each reachable by editing one word

That edit is exactly the one a later reader makes when they want a different floor **and have a
score in front of them**, so the declaration refuses at import rather than at first use:

- a band `Q-014` permits no claim about — `delta` and `highbeta`, whose figures are in part a
  measurement of the filter (0.02 % retained at 1 Hz; 25.00 % at 40 Hz, measured 2026-12-27);
- a band that is not one of `RF-2`'s five, since a new band here is a second extraction path;
- a **region** scope, where `RF-20` put the model's feature set at the 95 per-channel figures, so a
  region floor would make floor and result figures of different kinds over different objects;
- a channel `REGIONS` does not cover.

`InvariantError` and not `RefusalError`, in all four: **no input caused this, a commit did.**

## Where the history check lives, and why not in `src/`

`RNF-2` keeps the model layer off the filesystem and
`tests/test_layer_boundaries.py::test_no_module_outside_the_data_layer_touches_the_filesystem`
enforces it. Reading the repository's own history means running `git`, which is both a subprocess
and the filesystem, so the check is **in the test suite**, exactly as
`test_docs_contract.py::test_the_repository_tracks_no_eeg_data` reads `git ls-files` from a test. It
skips where `git` is absent, the same way.

It is checkable at all **only because `ADR-0001` already chose the merge commit**, which is what
preserves the decision commit before the implementation commit.

## The test that will pass for the wrong reason, and what was done about it

**The real assertion skips today**: no module in the model layer imports the estimator yet, so there
is nothing for the floor to precede, and it stays skipped until story `#202`. A requirement whose
only test skips is a requirement that is not being checked, so the check itself is exercised
**against constructed repositories in both directions** — one with the floor committed first, which
it accepts, one with the model module first, which it refuses. *A checker that accepts everything is
not a check.* A third test asserts that a file no commit adds has no adding commit, so the real
check cannot pass by silently comparing nothing to nothing; a fourth asserts the floor module is in
this history at all, which **failed before this commit existed** and is the reason it is here.

## What this does not buy, said here as it is said in `RF-1`

**None of it proves that nobody ran a model locally, read a score, and only then committed the floor
first.** Ordering in the record is not ordering in anybody's head, and no mechanism available here
reaches the second one. What it buys is that choosing retrospectively stops being something a person
can do by convenience and becomes something that requires **rewriting a merged history** — visible,
deliberate, and refused by CI on `main`.

## What is left of `RF-1`

**Part 3 is not in this story.** *The floor's row is the first row in `ops/experiments/`* cannot be
discharged where the record does not exist; it is `#205`. `#199` guarantees the **commit** order and
`#205` the **run** order, and they are different properties: the constant can be committed first and
a model still be the first thing ever recorded.

## On the branch

Cut from `claude/prd-005-first-baseline-7f9ad4` and **stacked on pull request `#195`**, which is not
merged. `workflow.md` wants the decision commit before the implementation commit; the decision
commit here is `62508f1`, which wrote `D1` into the PRD, and it is an ancestor. Merging `#195`
first and cutting this from `main` would be cleaner, and the owner chose to start rather than merge.
