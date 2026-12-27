---
date: 2026-12-27
type: milestone
refs: [PRD-003, RF-2, RF-16, RF-1, CA-3, CA-12, CA-13, Q-014, DS-003]
---

# Story `#119`: a band power exists, over five bands and no others, per channel and per region

The third story of `PRD-003`'s epic `#116`, and **the first quantity in this repository that
anybody would call a feature's raw material**. `src/neuroprofile/signal/bands.py` turns a `Spectrum`
into **95 absolute band powers per epoch** — 19 channels × `RF-2`'s five bands — and the **25
figures that summarise them**, each region the mean of its own channels' powers. Nothing here is
reportable yet, which is a scope statement and not a gap: the figure is absolute, and the three
things that qualify it are stories `#120`, `#121` and `#122`.

## What exists

- **`BANDS`** — the five bands and their edges in one frozen constant, in `WELCH`'s, `DS003_FILTER`'s
  and `REJECTION`'s shape: `delta` 1-4, `theta` 4-8, `alpha` 8-13, `beta` 13-30, `highbeta`
  30-40 Hz, with `Q-014`'s closure and the referent's `sha256` in its `source`. A band this list does
  not contain is **refused with its reason** and not integrated (`CA-3`), at every door into the
  figures.
- **`REGIONS`** — `ROI_CHANNELS` verbatim, read through the referent's own alias table
  (`T3→T7`, `T4→T8`, `T5→P7`, `T6→P8`). `coverage()` counts both directions, and
  **a montage the map does not cover completely is refused** (`CA-13`).
- **`band_powers(spectrum)`** — the two objects of `RF-16`. The integral is the referent's
  `_band_power`: trapezoidal, over the **half-open** `[fmin, fmax)`, **zero and not `nan`** where no
  bin falls in the interval. `numpy` integrates; `scipy` is still called from `spectra.py` alone.
