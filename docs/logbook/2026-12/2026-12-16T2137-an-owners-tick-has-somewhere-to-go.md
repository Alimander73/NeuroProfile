---
date: 2026-12-16
type: decision
refs: [issue-99, issue-90, issue-87, issue-95]
---

# Four boxes only the owner could tick, and nowhere to tick them

`definition-of-done.md` has ended with *"Only the owner can tick these"* and four boxes since it was
written. **Nothing in the process said where the tick goes.** Not a comment, not the logbook, not a
label. There was no mechanism at all, and `workflow.md` did not mention one either.

It surfaced the plain way: `#90` was merged with one of them outstanding, and when the owner asked
how to tick it, the honest answer was that there was no answer.

This is the same failure the repository has now found four times in four days, and it is worth
listing them together because the pattern is the finding:

| Declared | Missing |
| --- | --- |
| `max_turns_per_run: 25` | no flag in the CLI to enforce it (`#87`) |
| `network: false` | `gh` outside the guard's pattern (`#89`) |
| `max_usd_per_run: 0.5` | a ceiling below one turn, so below the floor of the task (`#95`) |
| four boxes only the owner can tick | nowhere to tick them (`#99`) |

**A property stated without its precondition.** The fourth one is the document that defines done
doing it to itself.

## The decision

**The tick is a comment by the owner on the pull request, before it is merged.** It names the box
and says what was exercised or approved - for the first box, the command and what it printed, so a
later reader sees the evidence and not the claim. A pull request already merged with one
outstanding gets the comment afterwards, saying so.

Not a chat message and not a spoken yes: **a chat is not the repository.** Every other part of this
contract is auditable by someone who was not there, and a tick that lives in a conversation is the
one piece that would not be.

## The alternative that was discarded

**The logbook.** It is where this repository puts everything else worth remembering, so it was the
obvious candidate.

Rejected because the two kinds of writing are different. The logbook is for the *reason* behind a
decision, read later by someone asking why; a tick is an *audit trail*, read by someone looking at
one change and asking whether it was signed off. The pull request is where the agent already
reports, where a reviewer already looks, and it travels with the merge record. Putting the tick in
the logbook would mean a reader of the change has to go somewhere else to learn whether it was
approved - which is how approvals quietly stop being checked.

## What was deliberately not added

**A gate.** Nothing refuses a merge with a box outstanding, and no test asserts that one is ticked.

The first line of the document already says a story is finished when **all** of these hold, so an
outstanding owner box means the story is not finished even where the pull request is merged. That
sentence did not change; it simply now has somewhere to point. Building an enforcement on top would
be a structural decision and was not what was asked.

`workflow.md` is deliberately untouched. Saying this in two places is the duplication deleted from
`CLAUDE.md` yesterday to get under the ceiling, and it would start drifting on the first edit.

## The test

```
E   AssertionError: the owner-only section of definition-of-done.md does not say where the tick is recorded: 'pull request' is absent
FAILED tests/test_docs_contract.py::test_the_owner_s_boxes_say_where_the_tick_is_recorded
1 failed, 32 passed
```

With a positive control beside it, in that module's own idiom: a section that names a place but has
lost its boxes names a place for nothing, so `test_the_owner_s_boxes_are_still_there` asserts the
four are still there. Deleting them must not become the cheap way to go green.

## Still outstanding on `#90`

One box: *the acceptance criteria were exercised against the running software*. The command is in
the owner's hands and the guard does refuse when it is run:

```
qa-validation-engineer was refused by ADR-0004: this agent's budget does not grant it the network
exit=2
```

That is the hook itself, not the suite. The remaining three boxes do not apply to `#90`: the second
is already recorded in issue `#89`'s body - *"Three shapes were put to him on 2026-12-14 and he
chose A"* - and `#90` involves no release and no dataset.
