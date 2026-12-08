---
date: 2026-12-08
type: note
refs: [Q-001, Q-003, DS-002]
---

# A fact was settled in one place and left stale in four others

## What was wrong

`DS-002`'s session count was settled on 2026-12-08 by listing the subject directories: all 15
participants hold exactly `ses-1` and `ses-2`. That measurement was written into the body of the
datasheet, under the inconsistency it resolved.

It was never propagated. Four places still told the reader the count was unknown, and one of them
is the paragraph the owner reads in order to decide:

| Where | What it still said |
| --- | --- |
| `DS-002`, *What this sheet recommends the owner weigh* | "a derivative whose session count this review could not confirm" |
| `DS-002`, *Leakage, two kinds* | "the session count must first be established (see above)" — while "above" now says it is settled |
| `open-questions.md`, `Q-001` table | "its session count could not be confirmed" |
| `open-questions.md`, `Q-003` claim table | "count the sessions first: its metadata and the specification say 2, the literature says 3" |

The owner was about to give the three verdicts that close `Q-001`. One of those verdicts would
have been taken against a summary that understated what is actually known about the dataset, and
specifically about the one capability that distinguishes it from the other two.

## What was changed

The four references now state the measured count, and say what follows from it: `DS-002` is the
**only** candidate that can support a session-wise claim, and it supports it **weakly**, because
two sessions give exactly two folds — so C-2 of the validation protocol requires both directions
reported rather than averaged.

The "Before resolution" paragraph inside the datasheet was **not** touched. It is explicitly
marked as the record of what the discrepancy looked like before it was resolved, and keeping it is
the point.

## Why this is a note and not a decision

Nothing was decided. A measured fact already on the record was carried to the places that
referenced it. No verdict was filled in; all three Decision sections still read *pending the
owner*, which is where the canon puts them.

## The pattern, for the fourth time in eleven days

A fact was established, written down once, and the places that depended on it were not updated.
Nothing failed, nothing was red, and the document contradicted itself in the direction of knowing
less than the project actually knows.

This is the same shape as the three failures already on the record — the link checker that could
not fail, the guard whose wiring nothing asserted, the stacked pull request that would have
reported success. In every case the artefact looked healthy and the property did not hold.

What the earlier three had, and this did not, is a control. The documentation contract in
`tests/test_docs_contract.py` asserts that links resolve and that identifier series are
well-formed; it cannot assert that two prose summaries of the same fact agree, and probably should
not try.

So the honest conclusion is narrower than "add a test": **a fact settled mid-review has to be
propagated in the same commit that settles it**, because no check is going to catch the drift
afterwards. That is a working rule, not an assertion, and it is recorded here as such.

## What was measured

| Claim | Command |
| --- | --- |
| The suite still passes, 116 tests | `uv run --frozen pytest -q` |
| Lint clean | `uv run --frozen ruff check .` |
| No stale reference survives outside the preserved record | `grep -rn "could not be confirmed\|count the sessions first\|must first be established" docs/` |

## Pending

The three verdicts on `DS-001`, `DS-002` and `DS-003` remain the owner's, and `Q-001` waits only
on them.
