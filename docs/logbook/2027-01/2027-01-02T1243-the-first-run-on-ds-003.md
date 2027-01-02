---
date: 2027-01-02
type: milestone
refs: ["#198", "#225", "#226", "#229", "#231", Q-004, Q-019, RF-20, CA-8, CA-11]
---

# The first run on `DS-003`, and the two defects it found

`DS-003` had been on disk since 2026-12-10 - 859 MB, 209 files, eighteen participants - and
`data/processed/` was empty. The chain from raw EEG to a first figure was complete and had never
been executed. It was executed today, before `#226` was merged and deliberately so.

## It refused, and the refusal was right

```
neuroprofile baseline: epoch sub-001 trial 1 is missing 30 of 95 per-channel figures,
the first being 'Fp1:delta'. RF-20 is 19 channels x five bands and a model cannot be
fitted on part of a row.
```

Two vocabularies for the same nineteen electrodes. The table carries both by design - `channel`,
the dataset's own, and `channel_as_the_referent_names_it` - and `DS-003` spells six of them the
older 10-20 way (`FP1 FP2 T3 T4 T5 T6` against `Fp1 Fp2 T7 T8 P7 P8`). `_CHANNELS` is `REGIONS`,
which is the referent's `ROI_CHANNELS` verbatim; `CHANNEL_COLUMN` read the dataset's. Six channels
times five bands is thirty. Issue `#231`.

**Thirteen tests could not see it** because `conftest.CHANNELS` names its synthetic electrodes the
referent's way, so there the alias table is the identity. That is the third fixture this week
unable to show the defect it covered - one participant where the rule needed two (`#226`), two
participants that scored identically (`#224`), and now a montage with no aliases.

The floor escaped by luck and not by design: `FLOOR` is `theta at Fz`, and `Fz` is spelled the same
in both vocabularies.

## And a second defect, in what a person reads

With the first fixed the run completed and printed the same label twice with two different numbers:

```
  floor - chance and the majority class: 0.143 ...
  floor - chance and the majority class: 0.144 ...
```

Floor 1 is deliberately **one floor with two figures**, and `basis` already told them apart in the
record. What was missing was printing it.

## What it produced

**`uv run neuroprofile features data/manifests/DS-003-arithmetic-8-level.yaml data/raw/DS-003`**,
95 s: 1,260 epochs considered, 13 rejected (1.03 %), 1,247 kept, **149,640 rows** and 23,702 caveat
records. Every figure matches what `docs/current-state.md` already declared, now reproduced from
the raw files rather than quoted.

**`uv run neuroprofile baseline data/processed/DS-003-features.csv`**, 18 s, exit 0:

```
18 fold(s) over 1,247 epoch(s), one participant held out each time
1,247 epoch(s) x 95 feature(s), 7 class(es); 25 region figure(s) read and dropped
balanced accuracy over 18 participant(s): median 0.186, IQR [0.161, 0.212]
  floor - chance and the majority class (1 / 7 classes present): 0.143
  floor - chance and the majority class (the largest of 7 classes, 180 of 1247): 0.144
  floor - the frozen single-feature floor (Fz:theta ...): 0.179
  floor - the published group-holdout figure (per cell: EEG alone): 0.201
```

**`CA-8` holds, measured and not assumed**: two runs, `DS-003-baseline-scores.csv` and
`DS-003-baseline-caveats.csv` byte-identical, and the result JSON differing in **no key at all**.

## What this is and is not

It is **not a result** until the owner says it is: that judgement is `CA-11` and it asks whether
this is *a result*, not whether it is good. Nothing here is reported as a measurement of a mental
state, and the label is `DS-003`'s `difficulty_range` - nominal item difficulty, never experienced
load.

What can be said factually: the median clears floor 1 and floor 2 and sits **below** the published
0.201, with the interquartile range straddling it. `PRD-005` §8 `A` predicted this in writing -
*"If the result lands near chance, that is this requirement's doing, and it is accepted as the
price of a first figure that is honest rather than good."*

## The argument, again

The same as `#229` this morning, on the other side of the house. Thirteen tests, a clean `mypy`,
a command that had never touched a real table, and two defects inside eighteen seconds of running
it. Four such defects today, none found by a test.
