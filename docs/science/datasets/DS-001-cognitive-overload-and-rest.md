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
- **Publication — identified 2026-12-08, full text NOT read.** The DOI
  `https://doi.org/10.64898/2026.11.01.763481` resolves to **Kotyusov, Kasanov, Zaitseva,
  Kotchoubey and Pavlov (2026), *One digit too many: brain rhythms and autonomic responses at the
  limits of working memory capacity*, bioRxiv, posted 2026-11-04, v1, licence CC-BY**.
  *Verified twice, independently:* the bioRxiv API (`api.biorxiv.org/details/biorxiv/<doi>`) and
  Europe PMC (`PPR1358845`). Both agree on title, the five authors, the date and the venue.
  - **It is a preprint. It is not peer-reviewed.** Europe PMC records `pubType: preprint`,
    publisher bioRxiv. Of the three candidates this is the only one whose description has not been
    through review, and `DS-002`'s has.
  - **The full text could not be read.** bioRxiv answers automated requests with a Cloudflare
    challenge (HTTP 403) on the article page, the JATS source and a real browser alike; Europe PMC
    indexes it with `inEPMC: N`, `isOpenAccess: N`, `hasPDF: N`. So everything attributed to the
    paper below comes from **the abstract**, quoted, and nothing in this sheet rests on its
    Methods.
- **Authors:** five, per the publication — A. I. Kotyusov, D. A. Kasanov, A. I. Zaitseva,
  B. Kotchoubey, Y. G. Pavlov; corresponding author Yuri G. Pavlov (University of Alabama at
  Birmingham). *Verified.* The dataset's own `Authors` field names only Pavlov, which is why this
  sheet previously did too.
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

- 124 healthy young adults **per the dataset**. The publication's abstract says **123**: *"we
  recorded EEG, pupillometry, and photoplethysmography from 123 participants"*. A difference of
  one, unexplained — most likely one participant released but excluded from the analysis, which is
  the ordinary reason for such a gap, but the full text could not be read and **this is not
  verified**. Whichever number is right, the manifest must enumerate the identifiers actually used
  and never say "all".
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

Difficulty is **adaptive to the individual**, and the publication's abstract states the rule more
precisely than this sheet first did: each participant's **span** is the sequence length at
*"approximately 70% correct full-sequence recall"*, and **overload is operationally defined as
span+1** — *"We compared each participant's digit span (approximately 70% correct full-sequence
recall) with sequences one digit longer (span+1), operationally defined as overload."*

The effect is reported: *"Full-sequence accuracy decreased from 74.1% to 51.5%."*

**This sheet previously described the adaptation as a ~"7 of 10 recalled" threshold.** The
published figure is ~70% correct full-sequence recall, which is the same idea stated as a
proportion; the exact staircase —step size, number of trials per length, what happens on failure—
is in the Methods, which could not be read. *Not verified.*

Sequence length is therefore a function of that participant's own performance: difficulty is
**individually normalised by construction**. Whether that is an asset or a trap depends entirely
on which claim is made of it, and the answer is not the one this sheet gave first: see Risks.

## Labels

| Candidate label | Field in the source | Type | Range | What a model trained on it may claim |
|---|---|---|---|---|
| Rest vs task | the condition the recording belongs to | `condition` | 2 (or 3 with the video) | That it discriminates **resting state from a verbal working-memory task** in this cohort on this hardware. Nothing about workload. |
| Sequence length | block-level, adaptive | `behavioural` | varies per participant | That it tracks **the length of the sequence this participant was given**, which is a function of their own prior performance — not of task demand set by the experimenter. |
| Per-digit recall correctness | event triggers | `behavioural` | correct / incorrect per digit | That it relates to **whether a particular digit was recalled correctly**. |

**Corrected 2026-12-08: a subjective measure exists in the study.** This sheet previously said
*"There is no self-report label. No questionnaire, no subjective rating."* That was a claim about
the **BIDS release**, where no questionnaire field was found, and it was stated as a claim about
the **study**, which is wrong. The publication's abstract says: *"Full-sequence accuracy decreased
from 74.1% to 51.5%, and subjective mental demand increased."* So mental demand **was** measured.

What remains unknown, and matters: **which instrument, how often, and whether it is released.**
The abstract does not say, the full text could not be read, and no questionnaire field was found
in the metadata reviewed here. So the honest position is:

- A subjective workload measure exists in the experiment. *Verified from the abstract.*
- Whether it is obtainable from this dataset is **unknown**. *Not verified either way.*

Until that is settled this dataset still cannot be used for a claim phrased in terms of
*perceived* load — not because the measure does not exist, but because it has not been located.
Per `../open-questions.md` Q-002 the three label types are not interchangeable.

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

