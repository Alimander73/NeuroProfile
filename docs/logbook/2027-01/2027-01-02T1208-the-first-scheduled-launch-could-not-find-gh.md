---
date: 2027-01-02
type: decision
refs: [ADR-0004, "#101", "#227", "#229"]
---

# The first scheduled launch could not find `gh`

`#227` armed the schedule an hour ago, with eighteen passing tests. The first launch through
launchd - run by hand with `launchctl kickstart`, **deliberately while a person was watching** -
produced this where a gate's verdict belonged:

```
FileNotFoundError: [Errno 2] No such file or directory: 'gh'
```

## What was wrong

**`launchctl getenv PATH` prints nothing.** A launchd job inherits almost no `PATH`.
`platforms.md` had said to name `uv` by absolute path and had stopped there - but the orchestrator
then runs `git`, `gh` and `claude` as children of its own, and `gh` at `/usr/local/bin/gh` is
invisible to such a job.

**This had been latent since the orchestrator was written.** `auto_pr` shells out to `gh`, so any
scheduled run reaching the pull-request step would have failed the same way. December's three runs
were all typed at a terminal, where `gh` is always there, so nothing could have found it except a
run nobody launched by hand.

**And a traceback stood where a refusal belonged.** The deriver called `gh` before any gate had
run, and `work._json` handled a non-zero exit and bad JSON but not a command that never starts.

## The decision

**A missing tool is a gate, not an exception.** `gates.check` gains an eleventh: the commands a run
executes are on `PATH`. It takes `missing_tools` as an observation with **no default**, like the
four before it, for the reason that module already gives - *a caller that forgot to look is refused
by the type checker rather than waved through by a gate that compares nothing*. The type checker
duly refused both existing call sites, which is the rule working rather than an inconvenience.

`REQUIRED_COMMANDS` is read off the modules and not guessed: `git` for the worktree and the branch,
`gh` for `auto_pr` and for the deriver, `claude` for the agent.

Two alternatives were discarded:

- **Catch the error and derive nothing.** Rejected, and this is the important one: it would have
  printed *"the repository is asking for nothing"*. **A missing tool and a quiet night are
  opposite facts**, and `#227` had already made exactly that distinction for an agent with no
  deriver. Making it here too is the same rule, not a new one.
- **Resolve the tools in code and run them by absolute path.** Rejected: under launchd
  `shutil.which` searches the same empty `PATH`, so the fallback would have to be a list of
  guessed directories. Guessing where a binary lives is how this repository does not work.

**And the gates are now asked before the repository is.** `--derive` gets the verdict first, so a
night outside the window costs no API call and cannot raise. That was tidiness this morning and is
a rule this afternoon.

`work._json` catches `OSError` as a second line of defence, for a tool that vanishes between the
gate and the call.

## A trap worth naming

`claude` installed through `nvm` lives at
`~/.nvm/versions/node/v24.21.0/bin/claude` - **the version is in the path**. A Node upgrade moves
it and the schedule would go quiet. Gate 11 is what turns that from a silent quiet night into a
refusal naming the command, which is the whole argument for the gate in one example.

## The fix had the same defect as the bug

The first version put `shutil.which` **inside** `orchestrator.start` and `status`, where no caller
could see it. It passed here and **failed on all three CI platforms**, 50 tests in
`test_orchestrator.py` at once, because the runners have no `claude` - so the suite had been
quietly asserting that *this laptop* has it installed.

That is the same shape as the defect being fixed, one layer up: **a lookup of the world buried
where a caller cannot reach it**. `gates.py` had already written the rule down and this module did
not follow it: *observations are arguments*. `which` is now injectable through `start` and
`status`, exactly as `runner` is, and the tests pass a stub.

Measured rather than assumed the second time: `env PATH=/usr/bin:/bin uv run pytest` reproduces
the CI environment locally and went from **50 failed** to **1598 passed, 6 skipped**. That command
is how a change touching `PATH` gets checked here from now on, because a green suite on a machine
with every tool installed says nothing about a scheduler's environment.

## What this is an argument for

**Running the thing while a person watches.** `#227` shipped with eighteen tests and every one
injected its runner, correctly - and not one of them could have found this, because the defect is
in the environment a scheduler provides and not in the code's logic. `#101`'s fire drill found the
guard's first real refusal the same way: by doing it rather than by asserting it.

It is also the third time today that a mechanism was armed and the thing it pointed at was not
there - `claims.py` refusing `DS-003`, the command the epic promised, and now this.
