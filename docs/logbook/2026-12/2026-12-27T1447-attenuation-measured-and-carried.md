---
date: 2026-12-27
type: milestone
refs: [PRD-003, RF-3, RF-4, RF-5, CA-1, CA-2, Q-014, Q-013, DS-003]
---

# Story `#120`: three frequencies measured, and every band-power figure carrying both of its edges

The fourth story of `PRD-003`'s epic `#116`, and **the one that owed a measurement before it owed a
feature**. `MEASURED_RESPONSE` held seven frequencies and three band edges were missing; they are
measured now, which closes the last six of the ten edges `RF-3` asks about. On top of that,
`src/neuroprofile/signal/attenuation.py` turns a band and the filter its samples carry into the
measured attenuation at **both** of that band's edges, and `BandPower` carries one in a field with
**no default** — so `Q-014`'s option D stops depending on anybody remembering to write a caveat.

## The measurement, which came first

`RF-4` asks that the table be extended **by measurement and not by interpolation**, with story
`#61`'s own method: a 120 s sinusoid at 250 Hz, RMS over the middle 80 s so no edge of the recording
is in the window, through the real filter. That method is already in the repository as
`tests/test_filtering.py`'s `filtered_at`, so the command reuses it character for character rather
than restating it:

```
uv run python -c "
import sys
sys.path.insert(0, 'tests')
from test_filtering import SINGLE_PASS, filtered_at
for hz in (8.0, 13.0, 30.0):
    zero, _ = filtered_at(hz)
    single, _ = filtered_at(hz, SINGLE_PASS)
    print(f'{hz:5.1f} Hz  zero-phase {zero:.6f}  single pass {single:.6f}')
"
```

```
  8.0 Hz  zero-phase 1.000000  single pass 1.000000
 13.0 Hz  zero-phase 0.999973  single pass 0.999986
 30.0 Hz  zero-phase 0.817196  single pass 0.903989
```

The same command over all ten frequencies reproduces the seven story `#61` measured on 2026-12-13 —
`1.0: 0.000156`, `2.0: 0.250000`, `4.0: 0.987864`, `10.0: 1.000000`, `20.0: 0.993333`,
`40.0: 0.250000`, `50.0: 0.020309` — each inside the `abs=0.002` the suite already asserts them to,
which is what makes the three new rows a measurement by the same method and not beside it. The table
is written to **four decimal places**, so `13.0` is recorded as `1.0000`: that is a rounding, it is
stated in the constant's docstring, and the raw figure is above.

**One of the three is not what the three clean bands were taken to be.** `theta`'s 8 Hz and `alpha`'s
8 and 13 Hz come back clean, as expected. **30 Hz does not: 81.72 % of the power survives
zero-phase**, so `beta`'s upper edge loses **18.28 %** and `highbeta`'s lower edge is already inside
the rolloff. Measured at all ten edges, **`alpha` alone is clean at both of its own**. That is a
measurement and it is recorded as one; **what a table must therefore say about `beta` is the
owner's** — `Q-014`'s closure permits no claim about `delta` or `highbeta` and says nothing about a
third band, and widening that sentence is a decision about what a result may claim.

`docs/science/validation-protocol.md` and `Q-014` in `docs/science/open-questions.md` each carry a
dated note saying so; neither older sentence was rewritten, because each was a dated reading of the
seven frequencies then measured.

## What exists

- **`signal/attenuation.py`** — a module of its own, **not** an addition to `bands.py` and **not** a
  new package, for the reason `#117`, `#118` and `#119` all recorded: `overview.md` assigns this work
  to `signal/`. It is **the only module that reads `MEASURED_RESPONSE`**.
  - `EdgeAttenuation`: `edge`, `frequency_hz`, `power_surviving`, `phase`, with `power_attenuated`,
    `decibels`, `is_clean`, `stated()` and `declared()` derived from the one measured figure.
  - `BandAttenuation`: `band`, `lower`, `upper`, `parameters`, `source`. **There is deliberately no
    scalar field summarising the two** — a band reported as *attenuated* with one number hides which
    end of it is missing. `worst` names the edge it came from, so it is not that scalar.
  - `attenuation_of(band, parameters, source)`, `attenuations_for(bands, parameters, source)` and
    `measured_at(frequency_hz, parameters, source)`.
  - `Band`, a `Protocol` of `name` and `edges_hz`. **This is the one decision this story made for
    itself and it is a shape, not a science question**: a structural type instead of an import keeps
    the dependency running one way, `bands.py` into `attenuation.py`, so `RF-2`'s edges stay written
    in exactly one place and there is no import cycle. The reason is in the module's docstring.
  - `AttenuationError`, carrying `.problems` like `SpectrumError`, `RejectionError` and
    `MontageError`.
- **`BandPower.attenuation`** in `bands.py` — a required field, so `CA-1` holds **by construction**:
  there is no way to build a figure without its band's caveat. `declared()` carries both edges under
  `BandAttenuation`'s own keys, and `__str__` says the pair out loud.
- **`Spectrum.filter_parameters`** in `spectra.py` — `RF-5`'s first leg. `estimate_spectrum` reads it
  off `segment.provenance` and still takes one argument, so the filter reaches the layer that builds
  the figure **without any caller passing it**. `None` means unfiltered and not unknown, as in
  `windows.Provenance`, and nothing in `spectra.py` draws a consequence from it: a spectrum is not a
  feature.
