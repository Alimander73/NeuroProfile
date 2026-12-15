---
date: 2026-12-14
type: decision
refs: [ADR-0004, ADR-0005, issue-95, issue-93]
---

# A ceiling below the floor of the task is not a budget

`max_usd_per_run: 0.5` was written on 2026-12-13 with the reason *"reading a pull request and writing
one comment"*. It was a reasonable guess. **It was written before a single turn had ever been
measured**, and the first real run measured one.

One turn of `claude-sonnet-5-5` through Claude Code 2.1.346, answering the single word `OK`:

```
claude -p "Reply with exactly: OK" --max-budget-usd 0.05 --output-format json
   is_error= True | total_cost_usd= 0.35685 | num_turns= 1
```

Five probes that evening ranged from `0.0726695` to `0.35685` depending on how much context was
loaded. So `0.5` afforded **one turn and not two**, and one turn cannot be a review: the agent has
to read something and then report what it read. The ceiling guaranteed a `failed` run, and the
ledger would have recorded a budget failure where the real event was a ceiling set below the floor
of the task.

That same probe showed something worse about the brake itself: **`--max-budget-usd` is read after a
turn.** A cap of `0.05` still produced a turn costing `0.35685` and only then refused to continue.
Whatever the number says, the first turn happens. It can refuse the next one; it cannot prevent the
one that overspent.

The owner raised both ceilings on 2026-12-14: `max_usd_per_run` `0.5` → `3.0`, and
`max_usd_per_period` `5` → `15`. The global `20` is untouched, its own comment - *"deliberately too
small. A ceiling that has never been hit"* - still true.

## Why the second number had to move with the first

Left at `5`, a `3.0` run would have meant **one review and a half a month**: a ceiling exhausted the
first time it is used. Raising the per-run ceiling alone is the half-change this repository would
otherwise have made, so there is now an assertion that refuses it -
`test_a_period_affords_more_than_one_run`, which already held before today and must keep holding
after.

Three quarters of the global `20` for a single agent is deliberate while a single agent is declared.
**The day a second one arrives, that is the number that has to come down again**, and it is written
beside it so the next person does not have to rediscover it.

## What these numbers measure, which is the part worth remembering

The owner is signed in with a **subscription** and not a Console account, and has **no overage
billing enabled**. So `total_cost_usd` is an **equivalent** figure - tokens priced at API list prices
- and not a charge. **Nothing in this factory reaches a bill.** When the allowance runs out it stops;
it does not invoice.

What a run really consumes is the owner's **plan allowance: the same usage window he works in**. The
ceilings are a measured, proportional proxy for that window, and the only brake this CLI can
enforce. They are not money.

That matters more than it sounds. The risk a loose factory carries here is **not** a surprise bill,
it is a night run eating the window the owner needs the next morning in his own interactive session.
A number whose unit is misunderstood is the same failure as a number with no reason, so the comment
beside each one now says it: `max_usd_per_run` is not protecting a wallet, it is protecting the
window the owner codes in.

## The test seen to fail

```
E           AssertionError: qa-validation-engineer: max_usd_per_run 0.5 does not afford two turns at 0.35685 each, and one turn cannot be a review
E           assert 0.5 > (2 * 0.35685)
FAILED tests/test_budgets.py::test_a_run_s_ceiling_affords_more_than_one_turn
1 failed, 12 passed
```

The companion passed, which is the point: what failed is the per-run ceiling and nothing else.

The measured figure is a constant with the command that produced it beside it, and the **dearest** of
the five probes is the one used - a ceiling argued from the cheapest observation is not a ceiling.
"More than one turn" is not a number chosen for the test; it is the least the agent's own job
description requires.

## What is still owed

The same thing as before: a review. `#90` is open and green and nobody has read it yet. What has
changed is that the next run can afford to.
