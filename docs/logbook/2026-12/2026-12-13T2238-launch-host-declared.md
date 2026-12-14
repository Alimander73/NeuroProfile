---
date: 2026-12-13
type: note
refs: [ADR-0005, ADR-0004, issue-77]
---

# The factory declares which machine may launch it, and a row can say which one did

First of five pieces of factory work cut and approved today (`#77`–`#81`), and the first change in
this repository that follows `workflow.md`'s third track with an issue to point at: no PRD, no
`PRD-` number, and the issue cites the ADR points instead of `RF` and `CA`.

## What was wrong

`ADR-0005` was accepted on 2026-12-13 and its point 1 requires `global.launch_host` in
`factory/budgets.yaml`. Measured before touching anything:

```
$ grep -rn "launch_host" . --include=*.py --include=*.yaml --include=*.md
docs/architecture/adr/0005-one-launching-machine.md:62
```

**One hit, and it is the line of the ADR that demands the key.** The declaration did not exist and
nothing read it. The same hole from the other side: `ADR-0005` point 3 says every ledger row records
the machine it ran on, and `factory/ledger.py`'s `REQUIRED` had nine keys of which `host` was not
one. An accepted decision with neither a declaration nor a field is the shape this repository keeps
finding — the artefact looked complete.

## What is true now

- `global.launch_host: MacBook-Pro-de-Vincenzo-2.local`, with the comment every value in that file
  carries (`ADR-0004` point 3). It is not a number, so the comment records the **measurement that
  produced it** rather than the one that would justify changing it.
- `host` is the tenth key of `ledger.REQUIRED`, so a row that cannot say where it ran is refused
  rather than written. `ops/README.md` and `factory/README.md` say so too.

Nothing reads `launch_host` yet. The gate that compares it is `#78`, and `ADR-0005` point 2 is
explicit that the comparison is *a gate beside the others of the budget check*, so it belongs with
them and not here.

## The three failures, seen before the fix

`workflow.md`'s third track does not waive the test that must be seen to fail; for the factory it is
the whole point. The tests were written first and run against the unchanged declaration:

```
FAILED tests/test_budgets.py::test_the_global_block_declares_every_key_the_orchestrator_reads
FAILED tests/test_budgets.py::test_the_launching_machine_is_declared_and_is_a_name
FAILED tests/test_ledger.py::test_a_row_says_which_machine_it_ran_on
3 failed, 21 passed in 0.56s
```

After: `645 passed, 3 skipped` against the 642 of this morning, `ruff check`, `ruff format --check`
and `mypy` all clean.

## The second test earns its place on a measurement

`test_the_launching_machine_is_declared_and_is_a_name` does more than repeat the key's presence: it
refuses an empty string, because `platform.node()` returns `""` where a host name cannot be
determined, and a declaration equal to that would let an unnameable machine launch the factory.

And the name is observably unstable, which `ADR-0005` predicted in the abstract and is concrete
here:

```
$ uv run python -c "import platform; print(platform.node())"
MacBook-Pro-de-Vincenzo-2.local
$ scutil --get LocalHostName
MacBook-Pro-de-Vincenzo-2
```

**The `-2` is a name collision that already happened on this network.** So *"`platform.node()` can
change"* under that ADR's *bad or to watch* is not a hypothesis in this project; it has a precedent
in the declared value itself. The consequence is the one the ADR chose: the factory refuses to run
and says why, rather than guessing which machine it is on.

## What is deliberately not here

The branch is `chore/77-launch-host-declared`. `ADR-0001`'s table has no row for factory work —
`story/<issue>-<slug>` is *"one story, one pull request"* and this is explicitly not a story
(`workflow.md`) — so this takes the `chore/<slug>` row, *"focused one-off work"*, and carries the
issue number the way `story/` does. Recorded here because it is a small convention being set by
use, and the next factory pull request will follow it.
