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
- **Publication:** **none is named by the dataset** — `dataset_description.json` lists no
  `ReferencesAndLinks` and no `HowToAcknowledge`; the README cites the tooling (MNE-BIDS, EEG-BIDS)
  and the hardware papers (Bateson and Asghar 2021; Clewett *et al.* 2016), not a paper describing
  this dataset. **That statement stands. The conclusion drawn from it does not.**

  **Corrected 2026-12-08: a publication on this dataset exists, by one of its own authors, and it
  was read in full.** Booth, Mehmood and Zeinali (2026), *Benchmarking Multimodal Workload
  Classification: Effects of Modality, Validation Protocol, and Segmentation Contrast on an Open
  Graded-Arithmetic Dataset*, **Bioengineering 13(7), 820**, `https://www.mdpi.com/2306-5354/13/7/820`,
  open access, read via `PMC13405904`. Liam Booth is one of the dataset's two named authors.

  It is **not a dataset descriptor** — it is a benchmark paper — so the gap this sheet identified
  was real in kind: nothing independently describes the acquisition protocol, and the README is
  still the only source for it. But the claim that there is *"no dataset publication identified"*
  was **a failure of searching, not a fact about the dataset**. It was found by one web search on
  the authors' names and the accession number. See *What the publication adds* below, which makes
  this the best-documented candidate of the three on precisely the question this project cares
  most about.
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

  > ***Corrected 2026-12-27 by the `CA-9` walk of `PRD-003`.*** **The line above is the published
  > documentation's spelling and order, and `channels.tsv` differs in both.** The files give 24 rows
  > — these 19 typed `EEG` plus `D1` (ECG) and `D2`-`D5` (MISC) — in this order, **identical in all
  > 18 participants**: `Pz, Fz, Cz, T6, T5, T4, T3, F8, F7, O2, O1, P4, P3, C4, C3, F4, F3, FP2,
  > FP1`. Two of them are spelled with an **upper-case `P`**, `FP1` and `FP2`, where the line above
  > says `Fp1` and `Fp2`.
  >
  > ```bash
  > cut -f1 data/raw/DS-003/sub-001/eeg/sub-001_task-arithmetic_channels.tsv
  > ```
  >
  > The line above is **kept as it is**, because it is what the dataset's own documentation says and
  > this card records that. What is added is what the bytes say, because code meets the bytes. This
  > cost something real: a test fixture built from this line, and not from the files, let
  > `signal/bands.py` reach the real copy with a region map that assigned 17 of 19 channels and
  > refused all 1,260 epochs. It is fixed and the fixture now reads the recorded names.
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

> **Twice revised the same day, 2026-12-10, and the second revision restores most of this.** No
> events file carries `baseline` in `difficulty_range` — that part was wrong. But the **baseline
> block exists**, and it is delimited by a marker rather than by a column: the 60 s of fixation that
> follow `started_tutorial_artihmetic`. So *8-level* is seven task bands plus a rest condition, as
> this section says, and the only error was **where the eighth one lives**. See *What the upstream
> source code settles* at the end of this sheet.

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

## What the publication adds (read 2026-12-08)

Quoted or computed from Booth, Mehmood and Zeinali (2026) via `PMC13405904`.

**It confirms the seven bands, with their boundaries.** *"Questions were generated across seven
Q-value bands and presented in randomised order"* — Q1 = 0.6–1.5, Q2 = 1.5–2.4, Q3 = 2.4–3.3,
Q4 = 3.3–4.2, Q5 = 4.2–5.1, Q6 = 5.1–6.0, Q7 = 6.0–6.9, easiest to hardest. Q-value is an item
descriptor computed from the structure of the addition — *"interacting digits, digit size, and carry
operations"*. So this sheet's correction of the specification's "eight levels" is confirmed by the
paper, and the randomisation rationale is stated explicitly: *"randomising stimulus order across
difficulty bands, rather than blocking by difficulty, dissociates nominal difficulty from linear
time-on-task and habituation effects."*

