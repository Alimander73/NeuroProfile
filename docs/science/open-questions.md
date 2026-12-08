# Open scientific questions

What this project does **not** know yet. Anything downstream of an open question is not settled
either, and no model work starts on top of one.

Identifiers are never reused and never renumbered. **Next free identifier: `Q-008`.**

Each question states what would settle it, because a question with no answerable test is an
opinion.

---

## Q-001 — Which of the candidate datasets actually qualify?

**Status:** open, partially answered 2026-12-08 · blocks ingestion and PRD-001

**What was done on 2026-12-08.** The three named candidates were reviewed against their own BIDS
metadata and now have datasheets:

| Sheet | Dataset | Licence | Participants | What it turns on |
|---|---|---|---|---|
| [DS-001](datasets/DS-001-cognitive-overload-and-rest.md) | OpenNeuro `ds008302`, cognitive overload and rest | CC0 | 124 | difficulty is **adaptive to the participant**, so it is confounded with ability |
| [DS-002](datasets/DS-002-neuroergonomic-2021.md) | NEMAR `nm000206`, Neuroergonomic 2021, MATB-II | **CC-BY-SA-4.0** | 15 | a MOABB **derivative**, share-alike; the only candidate with sessions, counted at two |
| [DS-003](datasets/DS-003-arithmetic-8-level.md) | OpenNeuro `ds007262`, 8-level arithmetic | CC0 | 18 of 20 | **randomised** difficulty, so it is not confounded with time; but no dataset publication was found |

**Why this is still open.** Two reasons, neither of which an agent may close:

1. **STEW and LEMON have no datasheet** — but the specification, read on 2026-12-08, does not make
   them candidates. It says other public datasets *"se podran evaluar"* **provided** their
   methodology and labels suit the model's concrete objectives. They are a conditional option, not
   part of the first portfolio, so this question does **not** need a datasheet for them in order to
   close. Whether to open that option is still the owner's call.
2. **The specification requires the publications to be reviewed** before any dataset enters the
   pipeline, alongside labels, quality, acquisition conditions, licences and methodological
   compatibility. The three sheets cover all of those except the publications, which were not read.
   That is a declared gap against the owner's own stated requirement, and in `DS-003`'s case there
   appears to be no dataset publication to read at all.
3. **The verdict on each of the three is the owner's**, per the canon. Every sheet's Decision
   section is deliberately unfilled.

The specification names three candidates plus STEW and LEMON as possibilities, and says explicitly
that this is a research portfolio and not a final selection. Before any of them enters the
pipeline, each needs its publication, labels, acquisition conditions, data quality and licence
reviewed.

**What would settle it:** a datasheet per dataset in [`datasets/`](datasets/) following
`_template.md`, and the owner's decision on which ones are in. A dataset with no datasheet is not
a candidate, it is a rumour.

## Q-002 — What exactly is the label, in each dataset?

**Status:** open · blocks modelling

EEG does not measure cognitive workload. A model can only learn the association between signal
patterns and something that was actually recorded. That something differs per dataset: a rest/task
contrast, a difficulty level, a behavioural score, a subjective questionnaire. These are not
interchangeable, and a model trained against one cannot claim the other.

**What would settle it:** for each selected dataset, the label documented in its datasheet as one
of `condition`, `behavioural` or `self-report`, with the exact field it comes from, plus an
explicit statement of what the resulting model may and may not claim.

**Advanced 2026-12-08.** Done for all three candidates, in their Labels sections. Three findings
are worth lifting out of them:

- **Not one of the three has a self-report label.** No questionnaire field was found in any of
  them. So on the current portfolio, **no claim about perceived or subjective load is available at
  all** — not as a weak result, as no result.
- The usable labels are `condition` in every case, plus `behavioural` in DS-001 (per-digit recall)
  and possibly in DS-003 (not established).
- `DS-003`'s label field is `difficulty_range`, whose values are **one baseline plus seven** Q-value
  bands, not eight task difficulties. The dataset's name says eight levels; a pipeline that
  believes the name will mislabel baseline as a difficulty.

This cannot close until the datasets are selected, which is Q-001.

