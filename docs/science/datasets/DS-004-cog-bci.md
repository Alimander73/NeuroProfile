---
id: DS-004
dataset: cog-bci
status: reviewed
reviewed: 2026-12-10
reviewer: agent
---

# DS-004 — COG-BCI database (multi-session, multi-task)

> **How this sheet was made.** Three sources were read on **2026-12-10**, and every statement below
> names which one it comes from:
>
> 1. **The Zenodo record**, through the REST API (`https://zenodo.org/api/records/7413650`) and its
>    landing page. This is where the licence, the version, the DOIs and every file size and
>    checksum come from.
> 2. **The provider's own documentation file, `COG-BCI_info.pdf`** (8 pages, 223,785 bytes). It was
>    fetched from the record and its **md5 matches the one the record publishes**,
>    `cecae8707280dc2251b8ca6c48a7302d`, so what is quoted from it is the provider's text and not a
>    copy of unknown provenance. It is documentation; **no recording was fetched** and `ADR-0003`'s
>    download approval is untouched by this review.
> 3. **The descriptor publication**: Hinss, Jahanpour, Somon, Pluchon, Dehais and Roy (2023), *Open
>    multi-session and multi-task EEG cognitive dataset for passive brain-computer interface
>    applications*, **Scientific Data 10, 85**, `https://doi.org/10.1038/s41597-022-01898-y`, read
>    in full through the open-access copy `PMC9918545`.
>
> This is the first candidate in the portfolio reviewed against **three** independent documents.
> That is not a luxury: they disagree with each other in six places, and the disagreements are
> recorded rather than averaged.
>
> **Nothing here was downloaded, counted or verified in the recordings.** Every figure that would
> require opening a `.set` file is marked *not stated* or *unknown*, including ones that look as if
> they must be written down somewhere.

## Identity

- **Source:** Zenodo, record **7413650**. *Verified from the API.*
- **This version:** **version 4**, DOI **`10.5281/zenodo.7413650`**. Published 2022-12-08, last
  modified **2024-07-15**. *Verified.*
- **The DOI the publication cites is a different kind of DOI.** The paper, and the `SourceDatasets`
  field of the MOABB derivative behind [`DS-002`](DS-002-neuroergonomic-2021.md), both name
  **`10.5281/zenodo.6874128`**. The API says what that is: `conceptdoi`, the **all-versions** DOI,
  whose record id `6874128` is this record's `conceptrecid` and `links.parent`. A concept DOI
  resolves to **whatever the latest version is on the day it is followed**. It named version 1 once
  and names version 4 today. *Verified.* See *Risks*, item 1 — this is the first trap and it is
  invisible, because following the published DOI always lands on a real page.
- **Authors:** Marcel F. Hinss, Emilie S. Jahanpour, Bertille Somon, Lou Pluchon, Frédéric Dehais,
  Raphaëlle N. Roy, all at ISAE-SUPAERO, Univ. Toulouse, France. *Verified.* No ORCID is recorded
  in the metadata.
- **Publication:** Hinss *et al.* (2023), Scientific Data 10:85 — **peer-reviewed, and a genuine
  dataset descriptor**, which is what a paper whose purpose is to describe this data is called.
  `DS-003` has a benchmark by one of its authors; `DS-001` has an abstract. This is the only
  candidate in the portfolio with a descriptor. *Verified.*
- **Ethics:** Comité d'Éthique de la Recherche, Université de Toulouse, **CER 2021-342**, covering
  *"the data collection and subsequent distribution"*. *Verified in both the record's notes and the
  paper.*
- **Funding:** ERASMUS programme; ANITI, Toulouse. *Verified from the paper.*
- **Keywords the provider gives:** EEG, Passive BCI, PVT, N-back, MATB, Flanker. *Verified.*
- **Size: 31,688,139,520 bytes across 34 files**, summed from the record's own `files` array; the
  landing page rounds it to 31.7 GB. The 29 per-participant archives alone are 31,687,882,305
  bytes, so **the subject data is 1.0 to 1.1 GB per participant**. *Verified and computed, not read
  off a summary.* That is **16 times `DS-003`** and 26 times the derivative `DS-002` describes.
- **Related identifiers:** none recorded. The record does not link its own descriptor paper.
  *Verified.*

### What version 4 changed, and why that is not a footnote

The record's description says it in two bolded sentences: **version 4 corrected an electrode name
mismatch**, with an apology, and the RSME and KSS answers are supplied as two separate `.txt`
files. *Verified from the record.*

