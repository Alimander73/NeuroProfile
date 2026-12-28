---
date: 2026-12-28
type: decision
refs: [Q-018, Q-013, Q-007, RF-7, DS-003, "#109", "#61"]
---

# `Q-018`'s option B, discharged: under `zero-phase` the transient is **zero**, and its own first point is why

`Q-018` asked how long the startup transient lasts. It was measured today on the real copy, under
the design the question itself wrote. **The answer is that there is none** — not small, not brief,
**zero to 0.1 µV at every sample of every channel of all 18 participants** — and the reason is the
very thing issue `#109`'s *first* point was about.

## How it was measured

The design is `Q-018`'s own: filter each recording as this repository filters it, filter it again
with each channel's mean removed first, and find the first sample from which the two never diverge
again by more than a tolerance. The difference between the two runs **is** the transient the offset
causes, because the two differ in nothing else.

Four tolerances rather than one, so the answer does not rest on a threshold somebody picked:
**100 µV** is `Q-007`'s own rejection threshold, **10 µV** and **1 µV** sit under any EEG feature,
and **0.1 µV** is near the recording's resolution. An answer that holds at all four is not an answer
about the tolerance.

## The program

Run from the repository root. Nothing is written and the EEG stays out of Git (`ADR-0003`):

```
uv run python - <path to data/raw/DS-003> data/manifests/DS-003-arithmetic-8-level.yaml <<'PY'
"""Q-018's option B: how long the startup transient lasts, measured and not argued about.

Two halves. The first is the design written into the question: filter each recording as this
repository filters it, filter it again with each channel's mean removed first, and report the first
sample from which the two agree to within a stated tolerance and never diverge again. The difference
between the two IS the transient the DC offset causes, because the two runs differ in nothing else.

The second half exists because the first returns zero everywhere, and a zero that is not explained
is a zero that was measured wrong. It puts a 1.46 V offset - DS-003's worst - under a 10 uV tone and
filters it twice with this repository's own filter design, once under each Phase, so that what makes
the difference is visible rather than inferred.

Four tolerances are reported rather than one, so that the answer does not rest on a threshold
somebody chose: 100 uV is Q-007's own rejection threshold, 1 uV is well under any EEG feature, and
0.1 uV is near the recording's own resolution. A conclusion that holds at every one of them is not
a conclusion about the tolerance.

Usage:  uv run python - <data/raw/DS-003> <data/manifests/DS-003-arithmetic-8-level.yaml>

Nothing is written. The EEG stays on disk and out of Git (ADR-0003).
"""

import sys
from dataclasses import replace
from pathlib import Path

import mne
import numpy as np
from scipy import signal as scipy_signal

from neuroprofile.data.brainvision import read_samples
from neuroprofile.data.events import baseline_window, dropouts, read_events
from neuroprofile.data.manifests import load_manifest
from neuroprofile.data.recordings import read_recordings
from neuroprofile.data.trials import TutorialItems, trial_table
from neuroprofile.signal.filters import DS003_FILTER, Phase
from neuroprofile.signal.filtering import filter_samples
from neuroprofile.signal.windows import epoch_recording

TOLERANCES_V = (1.0e-4, 1.0e-5, 1.0e-6, 1.0e-7)  # 100, 10, 1, 0.1 uV

root = Path(sys.argv[1])
manifest = load_manifest(Path(sys.argv[2]))
found = read_recordings(root)

rows = []
for participant in found.participants:
    recording = found.of(participant)[0]
    raw = read_samples(root, recording)

    as_is = filter_samples(raw, recording.channels).samples.data
    centred = replace(raw, data=raw.data - raw.data.mean(axis=1, keepdims=True))
    demeaned = filter_samples(centred, recording.channels).samples.data

    difference = np.abs(as_is - demeaned)
    worst_channel_at_each_sample = difference.max(axis=0)

    settles_at = {}
    for tolerance in TOLERANCES_V:
        over = np.flatnonzero(worst_channel_at_each_sample >= tolerance)
        settles_at[tolerance] = int(over[-1]) + 1 if over.size else 0

    events = read_events(root / recording.events_table)
    epochs = epoch_recording(
        filter_samples(raw, recording.channels),
        trial_table(events, tutorial=TutorialItems.INCLUDED),
        baseline_window(events),
        participant=participant,
        dataset=manifest.id,
        dataset_version=manifest.source.version,
        dropouts=dropouts(events),
    )
    first_window = min([e.span.start for e in epochs.epochs] + [epochs.reference.span.start])

    rows.append(
        (
            participant,
            float(difference[:, 0].max()) * 1e6,
            float(difference.max()) * 1e6,
            settles_at,
            first_window,
            raw.sampling_frequency_hz,
            int(raw.n_samples),
        )
    )

fs = rows[0][5]
print("OBSERVED DATA - DS-003, the real downloaded copy, read by this branch's code")
print(f"participants {len(rows)}, 19 EEG channels each, {fs:g} Hz\n")
print("The difference between filtering as this repository does and filtering the same recording")
print("with each channel's mean removed first. That difference is the transient and nothing else.\n")
print(f"  {'participant':<12} {'at sample 0':>13} {'largest':>12} "
      f"{'settles <100uV':>15} {'<10uV':>9} {'<1uV':>9} {'<0.1uV':>9} {'1st window':>11}")
print(f"  {'':<12} {'uV':>13} {'uV':>12} {'samples':>15} {'samples':>9} {'samples':>9} "
      f"{'samples':>9} {'samples':>11}")
for p, first_uv, largest_uv, settles, first_window, _, _ in sorted(rows):
    print(
        f"  {p:<12} {first_uv:>13,.1f} {largest_uv:>12,.1f} "
        f"{settles[1.0e-4]:>15,} {settles[1.0e-5]:>9,} {settles[1.0e-6]:>9,} "
        f"{settles[1.0e-7]:>9,} {first_window:>11,}"
    )

print()
for tolerance in TOLERANCES_V:
    worst = max(r[3][tolerance] for r in rows)
    who = [r[0] for r in rows if r[3][tolerance] == worst]
    print(
        f"settles below {tolerance * 1e6:>5.1f} uV by sample {worst:>7,} "
        f"= {worst / fs:>7.3f} s  (worst: {', '.join(who)})"
    )

print()
print("Does the transient reach any window this project epochs?")
for tolerance in TOLERANCES_V:
    reaching = [
        (r[0], r[3][tolerance], r[4]) for r in rows if r[3][tolerance] >= r[4]
    ]
    verdict = "NO" if not reaching else f"YES, in {len(reaching)}: {reaching}"
    print(f"  at {tolerance * 1e6:>5.1f} uV: {verdict}")

print()
margins = [r[4] - r[3][1.0e-7] for r in rows]
print(f"smallest margin between the 0.1 uV settling point and the first window:")
print(f"  {min(margins):,} samples = {min(margins) / fs:.1f} s "
      f"({[r[0] for r in rows if r[4] - r[3][1.0e-7] == min(margins)][0]})")
print(f"largest |difference| anywhere in any recording: {max(r[2] for r in rows):,.1f} uV")
print(f"largest |difference| at the very first sample:  {max(r[1] for r in rows):,.1f} uV")

print()
print("WHY, under each Phase - a synthetic 10 uV tone at 10 Hz, with and without a 1.46 V offset,")
print("through this repository's own filter design. Nothing below reads DS-003.")
design = mne.filter.construct_iir_filter(
    {"order": DS003_FILTER.order, "ftype": "butter", "output": "sos"},
    f_pass=[DS003_FILTER.high_pass_hz, DS003_FILTER.low_pass_hz],
    f_stop=None,
    sfreq=fs,
    btype="bandpass",
    verbose="error",
)["sos"]
n = int(10 * fs)
tone = 1.0e-5 * np.sin(2 * np.pi * 10.0 * np.arange(n) / fs)
print(f"  second-order sections {design.shape[0]}, so effective order "
      f"{DS003_FILTER.effective_order} under {Phase.ZERO_PHASE.value}")
for phase, function in (
    (Phase.ZERO_PHASE, scipy_signal.sosfiltfilt),
    (Phase.SINGLE_PASS, scipy_signal.sosfilt),
):
    difference = np.abs(function(design, tone) - function(design, tone + 1.46)) * 1e6
    over = np.flatnonzero(difference >= 0.1)
    settles = int(over[-1]) + 1 if over.size else 0
    print(
        f"  {phase.value:<12} ({function.__name__:<12}): "
        f"first sample {difference[0]:>13,.3f} uV, largest {difference.max():>13,.3f} uV, "
        f"settles below 0.1 uV at sample {settles:>4,} = {settles / fs:.3f} s"
    )
PY
```

