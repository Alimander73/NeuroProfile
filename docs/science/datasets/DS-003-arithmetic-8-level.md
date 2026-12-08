---
id: DS-003
dataset: arithmetic-8-level
status: reviewed
reviewed: 2026-12-08
reviewer: agent
---

# DS-003 — Cognitive Workload 8-level arithmetic

> **How this sheet was made.** Everything marked *verified* was read on **2026-12-08** from the
> dataset's own BIDS metadata — `dataset_description.json` and `README.md` — fetched with
> `gh api /repos/OpenNeuroDatasets/ds007262/contents/<file>`. This dataset's README is the most
> detailed of the three candidates, so this sheet needs the fewest unknowns.

## Identity

- **Source and version:** OpenNeuro `ds007262`, `DatasetDOI: doi:10.18112/openneuro.ds007262.v1.1.0`
  — so **v1.1.0**. Mirrored on NEMAR as `on007262`. *Verified.*
- **Authors:** Matthew Barras, Liam Booth. *Verified.*
- **Publication:** **none is named by the dataset.** `dataset_description.json` lists no
  `ReferencesAndLinks` and no `HowToAcknowledge`; the README cites the tooling (MNE-BIDS, EEG-BIDS)
  and the hardware papers (Bateson and Asghar 2021; Clewett *et al.* 2016), not a paper describing
  this dataset. **It is the only candidate of the three with no dataset publication identified**,
  and `Q-001` requires the publication to be reviewed, so this is the gap that keeps this sheet
  from being complete.
- **Standards:** BIDS 1.9.0, `DatasetType: raw`, built with MNE-BIDS 0.18.0 from LSL/XDF
  recordings. Conversion code is published at
  `https://github.com/LMBooth/QT-arithmetic_study/tree/main/conversion_package`. *Verified.*
- **Size:** **not verified.** `ADR-0003` records 1.92 GB from the specification.

## Licence and permitted use

- **Licence:** `CC0`, exactly as the `License` field states. *Verified.*
- **Where it was read:** `dataset_description.json` of `OpenNeuroDatasets/ds007262`, read
  2026-12-08.
- **Does it permit the use intended here?** Yes, without conditions. Research use, derived data and
  publication of derived data are all unencumbered, and there is no share-alike obligation to
  propagate.
- **Redistribution:** permitted. This project does not redistribute data regardless (ADR-0003).

## Participants and recordings

*All verified from the README.*

- **20 recorded, 18 released.** `sub-002` and `sub-017` were excluded by the providers for
  multi-modal acquisition failures.
- **The excluded participants remain in `participants.tsv` with `analysis_included=false`.** This
  matters operationally: a pipeline that reads `participants.tsv` and does not filter on that column
  will silently include two participants the providers rejected.
- Demographics available in `participants.tsv`: age, sex, handedness.
- **EEG: 19 channels, 10-20 montage**, named in full — Fp1, Fp2, F7, F3, Fz, F4, F8, T3, C3, Cz,
  C4, T4, T5, P3, Pz, P4, T6, O1, O2 — Ag/AgCl, **linked-ear reference**, **250 Hz**, with
  impedances checked and gel applied.
- **ECG:** 3-lead on the same amplifier, with the electrode placement documented.
- **Pupillometry:** Pupil Labs Pupil Core, infrared, relayed over LSL with **asynchronous
  sampling** (a timestamp per sample, not a fixed rate).
- **Hardware:** a combined EEG+ECG **mobile / smartphone-based** system (Bateson and Asghar 2021),
  synchronised with the eye-tracker via Lab Streaming Layer.
- Files: EEG as BrainVision (`.vhdr`/`.eeg`/`.vmrk`); original `.xdf` retained under
  `sourcedata/xdf/` (non-BIDS).

### A channel-count conflict, and how it was resolved

A third-party catalogue lists this dataset as 24 channels at 250 Hz, while NEMAR and the
specification say 19. The README settles it: **19 EEG channels, named individually**, with ECG
typed separately in `channels.tsv` and exported as a separate physio file. The higher count is
consistent with counting EEG plus auxiliary and derived channels. **19 is the EEG figure**, and it
was resolved by reading the names rather than trusting either count.

## Tasks and conditions

*All verified from the README.*

- **60-second baseline**, then **70 arithmetic questions**, each presented for **6 seconds**, in
  randomised order.
- Difficulty is defined by **Q-value ranges**, carried in the events as `trial_type` and
  `difficulty_range`, with values such as `baseline`, `0.6-1.5`, `1.5-2.4`, …, `6.0-6.9`.
- Marker definitions live in `task-arithmetic_events.json`. Events also carry a `marker_stream`
  column, and **acquisition dropouts are annotated** in a `UoHDataOffsetStream`.

### What "8-level" actually means

