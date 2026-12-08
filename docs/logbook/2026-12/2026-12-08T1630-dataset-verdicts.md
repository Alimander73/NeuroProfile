---
date: 2026-12-08
type: decision
refs: [Q-001, Q-002, DS-001, DS-002, DS-003, ADR-0003]
---

# The three verdicts, and `Q-001` closed

## The decision

Taken by the owner on 2026-12-08, on the agent's written recommendation, after the owner chose to
read the three publications rather than waive the specification's §6 requirement. The
recommendation was the agent's; the decision is the owner's, as the canon requires.

| Dataset | Verdict | Position |
| --- | --- | --- |
| `DS-003` — OpenNeuro `ds007262`, graded arithmetic | **IN, and first** | `PRD-001` ingests this one, alone |
| `DS-002` — MOABB derivative `nm000206` | **OUT** | rejected |
| Original **COG-BCI** release on Zenodo | **adopted in direction** | second; needs `DS-004` |
| `DS-001` — OpenNeuro `ds008302`, digit span | **IN, conditionally** | third; not ingested yet |

`Q-001` is **closed** — the second question in `open-questions.md` to close.

## Why `DS-003` first, which reverses the agent's own earlier advice

An hour before the verdicts the agent had recommended `DS-002` as the development dataset, on the
grounds that its label was the only unambiguously interpretable one. Reading the publications
reversed that, for a reason that was not visible before:

**`DS-003` is the only candidate that arrives with an honest number to beat under the split this
project actually requires.** Booth, Mehmood and Zeinali (2026) report 0.269 mean best-balanced
accuracy under group-holdout, alongside 0.321 pooled-stratified and 0.382 within-participant, and
state plainly that only the first may be cited as generalisation.

`DS-002`'s better-known 69.40% is a within-participant score. It cannot be compared to a
cross-participant result of ours in either direction — not as a target to beat, not as a floor.
A first pipeline measured against it would produce a number nobody could interpret.

Supporting reasons, which would not have been enough on their own: its benchmark **preprocesses
inside each fold** and publishes the pipeline, so `C-1`'s implementation has a published reference
for the one rule this repository holds without a control; CC0, so no obligation propagates while
the pipeline is still being got wrong; difficulty **randomised** across seven ordered bands, the
only candidate where nominal difficulty is not confounded with time; and a cohort of 13–15, which
for an *ingestion* PRD makes iteration cheap rather than making the dataset weak.

## Why the derivative was rejected and its source adopted instead

The MOABB conversion is not an older version of COG-BCI. It is a fraction of it: 15 participants
of 29, 2 sessions of 3, 1 task of 4, and none of the subjective label.

The deciding item was the **N-back**, which is in the source and not in the derivative. The three
MATB-II levels are three different *combinations of subtasks*, so a classifier separating them may
be detecting which subtasks are active rather than workload — and the paper's own authors invoke
exactly that to explain why MATB-II outscored the N-back. The N-back holds the visual stimulus and
the motor response constant. If "the model detects workload" is to be defensible anywhere in this
portfolio, it is there.

Then: three sessions **one week apart** makes `C-2` a real claim rather than two folds; the
**RSME** is the only route in the whole portfolio to a perceived-load label, and the paper measures
it falling across sessions at constant difficulty, which is an empirical argument for `C-2` rather
than a theoretical one; and nearly twice the participants.

## Why `DS-001` is third, and what that cost

It is the candidate closest to what this project says it is for. Span versus span+1 **is** load
relative to the individual's own capacity, and at 123–124 participants it is the only candidate
where `Q-005`'s between-participant spread can be estimated seriously.

It is third for one reason, and the reason is the canon: **its staircase rule cannot be read.**
bioRxiv refuses automated access and the preprint is not in PubMed Central, so the adaptation rule
is known only as *"approximately 70% correct full-sequence recall"*, from the abstract. Building
the label pipeline on that would be inventing the part that matters most.

Its verdict therefore carries an explicit condition with two exits: the Methods become readable, or
the owner accepts the gap **in writing**. Neither has happened, and the second is not an agent's to
take.

## The obligation this creates, recorded because it is easy to lose

Adopting the original COG-BCI release is **a change of dataset, not an upgrade**. So the rule in
`open-questions.md` applies without exception — *a dataset with no datasheet is not a candidate, it
is a rumour* — and:

> **`DS-004` must be written for the original COG-BCI release before anything is ingested from it.**

It does not exist. Until it does, the verdict above is a decision about direction only. `PRD-001`
lists it as a prerequisite, `docs/README.md` records it, and `ADR-0003`'s separate approval to
**download** has not been given for any dataset.

## What the verdicts changed elsewhere

| File | Change |
| --- | --- |
| The three `Decision` sections | Verdict, decider, date, reason, subset and **conditions of use** filled in; the conditions are part of the verdict, not advice |
| `Q-001` | Closed, with the verdict table and the `DS-004` obligation at the top |
| `Q-002` | **Unblocked.** It used to read "cannot close until the datasets are selected, which is Q-001" |
| `docs/README.md` | PRD-001 now waits on `Q-002` alone, plus `DS-004` |
| `CLAUDE.md` | Current state and the ordered next steps; 3869 bytes against the asserted 8000 ceiling |

## `Q-002` is now the blocker, and it is a harder question than it looks

The three selected datasets do not differ in the *name* of their label. They differ in **kind**:

| Dataset | Dependent variable |
| --- | --- |
| `DS-003` | `Q-value` — nominal **item** difficulty |
| `DS-001` | **span-relative** overload, normalised per person |
| COG-BCI (`DS-004`) | condition **and** a subjective `RSME` rating |

Three different dependent variables. A model trained on one does not answer a question asked of
another, and choosing among them is choosing the hypothesis — which is the owner's by the canon,
not a review an agent can perform.

## Conditions of use, as a single list

Because they are scattered across three sheets and they are the part that will actually be violated:

1. `DS-003`: `Q-value` is reported as nominal item difficulty, never as experienced load. The
   figure to beat is **0.269 group-holdout** — never 0.321 or 0.382.
2. `DS-003`: the manifest is **per modality**; QC retains 13–15 depending on it, so there is no
   single participant list.
3. COG-BCI: **share-alike propagates.** Derived artefacts live in a separate licensed tree from the
   first write; no published feature table mixes it with the CC0 candidates.
4. COG-BCI: **no alpha-based claim is validated on it** — its alpha effect runs opposite to the
   literature, and the authors say so.
5. `DS-001`: no claim about absolute difficulty; sequence length enters **relative to span** or not
   at all, which is a feature decision and not a split decision.
6. `DS-001`: everything from the abstract stays marked unverified.

## What was measured

| Claim | Command |
| --- | --- |
| Contract and suite pass, 116 tests | `uv run --frozen pytest -q` |
| Lint clean | `uv run --frozen ruff check .` |
| The canon is within its ceiling, 3869 of 8000 bytes | `wc -c CLAUDE.md`, asserted by `tests/test_canon_size.py` |

## Pending, and who decides

| Pending | Owner |
| --- | --- |
| `Q-002`: which label this project models | the owner — it is the hypothesis |
| `DS-004` for the original COG-BCI release | whoever writes it, before any ingestion |
| Whether to accept `DS-001`'s unread Methods, in writing | the owner |
| Approval to download anything (`ADR-0003`) | the owner |
| The trivial baselines for `Q-004` | whoever builds the first pipeline |
| A control for the preprocessing-leakage rule in `C-1` — now with a published worked example in `DS-003`'s benchmark | whoever writes the first pipeline |
