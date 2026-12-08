---
id: DS-002
dataset: neuroergonomic-2021
status: reviewed
reviewed: 2026-12-08
reviewer: agent
---

# DS-002 — Neuroergonomic 2021 (MATB-II, passive BCI)

> **How this sheet was made.** Everything marked *verified* was read on **2026-12-08** from the
> dataset's own BIDS metadata — `dataset_description.json` and `README.md` — fetched with
> `gh api /repos/nemarDatasets/nm000206/contents/<file>`. The publication was **not** read; where a
> claim would depend on it, this sheet says so instead of borrowing it.

## Identity

- **Source and version:** NEMAR `nm000206`, DOI `10.82901/nemar.nm000206`. *Verified.*
- **This is a derivative, not the original release.** `DatasetType: derivative`, `GeneratedBy:
  moabb 1.5.0` ("Mother of All BCI Benchmarks"), `SourceDatasets` pointing at
  `https://doi.org/10.5281/zenodo.6874128`. *Verified.* **What is reviewed here is MOABB's
  conversion of the data, not what the authors released.** That distinction governs several facts
  below.
- **Publication:** Hinss, Jahanpour, Somon, Pluchon, Dehais and Roy (2023), *Open multi-session and
  multi-task EEG cognitive dataset for passive brain-computer interface applications*, Scientific
  Data 10, 85, `https://doi.org/10.1038/s41597-022-01898-y`. *Verified as the citation the dataset
  itself requests.* **Read in full on 2026-12-08** from the open-access copy in PubMed Central
  (`PMC9918545`); nature.com itself answers automated requests with a login redirect. It is
  **peer-reviewed**, and it is a dataset descriptor — a paper whose purpose is to describe this
  data, which neither of the other two candidates has. The original release is named **COG-BCI**
  and is hosted on **Zenodo**; what `DS-002` points at is a MOABB conversion of part of it. See
  *What the publication adds* below.
- **Ethics:** Comité d'Éthique de la Recherche, Université de Toulouse, CER 2021-342. *Verified.*
- **Funding:** ERASMUS; ANITI, Toulouse. *Verified.*
- **Size:** **not verified.** `ADR-0003` records 1.22 GB from the specification; nothing about size
  was read in this review.

## Licence and permitted use

- **Licence:** `CC-BY-SA-4.0`, exactly as the `License` field states. *Verified.*
- **Where it was read:** `dataset_description.json` of `nemarDatasets/nm000206`, read 2026-12-08.
- **Does it permit the use intended here?** Research use and derived work, yes, with two
  obligations the CC0 candidates do not impose:
  1. **Attribution** is required.
  2. **Share-alike.** An *adapted* version of this dataset, if published, must be published under
     CC-BY-SA-4.0 or a compatible licence.
  Whether a trained model counts as an adaptation of the dataset is a legal question this sheet does
  not answer and an agent must not answer. It is flagged because the answer binds what the project
  may publish, and because mixing this dataset with the CC0 ones into a single derived artefact
  propagates the obligation to the mixture.
- **Redistribution:** permitted with attribution and share-alike. This project does not redistribute
  data regardless (ADR-0003).

## Participants and recordings

*All verified from the README of the derivative.*

- 15 subjects, healthy, mean age 23.9.
- **Sessions per subject: 2.**
- EEG: **62 channels**, all typed `eeg`, at **500 Hz**, montage `standard_1020`, reference **Fpz**,
  active Ag/AgCl, ActiCHamp (Brain Products). Auxiliary: ECG. Line frequency 50 Hz, impedance
  threshold 25 kΩ. The full channel list is in the README and runs AF3…TP8.
- File format: `.set`.

## What the publication adds (read 2026-12-08)

Everything in this section is quoted or computed from Hinss *et al.* (2023) via `PMC9918545`.

**The derivative is a small slice of the release.** The study ran **3 sessions spaced one week
apart**, with **four tasks** — N-back, MATB-II, PVT and an arrow-based Eriksen flanker — plus two
resting-state periods per session (one at the start, one at the end; each two minutes, one eyes
open and one eyes closed). Quoted: *"The experiment was conducted over 3 sessions spaced one week
apart during which participants had to perform 4 different tasks."* The MOABB derivative exposes
**MATB-II and resting state only, for 2 of the 3 sessions, for 15 of the 29 participants.**

This settles the session discrepancy from the other direction than the count did: the three in the
literature are real and belong to the original release; the derivative drops one. **One week apart
is a strong interval for a session-transfer claim** — far stronger than two runs on the same day —
which raises what C-2 is worth here, and makes the dropped session a real loss.

