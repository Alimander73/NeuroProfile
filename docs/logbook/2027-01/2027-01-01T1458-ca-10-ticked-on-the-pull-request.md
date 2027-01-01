---
date: 2027-01-01
type: milestone
refs: [PRD-005, CA-10, CA-11, Q-004, "#195", "#196"]
---

# `CA-10` is ticked, and the tick is his act and not his account

**The owner ticked `CA-10` himself**, with a comment on pull request `#195`
([`8282585816`](https://github.com/Alimander73/NeuroProfile/pull/195#issuecomment-8282585816)) — which
is where `definition-of-done.md` puts an owner's tick, *not a chat message and not a spoken yes*.

## Why an agent did not post it

`gh` in this worktree is authenticated as `Alimander73`, so an agent **could** have posted that
comment and it would have appeared under his name, indistinguishable from his own. That is precisely
the reason not to: `definition-of-done.md` asks for *a comment by the owner*, and what it is asking
for is **the act, not the account**. A tick placed by an agent holding the owner's credentials is the
exact record this document exists to make impossible — the four boxes were given a place to be ticked
on 2026-12-16 *because* four boxes with nowhere to be ticked were a property stated without its
precondition.

So the comment was **drafted** here, handed over as a file outside the repository, and posted by him
with `gh pr comment --body-file`. He read it before sending it; it is signed by him because he sent
it.

## What the comment records, and why each part is in it

- **It names the box it ticks** — *anything affecting scope, architecture, scientific methodology or
  validation was approved explicitly* — because `definition-of-done.md` asks the comment to name the
  box and say what was approved, not merely to say "approved".
- **The five answers, as options**: A1, B1, C1, D1, E3.
- **`Q-004`'s third-floor amendment, recorded separately**, because it is a change to the validation
  methodology and **not** one of `PRD-005`'s five questions. Folded into the same tick without being
  named, it would have been approved in passing inside an approval of something else.
- **Which two answers were not this document's recommendations, and why those recommendations fell**
  — `A`, whose reason the reading removed, and `E`, which `Q-005` had in fact assigned to this PRD.
  That is the half a later reader will want: evidence the recommendations were weighed and not
  obeyed.
- **What it does not tick**: `CA-11`, which needs a first result that does not exist, and the box for
  criteria exercised against running software, this being a document.
- **`#196` named as not a condition** of the tick, so nobody reads it as saying the code already
  carries the amended figure. It does not: `features.py` and `provenance.py` still name the
  superseded 0.269 on every reported row.

## Where this leaves `PRD-005`

`CA-10` ticked, `CA-11` unreachable until a result exists, all five decisions answered, and
**`status` still `draft`**: moving it to `ready` is `workflow.md` step 3, a separate act and also the
owner's. The pull request is **not merged**.

`PRD-005` is now a document whose five decisions were each answered before any module fits a model and
before anything in this repository has computed a score — which is the condition `Q-004` attaches to
floor 2, and the only one in this repository that cannot be satisfied late.
