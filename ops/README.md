# Operational records

What the factory did, as opposed to what the repository contains. Written by the factory, never by
an agent: `ops/runs/` is on the protected list in `../.claude/hooks/guard_paths.py`, so a run
cannot edit its own record.

## `runs/`

One file per month, `YYYY-MM.jsonl`, append-only, one JSON object per line. One file per month for
the same reason the logbook has one file per entry: two runs must never contend for the same path.

Every row carries `run_id`, `agent`, `task`, `branch`, `started`, `finished`, `outcome`, `turns`,
`usd`, `host`, `denials` and `commits`. `../factory/ledger.py` refuses to write a row that is missing any of
them, because the ledger exists so that **no metric is reported without the run that produced it**,
and a row missing its cost is exactly the row somebody would later quote as evidence.

`host` is the tenth and it arrived with [ADR-0005](../docs/architecture/adr/0005-one-launching-machine.md),
point 3. One machine launches the factory — `global.launch_host` in `../factory/budgets.yaml` — and
the orchestrator refuses to start anywhere else; but that gate is only as strong as the orchestrator
being the only launcher, so a run from the wrong machine has to be **visible afterwards** as well as
refused beforehand. A ledger that could not say where a row came from would leave the budget
undercounting silently, which is the failure that ADR describes.

There is a second reason a row can be missing, and it is not a gap in the record: **a refused run
writes no row at all.** The ledger records runs, and a run that never started is not one. Ten gates
can refuse — the `STOP` file, an undeclared agent, the wrong machine, the hours, the runs today, the
spend this period, the runs in flight, and since issue `#103` **the commit of the checkout that is
launching**. That last one is the one with no trace here by design: `../factory/run.py` imports the
orchestrator from the checkout the file sits in while the run's worktree is cut from `origin/main`,
so a launching checkout on another commit decides a run it is not the code for. On 2026-12-22 that
would have written a row reading `finished`, with `denials` filled in by a `ledger` whose `REQUIRED`
did not yet have the key and a guard that had never been told where to record anything. The row
would have looked right. It is refused beforehand instead, and the refusal names both commits.

`denials` is the eleventh and it arrived with issue `#101`, for the reason named in
[ADR-0004](../docs/architecture/adr/0004-the-agent-factory.md)'s *What to watch*: *a guard with no
proof that it refuses is decoration*. It counts the tool calls `../.claude/hooks/guard_paths.py`
refused during the run, read from the denial log described below; `denial_reasons` carries their
reasons, so the row is evidence and not only a number. **Zero is a claim and absence is not**, which
is why the field is required rather than written only when something was refused: otherwise a run
that was refused nothing and a run nobody measured would read the same.

`cli_permission_denials` sits beside it and is **not** the same number. It is what the Claude Code
CLI reported in its own `permission_denials`, or `null` when it reported nothing usable. The guard's
own count is the one this repository owns.

**Measured on 2026-12-22, by the first row that carries both.** Whether a `PreToolUse` hook exiting
2 is counted in that field could not be read from the installed binary, so the two figures in one
row were put there to measure it. The fire drill's row — `20261222T200029-431a` — reads `denials: 3`
and `cli_permission_denials: 3`, and the trace carries the CLI's three entries with their
`tool_name`, `tool_use_id` and attempted content: **a `PreToolUse` hook exiting 2 does reach
`permission_denials` in Claude Code 2.1.346.** The two fields are a cross-check from here on, not an
open question; keeping both is still right, for the reason `#101` gave — the count this repository
owns is the one it writes.

`commits` is the twelfth and it arrived with issue `#106`, which the fire drill of 2026-12-22
found: the agent wrote the logbook entry it was asked for, nobody committed it, and the run's
worktree was removed with the file inside. The branch carried no commits, `pull_request` was empty
because `gh pr create` had nothing to open, and **the row could not say any of that** — a run that
produced nothing and a run whose work was thrown away read exactly the same. The field counts
`origin/main..<branch>`, so it is the work that survived rather than the work that was attempted.
Zero is a claim and absence is not, as for `denials` above.

Since the same issue the orchestrator commits what an agent leaves behind, before the worktree
goes, and the message of such a commit says so. So `commits: 1` on a row whose branch holds one
rescue commit is a run that did the work and forgot to save it; the row gives the count and the
branch gives which of the two happened.

`outcome` is one of `finished`, `failed`, `cut_by_budget`, `cut_by_turns`, `rate_limited` or
`stopped`.

## `traces/`

One file per run, `<run_id>.txt`, holding the command, the exit code and the child's stdout and
stderr. **Gitignored on purpose.** What is versioned is the row, which is the claim; the trace is
the console output behind it, it can be large, and it is what a person reads when a row says
`failed`. It is written beside `runs/` rather than inside it so that the protected path stays
exactly the ledger.

Beside it, one more file per run since issue `#101`: `<run_id>.denials.jsonl`, one JSON object per
refusal — when, which agent, which run, which tool, what it tried, and the guard's reason. The
guard writes it and this directory is where it has to go, for the reasons above and one more: the
run's worktree is removed before the row is built, so a log kept inside it would be deleted by the
run that produced it and every refused run would read zero. Gitignored like the trace, and for the
same reason — what the repository versions is the count and the reasons, in the row.

## What this is for

Four questions, none of which can be answered from a conversation:

- What did the factory cost, and which agent spent it? The budgets in `../factory/budgets.yaml` are
  revised against these rows, and every number there carries the date and the measurement.
- Was a reported figure produced by a run that actually happened?
- Did the guard refuse anything, and what? Before issue `#101` no versioned file could answer that,
  and `CLAUDE.md` said so in bold.
- Has an agent earned the next rung? `auto_merge` starts at `false` (ADR-0004, point 9) and moves
  on evidence from here, never by decree.
