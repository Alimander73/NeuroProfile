---
date: 2026-12-28
type: decision
refs: [Q-018, Q-007, Q-013, Q-014, RF-15, DS-003, "#109", "#61"]
---

# The DC offset is 1.46 V, the earliest window starts at 12.3 s, and that is why `Q-018` exists

Issue [`#109`](https://github.com/Alimander73/NeuroProfile/issues/109) arrived as a signal-processing
report wrapped around a request to list this repository on a third-party site. It was closed
`not planned` by the owner on 2026-12-28. **One observation in it was worth keeping**, and this entry
is the measurement that turns it into [`Q-018`](../../science/open-questions.md) rather than an
opinion either way.

Nothing was done with the rest of it: no page was visited, no card was filled in, no detail about
this project was sent anywhere.

## Its first point was already discharged, and more strongly than it asked

It observed that under `Phase.ZERO_PHASE` the effective order doubles, and suggested recording that
in `FilteredSamples`. `filters.py` has carried `PASSES`, `passes` and `effective_order` since story
`#61`, every reported figure states them, and the walk of 2026-12-28 printed one in full:

```text
filter: IIR Butterworth order 3, 2-40 Hz, zero-phase (2 passes, effective order 6), on EEG channels
```

Story `#61` went further than the issue asked: it **measured** the response rather than computing it,
which corrected two figures `Q-013` had recorded from the arithmetic of a lone third-order stage —
at 50 Hz **14.25 %** of the power survives one pass and **2.03 %** the zero-phase application, not
20.8 % and 4.3 %.

## Its second point had never been looked at here

That a large DC offset fed straight into an SOS Butterworth IIR filter, without the channel mean
removed first, can leave a startup transient at the beginning of the recording. `filtering.py` does
pass the raw volts. So the two numbers that decide whether that can touch anything were measured.

## The program, run against the real copy

Run from the repository root, with the path to the downloaded copy as an argument. Nothing is
written and the EEG stays out of Git (`ADR-0003`):

```
uv run python - <path to data/raw/DS-003> data/manifests/DS-003-arithmetic-8-level.yaml <<'PY'
"""Issue #109's second point, measured on DS-003 instead of argued about.

The claim: passing raw volts with a large DC offset into an SOS Butterworth IIR filter, without
subtracting the per-channel mean first, can leave a multi-second startup transient at the beginning
of the recording.

Two numbers settle whether that can touch any figure this repository reports:
  1. how large the DC offset actually is, per channel, on the EEG channels this filter touches;
  2. how far into the recording the earliest window starts - epoch or reference - because a
     transient at the beginning cannot reach a window that begins after it.

Usage:  uv run python - <data/raw/DS-003> <data/manifests/DS-003-arithmetic-8-level.yaml>

Nothing is written. The EEG stays on disk and out of Git (ADR-0003).
"""

import sys
from pathlib import Path

import numpy as np

from neuroprofile.data.brainvision import read_samples
from neuroprofile.data.events import baseline_window, dropouts, read_events
from neuroprofile.data.manifests import load_manifest
from neuroprofile.data.recordings import read_recordings
from neuroprofile.data.trials import TutorialItems, trial_table
from neuroprofile.signal.filters import DS003_FILTER
from neuroprofile.signal.filtering import filter_samples
from neuroprofile.signal.windows import epoch_recording

root = Path(sys.argv[1])
manifest = load_manifest(Path(sys.argv[2]))
found = read_recordings(root)

rows = []
n_eeg = 0
for participant in found.participants:
    recording = found.of(participant)[0]
    raw = read_samples(root, recording)
    eeg = [
        i
        for i, c in enumerate(recording.channels)
        if c.type == DS003_FILTER.channel_type
    ]
    data = np.asarray(raw.data[eeg], dtype=np.float64)
    offsets_uv = np.abs(data.mean(axis=1)) * 1e6
    n_eeg = len(eeg)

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
    first = min(
        [e.span.start for e in epochs.epochs] + [epochs.reference.span.start]
    )
    rows.append(
        (
            participant,
            float(offsets_uv.max()),
            float(np.median(offsets_uv)),
            int(first),
            first / raw.sampling_frequency_hz,
            int(raw.n_samples),
        )
    )

print("OBSERVED DATA - DS-003, the real downloaded copy, read by this branch's code")
print(f"participants {len(rows)}, EEG channels per recording {n_eeg}\n")
print("  per recording: |DC offset| on the 19 EEG channels, and where the earliest window starts")
print(f"  {'participant':<12} {'max uV':>10} {'median uV':>10} {'first sample':>13} {'= s':>8}")
for p, mx, md, first, secs, _ in sorted(rows):
    print(f"  {p:<12} {mx:>10.1f} {md:>10.1f} {first:>13,} {secs:>8.1f}")

offsets = [r[1] for r in rows]
firsts = [r[3] for r in rows]
secs = [r[4] for r in rows]
print(f"\nlargest |DC offset| on any EEG channel of any participant: {max(offsets):.1f} uV")
print(f"smallest of those per-participant maxima:                  {min(offsets):.1f} uV")
print(f"earliest window of all 18, in samples:                     {min(firsts):,}")
print(f"earliest window of all 18, in seconds from the first sample:{min(secs):.1f} s")
print(f"latest first window:                                       {max(secs):.1f} s")
print(f"\nmne.filter.filter_data pads before filtering; the padding sosfiltfilt uses by default is")
print(f"3 * (2 * n_sections + 1) samples. For order 3 that is n_sections 2, so 30 samples = 0.12 s.")
PY
```

## What it printed, unedited

```text
OBSERVED DATA - DS-003, the real downloaded copy, read by this branch's code
participants 18, EEG channels per recording 19

  per recording: |DC offset| on the 19 EEG channels, and where the earliest window starts
  participant      max uV  median uV  first sample      = s
  sub-001       1461507.6   496919.3         3,073     12.3
  sub-003       1182692.6   534486.6         3,714     14.9
  sub-004       1364615.1   714163.4        17,698     70.8
  sub-005        133561.4    92678.1        22,463     89.9
  sub-006       1223093.7   803650.7        21,086     84.3
  sub-007       1417458.9   793491.2         5,132     20.5
  sub-008        307662.6   209225.3         5,044     20.2
  sub-009       1303309.2   775781.3        23,446     93.8
  sub-010       1110366.2   631715.0        30,757    123.0
  sub-011        296627.5   208352.6        14,901     59.6
  sub-012       1305909.3   773632.2         3,461     13.8
  sub-013       1276247.9   476484.4         8,294     33.2
  sub-014        304590.9   160189.8         4,804     19.2
  sub-015       1166670.1   364676.9        14,869     59.5
  sub-016        239910.8   157362.0        16,506     66.0
  sub-018       1010500.6   233432.4        15,876     63.5
  sub-019       1223354.0   426075.9        18,554     74.2
  sub-020        299563.9   197556.8         7,298     29.2

largest |DC offset| on any EEG channel of any participant: 1461507.6 uV
smallest of those per-participant maxima:                  133561.4 uV
earliest window of all 18, in samples:                     3,073
earliest window of all 18, in seconds from the first sample:12.3 s
latest first window:                                       123.0 s

mne.filter.filter_data pads before filtering; the padding sosfiltfilt uses by default is
3 * (2 * n_sections + 1) samples. For order 3 that is n_sections 2, so 30 samples = 0.12 s.

```

**The last two lines of that output are not a measurement, and are marked here as what they are.**
They state `sosfiltfilt`'s default padding from `scipy`'s documentation — `3 * (2 * n_sections + 1)`
samples, 30 samples or 0.12 s for this filter's two second-order sections. **Nothing here measured
it**, and whether `mne.filter.filter_data` passes that default through or pads differently was not
checked. It is an inference about a library, printed beside figures that were measured, and it is
the one line of this program that a reader must not take as one. `Q-018`'s recommended option does
not rest on it.

## What those numbers say, and what they do not

**They confirm the premise.** The offsets are real and they are large: up to **1.46 V** on a single
EEG channel, with a per-participant median between **92,678** and **803,651 µV**. The issue was right
about that, and nothing in this repository had checked it.

**They do not confirm the conclusion.** The earliest window of all 18 — epoch or reference — starts
at sample **3,073**, which is **12.3 s** in, and the latest at **123.0 s**. The issue describes a
"multi-second" transient. 12.3 s is the same order of magnitude, so the margin settles nothing in
either direction. **The one number that would settle it is how long the transient lasts, and that
has not been measured.**

**One observation that reduces the urgency, marked as what it is.** The six participants with a
rejected epoch are `sub-005`, `sub-008`, `sub-011`, `sub-012`, `sub-013` and `sub-020`.
**`sub-001` has the shortest margin (12.3 s) and the largest offset (1.46 V), and not one of its 70
epochs is rejected.** That is an *observation*, not a demonstration: a transient can bias a band
power without taking a 1,500-sample window's RMS over 100 µV, and `Q-007`'s own closure says in terms
that zero over a threshold is not a quality certificate.

## Three things already stand in the way, and none of them is a measurement of the transient

1. **The filter is a 2-40 Hz band-pass**, so in steady state the DC component is not in the passband.
   Only the settling is at issue.
2. **`RF-15`'s `detrend="constant"`** — Welch removes the mean of **each 500-sample segment** before
   its FFT, read first-hand from the referent on 2026-12-23. Whatever slow residue survives inside a
   window is removed per segment before any band power exists.
3. **`Q-007`'s 100 µV RMS**, which rejects nothing on `sub-001`.

The first two bound **which** component survives, not **how long**. The third is one number for a
whole window and all 19 channels at once.

## The thing nobody here has read, which decides more than it looks

Whether the referent's `stage2_preprocess.py` subtracts the channel mean before filtering is
**unknown in this repository**: only `stage4` was read first-hand. If it does not, then subtracting
it here would make this pipeline diverge from the published one, and `C-1`'s comparison against the
**0.269** group-holdout figure would become a comparison of pipelines. That is `Q-014`'s option **B**
argument reused — breaking comparability *less visibly* than changing the filter would — and it is
why "just subtract the mean" is not the small fix it looks like.

## What was decided here, and what was not

Decided: **this becomes `Q-018` and not a defect, a fix, or a dismissal.** An observation whose
premise checks out and whose consequence has never been measured is exactly what this file's own
rule is for — *a question with no answerable test is an opinion*, and this one has a test, written
out as the recommended option.

Not decided: anything about what to do. Four options are on the question, the agent recommends
**B** — measure the transient's length and change nothing until the number exists — and the choice
is the owner's, as is anything touching the preprocessing pipeline.

Not changed: **no requirement, criterion or figure of any PRD**, no line of `signal/`, and not
`PRD-003`'s `done`, whose closure rests on `CA-9` and `CA-10` and has nothing to do with this.
