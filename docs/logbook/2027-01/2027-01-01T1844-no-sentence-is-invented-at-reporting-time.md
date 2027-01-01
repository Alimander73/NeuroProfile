---
date: 2027-01-01
type: decision
refs: [PRD-005, RF-11, RF-13, CA-7, Q-007, Q-014, "#189", "#196", "#198", "#206"]
---

# No sentence is invented at reporting time

Story `#206`. What the features carried and what the result may not claim now travel with it, and
**no sentence here is this module's own**: every caveat is one `provenance.py` wrote into the file
beside the table, or one of `PRD-005` §3's three, quoted with where it was decided.

*A caveat invented at reporting time is a caveat nobody agreed to and nothing tests.*

## Measured first: where the per-band rejection actually lives

`CA-7` wants the proportion rejected **per difficulty band**, and the first reading of the code
said it could not be had: the rejected epochs are **not in the table**, because they were
rejected, and `RF-15` forbids a second extraction path that could recount them.

Writing a table with the fixture and reading the file beside it settled it: the **`caveat
rejection` sentence already carries them**, per band, zero as zero, each criterion apart. So the
requirement is satisfiable from what `PRD-004` already writes, and nothing in `signal/` needs to
change - which §3 puts out of scope anyway.

**The seam is that this parses a sentence**, and that is named rather than hidden. The strict
reading is the price: a sentence that stops matching the pattern is **refused**, never read as a
result with no rejection in it. An absent number and a zero are indistinguishable to a reader and
opposite in meaning.

## A caveat that differs per epoch is carried in full

The first version kept **one** sentence per caveat subject, and a test caught it: the `label`
caveat names *the band of the epoch it is about*, so there are seven of them and keeping the
first would assert of every epoch something true of one.

That is **exactly the defect `#189` found** in `reporting.py`'s `_once` set - *written once for a
dataset holding a floor participant, each of them asserts of 149,640 rows something true of some*
- arriving by another door. Every distinct sentence is carried now, and a test asserts the label
caveat has more than one so the check is not vacuous.

The rejection caveat is the opposite case and is checked the opposite way: `Q-007`'s rule is over
the whole dataset, so **two different rejection sentences mean two datasets were read**, and that
is refused.

## Carried unchanged, including what is stale

`#196` is open and some of these sentences name the superseded **0.269**. **Carrying them
unchanged is the requirement**, not an oversight: fixing them here would make this story that
issue, and if the fix lands first this story inherits the corrected text with nothing else
changing.

Reported and not fixed, the same shape and a different issue: the `not-a-result` caveat says
*"a baseline (Q-004, open) and a way of expressing uncertainty (Q-005, open)"*, and **both closed
on 2026-12-29**. It travels onto every result until someone corrects it in `provenance.py`.

## A fourth empty test, caught by its own shape

`covers((), [])` was written as `covers(inherited_from([]) if False else (), [])` - an expression
that cannot fail. **Fourth of this shape today.** It now checks three cases including the
refusing one. The pattern named in `#203`'s entry keeps recurring, and recurring in tests I wrote
after naming it.

`uv run pytest`: 1548 passed, 5 skipped. `ruff check`, `ruff format --check` and `mypy` clean.
