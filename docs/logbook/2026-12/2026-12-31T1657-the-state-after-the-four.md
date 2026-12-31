---
date: 2026-12-31
type: note
refs: ["#182", "#185", "#187", "#188", "#189", "#190"]
---

# The state said four sites were undecided, an hour after they were decided

`#187` left a test that reads `ops/runs/` rather than a sentence that remembers it, because a claim
about the guard stood in `docs/current-state.md` for eight days after the ledger disproved it.

Today's fourth merge made a second sentence in the same file false, in the same way and within the
hour:

> **Four sites stay undecided** and `#182` stays open for them, with `tests/test_refusal.py`
> asserting that both families are **neither base**

`#182` closed on option C. `test_refusal.py` asserts *neither base* for **one** family now, not two,
and its `UNDECIDED` tuple holds `FeatureError` alone.

Corrected, with what replaced it: how the two families differ, why the class was not reparented, and
that `FeatureError`'s sites are now pinned to their guards by name. **Behaviour is unchanged either
way** — the sentence that matters most to a reader who is deciding whether this affects them.

No test is added here. `#186` already asks the question this kind of sentence fails at, for the one
claim that has a ledger to read; there is no equivalent file to read for *which issues are open*,
and a test that called GitHub would be the acquisition command's privilege (`ADR-0003`) handed to
the suite. What this entry records instead is that **the state file went stale twice in one week**,
both times by a merge that was right, and that the fix each time was a human reading it.
