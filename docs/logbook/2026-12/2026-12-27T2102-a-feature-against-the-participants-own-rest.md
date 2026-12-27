---
date: 2026-12-27
type: milestone
refs: [PRD-003, RF-17, RF-9, RF-10, RF-11, CA-14, CA-6, CA-11, Q-012, Q-016, Q-008, DS-003]
---

# Story `#121`: a feature that stands against the participant's own rest

`PRD-003`'s `RF-17` has code. `src/neuroprofile/signal/features.py` computes
`log10(power / footing)` for the same band and the same channel or region, against the participant's
own 60 s fixation window and nothing else — **the first number in this repository that is relative to
an individual's own rest rather than absolute**, which is the shape `Q-002`'s construct asks for and
which no figure here has ever had.

What remains of `PRD-003` is story `#122` alone: `RF-12`'s refusal list and `RF-13`'s caveat table.

## What was built, and where the operator lives

`signal/features.py`, **770 lines**, and `tests/test_features.py`, **1,039 lines** with **37** tests.

- **`OPERATOR`**, a frozen `LogRatioOperator` in `WELCH`'s, `BANDS`' and `REJECTION`'s shape:
  `name`, `base` 10.0, `decibel_factor` 10.0, `unit`, `source`. `applied_to(power, footing)` is the
  operator in the one line where it could have been written as something else, and
  `in_decibels(figure)` is the factor of ten a **power** ratio carries. It is a constant and not an
  argument for the reason the other three are: §8 C, option C3, 2026-12-24 has a closure's name on
  it, and a caller choosing a difference instead would be reopening that question rather than
  passing a parameter.
- **`footing_powers_of(verdict) -> FootingPowers`** — the divisor, estimated and integrated **by
  this module** from `rejection.screen`'s own `FootingVerdict`. No caller passes a footing's band
  powers, exactly as no caller passes `WELCH`'s parameters or a band edge, which is what makes
  `RF-17`'s *same filter, same grid* a property of the code rather than of a convention.
- **`features_of(powers, footing) -> Features`** — one epoch's 120 band-power figures over one
  participant's rest, giving 95 per-channel and 25 per-region `Feature`s.
- **`Feature`** carries `epoch_power`, `footing_power` (both required, no default), `log10_ratio`,
  `segments`, `basis`, `operator`, `source`. `in_unit(unit)` returns a `Stated`, which holds the
  unit with the number; `reconstruction()` returns the referent's `cur - base` and the plain ratio,
  each naming itself as a rebuild from the pair.
- **`FeatureError`** with `.problems`, like the four refusals before it.

**The operator is in a module of its own, and that is this story's one structural choice.**
`tests/test_bands.py` asserts that `log10` does not appear in `bands.py` — written by `#119`,
kept by `#120`, and on that list precisely because the operator belonged to a story that had not
been cut yet. This is that story, and **the assertion was not moved, weakened or deleted**: the
operator went somewhere else instead, which is what `#117` asked of whoever needed one of those
names. `tests/test_features.py` reads `tests/test_bands.py`'s own source and fails if that list ever
loses `log10` or `footing_of`. A **new top-level package** was not created and was not considered
this story's to create: `docs/architecture/overview.md` assigns feature extraction to `signal/`, and
a new package is a structural change and the owner's.

