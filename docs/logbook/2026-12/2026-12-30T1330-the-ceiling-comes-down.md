---
date: 2026-12-30
type: decision
refs: [CLAUDE.md]
---

# The ceiling comes down to 5,000, and the second one had already died

## What the owner decided

**`CEILING_BYTES` from 8,000 to 5,000**, three hours after the state moved out of the canon. The
reason the number could come down is that the file it bounds is a different file now: **4,637 bytes
of rules and a pointer**, where this morning it was 7,937 bytes of rules and narrative.

**Why lowering it is not cosmetic.** At 8,000 against a 4,637-byte file, the ceiling had stopped
being a ceiling and become **permission**: it would have let the narrative back in for 3,363 bytes
before anything failed, and the separation made this morning would have been undone by the
accumulation of reasonable-looking additions. The number is now about what it was always for.

| | Bytes | Headroom |
| --- | --- | --- |
| `CLAUDE.md` against the new ceiling | **4,637 / 5,000** | **363** |
| Its state-pointer section | **1,320 / 1,500** | **180** |

## The defect this change found in its own predecessor

**`STATE_SECTION_CEILING_BYTES = 2_000`, added this morning, was already dead the moment the global
ceiling came down — and would have stayed dead silently.**

The rules outside that section measure **3,317 bytes**. With a global ceiling of 5,000, the section
can never exceed **1,683**, so a section ceiling of 2,000 can never be reached: the global test fails
first, and its message — *"move the narrative to `docs/current-state.md`"* — is the generic one. The
specific message, the one that says *this section is a pointer and the state belongs elsewhere*,
would never be the message anybody read.

**A test that cannot fail is worse than no test, because it reads like a guarantee.** The section
ceiling is now **1,500**, which leaves it 180 bytes and makes it the test that fires first when that
section grows, which is the right order: the specific diagnosis before the general one.

## And a third test, so this cannot happen again quietly

The two numbers are set by hand and depend on a third quantity nobody declared: how big the rules
are. `test_the_two_ceilings_still_agree` measures the rules and asserts
`rules + STATE_SECTION_CEILING_BYTES <= CEILING_BYTES`, so the pair cannot drift apart again without
something failing. Its message says what it means: *either the rules grew past what these two numbers
assumed, or one was changed without the other. Both are decisions; neither is a typo to fix.*

**This is the mechanism that was missing all month.** Three ceilings have now been argued about, and
each time the argument was really about the same thing: a number bounding a file says nothing about
what kind of text is inside it, and nothing at all about whether the other numbers beside it still
make sense.

## What this costs, stated

**363 bytes is not much**, and that is the point rather than a complaint — the canon is rules, and the
rules barely moved in 23 days. But it is worth writing down what the next session will meet: the next
*rule* to be added has 363 bytes, and if it needs more, **raising the ceiling is a decision that has
to happen in that test file, where it is visible**, exactly as its comment has said since 2026-12-07.
What must not happen is the state creeping back to use that room, which is what the other two tests
are for.

## What did not change

Not one byte of `CLAUDE.md`, `docs/current-state.md` or any other document. Only
`tests/test_canon_size.py`: two constants and one new test. No code, no requirement, no criterion.