**No changelog says which electrodes, in which versions, or for which participants.** The paper
predates the fix and never mentions it. So an electrode-name defect is known to have existed, its
extent is unknown, and anything built from an earlier copy of this dataset carries it silently — a
channel-name error does not look like an error, it looks like a result from a different scalp
location.

## Licence and permitted use

- **Licence:** **`cc-by-4.0`** — Creative Commons Attribution 4.0 International, exactly as the
  record's `metadata.license` and landing page state. **Access right: open.** *Verified.*
- **Where it was read:** the Zenodo record `7413650`, API and landing page, read **2026-12-10**.
- **The paper does not state a dataset licence at all.** Its own CC BY 4.0 covers the article.
  *Verified.* So the provider's record is the only source for the terms, which is why the date
  above matters.
- **Does it permit the use intended here?** Yes, with **attribution** and nothing else. Research
  use, derived data and publication of derived data are permitted.
- **Redistribution:** permitted with attribution. This project does not redistribute data
  regardless (`ADR-0003`).

### The share-alike obligation `DS-002` handed to this sheet does not exist here

[`DS-002`](DS-002-neuroergonomic-2021.md)'s Decision passed four *"conditions that travel to
`DS-004`"*, and the first was: *"Share-alike propagates."* That was true of the artefact it
described — the MOABB derivative `nm000206` is published as **CC-BY-SA-4.0** — and it is **not true
of the original release**, which the provider publishes as **CC-BY-4.0**, attribution only.

So the derivative is licensed more restrictively than the source it was built from. Why is not this
sheet's question and is not answered here; what matters for this project is the consequence:
**taking the original rather than the derivative removes the share-alike obligation entirely**, and
with it the question `DS-002` flagged and declined to answer — whether a trained model counts as an
adaptation. Attribution remains required, in the repository and in anything published from it.

The other three conditions `DS-002` passed on **do** travel, because they are facts about the study
and not about the conversion: the alpha effect runs opposite to the literature, the MATB-II levels
are subtask composition and are reported as such, and the 29-participant demographics are in the
paper.

## Participants and recordings

- **35 recruited, 29 retained.** The paper attributes the loss to *"participant dropout and
  technical issues"* and **does not say which participants, or which issues**. *Verified from the
  paper.*
- **The six who were lost are not identifiable in the release.** Participants are renumbered **1 to
  29** with no gaps, so, unlike [`DS-003`](DS-003-arithmetic-8-level.md), the excluded ones are not
  sitting in a table waiting to be filtered out — **they are not in the record at all**. The
  opposite trap to `DS-003`'s, and the harder one: there is nothing to check against.
- **Demographics:** 11 female, 18 male; mean age 23.9 (SD 3.20); all but four were students; 14
  bachelor's and 13 master's degrees; handedness by the short-form Edinburgh Handedness Inventory,
  **2 left-handed**. Age range, and the education of the remaining two, are **not stated**.
  *Verified from the paper.* Whether any of this is released as a participants table is **unknown**
  — see *Data format*.
- **Sessions: 3 per participant, "spaced exactly one week apart"** (the info PDF's wording; the
  paper says *"spaced one week apart"*). Each session ran about two hours, the first often longer,
  with 65 to 80 minutes of task time. **Time of day is not stated.** *Verified.*
- **Whether all 29 participants have all 3 sessions and all 8 task recordings is not stated by any
  of the three documents.** The only record of an interruption is a free-text Notebook — see
  *Risks*, item 7.
- **EEG hardware:** 64 active Ag/AgCl electrodes (ActiCap, Brain Products) on an **ActiCHamp**
  amplifier, extended 10-20 placement, **500 Hz**, 24-bit, 0.05 µV resolution, **reference Fpz**,
  impedances below **25 kΩ** at the start, **no hardware filter applied at acquisition**. Ground:
  **not stated**. *Verified from both provider documents.*
- **ECG:** one electrode *"placed on the left fifth intercostal"*. The info PDF calls it *"electrode
  10 (named ECG in the dataset)"*; the paper says the **TP9** position was given up for it. Both
  statements are recorded; they are not obviously the same statement, and no document reconciles
  them. **No EOG is mentioned anywhere.**
- **Electrode positions were 3D-scanned, per participant and per session**, with a Structure sensor
  and the `get_chanlocs` plug-in, and *"documented in the chanlocs folder for each participant"*.
  *Verified.* This is unusually good provenance for a montage — and it means the montage is
  **measured separately in each session**, which is exactly the physical change `C-2` is about.