## The four checks

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
```

```text
======================= 1073 passed, 4 skipped in 21.51s =======================
All checks passed!
65 files already formatted
Success: no issues found in 56 source files
```

The four skips are `tests/test_layer_boundaries.py`'s own, unchanged: two permitted by
`MNE_ALLOWED`, one by `SCIPY_ALLOWED`, one by `NETWORK_ALLOWED`. **`ADR-0006` is untouched** — this
module imports no `mne`, no `scipy` and only `numpy`, and a test asserts all three.

## The ratio is known by construction, and so is the zero

The signal is a tone at **10 Hz** — inside `alpha`, on a bin of the 0.5 Hz grid `WELCH` fixes, and
recorded in `MEASURED_RESPONSE` as passing `1.0000` of its power through `RF-7`'s filter. A tone of
amplitude `a` carries variance `a**2 / 2`, so a footing at `a` and an epoch at `2a` put a ratio of
**exactly 4** in that band whatever the window length.

```bash
uv run python -c "
import tests.test_features as t
f = t.features_at(t.REST_V).of_channel('Fz','alpha')
print('residual at rest:', repr(f.log10_ratio))
print('epoch  V**2:', repr(f.epoch_power.power_v2))
print('footing V**2:', repr(f.footing_power.power_v2))
print('segments:', f.segments)
g = t.features_at(2.0*t.REST_V).of_channel('Fz','alpha')
print('log10 at 4x:', repr(g.log10_ratio), '| dB:', g.in_unit(t.Unit.DECIBELS))"
```

```text
residual at rest: -7.232455999149659e-16
epoch  V**2: 5.0000000000000015e-11
footing V**2: 5.00000000000001e-11
segments: 5 segment(s) against 59
log10 at 4x: 0.6020599913279616 | dB: +6.0206 dB
```

`log10(4) = 0.6020599913279624`, and ten times it is `+6.0206 dB`. **The residual at rest is the
finding worth keeping.** Equal amplitudes on both sides are the *same quantity twice*, and the figure
comes back as `-7.2e-16` rather than bit-zero — because the epoch's band power is an average of **5**
Welch segments and the footing's of **59**. `RF-17`'s asymmetry is visible in the sixteenth decimal
place of a noiseless sinusoid. The test therefore asserts zero at rest **with a tolerance and with
the reason written beside it**; `assert feature.log10_ratio == 0.0` would have been the one place a
test could hide the caveat this operator carries.

## `CA-14`'s five failures, each seen failing

Every mutation below was applied to `src/neuroprofile/signal/features.py`, the file's own tests run,
and the file restored. The command is the same each time:

```bash
uv run pytest tests/test_features.py -q --no-header --tb=line
```

Of 37 tests:

| # | Mutation | What failed |
| --- | --- | --- |
| **A** | `applied_to` returns `power_v2 - footing_v2` — *a subtraction wearing the logarithm's name* | **7 failed, 30 passed** |
| **B** | `footing_powers_of` stops asking `normalisation_violations` — *a footing from labelled trials accepted* | **1 failed, 36 passed** |
| **C** | `Feature.declared()` drops `footing_power_v2` — *the window but not the value* | **2 failed, 35 passed** |
| **D** | `declared()["feature_in_decibels"]` becomes a bare number — *a dB table that does not say dB* | **1 failed, 36 passed** |
| **E** | the zero-footing refusal removed — *a feature emitted against a zero footing* | **2 failed, 35 passed** |
| **F** | `Feature.declared()` drops `segments.declared()` — *the 5-against-59 caveat* | **2 failed, 35 passed** |
| **G** | `footing_segments=59` written down instead of measured | **2 failed, 35 passed** |
| **H** | the marker check removed — *a footing from another window* | **1 failed, 36 passed** |
| **I** | the filter check removed — *two sides filtered differently* | **1 failed, 36 passed** |
| **J** | the participant check removed — *an epoch over somebody else's rest* | **2 failed, 35 passed** |
| **K** | the zero-epoch refusal removed — *the mirror of `RF-17`'s zero* | **1 failed, 36 passed** |

The output of each, trimmed to the assertion that fired:

**A — the subtraction.** The difference of the two powers is `1.5e-10` where the feature is
`0.602`, and six tests say so:

```text
E   assert 1.4999999999999995e-10 == 0.6020599913279624 ± 1.0e-12
E   assert 1.4999999999999994e-09 == 6.020599913279624 ± 1.0e-11
E   Failed: DID NOT RAISE ZeroDivisionError
E   Failed: DID NOT RAISE ValueError
FAILED test_the_feature_is_the_base_ten_logarithm_of_the_ratio_of_the_two_band_powers
FAILED test_doubling_and_halving_sit_the_same_distance_from_rest_and_a_plain_ratio_does_not
FAILED test_ten_times_the_figure_is_the_same_figure_in_decibels
FAILED test_the_feature_is_none_of_the_three_operators_section_eight_c_discarded
FAILED test_the_refusal_of_a_zero_footing_is_not_a_figure_wearing_a_placeholder
FAILED test_a_zero_epoch_is_refused_the_same_way_and_the_decision_is_this_storys
FAILED test_a_region_feature_is_the_ratio_of_the_two_region_powers
7 failed, 30 passed in 4.36s
```

**B — the footing from labelled trials.**

```text
E   Failed: DID NOT RAISE FeatureError
FAILED test_a_footing_whose_declaration_names_labelled_trials_is_refused_by_the_checker
```

**C — the window without the value.**

```text
E   KeyError: 'footing_power_v2'
E   AssertionError: footing_power_v2
    assert 'footing_power_v2' in {'band': 'alpha', 'edges_hz': '[8, 13)', ...}
```

**D — the decibel table that does not say decibels.**

```text
E   AssertionError: assert False
     +  where False = <built-in method endswith of str object>('dB')
     +    where ... = '+6.0206'.endswith
