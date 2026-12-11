---
date: 2026-12-11
type: decision
refs: [ADR-0003, PRD-001, Q-004, Q-006]
---

# All of `DS-003` is on disk: the owner reversed his own choice and took the recommendation

## The decision

On 2026-12-10 the owner approved the `ADR-0003` download **EEG only**, against `PRD-001` §8's first
recommendation, which argued for fetching every modality and parsing only EEG. On **2026-12-11 he
reversed it** and applied the recommendation as written.

This is a second `ADR-0003` approval, not an extension of the first, and it is recorded where that
ADR says approvals live: in the manifest's `selection` block, `approved_by: owner`,
`approved: 2026-12-11`, with the reason naming both decisions.

**§8's second recommendation stands:** `sourcedata/` is still not fetched — 19 files,
1,162,096,960 bytes of original `.xdf` streams, a second copy of the same recordings in a format
nothing here reads.

## Measured, before a single byte was fetched

`draft` downloads: it measures sizes and digests from the bytes on disk rather than trusting the
provider's listing, so there is no dry-run mode. But `catalogue` and `select` are public, so the
selection could be **weighed first** and the figure stated before asking anything of the network:

| | Files | Bytes |
| --- | --- | --- |
| The whole release | 228 | 2,062,257,491 |
| `sourcedata/` — excluded | 19 | 1,162,096,960 |
| **Selected** (`--include '*' --exclude 'sourcedata/*'`) | **209** | **900,160,531** |
| Already on disk at the declared size | 135 | 397,328,122 |
| **To fetch** | **74** | **502,832,409** |

Then fetched, in 3 min 48 s, and verified: *every file matches (209 file(s), 900160531 byte(s) read
in 2.49s)*. **The prediction and the result agree to the byte.**

## What the 74 files are, and what did not happen

| | |
| --- | --- |
| Added | 36 `sub-*/ecg/`, 36 `sub-*/pupil/`, `.datalad/config`, `.gitattributes` |
| Removed | **none** |
| Files already on disk whose `sha256` changed | **0 of 135** |

That last row is the one that mattered, and it was checked rather than assumed. `CA-8` was ticked
earlier the same day on those 135 files; had any digest moved, the tick would have been resting on
data that no longer existed.

## The readers did not notice, and that was verified rather than hoped

Before downloading, the risk was read in the code: `recordings.py` has `MODALITY = "eeg"` and only
descends into `sub-*/eeg/`, and `_session_directories` requires a `ses-` prefix — so `ecg/` and
`pupil/` can be neither recordings nor sessions. Nothing in the suite pins a file count, and
`definition-of-done.md` forbids writing to `data/raw/` **from a test**, not from this command.

Re-run afterwards, every figure is unchanged: 18 recordings, 18 participants,
`has_session_level: False`, `sessions_of("sub-001") == (None,)`, 24 channels of which 19 are EEG,
and the `CA-8` walk identical in every number — 18 of 18 read, one band tuple of seven, 70/7/63 in
all 18, baseline window exactly 60.0 s, 9,032 dropout annotation rows.

`uv run pytest -q` → **436 passed, 1 skipped**; ruff and mypy clean.

## Why this does not reopen `PRD-001`

`PRD-001` was moved to `done` a few hours earlier. This acquisition changes **no requirement and no
criterion**: what is on disk is now wider than what is parsed, which is precisely what the
recommendation argued for — *"fetch all of it and parse only EEG."* No code changed. `CA-8` stands on
byte-identical data.

What did need correcting is §8 itself, which had just been closed with the sentence *"the first
recommendation was therefore **not** followed"*. It carries a dated note: wrong about the outcome,
right about the history. The sentence is left standing, as the convention here requires.

## What this does and does not buy

**Does:** `Q-004` is advanced in its first half only — a pupil-diameter trivial baseline no longer
needs a second owner approval before it can be tried. `Q-006`'s modality ordering becomes testable
on data we hold.

**Does not:** nothing reads either modality, no baseline was chosen, and pupil diameter is not
thereby *the* baseline. `Q-004` and `Q-006` are open, and nothing downstream of them is settled. The
bytes are present and unparsed, and that is the whole of it.

## One honest wrinkle

The regenerated manifest sets `licence.terms_read: 2026-12-11` because `draft` stamps it with the
day it runs. Nobody re-read the OpenNeuro terms today. What *was* checked today is the dataset's own
declaration — `dataset_description.json` still says `License: CC0`, unchanged — and the release is
the same `v1.1.0` with the same DOI. The field is therefore true about the licence and generous
about the reading; recorded here so the next person does not take that date as evidence of a review
that did not happen.
