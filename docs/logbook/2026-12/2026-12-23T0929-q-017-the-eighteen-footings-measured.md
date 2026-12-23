---
date: 2026-12-23
type: note
refs: [Q-017, Q-007, Q-012, Q-015, PRD-002, PRD-003, RF-6, RF-7, RF-10, '#108']
---

# `Q-017`'s option E: the eighteen footings, measured

`Q-017` asks whether `Q-007`'s rejection rule — above 35 dropped samples or above 100 µV RMS —
reaches the 60 s fixation reference window, the thing every per-participant feature is divided by.
It lists five options and **recommends none**, in its own words because *"the central number does
not exist: the RMS of the 18 reference windows has never been computed"*.

This entry is option **E**, and nothing else. **Nothing is decided, no threshold is proposed, no
option is recommended, and no code changed.** `Q-017` stays open and stays unanswered.

## The command

Run from the repository root. `data/raw/` lives only in the main checkout and never in a worktree,
so `DS003_ROOT` is there to point at it from one; from the main checkout the variable is
unnecessary and the default applies. Nothing is written: the dataset is opened read-only and no EEG
byte enters Git (`ADR-0003`).

```bash
DS003_ROOT=/Users/vincenzomusumeci/Developer/Claude/NeuroProfile/data/raw/DS-003 \
uv run python - <<'PY'
import os
from pathlib import Path

import numpy as np

from neuroprofile.data.brainvision import read_samples
from neuroprofile.data.events import baseline_window, dropouts, read_events
from neuroprofile.data.manifests import load_manifest
from neuroprofile.data.recordings import read_recordings
from neuroprofile.data.trials import TutorialItems, trial_table
from neuroprofile.signal.filtering import filter_samples
from neuroprofile.signal.windows import epoch_recording

# The real copy is not in a worktree: data/raw/ lives only in the main checkout. From there this
# is the default and the variable is unnecessary.
ROOT = Path(os.environ.get("DS003_ROOT", "data/raw/DS-003"))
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
    ref = cut.reference
    rms = float(np.sqrt(np.mean(ref.data.astype(np.float64) ** 2))) * 1e6
    rows.append(
        (
            rec.participant,
            ref.n_samples,
            0 if ref.truncation is None else ref.truncation.samples,
            ref.dropped.samples,
            ref.dropped.annotations,
            ref.dropped.straddling,
            100 * ref.dropped.fraction,
            rms,
            int(ref.data.shape[0]),
        )
    )

print(f"channels per reference window: {sorted({r[8] for r in rows})}")
print(f"reference windows measured:    {len(rows)}")
print()
print("participant  samples  trunc  dropped  annot  strad  dropped%     RMS uV")
for r in rows:
    print(
        f"{r[0]:<11}  {r[1]:7}  {r[2]:5}  {r[3]:7}  {r[4]:5}  {r[5]:5}  "
        f"{r[6]:7.3f}%  {r[7]:9.2f}"
    )

dropped = [r[3] for r in rows]
rms = sorted(r[7] for r in rows)
print()
print(f"dropped samples, total over the 18: {sum(dropped)}")
print(f"dropped samples, min / median / max: {min(dropped)} / "
      f"{sorted(dropped)[len(dropped) // 2]} / {max(dropped)}")
print(f"RMS uV, min / median / max:         {rms[0]:.2f} / "
      f"{rms[len(rms) // 2]:.2f} / {rms[-1]:.2f}")
print()
print("arithmetic, not a proposal - how many of the 18 each line would catch:")
print(f"  RMS > 100 uV (Q-007's epoch threshold, option B): "
      f"{sum(1 for r in rows if r[7] > 100)}")
print(f"  dropped > 35 (Q-007's epoch threshold, option B): "
      f"{sum(1 for r in rows if r[3] > 35)}")
print(f"  dropped > 350 (2.3% scaled to 15,000, option D):  "
      f"{sum(1 for r in rows if r[3] > 350)}")
PY
```

Two things about that script are the point of it, and not incidental.

