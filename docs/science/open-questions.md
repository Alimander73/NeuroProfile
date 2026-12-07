# Open scientific questions

What this project does **not** know yet. Anything downstream of an open question is not settled
either, and no model work starts on top of one.

Identifiers are never reused and never renumbered. **Next free identifier: `Q-008`.**

Each question states what would settle it, because a question with no answerable test is an
opinion.

---

## Q-001 — Which of the candidate datasets actually qualify?

**Status:** open · blocks ingestion and PRD-001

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

## Q-003 — Which split prevents leakage, and is it enough?

**Status:** open · blocks every reported metric

Segments from one recording are highly correlated, so a random split over epochs inflates any
score. The plausible options are splitting by participant, by session, or both, and the right
choice depends on which generalisation claim is being made.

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
