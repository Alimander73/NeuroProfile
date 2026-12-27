# ADR-0002 — Cross-platform toolchain

- **Status:** accepted
- **Date:** 2026-12-07
- **Amended 2026-12-08:** point 4 excluded macOS from CI on two grounds. One has expired: the
  repository became public on 2026-12-08, and standard runners are unmetered there, so "ten times
  the minute rate on a private repository" no longer describes anything. The other still holds:
  macOS is the development machine. The amendment is that **`macos-latest` joins the matrix**,
  because the rest of point 4 argued for covering the platforms the product claims to support and
  the only reason not to was cost. Linux stays as the cheap baseline for the single-platform
  checks, and Windows stays as the platform nobody exercises by hand. Nothing else in this ADR
  changes.
- **Amended again 2026-12-08, the same day, qualifying the amendment above:** `macos-latest` stays
  in the matrix but **runs on pushes to `main` only, not on pull requests.** It is coverage, not a
  merge gate.

  *Why, measured.* A macOS job on this repository sat **15 m 02 s without ever being assigned a
  runner** and was then cancelled with **zero steps executed**, while in the same run `ubuntu`
  finished in 8 s, `windows` in 20 s and `checks` in 7 s. Evidence:
  `gh api repos/Alimander73/NeuroProfile/actions/runs/48076638569/jobs`. Under ADR-0001 a non-green
  check blocks the merge, so PR #7 was unmergeable for an infrastructure reason with nothing wrong
  in it.

  *Why the gate is the wrong place for it.* A check that fails for reasons unrelated to what it
  watches trains whoever is merging to click past red, and that habit is worth more damage than
  this job's coverage is worth. The first occurrence was investigated; the fifth will not be.

  *Why the coverage loss is small today.* Linux is case-sensitive and both macOS and Windows are
  not, so `ubuntu` + `windows` already bracket filesystem casing from both sides — which is what
  `guard_paths.py`'s `casefold()` comparison depends on, and Windows exercises it. Windows is the
  outlier on path separators and line endings. The one genuinely macOS-only behaviour in the
  repository today is `Path.resolve()` through the `/tmp` → `/private/tmp` symlink, which the guard
  relies on deliberately — **and macOS is the development machine, so a human runs the suite on it
  daily.** Windows has nobody. That asymmetry is the whole argument: *Windows is the platform that
  most needs a gate and macOS is the platform that least needs one*, and the first amendment's
  reasoning —"covered by a machine rather than by the assumption that the developer would have
  noticed"— was a coverage argument being used to justify a gate.

  *A fact the first amendment did not know.* The runner image is **`macos-26-arm64`** and the
  development machine is **`x86_64-apple-darwin`** (`uv --version` on each). So this job never
  tested the development platform. The two macOS platforms each get covered once, by different
  means, and neither covers the other.

  *Rejected: `continue-on-error: true`.* It leaves a check reporting success for a job that may
  never have run. If a guarantee is being reduced, the reduction is visible or it is dishonest.

  **The trigger to put macOS back in the gate**, so that this is a reversible decision and not a
  quiet abandonment. The first of these to land restores it:

  1. `numpy`, `scipy`, `torch` or `mne` enters the dependencies — platform-specific wheels, BLAS
     backends (Accelerate against OpenBLAS) and numerical differences are exactly what a
     single-platform run cannot see.
  2. `multiprocessing` is used anywhere — macOS defaults to `spawn` and Linux to `fork`, which is a
     classic source of code that passes on one and deadlocks on the other.
  3. Anything touches file watching, resource limits or temp-directory semantics.

  None of the three exists as of this amendment: the dependency set is `ruff`, `pytest` and the
  standard library. Whoever lands the first of them restores `macos-latest` to the pull-request
  matrix **in the same pull request**, and this list is the reason they will know to.
