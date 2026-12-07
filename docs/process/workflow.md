# Workflow

## From idea to merged code

1. **PRD.** Written in [`../product/prd/`](../product/prd/) with `status: draft`.
2. **Scientific dependencies.** The PRD names which questions of
   [`../science/open-questions.md`](../science/open-questions.md) it depends on. **A PRD whose
   blocking questions are open stays in `draft`.**
3. **Review.** When no blocking question remains, it moves to `status: ready`. The owner decides
   this, not an agent.
4. **Epic.** An issue of type *Epic* is opened and linked in the PRD's `epic` field.
5. **Stories.** The epic is sliced into issues, each citing the `RF` and `CA` it covers. A story
   must fit in one pull request, and is named by what becomes possible, not by the layer it
   touches.
6. **Execution.** Work happens on `story/<issue>-<slug>` (see
   [ADR-0001](../architecture/adr/0001-branching-and-commit-conventions.md)), and the pull request
   references the issue.
7. **Verification.** The pull request meets [`definition-of-done.md`](definition-of-done.md).
8. **Closure.** When every story is closed, the PRD moves to `status: done` and the index in
   [`../README.md`](../README.md) is updated in the same pull request.

## Decisions come before code

A decision is written **before** the code that implements it, in the ADR or the PRD, naming the
alternatives while they are still live. Written afterwards it is a justification, and the
alternatives are gone. The decision commit precedes the implementation commit.

Reopening a decision that is in force requires a new ADR that supersedes it. Editing an accepted
ADR is not an option.

## Experiments are not stories

An ML experiment follows a different path, because its outcome may be "this does not work", and
that is a result worth keeping:

1. The experiment states its question, its dataset manifest, its split and its baseline **before
   it runs**.
2. It runs on `exp/<exp-id>-<slug>` and appends a row to the experiment record with the seed, the
   split, the pipeline commit and the metrics.
3. What merges into `main` is the pipeline code and the row — never a result reported in prose
   without the record behind it.
4. A negative result is written up in the logbook with the same care as a positive one.

## How questions are asked

One decision at a time, with labelled options, the trade-offs, and a recommendation. The owner
answers with the label. A message carrying five questions receives one answer and four
assumptions.

Before asking, state what was resolved without asking and what was deliberately left out.

## What is reported, and how

- A number is reported with the command that produced it. Never an estimate presented as a
  measurement.
- When a source cannot be reached or a check cannot be run, that is said plainly. A plausible
  answer costs more than an admitted gap.
- Observed data, model output and interpretation are labelled separately in every report, every
  time.