**The effective sample is smaller than 18.** *"the cohort is small (18 participants in
pre-screening; 13–15 retained per modality after participant-level QC)"*. So the usable N is
**13–15**, not 18, and it differs by modality — which means participant inclusion is not a single
fixed list but one per feature set. Any manifest here has to be per-modality.

**It states the inference/measurement distinction this project's canon requires, in its own
words:** *"Q-value is an objective descriptor of nominal arithmetic difficulty, not a direct
measurement of each participant's experienced cognitive load. Individual arithmetic skill,
familiarity, fatigue, and strategy may alter the workload induced by the same nominal item, so the
models may partly classify structured task difficulty and participant-specific response patterns
rather than cognitive load alone."*

### The part that matters most: a published, quantified positive control for leakage

The paper evaluates **three generalisation targets, deliberately kept apart**, and includes one of
them *specifically to demonstrate what leakage does*:

> *"Pooled-stratified results are explicitly included here as a controlled illustration of how
> ignoring the participant grouping when splitting samples inflates apparent performance, because
> dependent observations from the same individual appear in both training and test partitions; we
> therefore caution against citing pooled-stratified scores as evidence for deployment-ready
> workload classifiers."*

And:

> *"Group-holdout results quantify transfer to unseen participants and are the only protocol whose
> scores can be cited as evidence of subject-independent generalisation."*

Mean best-balanced accuracy, averaged across five class scenarios, 6 s windows:

| Protocol | Mean best-balanced accuracy | What it corresponds to here |
| --- | --- | --- |
| Within-participant (stratified 80/20 inside each participant) | **0.382** | no claim in our protocol licenses this |
| Pooled-stratified (5-fold, participants on both sides) | **0.321** | **the split C-1 forbids** |
| Group-holdout (leave-2-participants-out × 5 → 15 folds, seed 42) | **0.269** | **C-1, unseen participant** — *and since 2027-01-01 not the figure floor 3 cites; see the decomposition below* |

> ***What those three figures each are, read first-hand 2027-01-01.*** The caption above says
> *averaged across five class scenarios*, and that was carried here from the publication on
> 2026-12-08 without the scenarios themselves. They were read that day from the open-access full
> text — Europe PMC `PMC13405904`, 257,896 B, `sha256
> ba279a144a8a766b53b13d4f88451f67861ba98714f79b66efeef2fbb06275d2`, **CC BY**, never into this
> repository — and each of the three is **also a mean across four modalities**, each cell inside it
> being **the best of eleven models** selected per fold by inner 3-fold stratified cross-validation.
>
> **Table 3's five scenarios:** `all_bins` (**8** classes, baseline + Q1…Q7), `omit_easiest` (**7**,
> baseline + Q2…Q7), `omit_hardest` (**7**, baseline + Q1…Q6), `4class_omit_hardest` (**4**, baseline
> + three groups, Q7 dropped), `low_high_omit_hardest` (**3**, baseline + two groups, Q7 dropped).
> **Every one carries a `baseline` class** and four discard a band — so *8-level* is this dataset's
> name **and** its benchmark's largest label space, while `Q-011` decided that for this project the
> rest block is not a class.
>
> **Table 4's group-holdout column, which is where the 0.269 comes from:** Fused **0.309**, EEG
> **0.277**, pupillometry **0.267**, ECG **0.222**; *(arithmetic, not measurement)* their mean is
> **0.26875**.
>
> **Table A5's EEG × group-holdout cells**, which are the comparable ones: `all_bins` random forest
> **0.170**, `omit_easiest` **logistic regression 0.201**, `omit_hardest` random forest **0.201**.
> The `4class` and `low_high` rows are **not obtained** — the fetched XML carries 36 of the 60 cells,
> and that gap is recorded rather than inferred. From the main text, the best group-holdout cell of
> the whole run is fused + support vector machine at **0.500**, in the 3-class scenario.
>
> **Its retained sample is smaller than this sheet's 18.** The QC gate keeps **16 of 18** (`sub-006`
> and `sub-008` rejected outright), EEG then retains **13** (excluding `sub-011`, `sub-013`,
> `sub-020`), pupillometry 15, and the fused set 12. Windowing gave 1,120 six-second epochs, 1,051
> retained. It exposes **153 EEG features**.
>
> **Consequence, and it is the owner's decision of the same day** (`Q-004`, amended): floor 3 is the
> per-cell **0.201** with its protocol, not the 0.269. Condition of use 2 below is amended with it.

