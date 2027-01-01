---
date: 2027-01-01
type: note
refs: [PRD-005, "#195", "#199", "#208", "#209"]
---

# The third correction of the state file in one afternoon

`current-state.md` opened its `PRD-005` paragraph with *pull request `#195`, **not merged***.
`#195` merged at 14:30:49Z - **T1530** local, the clock the logbook names files by - as `6a5d3f1`. Corrected here.

## This one is not like the other two

The first two were the file **falling behind** work that happened after it was written: *No story
has been started* at T1511, overtaken at T1518; *open as pull request `#208` … and not merged* at
T1524, overtaken at T1539. Both were a few minutes of staleness and neither was avoidable by
reading harder at the time.

**This one was avoidable.** `#209` was written specifically to correct that paragraph, and it
corrected *a* sentence in it - the one naming `#208` - without re-reading the paragraph it sat in,
where a second sentence said the same thing about `#195`. That is the defect the end-to-end read of
`PRD-005` found seven times this morning, in the same words: **an amendment checked against the
sentence it touches and not against the text around it.**

So today it has appeared in two documents and nine times, and on the one occasion a reader went
looking for it deliberately they found seven. It is this repository's most frequent defect by a
wide margin, and it has never once been caught by a test.

## What would and would not catch it

**Nothing mechanical**, again. *Not merged* is well-formed markdown and resolves to a real pull
request; only knowing the merge state makes it false. A link checker, a frontmatter checker and the
`RF-n` ambiguity check all pass over it.

What did catch it was a **grep for every identifier the afternoon touched** - `#195`, `#199`,
`#208`, `#209` - run after the merges rather than after the edit. That is cheap and repeatable and
is not a test: the check is *when a pull request changes the state of an identifier, read every
occurrence of that identifier*, not *read the file again*. `docs/README.md` was swept the same way
in the same minute and was clean.

## What is not claimed

That the habit is now fixed. It is written down here because the pattern is established beyond
argument today, not because one grep settles it.
