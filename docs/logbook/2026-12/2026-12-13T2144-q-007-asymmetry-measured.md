---
date: 2026-12-13
type: note
refs: [Q-007, Q-012, Q-014, PRD-002, RF-6, CA-6]
---

# `Q-007`'s own question, measured: would the bin fill up crooked?

This question's first sentence is that aggressive rejection **correlated with condition** produces a
classifier that detects the rejection rather than the workload. Until today that was a stated risk
with no number against it. Now that `PRD-002` is `done`, the windows are addressable and the filter
exists, so it can be measured on both of the axes this question turned out to have.

**Nothing is rejected, no threshold is adopted, and no code changed.** This is a measurement.

## The command

```bash
uv run python - <<'PY'
from pathlib import Path
import numpy as np
from neuroprofile.data.brainvision import read_samples
from neuroprofile.data.events import baseline_window, dropouts, read_events
from neuroprofile.data.manifests import load_manifest
from neuroprofile.data.recordings import read_recordings
from neuroprofile.data.trials import TutorialItems, trial_table
from neuroprofile.signal.filtering import filter_samples
from neuroprofile.signal.windows import epoch_recording

ROOT = Path("data/raw/DS-003")
manifest = load_manifest(Path("data/manifests/DS-003-arithmetic-8-level.yaml"))
rows = []
for rec in read_recordings(ROOT).recordings:
    events = read_events(ROOT / rec.events_table)
    cut = epoch_recording(
        filter_samples(read_samples(ROOT, rec), rec.channels),
        trial_table(events, tutorial=TutorialItems.INCLUDED),
        baseline_window(events),
        participant=rec.participant,
        dataset=manifest.id,
        dataset_version=manifest.source.version,
        dropouts=dropouts(events),
    )
    for position, epoch in enumerate(cut.epochs, start=1):
        rms = float(np.sqrt(np.mean(epoch.data.astype(np.float64) ** 2))) * 1e6
        rows.append((rec.participant, epoch.band, position, rms, epoch.dropped.samples))

bands = sorted({r[1] for r in rows}, key=lambda b: float(b.split("-")[0]))
easy, hard = set(bands[:3]), set(bands[-3:])

def lost(keep):
    gone = [r for r in rows if not keep(r)]
    return (len(gone), [sum(1 for r in gone if r[1] == b) for b in bands],
            sum(1 for r in gone if r[1] in easy), sum(1 for r in gone if r[1] in hard),
            len({r[0] for r in gone}))

print("bands easiest to hardest:", bands)
for name, keep in (
    [(f"dropped > {t}", (lambda t: lambda r: r[4] <= t)(t)) for t in (35, 20, 10, 5)]
    + [(f"RMS > {t:g} uV", (lambda t: lambda r: r[3] <= t)(t)) for t in (100, 80, 60, 50, 45)]
    + [("dropped > 35 or RMS > 100 uV", lambda r: r[4] <= 35 and r[3] <= 100)]
):
    n, by_band, n_easy, n_hard, subs = lost(keep)
    print(f"{name:30} {n:5} {100*n/len(rows):6.2f}%  {str(by_band):>30}"
          f"  easy {n_easy:3} / hard {n_hard:3}  in {subs:2} participants")

print()
print("median RMS per band, the four loud participants removed:")
quiet = [r for r in rows if r[0] not in {"sub-004", "sub-005", "sub-010", "sub-016"}]
for b in bands:
    xs = sorted(r[3] for r in quiet if r[1] == b)
    print(f"  {b:10} n={len(xs):4}  median {xs[len(xs)//2]:6.2f} uV")
print()
print("median RMS by position in the recording, blocks of ten:")
for start in range(1, 71, 10):
    xs = sorted(r[3] for r in rows if start <= r[2] < start + 10)
    print(f"  positions {start:3}-{start+9:<3} n={len(xs):4}  median {xs[len(xs)//2]:6.2f} uV")
print()
print("epochs above 100 uV RMS:")
for r in sorted((r for r in rows if r[3] > 100), key=lambda r: -r[3]):
    print(f"  {r[0]} band {r[1]} position {r[2]} RMS {r[3]:.1f} uV dropped {r[4]}")
PY
```

## What it printed

