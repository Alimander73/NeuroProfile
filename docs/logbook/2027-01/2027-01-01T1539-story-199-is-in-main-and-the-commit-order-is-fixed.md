---
date: 2027-01-01
type: milestone
refs: [PRD-005, RF-1, CA-3, ADR-0001, "#195", "#198", "#199", "#205", "#208"]
---

# Story `#199` is in `main`, and the commit order is now a fact

`#195` merged as `6a5d3f1` and `#208` as `567559c`, both on the owner's explicit go-ahead and both
as **merge commits** (`ADR-0001`). `PRD-005` is in `main` at `status: ready` with its epic, and so
is the first implementation commit it exists to order.

**`CA-3`'s precondition is now true of `main` and not only of a branch**: the commit that added
`src/neuroprofile/models/floor.py` is `dc7697d`, it is an ancestor of `main`, and `main` carries no
module that fits a model. From here, any such module arrives as a descendant or `CA-3` fails.

## What the stack cost, which was nothing

The owner started `#199` before merging `#195`, against the suggestion to merge first, and then
asked whether that had created a problem. It had not, and the reason is a decision taken weeks ago
for another purpose: **`ADR-0001` makes the merge method the merge commit**. `#208` retargeted to
`main` by itself, with no duplicated commits and no conflict, and showed the same four files
throughout. Under a squash or rebase policy the same stack would have needed untangling.

It also **enforced** the order rather than risking it: `#208`'s base was `#195`'s branch, so it
could not reach `main` first.

## What the merge turned up that nobody was looking for

Checking `#195` before merging showed the run on `6031258` marked **failed**, which had been
reported here as green without being read. It was the macOS job **cancelled**, not a test failure,
and the same pattern appears on `07dea2c4` and `72825884` - all three are commits that a later push
overtook within minutes. No test has failed.

**And `main`'s branch protection requires three checks and not four**: `checks`,
`tests (ubuntu-latest)` and `tests (windows-latest)`. **macOS is not required**, while `CLAUDE.md`
requires the project to work on Windows *and* macOS. So a macOS-only failure could reach `main`
without anything stopping it. It has not happened - macOS passes on almost every run and passed on
`#208` - and the gap is repository configuration, which is the owner's. **Reported, not changed.**

## Why this entry exists at all

`current-state.md` said *open as pull request `#208` ... and not merged*, which stopped being true
at 14:39Z. That is the **second** time in ninety minutes that the state file was overtaken by the
work it describes, the first being `No story has been started` at T1511. Both were corrected within
the hour, and both were found by reading the file rather than by a test.

Nothing mechanical catches this: a sentence about what is merged is well-formed markdown whether or
not it is true. What it argues for is the habit `PRD-004` already had - **the story's own pull
request carries the state change** - rather than a separate one afterwards, which is what this is.
`#208` did not, because its branch was cut before the sentence existed.