**There is a subjective workload label, and it is not in the derivative.** The **Rating Scale
Mental Effort (RSME)** was administered after *every* task: *"the tasks, which were presented twice
in a pseudorandom order followed systematically by a Rating Scale Mental Effort (RSME)."* It is a
150 mm line with nine anchors from *"0 = absolutely no effort"* to *"130 = extreme effort"*, chosen
over NASA-TLX for brevity. The **Karolinska Sleepiness Scale** was also collected at three points
per session.

So `Q-002`'s statement that no candidate has a self-report label is **wrong about the original
release of this one**. It remains true of the derivative, where no questionnaire field was found.

**And the RSME drifts across sessions at constant difficulty**: *"RSME scores were dependent on both
session and difficulty... Across sessions, RSME scores decreased, while increasing difficulty was
reflected in higher scores."* That is a measured reason why a session-wise claim matters rather than
a theoretical one: the same nominal difficulty does not feel the same in week three as in week one.

**The published baseline — and why it is not a baseline for our C-1.** The paper classifies three
workload levels with a Riemannian Minimum Distance to Mean classifier on 10-channel covariances
(F3, Fz, F4, FCz, C3, C4, CPz, P3, Pz, P4), 5-second non-overlapping epochs downsampled to 250 Hz,
theta or alpha band, automatic channel rejection with interpolation, full-rank average reference and
ICA with ICLabel rejection of eye, muscle and heart components above 90% confidence.

| Result | Value |
| --- | --- |
| MATB-II, 3 classes | **69.40% (±12.50%)** |
| N-back, 3 classes | 64.97% (±12.99%) |
| Alpha band | 68.41% (±12.37%) |
| Theta band | 65.97% (±13.37%) |
| Upper limit of the 95% CI for a 33% chance level | **41.7%** |

The split: *"The data were then divided into training and testing sets using a 5-fold
cross-validation procedure."* Nothing groups it by participant or by session, and the accuracy is
then analysed per participant (`F(1,28)`, i.e. 29 − 1). **So this is a within-participant estimate
over epochs, which is the split our own C-1 forbids.**

That makes 69.40% unusable as the number to beat under `Q-004`. Citing it against a
cross-participant result would flatter ours by construction — in the wrong direction, since a
within-participant score is normally the higher one. The honest use of this figure is as a
**within-participant reference**, labelled as such, and `DS-003`'s publication gives the measured
size of that gap.

Two further caveats the authors raise themselves:

- **Alpha moved the wrong way.** *"While the alpha power was sensitive to changes in mental
  workload the results diverge from the traditionally seen decrease in alpha power with increasing
  difficulty. The opposite effect was observed here."* A dataset whose alpha effect inverts the
  literature is a poor place to validate an alpha-based feature.
- **Accuracy itself varied by session** — highest in session 2 (70.30%), lowest in session 1
  (64.30%) — so even the classifier's performance is session-dependent.

### Two inconsistencies found in the metadata, recorded rather than smoothed over

1. **Gender distribution does not match the participant count — RESOLVED 2026-12-08 by the
   publication, and no number was wrong.** The README states `female=11, male=18` for a dataset of
   15 subjects, and eleven plus eighteen is twenty-nine. This sheet said *"one of those three
   numbers is wrong and this review cannot say which."*

   None of them is wrong. The paper reads: *"Due to participant dropout and technical issues with
   the data collection, a total of 29 participants were included in the final experimental setup.
   Participants (11 Female, 18 Male) were on average 23.9 (Std. 3.20) y.o."* — 35 recruited, **29
   retained**, 11 F + 18 M = 29.

   So `female=11, male=18` is the **original study's** demographic, correct for 29 participants,
   and the MOABB derivative carried its parent's metadata while exposing only 15 subjects. The
   defect is not an arithmetic error; it is a **derivative inheriting a field that no longer
   describes it**, which is a more interesting failure and a more dangerous one, because every
   number on that page is individually plausible.

   The conclusion this sheet drew still stands and is now better founded: lower confidence in the
   other auto-generated numbers on that page, because at least one of them describes a different
   dataset. The demographics of the 15 participants actually exposed here are **unknown**.
2. **Sessions: settled at 2 on 2026-12-08, by counting.** ~~2 here, 3 in the wider literature.~~
   The subject directories of the dataset were listed one by one — `gh api
   /repos/nemarDatasets/nm000206/contents/sub-<n>` for n = 1..15 — and **every one of the 15
   participants holds exactly `ses-1` and `ses-2`**. No recording was downloaded; only directory
   names were read, which is why this did not need the owner's approval under ADR-0003.

   So the derivative really does expose two sessions, the three in the wider literature belong to
   the original Zenodo release, and the specification was right. The paragraph below is kept as the
   record of what the discrepancy looked like before it was resolved.

   *Before resolution:* **2 here, 3 in the wider literature — and the project's own specification
   says 2.**
   The README of this derivative says two sessions per subject. The competition built on this data
   and the secondary literature describe three. The project specification, read on 2026-12-08, says
   *"dos sesiones por participante"*, so **two independent documents this project relies on agree
   on two**, and the discrepancy is narrower than it first looked: most likely the MOABB conversion
   exposes a subset, and the specification was written from the NEMAR page. It is still **not**
   confirmed against the files. **Anyone making a session-wise split claim must count the sessions
   in the data first**, because two is the number that makes such a claim barely possible and three
   is the number that makes it reasonable.