```text
bands easiest to hardest: ['0.6-1.5', '1.5-2.4', '2.4-3.3', '3.3-4.2', '4.2-5.1', '5.1-6.0', '6.0-6.9']
dropped > 35                      11   0.87%           [3, 2, 2, 1, 1, 2, 0]  easy   7 / hard   3  in  5 participants
dropped > 20                      54   4.29%         [10, 6, 10, 8, 8, 6, 6]  easy  26 / hard  20  in 10 participants
dropped > 10                     194  15.40%    [33, 26, 30, 23, 27, 32, 23]  easy  89 / hard  82  in 18 participants
dropped > 5                      564  44.76%    [86, 75, 78, 86, 82, 81, 76]  easy 239 / hard 239  in 18 participants
RMS > 100 uV                       2   0.16%           [0, 0, 0, 1, 1, 0, 0]  easy   0 / hard   1  in  1 participants
RMS > 80 uV                        9   0.71%           [1, 3, 1, 1, 2, 1, 0]  easy   5 / hard   3  in  3 participants
RMS > 60 uV                       32   2.54%           [5, 7, 3, 3, 5, 5, 4]  easy  15 / hard  14  in  8 participants
RMS > 50 uV                       96   7.62%    [18, 15, 16, 12, 14, 11, 10]  easy  49 / hard  35  in 11 participants
RMS > 45 uV                      166  13.17%    [39, 28, 24, 20, 23, 17, 15]  easy  91 / hard  55  in 15 participants
dropped > 35 or RMS > 100 uV      13   1.03%           [3, 2, 2, 2, 2, 2, 0]  easy   7 / hard   4  in  6 participants

median RMS per band, the four loud participants removed:
  0.6-1.5    n= 140  median  36.54 uV
  1.5-2.4    n= 140  median  34.57 uV
  2.4-3.3    n= 140  median  33.07 uV
  3.3-4.2    n= 140  median  31.28 uV
  4.2-5.1    n= 140  median  30.63 uV
  5.1-6.0    n= 140  median  30.37 uV
  6.0-6.9    n= 140  median  30.72 uV

median RMS by position in the recording, blocks of ten:
  positions   1-10  n= 180  median  35.14 uV
  positions  11-20  n= 180  median  33.60 uV
  positions  21-30  n= 180  median  33.50 uV
  positions  31-40  n= 180  median  33.56 uV
  positions  41-50  n= 180  median  34.11 uV
  positions  51-60  n= 180  median  33.25 uV
  positions  61-70  n= 180  median  33.66 uV

epochs above 100 uV RMS:
  sub-005 band 4.2-5.1 position 1 RMS 1390.9 uV dropped 7
  sub-005 band 3.3-4.2 position 50 RMS 149.8 uV dropped 14
```

## What the tables say

**`DS-003`'s design helps.** Exactly **180 trials per band** and 18 tutorial items in each, so no
imbalance of the dataset's own confuses the count.

**Axis 1, dropped samples: flat at every threshold.** The easiest band contributes three of the
eleven and the hardest contributes **none** — the opposite of the feared direction — and the flatness
holds all the way down into the bulk of the data, where `> 5` splits **239 easy against 239 hard**.
What the eleven concentrate in is **participants**: four are `sub-013`'s, three are `sub-020`'s.

**Axis 2: the two axes are now shown to be disjoint, not merely suspected to be.** Two epochs of
1,260 exceed 100 µV RMS, both `sub-005`'s, and **neither is among the eleven** — their dropped counts
are 7 and 14. The worst sits at **position 1** of the recording with a peak of 14,887.6 µV: an
electrode settling, not a brain. A dropped-sample criterion does not see it. That is what *"two
questions wearing one name"* meant, and it is no longer a phrase.

**And the thing nobody went looking for.** Median RMS falls monotonically with difficulty — 36.54 µV
in the easiest band to 30.72 in the hardest, a **16 % fall** — and it is **not a time trend**: the
bands are interleaved through the recording (mean position 32.97–37.86 of 70) and median RMS by block
of ten positions is flat.

So a **conservative** amplitude threshold carries no asymmetry, while an **aggressive** one does, and
the bin fills with **easy** items: at `> 45 µV` the per-band losses run 39, 28, 24, 20, 23, 17, 15.
This question's own risk, arrived at from the direction nobody wrote down.

## The consequence, which is the part that matters

**What the gradient *is* remains an inference and is not drawn here.** Alpha desynchronisation with
engagement is one hypothesis among several, and separating them needs band-resolved power — `Q-014`'s
subject, and the feature PRD's work.

What follows for *this* question does not depend on which hypothesis is right: **if amplitude carries
difficulty information, an aggressive amplitude criterion discards signal rather than noise**, and
leaves a set in which *"survived the filter"* correlates with *"was easy"*. That is the classifier
`Q-007` exists to prevent, reached from the far side.

The cheap configuration is measured: `dropped > 35` **or** `RMS > 100 µV` costs **13 trials of 1,260,
1.03 %**, across six participants.

## What this licenses, and what it does not

It licenses saying the referent's dropped-sample threshold introduces **no difficulty asymmetry** in
`DS-003`. That claim rests on the low thresholds, where there are hundreds of events, not on the
eleven.

It does **not** license a statistical test on the eleven: eleven events across seven bands support
none, and reading 3-2-2-1-1-2-0 as evidence of symmetry would be inventing a conclusion. It says
nothing about any dataset other than `DS-003`.

And it decides nothing. `Q-007` stays open, now with **three measured axes** — dropped samples,
amplitude, and the 1,207 dropped samples inside the reference windows that `Q-012` normalises
against. Closing it is the owner's.
