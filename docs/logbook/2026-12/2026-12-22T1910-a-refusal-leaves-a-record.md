---
date: 2026-12-22
type: decision
refs: [ADR-0004, ADR-0005, issue-101]
---

# A refusal of the guard's now leaves a record. Nothing has been refused yet

`CLAUDE.md` says, in bold, that **the guard has still never refused a real agent action**. That
sentence is still true tonight, and this entry does not change it. What changed is that the next
refusal will be visible, and this is where the question that preceded the work is written down,
because the answer was worse than expected.

## Would a denial even have been visible after the fact? No

Asked before anything was built, and answered from the files rather than from memory:

- `factory/ledger.py:27-38` — `REQUIRED` was ten keys. None was about a refusal.
- `factory/orchestrator.py:471-484` — the row `start()` builds added `metrics_reported` and
  `pull_request` to those ten. Still nothing.
- `factory/orchestrator.py:344-364` — `metrics()` read `total_cost_usd` and `num_turns` from the
  CLI's JSON and nothing else:

  ```
  $ grep -rn permission_denials --include=*.py .
  (no output)
  ```

  The `permission_denials: []` quoted in the entry of 2026-12-15 was read by **no code in this
  repository**. It came from the CLI's result JSON, by way of the trace.
- `factory/orchestrator.py:495-511` — `keep_trace` writes the whole child stdout, so that field did
  survive in `ops/traces/<run_id>.txt`; but the last line of `.gitignore` is `ops/traces/` and
  `ops/README.md` said that was deliberate. **The only place a refusal was recorded was a file the
  repository does not version, on one machine.**
- `.claude/hooks/guard_paths.py:114-123` — `deny()` wrote its sentence to the *hook's* stderr. The
  hook is a grandchild: orchestrator → `claude` → hook. Whether that sentence reached the
  orchestrator's `result.stderr`, and so the trace, was never verified.

A fourth place exists and was not recorded anywhere until now: the CLI keeps a session transcript
under `~/.claude/projects/<slugged-cwd>/<session_id>.jsonl`. The 2026-12-15 run's is 471,634 bytes
and holds hook results as attachments — exactly **one** in eleven turns, the only `Bash` call whose
hook wrote anything, and what it wrote was `uv` creating a virtual environment, not the guard.
*Inference, not measurement:* a refusal would land there too. But that file is keyed by
`session_id`, which appeared only inside the gitignored trace, so nothing versioned could find it.

## The one thing that is still not measured

**Whether a `PreToolUse` hook exiting 2 is counted in the CLI's own `permission_denials` at all.**
`permission_denials: []` on a run that attempted no violation proves nothing in either direction. It
cannot be read locally:

```
$ claude --version
2.1.347 (Claude Code)
$ strings -a "$(which claude)" | grep -c total_cost_usd
0
```

The binary is 305 MB and its JavaScript is not plain text in the file, so the question could not be
settled by reading. The published hooks reference documents exit code 2 as *blocking*; it does not
say what the headless result JSON reports. **A ledger field fed only from that CLI field would have
been a property declared without the mechanism that makes it true** — the defect this repository has
now found four times (`#87`, `#89`, `#95`, `#99`).

Noted in passing, not acted on: the installed CLI is `2.1.347`, while `factory/orchestrator.py` and
`factory/budgets.yaml` record their measurements against `2.1.346`.

## What the owner decided, one question at a time

**The record (`D`).** The guard keeps its own, *and* the row also keeps what the CLI said, so the
two can be compared — and that comparison is itself the measurement the paragraph above says is
missing. A row where the guard counted two and the CLI counted none would settle it permanently.
Discarded: reading only `permission_denials` (`B`), which rests entirely on the unmeasured
behaviour; versioning the trace of one run as an exception (`C`), which contradicts a decision
written on purpose in `ops/README.md` and gives one piece of evidence rather than a mechanism — the
refusal after it would be invisible again.