### What the conversion leaves out

The README is explicit: *"The MOABB loader provides resting state and MATB conditions only."* The
source is a **multi-task** dataset; this derivative is not. Any statement about the other tasks
would be about a dataset this project has not reviewed.

## Tasks and conditions

*Verified.*

- Paradigm `rstate`, 4 classes.
- **MATB-II** (NASA's Multi-Attribute Task Battery II) at **three experimenter-set difficulty
  levels** — easy, medium, difficult — plus resting state.
- Event codes: `rs=1`, `easy=2`, `medium=3`, `diff=4`.
- Trial interval `[0, 2]` s.
- Feedback to the participant: none.

Difficulty here is **set by the experimenter**, not adapted to the participant. That is the sharpest
difference from `DS-001` and it makes this the cleaner dataset for a demand-driven claim.

**But the publication says *how* the levels differ, and it introduces a confound this sheet did not
record (added 2026-12-08).** The three levels are not the same task at three intensities. They are
**different combinations of subtasks**:

| Level | Subtasks active |
| --- | --- |
| Easy | system monitoring (SYSMON) + tracking (TRACK) |
| Medium | SYSMON + TRACK + resource management (RESMAN) |
| Difficult | SYSMON + TRACK + RESMAN + communications (COMM), **and TRACK made harder** |

Quoted: *"For the easy condition, participants only engaged in the system monitoring and the
tracking tasks. For the medium condition, participants engaged in both tasks as well as the
resource management task. For the difficult condition, the communications task was added, as well
as the tracking task was made more difficult."* Three independent runs of 5 minutes each.

So a classifier separating easy / medium / difficult may be detecting **which subtasks are
present** — different motor demands, and in the difficult condition an auditory channel that is
absent from the other two — rather than workload. **The paper's own authors raise exactly this**,
when explaining why MATB-II scored higher than the N-back: *"A higher accuracy was reached on the
MATB-II data, which may be the result of an increased activity of the sensory-motor areas depending
on task difficulty. In the N-back task, it is expected, that all conditions result in the same
amount of motor activity."*

This does not disqualify the dataset. It disqualifies the unqualified sentence "the model detects
workload" on this data, and it means the N-back — **which is in the original release and not in
this derivative** — is the cleaner workload manipulation of the two.

## Labels

| Candidate label | Field in the source | Type | Range | What a model trained on it may claim |
|---|---|---|---|---|
| Task difficulty | event code | `condition` | `easy` / `medium` / `diff` | That it discriminates **three experimenter-set difficulty levels of MATB-II** in 15 young adults on a 62-channel ActiCHamp. |
| Rest vs task | event code `rs` | `condition` | 2 | That it discriminates **resting state from MATB-II**. |

**No self-report label is present in this derivative.** The source publication is associated with
subjective workload measurement in the passive-BCI literature, but **no questionnaire field was
found in the metadata read here**, and this sheet does not assume one exists. If a subjective rating
is needed, the original Zenodo release must be reviewed as a separate datasheet.

**What a model trained here may never claim:** that it measures workload. Three ordered difficulty
levels are three levels of *demand*. The canon's rule stands — an inference is not a measurement —
and `Q-002` is explicit that a `condition` label cannot stand in for a `self-report` one.

## Behavioural and physiological measures available

ECG as an auxiliary channel. *Verified.* No behavioural performance fields were found in the
metadata read here; MATB-II produces performance measures natively, so their absence is more likely
a property of this conversion than of the experiment. Not established.

## Quality and known limitations

- **15 participants is small.** Any single train/test split over 15 people is high-variance, which
  makes leave-one-participant-out the only honest protocol and makes the uncertainty across
  participants (`Q-005`) the headline number rather than a footnote.
- `DatasetType: derivative`: the conversion is an additional link in the chain between the
  electrode and any claim. Its code is public (`moabb` 1.5.0), which is the only reason this is
  tolerable.
- Trial interval `[0, 2]` s means epochs are **two seconds long and adjacent within a block**, so
  neighbouring epochs are strongly dependent.
- The two inconsistencies above.

## Risks for this project

1. **Leakage, two kinds.** Epochs within a block are adjacent in time; blocks within a session
   share electrode placement and impedance. A split must be **by participant**. A session-wise
   claim is possible here and only here among the three candidates, on the two sessions counted
   above — but with two units it yields exactly two folds, so C-2 of the validation protocol
   requires both directions to be reported rather than averaged.
2. **Share-alike contaminates downstream artefacts.** If this dataset is combined with the CC0
   candidates in a published derived dataset, the obligation travels. Keeping it in a separate
   experiment is the cheap way to avoid the question entirely.
3. **The derivative is most likely the dataset the owner meant, but the raw release is not it.**
   The specification names "Neuroergonomic 2021 — NEMAR" with 15 participants, 62 channels, two
   sessions, resting state and three MATB-II difficulty levels, 1.22 GB, CC-BY-SA-4.0. Every one of
   those matches this derivative, including the two sessions and the share-alike licence. The raw
   Zenodo release is a different, larger, multi-task dataset by the same authors, and adopting it
   instead would be a change of dataset, not an upgrade of this one.
4. **Device transfer.** 62-channel ActiCHamp at 500 Hz against `DS-003`'s 19-channel mobile system
   at 250 Hz is the cross-device question (`Q-006`) in its starkest form.

## Decision

- **Verdict:** **OUT — this artefact is rejected.** The MOABB derivative `nm000206` that this sheet
  describes will not be ingested. **The study behind it is adopted instead, through its original
  release**, which is a different artefact and needs its own datasheet: see below.
- **Decided by:** the owner, **2026-12-08**, on the agent's recommendation. The recommendation was
  the agent's; the decision is the owner's.
- **Reason.** Reading the publication made the derivative's cost visible, and it is not a version
  behind the original — it is a fraction of it:

  | | This derivative | Original COG-BCI release |
  | --- | --- | --- |
  | Participants | 15 | **29** |
  | Sessions | 2 | **3, one week apart** |
  | Tasks | MATB-II | **4** (N-back, MATB-II, PVT, flanker) |
  | Subjective label | none found | **RSME after every task** |

  Four reasons to take the original, in order of weight:

  1. **The N-back is in the original and not here, and it is the clean manipulation.** The three
     MATB-II levels are three different *combinations of subtasks*, so a classifier separating them
     may be detecting which subtasks are active. The N-back holds the visual stimulus and the motor
     response constant — and the paper's own authors invoke exactly this to explain why MATB-II
     outscored it. If the sentence "the model detects workload" is to be defensible anywhere in
     this portfolio, it is on the N-back.
  2. **Three sessions one week apart makes `C-2` a real claim.** Two runs give two folds, which is
     a gesture; three sessions separated by weeks carry genuine drift in impedance, placement and
     familiarity.
  3. **The RSME is the only route in the whole portfolio to a perceived-load label** — and the paper
     measures it *falling* across sessions at constant difficulty, which is an empirical argument
     for `C-2` rather than a theoretical one.
  4. Nearly twice the participants.

- **What this verdict obliges.** Adopting the original release is **a change of dataset, not an
  upgrade of this one**, and this repository's own rule applies without exception: *a dataset with
  no datasheet is not a candidate, it is a rumour.* So:
  - **`DS-004` must be written for the original COG-BCI release on Zenodo before any ingestion of
    it**, following `_template.md`, with its own licence, label, acquisition and risk review.
  - The owner's approval to **download** is separate again (`ADR-0003`) and has not been given.
  - Until `DS-004` exists, the decision recorded here is a decision about direction. Nothing may be
    ingested on the strength of it.
- **Subset selected:** none, and none will be — this artefact is out. The subset question moves to
  `DS-004`.
- **Conditions that travel to `DS-004`**, recorded here because they were established by reading
  this publication:
  1. **Share-alike propagates.** CC-BY-SA-4.0 obligations travel into any published derived
     dataset. Derived artefacts live in a separate, clearly licensed tree from the first write, and
     no published feature table ever mixes this data with the CC0 candidates.
  2. **No alpha-based claim is validated on this data.** Its alpha effect runs *opposite* to the
     literature and the authors say so: *"the results diverge from the traditionally seen decrease
     in alpha power with increasing difficulty. The opposite effect was observed here."*
  3. The MATB-II levels are reported as **subtask composition**, never as intensity.
  4. The 29-participant demographics are in the paper. The demographics of the 15 exposed here were
     never established and now never need to be.

### What this sheet recommends the owner weigh

In favour: experimenter-set difficulty, three ordered levels, a real operational task, a published
peer-reviewed description, and a size that makes it the only candidate one can iterate on quickly.
Against: 15 participants, a share-alike licence that constrains publication, a derivative that
exposes only part of the original release, and metadata that contradicts itself on demographics.
Its session count **is** settled at two, counted on 2026-12-08 — which makes it the only candidate
that can support a session-wise claim at all, and a weak one, because two sessions give two folds.