**The dropped count is not recomputed here.** It is `Reference.dropped.samples`, which is `RF-6`'s
own `_dropped_in` applied to the window `PRD-002` actually emits — the intersection of the dataset's
annotations with the window, in samples, under the same half-open rule as every epoch. No second
implementation was written, so there is no second rule to drift.

**The RMS is the same expression `Q-007` was closed on**, character for character:
`float(np.sqrt(np.mean(data.astype(np.float64) ** 2))) * 1e6`, over signal **after** `RF-7`'s filter
and over the 19 EEG channels only — `filter_samples` narrows to them, which the first line of the
output confirms rather than assumes. So these figures sit on the same axis as the per-epoch RMS
distribution of 2026-12-13 and can be read beside it.

## What it printed

```text
channels per reference window: [19]
reference windows measured:    18

participant  samples  trunc  dropped  annot  strad  dropped%     RMS uV
sub-001        15000      0       24     14      0    0.160%      19.25
sub-003        14999      1       82     53      0    0.547%      28.85
sub-004        15000      0      158     65      0    1.053%      48.93
sub-005        15000      0       96     52      0    0.640%      50.57
sub-006        15000      0       55     33      0    0.367%      29.62
sub-007        15000      0       49     39      0    0.327%      30.75
sub-008        15000      0       40     27      0    0.267%      28.84
sub-009        15000      0       26     17      0    0.173%      38.61
sub-010        15000      0       58     26      0    0.387%      39.93
sub-011        15000      0       64     35      0    0.427%      22.33
sub-012        15000      0       64     32      0    0.427%      32.05
sub-013        15000      0      132     63      0    0.880%      40.45
sub-014        15000      0       32     18      0    0.213%      43.40
sub-015        15000      0       55     30      0    0.367%      39.50
sub-016        15000      0       55     30      0    0.367%      38.68
sub-018        15000      0       25     15      0    0.167%      27.08
sub-019        15000      0       94     36      0    0.627%      40.27
sub-020        15000      0       98     46      0    0.653%      31.27

dropped samples, total over the 18: 1207
dropped samples, min / median / max: 24 / 58 / 158
RMS uV, min / median / max:         19.25 / 38.61 / 50.57

arithmetic, not a proposal - how many of the 18 each line would catch:
  RMS > 100 uV (Q-007's epoch threshold, option B): 0
  dropped > 35 (Q-007's epoch threshold, option B): 14
  dropped > 350 (2.3% scaled to 15,000, option D):  0
```

## Observation

These are the numbers. Nothing in this section is an inference.

**The total is 1,207.** The figure on record since 2026-12-13 was an aggregate that had never been
broken down; the breakdown sums to exactly the aggregate. That is a check on the method, not a new
measurement: it says this run reaches the same windows, through the same `RF-6`, as the run that
produced the figure it reproduces.

**`sub-003`'s window is 14,999 samples, not 15,000.** One sample, truncated by `RF-10` because
`Q-015` decided a reference and a labelled window share no sample. It is in the table as the
14,999 it is, and its `dropped%` is computed against 14,999. It is the only truncated window of the
18, which is what `PRD-002` already said.

**Dropped samples per footing: 24 to 158**, median 58, which as a share of the window runs
**0.160 % to 1.053 %**, median 0.387 %. Not one annotation straddles an edge — the `strad` column is
zero for all eighteen — so no boundary rounding is at stake anywhere in this table.

**RMS per footing: 19.25 µV to 50.57 µV**, median 38.61 µV. The spread is a factor of 2.6 between
the quietest footing and the loudest.

**No footing exceeds 100 µV.** The loudest, `sub-005` at 50.57 µV, sits at **half** the epoch
threshold.

## Arithmetic

The three counts in the output are arithmetic over the table above. **They are not proposals, and
the fact that one of them is empty is not an argument for the option it belongs to.**