- **Synchronisation:** Lab Streaming Layer (LabRecorder). Stimuli in MATLAB 2021a with
  PsychToolbox-3. *Verified.*

### A channel count that no document states

- The amplifier carries **64** electrodes.
- **One of them is the ECG**, so **63** EEG channels is what the arithmetic implies.
- **Cz was not recorded for participants 1–9** — *"For participants 1-9, electrode Cz could not be
  recorded and therefore is not present in the dataset"* (info PDF; the paper says the same). So
  those nine have **62**.
- The MOABB derivative that [`DS-002`](DS-002-neuroergonomic-2021.md) describes reports **62**, and
  `ADR-0003`'s table records 62 for it.

**No source states the number of EEG channels in the released files**, and no full channel list is
published in any of the three documents. 64, 63 and 62 are each defensible readings, and they are
not the same dataset. A manifest for this release **counts the channels in the files**, per
participant, or it is quoting a number nobody wrote down.

### Cz is absent for nine of twenty-nine participants, and a split does not repair it

This is a per-participant difference in the **sensor set**, perfectly confounded with participant
identity for 9 of 29. It is worth stating precisely what that does and does not break:

- A `C-1` split keeps those participants out of training when they are tested. It does **not** make
  the feature vector mean the same thing for them, because the channel is simply missing.
- A model fitted on a channel set including Cz either **drops Cz for everyone** (losing a central
  channel for the sake of nine people), **interpolates it for nine people** (manufacturing a channel
  that was never recorded, in a way that is a function of which participant it is), or **splits the
  cohort into 9 and 20**.
- The ten channels the paper's own classification uses — F3, Fz, F4, FCz, C3, C4, CPz, P3, Pz, P4 —
  **do not include Cz**. Whether that was the reason is **not stated** by the paper.

Which of the three options this project takes is a methodology decision, and it is not an agent's.

## Tasks and conditions

Four tasks plus two resting-state periods, in each of the three sessions. *Verified from the info
PDF, which is the more precise of the two provider documents.*

| Task | What it manipulates | Structure per session | Difficulty levels |
| --- | --- | --- | --- |
| **N-back** | working memory load | 3 blocks of each condition, 9 blocks, 48 trials and ~2 min per block | **0-back, 1-back, 2-back** |
| **MATB-II** (adapted) | multi-task load | **3 independent runs of 5 minutes** | **easy, medium, difficult** |
| **PVT** | vigilance decrement | 90 trials, 10 minutes | **none** |
| **Flanker** (arrow Eriksen) | conflict in a binary decision | 120 trials, ~10 minutes | **none** — congruent vs incongruent |
| **Resting state** | — | 2 periods (start and end), 2 minutes each: 1 min eyes open, 1 min eyes closed | — |

- **N-back:** digits shown 500 ms, blank 1500 ms; hit frequency *"fixed at 1/3 (16 hit trials per
  block)"*; in the 2-back, five conflict trials per block (a digit immediately repeated) that
  require no response.
- **MATB-II:** four of the subtasks are used. **Easy** = system monitoring + tracking. **Medium** =
  + resource management. **Difficult** = + communications, **and tracking made harder**. The
  parameters that make tracking harder are **not quantified** in any document.
- **Flanker:** stimulus 16 ms, ISI 2000 ms, blank 2250–2750 ms, feedback 500 ms.
- **PVT:** ISI jittered 2–10 s, reaction time displayed for 500 ms.
- Within a session the **task order is pseudorandomised per participant and recorded in the
  Notebook**. The paper adds that tasks were *"presented twice in a pseudorandom order"*, which is
  **not reconcilable** with the per-session structure above as either document states it; the info
  PDF's counts are the ones used here, and the ambiguity is recorded in *Risks*, item 11.

### Only one of the four is a clean workload manipulation

This matters more than the variety does, and the paper's authors supply the argument themselves:

- **MATB-II's three levels are three different combinations of subtasks**, not one task at three
  intensities — the difficult condition adds an **auditory** channel and a different motor demand.
  A classifier separating them may be separating which subtasks are running. The authors raise this
  to explain why MATB-II outscored the N-back: *"A higher accuracy was reached on the MATB-II data,
  which may be the result of an increased activity of the sensory-motor areas"*. `DS-002`'s sheet
  recorded this first; it is the same study and it travels unchanged.
