---
date: 2026-12-08
type: milestone
refs: [ADR-0004]
---

# The factory's enforcement exists; its automation does not

## What was built

ADR-0004 was accepted on 2026-12-08, and what it authorises was built in one increment — the part
that has to exist **before** an agent runs, not the part that runs agents.

| Path | What it is |
| --- | --- |
| `.claude/hooks/guard_paths.py` | the `PreToolUse` guard: denies with exit code 2 and the reason on stderr |
| `.claude/settings.json` | wires it on `Write`, `Edit`, `MultiEdit`, `NotebookEdit` and `Bash` |
| `factory/budgets.yaml` | the single declaration of what an agent may do; its `agents` map is empty |
| `factory/ledger.py` | the only writer of `ops/runs/YYYY-MM.jsonl`; refuses incomplete rows |
| `factory/README.md`, `ops/README.md` | what exists, what does not, and what the guard does not cover |
| `tests/test_guard_paths.py`, `test_budgets.py`, `test_ledger.py` | the assertions |

`CLAUDE.md` and the documentation map were corrected in the same commit: the canon said no factory
existed, and that is no longer true.

## Why this subset, and not the orchestrator

ADR-0004 point 12 says an agent is created when its first real task arrives. An orchestrator with
nothing to launch is the same guess in a different file, so it was not written. The guard, on the
other hand, is the one piece whose absence cannot be corrected later: the first unsupervised run is
exactly when it has to already work.

So the order is deliberate. Enforcement first, automation when there is something to automate.

## What was measured

| Check | Command | Result |
| --- | --- | --- |
| The suite | `uv run --frozen pytest -q` | **90 passed**, up from 21 |
| Lint and format | `uv run --frozen ruff check .`, `ruff format --check .` | clean, 35 files |
| The guard through the invocation the hook actually uses | `uv run --frozen python .claude/hooks/guard_paths.py` with a payload on stdin | `exit 2`, and the reason naming the protected path |

### The deliberate break, which is the measurement that matters

A guard with no proof that it refuses is decoration. So the protected list was emptied on purpose
and the suite re-run:

| State | Result |
| --- | --- |
| Protected list emptied | **10 failed, 37 passed** — the eight protected paths, the case-insensitivity test and the symlink test |
| Restored | 47 passed |

Ten failures, and exactly the ten that should have failed: nothing else moved. That is a control
with teeth, and it is the direct lesson of the link checker in `2026-12-07T1700-bootstrap.md`,
which could never have passed its own positive control and looked healthy until the control was
written.

Every rule is asserted in both directions. The denials have positive controls; the legitimate calls
have negative ones (`uv run pytest`, `uv sync`, `git status`, `rm` without `-r` must all still get
through). A guard that refuses everything is as useless as one that refuses nothing, and only the
negative controls can tell the two apart.

## Three properties worth stating plainly

1. **It fails closed.** Any error inside the guard denies the call. An unparseable payload, a
   malformed `FACTORY_WRITE_PATHS`, a write tool naming no path: all refused, each with a control.
2. **It is inert outside a factory run.** With no `FACTORY_AGENT` in the environment it exits 0
   before parsing anything, so a defect in it cannot block a person. Two tests assert this,
   including one that feeds it broken JSON.
3. **The protected list beats the budget.** `factory/`, `.claude/`, `.git/`, `.secrets/`,
   `ops/runs/`, `docs/architecture/adr/`, `docs/science/` and `tests/` are refused even to an agent
   granted the whole repository. `test_budgets.py` also refuses a declaration that tries to grant
   one, so the declaration cannot contradict the enforcement.

Two adaptations to this project's platforms are worth recording. Protected prefixes are compared
**without case**, because macOS and Windows filesystems are usually case-insensitive and a
case-sensitive check would wave `Docs/Science/` through on both machines this project must run on;
denying more is the safe direction for a guard. And paths are **resolved** before comparison, so a
symlink pointing into a protected directory is caught rather than slipping past the prefix check —
asserted, and skipped cleanly where the platform will not create a symlink.

## What was deliberately not done

- **The orchestrator.** Nothing to launch.
- **Any agent.** `budgets.yaml`'s `agents` map is empty on purpose, which is why the agent rules
  live in a function exercised against a deliberately bad declaration: parametrising over an empty
  map would prove nothing, and this repository has already decided that an assertion over an empty
  set is not an assertion.
- **A `log_action` hook.** The reference has one; ADR-0004 does not decide it, and the ledger
  covers what a run did. Adding it would be building past the decision.
- **Parsing shell redirection.** `> path` and `tee path` are not checked against the protected
  list. The interpreter escapes that make that trivial — `python -c` and friends — are banned
  instead, and the gap is written into the guard's docstring and `factory/README.md` so that nobody
  mistakes silence for coverage.

## What could not be verified

- **The hook under a real factory run.** There is no orchestrator to set `FACTORY_AGENT`, so the
  guard has been exercised by the tests and by hand, not by an agent that tried to break a rule.
- **The wiring on this machine.** `.claude/settings.json` invokes the guard with `uv run`, and
  `uv` is still not on this machine's `PATH` — the `brew install uv` started on 2026-12-07 has not
  finished. Every figure above was produced with a `uv` installed into a throwaway environment, the
  same version CI pins (`0.13.13`). The invocation form is verified; its availability from a bare
  shell is not.

## Pending, and who decides

| Pending | Who decides |
| --- | --- |
| `uv` on `PATH` on the development machine | Owner |
| The first agent, and the task it arrives with | Owner |
| The orchestrator, once there is an agent to launch | Owner approves the scope |
| An ADR for the factory running from two machines, before anything runs unattended | Owner |
| Revising `budgets.yaml`'s bootstrap numbers against `ops/runs/` rows | Agent proposes from measurements, owner approves |
| The licence, branch protection, secret scanning, code scanning | Owner |
