---
date: 2027-01-01
type: decision
refs: [PRD-005, RF-1, RF-19, RF-21, CA-12, C-1, Q-005, Q-014, "#198", "#207"]
---

# A rule with nothing judging it is the shape `RF-1` exists to refuse

Story `#207`, the last of epic `#198`, and **the only one whose subject does not exist**. `RF-21`
is the rule for the PRD that first selects a hyperparameter, and **nothing in `PRD-005` selects
anything**: `RF-19`'s `alpha=1.0` stays frozen, no grid and no candidate value is named, and §3
still excludes the execution.

`Q-005`'s closure sent the question here in its own words - *whether the selection is a nested
cross-validation or something else belongs to the PRD that first fits a model* - and the owner
answered `E3`. **Answering a question and running the thing are two different things.**

## Why this is code and not a paragraph

`CA-12` asked for each clause to be *a test that fails before it passes, on a stub that selects*,
and gave the reason: until a PRD selects something, **that stub is the only thing these tests have
to judge**. This repository found the same defect **nine times in the nine days to 2026-12-31**,
always a property stated without the mechanism that would keep it true. This is the mechanism
arriving **with** the property for once, instead of a PRD later.

So `selection.py` **judges a selection that has already happened** rather than performing one, and
`tests/` holds four deliberately wrong selectors - one that pools scores across folds, one whose
inner split splits a participant's epochs, one that tunes the result and not the floor, one that
reports a selected value as a constant. Each is seen to fail against its own clause **and to pass
the others**, and an honest selection passes all four - without which four refusals would prove
only that the module refuses everything.

## The clause that is not obvious

Clause 3 - *whatever selection the result gets, `RF-1`'s floor gets the same* - **exists only
because `B` was answered before `E`.** `RF-19` ties the floor's machinery to the result's *so that
the difference between them is the feature set and never the machinery*. A tuned result against an
untuned floor makes that sentence false and **inflates the result against its own floor**, and
nothing else in the repository would have caught it.

Clause 1 is checked **apart** from clause 2 because `RF-21` says pooling is leakage *whether or not
the inner split is honest*, and a test asserts exactly that case: an honest inner split, pooled
scores, refused.

## The risk, which is in the module and not only in the PRD

**A rule written before anything has been fitted can be a rule decided ahead of the evidence** -
the defect that kept `Q-014` asleep for eleven days. The defence is not that the rule is obviously
right: **none of the four clauses is new.** Three restate `C-1` and `RF-19` at the exact place
selection would break them, and the fourth is `RF-12`'s own rule applied to a value that does not
exist yet. A later PRD that finds a clause wrong **amends `RF-21` visibly** rather than writing a
fresh rule around it.

## A fifth empty assertion, and the last

`test_every_clause_is_named_in_a_message` asserted `clause == clause.lower()`, which is a fact
about capitalisation and about nothing else. It is now a property the other tests **depend on**:
no clause is a substring of another, because each of them matches a refusal by its clause's text
and a contained clause would let a test for the wrong one pass against the right refusal.

Five of these in one day. The ones that were caught were caught by running them, by a reviewer's
eye, or by the data refusing to cooperate - **never by a rule**. That is worth its own issue and
not another sentence in a logbook entry.

## What the epic did not do

**No command runs this pipeline.** Nine stories built a reader, a splitter, an estimator, a
metric, three floors, a record, the caveats and a selection rule - and **nothing has been run on
`DS-003`**. `ops/experiments/` is empty, no result exists, and no figure from this repository may
be reported.

`uv run pytest`: 1571 passed, 5 skipped. `ruff check`, `ruff format --check` and `mypy` clean.
