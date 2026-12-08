---
date: 2026-12-08
type: decision
refs: [ADR-0004, PR-4]
---

# The guard blocked the session, and the wiring had no control

## What happened

`uv` finished installing from Homebrew, and the first command run to confirm it was refused —
along with every other command, and every file write, for the rest of the session:

```
PreToolUse:Bash hook error: [uv run --frozen python "${CLAUDE_PROJECT_DIR}/.claude/hooks/guard_paths.py"]:
/Users/.../NeuroProfile/.venv/bin/python: can't open file '.../.claude/hooks/guard_paths.py': [Errno 2] No such file or directory
```

`Bash`, `Write` and `Edit` were all denied. `Read` was not, because it is not in the hook's
matcher — which is the only reason the cause could be established at all.

## The cause

| Fact | Evidence |
| --- | --- |
| `HEAD` was on `docs/validation-protocol`, which does not carry the guard | `.git/HEAD` |
| The guard is on `feat/factory-guard`, commit `f2ff720` | `.git/logs/HEAD` |
| `.claude/settings.json` was **not on disk** | read attempt: *File does not exist* |
| It was not in the user-level settings either | `~/.claude/settings.json` holds two UI keys |

So Claude Code read `.claude/settings.json` while `feat/factory-guard` was checked out, **kept
that hook configuration in memory for the whole session**, and went on firing it after a branch
change removed the script from the working tree. The configuration outlived the file it names.

## Why it matters more than a broken path

ADR-0004 and `tests/test_guard_paths.py` both state that the guard is **inert outside a factory
run**: with no `FACTORY_AGENT` in the environment it returns immediately. That property is
written correctly and tested in both directions.

It did not hold, because **the guard never ran**. The failure was one level above its logic, in
the wiring. And a `PreToolUse` hook that cannot start blocks the tool exactly as if it had
denied it. The guard was therefore neither inert nor enforcing: the repository was unusable, for
any agent, inside a factory run or outside one.

The honest statement of the property is narrower than the one on record:

> The guard is inert outside a factory run **provided its script is present**. If the script is
> absent, every write and every command is refused, whatever the environment says.

Failing closed is the right posture — a guard that disappears quietly would be worse. What was
wrong was claiming a property without the condition it depends on.

## The control that did not exist

The module docstring of `tests/test_guard_paths.py` said the wiring was *"asserted by the fact
that a factory run either stops or does not"*. That sentence was wrong, and wrong in the way this
repository keeps catching itself: it named a control that does not exist. This failure needed no
factory run to happen, and no factory run would have been needed to miss it.

Two controls were added, and each was proved by a deliberate break:

| Break | Caught by | Message |
| --- | --- | --- |
| `guard_paths.py` → `guard_paths_absent.py` in the settings | `test_every_hook_command_names_a_script_that_exists` | `settings.json points at files this commit does not carry: ['.claude/hooks/guard_paths_absent.py']` |
| `Bash` removed from the matcher | `test_the_guard_is_wired_to_every_tool_that_can_write` | `Bash can write and is not matched by any PreToolUse hook` |

Each break failed exactly one of the two and left the other passing, so neither is a test that
fails at anything. The settings file was restored with `git checkout --` after each.

The second control guards a hole nobody had looked at: a matcher that silently drops a tool
leaves that tool completely ungoverned, and every one of the 47 logic tests would still pass.

## Decisions taken

- **`.claude/settings.json` and every script it names enter in the same commit, and never
  separate.** They already do, in `f2ff720`. The damage came from that commit not being on
  `main`, so every branch opened from `main` carries the hook in the session's memory and not on
  its disk.
- **A change to the infrastructure that governs the session is not safe while it lives only on a
  branch.** This is the same shape as the lesson from PR #1 — *rewrite history before opening a
  pull request, never underneath one*. It is a measured argument for merging the queue
  `#3 → #4 → #5 → #6` rather than lengthening it: the defect disappears the moment PR #4 reaches
  `main`.

## Alternatives discarded

- **Write a reduced `guard_paths.py` to unblock the tools.** Refused. Replacing a security
  control with a stub to get on with the work is worse than the blockage, and ADR-0004 point 6
  exists precisely so that an agent cannot do this.
- **Merge PR #4 early to fix it.** Not an agent's to do (ADR-0004 point 6), and a merge is the
  owner's call.
- **Restore the files tracked, with `git checkout feat/factory-guard -- .claude/`.** Rejected: it
  stages them, which would have put the factory's files inside PR #6, a validation-protocol
  change. They were written as untracked copies instead, then dropped before switching branch.

## What was measured

| Claim | Command |
| --- | --- |
| `uv` is on PATH at `/usr/local/bin/uv`, version 0.13.13 — the version CI pins | `which uv`, `uv --version` |
| The suite passes with the machine's own `uv`, not the scratchpad copy | `uv run --frozen pytest -q` — 43 passed on `docs/validation-protocol`, 92 on `feat/factory-guard` |
| Lint and format clean | `uv run --frozen ruff check .`, `ruff format --check .` — 36 files |
| The guard is in fact inert outside a factory run, in real interactive use | every command in this entry was allowed through it with no `FACTORY_AGENT` set |

The last row is the first time that property has been exercised by something other than its own
test.

## What was not done, and who decides

| Pending | Owner |
| --- | --- |
| Amend ADR-0004 with a dated note narrowing the "inert" claim to "inert provided the script is present" | the owner — an accepted ADR is amended, never edited, and architecture is not an agent's |
| Merge the queue `#3 → #4 → #5 → #6`, which is what actually removes the defect | the owner (ADR-0004 point 6) |
| Whether the hook should also be declared somewhere that survives a branch change | the owner, with the factory ADR |

The third is the real open question. Nothing in the repository can stop Claude Code from caching
a configuration for the session; what it can do is make sure that whatever is cached points at
something that exists. That is now asserted.