The name says eight levels. The README says 70 questions, ten at each difficulty level, and the
ranges it lists run from `0.6-1.5` to `6.0-6.9` in steps of 0.9 — which is **seven** bands. Seven
bands of ten questions is seventy. So the eighth "level" is the **baseline**, which appears in
`difficulty_range` alongside the seven task bands.

This is not pedantry, and it is not only the dataset's name that carries the belief. The project
specification, read on 2026-12-08, describes this dataset as *"tarea de calculo mental con ocho
niveles de dificultad"* - eight difficulty levels. So the misreading is already inside the
project's own founding document, which is exactly where an unchecked number does the most damage.

A pipeline that reads "8 levels" and expects eight task difficulties will
either find seven or will quietly train on baseline-versus-task while reporting an eight-class
difficulty result. `Q-002` asks for the exact field the label comes from, and the exact answer is:
`difficulty_range`, whose values are **one baseline plus seven Q-value bands**.

## Labels

| Candidate label | Field in the source | Type | Range | What a model trained on it may claim |
|---|---|---|---|---|
| Difficulty band | `difficulty_range` in `*_events.tsv` | `condition` | `baseline` + 7 Q-value bands | That it discriminates **the difficulty band of the arithmetic question being shown**, in 18 adults on a 19-channel mobile system at 250 Hz. |
| Trial type | `trial_type` | `condition` | baseline / task | That it discriminates **baseline from arithmetic**. |
| Pupil diameter | eyetrack physio files | physiological covariate, not a label | continuous | Nothing on its own. It is a candidate **baseline to beat** (`Q-004`), and a candidate confound. |

**No self-report label and no behavioural accuracy field were found** in the metadata read here.
Whether responses were recorded at all was **not established** — the README documents the stimulus
side of the protocol, not the response side.

**What a model trained here may never claim:** that it measures workload. The Q-value is a property
of the *question*, computed before any participant saw it. It is the cleanest available proxy for
task demand and it says nothing about what the participant experienced.

## Behavioural and physiological measures available

ECG and pupillometry, simultaneous with EEG, both documented in detail. *Verified.* Behavioural
responses: not established.

## Quality and known limitations

- `DatasetType: raw`, and the README states plainly: **"no epoch rejection was applied to this raw
  dataset."** Every artefact is still in it.
- **Acquisition dropouts are annotated rather than removed** (`UoHDataOffsetStream`). This is
  better than silence, and it means the ingestion pipeline must read those annotations or it will
  train on gaps.
- **Ten trials per difficulty band per participant.** That is the binding constraint on this
  dataset: 18 participants × 10 trials is 180 epochs per band in total, and leave-one-participant-
  out leaves 170 for training per band. Any eight-class result here will have wide intervals, and
  reporting one without them would be the error `Q-005` exists to prevent.
- **19 channels at 250 Hz on a mobile amplifier** is the lowest-fidelity of the three. That is a
  limitation for absolute performance and an asset for a realism claim.
- Linked-ear reference differs from `DS-002`'s Fpz, so any cross-dataset model must re-reference
  explicitly rather than hope.

## Risks for this project

1. **Leakage.** 70 six-second trials per participant from one continuous recording: epochs are
   strongly dependent, and a random split over trials would inflate the score badly. **By
   participant at minimum** (`Q-003`). There is only one session per participant, so no
   session-wise claim is available here at all.
2. **The `analysis_included=false` trap.** Two provider-excluded participants sit in
   `participants.tsv` looking like participants. The ingestion manifest must enumerate the 18 by
   identifier — never "all" — and a check should assert the two excluded identifiers are absent.
3. **Randomised order is a genuine strength**: difficulty is **not** confounded with time, unlike
   `DS-001`, where condition and order coincide for every participant. This is the only candidate of
   the three with that property.
4. **The missing publication.** Everything here comes from the dataset's own README. Nothing
   independently describes the protocol, so there is no second source to catch an error in it.
5. **Baseline asymmetry.** One 60-second baseline against 70 task trials is an imbalance of a
   different kind from `DS-001`'s: plenty of task, little rest.

## Decision

- **Verdict:** **pending the owner.** Which datasets are used is not an agent's decision.
- **Decided by:** the owner, on a date still to come.
- **Reason:** to be written when the verdict is taken.
- **Subset selected:** none yet. When it is chosen, the 18 released identifiers must be listed
  individually, with `sub-002` and `sub-017` explicitly absent.

### What this sheet recommends the owner weigh

In favour: CC0 with no conditions, seven ordered difficulty bands **in randomised order** so
difficulty is not confounded with time, dropouts annotated, provider exclusions documented and
reversible, conversion code published, and hardware close to what a real product would use.
Against: no dataset publication found, only ten trials per band per participant, 19 channels at
250 Hz, no behavioural ground truth established, and one session per participant so nothing can be
said about session transfer.
