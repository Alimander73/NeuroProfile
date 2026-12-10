---
date: 2026-12-10
type: milestone
refs: [PRD-001, DS-003, Q-003, Q-006]
---

# What was recorded and how, with the answer to "19 or 24?" shaped as a list

## What landed

Story `#30`. `src/neuroprofile/data/recordings.py`: sessions, channels, sampling rate, reference
and the recording files, all read from the dataset's own BIDS layout, `*_channels.tsv` and
`*_eeg.json`. Requirement `RF-6` and part of `RF-11`. **295 tests, up from 260.**

## Channel names, not a channel count

`DS-003`'s datasheet records a conflict it had to settle: a third-party catalogue lists the dataset
as 24 channels, NEMAR and the project specification say 19, and it resolved it **by reading the
names** — Fp1 … O2, with ECG typed separately in `channels.tsv`. Its own conclusion:

> A reader that reports a count without being able to list the names has resolved nothing.

So `channel_names` returns the list, every channel carries **the type the file declares**, and
`eeg_channels` filters on that type. A channel called `Cz` typed `MISC` is `MISC`; the file decides
and not our arithmetic. ECG on the same amplifier is reported — just not as EEG, which is where the
24 came from.

## Sessions are modelled where there is one and it has no name

`DS-003` has one session per participant, and in BIDS a single session may be recorded with **no
`ses-` directory at all**. Both layouts are read, and the no-session case is reported as one session
whose label is `None` rather than flattened away.

Two reasons, and the second is the scientific one. The next dataset has more than one session, and a
reader that cannot express a session cannot be split by one (`Q-003`, claim `C-2`). And **the
absence is itself a fact**: `DS-003`'s datasheet states that no `C-2` claim is available from this
dataset at all, and a consumer can only check that if the session structure is visible. A reader
that silently returned "one session called `ses-01`" would have invented the thing the datasheet
says does not exist.

A dataset with the session level on **part** of itself is refused: it cannot be split by session
uniformly, so reading it as if it could is the leakage risk `Q-003` exists to prevent.

## The refusal that matters most, and it is not about numbers

A recording whose filename says `sub-002` while sitting in `sub-001/` is refused, with the reason in
the message:

> *a file in the wrong participant's directory is the one error that makes every number afterwards
> wrong about the wrong person*

Everything else this reader refuses is a number that would be wrong. This one is an **attribution**
that would be wrong, which no later check recovers from: a group-holdout split would hold out the
wrong participant and still report a clean `C-1` number.

Also refused, each because the lenient alternative guesses: an absent `SamplingFrequency` (there is
no default — a guessed rate makes every frequency-domain feature wrong by a factor nobody wrote
down), a rate that is not a number or is not positive, a missing or unparseable `_eeg.json`, a
`channels.tsv` without BIDS' required `name` and `type`, a repeated channel name, and a root with no
recordings.

**Not refused:** a recording with no `channels.tsv`. BIDS recommends it and does not require it, so
its absence is reported as no channels rather than as a broken dataset.

## Where stories `#29` and `#30` meet, and the asymmetry that makes it usable

`consistency_problems(cohort, recordings)` reports where `participants.tsv` and the directories
disagree. It **reports** rather than raising, and it treats three cases differently:

| Case | Verdict |
| --- | --- |
| An **excluded** participant with no data directory | **expected.** `DS-003` releases 18 of 20, so this is its normal shape |
| A **released** participant with no recording | a problem |
| Data belonging to nobody in the table | a problem |
| An **excluded** participant whose data is still present | a problem, worded as *"the data is present and must not be used"* |

The first row is why this function reports instead of raising. Raising on it would make a correctly
trimmed dataset unreadable — the exact dataset this PRD exists to ingest. The last row is the one
worth having: it is not an error to *read*, and it is not something to *use*, and only a function
that distinguishes the two can say so.

Only the owner's real copy can settle any of it, which is criterion `CA-8`.

## Seen to fail, by mutation

| Mutation | Result |
| --- | --- |
| A missing sampling rate defaults to 250 | **1 failed** |
| `eeg_channels` stops filtering on the declared type | **2 failed** |
| The filename is no longer checked against its directory | **1 failed** |
| An excluded participant with data stops being reported | **1 failed** |
| `.eeg` added to the primary formats, so companions count as recordings | **1 failed** |

All five restored and the tree verified clean before committing.

## What was measured

| Claim | Command |
| --- | --- |
| Suite and contract, **295 passed** (260 before) | `uv run --frozen pytest -q` |
| Lint, format, types clean | `uv run --frozen ruff check .`, `ruff format --check .`, `mypy` → no issues in 22 source files |
| The five mutations above each failed the tests that cover them | `uv run --frozen pytest -q -k …` per mutation, tree restored and `git status` verified |
| Canon within its ceiling | `wc -c CLAUDE.md` → **5577** of 8000 |
| This entry's timestamp | `date "+%Y-%m-%dT%H%M %Z"` → `2026-12-10T1222 CET` — read, not estimated |

## What was deliberately not done

- **No new dependency.** `json` and `csv` are standard library. **MNE-Python was not added**, and
  that is the decision most worth stating: it is the project's chosen EEG library
  (`architecture/overview.md`) and it reads BIDS through `mne-bids`. But this story reads
  *metadata* — a layout, a TSV and a JSON — and not a single sample of signal. Adding a 40 MB
  dependency with SciPy behind it to parse three text files would also mean the first time this
  project touches EEG data is through a library nobody has justified against a requirement yet.
  **The story that first reads a sample is the story that adds MNE**, with the reason in its pull
  request (`ADR-0002` point 6).
- **No figure from `DS-003`'s datasheet is in the module or in the tests as an expectation about
  the real dataset.** Not 19, not 250, not the reference. Every number in `tests/test_recordings.py`
  belongs to a fixture written three lines above it. The reader must be *able* to contradict the
  datasheet, and criterion `CA-8` is the owner making it try.
- **Nothing was dropped, repaired or filtered.** Requirement `RF-9`, which is what lets this PRD
  proceed with `Q-007` open.
- **`sourcedata/` and `derivatives/` are ignored**, not read. `DS-003` keeps the original `.xdf`
  under `sourcedata/`, and `PRD-001` §8 recommends not fetching it at all.
- **The events table is located but not parsed.** `Recording.events_table` is a path; reading
  `difficulty_range` is story `#31`, where the label and what it may not claim belong together.

## Pending

| Pending | Owner |
| --- | --- |
| `DatasetDOI`: a `source.doi` field in the template, or `RF-1` read as already satisfied | the owner, before story `#33` |
| `ADR-0003` approval to download `DS-003`, with the two modality choices | the owner |
| Criterion `CA-8`: the reader against the real copy — 19 channels, 250 Hz, the reference, the `analysis_included` spelling, and `consistency_problems` all settle there | the owner |
| Which story adds MNE-Python, and against which requirement | whoever first reads a sample |
| Whether the factory gets an orchestrator | the owner |
| Stories `#31` and `#32` | whoever starts them |
| `DS-004`, still owed before any COG-BCI ingestion | whoever writes it |