```

**E — the zero footing.** The refusal removed, what arrives is not a `0` or an `inf` but an
unhandled `ZeroDivisionError`, which is not *refused with its reason* either:

```text
E   ZeroDivisionError: float division by zero
FAILED test_a_zero_footing_yields_no_feature_at_all
FAILED test_the_refusal_of_a_zero_footing_is_not_a_figure_wearing_a_placeholder
```

**F — the caveat dropped.**

```text
E   KeyError: 'epoch_segments'
E   AssertionError: epoch_segments
```

**G — the count written down.** This is the one worth reading twice:

```text
E   assert 59 == 58
     +  where 59 = SegmentAsymmetry(epoch_segments=5, footing_segments=59).footing_segments
E   assert 59 not in {0.0, True, 10.0, 59}
```

A module that had written `59` into itself would report the wrong caveat for **`sub-003`**, whose
reference window `PRD-002`'s `RF-10` truncates to 14,999 samples — 5 against **58** — and nothing
would have failed. The counts are read off the two spectra and a test asserts that no segment
count, and no window length, is a literal in the module at all.

**H — the footing from another window.** The refusal survives the mutation and **loses its reason**,
which is the failure:

```text
E   assert 'RF-9' in "the footing of sub-001: the transform was fitted on a segment from
    'started_arithmetic' and not from 'started_tutorial_artihmetic', the only segment Q-012
    established carries no condition"
```

This is how the door turns out to have **two locks**. `validation.normalisation_violations` faults
the marker in the declaration as well, so removing this layer's own check still refuses — the
message that comes back is the checker's. What this layer's check adds is `RF-9` and `CA-6` by name;
what the checker adds is that the refusal survives somebody deleting them. Both are asserted, and
the redundancy is deliberate and now recorded.

**I — two filters.**

```text
E   Failed: DID NOT RAISE FeatureError
FAILED test_a_footing_filtered_differently_is_refused
```

**J — somebody else's rest.**

```text
E   Failed: DID NOT RAISE FeatureError
FAILED test_an_epoch_over_somebody_elses_rest_is_refused
E   assert 1 >= 2   # and the error stopped carrying every reason at once
FAILED test_the_error_carries_every_reason_at_once
```

**K — the zero epoch.** The refusal this story added for itself, removed, leaves the bare domain
error it exists to replace:

```text
E   ValueError: math domain error
FAILED test_a_zero_epoch_is_refused_the_same_way_and_the_decision_is_this_storys
```

## Three decisions this story took for itself, and they are shapes

1. **A zero footing refuses the whole set, not one figure.** `CA-14` fails *a feature emitted at all
   against a zero footing*; refusing only that figure and emitting the other 119 would satisfy the
   letter. It refuses all 120, which is `band_powers`' own habit — *120 figures or none* — because a
   legitimate `alpha` figure emitted beside a `delta` that could not be computed is the quiet
   output. **It changes nothing observable**: on `RF-2`'s five bands over the 0.5 Hz grid no band is
   empty, `delta` holding six bins, so this is a tripwire that no recording reaches.
2. **A zero *epoch* is refused the same way.** `RF-17` names the divisor's zero, because that is the
   one undefined by division. `log10(0 / x)` is undefined too, and the alternative was a bare
   `math domain error` with no reason attached. This widens nothing — an epoch of all zeros produced
   no reportable figure before either — and it is named here because the requirement does not name
   it.
3. **`FootingPowers` exists at all.** The divisor could have been derived inside `features_of` from
   the verdict on every call, which would have recomputed a 15,000-sample Welch once per epoch.
   Separating it puts every refusal of `RF-9`, `CA-6` and `CA-11` in one constructor and computes
   the rest once per participant. A shape, and not a scientific choice.

And one thing **removed** rather than added: a check that the two sides' `BandAttenuation` is equal.
`attenuations_for` derives `RF-3`'s pair from the filter and from nothing else, so comparing filters
**is** comparing attenuations, and a second comparison was a branch no input could reach — an
assertion that cannot fail, which this repository counts as worse than no assertion. The equality is
asserted in the tests instead, over all 120 features, which is where story `#120` asked it be said
out loud.

## What `RF-17` carries and does not fix, and what it does not claim

- **The 5-against-59 asymmetry.** Named in every feature and every declaration, measured off the two
  spectra, and **not repaired**: a logarithm of a ratio of two noisy estimates is *biased, not merely
  noisy*. `RF-17` says so and this module says so.
