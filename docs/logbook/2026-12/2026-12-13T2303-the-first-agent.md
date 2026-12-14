---
date: 2026-12-13
type: milestone
refs: [ADR-0004, ADR-0005, issue-81]
---

# The first agent of this repository exists, and `agents.md`'s own rule finally has a checker

Last of the five pieces cut today. `ADR-0004` point 12 and point 3 of its 2026-12-11 amendment,
which chose **this** role and not the `EEG Data Engineer`, on blast radius: this one's column in
`docs/process/agents.md` is pull request comments, the smallest write path in the table, and the
cost of a wrong run is a wrong comment rather than *a plausible number about the wrong seconds*.

## What `active` cost, and why no row could carry it until today

`docs/process/agents.md` has said since the first day that a role is `active` only when it has *"a
definition file the orchestrator can launch, declared write paths and a budget."* That sentence was
unsatisfiable — there was no orchestrator — and on 2026-12-11 the owner recorded the postponement
rather than letting the status drift. Two dated notes above the table say so.

`#79` landed the launcher, so the condition can be met, and this piece meets it: a definition file,
an entry in `factory/budgets.yaml`, and `docs/logbook/` as the one declared write path. **Six rows
stay `planned`**, the `EEG Data Engineer` among them.

And the rule now has a checker, which it never had: `tests/test_agent_roles.py` reads the table and
asserts that an `active` row names a key, that the key is a file in `.claude/agents/`, and that the
key is declared in the budget. The table gained a **`Launched as`** column so that the assertion is
exact rather than a count — the key, the file name and the `--agent` the orchestrator passes are one
string.

## Seen to fail

```
FAILED tests/test_agent_roles.py::test_the_table_has_the_seven_roles_the_specification_named
FAILED tests/test_agent_roles.py::test_every_declared_agent_appears_in_the_table_as_active
FAILED tests/test_agent_roles.py::test_at_least_one_role_is_active
3 failed, 8 passed
```

The third is the positive control and it is the important one: **every other assertion in that file
passes over a table of seven `planned` rows and proves nothing**, which is exactly the state the
file had been in since it was written. A checker that cannot fail is the thing this repository keeps
catching in itself.

And the two keys `factory/budgets.yaml` was not required to declare:

```
E  AssertionError: factory/budgets.yaml: ['qa-validation-engineer is missing model',
   'qa-validation-engineer is missing permission_mode']
```

`model` is in `ADR-0004` point 2's own list and had been missing from `AGENT_KEYS` since
2026-12-08 — invisible while the map was empty. `permission_mode` is what `#79`'s orchestrator
refuses an agent for lacking.

## What the agent may do, in one line each

`model: claude-sonnet-5-5`, two runs a day, 5 USD a month of the global 20, 0.5 USD and 25 turns a
run, `permission_mode: acceptEdits`, tools `Read, Grep, Glob, Bash, Write`, denied `WebFetch`,
`WebSearch`, `NotebookEdit` and `Edit`. `write_paths` is `docs/logbook/` **and nothing else**: its
output is a comment, which is not a file. Every value says `bootstrap`, because there is nothing yet
to measure — and these runs are what will make that possible, which is the secondary effect the
2026-12-11 amendment called *the point rather than a bonus*.

Two declarations of one agent now have to agree: the budget's `allowed_tools` and the definition
file's `tools`. A test compares them, for the same reason `UNGRANTABLE` is compared against the
guard's `PROTECTED`: two hand-written copies of one rule drift, and the copy that drifts stops
catching the case nobody thought of.

## A gap found by declaring the truth instead of exploiting it

This agent's job is `gh pr view` and `gh pr comment`, which need the network, so its entry says
`network: true`. Writing `network: false` would have looked tighter **and would have been false**:
the guard's `NETWORK` pattern names `curl`, `wget`, `nc`, `ssh`, `scp`, `rsync` and git's remote
verbs, and **it does not name `gh`**. So an agent with the network withheld could still have reached
it through `gh api`.

Nothing here depends on that gap, because the grant is declared. The gap is recorded, and closing it
is its own issue — the same handling `ADR-0004`'s 2026-12-13 amendment gave `.github/`: *it is a
tightening of a security control and belongs in an issue, not in a note.*

## What ran, and what did not

The orchestrator plans a real run for this agent, and the gates refused it **for the first time
outside a test**, on the real declaration and on the declared machine:

```
$ uv run python -m factory.run --agent qa-validation-engineer --status
machine: MacBook-Pro-de-Vincenzo-2.local
agent:   qa-validation-engineer
gates:   refused: 23:01 is outside global.allowed_hours '01:00-07:00' in Europe/Madrid
rows this month: 0
```

That refusal also found a defect in `#79` and it was fixed in this branch: `--dry-run` was being
refused by the gates before it printed anything, which makes the gate apply to the **command** when
`ADR-0005` point 4 puts it on **launching** — *"the other machine is unaffected for everything that
launches no agent: interactive sessions, tests, `--status` and `--dry-run`."* A dry run now builds
the whole plan, prints the verdict beside it and launches nothing, on any machine. Two tests, one of
them the negative control.

`738 passed, 3 skipped`; `ruff check .`, `ruff format --check .` and `mypy` clean. `CLAUDE.md` went
**from 7,958 to 7,762 bytes** against its 8,000 ceiling: the stale paragraph about no orchestrator
and no agents was deleted rather than shortened, which is what that ceiling is for.

**`ops/runs/` is still empty.** The Claude Code CLI is not installed on this machine, so no run has
spent anything, and the flags' spelling is still unverified. Installing it and authorising the first
run are the owner's, and the first run is also one of the four boxes of `definition-of-done.md` that
only he can tick.
