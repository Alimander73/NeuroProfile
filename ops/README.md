# Operational records

What the factory did, as opposed to what the repository contains. Written by the factory, never by
an agent: `ops/runs/` is on the protected list in `../.claude/hooks/guard_paths.py`, so a run
cannot edit its own record.

## `runs/`

One file per month, `YYYY-MM.jsonl`, append-only, one JSON object per line. One file per month for
the same reason the logbook has one file per entry: two runs must never contend for the same path.

Every row carries `run_id`, `agent`, `task`, `branch`, `started`, `finished`, `outcome`, `turns`,
`usd` and `host`. `../factory/ledger.py` refuses to write a row that is missing any of them, because
the ledger exists so that **no metric is reported without the run that produced it**, and a row
missing its cost is exactly the row somebody would later quote as evidence.

`host` is the tenth and it arrived with [ADR-0005](../docs/architecture/adr/0005-one-launching-machine.md),
point 3. One machine launches the factory — `global.launch_host` in `../factory/budgets.yaml` — and
the orchestrator refuses to start anywhere else; but that gate is only as strong as the orchestrator
being the only launcher, so a run from the wrong machine has to be **visible afterwards** as well as
refused beforehand. A ledger that could not say where a row came from would leave the budget
undercounting silently, which is the failure that ADR describes.

`outcome` is one of `finished`, `failed`, `cut_by_budget`, `cut_by_turns`, `rate_limited` or
`stopped`.

## `traces/`

One file per run, `<run_id>.txt`, holding the command, the exit code and the child's stdout and
stderr. **Gitignored on purpose.** What is versioned is the row, which is the claim; the trace is
the console output behind it, it can be large, and it is what a person reads when a row says
`failed`. It is written beside `runs/` rather than inside it so that the protected path stays
exactly the ledger.

## What this is for

Three questions, none of which can be answered from a conversation:

- What did the factory cost, and which agent spent it? The budgets in `../factory/budgets.yaml` are
  revised against these rows, and every number there carries the date and the measurement.
- Was a reported figure produced by a run that actually happened?
- Has an agent earned the next rung? `auto_merge` starts at `false` (ADR-0004, point 9) and moves
  on evidence from here, never by decree.