- **Two refusals, both `RF-5`'s own**: a spectrum whose samples declare **no filter**, and one whose
  filter `MEASURED_RESPONSE` was not measured on. Both happen before a single figure exists — 120
  figures or none. `RF-12`'s wider refusal list is still story `#122`'s and was not anticipated here.

## A boundary moved deliberately, and said so

`tests/test_bands.py` ended with a scope assertion that `MEASURED_RESPONSE` does not appear in
`bands.py`'s source. **Not one name was dropped from it.** The test is renamed and re-reasoned —
`test_this_module_reads_no_response_table_no_footing_and_no_threshold` — because what it means has
narrowed: the attenuation is now **carried** there and **read** in `attenuation.py`. The same holds
for `tests/test_spectra.py`'s matching assertion, which says the attenuation is *"story #120's,
carried with a band"* and is still exactly right. `#117` asked that whoever moved one of these say
so rather than quietly deleting it.

## The mutations, seen to fail

The four the issue names, plus `CA-2`'s own. Each was applied to the working tree, the tests were
run, and the tree was restored from a copy taken first.

1. **A figure with no attenuation** — `BandPower.attenuation` given a `None` default and dropped from
   the per-channel construction: 3 failures, `test_a_figure_without_its_attenuation_cannot_be_constructed_at_all`
   (`assert None is <dataclasses._MISSING_TYPE>`),
   `test_every_one_of_the_hundred_and_twenty_figures_carries_its_own_bands_attenuation` and
   `test_the_figure_states_both_edges_and_writes_a_clean_bands_zero_out`.
2. **An attenuation interpolated between 4 and 10 Hz** — `measured_at` made to interpolate linearly
   between the two neighbouring measured points: 7 failures, the six parametrized cases of
   `test_a_frequency_between_two_measured_points_is_refused_and_not_interpolated` (`DID NOT RAISE
   AttenuationError`) and `test_the_figure_is_the_table_and_not_a_reading_of_the_curve`.
3. **A single figure for a band instead of both edges** — `BandAttenuation` collapsed to one
   `attenuation` field holding the worse edge, with `lower` and `upper` as properties returning it:
   8 failures across `tests/test_attenuation.py` and `tests/test_bands.py`, including
   `test_there_is_no_single_figure_for_a_band` and
   `test_delta_is_a_measurement_of_two_to_four_hz_wearing_a_one_to_four_hz_label`.
4. **A clean band whose zero is omitted rather than written** — `declared()` returning `""` for a
   clean edge: 2 failures, `test_a_clean_band_carries_its_zero_rather_than_omitting_it` and
   `test_the_figure_states_both_edges_and_writes_a_clean_bands_zero_out`.
5. **`CA-2`: a figure computed from the nominal parameters** — `measured_at` made to return
   `1/(1+(f/40)**6)` above 20 Hz: 10 failures, among them
   `test_the_figures_are_not_the_analytic_response_of_a_lone_third_order_stage` and
   `test_an_edge_figure_is_not_the_nominal_half_power_point`.

`CA-2` is asserted from the other side too, and that assertion was also seen to fail: a test reads
`attenuation.py`'s own AST and fails if `power_at_edge`, `amplitude_at_edge`, `effective_order`,
`butter`, `freqz`, `filter_data` or `interp` appears there, and
`test_the_nominal_check_would_notice_a_computed_figure` runs it against a module that does read
`power_at_edge` and asserts that it raises. The first catches a wrong number; the second catches the
route that produced the wrong number twice.

## The checks

```
uv run pytest -q          1029 passed, 4 skipped in 19.34s
uv run ruff check .       All checks passed!
uv run ruff format --check .   63 files already formatted
uv run mypy               Success: no issues found in 54 source files
```

The four skips are `tests/test_layer_boundaries.py`'s own, two for `MNE_ALLOWED`, one for
`SCIPY_ALLOWED` and one for `NETWORK_ALLOWED`. **`MNE_ALLOWED` and `SCIPY_ALLOWED` are unchanged**:
`attenuation.py` imports neither, and a test asserts that it imports no `numpy` either — it reads a
table, it does not design a filter.

## What was not verified, and what was not decided

- **`CA-9` is the owner's and is not ticked here.** No feature has been computed from the real
  downloaded copy by any of this code, the suite is synthetic by `RNF-5`, and the 1,260 epochs with
  five bands each carrying an attenuation are the criterion that separates a layer that works from
  one that passes its own fixtures.
- **No requirement, criterion or figure of `PRD-003` was changed.** `RF-4`'s sentence *"Read on
  2026-12-23, it holds seven frequencies"* stays true as the dated reading it is, and the three it
  named are now measured and added, which is what it asked for.
- **Whether `beta` joins `delta` and `highbeta` in `RF-13`'s sentence is open and is the owner's.**
  The measurement is above; the consequence is not drawn in code or in a document.
- **The fixtures in `tests/test_bands.py` declare `RF-7`'s filter without applying it**, except
  `cut_recording`, which now runs the real `filter_samples` over all 19 channels. The reason is
  written where it is done: the band integral is what those tests are about, so the tones stay exact
  and a figure stays assertable against `a**2 / 2`, while the filter's own effect on those
  frequencies is measured in `tests/test_filtering.py`, where it is the thing under test.
