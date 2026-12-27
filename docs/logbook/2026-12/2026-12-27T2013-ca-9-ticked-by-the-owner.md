---
type: milestone
date: 2026-12-27
refs: [PRD-003, CA-9, CA-10, Q-007, DS-003, "#119", "#120"]
---

# `CA-9` is ticked: the owner ran the layer himself, and the 13 now exists twice

`PRD-003`'s `CA-9` is *Owner only*. It was walked by an agent earlier today
(`2026-12-27T1728-the-ca-9-walk-and-what-it-found.md`), and that entry says in terms that a walk is
**measurement and not the tick**. Today the owner ran it himself and ticked it.

## What he ran, and why it is his run and not a repetition of mine

He did not take a script from an agent. He extracted the command from the logbook entry that quotes
it, which is the same thing the entry's own reproduction instructions do:

```
cd <repository> && git pull --ff-only
```

then, from the entry, the 85-line program between `<<'PY'` and `PY`, written to a path outside the
repository, then:

```
uv run python "$TMPDIR/ca9_walk.py" data/raw/DS-003 data/manifests/DS-003-arithmetic-8-level.yaml
```

**This matters for one reason.** What he ran is what the logbook says, because it was taken *from*
the logbook. A script handed over separately would prove that the script works; a script extracted
from the record proves that **the record is runnable**, which is what a logbook is for.

## What he read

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

Against `CA-9`'s own list, item by item: **1,260 in** ✓, **13 rejected** ✓, **spread
3, 2, 2, 2, 2, 2, 0** from the easiest difficulty band to the hardest ✓, **across six
participants** ✓ — `sub-005`, `sub-008`, `sub-011`, `sub-012`, `sub-013`, `sub-020` — **1,247
out** ✓, **five frequency bands each with its attenuation** ✓, **18 footings** ✓, none failed.

The last two lines are **not** in `CA-9`'s list. They are story `#120`'s, kept because they are
cheap and they say something no unit test can: across **149,640** figures there are exactly **five**
distinct attenuation rows, so `RF-3`'s caveat is the band's and does not vary by channel, by region,
by participant or by epoch.

## The second job: the 13 exists twice now

`CA-9` says it has a second job — ***it is the first independent reproduction of the 13***, which
until today existed only inside the measurement `Q-007` was closed on. That is now done, and it is
worth being exact about what kind of independence this is and what kind it is not.

**What is independent**: two runs, two working copies — an agent's worktree and the owner's main
checkout — two processes, two people, the same 900,160,531 bytes on disk, the same commit. The
figures are identical line for line.

**What is not**: this is not an independent *implementation*. Both runs executed the same code, so
they cannot catch a defect that code shares with itself. What they do catch — and what the original
measurement could not — is a figure that only holds in one place, in one working copy, or under one
accidental state. `PRD-001` and `PRD-002` ticked their walks on exactly this footing.

## The defect the criterion found, recorded here because it is the argument for `CA-9`

The agent's **first** run of this walk did not print numbers. It refused **all 1,260 epochs**:

```text
MontageError: FP2, FP1 belong to no region of RF-16's map ... (CA-13)
```

`DS-003`'s `channels.tsv` spells two electrodes `FP1` and `FP2`; `ROI_CHANNELS` spells them `Fp1`
and `Fp2`. Story `#119` implemented the referent's four legacy renames and not the *case fixes* the
first-hand reading records beside them, and **the suite was green at 1,029 tests** because
`tests/test_bands.py` took its channel names from `DS-003`'s **card** rather than from the files —
so the fixture and the module agreed with each other and both disagreed with the data. The fix is
commit `8b9e93b`; `27 of that file's 39 tests` fail with the old lookup restored.

`CA-9` is written as *the criterion that separates a layer that works from one that passes its own
fixtures*. It did precisely that, on its first run, against a suite that had nothing to say.

## What this does and does not move

- **Both owner-only criteria of `PRD-003` are now met**: `CA-10` on 2026-12-24 by the four answers
  of §8, `CA-9` today by this run.
- **`PRD-003` is not `done`.** Stories [`#121`](https://github.com/Alimander73/NeuroProfile/issues/121)
  (the footing operator, `RF-17`) and
  [`#122`](https://github.com/Alimander73/NeuroProfile/issues/122) (provenance, refusals and the
  caveats, `RF-12`) are unstarted and have no code. A **feature** in this PRD's sense — `RF-17`'s
  `log10(power / footing)` — does not exist yet. What the walk computes is its raw material.
- **No requirement, criterion or figure of `PRD-003` changed.** `CA-9` gained a dated note in the
  shape `CA-10` set, §9 gained a row, and `validation-protocol.md`'s `#118` note gained a follow-on
  saying the sentence it ends on no longer names what is missing. Criteria are never renumbered and
  none was.
- **Still no CLI.** The walk is a logbook entry and not a committed script, which is `PRD-001`'s and
  `PRD-002`'s precedent. Whether this layer gets a command of its own is structural, and the
  owner's.
