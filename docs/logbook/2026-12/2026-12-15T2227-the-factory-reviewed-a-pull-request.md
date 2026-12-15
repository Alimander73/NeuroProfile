---
date: 2026-12-15
type: milestone
refs: [ADR-0004, ADR-0005, issue-90, issue-93, issue-95]
---

# The factory read a pull request, and found something

```json
{"run_id": "20261215T212040-6669", "agent": "qa-validation-engineer", "outcome": "finished",
 "started": "2026-12-15T21:20:40Z", "finished": "2026-12-15T21:25:38Z", "turns": 11,
 "usd": 0.4078085, "metrics_reported": true, "host": "MacBook-Pro-de-Vincenzo-2.local",
 "branch": "agent/qa-validation-engineer/20261215T212040-6669", "pull_request": ""}
```

Eleven turns, four minutes and forty-eight seconds, `0.408` of plan allowance, `permission_denials:
[]`. **The second row in `ops/runs/` says `finished`**, and the report is a comment of 5,055
characters on `#90`. `pull_request` is empty because the agent changed no file: its output is a
comment, which is not a file, and it wrote no logbook entry for a run that left nothing behind -
which is the right reading of the rule and not an omission.

## What the two failures before it were worth

The first run (`#93`) died in six seconds on a missing `USER`, and the ceiling that would have
killed this one (`#95`) was `0.5` against a run that cost `0.408`. **Both were found by running, and
neither could have been found by reading.** This run spent 82% of its own ceiling: the number raised
last night on a measurement was raised by roughly the right amount, which is the first time a
ceiling in this repository has been checked against the thing it bounds.

## What the agent found, verified here rather than relayed

It reports **one box of the definition of done not met**: the `NETWORK` pattern without `gh` entered
through a merged pull request, so a fix for it should start with `fix` and cite that pull request, so
that escaped defects can be counted. `#90` starts with `chore(factory)`.

Checked independently, because a report is a claim and not proof:

```
$ gh api repos/Alimander73/NeuroProfile/commits/f2ff720/pulls
PR #4: feat(factory): the guard, the budget declaration and the ledger
```

**The claim holds.** The agent also says plainly that calling the gap a defect is *its
interpretation*; it is one this logbook shares - `network: false` did not withhold what it declared -
but the agent marking its own inference as inference is the behaviour `CLAUDE.md` asks for and the
first evidence that it does it unprompted.

Its second finding - that the new pattern still misses `gh` after a leading space, through `env`, by
full path, or inside a `for` block - also holds, and is **not a defect of `#90`**:

| Command, against `#90`'s own guard, network withheld | exit |
| --- | --- |
| `gh api repos/x/y` | 2 |
| ` gh api repos/x/y` (leading space) | 0 |
| `env FOO=1 gh api repos/x/y` | 0 |
| ` curl https://example.com` | 0 |
| `env FOO=1 curl https://example.com` | 0 |

`curl` and `wget` escape through exactly the same forms. The names are anchored at command position
and always were; `#90`'s own body says so. So the finding is a true statement about the guard's
limit, and `#90` neither introduced it nor widened it.

## What it did not do

It did not approve, merge or close anything, and said so in its own report without being asked in
those words. Four boxes it marked **the owner's to tick**, among them *criteria exercised against
the running software* and *scope and methodology approved*. An agent that reports and never approves
is the whole of `ADR-0004` point 12, and this is the first run in which the distinction had anything
to be tested against.

It also declined to run the four checks locally, with its reason: checking out the pull request would
have replaced the guard that was holding it during its own run. It quoted the pull request's CI
instead and labelled its own local results as `main`. **That is the agent refusing to measure one
thing and report it as another**, unprompted.

## The trust ladder

Rung 0 still. `ADR-0004` point 6 asks for five merged agent pull requests before anything moves, and
this run opened none - it opened a comment. The ladder has not advanced and nothing here claims it
has.
