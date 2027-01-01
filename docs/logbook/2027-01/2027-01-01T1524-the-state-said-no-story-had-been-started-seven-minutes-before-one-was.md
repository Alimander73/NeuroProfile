---
date: 2027-01-01
type: note
refs: [PRD-005, ADR-0001, CA-3, "#195", "#199", "#208"]
---

# The state said no story had been started, seven minutes before one was

`docs/current-state.md` was written at **T1511** with the sentence *No story has been started*, and
story `#199` was committed at **T1518**. The sentence was true for seven minutes.

It is corrected here, and on this branch rather than on the story's, so that **whichever of the two
pull requests merges first, `main` never carries it**. `#195` merging alone would otherwise put a
false sentence on `main` while `#208` sat open.

## This is not a branch problem, and the branch layout is fine

The owner asked whether starting `#199` before merging `#195` created a problem. Checked rather than
assumed:

- **`ADR-0001` line 19 makes the merge method the merge commit**, *which is what preserves the
  decision commit before the implementation commit*. So when `#195` merges, `#208` retargets to
  `main` with no duplicated commits and no conflict. Under a squash or rebase policy a stack like
  this would be a mess; under this one it is ordinary.
- **The stack enforces the order rather than risking it.** `#208`'s base is `#195`'s branch, so
  `#208` **cannot reach `main` first**. What `workflow.md` asks for is mechanical here instead of
  remembered.
- **`CA-3`'s ancestry holds**: `62508f1`, the commit that wrote `D1` into the PRD, is an ancestor of
  the implementation commit, and the only pair `CA-3` compares - the floor module against a module
  that fits a model - has no second member yet.

**The stale sentence would have happened under any branch layout.** It is a documentation-ordering
defect, not a git one: a state file written before the last thing that happened that day.

## The one real consequence, which is cosmetic

The worktree is named `prd-005-first-baseline-7f9ad4` and now sits on
`claude/prd-005-story-199-frozen-floor`, so the branch behind `#195` is checked out nowhere else.
Nothing breaks; a further commit to `#195` just has to switch back first, as this one did.

## What this entry does not claim

Whether to merge `#195` now or to leave the stack is the owner's, and nothing here depends on the
answer. Both work.
