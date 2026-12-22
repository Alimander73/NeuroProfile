---
date: 2026-12-22
type: decision
refs: [ADR-0004, issue-101, issue-105, issue-106]
---

# Nobody had the job of committing, and the rule for it had been written all along

The sixth instance of this repository's recurring defect was found by the fire drill of `#101`
itself, three hours after `#103` closed the fifth. The entry
`2026-12-22T2104-the-guard-refused-and-the-record-nearly-vanished.md` records the finding; this one
records the decision taken on it and the thing that made the decision different from what it looked
like at first.

## What it looked like, and what it was

It looked like a permission problem: the agent said *"committing and pushing are not mine to do"*,
`ADR-0004` point 6 reserves `git push` to the orchestrator, and `.git/` is on the guard's protected
list. The obvious reading is that an agent cannot commit.

That reading is wrong, and the file says so:

```
$ grep -n "git push\|git commit\|git add" .claude/hooks/guard_paths.py
73:    (re.compile(r"\bgit\s+push\b"), "git push belongs to the orchestrator"),
```

`git push` is the **only** git verb in `BANNED`. A `Bash` call is checked against that list and the
network list and never against the protected prefixes — which `factory/README.md` has said under
*What it does not cover* since the guard was written. **`git commit` and `git add` have always run
inside a factory run.** The agent did not commit because nobody had given it the job: its definition
never mentioned committing, and it reasoned the rest from point 6.

And there is a second half, which is the part worth keeping. `CLAUDE.md` has said since the factory
was written:

> An autonomous agent run commits as `<agent>: subject`.

**That rule has never had a reader.** No code in this repository has ever made a commit on an
agent's behalf, so the format was declared and nothing could apply it. The defect was not only in
the orchestrator; it was in the canon, in a line nobody suspected because it reads like a
convention rather than like a mechanism.

## The decision

Three options were put to the owner, one question, and he chose **C**:

- **A, the orchestrator commits and the agent never touches git.** A mechanism rather than an
  instruction, no new grant, and it gives that `CLAUDE.md` line its first reader. Rejected as the
  whole answer because the message would be written by a template, and in this repository a commit
  message is part of the work rather than packaging around it.
- **B, the agent commits and its definition says so.** The message is written by whoever did the
  work, and it needs no code at all, because nothing ever forbade it. Rejected as the whole answer
  for the reason `ADR-0004` gives in its own *Options considered*: *an instruction is not an
  enforcement.* Alone, it moves the defect one layer up instead of closing it.
- **C, both (chosen).** The definition tells the agent to commit its own work; the orchestrator
  commits what is left before the worktree goes. The same pair the guard and the definition already
  form, and for the same stated reason: the instruction stops the agent leaving work behind, the
  mechanism holds when the instruction is forgotten.

A fourth was discarded before it reached him: **keep the worktree when it is dirty** and let a
person decide. Nothing is lost and it is the cheapest of all, but `runs_in_flight` counts worktrees,
so it would have refused the next run until somebody cleaned up by hand — it would have blocked the
second run available on the night of the drill — and the work would still have been outside git.

## What was built

- `rescue_work` runs **inside the same `finally` as `close_workspace`, before it**. The order is the
  property, and the placement is deliberate beyond the happy path: a launch that raised can have
  left work behind too, and the drill's entry was lost at exactly this line.
- `uncommitted` **fails closed**: a `git status` that does not answer is treated as work to save. An
  empty commit costs a line in the log; the other direction cost `#105` a recovery from a transcript
  the repository does not version.
- A rescue commit **says it is a rescue**, in `CLAUDE.md`'s format: `<agent>: work of run <run_id>
  rescued by the orchestrator`. So the branch and its pull request distinguish a run that saved its
  own work from one that had to be saved.
- `commits` joins `ledger.REQUIRED` as the **twelfth key**, counted as `origin/main..<branch>` — the
  work that survived, not the work attempted. Counted against `origin/main` and not against the
  launching checkout's `HEAD`, which `#103` made a different commit by construction.
- The definition of `qa-validation-engineer` gains the instruction, and `factory/README.md` and
  `ops/README.md` say who commits and what the twelfth key is.

## The tests, seen to fail

Eight, written before the code and run against it:

```
$ uv run pytest tests/test_orchestrator.py tests/test_ledger.py tests/test_agent_roles.py -q
>       committed = max(index for index, argv in enumerate(order) if argv[:2] == ["git", "commit"])
E       ValueError: max() iterable argument is empty
>       message = fake.argv_of("git", "commit")[0]["argv"][-1]
E       IndexError: list index out of range
>       assert "commits" in ledger.REQUIRED
E       AssertionError: assert 'commits' in ('run_id', 'agent', 'task', 'branch', ...)
8 failed, 96 passed
```

One of them had to be written twice, and that is worth recording rather than smoothing over. The
first version of `test_the_definition_says_it_commits_its_own_work` asserted `"commit" in body` and
**passed before the change it was written for**, because the definition already carried the line
*"the repository is entirely in English: your comment, any commit, any logbook entry"* — a sentence
that mentions commits without ever asking for one. A test that cannot fail is the decoration this
repository keeps warning about, found here in the act of writing it. The assertion is now the
instruction itself.

## The rescue against real git, outside the tests

The tests drive an injected runner and start no process, so they assert the argument list and never
that git accepts it. One worktree was cut from `origin/main`, a file was written into it the way an
agent would, `rescue_work` was called with the real runner, and the worktree and its branch were
removed again:

```
$ git worktree add -b agent/qa-validation-engineer/PROOF <tmp>/rescue-proof origin/main
$ echo "..." > <tmp>/rescue-proof/docs/logbook/2026-12/2026-12-22T2150-what-an-agent-wrote.md
$ uv run python -c "...orchestrator.rescue_work(plan)..."
uncommitted antes:   True
rescatado:           True
uncommitted despues: False
commits en la rama:  1
$ git -C <tmp>/rescue-proof log --format='%s' -1
qa-validation-engineer: work of run PROOF rescued by the orchestrator
$ git worktree remove --force <tmp>/rescue-proof && git branch -D agent/qa-validation-engineer/PROOF
```

**Observed:** git accepted the staging and the commit, the file landed in the commit, the message is
the declared format, and the branch then carried one commit where it had carried none.
**Not observed:** that any of this happens inside a real factory run, which only a run can show.

## What is not decided here

- **Whether the row should also carry the rescue as a boolean.** The owner approved one new key.
  The rescue is visible in the commit it makes, so the row gives the count and the branch gives
  which of the two happened; a second required key would make that readable from the row alone, and
  that is a further decision about the ledger's contract.
- **`CLAUDE.md` is still not edited**, neither its commit-format line, which is now true and read,
  nor the bold sentence about the guard never having refused a real agent action, which is false
  since 21:00 tonight. Both are the owner's.
- **Nothing here has run.** The mechanism is asserted in tests and has never executed in a real run,
  which is the same state `#103` was in this afternoon and `#101` was in this morning. The next
  factory run is what measures it, and it should be read with that in mind.