So on this dataset, ignoring the participant grouping buys about **5 points of balanced accuracy
for nothing**, and a within-participant protocol buys about **11**. That is the inflation C-1 exists
to prevent, measured, published, on a candidate we are considering. It is the single most useful
citation found for `validation-protocol.md`, and it was sitting behind a search this review did not
run the first time.

**It also preprocesses inside the fold**, which is the rule `C-1` states and nothing in this
repository yet asserts: *"Features were preprocessed within each fold using a pipeline of median
imputation, quantile clipping at the 1st and 99th percentiles, robust scaling (median/interquartile
range (IQR) centring), and zero-variance filtering."* A worked example of the control we are
missing.

**Modality ordering, for `Q-006`:** fused > EEG > pupillometry > ECG. EEG was the strongest single
modality; ECG *"did not win any scenario and remained the weakest modality throughout."*

**A caution about its own numbers:** the authors note that *"full per-cell multiple-comparison
correction across the 60 scenario–dataset–protocol cells has not yet been applied"*, and that under
Bonferroni the surviving cells are *"concentrated in the within-participant protocol and the
lower-cardinality scenarios"* — that is, the strict protocol's results are the least statistically
secure, which is the honest shape of the problem and not a defect of the paper.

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

- **Verdict:** **IN — and first.** This is the dataset `PRD-001` ingests, and for a while the only
  one.
- **Decided by:** the owner, **2026-12-08**, on the recommendation written below by the agent that
  reviewed the three candidates and their publications. The recommendation was the agent's; the
  decision is the owner's.
- **Reason.** One reason outweighed the others: **it is the only candidate that arrives with an
  honest number to beat under the split this project actually requires** — 0.269 mean
  best-balanced accuracy, group-holdout, from Booth, Mehmood and Zeinali (2026). On the first day
  of a pipeline that matters more than anything else on this page. `DS-002`'s better-known 69.40%
  is a within-participant score, so a cross-participant result of ours could not be compared to it
  in either direction.

  Supporting, in order of weight: its benchmark **preprocesses inside each fold** and publishes the
  pipeline, so the first implementation of `C-1` is built against a published reference for the one
  discipline this repository has as a rule and not as an assertion; CC0 with no obligation to
  propagate while we are still learning to get it wrong; difficulty **randomised** across seven
  ordered bands, the only candidate where nominal difficulty is not confounded with time; hardware
  closest to a real product at 19 channels and 250 Hz; and a cohort small enough to iterate on in
  minutes, which for an **ingestion** PRD is a virtue and not a limitation.

  Accepted against it: no dataset descriptor, so the README stays the only account of the protocol;
  ten trials per band against 153 EEG features, with the overfitting risk its own authors state;
  and one session per participant, so it can say nothing about `C-2`.
- **Subset selected:** the released identifiers, enumerated individually, **per modality** — not
  one list. Participant-level quality control retains **13–15 depending on the modality**, so the
  manifest carries one enumerated set per feature table, with `sub-002` and `sub-017` explicitly
  absent and the QC rule that produced each set recorded beside it.
- **Conditions of use**, which are part of this verdict and not advice:
  1. The label is `Q-value`, reported as **nominal item difficulty**, never as experienced load.
     The publication states this in nearly the words of this project's canon: *"not a direct
     measurement of each participant's experienced cognitive load."*
  2. The figure to beat is **0.201, EEG, group-holdout, per cell** — *amended 2027-01-01 by the
     owner; it read **0.269, group-holdout** until then, and the reason it changed is the
     decomposition above: the 0.269 is a mean over five class scenarios and four modalities.* Never
     0.321 (pooled-stratified, the split `C-1` forbids) and never 0.382 (within-participant). All
     of them are recorded in `Q-004` with their protocols so that the wrong one cannot be cited by
     accident.
  3. No `C-2` claim is available from this dataset at all.