- **The N-back holds the stimulus and the motor response constant across 0-, 1- and 2-back.** The
  paper states the expectation plainly: in the N-back *"all conditions result in the same amount of
  motor activity"*. **This is the cleanest workload manipulation in the whole portfolio**, and it is
  the reason `Q-001` ranked this release above the derivative that omits it.
- **The PVT is a vigilance task with no difficulty levels**, and **the Flanker manipulates conflict,
  not load**. A model trained across all four tasks is not trained on one quantity.

So *"over 100 hours of EEG and ECG"* — the figure the record advertises, *verified as its own
claim* — is not 100 hours of workload data. It is four experiments and two rest periods, and only
two of them vary load at all.

## Labels

| Candidate label | Where it lives | Type | Range | What a model trained on it may claim |
|---|---|---|---|---|
| **N-back level** | the recording's own identity (`0-Back`, `1-Back`, `2-Back`) and the LSL triggers | `condition` | 3 ordered levels | That it discriminates **the N of the block being performed**, in 29 adults on a 64-electrode ActiCHamp at 500 Hz. The motor demand is constant across levels, which is what makes this the portfolio's cleanest demand contrast. |
| **MATB-II level** | the recording's own identity (`MATBeasy`, `MATBmed`, `MATBdiff`) | `condition` | 3 ordered levels | That it discriminates **which combination of subtasks was running**. Never "three intensities of one task". |
| **Flanker congruency** | the LSL triggers | `condition` | congruent / incongruent | That it discriminates **conflict in a binary decision**. Not a workload claim. |
| **Rest vs task** | the recording's identity (`RS_Beg`, `RS_End`, `EC`, `EO`) | `condition` | 2 (and eyes open / closed) | That it discriminates **rest from task**, the weakest contrast in the set and the easiest to win. |
| **RSME** | `RSME.txt`, a single table **at the root of the record**, outside every participant archive | **`self-report`** | 0–130 on a 150 mm line | See below. **This is the only perceived-effort label in the portfolio.** |
| **KSS** | `KSS.txt`, same place | `self-report` | 1–9 sleepiness | That it relates to **self-rated sleepiness**, 3 ratings per session. A vigilance covariate and a confound for everything else, not a workload label. |
| Behavioural performance | per-task files under `behavioral/` | `behavioural` | continuous | Accuracy and reaction time of the participant. A covariate and a candidate baseline (`Q-004`), not a state. |
| Heart-rate measures | derived from the ECG channel | physiological covariate | continuous | Nothing on its own. A candidate second modality (`Q-006`) and a candidate confound. |

### The RSME — the reason `Q-001` wanted this release, and what it is not

The **Rating Scale Mental Effort** is a 150 mm line with nine anchors running from *"0 = absolutely
no effort"* to *"130 = extreme effort"*, administered **after each task presentation**, asking how
much effort the task just finished took. It was chosen over NASA-TLX for brevity. *Verified from the
paper.*

[`Q-002`](../open-questions.md) named it as **route 1** to a documented label for this project's
**construct** — *cognitive load relative to the individual's own capacity* — and made that route
conditional on this sheet existing. The sheet now exists, so the route is open. **What the sheet
found is that opening it is a decision and not a formality**, for four reasons:

1. **It is a self-report of invested effort, on an absolute scale.** Nothing in the instrument
   normalises it to the rater's own capacity. Treating it as a measure of load *relative to
   capacity* requires a normalisation that the dataset does not perform and this project has not
   chosen.
2. **Its granularity is one value per task presentation** — one number for five to ten minutes of
   EEG. An epoch-level model broadcasts a single rating across hundreds of epochs, every one of them
   dependent on all the others. The *appearance* of a large labelled sample would be an artefact of
   the broadcast.
3. **It drifts across sessions at constant difficulty.** MATB-II: session `F(2,104) = 17.15,
   p < 0.005` alongside difficulty `F(2,104) = 92.73, p < 0.005`; N-back: session
   `F(2,104) = 3.52, p < 0.05`. So the same nominal condition does not earn the same rating in week
   three as in week one. That is a measured argument for `C-2` — and a warning that an RSME model
   pooled over sessions may be learning the session.
4. **The descriptor contradicts its own statistics about exactly this.** Its validation text says
   *"RSME, as well as KSS scores, did not significantly change across sessions"*, which is the
   opposite of the session effects it reports. **The specific tests are cited here; that sentence is
   not.**

