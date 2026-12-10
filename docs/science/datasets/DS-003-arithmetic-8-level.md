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
| Group-holdout (leave-2-participants-out × 5 → 15 folds, seed 42) | **0.269** | **C-1, unseen participant** |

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
  2. The figure to beat is **0.269, group-holdout**. Never 0.321 (pooled-stratified, the split
     `C-1` forbids) and never 0.382 (within-participant). All three are recorded in `Q-004` with
     their protocols so that the wrong one cannot be cited by accident.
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
under the split `C-1` actually requires: **0.269 mean best-balanced accuracy, group-holdout.**

---

## Measured against the real copy, 2026-12-10

The dataset was downloaded on 2026-12-10 under the owner's `ADR-0003` approval — **EEG only**, no
`sourcedata/`, no `pupil/`, no `ecg/`: 135 files, 397,328,122 bytes, every `sha256` verified
(`python -m neuroprofile.data.checksums data/manifests/DS-003-arithmetic-8-level.yaml`).

**Nothing above this line was edited.** What follows is what the files say, so that the two can be
compared.

### Confirmed

| Claim above | Measured |
| --- | --- |
| 20 recorded, 18 released, `sub-002` and `sub-017` excluded and still in the table | `participants.tsv` has 20 rows, `analysis_included` is `true`/`false` lowercase, and the two excluded have **no data directories at all** |
| 250 Hz | `SamplingFrequency: 250.0`, identical in all 18 |
| 19 EEG channels, not 24 | `channels.tsv` holds **24 rows typed EEG × 19, ECG × 1, MISC × 4**. The EEG names are the 10-20 set `Fp1 … O2`; the other five are `D1`–`D5`. **The 24 and the 19 are the same recording counted two ways**, and `_eeg.json` says so itself: `EEGChannelCount: 19`, `ECGChannelCount: 1`, `MISCChannelCount: 4` |
| Seven Q-value bands, ten questions each, not eight | Exactly seven, exactly ten each, in all 18. The ranges are `0.6-1.5`, `1.5-2.4`, `2.4-3.3`, `3.3-4.2`, `4.2-5.1`, `5.1-6.0`, `6.0-6.9` |
| One session per participant | No `ses-` directory; the session level is absent, as BIDS allows |
| Dropouts annotated in a `UoHDataOffsetStream` | Confirmed. `marker_stream` carries it on `trial_type: dropped_samples` rows — **18,543 samples across the cohort**, from 236 (`sub-001`) to 2,897 (`sub-008`) |

### Contradicted, and left to `Q-011`

**This datasheet says `baseline` is the eighth value of `difficulty_range`. It is not.** No events
file of any of the 18 participants carries that value; the seven bands are the only values present.
The seven-plus-baseline reading of the *8-level* name loses its basis, and whether this release
carries a baseline block at all is now **`Q-011`**.

### Not in the data at all

**`EEGReference` is absent from every `_eeg.json`.** This datasheet's linked-ear reference comes
from the publication, not from the dataset, and a reader cannot recover it from the files. Recorded
rather than removed, because the claim may well be right — it is its *provenance* that was wrong
here.

### Found, and not previously recorded

- **The events table holds two rows per question**, one dotted (`0.6-1.5`, carrying the label, the
  `outcome` and the `response_time`) and one underscored (`0_6_1_5`, carrying none), plus four
  session markers. So `difficulty_range` is `n/a` on **74 of 144** non-annotation rows, uniformly
  in all 18. What each row marks is **`Q-009`**, and until it is answered an epoch cannot be cut.
- **Grouping by `trial_type` yields 14 apparent classes, not seven**, because every band is spelled
  both ways. The label lives in `difficulty_range`. This is a worse trap than the eight-levels one,
  because 14 classes look deliberate.
- **Seven of the 70 questions per participant are tutorial items** (`istutorial = true`, 63
  `false`), the same split in all 18. Against a binding constraint of *ten per band*, whether they
  count is **`Q-010`**.
- `participants.tsv` carries an undocumented **`data_quality_overall`** column, `pass` for the 18
  released and `fail` for the two excluded.
- The data contains a typo this project should not silently correct: `started_tutorial_artihmetic`.
