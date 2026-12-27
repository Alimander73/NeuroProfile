---
date: 2026-12-27
type: milestone
refs: [PRD-003, CA-9, CA-13, RF-16, RF-3, RF-8, DS-003, "#119", "#120"]
---

# The `CA-9` walk: the layer runs end to end on the real copy, and the first run refused all 1,260 epochs

`PRD-003`'s `CA-9` is the owner's and says *the owner ran this layer against the real downloaded
copy* and read five figures. Nothing in this repository could produce them: there is **no CLI** —
`pyproject.toml` declares no command — and no piece chains the readers, the filter, the epocher, the
rejection and the band power from one end to the other. So the owner asked for the walk, which is
`PRD-002`'s own precedent: *the walk early, the tick at the end*
(`2026-12-13T2104-ca-8-ticked-prd-002-done.md`).

**This entry is the walk, and it is measurement and not the tick.** `CA-9` is unticked and stays
the owner's; a fixture cannot be the witness to its own fidelity and neither can an agent.

## What the first run found, before any number

**It refused every one of the 1,260 epochs.**

```text
neuroprofile.signal.bands.MontageError: the montage of trial 1 of sub-001, band 1.5-2.4:
  - FP2, FP1 belong to no region of RF-16's map, which is the referent's ROI_CHANNELS and was
    written for DS-003's 19-channel montage; a dataset it was not written for does not pass
    through it in silence (CA-13)
  - the map declares Fp1, Fp2 and this montage does not record them, so a region would be the
    mean of fewer channels than its name says
```

`DS-003`'s `channels.tsv` spells two electrodes **`FP1` and `FP2`**, with an upper-case `P`;
`ROI_CHANNELS` spells them `Fp1` and `Fp2`. `RF-16` says the map is read through the referent's own
`_normalize_ch_name`, and the first-hand reading of that function records it as the four legacy
renames **plus case fixes** (`2026-12-23T1012-stage4-read-first-hand.md`, the referent's lines
262-276). **Story `#119` implemented the renames and not the case fixes.**

**Nothing could have seen it.** `tests/test_bands.py` built its 19 channel names from `DS-003`'s own
**card**, which lists them as *Fp1, Fp2, …* — so the fixture and the module agreed with each other
and both disagreed with the data. The suite was green at 1,029 tests with the defect in place. This
is the failure `CA-9` exists for, named in its own words: *it separates a layer that works from one
that passes its own fixtures*.

```bash
cut -f1 data/raw/DS-003/sub-001/eeg/sub-001_task-arithmetic_channels.tsv
```

```text
name Pz Fz Cz T6 T5 T4 T3 F8 F7 O2 O1 P4 P3 C4 C3 F4 F3 FP2 FP1 D1 D2 D3 D4 D5
```

24 rows — 19 typed `EEG` plus `D1` (ECG) and `D2`-`D5` (MISC) — **identical in all 18 participants**,
checked over every `*_channels.tsv` under the copy.

## The fix, and what it claims

`RegionMap.normalised` now matches the alias table and the map **without regard to case** and
returns the referent's own spelling. `DS-003`'s card keeps its own line, which is what the
dataset's documentation says, and gains a dated note with what the bytes say beside it.
`tests/test_bands.py`'s `DS003_CHANNELS` is now **the recorded names in the recorded order**, with
the card's list kept beside it so the discrepancy is asserted rather than remembered.

**Seen to fail**: with story `#119`'s one-line lookup restored and the fixture reading the real
names, **27 of `tests/test_bands.py`'s 39 tests fail** — `27 failed, 12 passed` — among them
`test_the_map_reaches_the_names_the_dataset_actually_records`,
`test_ds003_is_covered_nineteen_of_nineteen` and
`test_every_figure_of_the_real_montage_names_the_referents_spelling`.

