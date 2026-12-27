---
date: 2026-12-27
type: milestone
refs: [PRD-003, RF-17, RF-11, RF-13, CA-14, CA-9, CA-11, Q-007, Q-012, Q-002, Q-008, DS-003]
---

# The `CA-9` walk extended to `RF-17`'s features, and run against the real copy

The owner asked for the walk of story `#121`'s own layer. It was run, from this worktree, against
the real downloaded copy of `DS-003` in the main checkout — the data root is an argument, so nothing
was copied and nothing was written. **1,260 epochs in, 13 rejected, 1,247 out, and 149,640
features.**

This discharges, by measurement, the thing
`2026-12-27T2102-a-feature-against-the-participants-own-rest.md` recorded as **not verified**: until
now no feature in this repository had been computed from a recording. That entry's *What was not
verified* section carries a dated correction pointing here, because a sentence that has stopped being
true is not left standing.

**It is not a re-walk of `CA-9`** — that criterion was met and ticked by the owner earlier today and
is not an agent's to tick. What it does is extend the path `CA-9` established to the layer that did
not exist when he walked it.

## What ran

The program below is the `CA-9` walk's own, with `footing_powers_of` once per participant and
`features_of` once per surviving epoch added to it, plus what a feature can be asked about itself.
It is quoted whole, and the output below it is that command's, unedited. **Run twice** — once from a
file and once through the heredoc quoted here — and the two outputs are byte-identical, so what is
quoted is what produced the figures.

