---
date: 2026-12-16
type: note
refs: [ADR-0004, issue-90, issue-93, issue-95]
---

# The canon said the factory had a launcher. It has run.

Nothing in `CLAUDE.md` was false. It was **incomplete in the way that matters**: a person reading it
would have found a factory with a launcher and no evidence it had ever been used, which is exactly
the state the last three days ended.

What the paragraph now carries, and did not: two ledger rows, one `failed` and one `finished`; the
`0.408` and eleven turns that calibrate a ceiling; the three defects only running found; and the
sentence this repository would otherwise have had to rediscover - **those dollars are plan allowance
and not money**, because the login is a subscription with no overage, so `total_cost_usd` is an
equivalent figure and nothing reaches a bill.

It also carries two things that are **not** good news, placed where nobody has to look for them:
**the guard has still never refused a real agent action** (`permission_denials: []` on the only run
that completed), and the trust ladder is still at rung 0 because this run opened a comment and not a
pull request. A canon that only records what worked is a brochure.

## What was deleted to make room, since the ceiling is 8,000 bytes

`tests/test_canon_size.py` holds the ceiling and the rule is that stale prose is **deleted, not
shortened**. Three deletions, in order of how little they cost:

1. The **build inventory** of `#77`-`#81` - nine gates, nine prefixes, seven steps, "the only thing
   that sets `FACTORY_AGENT`, so until it existed the guard was a dormant script". Its job was to
   tell a newcomer what existed while nothing had run. `factory/README.md` holds the file list and
   `ADR-0004` holds the design; what the canon owes now is what happened, not what was built.
2. *"its six stories `#58`-`#63` all done"* - **a duplicate**. The paragraph two above already
   enumerates `#58`-`#62` by name and a later sentence covers `#63`. Saying it a third time is not
   emphasis.
3. *"Its epic `#26` is closed"* - `PRD-001` is recorded as `done` two paragraphs above, and an epic
   closing is the mechanical consequence of that, not a second fact.

## The number that should worry the next person

**7,998 bytes of 8,000.** Two to spare.

The ceiling has done its work for three days by forcing a deletion for every addition, and it is now
one sentence from forcing a hard one. The next person to add a fact here does not get to shorten
anything: they have to find a claim that has stopped earning its place. That is the intended
mechanism and it is about to be expensive, which is worth knowing before it happens rather than
while it does.
