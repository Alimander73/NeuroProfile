---
date: 2027-01-01
type: decision
refs: [PRD-005, PRD-003, "#197", "#195"]
---

# The `RF-n` collision is answered with a rule and not with ids, and the rule goes where new PRDs read it

**The owner answered `#197`: the reader-facing rule is enough, and the requirement ids are not
renumbered.** `_template.md` §4 now opens with it, so every PRD written from here carries it from the
first line of its requirements:

> **A bare `RF-n` is this document's own, and another PRD's is written `PRD-003`'s `RF-n`.**

It names the instance rather than stating the rule abstractly — `PRD-005` cited four of `PRD-003`'s
bare and each resolved to a different requirement of `PRD-005` itself, for a day — and extends to
`RNF-n` and `CA-n`, which collide the same way and have simply not been cited across PRDs yet.

## What was decided against, and it was the one that would have worked

**Qualified or global ids** — `PRD-003/RF-16`, or numbering that never repeats — is the only option
that makes a bare reference impossible rather than merely discouraged. It was not taken, and the
reason it was offered at all is that this repository's usual answer to *a property stated without a
mechanism* is to build the mechanism. Here the mechanism costs a rename across five PRDs and every
reference in the documentation, against **one known defect in five PRDs**, caught by reading.

**So this is a rule without a mechanism, on purpose, and that is worth saying plainly** rather than
letting it read as an oversight. The two checks that could have backed it were both measured and both
fail: requiring every ambiguous reference to be qualified flags **208 existing correct references**,
and the clean narrow variant — *a bare `RF-n` this document does not define* — **passes on all four
of the references that were actually wrong**, because all four numbers exist locally. The measurement
is in `#197`.

## What it leaves

`#197` closes with the template change. Nothing is owed in `PRD-001`–`PRD-005`: `PRD-005`'s four
references are corrected and its §1 carries the rule, and the other four have not been found citing
across PRDs wrongly — though **they have not been read end to end for it either**, and that is stated
rather than implied. A bare reference in them is resolved by the same rule.
