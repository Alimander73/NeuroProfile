---
date: 2026-12-08
type: decision
refs: [ADR-0001, ADR-0002, ADR-0003]
---

# Published, authorship rewritten, and what measuring CARS actually showed

## What changed

1. Every commit's author and committer address was rewritten from the owner's personal address to
   their GitHub `noreply` address, and the repository's local `user.email` now uses it, so new
   commits inherit it.
2. The repository was made **public**.
3. Continuous integration now runs on pull requests. It did not before.

What did **not** change: the macOS-only reconfiguration the owner conditionally asked for. The
condition was that it reduce the distance to the reference repository, and the measurement says it
would do the opposite. Details below.

## Why

The owner's second objective for this project is to learn the way of working of the reference
repository `rerades/cars`, not only to arrive at a product. That makes "how close are we to CARS,
and on which axis" a question worth answering with commands rather than with recollection.

Alternatives that were live for the authorship rewrite:

- **Publish as-is.** Rejected by the owner: a public repository exposes commit metadata, and the
  personal address in it is harvestable.
- **Start a fresh repository with a clean history.** Rejected: it would discard the bootstrap
  history, which is the record of how the contract was built, and that record is the point.
- **Rewrite in place before publishing.** Chosen. Five commits, one author, no merges — the
  cheapest moment this will ever be.

## What was measured

### The rewrite

| Check | Command | Result |
| --- | --- | --- |
| Commits rewritten | `git filter-branch --env-filter … -- main docs/github-plan-audit` | 5 commits across both branches |
| Authorship afterwards | `git log main docs/… --format='%ae \| %ce' \| sort -u` | one identity, the `noreply` form, on every commit |
| Content untouched | `git diff --stat <backup> <rewritten>` | empty — no file changed |
| Personal address in any file, any revision | `git grep -I -l v\.musumeci $(git rev-list --all)` | no match |
| Remote agrees | `gh api /repos/:o/:r/commits --jq '.[].commit.author.email'` | the `noreply` form on all three commits of `main` |
| Old objects locally | `git reflog expire --expire=now --all && git gc --prune=now` | gone |

### Publication, and the hypothesis from the previous entry

| Check | Command | Result |
| --- | --- | --- |
| Visibility | `gh api /repos/:o/:r --jq '{visibility,private}'` | `public`, `private: false` |
| Pull-request run after publication | `gh api "/repos/:o/:r/actions/runs?event=pull_request"` | run `48045886907`, `completed/success` |
| Its jobs | `gh api /repos/:o/:r/actions/runs/48045886907/jobs` | `checks`, `tests (ubuntu-latest)`, `tests (windows-latest)` — all `success` |
| Branch protection | `gh api /repos/:o/:r/branches/main/protection` | *Branch not protected* — the `403` is gone, the capability exists |
| Security features | `gh api /repos/:o/:r --jq '.security_and_analysis'` | secret scanning, push protection, validity checks and Dependabot security updates all now listed as `disabled`, i.e. configurable |

The same pull-request event that failed at startup on a private repository succeeded on a public
one, with three jobs on two platforms. That is consistent with the exhausted-allowance hypothesis
and it is **not** proof of it: the allowance itself was never read, because reading it needs a
token scope that was not granted. What is established is the effect, not the mechanism.

### CARS, measured rather than remembered

| Question | Command | Answer |
| --- | --- | --- |
| Which runners does CARS use? | `gh api /repos/rerades/cars/contents/.github/workflows/<each>` piped to `grep runs-on` | `ubuntu-latest`, in **all 7 jobs across all 4 workflows**. No macOS anywhere. No matrix. |
| What triggers its CI? | same, `ci.yml` | `on: pull_request:` plus `push: branches: [main]` — byte-for-byte the shape this repository already uses |
| Is its `main` protected? | `gh api /repos/rerades/cars/branches/main --jq '.protected'` | **`false`** |
| Does it use rulesets? | `gh api /repos/rerades/cars/rules/branches/main` | no rules reported |

Three consequences follow, and they are the substance of this entry.

**The macOS-only reconfiguration would increase the distance, not close it.** CARS runs every job
on Linux. A repository that runs only on macOS is further from that than one that runs on Linux,
Windows and macOS. The owner's instruction was explicitly conditional on the change bringing the
two closer, so the condition is false and the change was not made. What *would* follow the CARS
practice is the principle underneath its single runner: the matrix covers the platforms the
software claims to support. CARS claims one and tests one. This repository claims Windows and
macOS and tests Windows and Linux, which leaves the claimed platform untested and an unclaimed one
covered.

**The `403` that was chased for two entries guarded a capability CARS does not use.** Its `main`
is unprotected. Everything the previous entry listed as a casualty of the plan — required checks,
required review, binding `CODEOWNERS`, linear history — is absent from the reference repository by
choice, not by billing. Publishing therefore did not close a gap with CARS on that axis. There was
no gap.

**Where CARS puts its enforcement is the actual difference.** Not in GitHub's settings, but in the
factory: a pre-tool hook that fails closed on write paths, a budget file that declares which paths
and tools an agent may touch, a run ledger, and a reviewer that labels and never merges. This
repository has `docs/process/agents.md`, in which all seven roles are marked `planned`. That is the
whole remaining distance, and no repository setting shortens it.

## A consequence that was not anticipated

Force-pushing the rewritten branch made pull request #1's head commit unreachable. GitHub closed
the pull request automatically and then refused to reopen it: `Could not open the pull request
(reopenPullRequest)`. It was superseded by #2, with identical content.

The lesson is an ordering rule, and it is cheap to state and expensive to rediscover: **rewrite
history before opening a pull request, never underneath one.**

## What was deliberately not done

- **macOS-only.** The condition the owner attached to it is false, as measured above.
- **Adding `macos-latest` to the matrix.** It is now free and it would make the matrix honest
  about what the project claims to support, but it changes ADR-0002's fourth point, and ADRs are
  immutable: that is an amendment or a superseding ADR, and architecture is the owner's.
- **Branch protection.** Now available, and deliberately left unset pending the owner, for a
  reason that only appeared once CARS was measured: CARS does not use it. Configuring it is a
  defensible departure from the reference, not a step towards it, and a solo maintainer cannot
  approve their own pull request, so a required review would deadlock every merge.
- **Secret scanning, push protection, code scanning.** Available now. Not switched on without the
  owner, since they change what the platform does to a push.
- **The licence.** Still undecided. The repository is therefore public, readable and forkable while
  being formally all rights reserved.

## What could not be verified

- Whether GitHub still retains the pre-rewrite objects. Unreachable objects are not necessarily
  collected at once, and the old commit identifiers appear in the body of pull request #1 and in
  this logbook. The repository was private for the whole life of the old history, so nobody could
  have read it then; the guaranteed-clean alternative was a fresh repository, which the owner
  rejected for good reason.
- The Actions allowance, and therefore the mechanism behind the startup failure.

## Pending, and who decides

| Pending | Who decides |
| --- | --- |
| Whether `macos-latest` joins the CI matrix, and whether that is an amendment to ADR-0002 or a new ADR | Owner |
| Whether `main` gets branch protection, given that CARS does not use it | Owner |
| Secret scanning, push protection and code scanning | Owner |
| The licence | Owner |
| Keeping the owner's email private at account level, which this repository cannot do for them | Owner |
| The factory: budgets, the fail-closed hook, the run ledger, the reviewer that never merges | Owner approves the ADR; agent builds it |
