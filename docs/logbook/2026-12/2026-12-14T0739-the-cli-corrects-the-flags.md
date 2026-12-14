---
date: 2026-12-14
type: note
refs: [ADR-0004, ADR-0005, issue-87, issue-79]
---

# The CLI was installed, and it rejected a flag the orchestrator had been building

`#85` shipped the orchestrator with a sentence admitting what it could not check: *"the spelling of
the CLI's flags is taken from the reference's `buildCommand` … and has never been executed once.
They are collected in `FLAGS` so that the first real run corrects one mapping rather than seven call
sites, and the run that corrects them is the run that first proves them."*

The owner authorised installing the CLI on 2026-12-14. **It corrected one flag out of seven, and the
one it corrected would have failed every run.**

## What was installed, and measured

```
$ npm install -g @anthropic-ai/claude-code
added 2 packages in 12s
$ which claude
/Users/vincenzomusumeci/.nvm/versions/node/v24.21.0/bin/claude
$ claude --version
2.1.346 (Claude Code)
```

Three readings of `claude --help` on that version:

1. **`--max-turns` is not a flag of this CLI, under that name or any other.** `claude --help | grep
   -i turn` returns six lines and not one of them is an option. The orchestrator emitted it, so
   **every command it built would have been rejected before the agent did anything.**
2. **`--allowed-tools` and `--disallowed-tools` are variadic** — `<tools...>`, aliases of
   `--allowedTools` and `--disallowedTools`. Joined with commas the list becomes **one tool named
   `Read,Grep,Glob,Bash,Write`**, which grants nothing and denies nothing. Each tool is now its own
   argument, which is safe because every list is followed by another option.
3. The other five are exactly as built: `--agent`, `--model`, `--max-budget-usd`,
   `--permission-mode`, `--setting-sources`, `--strict-mcp-config`, `--output-format`.

## The control that replaces the admission

A docstring admitting a gap is not a control. `test_every_flag_the_orchestrator_emits_is_one_the_cli_knows`
reads `claude --help` and fails on anything `FLAGS` names that the CLI does not. It **skips where
the CLI is absent**, which is every CI runner, and runs on the declared machine — which under
`ADR-0005` is the only machine that launches anything, so it is the only machine where the answer
matters.

It found `--max-turns` on its own, independently of the test written for it:

```
E       AssertionError: assert not ['--max-turns']
E       AssertionError: assert ['Read,Grep',...s', 'project'] == ['Read', 'Gre...ash', 'Write']
E       AssertionError: the orchestrator emits flags this CLI does not know: ['--max-turns']
FAILED tests/test_orchestrator.py::test_no_turn_limit_is_emitted_because_the_cli_has_none
FAILED tests/test_orchestrator.py::test_the_tool_lists_arrive_as_separate_arguments
FAILED tests/test_orchestrator.py::test_every_flag_the_orchestrator_emits_is_one_the_cli_knows
```

`744 passed, 3 skipped` after, against `main`'s 740. `ruff check .`, `ruff format --check .` and
`mypy` clean.

## A ceiling that turns out to have no mechanism

`max_turns_per_run: 25` is still declared, and its **value is not touched here — that is the
owner's.** What changed is the comment, which implied an enforcement that does not exist: with no
flag to pass, **this ceiling has no pre-run brake at all.** `max_usd_per_run` is the only one, and
the ledger's `turns` is what checks the turn count after the fact.

Writing that down rather than leaving the number looking enforced is the same rule `ADR-0004`
point 4's amendment states about the guard: *a property stated without its precondition* is the
failure mode this repository keeps finding.

## Two things the CLI told us that are not defects

**The result JSON is the shape `metrics()` parses.** Seen for real, from one minimal call rather
than from documentation: `total_cost_usd`, `num_turns`, `is_error` and `result` all present. A test
now asserts `metrics()` against that literal payload.

**It is not logged in.**

```
"api_error":"no_credential", "result":"Not logged in · Please run /login"
```

So the factory still cannot run. Logging in is the owner's: it is a credential, and nothing in this
repository enters one.

## A fact for whoever writes the scheduler

`claude` lives in `~/.nvm/versions/node/v24.21.0/bin`, which is on an interactive shell's `PATH` and
**not on a `launchd` or Task Scheduler job's**. The orchestrator passes `PATH` through from its
parent (`PASSED_THROUGH`) and deliberately builds nothing, so a scheduled run would start, find no
`claude`, and record a `failed` row at the `max_usd_per_run` bound for a reason that has nothing to
do with the agent. That belongs to `ADR-0004` point 11 and `ADR-0005` point 5 — the scheduling
piece, still deliberately unbuilt — and is written here so it is not discovered at 01:00.

## Where the first run stands

Two things block it and **both are the owner's**: the login above, and `global.allowed_hours`, which
is `01:00-07:00 Europe/Madrid`. It was 07:39 when this was written, so gate 4 refuses correctly:

```
gates:    refused: 07:39 is outside global.allowed_hours '01:00-07:00' in Europe/Madrid
```

Either the run waits for 01:00, or the owner changes that ceiling — which is a number in
`factory/budgets.yaml` and therefore his, not an agent's. `ops/runs/` is still empty.
