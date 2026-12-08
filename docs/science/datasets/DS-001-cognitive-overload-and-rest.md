---
id: DS-001
dataset: cognitive-overload-and-rest
status: reviewed
reviewed: 2026-12-08
reviewer: agent
---

# DS-001 — Cognitive overload and rest (simultaneous EEG + PPG + ECG + eye-tracking)

> **How this sheet was made.** Everything below marked *verified* was read on **2026-12-08** from
> the dataset's own BIDS metadata — `dataset_description.json` and `README` — fetched from the
> canonical mirror with `gh api /repos/OpenNeuroDatasets/ds008302/contents/<file>`. Anything that
> could not be read there says so. No figure here comes from recollection.

## Identity

- **Source and version:** OpenNeuro `ds008302`. The metadata declares
  `DatasetDOI: doi:10.18112/openneuro.ds008302.v1.0.3`, so **v1.0.3** is the revision described
  here. *Verified.*
- **Publication:** the dataset asks to be cited via `https://doi.org/10.64898/2026.11.01.763481`.
  *Verified as the DOI the dataset itself names;* the paper behind it was **not** read, so nothing
  in this sheet rests on its contents.
- **Author:** Yuri G. Pavlov. *Verified.*
- **Standards:** BIDS 1.10.0, HED 8.1.0, `DatasetType: raw`, built with `bids-matlab-tools` 10.1.
  *Verified.*
- **Size:** **not verified.** `ADR-0003` records 202 GB from the project specification. No size was
  read from the dataset in this review, and the specification file is no longer on disk.

## Licence and permitted use

- **Licence:** `CC0`, exactly as the `License` field of `dataset_description.json` states.
  *Verified.*
- **Where it was read:** `dataset_description.json` of `OpenNeuroDatasets/ds008302`, read
  2026-12-08.
- **Does it permit the use intended here?** Yes. CC0 is a public-domain dedication, so research
  use, derived data and publication of derived data are all unencumbered. There is no share-alike
  obligation, which matters because `DS-002` does carry one.
- **Redistribution:** permitted by the licence. This project does not redistribute data regardless
  (ADR-0003): what is versioned is a manifest with `sha256`.

## Participants and recordings

*All verified from the dataset README.*

- 124 healthy young adults.
- EEG: 64 channels, Brain Products system.
- ECG and PPG: recorded from the AUX channels of the same amplifier.
- Eye-tracking and pupillometry: Pupil Labs Core wearable.
- Behavioural: typed digit recall on a numpad; the correctness of **each individual digit** is
  stored in the event triggers.
- **Montage, reference and sampling rate are not stated in the README** and were not read from the
  channel files. Unknown as of this review.
- Sessions and runs per participant: the README describes one resting-state recording followed by
  one working-memory task per participant, but does not state this as a session count.

### Data the providers report as missing

| Modality | Participants |
|---|---|
| Memory-task EEG | `sub-008`, `sub-035` |
| PPG | `sub-008`, `sub-035`, `sub-012`, `sub-015`, `sub-060` |
| Eye-tracking / pupillometry | `sub-044`, `sub-096` |

*Verified.* Two participants therefore have no task EEG at all, which is the modality this project
needs first.

## Tasks and conditions

*All verified from the README.*

1. **Resting state** — four 1-minute blocks alternating eyes-closed and eyes-open.
2. **Passive video** — 3 minutes 52 seconds watching a cartoon (*"The Man Who Was Afraid of
   Falling"*, 2011). This is a **third condition**, neither rest nor task, and it is easy to
   mislabel as rest.
3. **Verbal working memory — adaptive digit span with serial recall.** Digits are shown visually
   and recalled in order. Trials are grouped in blocks of ten. **If a participant recalls 7 or more
   trials in a block correctly, the sequence lengthens in the next block; if fewer than 7, it
   shortens.**

### How difficulty was manipulated, and why it matters here

Difficulty is **adaptive to the individual**. Sequence length is a function of that participant's
own recent performance, which means difficulty is **confounded with ability by construction**. This
is good experimental design for studying memory and a trap for this project: see Risks.

## Labels

| Candidate label | Field in the source | Type | Range | What a model trained on it may claim |
|---|---|---|---|---|
| Rest vs task | the condition the recording belongs to | `condition` | 2 (or 3 with the video) | That it discriminates **resting state from a verbal working-memory task** in this cohort on this hardware. Nothing about workload. |
| Sequence length | block-level, adaptive | `behavioural` | varies per participant | That it tracks **the length of the sequence this participant was given**, which is a function of their own prior performance — not of task demand set by the experimenter. |
| Per-digit recall correctness | event triggers | `behavioural` | correct / incorrect per digit | That it relates to **whether a particular digit was recalled correctly**. |

**There is no self-report label.** No questionnaire, no subjective rating. So this dataset cannot
support any claim phrased in terms of *perceived* load, and per `../open-questions.md` Q-002 the
three label types are not interchangeable.

**What a model trained here may never claim:** that it measures cognitive workload, mental effort
or overload. The dataset's own name contains the word "overload"; the recorded variables are a
condition contrast and behavioural performance. The canon's rule applies directly — an inference is
not a measurement.

## Behavioural and physiological measures available

Typed serial recall with per-digit correctness, ECG, PPG, and eye-tracking with pupillometry — all
simultaneous with EEG. *Verified.* This is the richest of the three candidates on non-EEG
modalities, which makes it the only one that could support a "does pupillometry beat EEG here"
baseline (`Q-004`).

## Quality and known limitations

- The missing-data table above is the providers' own, not an inference. *Verified.*
- `DatasetType: raw` and nothing in the README describes cleaning, so **no preprocessing, no epoch
  rejection and no channel interpolation should be assumed**.
- Montage, reference and sampling rate were not established in this review.
- Class balance across conditions is unknown: the rest block is fixed at four minutes, the task is
  adaptive and therefore of participant-dependent length.

## Risks for this project

1. **The adaptive difficulty is the main risk, and it is not a leakage risk — it is a validity
   risk.** Because sequence length tracks each participant's ability, a classifier that appears to
   predict "high load" can be predicting *which participant this is*. A participant-wise split
   removes the identity shortcut across the split, but it does not remove the confound inside the
   training set, and any claim of the form "the model detects load" would be unsupported.
2. **Leakage:** 124 participants with long continuous recordings. Epochs from one recording are
   highly correlated, so any split must be **by participant at minimum** (`Q-003`). A random split
   over epochs would produce an inflated number that looks publishable.
3. **The cartoon segment** will silently become "rest" in any naive rest-vs-task pipeline.
4. **Condition is confounded with time and order**: rest comes first, the task second, for every
   participant. Fatigue, electrode drift and impedance changes all move in the same direction as
   the condition label. There is no counterbalancing to appeal to.
5. **Size.** If the 202 GB figure in `ADR-0003` is right, the selective-download rule of ADR-0003
   is not an optimisation here, it is a precondition.

## Decision

- **Verdict:** **pending the owner.** Per the canon, which datasets are used is not an agent's
  decision.
- **Decided by:** the owner, on a date still to come.
- **Reason:** to be written when the verdict is taken.
- **Subset selected:** none yet. Whatever is chosen, it must be enumerated participant by
  participant in a manifest — never "all" (`../../../data/manifests/_template.yaml`).

### What this sheet recommends the owner weigh

In favour: CC0, 124 participants — by far the largest of the three — simultaneous ECG, PPG and
pupillometry, and per-digit behavioural ground truth. Against: the adaptive design makes the most
interesting label the least interpretable, the condition is perfectly confounded with order, and
the size may dominate every engineering decision downstream.