**What a model trained on the RSME may never claim:** that it measured anyone's cognitive load. It
modelled **what a person said about their own effort after the fact**, once per block. This
project's canon — *an inference is not a measurement* — applies twice over here, because a
self-report is itself the participant's inference about their own state.

Whether the RSME is adopted as the construct's label, with what normalisation and at what unit of
analysis, is the owner's and is **opened as [`Q-008`](../open-questions.md)**. Nothing here decides
it.

### What this would require of the code, stated so it is not discovered later

[`src/neuroprofile/data/events.py`](../../../src/neuroprofile/data/events.py) makes naming a label's
kind mandatory, and `MAY_NOT_CLAIM` carries the sentence each kind may not be reported as. It has
two kinds today, `NOMINAL_ITEM_DIFFICULTY` and `CONDITION`, because `DS-003` has two. **Neither fits
a self-report**, and the gap is not cosmetic: a self-report is the one label kind in this portfolio
whose warning has to mention introspection. A third kind, with its own sentence, is a prerequisite
of ingesting the RSME — not of writing this sheet, and not of any work inside `PRD-001`, whose scope
is `DS-003` alone.

## Behavioural and physiological measures available

*Verified from the info PDF unless noted.*

- **PVT:** responses and reaction times, 90 trials per session.
- **N-back:** responses, reaction times, error rates.
- **Flanker:** responses, error rates and reaction times by stimulus type.
- **MATB-II**, as a MATLAB structure with one substructure per subtask: TRACK as X/Y coordinates at
  2 Hz, SYSMON as alarm onset and reaction time, RESMAN as fuel levels at 1 Hz, COMM as a
  five-column table (target, target radio, target frequency, reacted, correct).
- **ECG** throughout; the paper derives heart rate, SDNN and RMSSD from it in its own validation.
- **The column layouts of the N-back, Flanker and PVT tables are not documented** in any of the
  three sources.

## Data format, and why "BIDS" is a claim rather than a guarantee here

The record and the info PDF both say the data *"are formatted following the BIDS standard"*. The
exemplary tree the provider prints is:

```
sub-01/ses-S1/behavioral/0-Back.mat
sub-01/ses-S1/chanlocs/get_chanlocs.txt
sub-01/ses-S1/eeg/Flanker.set   Flanker.fdt   MATBdiff.set   MATBdiff.fdt   ...
```

Read against the standard it invokes, and against the reader this repository already has:

- **The recording filenames carry no BIDS entities.** BIDS names a file
  `sub-01_ses-S1_task-flanker_eeg.set`; this release names it `Flanker.set`. **The condition is
  encoded in the filename and nowhere else that any document describes.**
- **No `dataset_description.json`, `participants.tsv`, `*_channels.tsv`, `*_events.tsv` or
  `sessions.tsv` appears anywhere in the tree the provider prints**, and none is mentioned in any of
  the three documents. The tree is explicitly abridged, so this is **not proof of absence** — it is
  the strongest statement the available evidence supports, and it cannot be settled without
  downloading.
- **Events are LSL triggers inside the `.set` files**, with their meanings in `triggerlist.txt` —
  **1,922 bytes, at the root of the record, outside every participant archive**.
- **`RSME.txt` and `KSS.txt` are also at the root**, and are described in full by the provider as
  *"a table in .txt format"*. **The paper never mentions them.** How a row joins to a participant, a
  session and a task is documented nowhere.
- **The release unit is one ZIP per participant**, 1.0–1.1 GB each, plus five loose files.

The consequence for this repository is concrete and belongs in whatever PRD takes this dataset:
`src/neuroprofile/data/` — stories `#29` to `#32`, merged — reads a **strict BIDS layout**:
`participants.tsv` with `analysis_included`, sessions and channels from the directory tree,
`*_events.tsv` as a table. **On the evidence available, none of those exists here.** Ingesting
COG-BCI is a **second reader**, not a configuration of the first one. That is a scope statement, not
a defect of either side.

## Quality and known limitations

- **The data is raw.** The paper is explicit that no preprocessing was applied and users must bring
  their own pipeline. Everything `Q-007` governs is still ahead.

  *`Q-007` closed 2026-12-22, and it does not reach this dataset.* Option B's two criteria — above
  35 dropped samples, above 100 µV RMS — are written over quantities any recording has, but **their
  cost was measured on `DS-003` and nowhere else**, and the closure says so in terms. For this
  dataset the two rows below are the warning that matters: its artefact load is itself correlated
  with the condition, so what these thresholds would cost here is an open measurement, not an
  inherited number.