- **The cancellation, with its limit.** A ratio cancels the band's attenuation **only where the
  spectral shape within the band matches on both sides**; otherwise what survives is a gain-weighted
  ratio — far less attenuation-bound than a difference and **not** attenuation-free. The six-bin
  demonstration is `2026-12-24T2040-prd-003-question-c-answered.md`: same shape, the ratio is
  invariant at 2.5 and the difference loses **51 %** of its size, 36.0 against 17.63; tilted shape,
  the ratio is off by **28 %**, 3.19 against 2.5. Those figures are carried in
  `OPERATOR.declared()["cancellation"]`, with their source, so a table cannot state the loose
  version.
- **The label.** A result under this normalisation is a result about **nominal item difficulty**
  (`difficulty_range`), never about the construct. That is `Q-008`'s subject and waits for a dataset
  this project does not have. The sentence is in `OPERATOR.declared()["label"]` and therefore in
  every feature's own declaration; `RF-13`'s caveat **table** is a different thing and is still
  story `#122`'s.
- **`Q-016` stays open.** The rule is judged under claim `C-1` — `validation.CLAIMS`' key
  `"unseen-participant"` — and the claim is a module constant and **not an argument**: a caller
  choosing it would be answering `Q-016` in a keyword. The strict reading under `C-2` and `C-3`
  remains `validation.py`'s, provisional there, and is neither widened nor narrowed here.

## What was **not** verified

> ***Corrected 2026-12-27T2209, the same day and on the owner's ask.*** The first and third bullets
> below **stopped being true within the hour**: he asked for the walk, it was extended to `RF-17` and
> **run against the real copy** from this worktree, reading the data root as an argument. **1,260 in,
> 13 rejected, 1,247 out, 149,640 features**, every `CA-9` figure reproducing. The command and its
> unedited output are in `2026-12-27T2209-the-ca-9-walk-extended-to-features.md`. The bullets are
> left standing rather than rewritten, because what this entry recorded at the time it was written is
> itself part of the record; read them with this note. **The second bullet is unchanged**: `CA-9` was
> not re-walked and is not an agent's to tick.

- **No feature was computed from a recording.** `data/raw/` is absent from this worktree by
  `ADR-0003` and the suite is synthetic by `RNF-5`. Every number above is from a constructed tone.
- **`CA-9` was not re-walked, and is not this story's to re-walk.** The owner met it on 2026-12-27
  against the real copy and `PRD-003` §9 records it. What his walk read were **band powers** — the
  feature's raw material — and not features, because `RF-17` had no code until today.
- **The chain was not run end to end**, because nothing in this repository chains it: there is still
  **no CLI**, and whether this layer gets a command is structural and the owner's. The one path that
  exists is the program quoted whole in `2026-12-27T1728-the-ca-9-walk-and-what-it-found.md`.
  Extending it to features is three lines, and they are written below **unrun**, for the owner or
  for story `#122` to run from the main checkout. **No number is quoted for it, because none was
  read.** *(Run at 22:09 the same day, on the owner's ask — see the note above and the entry it
  names.)*

```python
# Inside that walk's per-participant loop, after `screened = screen(epochs, footing)`:
#     from neuroprofile.signal.features import features_of, footing_powers_of
#     rest = footing_powers_of(screened.footing)        # refuses a failed footing by name
# and inside its `for survivor in screened.survivors:` loop, beside `powers = band_powers(...)`:
#     features += features_of(powers, rest).n_features
# `rest` is computed once per participant; 1,247 surviving epochs x 120 would read 149,640
# features, the same count as the band powers they are built from.
```

## Documents brought into line in this commit

- `docs/architecture/overview.md` — layer 4 said *no feature is reportable yet*, which stopped being
  true today. The row now names `#121`, what it refuses, the pair, the units and the asymmetry, and
  says that `#122` and the absence of a CLI are what remain.
- `docs/science/open-questions.md` — `Q-012` gains a dated note: its **unfinished half** has code,
  and its own boundary sentence about nominal item difficulty is now carried in the code rather than
  only in this file.
- `docs/science/validation-protocol.md` — claim `C-1`'s rule gains a dated note: story `#63`'s
  refusal now stands in front of something that would otherwise have been computed, which is what
  `PRD-002`'s `CA-5` said it did not. What is allowed and what is forbidden has **not** changed, and
  neither has the stated limit that nothing prevents concatenating arrays by hand.

**No requirement, criterion or figure of `PRD-003` was changed**, and nothing in it turned out
ambiguous or contradictory within this story's scope. The `beta` question `#120` raised was answered
by the owner on 2026-12-27 with option A, so `RF-13` still names `delta` and `highbeta` only — read
and not re-opened here.
