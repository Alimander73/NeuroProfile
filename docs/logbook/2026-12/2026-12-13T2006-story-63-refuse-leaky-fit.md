---
date: 2026-12-13
type: decision
refs: [PRD-002, CA-5, RF-5, Q-012, C-1, "#57", "#63"]
---

# Story `#63`: the deferred option is refused, and it says why

Five stories of epic `#57` built something. This one **prohibits**, and with it every story of the
epic is closed. What remains is `CA-8`, which is the owner's.

## What two documents said they were owed

`Q-012` closed on 2026-12-11 choosing the protocol's own 60 s fixation as the footing for a
per-participant transform, and **deferred** — did not reject — a z-score over the participant's own
labelled trials. The rule went into `validation-protocol.md` under claim `C-1`:

> A per-participant transform may be fitted on a held-out participant's own data only when the
> segment it is fitted on **carries no condition**.

And then both documents said, in writing, that nothing enforced it. `Q-012`: *"owes the test that
enforces it"*. The protocol, of its own rule: ***"This rule is prose and nothing asserts it."***
Prose does not fail a build. This story is that assertion, and both sentences are now rewritten
rather than left standing.

## The owner's decision: option A, two halves

Three shapes were put to the owner on 2026-12-13 and **A** was chosen.

- **A — a refusal that speaks, in `signal/`, and the rule auditable in `validation.py`.** Chosen.
- **B — purely structural**, a footing constructible only from a `Reference`. Its strength is kept
  (a `Reference` still has no band field, by construction) but a `TypeError` does not say *why*, and
  the issue asks for a refusal *with its reason*.
- **C — a declared escape hatch**, `transductive=True` recorded as a violation. Honest about
  `Q-012` having deferred rather than rejected, but it opens the forbidden path today. The order is
  the other way round: the protocol writes its rule first, the code gains the parameter second.

## Why two halves and not one

`validation.py` is deliberately free of EEG — its own docstring says *"nothing here is EEG"* — and
that is the only reason the leakage rules can be asserted with `data/raw/` absent, which is `CA-7`.
So the rule could not live entirely there without importing arrays, nor entirely in `signal/`
without leaving the protocol's module with prose again.

- `signal/normalisation.py` holds the samples. `footing_of(epochs.reference)` returns a `Footing`;
  `footing_of` of a trial, a list of trials, the whole `Epochs` container or a bare array **raises
  `NormalisationError`**, naming the question that deferred the option, the protocol's rule, what the
  leak actually is, and the admissible path.
- `validation.normalisation_violations` holds the rule. It judges a **declaration** — a marker and a
  count of labelled trials — and never sees an array.
- They **cross** in a test: the footing this layer hands over is judged by the protocol's own
  checker, the same arrangement `violations` and the splitters have had since `PRD-001`.

The container is refused even though it contains the reference. Taking the reference silently out of
an object full of labelled trials is exactly how the convenient path becomes the inadmissible one;
the caller writes `epochs.reference` and means it.

## What this is not, said plainly

**It is not a cage.** Anybody can reach into `Epochs.epochs`, concatenate the arrays and fit
whatever they like. `numpy` takes no instruction from this repository. What is enforced is narrower
and is worth stating exactly: the **named** path yields the admissible footing, asking it for the
inadmissible one is refused with its reason, and a test fails if either stops being true. Claiming a
sandbox would be the sort of overclaim this repository exists to refuse, so `PRD-002`, the protocol
and the module's own docstring all say so.

## One reading taken, and flagged for the owner

The rule is written under `C-1`. The protocol says nothing about `C-2` or `C-3`, where the
participant **may** legitimately appear on both sides. The leak has the same shape under all three —
a transform that has seen labelled trials has seen their labels — so the checker applies the same
rule to each, which is the strict direction.

**That extension is this module's reading and not a decision.** It is recorded as awaiting the owner
in `PRD-002` and in `validation-protocol.md`, because a rule quietly widened is a rule somebody else
will have to discover.

## Seen to fail before merge

| Broken to | Output |
| --- | --- |
| remove the refusal (hand back the reference instead) | `Failed: DID NOT RAISE NormalisationError`, twice |
| downgrade the refusal to a `warnings.warn` | `Failed: DID NOT RAISE NormalisationError` |
| keep the reference from reaching the consumer | `NormalisationError: the reference window is empty, so a transform fitted on it is not a fit` |

The third is the one worth reading twice. If the admissible footing never arrives, the refusal is a
sign on a door with no room behind it, and the inadmissible path becomes the only one that works —
which is why `RF-5`'s *"emitted beside the epochs"* is part of this story and not only of `#60`.

The first mutation is also instructive for what it did **not** break: handing over a *list* of
labelled trials was still refused, because that path was untouched. One mutation does not test three
paths, and the table says which two it moved.

## Where the epic stands

All six stories of `#57` are closed: `#58`, `#59`, `#60`, `#61`, `#62`, `#63`. `PRD-002` does not
move to `done` on that — `CA-8` is **owner only**, and the epic is left open for the owner to close
with it.
