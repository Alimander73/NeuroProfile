---
date: 2026-12-27
type: milestone
refs: [PRD-003, RF-6, RF-7, RF-8, RF-14, CA-4, CA-5, CA-7, CA-11, Q-007, Q-017, DS-003]
---

# Story `#118`: a bad epoch never becomes a feature, and the count travels with what survived

**The first layer in this repository that rejects anything.** `src/neuroprofile/signal/rejection.py`
holds `REJECTION` — `Q-007`'s two thresholds and `Q-017`'s translation of them, with both windows, in
one frozen constant — and `judge_epoch`, `judge_reference` and `screen`, which apply it to what
`PRD-002` emits and return the proportion rejected **per difficulty band** attached to every epoch
that survived.

`PRD-001` and `PRD-002` both refuse to reject, in writing, and both shipped on that refusal while
`Q-007` was open. That question closed on 2026-12-22 naming *the first layer that computes a number*
as where its rule applies. This is that layer, and `PRD-002` is untouched: `RF-6` and `CA-6` of that
PRD still count without discarding, and a test fails if the criterion ever migrates back there.

## The decision this story made for itself, and why

`RF-8` says the proportion *"travels with the feature table rather than being computable from it on
request"*. **A report that can be recomputed on request is a report somebody can forget to request**,
so the count is carried in the type rather than printed at the end:

- `screen` returns **no bare collection of surviving epochs.** It returns `Survivor` objects, each
  holding its `Epoch`, its own `Judgement` **and the whole `RejectionReport`**, so a later layer
  cannot hold a surviving epoch without also holding the proportion it owes its reader.
- `Screened` has no `epochs` field beside its report. That field would satisfy every other
  assertion in the suite and lose the count the first time somebody reached for the shorter name, so
  **its absence is asserted over the type** rather than promised in a docstring.
- It is **not a cage**, in exactly the sense `normalisation.py` already states: anybody can take
  `survivor.epoch` and walk away. What is enforced is that the **named** path yields no set without
  its count, and a test fails if that stops being true.

`RejectionReport` carries all four of `RF-8`'s obligations: the proportion **per difficulty band**
and not only the total; **zero as zero**; **which trial set** it is over, tutorial items included or
excluded, with `PRD-002`'s `RF-4` 70 and 63 named beside the count this run actually saw; and **each
criterion counted separately with its own provenance** — `dropped > 35` is the referent's own
`max_dropped_samples_eeg: 35.0` and `RMS > 100 µV` is **not** the referent's, which has no voltage
criterion at all.

## The thing an implementation gets wrong by being faithful

`Q-017`, which is the whole of `CA-11`: **an RMS is a mean of squares and does not grow with the
window**, so 100 µV transfers from a 6 s epoch to a 60 s reference window unchanged; **a
dropped-sample count is a sum and does grow**, so 35 of 1,500 rescales to **350 of 15,000** — the
same 2.3 %.

So the limit is chosen by **what kind of segment is being judged** (`Judged.EPOCH` or
`Judged.REFERENCE`) and never by the length of the array in hand. Two consequences, both deliberate:

- `dropped_limit_rescaled_to(15_000)` **derives** the 350 from the 35 and the two windows, and a
  test asserts that the stated `reference_max_dropped_samples` is exactly what it returns — so the
  two numbers in the constant cannot drift apart without a test saying so.
- The limit is the **absolute 350** the owner wrote, not a share rescaled per window. That is
  `RF-14`'s own marked reading, and it is the reason `sub-003` — whose window `RF-10` truncated to
  **14,999** samples so that it shares none with a labelled trial — is judged by the same figure as
  the other seventeen. A strict per-window rescaling would have been 349.98, and a strict equality
  check on the window length would have refused that participant's footing outright.

## Seen to fail before merge

`definition-of-done.md` asks for a test seen to fail. Three were, each by breaking the module on
purpose and restoring it:

**1. The unit error — `dropped_limit_for` returning the epoch's 35 for both kinds.** Twenty-one
tests fail, and the parametrised footing test reproduces the measured price exactly:

```
FAILED tests/test_rejection.py::test_none_of_the_eighteen_measured_footings_fails_the_rule[sub-003]
... (fourteen of the eighteen participants)
FAILED tests/test_rejection.py::test_none_of_the_eighteen_measured_footings_fails_the_rule[sub-020]
14 failed, 4 passed in 0.70s
```

