---
date: 2026-12-31
type: decision
refs: [PRD-003, "#185", "#182", RF-10, RF-11, RF-14, RF-17, Q-017]
---

# Three places said the floor was handled, and it was handled in none

`Q-017` closed on 2026-12-23: a participant whose reference window fails `RF-14` **falls to
`RF-10`'s floor, named per participant, and is not excluded**. Exclusion was option C and was
discarded explicitly. `PRD-003` carried that twice, in `RF-10`'s amendment and in `CA-11`.

The pipeline did neither. `reported_tables` called `footing_powers_of` with no branch and no `try`,
`FeatureError` is not a `RefusalError` (`#182` left that undecided on purpose), so one participant's
failed footing **ended the run for all eighteen** — worse than the exclusion `Q-017` rejected,
because the other seventeen got nothing either.

And three places in `src/` said otherwise:

| | |
| --- | --- |
| `reporting.py:310` | `footings_at_the_floor()` — *"Participants whose reference window failed, so `RF-10`'s floor applies to them"* |
| `reporting.py:334` | the walk's report line that names them |
| `rejection.py:434` | `Footing.basis`, which writes *"RF-10's floor: no per-participant normalisation, because …"* |

All three reachable only after `reporting.py:130` had already raised. **Zero of eighteen** footings
fail on `DS-003` — worst `sub-004` at 1.053 % against 2.3 %, loudest `sub-005` at 50.57 µV against
100 — so no run has ever taken the path, and `grep -rn "footings_at_the_floor" tests/` was empty.

## What was missing was a requirement, not only a branch

`RF-17` is `log10(power / footing)`. On the floor there is no footing, so **what the figure is** was
never specified. `#185` put the question and found why nobody had noticed: `RF-10`'s floor has **two
callers**, and only the second is new.

| | Caller | What the floor means | Specified |
| --- | --- | --- | --- |
| 1 | the deliberate option: a whole table unnormalised | every row is on the floor, so the table is homogeneous | since 2026-12-11 |
| 2 | `Q-017`: **one** participant lands here | its rows sit inside an otherwise normalised table | **no** |

Caller 1 never had to answer it because it never mixed.

## The owner's decision, 2026-12-31: option C, no figure

Three options were put with what each costs. **A** — the absolute band power in the `feature`
column — puts two units in one column. **B** — `log10(power)`, the operator with the divisor
dropped — was argued against hardest and the reason is `RF-17`'s own: it keeps the individual's
scale inside the number, the part `C-1` has to survive, and **zero stops meaning anything**. Under
`RF-17` zero means *this epoch matches its own rest*; under B it means *1 V²*. Same column, same
apparent unit, two incompatible meanings, and the second looks like the first.

**C** was chosen: no figure. `feature`, `feature_unit`, `feature_in_decibels`, `footing_power_v2`
and the reconstruction are **absent** — not `0`, not `inf`, not `"n/a"`. The epoch's own band power
and its whole declaration stay, and `normalisation_basis` carries the reason.

It is the answer `RF-17` had already given one requirement away: a footing of zero in a band makes
the ratio undefined, so the figure is *"refused with its reason instead of being emitted as a `0`,
an `inf` or an `"n/a"` string"*. A failed footing is the same undefined ratio arriving by another
door.

Questions 2, 3 and 4 followed: a table-level caveat for a mixed table, the **same file** (`RF-10`'s
own answer for caller 1, and `RF-6`'s 2026-12-28 amendment refused to double the
together-or-neither surface), and a dated amendment before the branch.

## The absence is in the type, which is what makes it hard to lose

`FloorFigure` is **not** a `Feature` and is not convertible into one. A type that could carry a
`log10_ratio` of `0.0` on the floor is exactly the type that would let a reader average it beside a
real one. `ReportedFeature.feature` is now `Feature | FloorFigure` and `mypy --strict` made every
reader of a ratio narrow — six sites in `tests/test_provenance.py`, each now saying out loud that it
is about the normalised path.

`floor_figures_of` refuses a verdict that **passed**, the mirror of `footing_powers_of` refusing one
that failed. Neither path can be taken for the other, which is `CA-11`'s rule read in both
directions.

## Seen to fail

```text
ImportError: cannot import name 'floor_table_of' from 'neuroprofile.signal.provenance'
KeyError: 'epoch_power_v2'
AssertionError: reported_tables never builds a floor table, so a participant whose footing fails
RF-14 still ends the run (Q-017, 2026-12-23; #185, 2026-12-31)
```

Five tests, `1,280 passed` after. One of them is the positive control of a different kind: the floor
path refuses a footing that passed. Another reads `reported_tables` with `ast`, because the
behaviour can be true of a function nobody calls — which is the defect this entry is about.

## What this found and did not decide

A file mixing the two **refuses**. Nine of `SAME_ON_EVERY_ROW`'s twenty keys are the operator's,
and a floor row states none of them, so `Beside` names every missing key rather than writing a value
untrue of some rows. That refusal is correct and it is not the whole answer: whether
`SAME_ON_EVERY_ROW` should be **computed from the rows in hand** rather than declared is a question
about `RF-4` and `RF-6`, and it is the owner's. Raised as its own issue, asserted as current
behaviour here, and unreachable with the real copy either way.

`#182`'s `features.py:534` is settled by this: the exception was never the problem.