- **What the authors' own preprocessing cost**, as a measure of how dirty the raw data is: an
  average of 0.34 channels interpolated per task, about 16 epochs (8 seconds) rejected per task at a
  2-SD criterion, and **about 7 ICA components rejected per participant per session**.
- **The authors warn that those quantities differ across tasks**, *"most likely due to differences
  in motor activity"* — so artefact load is itself correlated with the condition, which is the
  precise mechanism `Q-007` exists to prevent a pipeline from exploiting.
- **The alpha effect runs opposite to the literature**: *"the results diverge from the traditionally
  seen decrease in alpha power with increasing difficulty. The opposite effect was observed here."*
  No alpha-based feature should be validated on this data.
- **Session 1's ERN amplitude was lower than the other sessions'** in the Flanker — a session effect
  in a different measure again.
- 29 participants is small for a per-participant estimate, though it is the second largest in the
  portfolio and above the threshold
  [`validation-protocol.md`](../validation-protocol.md) sets for grouped *k*-fold rather than
  leave-one-out.

### The published numbers, and why not one of them is a baseline for `C-1`

The descriptor classifies three workload levels with a Riemannian Minimum Distance to Mean
classifier on covariances from ten channels, 5-second non-overlapping epochs downsampled to 250 Hz.

| Result | Value |
| --- | --- |
| MATB-II, 3 classes | 69.40% (± 12.50%) |
| N-back, 3 classes | 64.97% (± 12.99%) |
| Alpha band / theta band | 68.41% (± 12.37%) / 65.97% (± 13.37%) |
| Session 1 / 2 / 3 | 64.30% / 70.30% / 66.96% |
| Upper limit of the 95% CI for a 33% chance level | 41.7% |

**The split is "a 5-fold cross-validation procedure", and the paper does not say what the folds are
grouped by.** The accuracies are then analysed per participant (`F(1,28)`). So the figure is at best
a within-participant estimate and at worst a pooled one — in either case **the split `C-1`
forbids**. `DS-002`'s sheet reached the same conclusion about the same number, and reading the
descriptor in full does not improve it: the grouping is not stated, so **69.40% cannot be cited as a
reference for any claim this project makes.** It is a within-participant reference, labelled as
such, and `DS-003`'s benchmark is the only published measurement of the gap between that and a
participant-aware protocol.

**A second inconsistency, in the same paragraph.** The paper says accuracy was lowest in session 3;
its own numbers make session 1 (64.30%) the lowest. The numbers are cited here, the sentence is not.

## What this dataset can support

- **`C-1` — unseen participant: yes, with 29 participants**, the second largest in the portfolio,
  and above the ~20 at which [`validation-protocol.md`](../validation-protocol.md) switches from
  leave-one-out to grouped *k*-fold with the seed recorded. Two conditions: the **Cz asymmetry**
  above must be resolved explicitly rather than inherited, and the per-participant chanlocs must not
  be allowed to leak through any whole-dataset fitting step.
- **`C-2` — unseen session: yes, and this is the reason `Q-001` ranked this release second — but the
  protocol's precondition is not yet met.** `validation-protocol.md` requires *at least two sessions
  per participant, **counted in the files***, and says so because `DS-002`'s count was wrong in the
  literature until somebody listed the directories. **Nothing has been counted here, because nothing
  has been downloaded.** What is *documented* is three sessions, **exactly one week apart**, which
  would give **three folds instead of `DS-002`'s two** and a separation of weeks rather than runs on
  one day — with the cap removed, the impedances redone and the electrode positions re-scanned
  between them, which is precisely what `C-2`'s sentence means by *"with the cap replaced"*. Two
  conditions follow, and both are consequences of facts above rather than caution for its own sake:
  1. **The session count is verified per participant in the files before any `C-2` number is
     reported.** The Notebook records interruptions that no document enumerates, so "29 × 3" is a
     plan, not a count.
  2. **The RSME drifts across sessions at constant difficulty.** For a `condition` label that is a
     reason `C-2` is worth measuring. For the RSME it is a warning: a session-wise split tests
     transfer across a drift the authors have already measured in the label itself.