and the criterion's own test names the error with its cost:

```
E       AssertionError: the reference window's limit is the rescaled 350. At 35 this rule would
        withdraw per-participant normalisation from 14 of 18 participants over a mismatch of units,
        which is the set Q-017 discarded option B as written for.
E       assert 35 == 350
E        +  where 35 = dropped_limit_for(<Judged.REFERENCE: 'reference window'>)
```

**14 of 18 against the rule's 0** is the whole of `Q-017` made countable, and it is how the suite
tells the unit error from the rule — by its cost, which is what `CA-11` asks for.

**2. A rejection that travels without its count** — a `Screened.epochs` tuple of bare epochs beside
the report:

```
E       AssertionError: Screened.epochs is a bare collection of epochs, so the proportion can be
        left behind by anybody who reaches for it
E       assert not True
```

**3. A proportion aggregated across bands** — `_per_band` returning one `all` row:

```
E       AssertionError: assert ['all'] == ['3.4-4.1', '4.2-5.1']
E         At index 0 diff: 'all' != '3.4-4.1'
```

## Measured, and not measured

The figures this story works against are **read from the logbook and checked against each other**,
never recomputed: 13 of 1,260 — spread 3, 2, 2, 2, 2, 2, 0 from the easiest difficulty band to the
hardest in six participants, 1,247 out, 1.03 % — from
`2026-12-13T2144-q-007-asymmetry-measured.md`, and the eighteen footings at **19.25 to 50.57 µV**
with **1,207** dropped samples in all from
`2026-12-23T0929-q-017-the-eighteen-footings-measured.md`. The suite asserts that those figures are
internally consistent and that the rule, applied by this module to each footing's own two numbers,
reaches the verdict the owner was given: **zero of eighteen, with margin on both axes.**

**`CA-9` is not met and is the owner's.** The 13 has not been reproduced against the real copy by
this code, and that reproduction is this criterion's second job — it is the first independent
reproduction of a figure that until now exists only in the measurement `Q-007` was closed on.

## What this story did not do, on purpose

No band power, no frequency band, no attenuation, no footing operator and no interpretation: those
are `#119` to `#122`. Nothing here estimates a spectrum — `RF-7` puts the rejection **before**
anything is computed from a sample, and a test asserts that this module imports nothing from
`spectra.py` and that `spectra.py` imports nothing from it, because a rejection applied to the
output and one applied before the computation are indistinguishable from the final table.

No participant-level criterion: `Q-007` declined the referent's stage-1 QC explicitly and its cost
has never been measured here, and `Q-017` kept it that way. No repair: rejecting an epoch and
repairing one are different things and only the first is decided.

And **zero footings over a threshold is not a quality certificate** — an RMS is one number for a
whole 60 s window and for all 19 channels at once, so it cannot see a brief artefact or one bad
channel diluted by eighteen good ones, which is exactly how a 1,390.9 µV epoch lives inside a
recording whose footing reads 50.57 µV. That sentence is in `RejectionReport.declared()` and travels
with the figures rather than with this entry.

## Two refusals that are `RF-6`'s sentence and not an invention

An **unfiltered** segment is refused with its reason: `RF-6` computes the RMS on the filtered
signal, and *"applying the same threshold to unfiltered samples would reject a different set and the
13 would not reproduce"*. An **empty** segment is refused because it has no mean of squares at all.
`RF-12`'s wider list — the declared filter that is not `RF-7`'s among them — is story `#122`'s and is
not anticipated here.

## The commands

```
uv run pytest        948 passed, 4 skipped
uv run ruff check .  All checks passed!
uv run ruff format --check .   192 files already formatted
uv run mypy          Success: no issues found in 50 source files
```

Seventy of those tests are this story's, on built fixtures with `data/raw/` absent and no network
(`RNF-5`). Two shapes of fixture: epochs whose samples are a **chosen RMS**, constant at a value in
volts so that 100.0 µV and 100.1 µV are exact rather than nearly — at a boundary the comparison is
what is under test, not a physical signal — and `PRD-002`'s own path with MNE really applying
`DS003_FILTER` to real sinusoids, so that `RF-1` is asserted over what that layer emits.
