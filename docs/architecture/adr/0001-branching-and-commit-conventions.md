# ADR-0001 — Branching and commit conventions

- **Status:** accepted
- **Date:** 2026-12-07
- **Amended 2026-12-08:** the second dated exception below said branch protection on `main` *"may
  not be enforceable by the server"*, because GitHub restricts it on private repositories by
  account plan, and instructed that this ADR be amended with a dated note if that changed. **It
  changed: the repository became public on 2026-12-08, and branch protection is now enabled.** The
  sentence in the table above — *"Protected. Never committed to directly. CI must be green to
  merge"* — is therefore held by the platform and no longer by convention alone.

  What is enforced, as configured on 2026-12-08:

  | Setting | Value | Why |
  | --- | --- | --- |
  | Required status checks | `checks`, `tests (ubuntu-latest)`, `tests (windows-latest)` | the three jobs a pull request actually runs |
  | Required reviews | **none** | a solo maintainer cannot approve their own pull request, so a required review would deadlock every merge |
  | Force pushes, branch deletion | refused | `main` is the one place history is not rewritten |
  | Linear history | **not** required | the merge method is the merge commit, which is what preserves the decision commit before the implementation commit |
  | Administrator enforcement | **off** | the owner keeps a way through, deliberately; see the weak point below |

  **`macos-latest` is not a required check**, and must not become one while ADR-0002's second
  amendment stands: it is not in the pull-request matrix, and it has been cancelled with zero
  steps executed after fifteen minutes in the queue. A required check that is not produced by a
  pull request would block every merge.

  > ***Amended 2026-12-13, story `#58`.*** Half of that sentence is now false and the conclusion is
  > unchanged. `ADR-0006` brought `mne` and `numpy` into the dependencies, which is exactly the
  > trigger `ADR-0002`'s second amendment names, so **`macos-latest` is back on the pull-request
  > matrix** and the conditional in `ci.yml` is gone. It is still **not a required check and must
  > not become one**: the fifteen-minute queue and the zero-step cancellation were measured and
  > nothing about them has changed, so a macOS job that never gets a runner must not be able to
  > block a merge. What changed is that the three required checks — `checks`, `tests
  > (ubuntu-latest)`, `tests (windows-latest)` — are now a **subset** of what a pull request runs
  > rather than all of it, and that is deliberate.

  **Up-to-date branches are not required** (`strict: false`), so a check is green on the branch as
  it was, not on the merge result. That gap is real and it is the one the 15:00 entry of
  2026-12-08 measured — four branches passing separately at 43 and 92 tests, never run against
  each other until they were all on `main` together at 116. It is left off because these five
  pull requests carry documentation on disjoint paths, and requiring it would force a rebase of
  the whole queue after every merge. **The trigger to turn it on is the first pull request that
  carries source code rather than documentation.**

  **The known weak point**, recorded rather than left implicit: with administrator enforcement off,
  nothing stops the owner from merging red. This departs from the reference repository, whose
  `main` is not protected at all — so the departure is deliberate and justified by this ADR's own
  sentence, which until today described something no mechanism enforced.
- **Amended again 2026-12-08, the same evening: `strict: true` is on.** The amendment above left
  up-to-date branches unrequired and named the condition that would turn them on — *"the first pull
  request that carries source code rather than documentation."* `#16` was it: `mypy`, a `py.typed`
  marker, and annotations in the guard, the ledger and three test modules. **The trigger fired
  about three hours after it was written, and it is honoured in the same session.**

  A green check now means green on the **merge result**, not on the branch as it was. That closes
  the gap the 15:00 entry measured — four branches passing separately at 43 and 92 tests, never run
  against each other until all four were on `main` together at 116 — and it replaces a manual step
  with a mechanism: on the evening of 2026-12-08 two of six pull requests shared `CLAUDE.md` and
  two shared `pyproject.toml`, and the combinations were verified by hand, by noticing. Noticing is
  not a control.

  **Enabled while nothing was in flight** (`gh pr list --state open` → `0`), which is the only
  moment this costs nothing, and it is that moment precisely because the queue had just been
  emptied.

  **The cost, and the counter-trigger, because the cost is real and arrives later.** Each merge
  invalidates every other open pull request, so a queue of *N* costs *N−1* extra CI passes; the six
  of this evening would have cost about fifteen runs rather than the two done by hand. That bites
  when the factory opens `agent/<agent>/<run_id>` branches in parallel, which is the thing
  concurrency exists to speed up. And it crosses the other live trigger: **if `macos-latest`
  returns to the pull-request gate** — `ADR-0002`'s second amendment fires that on `numpy`, `scipy`,
  `torch` or `mne` entering the dependencies, of which there are none today — then *N−1* extra
  passes meet a runner queue measured at 15 m 02 s, and merging serialises.

  > **Counter-trigger:** if a queue of parallel agent pull requests makes merging serialise,
  > `strict` is revisited **with the measurements from `ops/runs/`** — not because it is annoying.
  > That is how this project revises a number, and `ADR-0004` point 3 already makes it the rule for
  > the budget file.