### What this sheet recommends the owner weigh

In favour: CC0 with no conditions, seven ordered difficulty bands **in randomised order** so
difficulty is not confounded with time, dropouts annotated, provider exclusions documented and
reversible, conversion code published, and hardware close to what a real product would use.
**Revised 2026-12-08 after reading the publication.** Against: no dataset *descriptor* paper, so
the README remains the only account of the protocol; the usable cohort is **13–15 after quality
control, not 18**, and differs by modality; only ten trials per band per participant, against 153
EEG features — the authors themselves warn of *"non-trivial overfitting risk"*; 19 channels at
250 Hz; and one session per participant, so nothing can be said about session transfer.

In favour, and stronger than this sheet first allowed: CC0 with no conditions; seven ordered bands
in randomised order, so difficulty is not confounded with time; hardware close to what a real
product would use; conversion code published — **and a published benchmark by one of its own
authors that reports the three validation protocols separately, states that only the
participant-aware one may be cited as generalisation, and quantifies the inflation from ignoring
the grouping.** That makes this the only candidate that arrives with an honest number to beat
under the split `C-1` actually requires: **0.269 mean best-balanced accuracy, group-holdout** — *kept as the 2026-12-08 verdict read it; since 2027-01-01 the figure floor 3 cites is the per-cell **0.201**, and what does not change is the sentence this clause is making: this is the only candidate that arrives with any honest number at all.*

---

## On disk, 2026-12-11: all modalities

The owner applied `PRD-001` §8's first recommendation on 2026-12-11, reversing his own choice of the
day before. Measured, not estimated:

| | Files | Bytes |
| --- | --- | --- |
| `sub-*/eeg/` | 108 | 397,315,573 |
| `sub-*/pupil/` | 36 | 388,987,452 |
| `sub-*/ecg/` | 36 | 113,844,279 |
| `sub-*/*_scans.tsv`, root metadata, `.datalad/config` | 29 | 13,227 |
| **On disk** | **209** | **900,160,531** |
| `sourcedata/` — **deliberately not fetched** | 19 | 1,162,096,960 |
| The whole release | 228 | 2,062,257,491 |

Commands: `python -m neuroprofile.data.acquire draft --include '*' --exclude 'sourcedata/*' …` then
`python -m neuroprofile.data.checksums data/manifests/DS-003-arithmetic-8-level.yaml` →
*every file matches (209 file(s), 900160531 byte(s) read in 2.49s)*.

**The 74 new files are 36 `ecg/`, 36 `pupil/`, `.datalad/config` and `.gitattributes`.** Nothing was
removed, and **not one of the 135 files already on disk changed its `sha256`** — so every number
measured on 2026-12-10, and criterion `CA-8` ticked on them, rests on byte-identical data.

**Nothing here reads ECG or pupillometry.** `recordings.py` has `MODALITY = "eeg"` and only looks
under `sub-*/eeg/`; session detection requires a `ses-` prefix, so the two new directories are
invisible to it. Re-run after the download, every reader reports exactly what it reported before:
18 recordings, 18 participants, no session level, 24 channels of which 19 are EEG, and the `CA-8`
walk unchanged in every figure. The bytes are present and **unparsed**, which is the state §8 asked
for: *"fetch all of it and parse only EEG."*

What they are for, when something asks: pupil diameter is a candidate trivial baseline and a
candidate confound for `Q-004`; ECG is the weakest single modality in the publication's own ordering
(`Q-006`). Both are open questions, and nothing downstream of them is settled.

## Measured against the real copy, 2026-12-10