- **`C-3` — unseen device: this dataset is one side of it** — 64 electrodes at 500 Hz, referenced to
  Fpz, against `DS-003`'s 19 channels at 250 Hz, referenced to linked ears. The re-referencing and
  the channel intersection must be stated in the run's record. **And `Q-002`'s limit binds:**
  `DS-003`'s label is nominal item difficulty and this dataset's are a condition and a self-report,
  so a transfer number between them remains a technical result and not a scientific one until two
  datasets carry a label of the same kind.

## Risks for this project

1. **The published DOI does not pin anything.** `10.5281/zenodo.6874128` is the **concept DOI**; it
   resolves to the latest version, silently and successfully, forever. The paper cites it, the MOABB
   derivative cites it, and a manifest that cites it would record a moving target while looking
   fully compliant with `RF-1`. **A manifest for this dataset carries
   `doi: 10.5281/zenodo.7413650` and `version: "4"`** — the version DOI — or it does not identify
   the bytes it hashes.
2. **An electrode-name defect of unknown extent exists in versions before 4.** The fix is announced;
   the content of the fix is not. Any published result on an earlier copy — and any derivative built
   from one — may be attributing activity to the wrong scalp location, and it will not look wrong.
   This cannot be checked without downloading, and it is an argument for taking version 4 and
   recording the version in every artefact that touches it.
3. **"BIDS" does not mean the ingestion layer can read it.** No BIDS entities in filenames, and no
   `participants.tsv`, `*_events.tsv`, `*_channels.tsv` or `dataset_description.json` in the tree
   the provider prints. The reader built for `DS-003` expects all of them. Ingestion from COG-BCI is
   new code, and pricing it as a configuration change would be wrong by a wide margin.
4. **Every label is a block-level label.** The condition is the recording's own identity — one value
   for a five-to-ten-minute file — and the RSME is one value for the same span. Epochs inside a
   block share a label *and* an impedance *and* a montage *and* a position in the session. A split
   that is clean by `C-1` or `C-2` is still full of dependence inside the training side, which is
   the caveat `validation-protocol.md` records and `Q-005` inherits. **The number of independent
   labelled units is the number of blocks, not the number of epochs**, and any uncertainty reported
   as if it were the latter is wrong by orders of magnitude.
5. **Cz is missing for participants 1–9** — nine of twenty-nine — and no split repairs a missing
   sensor. See the section above for the three options and which one is the owner's to pick.
6. **No document states how many EEG channels the files contain.** 64 minus one ECG implies 63; nine
   participants have one fewer; the derivative says 62; `ADR-0003`'s table says 62. Count them in
   the files.
7. **The only record of what went wrong during acquisition is a 4,651-byte `notebook.mat`** holding
   task order, *"if the recording had to be interrupted at any point"* and free-text comments. It is
   a MATLAB structure, not a table; **no document says what it contains for any participant**; and
   nothing else in the release flags an interrupted recording. `DS-003`'s trap was an exclusion flag
   that is easy not to read. This one is worse: the exclusion information is **not machine-readable
   and not described**, and a pipeline cannot assert the absence of something it cannot parse.
   Reading the Notebook is step one of any ingestion, before a single epoch is cut.
8. **Verification stops at the archive boundary.** Zenodo publishes **md5 per ZIP**; `ADR-0003`
   point 1 requires **sha256 per file used**. So the provider's integrity statement covers the
   archive, the project's covers the extracted recordings, and **no checksum links the two**. The
   honest shape of a manifest here is: md5 of each archive as fetched, from the record, dated — and
   sha256 of each extracted file, computed locally, with the extraction recorded as the step where
   the chain of custody changes hands.
9. **The selection unit the provider offers is the participant, not the task.** `ADR-0003` point 3
   requires selective download; this record allows it only at 1.0–1.1 GB granularity. **Taking the
   N-back alone still costs the full archive of every participant taken**, and the four tasks cannot
   be separated before the download.
10. **A head scan was taken of every participant in every session, and the participants consented to
    a 3D head picture.** What the `chanlocs` folder actually contains — electrode coordinates alone,
    or head geometry — is **not stated**. `ADR-0003` point 6 admits only de-identified data, and
    head shape is closer to identifying than a coordinate table is. **This must be checked in the
    files before anything derived from them is published**, and it is flagged here because nobody
    would think to look for it.