## What it printed, unedited

```text
OBSERVED DATA - DS-003, the real downloaded copy, read by this branch's code
participants 18, 19 EEG channels each, 250 Hz

The difference between filtering as this repository does and filtering the same recording
with each channel's mean removed first. That difference is the transient and nothing else.

  participant    at sample 0      largest  settles <100uV     <10uV      <1uV    <0.1uV  1st window
                          uV           uV         samples   samples   samples   samples     samples
  sub-001                0.0          0.0               0         0         0         0       3,073
  sub-003                0.0          0.0               0         0         0         0       3,714
  sub-004                0.0          0.0               0         0         0         0      17,698
  sub-005                0.0          0.0               0         0         0         0      22,463
  sub-006                0.0          0.0               0         0         0         0      21,086
  sub-007                0.0          0.0               0         0         0         0       5,132
  sub-008                0.0          0.0               0         0         0         0       5,044
  sub-009                0.0          0.0               0         0         0         0      23,446
  sub-010                0.0          0.0               0         0         0         0      30,757
  sub-011                0.0          0.0               0         0         0         0      14,901
  sub-012                0.0          0.0               0         0         0         0       3,461
  sub-013                0.0          0.0               0         0         0         0       8,294
  sub-014                0.0          0.0               0         0         0         0       4,804
  sub-015                0.0          0.0               0         0         0         0      14,869
  sub-016                0.0          0.0               0         0         0         0      16,506
  sub-018                0.0          0.0               0         0         0         0      15,876
  sub-019                0.0          0.0               0         0         0         0      18,554
  sub-020                0.0          0.0               0         0         0         0       7,298

settles below 100.0 uV by sample       0 =   0.000 s  (worst: sub-001, sub-003, sub-004, sub-005, sub-006, sub-007, sub-008, sub-009, sub-010, sub-011, sub-012, sub-013, sub-014, sub-015, sub-016, sub-018, sub-019, sub-020)
settles below  10.0 uV by sample       0 =   0.000 s  (worst: sub-001, sub-003, sub-004, sub-005, sub-006, sub-007, sub-008, sub-009, sub-010, sub-011, sub-012, sub-013, sub-014, sub-015, sub-016, sub-018, sub-019, sub-020)
settles below   1.0 uV by sample       0 =   0.000 s  (worst: sub-001, sub-003, sub-004, sub-005, sub-006, sub-007, sub-008, sub-009, sub-010, sub-011, sub-012, sub-013, sub-014, sub-015, sub-016, sub-018, sub-019, sub-020)
settles below   0.1 uV by sample       0 =   0.000 s  (worst: sub-001, sub-003, sub-004, sub-005, sub-006, sub-007, sub-008, sub-009, sub-010, sub-011, sub-012, sub-013, sub-014, sub-015, sub-016, sub-018, sub-019, sub-020)

Does the transient reach any window this project epochs?
  at 100.0 uV: NO
  at  10.0 uV: NO
  at   1.0 uV: NO
  at   0.1 uV: NO

smallest margin between the 0.1 uV settling point and the first window:
  3,073 samples = 12.3 s (sub-001)
largest |difference| anywhere in any recording: 0.0 uV
largest |difference| at the very first sample:  0.0 uV

WHY, under each Phase - a synthetic 10 uV tone at 10 Hz, with and without a 1.46 V offset,
through this repository's own filter design. Nothing below reads DS-003.
  second-order sections 3, so effective order 6 under zero-phase
  zero-phase   (sosfiltfilt ): first sample         0.000 uV, largest         0.000 uV, settles below 0.1 uV at sample    0 = 0.000 s
  single pass  (sosfilt     ): first sample    74,676.227 uV, largest 1,276,379.483 uV, settles below 0.1 uV at sample  678 = 2.712 s
```