## Q-003 — Which split prevents leakage, and is it enough?

**Status:** **closed 2026-12-08** · the first question in this file to close

**What closed it:** [`validation-protocol.md`](validation-protocol.md), **accepted** by the owner on
2026-12-08, with one rule per claim — C-1 unseen participant, C-2 unseen session, C-3 unseen device
— the rules executing in [`validation.py`](../../src/neuroprofile/validation.py) and asserted in
[`test_validation.py`](../../tests/test_validation.py).

It closed on acceptance rather than on the file existing, which is the distinction this file is for.
The protocol now governs every reported metric; the questions it does **not** answer are `Q-004`
(the baseline), `Q-005` (the metric and uncertainty) and `Q-007` (what rejects a recording). A split
licenses a sentence. It does not say whether the number in the sentence is any good.

Segments from one recording are highly correlated, so a random split over epochs inflates any
score. The plausible options are splitting by participant, by session, or both, and the right
choice depends on which generalisation claim is being made.

**Which claims, settled by the specification** (read 2026-12-08). This question used to treat the
choice of claim as open. It is not: section 7 of the specification requires *"prevencion de data
leakage, especialmente entre sesiones y participantes"* and *"evaluacion de la generalizacion entre
personas y dispositivos"*. So **all three claims are in scope by the owner's own statement** —
unseen participant, unseen session, unseen device — and the protocol needs one rule for each rather
than a single rule to be chosen between them.

The same section adds a fourth requirement that belongs here: *"un resultado de alta precision
sobre un unico dataset no sera suficiente para considerar validado el modelo"*. A metric from one
dataset is a result; validation needs more than one.

What the datasheets say each candidate can actually support:

| Claim | DS-001 | DS-002 | DS-003 |
|---|---|---|---|
| Unseen participant | yes, 124 | yes, 15 — so leave-one-participant-out, not a single split | yes, 18 |
| Unseen session | not stated as sessions | **yes, and only here**: 2 per participant, counted on 2026-12-08 — so two folds, both reported | **no** — one session per participant |
| Unseen device | only across datasets: 64-ch Brain Products vs 62-ch ActiCHamp vs 19-ch mobile at 250 Hz | | |

So the device claim is only testable **between** datasets, which is the same reason the
specification asks for more than one.

**What would settle it:** a written split policy in a validation protocol document, one rule per
generalisation claim (unseen participant, unseen session, unseen device), **and a test that fails
if a split places epochs of the same participant on both sides.** The test is the part that makes
it real; the prose alone has never stopped a leak.

## Q-004 — What is the baseline each result must beat?

**Status:** open · blocks interpreting any metric

An accuracy figure means nothing on its own. It needs a trivial baseline (majority class, a single
band-power feature) and, where one exists, a published result on the same dataset and the same
split.

**What would settle it:** per dataset, the trivial baseline computed and recorded in the
experiment record, and the published reference cited with its split, so the comparison is honest
rather than flattering.

## Q-005 — Which metric, and how is uncertainty reported?

**Status:** open

Accuracy on balanced conditions, balanced accuracy, AUC, or a regression error are different
claims. A single number without a confidence interval over participants hides the between-subject
variability that is the whole point of this project.

**What would settle it:** the metric and the uncertainty estimator chosen, with the reason, and a
rule that a reported metric always carries its spread across participants.

## Q-006 — Does anything transfer across devices and montages?

**Status:** open · gates the Cognitive Digital Twin

The candidates range from 19 to 64 channels with different montages and hardware. Whether a model
trained on one transfers to another is an empirical question, and the long-term product depends on
the answer.

**What would settle it:** a cross-dataset evaluation, with the result reported whichever way it
comes out. A negative result here is a finding, not a failure.

## Q-007 — What rejects a recording?

**Status:** open · blocks preprocessing

Artifact handling is where a pipeline can quietly manufacture a result: aggressive rejection that
correlates with condition will produce a classifier that detects the rejection, not the workload.

**What would settle it:** written, fixed quality criteria applied identically to all conditions,
with the proportion rejected per condition reported so that an asymmetry is visible.
