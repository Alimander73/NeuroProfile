---
date: 2027-01-01
type: decision
refs: [PRD-005, Q-004, Q-005, Q-011, Q-014, Q-016, Q-019, C-1, DS-003, ADR-0001]
---

# `PRD-005` is written, and the frozen floor is a requirement with a mechanism rather than a sentence

`docs/product/prd/PRD-005-the-first-baseline.md` exists in `draft`. It specifies the first model
this repository will fit and the first metric it will report: leave-one-participant-out over
`DS-003`'s 18 participants, balanced accuracy, eighteen per-participant scores with their median and
interquartile range, and `Q-004`'s three floors beside them. **No code was written, and none is
proposed by this entry**: `src/` still computes no metric, and moving this PRD to `ready` is
[`workflow.md`](../../process/workflow.md) step 3 and the owner's alone.

Five decisions in §8 are his and all five block it. Four of them are ordinary: the class count, the
estimator, the feature set, and where the PRD stops. The fifth is not, and it is the reason this
entry is a `decision` rather than a `note`.

## Why the frozen floor comes first

`Q-004` closed on 2026-12-29 with three floors, and its own closing paragraph says where the second
one is decided and what binds about it:

> It does not say **which** band-power feature floor 2 uses: that is named in the PRD that computes
> it, and the binding half of the rule is that it is named **before** any score is read, because
> choosing it afterwards is the hyperparameter-by-score leak `C-1` forbids in its own words.

This is the PRD that computes it, and until today that sentence had **no mechanism**. That shape is
the defect this repository found nine times in the nine days to 2026-12-31 — a property stated
without the mechanism that would keep it true — and here it has a feature the other eight did not:
**it cannot be repaired afterwards.** A ceiling without a flag can be given a flag; a floor chosen
after the first score cannot be un-chosen, and **nothing in the artefact distinguishes the two
cases**. A floor of 0.18 looks identical whether it was named in advance or picked from four
candidates once the model had scored 0.24.

Today this repository still has the protection that makes the question moot: there is **no number
here to defend**, so nothing has ever been tuned to make a figure look better. The first score ends
that, permanently, and what is left afterwards is discipline. The nine defects are the measurement
of what discipline alone is worth here.

So `RF-1` of the new PRD is written as a requirement with an acceptance criterion and a test that can
fail, in three parts:

1. **The declaration is a frozen constant, not an argument any caller passes** — the shape `RF-5` and
   `RF-15` of `PRD-003` already gave the attenuation and the spectrum parameters. A floor feature
   that can be passed in can be chosen at run time, after a score.
2. **A test reads the repository's own history** and fails unless the commit adding that constant is
   an ancestor of the commit adding the module that fits a model. This is checkable only because
   `ADR-0001` already chose the merge method for this exact property — *the merge method is the merge
   commit, which is what preserves the decision commit before the implementation commit*. `CA-3`
   requires it to be seen to fail against a constructed repository with the two commits the wrong way
   round, and to accept the correct order, because a checker that refuses everything is the one
   people switch off.
3. **The floor's row is the first row in `ops/experiments/`** for `DS-003` under `C-1`, naming the
   commit of part 1. The directory does not exist; `architecture/overview.md` says it is created by
   the task that runs the first experiment.

## What the mechanism does not do, which is the half worth keeping

**None of the three can prove that nobody ran a model locally, read a score, and only then committed
the floor first.** Ordering in the record is not ordering in anybody's head, and no mechanism
available to this repository reaches the second one.

What the three parts buy is narrower and is stated in the PRD in those words: choosing the floor
retrospectively stops being something a person does by convenience and becomes something that
requires rewriting a merged history — visible, deliberate, and refused by CI on `main`. That is
strictly less than the property `Q-004` states and strictly more than prose. The alternative
considered was to write the ordering as advice, the way it has been written everywhere else so far;
it was rejected for the reason this repository keeps rediscovering, that documentation is not
enforcement until a test fails without it.

## The correction this PRD was written through, and it is the one worth remembering

**The task this PRD was written from specified the label as `baseline` plus seven Q-value bands —
eight classes — as an inherited decision not to be re-opened.** It is not one. `Q-011`, **closed by
the owner on 2026-12-11**, decided that the rest block is **not a class**: it is `Q-012`'s
normalisation footing, and no events file carries `baseline` in `difficulty_range` in any of the 18
participants, which was measured rather than assumed.

The consequence is not cosmetic, and `Q-011` states it: an eight-class result would be **inflated by
one trivially separable class and not comparable with 0.269, which is a seven-class figure**. Every
figure the mark scheme rests on is arithmetic over seven — chance at 14.29 %, the majority class at
14.43 % over `[177, 178, 178, 178, 178, 178, 180]`. An eight-class `PRD-005` would have cleared its
third floor by changing the problem, and it would have done so while citing `Q-004` correctly
throughout.

This is the exact trap `events.py`'s own docstring names — *a pipeline that reads "8 levels" will
quietly train on baseline-versus-task while reporting an eight-class difficulty result* — arriving
from the direction the docstring could not guard: not from the dataset's name, but from a task
description that had already resolved it wrongly. The dataset is called *8-level*, the project's
founding specification says *ocho niveles de dificultad*, and the belief reconstructs itself from
those two sources every time somebody reads them before reading `Q-011`.

So §1 of the PRD states the class count in the **Problem** section rather than in a requirement,
where a reader meets it before they meet anything built on it, and §8 A records *baseline against
task* as a reduction that is **not available**, so it is not proposed again later.

## What was measured and what was not

**Nothing was measured.** Every figure in the new PRD is quoted from the document that owns it, with
that document named: the 1,247 survivors and the per-band counts from the owner's `CA-9` walk of
2026-12-27, the 149,640 figures and the 95 + 25 split from `PRD-003`'s `RF-16`, the rejection and
footing measurements from `Q-007` and `Q-017`, the attenuations from story `#61`'s measurement of
2026-12-27, the 0.269 and its protocol from `Q-004`'s table, and the dataset-version qualification
from `Q-019`. No command was run against `DS-003`, nothing was computed, and no score exists.

Checks run on the branch: `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .` and
`uv run mypy`, each quoted with its result in the pull request.

## What this leaves pending, and who decides it

- **The five decisions of §8**, all the owner's, and they are **not one message**:
  `workflow.md` — *a message carrying five questions receives one answer and four assumptions*. The
  recommendations are A1 (seven classes), B1 (multinomial logistic regression with one stated `C`),
  C1 (the 95 per-channel features), D1 (`theta` at `Fz`, as `RF-17`'s log-ratio) and E1 (one
  baseline, no selection of any kind).
- **`D` has a deadline the others do not.** It is the only question in this repository's history
  whose value is destroyed by being answered late, and an answer of *decide it when we get there* is
  an answer that deletes floor 2. `CA-10` says so in the criterion rather than leaving it here.
- **Whether the PRD moves to `ready`**, which is step 3 and his.
- **What is deliberately still waiting**: `Q-005`'s option C, the ordered-label metric, parked and
  not rejected; `Q-004`'s option D, the pupillometry floor, a future PRD and not a permission; and
  model selection with nested folds, which §3 excludes and §8 E puts to him as a boundary rather
  than assuming.