The dataset was downloaded on 2026-12-10 under the owner's `ADR-0003` approval — **EEG only**, no
`sourcedata/`, no `pupil/`, no `ecg/`: 135 files, 397,328,122 bytes, every `sha256` verified
(`python -m neuroprofile.data.checksums data/manifests/DS-003-arithmetic-8-level.yaml`).

> *Superseded 2026-12-11, and the sentence above is left as written because it is what was true
> then.* The owner reversed his own narrower choice and applied `PRD-001` §8's first recommendation:
> **all modalities are now on disk** — `eeg/`, `ecg/` and `pupil/` — **209 files, 900,160,531
> bytes**, every `sha256` verified. `sourcedata/` is still **not** fetched (§8's second
> recommendation, which stands): 19 files, 1,162,096,960 bytes of original `.xdf` streams, a second
> copy of the same recordings in a format nothing here reads. See the section below.

**Nothing above this line was edited.** What follows is what the files say, so that the two can be
compared.

### Confirmed

| Claim above | Measured |
| --- | --- |
| 20 recorded, 18 released, `sub-002` and `sub-017` excluded and still in the table | `participants.tsv` has 20 rows, `analysis_included` is `true`/`false` lowercase, and the two excluded have **no data directories at all** |
| 250 Hz | `SamplingFrequency: 250.0`, identical in all 18 |
| 19 EEG channels, not 24 | `channels.tsv` holds **24 rows typed EEG × 19, ECG × 1, MISC × 4**. The EEG names are the 10-20 set `Fp1 … O2`; the other five are `D1`–`D5`. **The 24 and the 19 are the same recording counted two ways**, and `_eeg.json` says so itself: `EEGChannelCount: 19`, `ECGChannelCount: 1`, `MISCChannelCount: 4` |
| Seven Q-value bands, ten questions each, not eight | Exactly seven, exactly ten each, in all 18. The ranges are `0.6-1.5`, `1.5-2.4`, `2.4-3.3`, `3.3-4.2`, `4.2-5.1`, `5.1-6.0`, `6.0-6.9`. **But one of each ten is a tutorial item** — see `Q-010` below |
| One session per participant | No `ses-` directory; the session level is absent, as BIDS allows |
| Dropouts annotated in a `UoHDataOffsetStream` | Confirmed. `marker_stream` carries it on `trial_type: dropped_samples` rows — **18,543 samples across the cohort**, from 236 (`sub-001`) to 2,897 (`sub-008`) |

### Contradicted, and left to `Q-011`

**This datasheet says `baseline` is the eighth value of `difficulty_range`. It is not.** No events
file of any of the 18 participants carries that value; the seven bands are the only values present.
The seven-plus-baseline reading of the *8-level* name loses its basis, and whether this release
carries a baseline block at all is now **`Q-011`**.

*Narrowed 2026-12-10, later the same day.* The first clause stands — the value is not in the column.
The second does not: **the release does carry a baseline block**, 60 s of fixation beginning at
`started_tutorial_artihmetic`, fixed by `singleShot(60000, …)` in the experiment's own source code
and confirmed on all 18 participants to within 28 ms. The *8-level* reading keeps its basis and
changes its mechanism.

### Not in the data at all

**`EEGReference` is absent from every `_eeg.json`** — and the reference is *not* missing from the
dataset.

*Corrected 2026-12-10, same day.* This paragraph first said the linked-ear reference came "from the
publication, not from the dataset, and a reader cannot recover it from the files". **All three
clauses were wrong.** `README.md` at the dataset root states it: *"Ag/AgCl electrodes with
linked-ear reference, 250 Hz"*, and it lists the 19 channel names there too.

The defect was the inference, not the measurement: the check looked in `_eeg.json`, found nothing,
and concluded about *the dataset*. What is true is narrower and still worth knowing — **the
reference is documented in prose and not in the machine-readable sidecar**, so `read_recordings`
returns `None` for it and no reader can pick it up without a human reading `README.md`. That is a
gap in the dataset's BIDS metadata, not a gap in the dataset.

### Found, and not previously recorded

