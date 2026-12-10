---
date: 2026-12-10
type: decision
refs: [ADR-0003, PRD-001, DS-003]
---

# The owner approved the download, and the first bytes were measured before any were kept

## The approval — criterion `CA-7`

On **2026-12-10** the owner approved, under `ADR-0003` point 5, downloading `DS-003` (OpenNeuro
`ds007262`, snapshot `1.1.0`) with **the EEG modality only** and **without `sourcedata/xdf/`**.

That settles the two choices `PRD-001` §8 left open as preconditions of story `#33`. The PRD had
recommended fetching all modalities; the owner chose EEG only, so pupillometry and ECG are a second
approval if `Q-004` later wants them — which is `ADR-0003` point 3 working as intended.

**This entry records the approval. The download had not completed when this entry was written.**

## What the provider actually holds, measured over its API

| Measured | Value |
| --- | --- |
| Files in snapshot `1.1.0` | **228**, in 75 directories |
| Total | **2,062,257,491 bytes** = exactly **1.92 GiB** |
| The chosen EEG-only subset | **135 files, 397,328,122 bytes (379 MiB)** |
| Left behind | `sourcedata/` 1.16 GB (18 `.xdf`), `pupil/` 389 MB, `ecg/` 114 MB |
| Participant directories | **18** — `sub-002` and `sub-017` have none |

**The datasheet's "approximately 1.92 GB" is 1.92 GiB**, and the sum of the file list is
2.06 × 10⁹ bytes. Not an error, a unit: worth recording because a manifest counts bytes and a
datasheet counted binary gigabytes.

Unexplained and recorded as such: OpenNeuro's own `snapshot.size` field reports **397,328,141**
bytes, which is **19 bytes** more than the EEG-only subset and nowhere near the whole dataset. No
explanation is offered here because none was found.

## What the real copy already says about the readers — criterion `CA-8`, in part

Four metadata files were fetched to settle questions the code had guessed at:

| Question | The real file says |
| --- | --- |
| How is `analysis_included` spelled? | `true` / `false`, lowercase — `participants.tsv` |
| Who is excluded? | `sub-002` and `sub-017`, both also `data_quality_overall: fail` |
| Sampling rate | `SamplingFrequency: 250.0` |
| **Where did "24 channels" come from?** | `EEGChannelCount: 19`, `ECGChannelCount: 1`, `MISCChannelCount: 4` — **19 + 1 + 4 = 24** |
| The reference | **`EEGReference` is absent from the sidecar entirely** |

Three of these confirm story `#29`'s and `#30`'s guesses. Two are findings:

**The 24 is arithmetic, not a different dataset.** The catalogue that listed 24 counted every
channel on the amplifier; the datasheet resolved it by reading types, and the sidecar's own counts
now show exactly how the two numbers are the same recording.

**The dataset does not record its reference in BIDS.** `DS-003`'s datasheet says linked-ear, and
`sub-001`'s `_eeg.json` has no `EEGReference` key at all, so that claim comes from the publication
and not from the data. Story `#30`'s reader reports `None` rather than inventing one, and its test
`test_an_absent_reference_is_none_rather_than_invented` was written for a hypothetical that turns
out to be the real case. The datasheet should say where the reference claim comes from; that is a
change to a document the owner owns and is not made here.

Also unannounced by the datasheet: `participants.tsv` carries a **`data_quality_overall`** column.
Story `#29`'s reader keeps unnamed columns in `extra`, so it survives.

## What landed in code

`src/neuroprofile/data/acquire.py`, the **only** module permitted to reach the network —
`tests/test_layer_boundaries.py` now names it in `NETWORK_ALLOWED`, which was an empty frozenset
until today, and refuses the import to every other module.

- **`fetch`** is the reproducible path: a manifest in, exactly its paths downloaded, every digest
  verified. It raises `NotApproved` **before any `Transport` member is called**, so an unapproved
  manifest reaches nobody. Exit code `3`, its own, because "nobody approved this" is not "the
  download failed".
- **`draft`** is how a manifest comes to exist at all: file list, sizes and `sha256`s are not
  knowable before the fetch, so this is where they are produced — by a shipped, re-runnable command
  rather than a one-off script, so the manifest's provenance is a command and not somebody's word.
- **No new dependency.** OpenNeuro's GraphQL and its snapshot file URLs are reached with `urllib`.
  `openneuro-py` was considered and rejected: it would add seven transitive packages (`pydantic`,
  `rich`, `typer`, `niquests`, `wcmatch`, `aiofiles`, `platformdirs`) to a project that has one
  runtime dependency, for roughly twenty lines of HTTP.
- **Writes are atomic** — a neighbouring `.part` name, renamed when complete — which is what makes
  "the size already matches, skip it" safe on a re-run of 379 MiB.

The gate is **a record, not a security boundary**, and the module's own docstring says so: anybody
who can run the command can type a date. What it buys is that every byte on disk is traceable to a
named approval in a versioned file.

## What was measured

| Claim | Command |
| --- | --- |
| Suite, **375 passed, 1 skipped** | `uv run --frozen pytest -q` — the skip is the network test, permitting `acquire.py` by name |
| Lint, format, types clean | `ruff check .`, `ruff format --check .`, `mypy` → no issues in 27 source files |
| The template manifest is refused by the command | `python -m neuroprofile.data.acquire fetch data/manifests/_template.yaml …` → three problems, nothing requested |

## Left unfinished, and why

A usage limit ended the session here. **Nothing was downloaded into `data/raw/`**, no manifest was
written, and `tests/test_acquire.py` does not exist yet — so the refusal path is implemented and
argued but **not yet asserted**, which by this repository's own standard means it is not yet true.

Still to do on this branch: the tests (the approval refusal with a `Transport` whose members raise,
so the suite can assert that nothing was requested; `select`; the atomic-write and skip paths), the
`draft` run that produces `data/manifests/DS-003-arithmetic-8-level.yaml`, verification with
`python -m neuroprofile.data.checksums`, the registry reporting `PRESENT` and `PASSED`, the rest of
criterion `CA-8` against the real copy, and the pull request.

`.claude/worktrees/` was added to `.gitignore`: two sessions were sharing this checkout today and a
worktree directory must never be committed.
