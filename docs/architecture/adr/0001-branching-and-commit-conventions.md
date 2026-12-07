# ADR-0001 — Branching and commit conventions

- **Status:** accepted
- **Date:** 2026-12-07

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