- **Amended a third time 2026-12-09**, correcting the amendment above rather than reversing it:
  `macos-latest` leaves pushes to `main` as well, and runs on a **weekly schedule** (Mondays 06:00
  UTC) plus **`workflow_dispatch`**. It is now on no event that gates or reports on a change.

  > ***Noted 2026-12-27: half of this amendment came back on 2026-12-13, and the other half is
  > restored today.*** Story `#58` removed `ci.yml`'s conditional when `ADR-0006` brought `mne` and
  > `numpy` in, because the second amendment names them as the trigger — so macOS returned to **both**
  > `pull_request` and `push`. Only the first of those was asked for. The reason this amendment gave
  > for leaving `main` held good and was measured again over the last 14 runs: a runner in **7**,
  > cancelled unassigned in **7**, and `main` red at `9ae8ae8` with `checks`, ubuntu and windows all
  > green. So macOS leaves `push` to `main` again and stays on `pull_request`, where it reports and
  > cannot block, since it is not a required check. The counter-trigger below still stands, and the
  > two scheduled runs of 2026-12-14 and 2026-12-21 both succeeded.

  *The amendment above was right about the gate and wrong about the destination.* It moved the job
  to pushes on `main`, and recorded as the decision's own weak point that *"a reporting check
  nobody reads is a decoration"* and that nothing in the repository forces anyone to look. What it
  did not anticipate is that the job would fail on `main` at the same rate, so that the signal it
  was moved to would be the thing it damaged.

  **Measured over the eight merge runs on `main` of 2026-12-08**, the evening the amendment landed:

  | macOS job on `main` | Runs | Shape |
  | --- | --- | --- |
  | Assigned a runner | **4** | 8 steps, `success` |
  | Never assigned a runner | **4** | 0 steps, `cancelled` after ~15 minutes |

  `gh api repos/Alimander73/NeuroProfile/actions/runs/<id>/jobs` on all eight. In every one of the
  four red runs, `checks`, `tests (ubuntu-latest)` and `tests (windows-latest)` were green: nothing
  of this project's ever failed. **Half of `main`'s runs were red for a reason unrelated to the
  code**, which is worse than the gate problem it was solving, because a merge gate at least
  announces itself and a rotten `main` signal is read as history.

  A *weekly* red is rare enough to be investigated, which is the whole argument: the problem was
  never the macOS job's reliability, it was its **frequency against a 50% assignment rate.**
  `workflow_dispatch` is added so that nobody who touches paths or temp directories has to wait
  until Monday for the one thing this job genuinely covers — `Path.resolve()` through
  `/tmp -> /private/tmp`.

  **The coverage argument is unchanged from the amendment above and is not restated here.** Linux
  and Windows bracket filesystem casing; Windows is the outlier on separators and line endings; the
  runner is `macos-26-arm64` and the development machine is `x86_64-apple-darwin`, so the two macOS
  platforms are each covered once and neither covers the other; and a human runs the suite on the
  development Mac daily.

  **The trigger to restore macOS to the gate is unchanged.** The three conditions above still
  apply, and whoever lands the first of them must also read `ADR-0001`'s third amendment: with
  `strict: true` on branch protection, putting a job with a 15-minute queue back on the gate makes
  a queue of *N* pull requests serialise.

  > **Counter-trigger, because a weekly job is a reporting check and this ADR already knows what
  > those are worth:** nothing makes anybody look at it. If the weekly run is red for **two
  > consecutive weeks** without anyone acting, the coverage is fiction and macOS either returns to
  > the gate or leaves the repository. A third option — pretending a job nobody reads is coverage —
  > is the one this amendment exists to refuse.

## Context

NeuroProfile must work on **Windows and macOS**. The development machine is a Mac, which means
every Windows defect is invisible here by default.

Two facts measured on 2026-12-07 on the development machine:

- The system interpreter is **Python 3.14.7**. Nothing pins it, so a second machine would run
  whatever it happens to have.
- The scientific dependencies the specification names declare, on PyPI:
  `torch` 2.15.0 `>=3.11` (classifiers 3.11-3.15), `mne` 1.13.2 `>=3.11`, `scikit-learn` 1.9.1
  `>=3.11` (classifiers to 3.14), `fastapi` 0.165.2 `>=3.11`, `numpy` 2.5.5 **`>=3.12`**.

