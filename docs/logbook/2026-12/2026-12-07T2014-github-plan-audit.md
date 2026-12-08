---
date: 2026-12-07
type: decision
refs: [ADR-0001, ADR-0002]
---

# Which platform guarantees the plan actually provides

## What changed

Dependabot alerts were enabled on the repository. Nothing else about the platform was changed.

Every capability the methodology leans on was probed one endpoint at a time, so that the
difference between *gated by the plan*, *switched off by default* and *not used* is on the
record instead of being guessed at.

## Why this was done now

ADR-0001 states that everything enters through a pull request and that `main` is protected. The
second half of that sentence is not enforced: the bootstrap entry recorded the `403`, but it did
not establish whether branch protection was the *only* casualty. A rule that the platform does
not enforce is a convention, and a convention that nobody wrote down as such becomes a false
guarantee six months later.

Alternatives that were live:

- **Assume branch protection is the only gap.** Rejected: it is the only one that was *tried*,
  which is not the same as the only one that exists.
- **Read GitHub's pricing page.** Rejected: the pricing page describes plans, not this
  repository. What a plan permits on a given repository is observable, and observing it costs
  one request per capability.
- **Upgrade first and audit afterwards.** Rejected: paying to remove a limitation nobody has
  measured is the definition of an unmeasured decision.

## What was measured

All commands run against `Alimander73/NeuroProfile` on 2026-12-07.

| Capability | Command | Result |
| --- | --- | --- |
| Branch protection | `gh api /repos/:o/:r/branches/main/protection` | `403` — *Upgrade to GitHub Pro or make this repository public to enable this feature* |
| Rulesets | `gh api /repos/:o/:r/rulesets` | `403` — same message |
| Code scanning | `gh api /repos/:o/:r/code-scanning/alerts` | *Code scanning is not enabled for this repository* |
| Secret scanning | `gh api /repos/:o/:r/secret-scanning/alerts` | *Secret scanning is disabled on this repository* |
| Dependabot alerts | `gh api /repos/:o/:r/vulnerability-alerts -i` | `404` before, `204` after `-X PUT` |
| Actions | `gh api /repos/:o/:r/actions/permissions` | `enabled: true`, `allowed_actions: all` |
| Environments | `gh api /repos/:o/:r/environments` | `total_count: 0` |
| Pages | `gh api /repos/:o/:r/pages` | `404` |
| Billable CI time | `gh api /repos/:o/:r/actions/runs/47865078358/timing` | `UBUNTU total_ms: 0`, `WINDOWS total_ms: 0`, `run_duration_ms: 22000` |
| CI jobs that really ran | `gh api /repos/:o/:r/actions/runs/47865078358/jobs` | three jobs, all `success`, 11 s to 18 s |
| Draft pull requests | `gh pr ready 1 --undo`, then `gh pr view 1 --json isDraft` | `true` — drafts work under this plan |

Two findings are worth separating from the rest.

**The `403` is one fact with several consequences.** Required status checks, required review,
`CODEOWNERS` with binding effect, linear history, and blocking force-pushes and deletion of
`main` are all expressed *through* branch protection. None of them is separately purchasable and
none is separately missing: they are one gate. Today the consequence is that continuous
integration can be red and the merge is still permitted. CI informs; it does not block.

**Three security features report "disabled", not "upgrade".** That wording is the distinction
that matters. Dependabot alerts were genuinely only switched off, and switching them on
succeeded. Whether secret scanning and code scanning can be switched on under this plan was
*not* established, because establishing it means changing a repository setting, and that is the
owner's call. Until then, the rule in `CLAUDE.md` that `.secrets/` is never committed is held up
by `.gitignore` and by discipline alone: nothing on the platform will stop a key that reaches a
commit.

## What was deliberately not done

- Secret scanning and code scanning were not switched on. Not measured, not assumed.
- Dependabot *security updates* — the part that opens pull requests by itself — were not
  enabled. An agent-shaped repository should not acquire an unbudgeted author before the factory
  that governs authorship exists.
- No `.github/dependabot.yml` was added. `pyproject.toml` declares no runtime dependencies yet,
  so a version-update schedule would be a configuration file with nothing to act on.
- The account's Actions quota was not read. The billing endpoint needs the `user` token scope,
  and widening a token's scope to satisfy curiosity is not a reason to widen a token's scope.

## A defect the first pull request exposed

Opening pull request #1 produced no usable continuous integration, which matters because the
pull-request flow is worth having only if checks run before a merge.