## The answer, and the reason, which is the interesting part

**On the real copy**: the two filterings are identical. Not close — identical to within 0.1 µV at
every one of the ~19 × 300,000 comparisons per recording, with the largest difference anywhere
reading **0.0 µV**. A result that clean is normally a sign that something was compared with itself,
so it was not reported until the reason was found and checked.

**The reason**: `scipy.signal.sosfiltfilt` initialises the filter's state with `sosfilt_zi` **scaled
by the signal's first value**, so a zero-phase pass starts already in steady state. A constant
component therefore produces no transient at all — it is simply not in the 2-40 Hz passband, from
the first sample onwards. `mne.filter.filter_data` reaches `sosfiltfilt` for `phase="zero"` and pads
with `reflect_limited` before it, which cannot manufacture a step either.

**Shown rather than inferred.** A 10 µV tone at 10 Hz, with and without DS-003's worst offset of
1.46 V, through this repository's own filter design:

| Phase | First sample | Largest | Settles below 0.1 µV |
| --- | --- | --- | --- |
| **`zero-phase`** (`sosfiltfilt`) | **0.000 µV** | **0.000 µV** | sample **0** — never present |
| `single pass` (`sosfilt`) | 74,676.227 µV | **1,276,379.483 µV** | sample **678** = **2.712 s** |