11. **The three documents disagree with each other in six places**, which is the real finding behind
    the individually trivial items: the DOI (concept vs version), the screen refresh rate (120 Hz in
    the info PDF, 60 Hz in the paper), the Flanker stimulus duration (16 ms against 18 ms in a
    figure caption), the N-back hit frequency (*"1/3 (16 hit trials per block)"* in the PDF — which
    resolves the paper's unreadable *"13 (16 trials per block)"*), the N-back stimuli (digits in
    both methods sections, letters in the paper's introduction), and how many times each task ran
    per session (*"presented twice in a pseudorandom order"* against three N-back blocks per
    condition and three MATB-II runs). **No single document is authoritative**, and the two that
    come from the provider do not agree with each other either.
12. **Four tasks are four quantities.** Pooling them into one "workload" model mixes a clean
    working-memory load (N-back), a subtask-composition contrast (MATB-II), a vigilance decrement
    (PVT) and a conflict manipulation (Flanker). The size of the release is an invitation to do
    exactly that.
13. **31.7 GB, 16 times the first dataset.** Hashing, storage and the time cost of a verification
    pass all change scale, and `ADR-0003` already asks for that cost to be stated rather than
    hidden.

## Decision

- **Verdict: not taken. This sheet does not decide, and no decision has been given.**

  What exists is `Q-001`'s verdict of **2026-12-08**: the original COG-BCI release is **adopted in
  direction, second in order**, behind `DS-003`. That was explicitly *"a decision about direction"*
  and explicitly conditional on this document: *"`DS-004` must be written for the original COG-BCI
  release before anything is ingested from it."* It is now written. **Writing it ingests nothing,
  downloads nothing and approves nothing.**
- **What is still the owner's**, each of them reserved by `CLAUDE.md`:
  1. **The ingestion verdict** — whether this dataset is in, now that what it costs and what it
     carries are both on one page.
  2. **Which tasks.** The N-back is the clean workload manipulation; MATB-II is the
     subtask-composition contrast; the PVT and the Flanker are neither. This is a scope decision.
  3. **The label**, which is [`Q-008`](../open-questions.md), opened by this review: whether the
     RSME is adopted as the construct's label, under what normalisation, and at what unit of
     analysis.
  4. **The Cz asymmetry** — drop, interpolate, or split the cohort.
  5. **The `ADR-0003` approval to download**, separate again, and not given for anything.
- **Subset selected:** none. The subset question cannot even be posed honestly until the Notebook is
  read, because the number of usable sessions per participant is unknown — and the Notebook is
  inside the archives.
- **Conditions that this sheet establishes**, and that travel to whatever PRD takes this dataset:
  1. The manifest cites the **version DOI** `10.5281/zenodo.7413650` and `version: "4"`, never the
     concept DOI the paper prints.
  2. The channel count, the session count per participant and the presence of every BIDS table are
     **counted in the files** and recorded, never quoted from this sheet.
  3. **69.40% is not a baseline.** Its grouping is not stated, so it licenses no claim this project
     makes.
  4. No alpha-based feature is validated on this data.
  5. MATB-II levels are reported as **subtask composition**, never as intensity.
  6. Any RSME result names its unit of analysis, and a block-level label is never reported as if it
     had epoch-level support.

### What this sheet recommends the owner weigh

**In favour**, and it is a stronger case than the derivative's: the only **peer-reviewed dataset
descriptor** in the portfolio; **CC BY 4.0, attribution only** — the share-alike obligation `DS-002`
warned about is the derivative's and not the source's; **29 participants** against 18; **three
sessions exactly one week apart**, which makes `C-2` a real claim with three folds instead of a
gesture with two; **the N-back**, the only load manipulation in the portfolio that holds the motor
response constant; **the RSME**, the only perceived-effort label in the portfolio and the one route
to a label for the construct that does not depend on an unreadable Methods section; measured
electrode positions per session; and ECG throughout for `Q-006`.

**Against:** 31.7 GB with per-participant archives as the only selection unit; a layout that calls
itself BIDS and is not one the existing reader can open, so ingestion is new code; **every label is
a block-level label**, which caps the number of independent units at the number of blocks; **Cz
missing for nine of twenty-nine participants**; **no stated channel count**; an electrode-name
defect of unknown extent in the versions before this one; the only account of interrupted recordings
locked in an undescribed `.mat`; a published accuracy whose split is not stated and therefore cannot
be used; an alpha effect that runs backwards; and three documents that disagree with one another in
six places.

**What is still unknown, and cannot be known without the owner's download approval:** whether every
participant has three sessions and eight task recordings; what the Notebook says; how many EEG
channels the files hold; whether any BIDS table exists; how `RSME.txt` and `KSS.txt` join to
recordings; how many RSME ratings there are per session; and what `chanlocs` contains.