**A `#119` fix rides on `#120`'s pull request, and the owner was asked rather than told.** The two
could have been split; they were not, because the measurement below cannot be reproduced without
the fix and the walk that found it exercises `#120`. That is a scope decision and not a tidying, so
it was put to the owner on
[pull request `#129`](https://github.com/Alimander73/NeuroProfile/pull/129#issuecomment-8125090398)
with the offer to split it, and **he decided on 2026-12-27 to keep it there**. A reader of the
history who finds `bands.py` changed by a branch named for story `#120` should find this sentence
before they find the drift.

**What this claims, at its own size**: the behaviour the first-hand reading records — the referent's
spelling for every name in its map, whatever the case. The referent's **expression** was not
re-read, because its source is not in this repository, so unlike the four renames, which are quoted
character for character, this is the documented *effect* and not the characters that produce it. A
montage differing by more than case is still refused, which the test asserts with `Oz`.

## The walk, and what it printed

Run from the repository root with `DS-003` on disk. It builds no path of its own beyond the dataset
root and the manifest, and takes both as arguments:

```bash
uv run python - data/raw/DS-003 data/manifests/DS-003-arithmetic-8-level.yaml <<'PY'
import sys
from collections import Counter
from pathlib import Path

from neuroprofile.data.brainvision import read_samples
from neuroprofile.data.events import baseline_window, dropouts, read_events
from neuroprofile.data.manifests import load_manifest
from neuroprofile.data.recordings import read_recordings
from neuroprofile.data.trials import TutorialItems, trial_table
from neuroprofile.signal.bands import BANDS, band_powers
from neuroprofile.signal.filtering import filter_samples
from neuroprofile.signal.normalisation import footing_of
from neuroprofile.signal.rejection import screen
from neuroprofile.signal.spectra import estimate_spectrum
from neuroprofile.signal.windows import epoch_recording

root = Path(sys.argv[1])
manifest = load_manifest(Path(sys.argv[2]))
found = read_recordings(root)

considered = rejected = kept = figures = 0
per_band_considered: Counter[str] = Counter()
per_band_rejected: Counter[str] = Counter()
who: Counter[str] = Counter()
footings: list[tuple[str, int, bool]] = []
caveats: set[tuple[str, float, float]] = set()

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
    footings.append((participant, footing.n_samples, screened.footing.failed))

    for survivor in screened.survivors:
        powers = band_powers(estimate_spectrum(survivor.epoch))
        figures += powers.n_figures
        for name, pair in powers.attenuations.items():
            caveats.add((name, pair.lower.power_surviving, pair.upper.power_surviving))

print(f"participants      {len(found.participants)}")
print(f"epochs in         {considered}")
print(f"rejected          {rejected}")
print(f"epochs out        {kept}")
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
print(f"footings          {len(footings)}, failed {sum(1 for _, _, f in footings if f)}")
print(f"  samples         {sorted({n for _, n, _ in footings})}")
print()
print(f"band-power figures {figures}  ({figures // kept} per surviving epoch)")
print("attenuation carried, one row per band and no other:")
for band in BANDS.bands:
    for name, low, high in sorted(pair for pair in caveats if pair[0] == band.name):
        edges = BANDS.band(name).edges_hz
        print(
            f"  {name:>9}  {100 * (1 - low):6.2f} % attenuated at {edges[0]:g} Hz"
            f"  and {100 * (1 - high):6.2f} % at {edges[1]:g} Hz"
        )
print(f"distinct attenuation rows across every figure: {len(caveats)}")
PY
```

```text
participants      18
epochs in         1260
rejected          13
epochs out        1247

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

footings          18, failed 0
  samples         [14999, 15000]

band-power figures 149640  (120 per surviving epoch)
attenuation carried, one row per band and no other:
      delta   99.98 % attenuated at 1 Hz  and   1.21 % at 4 Hz
      theta    1.21 % attenuated at 4 Hz  and   0.00 % at 8 Hz
      alpha    0.00 % attenuated at 8 Hz  and   0.00 % at 13 Hz
       beta    0.00 % attenuated at 13 Hz  and  18.28 % at 30 Hz
   highbeta   18.28 % attenuated at 30 Hz  and  75.00 % at 40 Hz
distinct attenuation rows across every figure: 5
```

**It was run from this story's worktree with absolute paths**, because `ADR-0003` keeps EEG data out
of Git and `data/raw/` therefore exists only in the main checkout. The command above is the form to
paste at the repository root; nothing about it depends on where it is run from but the two
arguments.

## What reproduces, and what it means

**Every figure `CA-9` names.** 1,260 epochs in; **13 rejected**; the spread **3, 2, 2, 2, 2, 2, 0**
from the easiest difficulty band to the hardest, across **six participants**; 1,247 out; five
frequency bands each with its attenuation; 18 footings.

That is `CA-9`'s **second job** done: *the first independent reproduction of the 13*, which until
today existed only inside the measurement `Q-007` was closed on. The 13 came out of a different
path, written by different stories, and it is the same 13 with the same shape.

Two things the walk states that are not in `CA-9`'s list and are worth having:

- **No footing failed** `RF-14`. 18 of 18, with `sub-003`'s 14,999 samples among them, which is
  `RF-10`'s truncation and not a fault.
- **149,640 band-power figures**, 120 per surviving epoch — 95 per channel and 25 per region — and
  across all of them exactly **five distinct attenuation rows**, one per band. `RF-3`'s caveat is
  the band's and not the figure's, and the walk shows it cannot vary by channel, by region, by
  participant or by epoch.

## What is **not** ticked, and what is still open

- **`CA-9` is the owner's and is not ticked by this entry.** The distinction is `PRD-002`'s and is
  the whole point of the criterion. What this entry provides is the command and the evidence that
  it runs.
- **`PRD-003` is not `done`.** `CA-9` is one criterion; stories `#121` (the footing operator) and
  `#122` (provenance and the caveat table) are unstarted, so no **feature** exists yet — a band
  power is a feature's raw material, and nothing here is normalised against its footing.
- **Still no command in the repository.** The walk is a logbook entry, as `PRD-001`'s and
  `PRD-002`'s were. Whether this layer gets a CLI is a structural question and the owner's.
- **One claim is narrower than the four renames beside it**: the case fix is the referent's
  documented effect, not its re-read expression.