**So issue `#109` was right about the transient and wrong about this pipeline**, and the two halves
of its own report are why. Under `Phase.SINGLE_PASS` the transient is real and large — 1.28 V at its
worst, 2.7 s to die below 0.1 µV, which is exactly the "multi-second startup transient" it described.
Under `Phase.ZERO_PHASE` it does not exist. **The phase that doubles the effective order, which was
its first point, is the same phase that removes the transient, which was its second.** It reported
both and connected neither.

## What this settles and what it does not

**Settled, and it is the owner's to record**: `Q-018`'s option **B** is discharged — the number
exists. Option **A**, *declare the margin sufficient and close this*, is now defensible with a
measurement behind it rather than with an absence of one, and it needs no change to a single line of
code. The 12.3 s margin measured on 2026-12-28 turns out not to be the thing protecting anything: it
would be just as safe at 0 s, because there is nothing to be protected from.

**Not settled, and deliberately left open:**

- **The closure itself.** Whether `Q-018` closes on option A is the owner's, like every scientific
  question in this file. This entry reports and recommends; it does not close.
- **`Phase.SINGLE_PASS` is still representable.** `FilterParameters` accepts it, `PASSES` maps it,
  and under it the transient is 2.7 s of up to 1.28 V. Nothing today selects it — `DS003_FILTER`
  is `zero-phase` and `RF-7`'s *declared equals applied* makes that travel with every figure — but a
  future declaration could, and this measurement is the reason to look here first if one ever does.
- **The referent's `stage2_preprocess.py`**, named in `Q-018` as unverified and still unread. It
  mattered because option C would have diverged from it; with option A on the table, nothing here
  needs to change, so the comparability question it raised does not arise. It is not answered, only
  no longer in the way.

## What was not changed

No requirement, criterion or figure of any PRD. No line of `signal/`. `PRD-003` stays `done`. The
only thing this pull request adds is a measurement, its program, and the question's own record of it.
