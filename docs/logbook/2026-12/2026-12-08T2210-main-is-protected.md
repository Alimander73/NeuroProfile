---
date: 2026-12-08
type: decision
refs: [ADR-0001, ADR-0002, PR-13]
---

# `main` is protected, eleven days after the ADR said it was

## What changed

Branch protection is enabled on `main`, and `ADR-0001` carries the dated note its own second
exception asked for.

| Setting | Value |
| --- | --- |
| Required status checks | `checks`, `tests (ubuntu-latest)`, `tests (windows-latest)` |
| Up-to-date branch required (`strict`) | **false** |
| Required reviews | **none** |
| Force pushes, deletions | refused |
| Linear history | not required |
| Administrator enforcement | off |

`ADR-0001`'s table has said since 2026-12-07 that `main` is *"Protected. Never committed to
directly. CI must be green to merge."* Until today that sentence described a convention. Its own
exception 2 explained why — GitHub restricts protected branches on private repositories by account
plan, measured as a `403` on 2026-12-07 — and instructed that the ADR be amended with a dated note
if that changed.

**It changed on 2026-12-08, when the repository became public, and nobody acted on it for eleven
hours.** The `403` was recorded; the capability appearing was recorded in the 12:10 entry as
*"the `403` is gone, the capability exists"*; and the gap between the sentence and the mechanism
stayed open until now.

## Why these settings and not the obvious stricter ones

- **No required reviews.** A solo maintainer cannot approve their own pull request. A required
  review would deadlock every merge, which is how a control gets switched off a week later. This
  was measured as the reason in the 12:10 entry and it has not changed.
- **`macos-latest` is not a required check, and must not become one** while ADR-0002's second
  amendment stands. It is not in the pull-request matrix at all, so requiring it would block every
  merge on a check that is never produced. Verified on `PR-13`, the first pull request opened
  under protection: `gh pr checks 13` reports exactly three checks, all passing, and no macOS job.
- **Linear history is not required**, because it would forbid merge commits, and the 15:00 entry
  argued at length that merge commits are what preserve the practice of a decision commit before
  its implementation commit. A squash would have collapsed them.
- **Administrator enforcement is off.** The owner keeps a way through.

## The two weak points, stated rather than implied

1. **`strict: false` means green on the branch as it was, not on the merge result.** This is the
   exact gap the 15:00 entry measured: four branches passed separately at 43 and 92 tests and were
   never run against each other until all four were on `main` together at 116. It is left off
   because the five pull requests in tonight's block carry documentation on disjoint paths, and
   turning it on would force a rebase of the whole queue after every merge. **The trigger to turn
   it on is written into the ADR: the first pull request carrying source code rather than
   documentation.**
2. **With administrator enforcement off, nothing stops the owner merging red.** The protection
   raises the cost of doing it by accident; it does not prevent doing it on purpose.

Both are the honest shape of this control. A protection described as stronger than it is would be
the same defect as the one `ADR-0004` was amended for an hour ago.

## Alternatives discarded

- **Required reviews with a `CODEOWNERS` file.** Deadlocks a single maintainer, as above.
- **`strict: true` now.** Rejected for tonight's queue, with the trigger recorded instead of the
  intention. A rule with a written trigger is kept; a rule with a good intention is not.
- **Rulesets instead of classic branch protection.** Rejected: the capability was probed on
  2026-12-07 and it is the same gate, and classic protection is what ADR-0001's exception describes
  and what the probe measured. Changing mechanism and enabling it in one step would make neither
  verifiable.
- **Leave it unprotected, as the reference repository does.** Rejected, and this is the one place
  tonight where this project deliberately departs from `rerades/cars`. The 12:10 entry established
  that the reference's `main` is unprotected by choice, so protection is a departure rather than a
  step towards it. It is taken anyway because `ADR-0001` already claims the property in writing,
  and a claimed guarantee with no mechanism is worse than an honest convention.

## What was measured

| Claim | Command |
| --- | --- |
| `main` was unprotected before this change | `gh api repos/Alimander73/NeuroProfile/branches/main/protection` → *Branch not protected* (404) |
| It is protected now, with exactly those three checks | `gh api repos/Alimander73/NeuroProfile/branches/main --jq '{protected, required_checks: .protection.required_status_checks.contexts}'` → `{"protected": true, …}` |
| A pull request produces exactly those three checks, and no macOS job | `gh pr checks 13` → `checks`, `tests (ubuntu-latest)`, `tests (windows-latest)`, all `pass` |
| Suite and contract pass, **116 passed** | `uv run --frozen pytest -q` |
| Lint and format clean | `uv run --frozen ruff check .`, `uv run --frozen ruff format --check .` |

The third row is worth keeping: it verifies the conditional matrix expression of ADR-0002's second
amendment and the protection configuration at the same time, from the pull request's own point of
view rather than from the workflow file.

## Pending

| Pending | Owner |
| --- | --- |
| `strict: true`, on the first pull request carrying source code | whoever opens it |
| Whether a red `main` gets acted on — the protection does not touch pushes to `main` by the owner | the owner |