1. **The adaptive difficulty: restated 2026-12-08, after reading the abstract.** This sheet first
   called it *"the main risk"* and *"confounded with ability by construction"*, as though it were a
   defect to be worked around. That reading was wrong about the design's intent, and the correction
   cuts both ways.

   The contrast is **span versus span+1**, within participant. Both levels are defined relative to
   that person's own capacity, so *"overload"* means the same thing — *one digit past your own
   limit* — for a participant whose span is 5 and for one whose span is 9. The individual
   normalisation is not a confound that survived the design; it **is** the design, and it is
   precisely the quantity this project claims to care about: load **relative to the individual's
   capacity**, which is what a cognitive profile is supposed to be about.

   What does **not** survive is any claim about *absolute* demand. "Span+1" is not a fixed task
   difficulty, so this dataset cannot support a sentence of the form "the model detects a sequence
   of length 8 as hard". It can support "the model detects when this person is one item past their
   own span", which is a different and arguably more useful sentence.

   The residual risk is therefore narrower than first written, and still real: because the stimulus
   that produces overload differs between participants, **a model given absolute sequence length as
   a feature can learn the participant rather than the state.** The mitigation is a feature
   decision, not a split decision — the length must enter as *relative to span*, or not at all.
   A participant-wise split does not fix it, as this sheet correctly said.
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

- **Verdict:** **IN, conditionally, and third.** Accepted into the portfolio; **not** ingested until
  the condition below is resolved.
- **Decided by:** the owner, **2026-12-08**, on the agent's recommendation. The recommendation was
  the agent's; the decision is the owner's.
- **Reason.** This is the candidate closest to what the project says it is for. **Span versus
  span+1 is load relative to the individual's own capacity** — literally what a cognitive profile
  claims to describe — and at 123–124 participants it is the only candidate where `Q-005`'s
  between-participant spread can be estimated seriously rather than gestured at. CC0, and three
  simultaneous physiological streams.

  **It is third, and not first, for one reason from the canon: its staircase rule cannot be read.**
  bioRxiv refuses automated access to the full text and the preprint is not in PubMed Central, so
  the exact adaptation rule is known only as *"approximately 70% correct full-sequence recall"*
  from the abstract. Building the label pipeline on a staircase whose thresholds, step size and
  failure behaviour rest on one sentence of an abstract would be **inventing the part that matters
  most**, and *"nothing is invented"* is not negotiable here.

  This is not a rejection. It is the consequence of a gap that could not be closed, and it is the
  one §6 gap still open.
- **The condition, explicitly.** Before ingestion, **one** of these must happen:
  1. The Methods become readable — a route this project does not currently have — and the staircase
     rule, condition order, subjective instrument and exclusion criteria are recorded in this
     sheet; **or**
  2. the owner decides, in writing, to accept the gap, and this sheet records which statements rest
     on an abstract and that any result depending on them carries that caveat.

  Neither has happened. **Option 2 is the owner's and has not been taken.**
- **Subset selected:** none yet. When it is, the identifiers are enumerated individually in a
  manifest — never "all" (`../../../data/manifests/_template.yaml`) — and the manifest must resolve
  the **123 against 124** discrepancy between the paper and the dataset by naming what is actually
  used.
- **Conditions of use**, part of this verdict:
  1. **No claim about absolute difficulty.** "Span+1" is not a fixed task demand. The only sentence
     this dataset licenses is of the form *"one item past this person's own span"*.
  2. **Sequence length enters as relative to span, or not at all.** In absolute units it is a
     participant identifier wearing a feature's clothes, and a participant-wise split does not fix
     that — it is a feature decision, not a split decision.
  3. Every statement drawn from the abstract stays marked as unverified until the Methods are read.
  4. The description is a **preprint**. It has not been peer-reviewed, and the other adopted
     candidate's has.

### What this sheet recommends the owner weigh

**Revised 2026-12-08 after identifying the publication.** In favour: CC0, 124 participants (123 in
the paper) — by far the largest of the three, and large enough that `Q-005`'s between-participant
spread can actually be estimated — simultaneous ECG, PPG and pupillometry, per-digit behavioural
ground truth, a subjective mental-demand measure that **exists** even if it has not been located,
and a contrast that is **individually normalised on purpose**, which is closer to this project's
stated goal than either of the other two candidates.

Against: the description is a **preprint, not peer-reviewed**, and its full text is behind an
automated-access block, so the Methods cannot be checked; the condition is perfectly confounded
with order; no absolute-difficulty claim is available; the participant count disagrees with the
paper by one; and the size may dominate every engineering decision downstream.

The judgement this sheet first offered — that the adaptive design *"makes the most interesting
label the least interpretable"* — is withdrawn. It makes the label **interpretable in a different
sentence**, and the sentence it licenses is the one this project is for.