- **The events table holds two rows per question**, one dotted (`0.6-1.5`, carrying the label, the
  `outcome` and the `response_time`) and one underscored (`0_6_1_5`, carrying none), plus four
  session markers. So `difficulty_range` is `n/a` on **74 of 144** non-annotation rows, uniformly
  in all 18. What each row marks is **`Q-009`**, and until it is answered an epoch cannot be cut.
- **Grouping by `trial_type` yields 14 apparent classes, not seven**, because every band is spelled
  both ways. The label lives in `difficulty_range`. This is a worse trap than the eight-levels one,
  because 14 classes look deliberate.
- **Seven of the 70 questions per participant are tutorial items** (`istutorial = true`, 63
  `false`), the same split in all 18 — and measured 2026-12-10, they are **one per band**, so the
  ten per band are **nine real questions and one tutorial**. Against a binding constraint of *ten
  per band*, whether they count is **`Q-010`**; if they do not, this dataset's constraint is **nine
  per band and 63 trials per participant**, not ten and 70.
- `participants.tsv` carries an undocumented **`data_quality_overall`** column, `pass` for the 18
  released and `fail` for the two excluded.
- The data contains a typo this project should not silently correct: `started_tutorial_artihmetic`.

---

## The events table, measured in full, 2026-12-10

Added after the first walk, from the dataset's own `task-arithmetic_events.json` and `README.md` —
both of which were on disk and neither of which had been read when `Q-009`, `Q-010` and `Q-011` were
opened. **Two of the three are answered by the dataset itself.** They are left open regardless,
because closing a scientific question is the owner's.

### The two rows of one question: stimulus, then response

The BIDS column dictionary describes the dotted `trial_type` as *"Arithmetic trial with
difficulty_range=…"* and the underscored one only as *"Task marker"*. The arithmetic closes what the
prose leaves vague:

| Measured | Result |
| --- | --- |
| `onset(underscored) + response_time == onset(dotted)` | **1,260 pairs, largest disagreement 0.000000000 s, zero failures** |
| Does the band of the pair agree? | **0 mismatches in 1,260 pairs** |

So the **underscored row is when the question appeared** and the **dotted row is when the
participant answered** — `response_time` later, to the full printed precision, in every pair of
every participant. The dotted row carries `difficulty_range`, `outcome`, `response_accuracy`,
`istutorial` and a nominal `duration` of 6 s; the underscored row carries `response_time` and
nothing else.

> **Corrected 2026-12-10, later the same day, and this is the correction that matters most on this
> sheet.** The underscored row is **not** when the question appeared. It is **the input box
> appearing, six seconds after the question**, and the question's own onset is **marked by nothing**.
> `response_time` is accordingly **typing time, not reaction time**. The identity measured above is
> real; the inference drawn from it was wrong. See *What the upstream source code settles* below.

**The consequence is a trap, and it is the expensive kind.** The row that carries the label is *not*
the row an epoch should be anchored to. A 6-second window from the dotted row's onset begins at the
moment the answer was given, so it covers the period *after* the arithmetic rather than during it —
and nothing looks wrong: the label is present, the duration is 6 s, a number comes out. `Q-009` is
where the anchoring rule gets decided.

### The tutorial items: one per band

| Per band | `sub-001` | `sub-003` | `sub-008` |
| --- | --- | --- | --- |
| total | 10 | 10 | 10 |
| `istutorial = true` | 1 | 1 | 1 |
| **real questions** | **9** | **9** | **9** |

The README's *"70 questions, 10 at each difficulty level"* **counts the tutorial item**. They sit
inside the block bracketed by `started_tutorial_artihmetic` and `finished_tutorial_arithmetic`, so
the dataset separates them itself. `Q-010` decides whether they count.

### The baseline: in the protocol, not in the data

`README.md`: *"Baseline for 60 seconds and then 70 questions, 10 at each difficulty level presented
for 6 seconds each."* So the 60-second rest block **exists**. It is not labelled anywhere — not as a
`difficulty_range` value, and not as a `trial_type` level in the sidecar's own list.

