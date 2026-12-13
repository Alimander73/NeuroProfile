---
date: 2026-12-13
type: milestone
refs: [ADR-0004, ADR-0005, ADR-0002, issue-79]
---

# The factory has a launcher, so the guard stops being a dormant script

Fourth of the five pieces cut today, and the one the other four were waiting for. `ADR-0004` points
4, 5, 6, 7, 8 and 11, and points 4 and 5 of its 2026-12-13 amendment: **seven steps, five subsystems
left out, five details copied verbatim.** `ADR-0005` point 4: two invocations that launch nothing.

## Why this piece and not an agent first

`.claude/hooks/guard_paths.py` returns 0 **before parsing anything** when `FACTORY_AGENT` is absent,
and nothing in this repository set that variable. So every declared `write_paths`, every refused
command and every gate of `ADR-0004` was prose — the sentence `ADR-0004`'s 2026-12-11 amendment used
to postpone the first agent, and the reason the owner accepted on 2026-12-13 that the sequencing is
orchestrator first, then the agent.

`factory/orchestrator.py` is the only thing that sets it. That one assertion is the first test in
`tests/test_orchestrator.py` and it carries a docstring saying what its failure would mean: *a run
executes with the guard switched off.*

## What it is

A wrapper around the Claude Code CLI in headless mode, **reimplemented in Python** because
`ADR-0002` reserves Node for `web/`. `uv run python -m factory.run --agent <name> --task <text>`,
with `--status` and `--dry-run` beside it. Exit codes, because a scheduler reads those: `0` did what
was asked, `1` a gate refused and said why, `2` the run started and failed.

Seven steps: the gates of `#78`; a worktree on `agent/<agent>/<run_id>`; the launch with the agent's
limits; the trace; the close; the pull request if the run finished and `auto_pr` is on; and exactly
one ledger row.

The five verbatim details, each one operational scar tissue:

1. **`FACTORY_AGENT` in the child's environment** — see above.
2. **A shell that is not the person's.** Implemented as an **allowlist**, `PASSED_THROUGH`: the
   child's environment is built rather than inherited, so `SHELL`, `ZDOTDIR`, `BASH_ENV` and `ENV`
   never reach it — and neither does anything else nobody thought of, which a filter would have let
   through. Removing variables rather than setting a shell path is also what keeps it portable: a
   `/bin/sh` would not exist on Windows.
3. **One retry when authentication fails**, because an interactive session rotates the token. One,
   not a loop — two tests, the second asserting it does *not* retry twice.
4. **The worktree cut from `origin/main` and not `HEAD`**, so a run never inherits what the
   launching checkout has half-finished.
5. **A merge commit, never a squash** — which lives in the pull request this opens, since nothing
   here merges.

`FACTORY_REPO` is the **worktree** and not the main checkout, because the guard resolves every path
against it: point it at the checkout and every legitimate write inside the worktree looks like an
escape. That has its own test.

## Five deliberate breaks, each seen to fail

`workflow.md`'s factory track: *the test that must be seen to fail is not waived — for the factory
it is the whole point.* So the module was broken five times, one property at a time, and restored:

| What was broken | Red |
| --- | --- |
| the child no longer carries `FACTORY_AGENT` | 2 failed, 42 passed |
| the worktree is cut from `HEAD` | 1 failed, 43 passed |
| the child inherits the person's whole environment | 5 failed, 39 passed |
| an unreported cost is recorded as zero | 1 failed, 43 passed |
| a refused gate no longer stops the run | 5 failed, 39 passed |

The third break is the one worth reading: all five parametrised cases went red, `ANTHROPIC_API_KEY`
among them, which is the shape of leak an allowlist prevents and a filter does not.

Restored: `725 passed, 3 skipped` against the 681 of `#78`'s branch; `ruff check .`,
`ruff format --check .` and `mypy` clean.

## Three decisions taken inside this piece, because nothing above decided them

**A cost the CLI does not report is recorded as the ceiling, not as zero.** `ADR-0005`'s failure
mode is a budget that **stops counting silently**; a budget that overcounts only refuses too early.
So an unparseable result writes the agent's own `max_usd_per_run` — the bound the CLI itself was
given — with `metrics_reported: false` beside it, so that nobody later quotes the bound as a
measurement. That flag is the "nothing is invented" rule applied to a number the orchestrator could
not observe.

**Concurrency is counted from `git worktree list`, not from a lock file.** A lock goes stale when a
run is killed; a worktree does not lie about being there. The cost is in the other direction and is
recorded rather than hidden: a crashed run leaves its worktree and the next run is **refused** until
a person removes it. For a brake that is the right direction, and `--status` shows it.

**An agent that declares no `permission_mode` is refused.** The CLI has a default and it is not this
file's to assume. `#81`'s entry declares it.

## What this does not prove, stated because it is the next thing someone will assume

**The Claude Code CLI is not installed on this machine.** `which claude` finds nothing, `npm ls -g`
lists only `corepack` and `npm`, and `/Applications/Claude.app` ships no `cli.js`. So the *spelling
of the CLI's flags* comes from the reference's `buildCommand` as recorded in this repository's
logbook of 2026-12-13 and **has never been executed**. They are collected in one `FLAGS` mapping so
that the first real run corrects one place and not seven, and that run is the thing that will first
prove them. Every test here asserts what the orchestrator *builds*, which is a different claim from
what the CLI *accepts*, and the module's docstring says so.

`ops/runs/` is therefore **still empty**. Installing the CLI and spending the first money are the
owner's, and the first real run is also the box in `definition-of-done.md` that only he can tick.