```bash
uv run python - /Users/vincenzomusumeci/Developer/Claude/NeuroProfile/data/raw/DS-003 data/manifests/DS-003-arithmetic-8-level.yaml <<'PY'
"""The CA-9 walk, extended to RF-17's features. Story #121.

Reads the real downloaded copy of DS-003 and computes, for every surviving epoch, the 120 features
of PRD-003's RF-17: log10(power / footing) per band and per channel or region, against that
participant's own 60 s fixation window.

Usage:  uv run python - <data/raw/DS-003> <data/manifests/DS-003-arithmetic-8-level.yaml>

Nothing is written. The EEG stays on disk and out of Git (ADR-0003).
"""

import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from neuroprofile.data.brainvision import read_samples
from neuroprofile.data.events import baseline_window, dropouts, read_events
from neuroprofile.data.manifests import load_manifest
from neuroprofile.data.recordings import read_recordings
from neuroprofile.data.trials import TutorialItems, trial_table
from neuroprofile.signal.bands import BANDS, band_powers
from neuroprofile.signal.features import Unit, features_of, footing_powers_of
from neuroprofile.signal.filtering import filter_samples
from neuroprofile.signal.normalisation import footing_of
from neuroprofile.signal.rejection import screen
from neuroprofile.signal.spectra import estimate_spectrum
from neuroprofile.signal.windows import epoch_recording

root = Path(sys.argv[1])
manifest = load_manifest(Path(sys.argv[2]))
found = read_recordings(root)

considered = rejected = kept = powers_figures = features_count = 0
per_band_considered: Counter[str] = Counter()
per_band_rejected: Counter[str] = Counter()
who: Counter[str] = Counter()
footings: list[tuple[str, int, bool, int]] = []
caveats: set[tuple[str, float, float]] = set()
asymmetries: set[tuple[int, int]] = set()
by_band: dict[str, list[float]] = defaultdict(list)
by_difficulty: dict[str, list[float]] = defaultdict(list)
units_seen: set[str] = set()
zeros = negatives_refused = 0
worst_reconstruction = 0.0
sample_feature = None

for participant in found.participants:
    recording = found.of(participant)[0]
    events = read_events(root / recording.events_table)
    epochs = epoch_recording(
        filter_samples(read_samples(root, recording), recording.channels),
        trial_table(events, tutorial=TutorialItems.INCLUDED),
        baseline_window(events),
        participant=participant,
        dataset=manifest.id,
        dataset_version=manifest.source.version,
        dropouts=dropouts(events),
    )
    footing = footing_of(epochs.reference)
    screened = screen(epochs, footing)
    report = screened.report

    considered += report.considered
    rejected += report.rejected
    kept += report.kept
    who[participant] += report.rejected
    for row in report.per_band:
        per_band_considered[row.band] += row.considered
        per_band_rejected[row.band] += row.rejected

    # RF-17's divisor: taken from the verdict and never from footing_of directly, so a failed
    # footing lands on RF-10's floor by name instead of producing a figure (CA-11).
    rest = footing_powers_of(screened.footing)
    footings.append((participant, footing.n_samples, screened.footing.failed, rest.spectrum.n_segments))

    for survivor in screened.survivors:
        powers = band_powers(estimate_spectrum(survivor.epoch))
        powers_figures += powers.n_figures
        for name, pair in powers.attenuations.items():
            caveats.add((name, pair.lower.power_surviving, pair.upper.power_surviving))

        features = features_of(powers, rest)
        features_count += features.n_features
        asymmetries.add((features.segments.epoch_segments, features.segments.footing_segments))
        for feature in (*features.per_channel, *features.per_region):
            by_band[feature.band.name].append(feature.log10_ratio)
            if feature.log10_ratio == 0.0:
                zeros += 1
            units_seen.add(feature.declared()["feature_unit"])
            rebuilt = feature.reconstruction()
            exact = feature.epoch_power.power_v2 - feature.footing_power.power_v2
            worst_reconstruction = max(
                worst_reconstruction, abs(rebuilt.difference_v2 - exact)
            )
        by_difficulty[survivor.epoch.band].append(
            features.of_region("frontal", "theta").log10_ratio
        )
        if sample_feature is None:
            sample_feature = features.of_channel("Fz", "alpha")

print("OBSERVED DATA — DS-003, the real downloaded copy, read by this branch's code")
print(f"participants       {len(found.participants)}")
print(f"epochs in          {considered}")
print(f"rejected           {rejected}")
print(f"epochs out         {kept}")
print()
print("rejected per difficulty band, easiest to hardest:")
for band in sorted(per_band_considered):
    print(
        f"  {band:>9}  {per_band_rejected[band]} of {per_band_considered[band]}"
        f"  ({100 * per_band_rejected[band] / per_band_considered[band]:.2f} %)"
    )
print("  spread:", [per_band_rejected[band] for band in sorted(per_band_considered)])
print("  participants with a rejection:", sorted(p for p, n in who.items() if n))
print()
print(f"footings           {len(footings)}, failed {sum(1 for f in footings if f[2])}")
print(f"  samples          {sorted({f[1] for f in footings})}")
print(f"  segments averaged {sorted({f[3] for f in footings})}")
print(f"  truncated        {sorted(p for p, n, _, _ in footings if n != 15000)}")
print()
print(f"band-power figures {powers_figures}")
print(f"distinct attenuation rows across every figure: {len(caveats)}")
print()
print("RF-17 — FEATURES, log10(power / footing)")
print(f"features           {features_count}  ({features_count // kept} per surviving epoch)")
print(f"units declared     {sorted(units_seen)}")
print(f"segment asymmetry  {sorted(asymmetries)}")
print(f"features exactly 0 {zeros}")
print(f"worst reconstruction error of cur - base: {worst_reconstruction:.3g} V**2")
print()
print("distribution per band, over every channel and region figure of every surviving epoch:")
print(f"  {'band':>9}  {'n':>7}  {'min':>9}  {'median':>9}  {'max':>9}   {'median dB':>9}")
for band in BANDS.bands:
    values = by_band[band.name]
    print(
        f"  {band.name:>9}  {len(values):>7}  {min(values):>9.3f}  "
        f"{statistics.median(values):>9.3f}  {max(values):>9.3f}   "
        f"{10 * statistics.median(values):>9.3f}"
    )
print()
print("frontal theta against each participant's own rest, per difficulty band:")
for band in sorted(by_difficulty):
    values = by_difficulty[band]
    print(f"  {band:>9}  n={len(values):>4}  median {statistics.median(values):+.4f} log10 ratio")
print()
print("one figure in full, as the layer itself states it:")
assert sample_feature is not None
print(f"  {sample_feature}")
for key in (
    "operator",
    "epoch_power_v2",
    "footing_power_v2",
    "feature",
    "feature_unit",
    "feature_in_decibels",
    "normalisation_basis",
    "segment_asymmetry",
    "label",
):
    print(f"  {key}: {sample_feature.declared()[key]}")
PY
```