It falls between `started_tutorial_artihmetic` and the first tutorial item, and that interval is
**not 60 seconds**: measured across the 18 it runs from **67.1 s** (`sub-012`) to **96.9 s**
(`sub-013`). So 60 seconds of baseline are in there and **the file does not say from where**.
Selecting it would mean choosing the window oneself. `Q-011` is where that gets decided, and it is
the one of the three that probably needs the authors or the conversion code.

### Two anomalies worth naming

- **`sub-006` and `sub-008` carry a second `started_arithmetic`**, after their
  `finished_arithmetic` and with no trials following it (818.3 s and 1535.6 s). That is the 145th
  row those two have and the other 16 do not.
- **`sub-008` is an outlier on two axes at once**: 1,331 s of task against `sub-001`'s 538, and
  2,897 dropped samples against 236. `data_quality_overall` says `pass` for all 18, so **the
  dataset's own QC column will not filter anything** — whatever `Q-007` decides has to decide it
  alone.

  *`Q-007` decided, 2026-12-22, and it did not exclude this participant.* Option B rejects **epochs**
  and no participant: above 35 dropped samples in the window, or above 100 µV RMS over the 19 EEG
  channels. On this dataset that is **13 trials of 1,260**, of which **one** is `sub-008`'s, so it
  keeps 69 of its 70. The referent's participant-level QC — the stage that *would* judge a
  participant — is **not adopted and has never been measured here**.

### Where these came from

`task-arithmetic_events.json` and `README.md`, at the dataset root, versioned in the manifest and on
disk since the download. **Nobody had read either when the three questions were opened** — the walk
went straight to the TSVs through the readers. A dataset's own column dictionary is the first thing
to read and it was the last.

## What the upstream source code settles, 2026-12-10

`README.md` at the dataset root links the repository that produced this dataset. That link was
followed for the first time on the evening of 2026-12-10, and **it is part of the dataset**: it holds
the program that ran the experiment, and it links a second repository holding the authors' analysis
pipeline.

| Source | What it is | Licence |
| --- | --- | --- |
| `LMBooth/QT-arithmetic_study` | The PyQt5 experiment runner, the BIDS conversion package, and a README stating the timing | CC-BY-4.0 |
| `LMBooth/Arithmetic_Workload_Estimation` | The feature-extraction and workload-estimation pipeline, with checked-in run profiles | read 2026-12-10 |

**Nothing was downloaded into `data/`.** Reading a provider's source repository is not acquisition:
no `ADR-0003` approval was needed and none was used.

### The protocol, as a timeline

From `Arithmetic_Difficulty/mainExperiment.py`, with every marker it emits:

| t | Event | Marker |
| --- | --- | --- |
| `t0` | Tutorial begins | `Started tutorial artihmetic` |
| `t0` → `t0+60` | **Fixation `x`. This is the baseline.** | none |
| `t0+60` | First tutorial question appears | **none** |
| `t0+66` | Input box appears | `qmin-qmax` → the **underscored** row |
| `+ response_time` | Answer confirmed | `qmin-qmax Correct\|Wrong tutorial` → the **dotted** row |
| `+0.5 s` | Next question appears | none |
| … | 7 tutorial items, one per band | |
| | Tutorial ends | `Finished tutorial Arithmetic` |
| `t1` | Experimenter-paced pause, then the experiment begins | `Started arithmetic` |
| `t1+1` | First experiment question appears | none |
| … | 63 items, nine per band | |
| | Experiment ends | `Finished Arithmetic` |

### Three timing identities, measured against the program's constants

| Measured on all 18 | The code says | Result |
| --- | --- | --- |
| `started_tutorial_artihmetic` → first cue | 60,000 + 6,000 ms | **65.995 – 66.028 s**, median 66.011 |
| `started_arithmetic` → first cue | 1,000 + 6,000 ms | **6.994 – 7.020 s**, median 7.004 |
| answer → next cue, inside a block | 500 + 6,000 ms | **6.486 – 6.528 s**, median 6.505, n = 1,224, **zero outside 6.4–6.6** |

