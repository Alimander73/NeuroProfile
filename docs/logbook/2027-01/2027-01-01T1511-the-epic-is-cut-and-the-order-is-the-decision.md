---
date: 2027-01-01
type: decision
refs: [PRD-005, RF-1, CA-3, CA-10, CA-11, "#195", "#196", "#198"]
---

# The epic is cut, and the only real decision in it was the order

**Epic `#198`, nine stories `#199`–`#207`**, on the owner's ask the same day `PRD-005` went `ready`.
Every one of the **21 requirements is cited exactly once across the epic**, and each of the ten
agent-testable criteria sits in a story; `CA-10` is already ticked and `CA-11` is the owner's at the
end.

## The order is not a preference

**`#199` carries `RF-1` and must be the first implementation commit.** `CA-3` reads the repository's
own history and fails unless the commit adding the frozen floor's constant is an **ancestor** of the
commit adding the module that fits a model. So the natural instinct — build the pipeline, then add
the floor — **cannot be satisfied late and cannot be repaired afterwards**. It is the one requirement
in this PRD that a story order can destroy.

Everything else in the slice follows the usual dependency shape: read and refuse, then folds, then the
model, then the metric, then the floors, then the record, then what travels with the result, and the
selection rule last.

## `RF-1` does not land in one place, and the epic says so

Cited once in `#199`, **satisfied in two**. Parts 1 and 2 — the constant, and the history check — are
`#199`. Part 3 — **the floor's row is the first row in `ops/experiments/`** — cannot be discharged
there, because the record does not exist yet; it is `#205`, which creates it.

**They are different properties and the epic names both.** `#199` guarantees the **commit** order.
`#205` guarantees the **run** order — the constant can be committed first and a model still be the
first thing ever recorded, and then the record would say nothing about which existed first. *A
requirement cited once in a slice is not always a requirement satisfied once*, and writing that down
is cheaper than a story discovering it.

## What each story was told to expect rather than find out

**`#196` is named in three stories as a collision to expect and not to fix**: `features.py` and
`provenance.py` carry caveat sentences naming the superseded **0.269**, and `#200`, `#204` and `#206`
all touch what those sentences produce. `#204` carries the sharpest warning, because `CA-5` fails on
*0.269 appearing as floor 3* and a loosely written test would catch caveats that are **not** floor 3
and are not wrong about what they say.

**`#202` was told which two of its values will look like mistakes**: `C=1.0` is `scikit-learn`'s
default written out as our own choice, *picked with no evidence behind it because `C-1` forbids
picking it with evidence* — so **do not tune it and do not "just check" another value**, since that
check is a score read. And `multi_class` is deliberately not passed, the library removing it, which
is why `CA-2` asserts the behaviour over the fitted object.

**`#203` was told to expect wide scores**, with the arithmetic rather than the adjective: about ten
test epochs per class per participant, so each of seven per-class recalls rests on roughly a decade
of epochs. **A property of the design, not a defect of the story**, and the reporting shape `Q-005`
chose exists so it stays visible.

## What is not done

**No story is started.** No branch, no code, and `src/` still computes no metric. The epic is a plan
on GitHub and `PRD-005` now names it in its frontmatter (`epic: 198`), which is what makes the plan
findable from the document instead of only from the issue tracker.

Pull request `#195` is **not merged** and the merge is the owner's.
