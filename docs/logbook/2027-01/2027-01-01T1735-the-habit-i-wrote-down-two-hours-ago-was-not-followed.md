---
date: 2027-01-01
type: note
refs: [PRD-005, "#200", "#208", "#210", "#211"]
---

# The habit written down two hours ago was not followed

`current-state.md` said *The other eight have not been started* after `#200` merged. Corrected
here, together with `docs/README.md`'s row.

`#210`, written at T1714, ended with this: *what it argues for is the habit `PRD-004` already had -
**the story's own pull request carries the state change** - rather than a separate one afterwards.*
`#211` is a story pull request written after that and it **did not carry the state change**, so
this is a separate one afterwards. Fourth correction of the same file today, and the second that
was avoidable.

## What is different this time, and what is not

**Not different**: the defect, which is the same one.

**Different**: it was found in under a minute, before anything else was done, because the sweep ran
as a step rather than as an afterthought - grep every identifier the work touched (`#200`, `#211`),
read every occurrence, and also the sentences that count them. *The other eight* is the interesting
catch: it names no identifier at all and is false for the same reason, so an identifier grep alone
would have missed it. What caught it was grepping the **counting phrases** beside the identifiers.

## What would actually fix it

Not a test, and not a better intention. The state change belongs **in the story's own commit**,
which is where `PRD-004` put it and where this repository's own evidence says it belongs. That is a
change to how a story is done, so it belongs in `workflow.md` or in `definition-of-done.md` rather
than in a note - and that is the owner's, not this session's.

**Written down, not proposed as done.** Two notes now say the same thing, which is itself the
argument: a habit recorded twice and followed zero times is not a habit.
