---
date: 2026-12-11
type: decision
refs: [Q-010, Q-011, Q-012, Q-013, ADR-0004, PRD-001, PRD-002]
---

# Four decisions in one pass, and the PRD that executes them

## What happened

The owner asked for a recommendation on the four points left open, took all four, and instructed
that they be implemented and `PRD-002` written. One session, four decisions, and one new question
that writing the PRD made unavoidable.

This entry records the decisions. The recommendations behind them were the agent's; **every decision
is the owner's**, which is the division `CLAUDE.md` sets for scope, experimental conditions,
architecture and validation methodology — and all four fell in that list.

## The evidence that changed one of the recommendations

Before recommending on `Q-010`, the protocol the datasheet transcribed from the publication was
compared against the reference pipeline's checked-in default profile. **Four independent parameters
coincide exactly:**

| The publication, per `DS-003`'s datasheet | The default profile |
| --- | --- |
| group-holdout, leave-**2**-participants-out | `group_holdout_counts: [2]` |
| **× 5** repeats | `group_holdout_repeats: 5` |
| **seed 42** | `random_seed: 42` |
| *"quantile clipping at the 1st and 99th percentiles"* | `clip_lower_quantile: 0.01`, `clip_upper_quantile: 0.99` |

That profile sets `include_tutorial: true` and names every canonical artefact `*_tutorial_baseline`.
**Inference, labelled:** the published **0.269** was very probably obtained on 70 trials. **Not
verified** — the publication was not re-read, and the analysis repository's `reports/` directory
holds only `.gitkeep`, so there is no published number to check a configuration against.

## The four decisions

### `Q-010` — the tutorial items are in

**70 primary, 63 reported beside it as a pre-registered sensitivity analysis**, and every result
states which footing it used. Comparability carried the decision; three supporting facts carried the
rest. **There is no class-by-time confound to remove** — it is exactly one tutorial item per band,
so the start-of-session trials are balanced across all seven classes, and excluding them removes
10 % of the data without removing a bias. Under leave-2-out the test fold goes from 140 trials to
126. And the contaminant is bounded and measurable, since `istutorial` is a column.

What was weighed and lost: 63 is the cleaner footing for a claim about arithmetic **effort**. This
label is nominal item **difficulty**, so that cleanliness is not what it claims.

### `Q-011` — the baseline is not a class

It is the **normalisation reference**, and its window is
`[onset(started_tutorial_artihmetic), +60 s)`.

Rest against task is trivially separable from EEG, so an eight-class result would be inflated by one
easy class and **not comparable with 0.269**, a seven-class figure. Our own `events.py` docstring had
already named the trap. The reference pipeline does not create such a class either.

**This is the closure that unblocks `PRD-001`.** `CA-4` said *"seven task bands and one baseline"*
against a declared shape, and the baseline is not a value of `difficulty_range`, which is why
`require_difficulty_shape` refuses the real file. The criterion **narrows to its first half and keeps
its number**; the baseline becomes **`CA-9`**, new. Two criteria rather than one reworded, because
they fail for different reasons and a single one covering both gets ticked on whichever half passed.
Criteria are never renumbered, so nothing above `CA-4` moved.

### `Q-012` — the reference is the protocol's fixation

**Primary** the 60 s fixation per participant; **floor** no per-participant normalisation, reported
beside it; **deferred** a per-participant z-score over that participant's own trials, until
`validation-protocol.md` carries a rule for it.

Two options were ruled out by fact, not preference. The reference pipeline's own window is
`[first started_arithmetic − 60 s, …)`, which reaches **40.25–58.28 s into the tutorial block in 18
of 18** and is **disjoint from the protocol's fixation in all 18**. And a per-trial pre-cue interval
**does not exist**: there are **0.5 s** between one answer and the next question, with the typing
window before it.

What decided among the three that remained is **what each can leak**: the fixation contains no
trial, no band and no condition, so there is no label in it to leak, while a z-score over labelled
trials could encode the fold's class distribution. `validation-protocol.md` gained the rule under
`C-1` and a statement, under *The part that makes it real*, that **nothing asserts it yet**.

This closes `Q-012` **for the first pipeline only**. What "relative to the individual's own capacity"
is computed against, when a model is to be read as being *about* that construct, waits for a dataset
carrying a label of the construct's kind — `Q-002`'s unresolved obligation.

### The factory — product first, and QA goes first

`ADR-0004` gained a second amendment today: the orchestrator **is** built, **the product goes
first** up to the first end-to-end result, and the first agent is the **`QA & Validation
Engineer`**, not the `EEG Data Engineer` whose task actually arrived first.

The criterion is **blast radius when a run is wrong**. QA writes in **pull request comments** and
nothing else, the smallest path in `agents.md`'s table; the data engineer's next task is the
preprocessing code, where a wrong decision produces a plausible number about the wrong thing — the
exact failure this project produced by hand yesterday. And the secondary effect is the point: a QA
agent commenting on supervised sessions' pull requests **fills `ops/runs/` with cheap rows**, which
is the only way the ceilings in `budgets.yaml` are raised with ledger evidence instead of by decree.

The counter-argument is on the record and lost: here the methodology is part of what is being built,
not only the means. *Building an orchestrator before there is a repeatable task teaches how to build
an orchestrator, not how to operate a factory.*

## `PRD-002`, and the question writing it opened

`PRD-002` — preprocessing and epoching — is in **`draft`**. Its entire purpose is to execute
decisions that are already written, which is why **every acceptance criterion points at one**: `CA-1`
is `Q-009`'s untracked obligation becoming code, `CA-4` is `Q-011`'s window, `CA-5` is the fit
`Q-012` deferred and `validation-protocol.md` forbids.

Scope decisions worth keeping, all three taken while writing it and recorded as *not* open:

- **Feature extraction is out.** This layer delivers signal and the reference window; computing a
  ratio against it is the next layer's. The split keeps the part that was nearly got wrong — *which*
  window — in the layer whose tests are about windows.
- **It rejects nothing**, which is what lets it run with `Q-007` open, exactly as `PRD-001` did.
- **`sub-008` is not excluded** for being an outlier on two axes. That is the inherited-QC mistake
  `PRD-001` refused, and `data_quality_overall` says `pass` for all 18.

**`Q-013` was opened while writing `RF-7`**: the filter band and method. It blocks `PRD-002`, and
that is why the PRD is `draft` rather than `ready` — which is the owner's step in any case. The
referent is the reference pipeline's stage 2 (`iir_butter`, order 3, 2–40 Hz), the recommendation on
the record is to adopt it for the same reason `Q-010` chose 70, and its cost is explicit: **this
project makes no claim about delta on `DS-003`.**

A third option was rejected on sight and written down anyway: choosing the filter after looking at
the data is a hyperparameter fitted on the test set.

## Also fixed, and it was mine

`open-questions.md`'s header still said **"Next free identifier: `Q-012`"** after `Q-012` had been
opened yesterday — in a pull request of mine, in this repository's most-read file. It now says
`Q-014`, with the correction dated. A counter that is wrong is worse than no counter, because the
next session trusts it.

## What was deliberately not done

**No code.** `workflow.md`: *the decision commit precedes the implementation commit.* The reader
still refuses the real events file, correctly, and making it stop is the next story under `PRD-001`
— after which `CA-8` is walked again and **`PRD-001` can close**. No orchestrator and no agent
definition were written either: the amendment names the first agent, and naming is not creating.