| Line | Catches, of 18 |
| --- | --- |
| RMS > 100 µV — `Q-007`'s amplitude threshold applied unchanged (`Q-017` option B) | **0** |
| dropped > 35 — `Q-007`'s dropped threshold applied unchanged (option B) | **14** |
| dropped > 350 — 35 of 1,500 is 2.3 %, scaled to 15,000 (option D) | **0** |

The second line is worth stating plainly because it is pure counting and easy to misread: 35 is an
**absolute** sample count written for a 1,500-sample window, and a reference window is ten times
longer. Fourteen of eighteen footings clear 35 dropped samples while **every one of them** sits
below 1.1 % of its own length. The 14 measures the mismatch of units, not the quality of the
footings. Which of the two readings `Q-007`'s threshold was meant to have is exactly what `Q-017`
asks, and this entry does not answer it.

## Inference

Marked as inference, and separate from both sections above, as the repository requires.

**The footings' amplitudes look like the quiet part of the epoch distribution, not like its tail.**
The per-band median epoch RMS recorded on 2026-12-13 ran 30.37–36.54 µV with the four loud
participants removed; the eighteen footings run 19.25–50.57 µV with nobody removed. That reads as
consistent with a 60 s window of ordinary signal. It is an inference because the two sets of numbers
are different windows of different lengths in different parts of the recording, and the comparison
has not been tested — only looked at.

**`sub-005` is the interesting one and it is interesting in the quiet direction.** It is the
participant that owns **both** epochs above 100 µV RMS, including the 1,390.9 µV at position 1 that
2026-12-13 read as an electrode settling. Its footing is the loudest of the eighteen at 50.57 µV —
and still under half the threshold. The reading that the settling was local to the start of the
recording and not a property of the participant's whole session is **consistent** with that, and is
not established by it: one number cannot separate "the artefact was brief" from "the footing happens
to miss it".

**`sub-004` has the most dropped samples and the second-loudest footing** — 158 and 48.93 µV. The
two quantities are not independent in principle and were not tested for association here; eighteen
points would not support the test.

## What this does not license

It does **not** answer `Q-017`, and it does not narrow it to one option. Four of the five options
remain exactly as open as they were this morning; what has changed is that three of them now have a
price, where before they had none.

It does **not** say the footings are fine. "No footing exceeds a threshold nobody has decided
applies to it" is not a quality judgement, and reading the zero in the RMS row as reassurance would
be inventing a conclusion out of an arithmetic result. A threshold chosen for 1,500 samples of a
task window has no established meaning over 15,000 samples of fixation; whether it has one is the
question, not the finding.

It does **not** make option A safe or option D cheap. Option D costing nothing on `DS-003` says
something about `DS-003` and nothing about the next dataset — the lesson of 2026-12-10, which this
file keeps re-learning. And option A's gap — the divisor nobody judges — is **unchanged** by this
measurement: eighteen windows that happen to pass a rule that does not apply to them are still
eighteen windows no layer judges.

It says nothing about any dataset other than `DS-003`, nothing about COG-BCI's original
(`DS-004`), and nothing about a participant-level rejection, which this project has never adopted
and which `Q-007` declined for a reason this entry does not touch.

Finally, **RMS is one number for a whole window and one number for all 19 channels.** It cannot see
a single bad channel diluted by eighteen good ones, and it cannot see a short artefact inside a long
window — which is precisely how a 1,390.9 µV epoch can live inside a recording whose footing reads
50.57 µV. Nothing here is evidence that the footings contain no artefact; it is evidence about their
mean square, which is a different claim.

## Where these figures go, and what is pending

`Q-017` lives on pull request **#108**, which is **still open** at the time of writing. Nothing in
this entry touches `docs/science/open-questions.md`: that file on `main` does not yet contain
`Q-017`, and writing a second copy of the question in order to attach evidence to it is the kind of
divergence that makes a merge decide a scientific record. **The question's evidence section
therefore waits for #108 to merge**, after which these figures — the per-participant table and the
three counts — belong under it, with its options and its status untouched.

Pending, and the owner's: the decision among `Q-017`'s A–E, now with the measurement E asked for in
hand. This entry supplies the number and stops there.
