# ADR-0005 — One machine launches the factory

- **Status:** accepted
- **Date:** 2026-12-13
- **Accepted 2026-12-13** by the owner. From this line on the decision is immutable: it is
  superseded, or amended with a dated note, never edited.

## Context

`ADR-0004`'s *Consequences* records the two-machine problem and requires **a separate ADR before the
factory runs unattended**. `CLAUDE.md` requires the project to work on Windows and macOS, which
makes two machines the likely state rather than a hypothesis. This ADR answers that requirement.

**The reference does not solve this either, and says so.** Its `ADR-0013`, read in full on
2026-12-13, moves the queue and the ledger out of the person's working copy and into a worktree of a
`chore/factory-state` branch — which fixes a real observed failure, a working copy dirtied every
night and a task list that showed 21 when 7 remained. Under *bad or to watch* it then states:
*"if one day there are two machines launching the factory, this ADR is not enough."*

What breaks with two launchers, read from the reference's code:

1. **The lock is a local file.** Machine B cannot see machine A's `.run.lock`, so
   `max_concurrent_runs: 1` is not enforced and two agents can work the same repository at once.
2. **The budget stops counting, silently.** `checkCanRun` reads the ledger from the local copy of
   the state branch. Rows that machine A has not pushed are invisible to machine B, so
   `max_runs_per_day` and `max_usd_per_period` both undercount, and both machines answer "go ahead".
   The budget is the whole safety mechanism of `ADR-0004` point 3, and it fails without an error.
3. **Two writers on one state branch.** The second push is rejected; a badly resolved conflict or a
   branch deleted unmerged loses ledger rows, which the reference's own ADR names as a risk.

A fourth matter travels under the same name and is separable: **the nightly scheduler is
OS-specific.** The reference ships a macOS `launchd` template only.

One distinction decides the shape of this ADR. *The project must run on both platforms* — `CLAUDE.md`,
about the code — is **not** *the factory must launch from both*, which nothing in this repository
requires. Having two keys to a house is not needing to enter through both doors at once.

## Options considered

**1. A remote lock built on git.** The lock becomes a pushed ref or file: pushing is atomic, so the
first machine to push holds it and the second is refused. Rejected **for now**: every run would
require the network without exception, and a run that crashes or loses power leaves a **stale lock
in the remote** that only a person can clear. It trades a problem this project does not have for one
it would.

**2. Record the machine and detect two afterwards.** Rejected as a solution — the budget stays wrong
and the violation is read the next morning; for a safety brake, "you find out later" is not a brake.
Kept as a **part** of option 4: the ledger row records the machine regardless.

**3. Nothing, as today.** Rejected: `ADR-0004` already requires this ADR before unattended running,
so leaving it unwritten is the one option that contradicts an accepted decision.

**4. One declared launching machine, enforced by the orchestrator (chosen).** Removes the problem
instead of solving it. The reference has operated a factory for about a year and never needed more
than one launcher, which it recorded under *to watch* rather than building for.

## Decision

**One machine launches the factory. It is declared in `factory/budgets.yaml`, and the orchestrator
refuses to start anywhere else.**

1. `global.launch_host` names the machine. The orchestrator compares it with the host it is running
   on, using `platform.node()` — no shell, no OS-specific path, so the check itself is portable.
2. The comparison is **a gate beside the others of the budget check**, and it denies with its reason,
   like every other gate: a denial without a reason is just a retry.
3. **Every ledger row records the machine it ran on.** The gate is only as strong as the
   orchestrator being the only launcher — the same limitation `ADR-0004` already records about the
   guard — so a violation must be visible after the fact as well as refused before it.
4. **The other machine is unaffected for everything that launches no agent**: interactive sessions,
   tests, `--status` and `--dry-run`. The gate is on launching, not on the command.
5. **The nightly schedule is documented for both platforms** — `launchd` on macOS, Task Scheduler on
   Windows — and **installed on the declared machine only**. Documenting both is what keeps the
   decision reversible without a second reading.
6. **Reopening.** When launching from two machines is actually wanted, this ADR is **superseded** by
   one that decides the remote lock of option 1. It is not amended into a two-machine policy.

## Consequences

**Good**

- The problem is removed rather than solved, for one gate and one test.
- The budget keeps meaning what it says, which is the only safety mechanism this factory has.
- No run needs the network in order to take a lock.
- Cross-platform is untouched: the orchestrator is Python and runs on both; only the scheduler is
  OS-specific, and only one is installed.

**Bad, or to watch**

- **A night away from the declared machine is a night with no factory.** Accepted: at rung 0 every
  run is read by a person anyway.
- **Changing machine requires superseding this ADR.** Deliberate, so that it is a decision and not a
  drift.
- **`platform.node()` can change** — a renamed machine, a new VM, a reinstall — and then the factory
  refuses to run until the declaration is updated. The refusal says why, which is the intended
  direction of failure: it stops rather than guesses.

  > ***Open point recorded 2027-01-01, deciding nothing.*** The three causes above are **all about
  > the machine**, and on 2027-01-01 the name changed while the machine did not: macOS leaves
  > `HostName` unset by default and then takes the host name from DHCP, so `platform.node()` is
  > whatever the current router says, and the owner travels. `MacBook-Pro-de-Vincenzo-2.local`,
  > declared 2026-12-13 with the measurement that produced it, was the name **one network** was
  > handing out that day. The refusal therefore read as though the laptop were the wrong one.
  > `#221` pinned `HostName` and declared the measured value, which makes the case unreachable **on
  > this machine** without correcting this list. Whether the list gains the case, whether the gate
  > should compare something no network supplies, or whether this needs nothing, is open in `#222`
  > and is the owner's. **Point 1 of the Decision is unchanged and this ADR stands as accepted.**
- **The declared host is written in a file an agent cannot read into its own favour**, because
  `factory/` is a protected path, but nothing stops a person from editing it on the wrong machine.
  There is no mechanism behind this rule beyond the gate; that is recorded rather than hidden.
- This ADR says nothing about the **state branch** itself. Whether this project adopts the
  reference's `chore/factory-state` worktree is a separate decision, and with one machine the ledger
  can live in the repository until it needs to be shared.
