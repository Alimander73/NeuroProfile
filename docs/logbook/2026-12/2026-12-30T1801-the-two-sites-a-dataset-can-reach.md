---
date: 2026-12-30
type: decision
refs: ["#182", "#176", "#175", PRD-003, RF-16, RF-17]
---

# `#182` on option C: the two sites a dataset can reach become refusals, the other four are left alone

`#176`'s rule named two kinds of failure and reparented eight families. `FeatureError` and
`MontageError` were named and left out, because neither split was obvious. The owner chose **option
C** on 2026-12-30: decide the sites a dataset can actually reach, and take the hard judgements
separately rather than to finish a list.

## What was decided

| Site | What fails | Now |
| --- | --- | --- |
| `bands.py:674` | the montage `RF-16`'s frozen map was not written for | `MontageCoverageError`, a **refusal** |
| `features.py:742` | a band power of zero, so `log10(power / footing)` is undefined | `UndefinedRatioError`, a **refusal** |
| `bands.py:534`, `features.py:596`, `:606` | "which cannot both be true", all three `# pragma: no cover` | `InvariantError` |

Both new classes inherit **the old family as well as `RefusalError`**. That is how option C was kept
literal: every `except MontageError` and every `pytest.raises(FeatureError)` written before today
still catches what it used to, and **not one existing test changed**.

## Reachability was measured, not argued

The two refusals were driven end to end before either was written, with a script over the fixture:

- **`Oz` instead of `O2`** — `Oz` is in the referent's alias table and in none of its five regions,
  so the map has a channel it cannot place **and** declares one the montage does not record. Both
  directions of `RF-16`'s check at once. `EXIT: 2`, nothing written.
- **`O2` flat from end to end** — a filter leaves zero at zero, so the band power is exactly `0.0`
  on **both** sides of the ratio, and the message carries both reasons. `EXIT: 2`, nothing written.

Before today each of those recordings ended `neuroprofile features` in a traceback, and `RF-17` asks
in so many words for *a refusal with its reason rather than a 0, an inf or an "n/a"*.

## A correction to `#182`'s own table, found while implementing it

The issue called `features.py:564` a clear invariant on the strength of its `# pragma: no cover`.
Reading it to edit it shows the pragma covers **one of its two sources**: the other is
`normalisation_violations` over the footing's declaration, which is `#63`'s half and not pragma'd.
So that site is **not** clearly anything, and it was left untouched and moved to the undecided list.
Four sites stay open, not three. The pragma was taken as the classification instead of as a hint —
the same shortcut as counting families instead of reading them, two hours later and by the same
hand.

## Undecided has to mean unchanged

`tests/test_refusal.py` now asserts that `MontageError` and `FeatureError` are **neither base**. A
split is a one-word edit; without that test, the next person to touch either file decides `#182` by
accident and nothing fails. The day those four sites are decided, that test is the one to delete —
deliberately, by somebody reading it.

## Seen to fail

- Either new class reparented to its old family alone: **4 failed** — the two behavioural tests
  through the command, and the two rule entries.
- `MontageError` quietly made a `RefusalError`: **1 failed**, which is the lock doing its job.

## What did not change

No requirement, no criterion, **no metric, no split, no model, no result**. The suite goes 1,266 →
**1,273**. `PRD-003` carries a history row because `RF-16` and `RF-17` are its requirements and
their refusals now reach the person running the command.

## One observation, reported and not acted on

`features.py`'s own text calls a zero band power *"a tripwire and not an expected path"*, reasoning
that over `RF-2`'s five bands on the 0.5 Hz grid no band is empty. That reasoning assumes **signal**.
A disconnected electrode is recorded as zeros and makes the band empty exactly, which the fixture now
demonstrates. The sentence is `RF-17`'s rationale and was left as written; whether a dead electrode
should be refused here or rejected earlier by `Q-007` is the owner's, and nothing was changed on it.