## Context

The project is built by an owner acting as Product Owner plus, later, a factory of autonomous
agents working in parallel. Two properties matter more than anything else a branching model can
offer:

1. **Nothing enters the default branch unreviewed**, because an agent can open a pull request in
   minutes and nobody reads every line.
2. **Branches must be short-lived**, because parallel agents that each hold a branch open for days
   produce conflicts faster than a person can resolve them.

The reference project (`rerades/cars`, inspected 2026-12-07) runs exactly this way: its remote has
a single branch, `main`, with over 1,400 pull requests merged into it, and no `develop` or
`release` branch at any point in its history.

## Options considered

**1. Gitflow (`develop`, `release/*`, `hotfix/*`).** Rejected. Gitflow exists to coordinate
several people and to support multiple released versions at once. There is one owner, continuous
delivery and no supported old versions; `develop` would only add a second place where work can
diverge, and a second merge to get wrong.

**2. Trunk-based with direct commits to `main` behind a strong test suite.** Rejected. It removes
the review gate, which is the one thing an agent-built repository cannot afford to lose. The
reference project's own rule is explicit: everything through a pull request, never a direct commit.

**3. Trunk-based with short-lived branches and mandatory pull requests (chosen).**

Also considered and rejected as part of option 3: naming agent branches after the story rather
than the run. The run identifier is what ties a branch to its ledger row, its cost and its trace;
a story can take several runs.

## Decision

**Trunk-based on a protected `main`, with short-lived branches and every change entering through a
pull request.**

| Branch | Purpose |
|---|---|
| `main` | Protected. Never committed to directly. CI must be green to merge |
| `story/<issue>-<slug>` | One story, one pull request |
| `agent/<agent>/<run_id>` | One autonomous run, in its own worktree |
| `exp/<exp-id>-<slug>` | One ML experiment. May never merge; what merges is the pipeline and the row in the experiment record |
| `fix/<slug>`, `docs/<slug>`, `chore/<slug>` | Focused one-off work |

**Commit format:** `type(scope): subject`, in English, imperative, with
`type` in `feat | fix | docs | test | chore | data | exp`. An autonomous agent run commits as
`<agent>: subject` instead, so that `git log` alone distinguishes what a person wrote from what an
agent wrote.

A commit subject names the deliverable **and the defect** when it fixes one: `fix(signal): epochs
dropped the last sample when the recording length was odd`, not `fix(signal): bug fix`. The reason
is that the commit history is the only retrospective record that is written while the facts are
fresh.

**Two dated exceptions, recorded here rather than left as custom:**

1. **The bootstrap commits go directly to `main`** (2026-12-07), because a repository with no
   history has nothing to open a pull request against. From the second change onward, the rule
   holds without exception.
2. **Branch protection on `main` may not be enforceable by the server.** GitHub restricts
   protected branches and rulesets on private repositories depending on the account plan. If it
   cannot be enabled, the rule is held by CI and by convention, not by the platform. Whichever is
   the case is recorded in the logbook entry of the bootstrap, and this ADR is amended with a
   dated note if it changes.

## Consequences

**Good**

- One place where work converges, so a conflict is visible within hours instead of weeks.
- `git log` separates human from agent authorship without any extra tooling.
- A failed experiment leaves a branch and a record without polluting `main`.

**Bad or to watch**

- Short-lived branches require the work to be sliced small. A story that cannot fit in one pull
  request is a planning defect, not a branching one.
- `exp/*` branches accumulate. They are pruned once their row exists in the experiment record; the
  rule for when belongs to the ADR that creates that record.
- Without server-side protection, nothing stops a mistaken direct push. The mitigation is that the
  owner is the only human with write access, and the bootstrap is the only time it is done on
  purpose.