```text
OBSERVED DATA — DS-003, the real downloaded copy, read by this branch's code
participants       18
epochs in          1260
rejected           13
epochs out         1247

rejected per difficulty band, easiest to hardest:
    0.6-1.5  3 of 180  (1.67 %)
    1.5-2.4  2 of 180  (1.11 %)
    2.4-3.3  2 of 180  (1.11 %)
    3.3-4.2  2 of 180  (1.11 %)
    4.2-5.1  2 of 180  (1.11 %)
    5.1-6.0  2 of 180  (1.11 %)
    6.0-6.9  0 of 180  (0.00 %)
  spread: [3, 2, 2, 2, 2, 2, 0]
  participants with a rejection: ['sub-005', 'sub-008', 'sub-011', 'sub-012', 'sub-013', 'sub-020']

footings           18, failed 0
  samples          [14999, 15000]
  segments averaged [58, 59]
  truncated        ['sub-003']

band-power figures 149640
distinct attenuation rows across every figure: 5

RF-17 — FEATURES, log10(power / footing)
features           149640  (120 per surviving epoch)
units declared     ['log10(power / footing)']
segment asymmetry  [(5, 58), (5, 59)]
features exactly 0 0
worst reconstruction error of cur - base: 0 V**2

distribution per band, over every channel and region figure of every surviving epoch:
       band        n        min     median        max   median dB
      delta    29928     -2.014      0.027      2.123       0.271
      theta    29928     -2.044      0.053      1.976       0.532
      alpha    29928     -2.128     -0.096      1.586      -0.961
       beta    29928     -2.075     -0.041      2.003      -0.406
   highbeta    29928     -2.090     -0.052      2.772      -0.515

frontal theta against each participant's own rest, per difficulty band:
    0.6-1.5  n= 177  median +0.2451 log10 ratio
    1.5-2.4  n= 178  median +0.1974 log10 ratio
    2.4-3.3  n= 178  median +0.1013 log10 ratio
    3.3-4.2  n= 178  median +0.0770 log10 ratio
    4.2-5.1  n= 178  median +0.0676 log10 ratio
    5.1-6.0  n= 178  median -0.0164 log10 ratio
    6.0-6.9  n= 180  median +0.0097 log10 ratio

one figure in full, as the layer itself states it:
  alpha of channel Fz: -0.253611 log10(power / footing) (-2.53611 dB), 3.93335e-11 V**2 over a footing of 7.053e-11 V**2, 5 segment(s) against 59
  operator: base-10 logarithmic ratio against the participant's own fixation window
  epoch_power_v2: 3.9333535e-11
  footing_power_v2: 7.05299753e-11
  feature: -0.253610752
  feature_unit: log10(power / footing)
  feature_in_decibels: -2.53611 dB
  normalisation_basis: sub-001: the per-participant footing, the 60 s fixation window from 'started_tutorial_artihmetic' (Q-012)
  segment_asymmetry: the two sides are not equally well estimated: the epoch averages 5 Welch segment(s) and the footing 59, so the numerator (the epoch) is the noisier, and a logarithm of a ratio of two noisy estimates is biased and not merely noisy. RF-17 names this and does not fix it; the figure carries it where it is reported
  label: a result under this normalisation is a result about nominal item difficulty (difficulty_range) and never about the construct, which is Q-008's subject and waits for a dataset carrying a label of that kind (Q-012's own boundary)
```

## What reproduces, and what is new

**Everything `CA-9` names reproduces**, line for line with what the owner read: 18 participants,
**1,260** epochs in, **13** rejected with the spread **3, 2, 2, 2, 2, 2, 0** from the easiest
difficulty band to the hardest across `sub-005`, `sub-008`, `sub-011`, `sub-012`, `sub-013`,
`sub-020`, **1,247** out, **18 footings none failed** at 14,999 and 15,000 samples, **149,640**
band-power figures carrying exactly **five** distinct attenuation rows.

What is new is the feature layer, and four things in it are worth writing down.

1. **149,640 features, 120 per surviving epoch**, the same count as the band powers they are built
   from — one feature per figure, no third object emitted, which is `RF-17`'s *nothing is lost*
   holding on real data.
2. **`segment asymmetry [(5, 58), (5, 59)]`.** Both appear, because `sub-003`'s reference window is
   truncated to 14,999 samples by `PRD-002`'s `RF-10` and averages **58** segments where the other
   seventeen average 59. This is the mutation `#121` saw fail — a `59` written into the module
   instead of measured — **confirmed against the real copy**: a hard-coded caveat would have been
   wrong for one participant in eighteen, on 8,220 of the 149,640 features, and nothing would have
   complained.
3. **`worst reconstruction error of cur - base: 0 V**2`.** Over all 149,640 features the referent's
   subtraction rebuilt from the pair is **bit-identical** to the subtraction of the two powers. The
   reconstruction `RF-11`'s amendment exists for is exact and not merely close.
4. **`features exactly 0: 0`** and **`units declared: ['log10(power / footing)']`** — no figure
   landed on the tripwire, and every one of them named its unit.

## The distribution, which is observed data and nothing else