- Every figure names what it is of — the channel (and the referent's own name for it) or the region
  and the channels it averaged — because `CA-13`'s fourth failure is a figure without either.

## The numbers, and where each comes from

**Nothing below was recomputed for this story.** Each was read from the document that owns it and
verified against the others:

| Figure | Source |
| --- | --- |
| The five bands and their edges | the referent's `BANDS_HZ`, lines 19-23, read first-hand on 2026-12-23 (`sha256 57ff65f5…cf5757`); `RF-2`; `Q-014`'s option D |
| Bins per band at 250 Hz — `delta` **6**, `theta` **8**, `alpha` **10**, `beta` **34**, `highbeta` **20** | `2026-12-23T1012-stage4-read-first-hand.md` and `RF-15`; now asserted against the grid `estimate_spectrum` really produces |
| The region map, 7 + 3 + 3 + 4 + 2 | `ROI_CHANNELS`, lines 28-35, through `_normalize_ch_name`, lines 262-276 |
| **19 of 19** assigned, none left over and none missing | the command in `2026-12-24T2030-prd-003-question-b-answered.md`, now a test over `DS-003`'s own channel list |
| `DS-003`'s 19 channel names | its dataset card, line 64 |

## `CA-12`'s two clauses, which the owner moved here on 2026-12-27

Story `#117` cited `CA-12` and reached two of its four clauses; the other two need a band, which
`#117` names nowhere. Both are tested here:

- **A closed interval fails a test.** The edges 4.0, 8.0, 13.0 and 30.0 Hz are each a bin of the
  0.5 Hz grid, and half open each belongs to the band **above** it, so the five bands partition the
  bins they cover. A tone of amplitude 1.0 exactly on 8.0 Hz gives `alpha` **0.25 V²** and leaves
  `theta` the Hann window's leakage at 7.5 Hz, **1/24**; closed, `theta` reports **0.25** as well —
  six times its own figure, for a band the tone is not in.
- **A grid other than the one `nperseg` fixes fails a test.** The bin counts are asserted against
  the real grid, with the counts a 1 Hz grid would give written out beside them (3, 4, 5, 17, 10),
  because an inequality alone would pass against any grid at all.

## Four tests seen to fail before merge

`definition-of-done.md`: *a test that has never been seen to fail is a line that executes, not a
check*. Each mutation was reverted and the suite is green on the committed code.

**1 — the interval closed at the top** (`<=` for `<` in `FrequencyBand.mask`): **4 failed, 26
passed**.

```text
>       assert theta == pytest.approx(1.0 / 24.0, rel=1e-9)
E       assert 0.2500000000000002 == 0.041666666666666664 ± 4.2e-11
FAILED tests/test_bands.py::test_the_bin_counts_are_a_property_of_the_grid_nperseg_fixes
FAILED tests/test_bands.py::test_every_figure_carries_the_bin_count_of_its_own_band
FAILED tests/test_bands.py::test_the_interval_is_half_open_so_no_bin_belongs_to_two_bands
FAILED tests/test_bands.py::test_a_closed_interval_would_count_an_edge_bin_twice
```

**2 — the region as the power of a mean instead of the mean of powers** (the mean of the channels'
amplitudes, squared): **1 failed, 29 passed**. On `frontal`'s `alpha`, 8.0 V² where the mean of
powers is 10.0.

```text
>               assert figure.power_v2 == pytest.approx(float(np.mean(powers)), rel=1e-12)
E               assert 8.000000000000004 == 10.000000000000004 ± 1.0e-11
FAILED tests/test_bands.py::test_a_region_is_the_mean_of_its_channels_band_powers
```

**3 — the samples-averaged-first figure asked for by name.** `CA-13` wants that variant to fail *by
name*, and **it cannot be introduced inside this module**: by the time `band_powers` is called there
are no samples left to average, and averaging densities instead is the same number, since
integration is linear. So the mutation went into the test, which asked for the defective figure
instead of refusing it — `O1` and `O2` carrying the same tone in antiphase, where the mean of powers
is 0.5 V² and the power of the mean of samples is 1e-30:

```text
>       assert mean_of_powers == pytest.approx(power_of_a_mean, abs=0.4)
E       assert 0.5000000000000001 == 9.880455362216794e-30 ± 0.4
FAILED tests/test_bands.py::test_a_region_is_not_the_power_of_a_mean_of_samples
```

**4 — a sixth band admitted to the constant** (`gamma` 40-50 Hz): **9 failed, 21 passed**, `CA-3`'s
refusal among them.

```text
>       assert BANDS.names == tuple(EXPECTED_EDGES)
E       AssertionError: assert ('delta', 'th...eta', 'gamma') == ('delta', 'th...', 'highbeta')
E         Left contains one more item: 'gamma'
E       Failed: DID NOT RAISE BandError
```

A fifth was run and is recorded for completeness: `WELCH.segment_s` at 1.0 s moves the grid to 1 Hz
and fails **3** of this file's tests, which is `CA-12`'s fourth clause from the other side.

## The one decision this story made for itself, and it is a shape

**An incompletely covered montage is refused rather than summarised over the channels it does
cover.** `CA-13` asks that *a montage in which the map does not assign 19 of 19 channels* fail, and
refusing is the reading that makes a three-channel fixture impossible: every test here runs on
`DS-003`'s own 19 names. The alternative — emit the per-channel figures and skip the regions — was
discarded because `RF-16` emits both objects, and a region quietly averaging fewer electrodes than
its name claims is the quieter of the two faults and the worse. **The count of 19 is not in the
module**: what the module enforces is *every recorded channel assigned and every declared channel
present*, and the 19 belongs to `DS-003` and lives in the test.

## What this story did not do

No attenuation is carried (`RF-3`, `#120`), no footing is applied and nothing is normalised
(`RF-17`, `#121`), no provenance list and no caveat table is built (`RF-11`, `#122`), and
**rejection is not touched** — `REJECTION` is not read here, so none of its numbers is written a
second time. The relative features and the three ratios the referent also emits stay out of scope by
§2, and the two per-channel features it singles out by name — the F4−F3 alpha asymmetry and Fz theta
— are now derivable from the 95 figures without a special case, which is not the same as being
adopted. **Neither is adopted.** A scope test over this module's own source asserts all of it.

**No requirement, criterion or figure of `PRD-003` was changed**, and nothing in it turned out
ambiguous or wrong within this story's scope. `Q-014` gains a note: its point 1 is discharged and
its point 2 is still owed, by `#120`.
