---
id: PRD-001
status: done
priority: high
depends_on: []
epic: 26
---

# PRD-001 — Dataset ingestion: `DS-003` registered, verified and queryable

## 1. Problem

The repository can say which dataset it will use and why. It can say nothing about what is in it.

[`DS-003`'s datasheet](../../science/datasets/DS-003-arithmetic-8-level.md) records 18 released
participants, 19 channels at 250 Hz, one baseline plus seven Q-value difficulty bands, two
provider-excluded participants that remain in `participants.tsv`, and annotated acquisition
dropouts. Every one of those figures was read by a human-directed review from the provider's own
metadata, and **not one of them is reachable from code**. `data/manifests/` holds a template and
nothing else. There is no checksum, no reader, and no way for this project to verify a single
number in its own datasheet.

The reader this blocks is the one served first, decided 2026-12-09: **a researcher exploring
datasets, not an EEG signal-processing specialist.** §8 of the specification opens with *"cargar
datasets EEG públicos"* and continues *"consultar participantes, sesiones, canales y registros"* —
the first two of the ten MVP functionalities, and the only two that every one of the other eight
depends on. Nothing downstream of them can start: step 1 of the
[analysis cycle](../../architecture/overview.md) is `planned`, and so are steps 2 to 8.

## 2. Outcome

From this repository, and without knowing anything about signal processing:

1. **Fetch** exactly the files a versioned manifest names, once the owner has approved the download
   ([ADR-0003](../../architecture/adr/0003-eeg-data-outside-git.md) §5).
2. **Verify** that each of them matches its `sha256`, with a mismatch stopping the run rather than
   warning.
3. **Ask the dataset what it contains** — participants, sessions, channels, sampling rate,
   recordings, events — and receive the answer from the dataset's own BIDS metadata, never from a
   constant in our code.
4. **Read the label `Q-002` named** — `difficulty_range` — with its type attached, so that no
   consumer downstream can take nominal item difficulty for experienced load.

**How the owner can tell it happened**, in three commands and one reading:

- `uv run python -m neuroprofile.data.checksums` over a downloaded copy exits `0` and prints one
  line per file.
- The same command over a copy with one byte altered exits non-zero and **names the file**.
- The query surface reports **18 participants, 19 EEG channels, 250 Hz, one session each, and
  seven task difficulty bands plus a baseline** — the datasheet's figures, now *produced* by the
  code instead of copied into it. Where code and datasheet disagree, one of them is wrong and this
  PRD is what makes that visible.

## 3. Out of scope

Stated so that nobody builds it by inference:

- **Any other dataset.** `PRD-001`'s scope is `DS-003` alone, decided by the owner on 2026-12-09.
  `DS-004` gates ingestion from COG-BCI, which is a later PRD and not a dependency of this one.
- **Preprocessing of any kind**: no filtering, no re-referencing, no artefact rejection or repair,
  no epoching. This is precisely why `Q-007` does not block this PRD — see §7.
- **Features, models, splits, metrics, and the experiment record** (`ops/experiments/`).
- **HTTP and the interface.** §8's *"consultar participantes, sesiones, canales y registros"* is
  served here as a Python read surface in `src/neuroprofile/data/`. The screen that shows it is the
  API and web PRDs' work, and `api/` reaching this layer directly is forbidden by the
  [architecture overview](../../architecture/overview.md).
- **Visualising signals or time segments** (§8, third functionality).
- **Downloading anything without the owner's approval.** The mechanism is in scope; the act is a
  gate (`CA-7`).
- **Per-modality participant quality control.** The publication retains 13–15 participants
  depending on modality; ingestion rejects nobody, and the QC that produces those sets belongs to
  whichever PRD first trains a model. What this PRD must not do is *pretend* 18 is the usable
  cohort — see `RF-9`.
- **Parsing ECG and pupillometry.** Their files are registered and checksummed if they are fetched;
  nothing here reads inside them.

## 4. Functional requirements

- **RF-1 — A manifest for `DS-003` exists and is versioned.**
  `data/manifests/DS-003-arithmetic-8-level.yaml`, conforming to `data/manifests/_template.yaml`:
  OpenNeuro `ds007262`, version **v1.1.0**, `DatasetDOI` recorded, licence `CC0-1.0` with the URL
  and the date it was read, and the owner's approval recorded in `selection.approved_by` and
  `selection.approved`.
- **RF-2 — The manifest enumerates participants individually, never `"all"`.** The 18 released
  identifiers, written out. `sub-002` and `sub-017` are absent, and the manifest says in
  `selection.reason` that the providers excluded them.
- **RF-3 — Every file carries its relative path, its size in bytes and its `sha256`.**
- **RF-4 — Acquisition is a command, cross-platform, and refuses to run unapproved.** It fetches
  only the paths the manifest names, writes only under `data/raw/`, and exits with an error if
  `selection.approved` is empty. No shell script and no OS-specific path
  ([ADR-0002](../../architecture/adr/0002-cross-platform-toolchain.md)).
- **RF-5 — Verification is a precondition, not a courtesy.** `neuroprofile.data.checksums` — the
  tool the manifest template already names — recomputes every `sha256` and exits non-zero naming
  each file that does not match. No pipeline function accepts a file that has not passed it.
- **RF-6 — A reader exposes the dataset's structure from the dataset's own metadata.**
  Participants, sessions, channels (name, type, units), sampling rate, and the recording files, read
  from `participants.tsv`, `channels.tsv`, `*_eeg.json` and the BIDS layout. **No figure from the
  datasheet is hardcoded.**
- **RF-7 — `analysis_included` is honoured, and its trap is closed.** Any enumerated participant
  set the reader produces excludes rows with `analysis_included=false`. A pipeline that asks for
  "the participants" gets 18, not 20.
- **RF-8 — Events are exposed as given, with the baseline distinguished from the task bands.**
  `difficulty_range` and `trial_type` by their own field names. The reader reports **seven task
  bands plus one baseline** and fails loudly if it finds any other shape, because the eight-level
  misreading is already inside the project's founding document.
- **RF-9 — Every label carries its field and its type.** A label surfaced from this layer is
  accompanied by the field it came from and the statement that `difficulty_range` is **nominal item
  difficulty**, never experienced load. The construct named by `Q-002` has no label in this dataset,
  and this layer is where that is recorded rather than assumed.
- **RF-10 — Acquisition dropouts are exposed, not silently dropped.** The `UoHDataOffsetStream`
  annotations reach the consumer, so that a later step cannot train on gaps without having been
  told they are there.
- **RF-11 — A registry lists what is registered.** For each dataset: identifier, version, manifest
  path, datasheet path, licence, and whether the local copy has passed verification. This is what
  makes "which bytes produced this number" answerable.

## 5. Non-functional requirements

- **RNF-1 — Only `src/neuroprofile/data/` touches the filesystem**, `pathlib` only, no path built by
  string concatenation, and no module asks which operating system it is on. A test asserts the last
  of these.
- **RNF-2 — The test suite cannot read real data and cannot reach the network. Not mocked:
  unbuildable.** Fixtures are miniature synthetic BIDS trees built in `tmp_path`. No test writes to
  `data/raw/`.
- **RNF-3 — Green on `ubuntu-latest` and `windows-latest`** (the gate's matrix), `mypy` strict with
  no per-file exceptions, `ruff` clean.
- **RNF-4 — No EEG byte enters Git.** `data/raw/`, `interim/`, `processed/` and `cache/` stay
  ignored, and the existing contract test that fails on a tracked path under them keeps holding.
- **RNF-5 — Verification reports its own runtime** over the selected subset rather than hiding it.
  ADR-0003 records that hashing is slow and asks for the cost to be stated, not estimated.
- **RNF-6 — Only the acquisition command reaches the network.** Any other module that does is a
  defect.

## 6. Acceptance criteria

- **CA-1 — A tampered file fails verification.** One byte altered in a fixture: the command exits
  non-zero and names that file. A test covers it, and it must have been *seen* to fail.
- **CA-2 — A missing file fails verification**, distinguishably from a mismatching one.
- **CA-3 — `sub-002` and `sub-017` never appear** in any participant set the reader produces. A
  test fails if either does.
- **CA-4 — The reader reports seven task bands and one baseline**, and a test fails if a fixture
  presenting eight task bands is accepted silently.

  *Amended 2026-12-11, by the owner, on the closure of `Q-011`.* **The clause "and one baseline" was
  wrong about the mechanism, and the real copy proved it**: no events file of any participant carries
  `baseline` in `difficulty_range`. The baseline exists — it is the 60 s of fixation that follow
  `started_tutorial_artihmetic` — but it is **a window delimited by a marker, not a value of a
  column**, so this criterion as written cannot be ticked and `require_difficulty_shape` is right to
  refuse the real file.

  **The criterion narrows to its first half and keeps its number:** the reader reports **seven task
  bands** from `difficulty_range`, and a test fails if an eighth band is accepted silently. The
  baseline becomes `CA-9` below, because the two fail for different reasons and a single criterion
  covering both would be ticked on the strength of whichever half passed.
- **CA-5 — No module outside `src/neuroprofile/data/` touches the filesystem**, and a test fails if
  one does.
- **CA-6 — The whole suite passes with no network and with `data/raw/` absent.**
- **CA-7 — *Owner only.* The owner approved the download of `DS-003`** under ADR-0003 §5, and the
  approval is recorded in the manifest with its date. Until this is ticked, `RF-4`'s command
  refuses to run and nothing has been fetched.
- **CA-8 — *Owner only.* The owner ran the query surface against the real downloaded copy**, and the
  participants, channels, sampling rate and difficulty bands it reports match the datasheet. This is
  the criterion no agent can satisfy, and it is the only thing that distinguishes a reader that
  works from a reader that passes its own fixtures.

  ***Ticked 2026-12-11 by the owner***, on the walk of story `#50` through the public readers against
  the real copy:

  | Measured on the real `DS-003` | Result |
  |---|---|
  | Participants read with no refusal | **18 of 18** — it was **0 of 18** before that story |
  | Distinct band tuples across the 18 | **1**: `0.6-1.5` … `6.0-6.9`, seven |
  | Distinct (labelled, tutorial, main) | **1**: **70 / 7 / 63**, identical in all 18 |
  | Baseline window duration, distinct values | **{60.0}** |
  | Dropout annotation rows kept | 159 – 1,082 each, **9,032 total, none dropped** |

  And the criterion's own wording is now satisfiable, which it was not on 2026-12-10: the
  participants (18), channels (19 EEG of 24) and sampling rate (250 Hz) matched the datasheet then,
  and the **difficulty bands** did not, because the datasheet claimed an eighth value that no file
  carries. `Q-011` corrected the datasheet and `CA-9` replaced the claim, so all four now match
  something true.
- **CA-9 — The baseline window comes from the marker and from nothing else.** Added 2026-12-11 with
  `CA-4`'s amendment. The reader derives the baseline as
  `[onset(started_tutorial_artihmetic), +60 s)` and a test fails if it is derived from any other
  marker, from a `difficulty_range` value, or from a duration that is not the protocol's 60 s. The
  interval to the first cue is **66 s**, not 60 — six of those seconds are the first question on
  screen — so a window that stretches to the first trial is wrong by 6 s in every participant and
  looks right.

  *Why it is a criterion of this PRD and not of `PRD-002`.* Ingestion's job is to report what the
  dataset contains, and the baseline block is something it contains. Cutting signal from that window
  is `PRD-002`'s.

## 7. Scientific dependencies

**Datasets assumed:** `DS-003` (OpenNeuro `ds007262` v1.1.0) and no other.

| Question | Status | Does it block this PRD? |
|---|---|---|
| [`Q-001`](../../science/open-questions.md) — which datasets qualify | closed 2026-12-08 | No. Its verdict *is* this PRD's scope: *"PRD-001 ingests this one, alone."* |
| `Q-002` — what the label is | closed 2026-12-09 | No. It supplies `RF-8` and `RF-9`: the field is `difficulty_range`, the type is nominal item difficulty |
| `Q-003` — which split | closed 2026-12-08 | No, and nothing here splits anything. It constrains only that the reader must expose participant and session identity so a group-aware split is possible later |
| `Q-004` — the baseline to beat | **closed 2026-12-29**, option A | No, and it never did. The `0.269` group-holdout is now the **third of three floors** a result must carry; ingestion produces no metric |
| `Q-005` — metric and uncertainty | **closed 2026-12-29**, option A | No. No metric is produced here. Balanced accuracy, leave-one-participant-out, the per-participant scores with their median and interquartile range |
| `Q-006` — cross-device transfer | open | No. One dataset, one device |
| `Q-007` — what rejects a recording | **closed 2026-12-22** · it blocked preprocessing while open | **No, and this is the reason the scope was drawn where it is.** `RF-9`'s prohibition on rejecting anything is what let ingestion proceed with `Q-007` open. Its closure — option B, an epoch rejected above 35 dropped samples or 100 µV RMS — **changes nothing here**: this layer still rejects nothing, and a layer that drops an epoch is doing preprocessing whatever the question's state |

**The obligation inherited from `Q-002`, restated because an ingestion layer is where it is easiest
to lose:** the construct this product models is cognitive load relative to the individual's own
capacity, and **no datasheet in this repository documents a label for it.** `difficulty_range` is a
proxy. `RF-9` exists so that the proxy travels with that fact attached.

## 8. Open questions

**None of them blocks implementation.** Every scientific question this PRD depends on is closed, so
the condition in [workflow](../../process/workflow.md) step 3 was met, and **the owner moved this
PRD to `status: ready` on 2026-12-10.** Steps 4 and 5 followed the same day: epic `#26`, sliced
into seven stories `#27`–`#33`. Six of them need no decision from anybody; `#33` is blocked on the
approval below.

*Closed 2026-12-11.* Both choices below were taken by the owner on 2026-12-10 when he approved the
`ADR-0003` download, and both went the way the recommendations argued: **EEG only** was fetched, and
**`sourcedata/xdf/` was not**. The first recommendation was therefore **not** followed — it argued
for fetching all modalities — and the owner's narrower choice cost nothing this PRD needed. Left
below as they were written, because a recommendation that was overruled is worth more on the record
than off it.

> *Corrected 2026-12-11, after this PRD was `done`.* The owner reversed his own choice and applied
> the **first** recommendation as written: all modalities are on disk, **209 files, 900,160,531
> bytes**, every `sha256` verified. So the sentence above is wrong about the outcome and right about
> the history — it was not followed on 2026-12-10, and it was on 2026-12-11. The **second**
> recommendation stands: `sourcedata/` is still not fetched.
>
> This changes no requirement and no criterion of this PRD, so it does **not** reopen it. `CA-8`
> stands on byte-identical data: not one of the 135 files already on disk changed its `sha256`, and
> every reader reports what it reported before — `recordings.py` has `MODALITY = "eeg"` and never
> looks at the two new directories. What is on disk is wider than what is parsed, which is exactly
> what the recommendation argued for: *"fetch all of it and parse only EEG."*

Two choices remain, both small, both the owner's, and neither one a reason to wait — they are
preconditions of the **first story**, not of this PRD:

1. **Which modalities are fetched.** The dataset is one 1.92 GB release containing EEG, ECG and
   pupillometry. *Recommendation: fetch all of it and parse only EEG.* The bytes are cheap at this
   size, pupil diameter is a candidate baseline for `Q-004` and a candidate confound, and a second
   download is a second owner approval. The alternative — EEG only — is smaller and forecloses
   nothing permanently, but buys little.
2. **Whether `sourcedata/xdf/` is fetched.** It is the non-BIDS original. *Recommendation: no.* It
   is a second copy of the same recordings in a format nothing here reads, and ADR-0003 asks for the
   subset to be a stated decision rather than a default of "everything".

Recorded as *not* open, because it was asked and answered while writing this: whether ingestion
should carry the per-modality 13–15 participant sets from the publication. It should not. Ingestion
rejects nobody, and importing someone else's QC decision into the layer that is supposed to report
what the dataset contains would make the first number this project produces a number it inherited.

## 9. History

| Date | Change | Reason |
|---|---|---|
| 2026-12-10 | Created, `draft` | Written from §8 of the specification after `Q-002` closed and the owner scoped this PRD to `DS-003` alone (2026-12-09). The owner chose `PRD-001` over `DS-004` on 2026-12-10 |
| 2026-12-10 | `draft` → `ready` | The owner's decision, per `workflow.md` step 3. No blocking scientific question remains: `Q-001`, `Q-002` and `Q-003` are closed, and `Q-007` does not reach a layer that rejects nothing |
| 2026-12-10 | Epic `#26` opened and linked; seven stories `#27`–`#33` | `workflow.md` steps 4 and 5. Each story cites the `RF` and the criteria it covers; `#33` carries `blocked` because criterion `CA-7` is the owner's |
| 2026-12-10 | `ready` → `in-progress` | Story `#27` implemented: `src/neuroprofile/data/manifests.py`, requirements `RF-1` to `RF-3`, criteria `CA-5` and `CA-6`. `workflow.md`'s state after step 6 begins |
| 2026-12-10 | Story `#28` implemented | `src/neuroprofile/data/checksums.py`, requirement `RF-5` and `RNF-5`, criteria `CA-1` and `CA-2`. The size is checked before the digest, so a file that cannot match is not read |
| 2026-12-10 | Story `#29` implemented | `src/neuroprofile/data/tsv.py` and `participants.py`, requirement `RF-7` and part of `RF-6`, criterion `CA-3`. `Cohort.identifiers` returns the released participants; a table with no `analysis_included` column is refused rather than read as "everybody is included" |
| 2026-12-10 | Story `#30` implemented | `src/neuroprofile/data/recordings.py`, requirement `RF-6` and part of `RF-11`. Channel **names** and their declared types, the sampling rate refused when absent, sessions modelled even where there is one and it is unnamed, and `consistency_problems` where `#29` and `#30` meet |
| 2026-12-10 | Story `#31` implemented | `src/neuroprofile/data/events.py`, requirements `RF-8`, `RF-9`, `RF-10`, criterion `CA-4`. Seven task bands plus a baseline against a **declared** shape, refused loudly on eight; a `Label` cannot be obtained without naming its `LabelKind`, which carries what it may not claim; dropout annotations kept beside the trials and never dropped |
| 2026-12-10 | Story `#32` implemented | `src/neuroprofile/data/registry.py`, requirement `RF-11`. Derived from `data/manifests/` on every call and holding no state; `presence` and `verification` kept apart so that `NOT_CHECKED` is never read as `FAILED`; an unreadable manifest listed rather than skipped; `_template.yaml` never a dataset |
| 2026-12-10 | `RF-1`'s `DatasetDOI` given a field | The owner chose to add `source.doi` rather than read `RF-1` as satisfied by provider + url + version. `ADR-0003` amended, `_template.yaml` and the loader follow: required key, empty means none, anything that is not a DOI refused. `#33` is no longer blocked on this |
| 2026-12-10 | Story `#33` implemented, criterion `CA-7` ticked | The owner approved the `ADR-0003` download: `DS-003`, EEG only, no `sourcedata/xdf/`. `src/neuroprofile/data/acquire.py`, requirements `RF-4` and `RNF-6`, completing `RF-1` with the real manifest. 135 files, 397,328,122 bytes, every `sha256` verified |
| 2026-12-10 | Criterion `CA-8` walked, and it found things | The readers against the real copy confirmed the cohort of 18, 250 Hz and 19 EEG channels of 24, and opened `Q-009`, `Q-010` and `Q-011`. `CA-8` is the owner's to accept |
| 2026-12-11 | §8's first recommendation applied, after closure | The owner reversed his narrower choice of 2026-12-10: all modalities on disk, **209 files, 900,160,531 bytes** (74 added — 36 `ecg/`, 36 `pupil/`, `.datalad/config`, `.gitattributes`), every `sha256` verified, `sourcedata/` still left behind. **No requirement or criterion changed and the PRD stays `done`**: nothing of the 135 files already on disk changed its digest, and every reader reports what it reported before. Recorded here because §8 is part of this PRD and it now says something true |
| 2026-12-11 | `in-progress` → **`done`** | `workflow.md` step 8. Every story of epic `#26` is closed — `#27`–`#33` and `#50` — and the owner ticked `CA-7` (the download approval, 2026-12-10) and `CA-8` (the walk against the real copy, 2026-12-11). The epic is closed with it. What this PRD does **not** leave behind: no epoch, no feature, no number — `PRD-002` is `draft` and blocked on `Q-013` |
| 2026-12-11 | Story `#50` implemented: the reader accepts the real table | `CA-4` as amended and `CA-9`. `require_difficulty_shape` refused **all 18** participants and now refuses **none**, without becoming lenient: every unlabelled row has to be a cue of a band in the same file or one of four declared block markers. `baseline_window` derives the rest block from `started_tutorial_artihmetic` + 60 s, and refuses a duplicate marker rather than choosing one. Walked against the real copy: **18 of 18, one band tuple of seven, 70/7/63 identical in all 18, window duration exactly 60.0 s, 9,032 dropout annotations kept**. Epic `#26` was reopened — it had been closed while this PRD was still `in-progress` |
| 2026-12-11 | `CA-4` amended and `CA-9` added, on the owner's closure of `Q-011` | `CA-4` narrows to "seven task bands" and keeps its number; the baseline becomes `CA-9`, a window derived from `started_tutorial_artihmetic` + 60 s and from nothing else. Criteria are **never renumbered**, so nothing above moves. The reader still refuses the real events file: that is the next story, and `CA-8` is walked again after it |
| 2026-12-10 | Criterion `CA-4` is known to describe a shape the data does not have | The dataset's own source code says the baseline is a **60 s window delimited by the `started_tutorial_artihmetic` marker**, not an eighth value of `difficulty_range`. So `require_difficulty_shape` is right to refuse the real events file and `CA-4`'s wording cannot be ticked as written. **Not rewritten here**: how this project represents the baseline is the owner's, and `Q-011` and `Q-012` are where it is decided |