So the usable range is 3.12 to 3.14, and the binding constraint is `numpy`, not Python itself.

Platform divergence starts at the first filesystem write — path separators, line endings, file
locking, atomic rename — and the reference practice is to cover the second platform continuously
from that moment rather than as a manual check somebody eventually stops running.

## Options considered

**1. System Python plus `venv` and `requirements.txt`.** Rejected. The interpreter version is
whatever each machine has; `requirements.txt` without a lock resolves differently on different
days; and activation differs between `bin/activate` and `Scripts\Activate.ps1`, which pushes shell
scripts into the repository.

**2. Conda / Mamba.** Rejected for now. It solves binary dependencies well, which matters for
scientific stacks, but it introduces a second package universe alongside PyPI and a heavier
install, and the five dependencies above all publish wheels. Worth revisiting with a superseding
ADR if a dependency turns out to need it.

**3. Poetry or PDM.** Rejected. Both manage dependencies well but neither installs the
interpreter, so the Python version stays a property of the machine.

**4. `uv` with a pinned interpreter (chosen).** `uv` resolves, locks, and **installs the Python
version itself**, so both platforms run the same interpreter rather than inheriting one.

Also considered and rejected: pinning **3.14** because all five dependencies already declare it.
Rejected for the bootstrap because the constraint that matters is the whole transitive closure,
not the five direct dependencies, and nothing is gained today by being on the newest minor. Moving
up later is a one-line change to `.python-version`.

## Decision

**`uv`, with the interpreter pinned to 3.13 in `.python-version`, and every command run through
`uv run`.**

1. **No shell scripts.** Not `.sh`, not `.ps1`, not a `Makefile`. Anything that would be a script
   is a Python module invoked as `uv run python -m neuroprofile.<tool>`, which behaves identically
   on both platforms. This also keeps the commands in the documentation literally copy-pasteable
   on either machine.
2. **Line endings are decided by the repository**, in `.gitattributes` (`* text=auto eol=lf`), not
   by each machine's `core.autocrlf`. Checked on 2026-12-07: `core.autocrlf` was unset globally
   here, so without this file the two platforms would produce different bytes.
3. **Paths are never built from strings.** `pathlib` only, and only the `data/` layer touches the
   filesystem.
4. **CI runs on `ubuntu-latest` and `windows-latest`**, not on macOS. The reasoning, repeated in
   `ci.yml` itself: macOS is the development machine and is therefore exercised continuously by
   hand; Windows is the platform nobody looks at; and macOS runners bill at ten times the minute
   rate of Linux on a private repository, which makes a third runner a real cost for no new
   coverage. A macOS job is added if and when development moves off the Mac.
5. **The lockfile is committed** (`uv.lock`), and the `uv` version used by CI is pinned in the
   workflow, because a repository that commits a generated file has also pinned its generator.
6. **Dependencies are declared when first needed**, not provisioned in advance. At bootstrap the
   project has no runtime dependencies at all and a `dev` group with the tools the checks use.

## Consequences

**Good**

- The same interpreter and the same resolved dependency set on both platforms, verifiable from the
  lockfile.
- Windows coverage exists from the first commit: CI proves the environment builds and the suite
  runs there, which is the part most likely to break first.
- No script duplication, so there is no second copy of a command to drift.

**Bad or to watch**

- `uv` is a prerequisite a contributor must install, and it is a young tool: a superseding ADR is
  the exit if it becomes a liability.
- CI does not run on macOS, so a macOS-only regression would be caught by hand, not by a check.
  This is a deliberate trade for runner cost and is the first thing to revisit if the owner stops
  developing on a Mac.
- The architecture rule "no application module asks which operating system it is on" is **not yet
  asserted**, because there are no application modules: an assertion over an empty set is not an
  assertion. It is recorded as a task for the first module that writes a file.
- Pinning 3.13 while the system has 3.14.7 means `uv` downloads a second interpreter. That is the
  intended behaviour, not a defect.
