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