| band | n | min | median | max | median in dB |
| --- | --- | --- | --- | --- | --- |
| `delta` | 29,928 | −2.014 | **+0.027** | +2.123 | +0.271 |
| `theta` | 29,928 | −2.044 | **+0.053** | +1.976 | +0.532 |
| `alpha` | 29,928 | −2.128 | **−0.096** | +1.586 | −0.961 |
| `beta` | 29,928 | −2.075 | **−0.041** | +2.003 | −0.406 |
| `highbeta` | 29,928 | −2.090 | **−0.052** | +2.772 | −0.515 |

Read as what it is: the **medians of a derived quantity** over every channel and region figure of
every surviving epoch, pooled across 18 participants. They sit close to zero, which is what a ratio
against the participant's own rest should do and is the only thing this table establishes. **No
result is claimed from it**, and three sentences travel with it rather than with this paragraph:
`delta` and `highbeta` are not evidence about the brain on this signal (`RF-13`, `Q-014`); the
numerator averages 5 Welch segments against the denominator's 59, so a logarithm of that ratio is
**biased, not merely noisy** (`RF-17`); and the label is **nominal item difficulty** and never
experienced load (`Q-002`).

## The per-difficulty table, and why no trend is read from it

The run also printed one derived figure per difficulty band — the frontal `theta` feature, median
over the surviving epochs of each band:

| `difficulty_range` | n | median, log10 ratio |
| --- | --- | --- |
| 0.6-1.5 | 177 | **+0.2451** |
| 1.5-2.4 | 178 | +0.1974 |
| 2.4-3.3 | 178 | +0.1013 |
| 3.3-4.2 | 178 | +0.0770 |
| 4.2-5.1 | 178 | +0.0676 |
| 5.1-6.0 | 178 | **−0.0164** |
| 6.0-6.9 | 180 | +0.0097 |

**This is not a result and no sentence is built on it.** It is printed because the run computed it
and hiding a number this layer produced would be the worse thing; what follows is why it licenses
nothing.

- **There is no split, no model, no metric and no interval.** `PRD-003` produces features; a claim
  needs `C-1`'s group-holdout, a baseline (`Q-004`) and a way of expressing uncertainty (`Q-005`),
  and all three are open or absent. A median is not a test.
- **The label is nominal item difficulty**, the range of the arithmetic operands, and *never*
  experienced load (`Q-002`). A monotone-looking column against `difficulty_range` is a column
  against the printed difficulty of the item, which is exactly the quantity `Q-008` exists because
  this project cannot yet measure the other one.
- **The direction is the opposite of the textbook expectation** for frontal theta and load, which is
  a reason to say less rather than more: with no split, no participant-level aggregation and a
  biased estimator on the numerator, the honest reading is that **this number is not yet evidence of
  anything**, in either direction.
- **The bias is not symmetric across bands or participants.** 5 against 59 segments inflates the
  numerator's variance, and a logarithm of a noisy ratio is biased; nothing here corrects for it and
  `RF-17` says it does not.

So: the table is **recorded, labelled and not interpreted**. Whoever first builds a model on these
features reads this paragraph before quoting that column.

## One figure in full, as the layer states it

```text
alpha of channel Fz: -0.253611 log10(power / footing) (-2.53611 dB),
  3.93335e-11 V**2 over a footing of 7.053e-11 V**2, 5 segment(s) against 59
```

Its declaration carries the operator, **both** band powers, the unit twice, the basis per
participant, the asymmetry and the label — which is `CA-14` seen working on a real epoch rather than
on a fixture:

```text
epoch_power_v2:      3.9333535e-11
footing_power_v2:    7.05299753e-11
feature:             -0.253610752
feature_unit:        log10(power / footing)
feature_in_decibels: -2.53611 dB
normalisation_basis: sub-001: the per-participant footing, the 60 s fixation window from
                     'started_tutorial_artihmetic' (Q-012)
```

## What this still does not do

- **It is not a committed script.** `PRD-001`'s and `PRD-002`'s precedent, and `CA-9`'s: the walk
  lives in a logbook entry. There is still **no CLI** in this repository and nothing chains the
  layers; whether this layer gets a command is structural and the owner's.
- **It reads the main checkout's copy from this worktree**, passing the data root as an absolute
  path. Nothing was written, nothing was copied, and no EEG entered Git (`ADR-0003`).
- **It is not a tick.** `CA-9` is already met and the owner met it. An agent's run is measurement.
- **`PRD-003` is still not `done`**: story `#122` holds `RF-12`'s refusal list and `RF-13`'s caveat
  table, and the per-difficulty table above is a good argument for why that story matters — those
  sentences are carried by the feature today and are not yet a table anybody reports from.
