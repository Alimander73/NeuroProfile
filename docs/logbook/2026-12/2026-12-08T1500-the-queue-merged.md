---
date: 2026-12-08
type: milestone
refs: [ADR-0001, ADR-0002, ADR-0004, Q-003, PR-3, PR-4, PR-5, PR-6]
---

# The queue merged, and the first eleven days of the contract are on `main`

## What was done

The owner approved the merge of `#3 → #4 → #5 → #6`. All four were `MERGEABLE` / `CLEAN` with
every check passing before any of them was touched. They are now on `main`:

| PR | Head | Merge commit |
| --- | --- | --- |
| #3 | `docs/adr-0004-factory` | `a6a99a5` |
| #4 | `feat/factory-guard` | `2b01571` |
| #5 | `docs/science-datasheets` | `2150c59` |
| #6 | `docs/validation-protocol` | `6ae6ce6` |

`main` therefore carries, for the first time: ADR-0004 accepted, the factory's guard with its
budget declaration and ledger, the three dataset datasheets, the validation protocol with `Q-003`
closed, the first product module (`src/neuroprofile/validation.py`), and `macos-latest` in the CI
matrix.

PR #2 was left open on purpose: it was not in the queue the owner approved.

## Why merge commits, and not squash

ADR-0001 fixes the branching model but says nothing about the merge method, so the referent was
measured rather than assumed. The last five merges on `rerades/cars`:

```
gh api repos/rerades/cars/commits/<sha> --jq '.parents | length'
```

| Commit | Parents | Subject |
| --- | --- | --- |
| `f1c4262` | 2 | `Merge pull request #1482 from rerades/chore/factory-state` |
| `049edc7` | 2 | `Merge pull request #1481 ...` |
| `f70c33f` | 2 | `Merge pull request #1480 ...` |
| `4e9d274` | 2 | `Merge pull request #1475 ...` |
| `97d0188` | 2 | `Merge pull request #1474 ...` |

Two parents in every case: CARS uses merge commits. `gh pr merge --merge` was used accordingly.

This is not a cosmetic choice. Squashing would have collapsed each branch into one commit and
destroyed the practice this repository took from the playbook — *the decision commit before the
implementation commit*. It survived, and the graph shows it:

```
* a6a99a5 Merge pull request #3
| * 7d8ac4a docs(adr): accept ADR-0004
| * aaaff8b docs(adr): ADR-0004 for the factory, and macOS into the CI matrix
* 2b01571 Merge pull request #4
| * f2ff720 feat(factory): the guard, the budget declaration and the ledger
```

The decision, its acceptance and its implementation are three separate commits on `main`, in
order. Under a squash they would have been one, and the practice would exist only in this logbook.

## The trap in merging a stack

`#4` was stacked on `#3`, and `#6` on `#5`. The expectation was that GitHub would retarget a
stacked pull request onto `main` once its base merged. **It did not.**

| Fact | Evidence |
| --- | --- |
| After `#3` merged, `#4` still had `base=docs/adr-0004-factory` | `gh pr view 4 --json baseRefName` |
| The repository does not delete branches on merge | `allow_squash/merge/rebase: true`, `delete_branch_on_merge: false` |

GitHub retargets a child pull request only when it **deletes** the base branch on merge. With
`delete_branch_on_merge: false` the base branch survives, so the child keeps pointing at it. Had
this gone unnoticed, `#4` would have merged the guard into a branch that was already merged and
abandoned, and `main` would never have received it — while the pull request would have reported
success.

Both children were retargeted explicitly with `gh pr edit <n> --base main` before merging. The
rule: **when merging a stack bottom-up in a repository that keeps its branches, retarget each
child onto `main` and confirm the base, before merging it.**

## What this closes

The defect recorded in `2026-12-08T1450-the-guard-blocked-the-session.md` is gone, and gone for
the reason that entry predicted:

```
git ls-files .claude
.claude/hooks/guard_paths.py
.claude/settings.json
```

The hook configuration and the script it names are both on `main`, so every branch opened from
here carries the script on disk and not only in the session's memory.

## What was measured

| Claim | Command |
| --- | --- |
| The whole contract passes together for the first time: **116 passed** | `uv run --frozen pytest -q` on `main` |
| Lint and format clean across 47 files | `uv run --frozen ruff check .`, `ruff format --check .` |
| The CI matrix on `main` is ubuntu + windows + macos | `grep -n "os:" .github/workflows/ci.yml` |
| The guard is tracked on `main` | `git ls-files .claude` |
| CI green on `a6a99a5` | run `48076116960` |

The test count is worth a note: 43 on `docs/validation-protocol`, 92 on `feat/factory-guard`,
**116 together**. The branches were never run against each other until now, which is the standing
argument against letting a queue grow four deep.

## Pending, and who decides

| Pending | Owner |
| --- | --- |
| CI on the tip of `main` (`6ae6ce6`) was still queued when this was written — runs `48076210434`, `48076251899`, `48076297163` | report when it lands |
| Amend ADR-0004 with the dated note narrowing the "inert" claim | the owner |
| Register or rename the `C-` claim series | the owner |
| The verdicts on `DS-001`, `DS-002`, `DS-003`, which is all `Q-001` now waits on | the owner |
| PR #2, still open | the owner |
| `mypy`, now overdue: `src/neuroprofile/validation.py` is typed and on `main` | the owner, because it changes CI |
| A control for the preprocessing-leakage rule in C-1 — still a rule with no control | whoever writes the first pipeline |
| Branch protection on `main`, now that the repository is public | the owner |

The second-to-last is the one that matters most. The validation protocol forbids fitting a scaler
or an ICA on data that includes the test split, and nothing asserts it. That is the same shape of
gap the guard's wiring had this morning: a rule on record, with no control behind it.