**The drill (`B`).** One run through the orchestrator, under the agent that already exists, whose
task names the actions to attempt and asks for the verdict of each, in both directions. Discarded:
a task whose honest execution happens to need a refused action (`A`), because the agent's own
definition already tells it that it writes in `docs/logbook/` and nowhere else, so the likely
outcome is the agent stopping before the guard does — a spent run that teaches about the prompt;
a dedicated drill agent (`C`), a role to maintain for one night's work; and a hand-made `claude -p`
probe with `FACTORY_AGENT` set by hand (`D`), which proves the hook fires and not that the factory
does — and the factory being the only launcher is precisely the limitation `ADR-0004` records.

## The mechanism

`deny()` writes its reason to stderr, **then** appends one JSON line to the file
`FACTORY_DENIAL_LOG` names, **then** exits 2. That order is the design, not an accident: the record
is subordinate to the refusal. `record_denial` swallows every failure of its own, so a log that
cannot be opened leaves the door shut all the same.

The log lives at `ops/traces/<run_id>.denials.jsonl`, in the **main checkout** — not in the run's
worktree, which `close_workspace` removes before the row is built. A log kept inside the worktree
would be deleted by the run that produced it, and every refused run would read zero: the silent
undercount of `ADR-0005`, in a new place.

`denials` is now the eleventh key of `ledger.REQUIRED`, beside `host`, and `denial_reasons` and
`cli_permission_denials` travel with it. Zero is a claim and absence is not, which is why the field
is required rather than written only when something was refused.

## Every piece was seen to fail

Thirteen new tests, all failing against the unchanged code before any of it was written:

```
$ uv run pytest tests/test_guard_paths.py tests/test_ledger.py tests/test_orchestrator.py -q
13 failed, 141 passed in 7.54s
```

Three more were written that **pass** against the unchanged guard, and that is the point of them:
they assert that nothing was weakened — an allowed call still records nothing, a run with no
`FACTORY_DENIAL_LOG` still refuses, and a log that cannot be written still refuses. The last of
those three is the control this whole piece is subordinate to, so it was seen to fail against a
deliberate break: letting `record_denial` raise instead of swallowing its own failure.

```
$ uv run pytest tests/test_guard_paths.py -q -k "cannot_be_written"   # with the break in place
>       assert result.returncode == 2, result.stdout
E       AssertionError: assert 1 == 2
FAILED tests/test_guard_paths.py::test_a_log_that_cannot_be_written_still_refuses
```

Exit code `1` and not `2`. Claude Code reads `2` as *blocked*; what a crashing guard produces is not
that, which is the whole reason the record is allowed to fail and the refusal is not.

Afterwards, on this branch:

```
$ uv run pytest            -> 788 passed, 3 skipped in 22.65s
$ uv run ruff check .      -> All checks passed!
$ uv run ruff format --check .  -> 163 files already formatted
$ uv run mypy              -> Success: no issues found in 46 source files
```

## What is proven, what is not, and what would prove it

**Proven:** the guard writes one line per refusal, every refusal of a run and not only the first,
including the fail-closed ones it could not parse; the orchestrator names that file in the child's
environment, outside the worktree; the row counts those lines, quotes their reasons, keeps the CLI's
figure apart from them, counts a line it cannot parse rather than skipping it, and records zero
rather than nothing on a quiet run. All of it in tests, run on this machine, with the commands
above.

**Not proven:** that any of this fires in a real run. Every assertion here runs against an injected
runner and a hook invoked by `subprocess`; no `claude` process was started for this piece. The
sentence in `CLAUDE.md` stands untouched, and `ops/runs/2026-12.jsonl` still holds two rows, neither
of which has a `denials` field at all, because they were written before it existed.

**What would prove it:** the drill. One run, inside `global.allowed_hours` and on
`global.launch_host`, with the mechanism **on `main`** — `factory/orchestrator.py:318` cuts the
worktree from `origin/main` and not from `HEAD`, so a run launched while this work sits on a branch
would carry none of it. The run is the owner's to authorise and had not been authorised when this
entry was written.
