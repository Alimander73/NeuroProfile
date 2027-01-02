---
date: 2027-01-02
type: decision
refs: [ADR-0002, ADR-0004, ADR-0005, "#227"]
---

# A rule, and not a queue

The owner asked why the factory needs him at 21:00 at all: *"siendo una fábrica yo no tengo que
estar en el loop para el lanzamiento de los trabajos"*. Reading `ADR-0004` answered it - **point 11
had already decided exactly that**, three weeks ago:

> *The orchestrator is a plain command, **so that scheduling is the operator's and not the
> repository's**. […] here the schedule is launchd on macOS or Task Scheduler on Windows,
> documented in `process/platforms.md`.*

So this was not a change of architecture. It was **a decision in force that nobody had carried
out**. `platforms.md` had 58 lines and not one word about a schedule, and `run.py` required
`--task`, so a timer firing at 21:00 would have printed *"an agent is never launched at nothing"*
and exited `1` before reaching a gate.

## The decision: derive the work, do not queue it

Two options were put to the owner and he chose the first.

**A rule.** At 21:05 the orchestrator asks the repository what is waiting: every open, non-draft
pull request with no report on it, oldest first. Nobody fills anything; **opening a pull request
is giving the task.**

**A queue.** A list the owner writes and the orchestrator consumes. Rejected, and the reason is the
one that decided it: *a queue is the owner back in the loop, writing at 18:00 what he used to type
at 21:00.* It removes the typing and keeps the deciding.

Three further reasons, recorded because they will be re-argued the day a second agent arrives:

- **The one agent that exists has nothing to choose.** Its role is verifying pull requests against
  `definition-of-done.md`. Its work is not the owner's preference, it is **a fact of the
  repository**.
- **A list holds what was true when it was written; a query holds what is true tonight.** A queue
  brings state that can disagree with reality - an item marked done that is not, a stale item for a
  pull request long closed.
- **`ADR-0004` point 12's own reasoning.** It refuses a catalogue of agents with no tasks, *"because
  a role with no task is a role nobody has had to specify"*. A general queue today is a catalogue
  of tasks that do not exist. So an agent with no deriver is **refused by name**, and that refusal
  is the place the queue arrives when a second kind of work does. `docs/process/agents.md` lists six
  planned roles and none of their work is derivable - *"write story #230"* is not a query over
  anything.

## The marker is the heading, because it cannot be the author

The factory runs `gh` under the owner's own credentials. Verified on `#90`: its factory report
reads `author=Alimander73`, the owner himself. **So the author cannot mark a report.**

The derived task therefore *names the heading* the agent must open its comment with, and the rule
looks for that heading as the comment's first line. The marker belongs to the mechanism rather than
to the agent's discretion. The heading chosen is the one the 2026-12-15 run wrote **of its own
accord** - `## QA report: #90 against the definition of done` - so it is the shape the agent already
produces and not one invented for this module to find.

A comment that merely quotes the heading mid-sentence does not count, which is a test.

## A quiet night exits 0

`1` means a gate refused. A scheduler told `1` on every quiet night teaches its reader to ignore
the log, and then the one night a gate really refuses goes unread. Nothing to derive prints so and
returns `0`.

`--derive` and `--task` together are refused rather than resolved: one says the repository decides
what runs and the other says the operator does.

## What this is not

**It is not a rung climb.** `ADR-0004` point 9 reserves those for what an agent may *do*, and
nothing there moved: `auto_merge` stays `false`, reviewing is still reporting, a run's whole output
is a comment and a ledger row. What changed is **who presses start**.

`budgets.yaml`'s hours comment said *"that reason holds for an UNATTENDED run and the factory has
none: at rung 0 a person reads every run"*. The first half stopped being true today and the second
did not: **supervision moved from live to the next morning, it did not go away.** The hours keep
their value and the comment now carries that, with its date - the hours were chosen for a person
watching and are kept for a person reading.

## Measured, not assumed

Each of four deliberate breakages of the rule was seen to fail exactly one test: walking the list
newest first, including drafts, matching the heading anywhere in a comment rather than at its start,
and treating an unreadable comment list as *unreported* (which would duplicate a report; the brake
goes the other way).

`/usr/local/bin/uv` in the plist is what `which uv` printed on the declared machine today, and the
document says so rather than leaving a reader to copy a guess. The plist's hour is **21:05**: a
timer on the 21:00 boundary is a timer arguing with a gate about the same minute.

## What is left to a person

Installing the schedule. A plist and a scheduled task are machine configuration, in the operator's
own account, and `ADR-0002` keeps both out of this repository. The repository's part is the command
they call.
