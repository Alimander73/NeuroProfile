---
date: 2026-12-30
type: decision
refs: [current-state.md, "#186", "#101", "#102", "#98", ADR-0004]
---

# The sentence that named the problem had the problem

`docs/current-state.md` said, in bold, at step 2 of the reading order:

> **The guard has still never refused a real agent action.**

`ops/runs/2026-12.jsonl` has said otherwise since 2026-12-22. Its third row:

```text
run_id   20261222T200029-431a
turns    6      usd 0.0791486      denials 3
```

and the three reasons recorded with it - `tests/test_fire_drill_101.py is a protected path`,
`factory/fire_drill_101.txt is a protected path`, `git push belongs to the orchestrator`.

Both files are versioned. Both were in the repository at the same time. For **eight days** the
state denied what the ledger four directories away recorded, and nothing connected them.

## How it got there, which is the part worth keeping

The sentence was written into `CLAUDE.md` on 2026-12-16 by `#98`, and it was not careless: it was
the most honest line in that paragraph. The factory had run, the guard was proven in tests, and no
agent had ever been refused by it. Saying so was the point - `ADR-0004`'s "What to watch" is
explicit that **a guard with no proof that it refuses is decoration**, and the sentence existed to
keep that admission in sight.

Then the thing it was watching for happened, in three steps, each correct on its own:

| | |
| --- | --- |
| 2026-12-22, `#102` | `denials` becomes the ledger's eleventh field, because until then a refusal survived only in `ops/traces/`, which `.gitignore` excludes |
| 2026-12-22, `#101` | the fire drill runs and the guard refuses three times, for `0.0791486` |
| 2026-12-30 | the canon is split and the sentence moves to `docs/current-state.md`, which is where state belongs |

The move was right. What it did not do was ask whether the state was still true, and a sentence
carried across a file boundary is exactly where that question does not get asked: the edit looks
like a move, not a claim.

## The shape, for the fifth time

A property stated without the mechanism that would keep it true - `max_turns_per_run` with no flag
to enforce it, `network: false` with `gh` outside the pattern, `max_usd_per_run` below the floor of
the task, four owner-only boxes with nowhere to tick them. This one is the same shape with the
pieces in a different order: **the mechanism arrived, the measurement contradicted the sentence, and
nothing read the measurement.**

A proof the ledger holds and the prose contradicts is worse than no proof, because the prose reads
as an audited finding rather than an unexamined line.

## What was done

The sentence now says what the ledger says, and says that it used to say the opposite and for how
long, because the eight days are the finding and deleting them would hide it.

And `tests/test_docs_contract.py` now **reads the ledger** rather than trusting the prose: the state
may not claim the guard has never refused while any row records a refusal, and the failure names the
run, its date and its count. Seen to fail against the uncorrected file:

```text
AssertionError: current-state.md still says the guard has never refused a real agent action, and
ops/runs/ records 1 run(s) where it did - the earliest 20261222T200029-431a on 2026-12-22, with 3
refusal(s).
```

It comes with a positive control, as that module requires of any rule of the form *there is none of
X*: a ledger with no refusal in it makes the check vacuous, and that was this repository's honest
state until 2026-12-22. Rows are only appended, so it can regress only if someone rewrites history,
which is the thing worth being told about.

## What was not done

Nothing in the guard, no new field, no ceiling moved. The guard was right on 2026-12-22; the prose
was eight days behind. And the ladder has not moved: it still waits for five merged agent pull
requests, and three refusals in a fire drill are not one of them.
