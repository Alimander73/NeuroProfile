---
date: 2026-12-08
type: decision
refs: [ADR-0001, ADR-0002, PR-7, PR-10]
---

# macOS leaves the merge gate, nine hours after joining the matrix

## What happened

`#8` and `#9` merged. Going for `#10` revealed that `#7`'s macOS check was not pending but
**failed** — and the failure was not a test.

| Job, run `48076638569` | Conclusion | Steps executed | Duration |
| --- | --- | --- | --- |
| `tests (ubuntu-latest)` | success | 8 | 8 s |
| `tests (windows-latest)` | success | 8 | 20 s |
| `checks` | success | 9 | 7 s |
| **`tests (macos-latest)`** | **cancelled** | **0** | **15 m 02 s** |

`gh api repos/Alimander73/NeuroProfile/actions/runs/48076638569/jobs`. Zero steps means the runner
never picked the job up. It queued for fifteen minutes and was cancelled. Nothing of ours ran.

`gh pr checks` reports `cancelled` as `fail`, and under ADR-0001 — *"CI must be green to merge"* —
that made a pull request with nothing wrong in it unmergeable.

## The decision

**`macos-latest` stays in the matrix and leaves the pull-request gate.** It runs on pushes to
`main`. ADR-0002 is amended a second time, on the same day as the first, and the first amendment is
not edited.

```yaml
os: ${{ github.event_name == 'pull_request'
        && fromJSON('["ubuntu-latest", "windows-latest"]')
        || fromJSON('["ubuntu-latest", "windows-latest", "macos-latest"]') }}
```

## Why the gate is the wrong place for this job

A check that fails for reasons unrelated to what it watches **trains whoever is merging to click
past red.** That habit costs more than this job's coverage is worth.

Today the red was investigated and turned out to be infrastructure. The fifth time it will not be,
and the fifth time will be the time the red was real. This repository has five recorded incidents
in eleven days of controls that looked healthy and were not; a gate that cries wolf is the same
failure wearing the opposite clothes.

## Why the coverage loss is small — checked case by case, not assumed

| Candidate loss | Verdict |
| --- | --- |
| Case-insensitive filesystem | **Nothing lost.** Linux is case-sensitive, macOS and Windows are not, so `ubuntu` + `windows` bracket it from both sides. `guard_paths.py`'s `casefold()` comparison is exercised by the Windows job |
| Path separators, line endings | **Nothing lost.** Windows is the outlier on both |
| Symlinks | **Almost nothing.** Exercised on `ubuntu`; the test skips cleanly where symlinks are refused |
| `Path.resolve()` through `/tmp` → `/private/tmp` | **Genuinely macOS-only**, and the guard depends on it deliberately — but macOS is the development machine, so a human runs the suite on it every day |

Which yields the argument that actually decided it, and it inverts the intuition:

> **Windows is the platform that most needs a gate. macOS is the platform that least needs one.**

Of the three, macOS is the only one with a person running `uv run pytest` on it daily. Windows has
nobody. The first amendment's own words — macOS *"now covered by a machine rather than by the
assumption that the developer would have noticed"* — were a **coverage** argument used to justify a
**gate**, and coverage does not require gating.

## A fact this morning's amendment did not know

| | Development machine | CI runner |
| --- | --- | --- |
| Platform | `x86_64-apple-darwin` | **`macos-26-arm64`** |
| uv build | `uv-x86_64-apple-darwin` | `uv-aarch64-apple-darwin` |

Measured: `uv --version` locally, and the runner's own log —
*"Image: macos-26-arm64"*, *"Downloading uv from … uv-aarch64-apple-darwin.tar.gz"*.

**The macOS job never tested the development platform.** It tests arm64 macOS; the development
machine is Intel macOS. The two are covered once each, by different means, and neither covers the
other. "macOS is covered" was never quite the true sentence.

## The trigger to put it back, which is what makes this reversible

Written into ADR-0002 rather than left to memory. The first of these to land restores
`macos-latest` to the pull-request matrix, **in the same pull request that lands it**:

1. `numpy`, `scipy`, `torch` or `mne` enters the dependencies — platform wheels, BLAS backends
   (Accelerate against OpenBLAS), numerical differences. None of that is visible from one platform.
2. `multiprocessing` is used anywhere — `spawn` on macOS against `fork` on Linux, a classic source
   of code that passes on one and deadlocks on the other.
3. Anything touches file watching, resource limits or temp-directory semantics.

None exists today: the dependency set is `ruff`, `pytest` and the standard library. That is the
whole reason this is affordable now and will not be later.

## Alternatives discarded

- **`continue-on-error: true` on the macOS job.** Rejected, and it is worse than it looks: it leaves
  a check reporting success for a job that may never have executed. If a guarantee is being reduced,
  the reduction has to be visible, or the check is lying in green.
- **Keep it and re-run by hand.** This is what was done for `#7` as an immediate unblock
  (`gh run rerun --failed`, attempt 2), and it is fine as a one-off. As a policy it is a manual step
  nobody will remember, which is how a convention becomes a gap.
- **Remove macOS entirely.** Throws away the `Path.resolve()` coverage and the platform the product
  claims to support, to solve a scheduling problem.

## The condition this decision depends on

**A red `main` has to be acted on.** Moving the job to `main` pushes trades a blocking gate for a
reporting one, and a reporting check nobody reads is a decoration — which is precisely the failure
this repository keeps finding. Nothing in the repository enforces that anyone looks. It is recorded
here as the known weak point of this decision rather than left implicit.

## What was measured

| Claim | Command |
| --- | --- |
| The suite and contract pass, 116 tests | `uv run --frozen pytest -q` |
| Lint clean | `uv run --frozen ruff check .` |
| The workflow still parses and `os` is a single scalar expression | `yaml.safe_load` on `ci.yml`, via `uv run --with pyyaml` |
| The job was cancelled with zero steps after 15 m 02 s | `gh api …/actions/runs/48076638569/jobs` |
| The runner is arm64 and the development machine is not | runner log *"Image: macos-26-arm64"*; `uv --version` locally |

The expression itself is **verified by this pull request**: if it is right, this PR shows two test
jobs instead of three, and the push to `main` after merge shows three.

## Pending

| Pending | Owner |
| --- | --- |
| `#7` and `#10`, still open — their runs were created under the old workflow, so they keep the three-job matrix until rebased or re-run | whoever merges them |
| `#2`, open since the morning and green — its branch predates the macOS matrix entirely | the owner |
| Whether a red `main` gets acted on, which this decision assumes | the owner |
| Restoring macOS to the gate on the trigger above | whoever lands the first scientific dependency |
