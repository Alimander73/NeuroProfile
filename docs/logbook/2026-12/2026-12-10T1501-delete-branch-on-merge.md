---
date: 2026-12-10
type: decision
refs: [ADR-0001]
---

# Branches are deleted on merge, and a leftover is not a decision

## What changed

One repository setting, by the owner's instruction:

```
$ gh api -X PATCH /repos/Alimander73/NeuroProfile -f delete_branch_on_merge=true
delete_branch_on_merge: false → true
```

Nothing else moved. The three merge-method switches were read before and after and are unchanged:
`allow_merge_commit: true`, `allow_squash_merge: true`, `allow_rebase_merge: true`.

And the backlog it had already produced was cleared the same day: **34 merged branches deleted from
the remote and 33 locally**, leaving `main` alone in both. Every one was checked to be an ancestor
of `main` first, and the list was cross-checked against GitHub's own branch list before anything was
pushed. Nothing was lost: the 34 merge commits are in `main`'s history with two parents each, which
is exactly what `ADR-0001` keeps the merge commit for.

## Why, and what it is not

Four days of work had left **35 branches** on the remote and 34 locally, one per pull request, all
merged, none of them meaning anything. That is not tidiness: a list of 35 names in which every name
is dead is a list nobody reads, and the one branch that *does* mean something — an abandoned attempt,
a review still open — is invisible in it.

Measured on the reference repository rather than assumed: **CARS keeps 4 of the 60 head branches of
its most recent merged pull requests.** Its 341 surviving branches are agent runs that never merged,
not merge leftovers — which is the state this project now has too, except that here the number is
zero because there are no agents yet.

The setting itself could not be read on CARS: `gh api /repos/rerades/cars` returns
`delete_branch_on_merge: null`, because GitHub fills that field only for a caller with
administrative access. **So this is measured from the effect, not from the switch** — a distinction
worth keeping in a project whose first rule is that a number arrives with the command that produced
it.

## What this does not fix, and it is the same gap as `ADR-0001`'s

**`allow_squash_merge` is still `true`.** `ADR-0001` chose the merge commit — *"the merge method is
the merge commit, which is what preserves the decision commit before the implementation commit"* —
and GitHub still offers the squash button to anyone merging. The convention has held for 35 pull
requests out of discipline, and every one of them was merged with `gh pr merge --merge` by hand.

**That is discipline, not mechanism**, and this repository already knows the difference: the secrets
rule got its mechanism on 2026-12-08 when push protection was turned on, and the entry of that day
says so in those words. Turning the squash and rebase buttons off would do for `ADR-0001` what push
protection did for `.secrets/`.

**It is the owner's call**, and it was raised rather than taken, because disabling a merge method is
a change to how everyone merges and not a cleanup.

## A near-miss worth recording

The first delete list had 35 entries where 34 were expected, and the extra one was a branch named
`origin`. The cause:

```
refs/remotes/origin/HEAD   →   %(refname:short)   =   origin
```

**`origin/HEAD` does not abbreviate to `origin/HEAD`. It abbreviates to `origin`.** So a filter
written as `grep -v 'HEAD'` had nothing to match, and the entry then *passed* the merged-into-`main`
check as well — because `origin/HEAD` points at `origin/main`, which is an ancestor of `main` by
definition. Two checks in a row said yes to something that was not a branch.

Rebuilt by full ref name, excluding `HEAD` and `main` as refs rather than as substrings, and
cross-checked against GitHub before the push. `main` is also `protected: true`, so it could not have
been caught either way.

The worst case was mild — no remote branch named `origin` exists, so that refspec would simply have
failed. **The defect was not the outcome, it was that a check which looked right was not**, and that
is the third instance in one day: two tests that asserted the dataset was absent and failed the
moment it arrived, three sentences that two parallel pull requests left false in a shared summary,
and now a filter written against what the tool was assumed to print instead of what it prints.

All three share a shape: **an assertion whose truth depended on a condition nobody re-checked.**
