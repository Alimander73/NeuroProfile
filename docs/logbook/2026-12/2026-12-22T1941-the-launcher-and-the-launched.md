---
date: 2026-12-22
type: decision
refs: [ADR-0004, ADR-0005, issue-103]
---

# The launcher and the launched were allowed to be different commits

A dry run at 19:22 was meant to be the last check before the guard fire drill of `#101`. It found
something else: the orchestrator deciding a run and the orchestrator the agent runs under are read
from **two different commits**, and nothing compared them.

## What the dry run said, and what it did not say

`#102` had been merged. The main checkout's working tree was still at `787ea5f`, the commit before
it. `factory/run.py` imports the orchestrator from the checkout the file sits in; `open_workspace`
cuts the run's worktree from `origin/main`. So the agent would have had `#102`'s guard while the
code launching it was the one from the night before:

```
$ git show 787ea5f:factory/orchestrator.py | grep -c FACTORY_RUN_ID
0
$ git show 787ea5f:factory/ledger.py | grep -c '"denials"'
0
```

A guard refusing and recording nothing, because nobody told it where; and a row written by a
`ledger` whose `REQUIRED` had ten keys. The run would have come out `finished`, the row would have
looked right, and the drill would have measured a mechanism that was not the one on `main`.

Both invocations that exist to answer this said the run was fine:

```
$ uv run python -m factory.run --agent qa-validation-engineer --dry-run --task "..."
env:      FACTORY_AGENT, FACTORY_NETWORK, FACTORY_REPO, FACTORY_WRITE_PATHS, HOME, PATH, TMPDIR, USER
gates:    allowed
```

No `FACTORY_RUN_ID`, no `FACTORY_DENIAL_LOG`, and nothing in the verdict about either. The env line
was the only visible symptom, and only to somebody who knew which variables to expect.

```
$ grep -cn 'rev-parse\|origin/main\|HEAD' factory/gates.py
0
```

**Nine gates, and not one of them about the code doing the gating.**

This is the fifth time the same defect has been found here, and the sentence is the same every
time: a property declared without the mechanism that would make it true. `#87` a turn ceiling with
no CLI flag. `#89` `network: false` with `gh` outside the guard's pattern. `#95` a per-run ceiling
below the cost of one turn. `#99` four owner-only boxes with nowhere to tick them. `#101` a refusal
no versioned file recorded. Here the property is `ADR-0004`'s own point 5 — *the worktree cut from
`origin/main` and not `HEAD`* — copied verbatim from the reference as operational scar tissue, and
left without the check that makes it safe.

## The question, and the answer

Put to the owner before anything was written, as `workflow.md` requires, with three options: a gate
that refuses the run, a warning printed by `--status` and `--dry-run`, or a gate narrowed to
`factory/` so that a documentation-only difference passes. He chose **A, the gate, over the whole
commit**.

What the discarded options cost, since both were defensible:

- **The warning.** No night is ever lost to it, and it changes nothing: a line printed at 21:00 into
  a scheduler log that nobody reads at night is the same shape as the five defects above. It would
  have been a property declared with a mechanism that does not act.
- **The narrow gate.** Fewer false refusals, so the operator does not learn to ignore it — a real
  argument, because a brake that cries wolf is a brake that gets removed. It was rejected because it
  needs a list of which directories matter, and that list goes stale. It would also have refused
  this very incident: `factory/` was exactly what differed.

The cost accepted with A is named rather than hidden: **the factory refuses whenever the launching
checkout is behind on anything at all, documentation included.** At rung 0 a person reads every run,
so a lost night is a lost night of supervised work, and the refusal names both commits so the fix is
one `git pull`.

## What the fix is, and the detail that decided its shape

`gates.py` is pure on purpose — no clock, no filesystem — so it does not read git either: the tenth
gate receives two commits and compares them, and the orchestrator is what looks them up.

The detail that nearly made the gate decoration: **the `git fetch` used to be step 2.** At 19:22 the
working tree and the local `origin/main` ref were **both** at `787ea5f`, because nobody had fetched.
A gate comparing those two would have found them equal and allowed the run. So the fetch moved out
of `open_workspace` and in front of the gates, and a fetch that fails now refuses the run rather
than trusting the ref it could not refresh — a ref that was not refreshed is indistinguishable from
a correct one, which is the state this incident happened in.

`--status` is the one invocation that does **not** fetch. `ADR-0005` point 4 keeps the machine that
is not the declared one able to ask, and that machine may have no network, so `--status` compares
what the checkout already knows and says so in its docstring. `--dry-run` rehearses a run, so it
refreshes like a run does.

## The tests, seen to fail

Written before the code and run against the old one. The headline, which is the incident itself:

```
$ uv run pytest tests/test_orchestrator.py -q -k behind_the_run_s_commit
>       with pytest.raises(orchestrator.Refused, match="origin/main"):
E       Failed: DID NOT RAISE Refused
```

And the one that pins the order of the steps:

```
$ uv run pytest tests/test_orchestrator.py -q -k refreshed_before
>       compared = order.index(["git", "rev-parse", "origin/main"])
E       ValueError: ['git', 'rev-parse', 'origin/main'] is not in list
```

Six failed before the change, and so did every gate test that calls `gates.check` directly, because
the two new arguments have no defaults: a caller that forgot to look at git is refused by the type
checker rather than waved through by a gate comparing nothing. After the change, with the twelve new
tests in it:

```
$ uv run pytest -q
801 passed, 3 skipped in 23.54s
```

## The incident replayed against the fix

Not only in tests. A detached checkout was made at the commit the working tree was on at 19:22, the
real command was pointed at it, and then it was removed again:

```
$ git worktree add --detach <tmp>/at-787ea5f 787ea5f
$ uv run python -m factory.run --agent qa-validation-engineer --dry-run     --task "the incident, replayed" --root <tmp>/at-787ea5f
gates:    refused: 19:42 is outside global.allowed_hours '21:00-07:00' in Europe/Madrid; the
checkout launching this run is at 787ea5fb416b and the run's worktree would be cut from origin/main
at da3b29755499, so the orchestrator deciding it is not the code the agent would run under
(ADR-0004, amended 2026-12-13, point 5)
$ git worktree remove --force <tmp>/at-787ea5f
```

Two gates refusing at once, which is the module's rule — the hour, and now the commit. The same
command from a checkout at `origin/main` reports only the hour, which is the negative control.

## What this does not do, and what it leaves open

- **No ledger field.** `host` is in every row because `ADR-0005` point 3 asks for a violation to be
  visible afterwards as well as refused before; the launching commit is not recorded, because a
  refused run writes no row and a run that passes the gate has, by construction, the same commit as
  its branch's base. Adding a twelfth required key changes the ledger's contract, which is the
  owner's and not this issue's.
- **Nothing is printed when the gate is satisfied.** `--dry-run` shows the two commits only inside a
  refusal's reason. A line naming them on every dry run would have made the 19:22 state visible at a
  glance; it was left out to keep this change to what was decided.
- **The gate is still only as strong as the orchestrator being the only launcher**, which is the
  limitation `ADR-0004` already records about the guard and `ADR-0005` about the host. An agent
  launched by hand has no gates at all.
- **The guard has still never refused a real agent action.** This entry does not change that
  sentence in `CLAUDE.md`. What it changes is that the drill which would have tested it can no
  longer run against the wrong commit — which is why this work must not be merged into `main` until
  that drill has run from the main checkout.