**An earlier version of this entry claimed that the pull-request event produced no run at all.
That claim was wrong, and it was wrong for an instructive reason: every check was made within
three minutes of opening the pull request, and the run was created at `19:23:02Z`, roughly six
minutes after.** Querying `total_count` and reading `0` measured the clock, not the platform. The
corrected record:

| Check | Command | Result |
| --- | --- | --- |
| Runs from the pull-request event, within 3 min | `gh api "/repos/:o/:r/actions/runs?event=pull_request"` | `total_count: 0` — too early to mean anything |
| The run that did appear | same, later | run `47900294459`, head `c45da99`, `conclusion: startup_failure` |
| Its jobs | `gh api /repos/:o/:r/actions/runs/47900294459/jobs` | `total_count: 0` — no job was ever scheduled |
| Checks as the pull request saw them | `gh pr checks 1` | *no checks reported* |
| Workflow state | `gh api /repos/:o/:r/actions/workflows` | `CI`, `state=active` |
| What the trigger block parses to | `yaml.safe_load` of `ci.yml` | `{'pull_request': None, 'push': {'branches': ['main']}}` |

So the workflow is active, the trigger is correct, `pull_request: None` means every default type,
and the `push` trigger in the *same* block works: two green runs on `main`. The configuration is
not the fault. A run was created and then failed before any job reached a runner.

The cause is not established here. The leading hypothesis is that the account's Actions allowance
for private repositories was exhausted, which stops runs on a private repository rather than
slowing them, and which would not apply to a public repository, where standard runners are
unmetered. Reading the allowance needs the `user` scope on the token, and widening a token's scope
is the owner's decision, not an agent's.

What it meant in the meantime: `main` had neither a gate that blocks a bad merge **nor** a signal
that there is one. The second half is the worse of the two.

The hypothesis was tested the next day by publishing the repository. See
`2026-12-08T1210-publish-and-mirror-cars.md`.

## What could not be verified

- The billable-minutes figure. The API reports `total_ms: 0` for both runs. Private-repository
  Actions minutes are metered and Windows is billed at a multiple of Linux, so a zero is more
  likely to mean *not yet attributed* than *free*. It is recorded as measured and not
  interpreted. It is irrelevant at 22 seconds a run and will stop being irrelevant the first
  time a pipeline touches a recording.

## What was audited before publishing was proposed

The `403` names its own two remedies: GitHub Pro, or a public repository. The second one is
free, and it closes more than branch protection — on a public repository, secret scanning with
push protection, code scanning, Pages and unmetered standard-runner minutes all become
available. It also has consequences that are not reversible by flipping the switch back.

Audited before proposing it:

| Checked | Command | Result |
| --- | --- | --- |
| Anything sensitive ever committed | `git log --all --name-only --format=''` | 33 paths, all documentation, configuration, tests and one source file |
| `.secrets/`, `.env`, credentials, tokens, keys, unversioned data in history | same output, filtered | nothing |
| Commit identities | `git log --all --format='%an <%ae>'` | one identity across all three commits, the owner's personal address |
| Licence | `ls LICENSE*` | no licence file |

The history is clean: there is nothing in it that should not be read. Two consequences remain
and belong to the owner, not to this entry:

1. The commit metadata carries the owner's personal email address, and on a public repository
   that address is readable and harvestable. Rewriting history or setting a GitHub `noreply`
   address is possible, but only *before* publication is it cheap. The owner chose the `noreply`
   address; what that cost is recorded in `2026-12-08T1210-publish-and-mirror-cars.md`.
2. There is no licence. Published without one, the work is readable and forkable while being
   formally all-rights-reserved — the most ambiguous of the available states, in a repository
   whose vision document is still `draft`.

**ADR-0002 would also need revisiting.** Its fourth point justifies a CI matrix of Linux and
Windows, and the exclusion of macOS, partly on cost: macOS runners bill at ten times the Linux
rate and the owner's development machine is already a Mac. On a public repository, standard
runners cost nothing, so half of that reasoning stops applying. ADRs are immutable, so this is
either a dated amendment to ADR-0002 or a new ADR that supersedes its fourth point. Which of the
two, and whether macOS then enters the matrix, is an architecture decision and the owner's.

## Pending, and who decides

| Pending | Who decides |
| --- | --- |
| Public repository, or GitHub Pro, or neither | Owner |
| A `noreply` commit address before any publication | Owner |
| The licence | Owner |
| Secret scanning and code scanning, once the plan permits them | Owner |
| Amending or superseding ADR-0002's fourth point, and whether macOS joins the CI matrix | Owner |
| Why the pull-request run failed at startup — tested on 2026-12-08, see the next entry | Owner |
| Branch protection configured the moment it becomes available | Agent, on the owner's go-ahead |