Worst disagreement across the three: **28 ms**. The script is in the logbook entry of
2026-12-10T2228, which also carries the `response_time` figures: minimum **0.282 s** over 1,260
trials, and **279 of 1,260 ≥ 6 s**, to a maximum of **62.8 s**.

### The three windows, in the authors' own vocabulary

`analysis_pipeline/build_trial_table.py`: `cue_onset_s` is the underscored row,
`calc_start_s = cue_onset_s − 6.0`, `calc_end_s = cue_onset_s`, `answer_end_s` is the dotted row.
`--trial-duration` defaults to 6.0, *"the calculation window duration in seconds before each cue
marker"*, and the default profile epochs `calc_fixed` at `fixed_window_s: 6.0`. **The arithmetic is
the six seconds before the cue**, and the alternative profile cuts 3 s windows at 50 % overlap over
the same span.

Their defaults also count the trials: `--expected-total-trials 70`, `--expected-main-trials 63`,
`--expected-tutorial-trials 7`. **One tutorial item per band is the design**, and
`stage5_build_fused_table.py`'s `--include-tutorial` — off by default, **on in the shipped
profile** — says the reference configuration trains on all **70**.

### One thing to carry into any comparison

The pipeline's README targets `ds007262` **v1.0.6**; the copy on this disk is **v1.1.0**. And the
publication was **not** re-read for this section, so none of it establishes how the published
**0.269** was obtained — only what the authors' checked-in default profile does.

***Measured 2026-12-30, and this is no longer a footnote.*** *The copy on this disk is v1.1.0* **by
its bytes** *and not by its DOI string:* `sub-001`*'s* `.eeg` *is* `sha256 e07c82e1…`, *which is the
v1.1.0 annex key exactly, against* `dbeabc72…` *for v1.0.6. The two snapshots differ in* **38 files
over 42 commits** — *every participant's* `.eeg` **and** `events.tsv`. `events.tsv` *gained one
column,* `response_time`, *appended;* `sub-001` *has* **304 rows in both** *and the other eleven
columns are unchanged, so nothing this project epochs or labels moved. The* `.eeg` *files are the
reason the version matters, and the dataset's own* `CHANGES` *says why:* **"in v1.0.6 and earlier the
EEG channels were inadvertently scaled by 10⁶ during XDF→BIDS conversion and weren't true
microvolts"**, *corrected in v1.1.0, with* **"anyone who used EEG amplitudes from an earlier version
should re-download"**. *This project holds the corrected release. The referent's published figure
does not, which is now recorded against the third floor in*
[`../validation-protocol.md`](../validation-protocol.md) *and in* `Q-019`*'s correction.*

***And the factor is measured, 2026-12-30, on all 18.*** *With the owner's authorisation v1.0.6 was
downloaded to a scratch directory — nothing entered Git, every file verified against its own*
`SHA256E` *annex key, the EEG deleted afterwards and the 18 digests kept in*
[`../../logbook/2026-12/2026-12-30T1345-the-factor-is-measured.md`](../../logbook/2026-12/2026-12-30T1345-the-factor-is-measured.md).
*Dividing one version by the other, channel by channel:* **channels 1-19, the EEG, differ by exactly
1e6** *(999999.94 to 1000000.06, median 1000000 — the spread is* `float32` *precision), and*
**channels 20-24,** `D1`-`D5`, *are* **bit-identical** — *the dataset's own "ECG/auxiliary channels
were unaffected", checked rather than quoted. The same figures for all 18 participants. The* `.vhdr`
*is not among the 38 differing files, so one header reads both versions.*

### And one open question this created

`stage4_extract_features.py` normalises features against a per-participant baseline whose window is
`[first started_arithmetic − 60 s, first started_arithmetic)` — **not** the protocol's fixation.
Measured here, the two windows are **disjoint in all 18 participants**, and the upstream one reaches
**40.25 – 58.28 s** back into the tutorial block. That is **`Q-012`**, and it is a choice this
project has to make rather than a defect anyone has confirmed.
