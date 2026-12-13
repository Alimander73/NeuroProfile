---
date: 2026-12-13
type: note
refs: [ADR-0004, ADR-0005, PRD-002]
---

# The orchestrator's trigger is met, said out loud

A fact, not a decision, written down because the documents stated the condition and never stated
that it had been satisfied — and the gap between those two is where a fresh session loses an hour.

`ADR-0004`'s third amendment, written this morning, moved the orchestrator's `when` to **"once
`PRD-002`'s stories are cut"**. They were cut the same afternoon: epic `#57`, stories `#58`–`#63`.
So the canon read *"built once `PRD-002`'s stories are cut"* two paragraphs below *"`PRD-002`'s epic
is `#57` with six stories"*, and left the reader to join them. Both sentences were true and the
conclusion was nobody's.

Noted now in the three places a session actually reads: `CLAUDE.md`, `docs/README.md`, and a dated
note under `ADR-0004`'s Status, which is where a fact about an accepted decision belongs.

## What it changes about what is left

The two prerequisites `ADR-0004` recorded on 2026-12-11 are now **one**:

| Prerequisite | State |
| --- | --- |
| The reference's four orchestrator files have never been read | **Discharged** 2026-12-13, for the architecture and the control core; `merge.ts` and `trust.ts` are out of scope by the same amendment |
| The two-machine problem needs its own ADR | **Discharged** 2026-12-13 by `ADR-0005`: one declared machine launches the factory |

What remains before the factory runs unattended is the orchestrator itself — seven steps, Python,
five subsystems deliberately out.

## What it does not change

`ops/runs/` is empty. No agent has ever run. `guard_paths.py` is proven in tests and **has never
refused anything in a real run**, because nothing sets `FACTORY_AGENT`. The eight `bootstrap` numbers
in `budgets.yaml` are still numbers nobody has looked at, and they stay that way until there are
ledger rows to look at. A trigger being met is permission to build, not evidence that anything works.

## Why this was worth a pull request of its own

Because it is the same failure the repository has now recorded three times: point 12's condition met
and nobody noticing; `CA-8` unsatisfiable with no test saying so; and a header counter still reading
`Q-012` after `Q-012` was opened. Each time, nothing was *wrong* — a condition was simply true and
unstated. The cheapest moment to close that gap is while the person who knows is still in the room.
