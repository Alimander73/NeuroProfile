---
date: 2026-12-27
type: decision
refs: [ADR-0001, ADR-0002, ADR-0006]
---

# macOS leaves `push` to `main` again, and two sentences stop being stale

What I reported to the owner first was wrong in its diagnosis, and the correction is the useful part.
I said `ci.yml` claimed macOS runs *«on the weekly schedule and on workflow_dispatch only»* while the
YAML ran it everywhere, and that the file therefore did not tell the truth. **It does.** That
paragraph is corrected further down in the same comment block — *«Overtaken on 2026-12-13 by story
`#58`, and the conditional is gone»* — because `ADR-0002`'s second amendment names `mne` and `numpy`
as the trigger that returns macOS to the pull-request matrix, and `ADR-0006` brought both in. The
block is written in the order the decisions were taken, which only misleads a reader who stops at
the first paragraph. A pointer now says so where that paragraph sits.

So `scipy`'s arrival on 2026-12-27 in story `#117` **required no change at all**: the trigger it
would have fired had already fired a fortnight earlier.

## What was actually wrong

The conditional's removal returned macOS to **both** `pull_request` and `push`. Only the first was
asked for. `ADR-0002`'s third amendment had moved the job off `main` for a measured reason, and that
reason came back with it:

```text
$ for id in $(gh run list --workflow ci.yml --limit 14 --json databaseId --jq '.[].databaseId'); do
    gh run view $id --json jobs,headBranch --jq '"\(.headBranch) | " +
      ([.jobs[]|select(.name|test("macos"))|.conclusion]|join(","))'; done
main                      | cancelled      <- 9ae8ae8, red with every other job green
docs/rf-15-count          | success
main                      | success
docs/rf-15-count          | success
story/117-spectrum        | success
main                      | success
docs/prd-003-epic         | cancelled
main                      | cancelled
docs/prd-003-ready        | cancelled   (x3)
main                      | success
claude/optimistic-bun-...  | cancelled
main                      | success
```

A runner in **7** of 14 and cancelled unassigned in **7**. This also corrects a figure I gave the
owner from a streak rather than a count: I said the job *«never»* gets a runner, and it gets one
about half the time. The two scheduled runs, 2026-12-14 and 2026-12-21, both **succeeded**, so the
weekly coverage is not fiction.

## The change

```yaml
os: >-
  ${{ fromJSON(github.event_name == 'push'
  && '["ubuntu-latest", "windows-latest"]'
  || '["ubuntu-latest", "windows-latest", "macos-latest"]') }}
```

Three platforms on every event but `push`. On `pull_request` nothing changes, because there a
cancelled macOS job costs nothing: **it is not a required check**, and `ADR-0001` and `ci.yml` both
say it must not become one.

## What is still the owner's

Whether `macos-latest` becomes a **required** check. `ADR-0006` point 4 is satisfied by the matrix as
it stands, and a gate is a different thing: with `strict: true` on branch protection, `ADR-0002`'s
own warning is that a 15-minute queued job serialises a queue of pull requests, and 7 cancellations
in 14 runs is what it would cost. Not decided here, and not decidable by an agent.

## Not verified

The `push` behaviour cannot be observed until this lands: this pull request's own runs are
`pull_request` events, where all three platforms still appear. What they do prove is that the
expression evaluates, since a malformed `fromJSON` fails the job outright.
