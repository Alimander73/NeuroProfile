---
date: 2026-12-31
type: decision
refs: [PRD-004, "#189", "#185", "#190", RF-4, RF-6, RF-10, RF-13, Q-017]
---

# A key written once for the dataset said of every row something true of some

`#185` made `RF-10`'s floor reachable on 2026-12-31. The same afternoon, where the two kinds of row
meet, the command refused:

```text
ReportingError: ... does not state base, which is written once beside the table - a value written
once has to be true of every row, and this row has no such key
```

Ten of `SAME_ON_EVERY_ROW`'s twenty keys are the **operator's**, and a floor row states none of them
because on the floor there is no operator. The refusal was correct. It was also, with one failing
footing out of eighteen, **nothing written for the other seventeen** — `Q-017` discarded excluding
one participant, and that excludes all of them. `#189` put the question.

## What the issue first argued was wrong, and was corrected before the decision

`#189` was opened saying `RF-4`'s own sentence already meant the set should be measured. It does
not. `RF-4` as amended 2026-12-28 says:

> a key is written once only if **every row states it and states the same value** — the command
> refuses rather than writing a single value the rows disagree about

So the refusal **is** the requirement, option A was not inertia, and option B is a change of
requirement needing a dated amendment. What decided it instead was read off the code:

```python
columns = tuple(dict.fromkeys(name for row in head for name in row))
```

The table's own columns were **already** measured from the rows, and `RF-4` says so — *"the table's
columns are that mapping's keys, in its order"*. `SAME_ON_EVERY_ROW` was the only declared shape
across the two files.

## B as worded could not be built, and `Beside`'s docstring said why

> Holding 149,640 rows to discover it afterwards would be holding the table in memory to avoid
> writing it twice

The rows stream. A row is stripped before it is written and the next participant is not yet open, so
*the keys identical on every row* is not knowable until the last row has been read. Implementing the
literal reading would have been this repository's seventh property stated without the mechanism that
keeps it true, written knowingly. Two passes over the dataset was the alternative and was rejected
for doubling an eleven-minute run.

**The owner's decision, 2026-12-31: one record per epoch.** `RF-4`'s amendment of 2026-12-28 already
named two kinds of key that belong to the table rather than the row — *the caveats, one object per
epoch*, and *the keys identical on every row*. The operator's are the first kind. They only looked
like constants of the dataset while every table was of one kind.

Cost: **12,470** records against 10, and against the **1,496,400** values keeping them on the rows
would have cost. The machinery already existed: `_gather` has always emitted `EPOCH_SCOPE` records,
which is how the caveats travel.

## The split is checkable, and that is what found the second defect

The positive control reads the **floor row's own declaration** and names any key in the dataset-scope
set it cannot state. Written as a presence check, it passed — and the mixed file still refused:

```text
ReportingError: ... states unit as 'V**2' where an earlier row stated 'log10(power / footing)'
```

`unit` is the unit of **the figure the row reports**. A normalised row means `RF-17`'s; a floor row
had inherited `BandPower`'s `V**2`. **One key, two meanings** — which is exactly the collision
`#185`'s option B was rejected for, arriving under a different name. It went the way the figure went:
absent. What the band powers are in is `pair_unit`, true on either kind of row.

So nine keys are written once for the dataset and eleven once for the epoch, and the control now
compares **values and not presence**, with its own history in the comment: *presence is not enough,
and that is this test's own history*.

## Seen to fail

```text
ImportError: cannot import name 'OF_THE_EPOCH_S_TABLE' from 'neuroprofile.domain.reporting'
ReportingError: ... states unit as 'V**2' where an earlier row stated 'log10(power / footing)'
```

`1,283 passed`. One test in this change **reverses** what `#188` asserted yesterday — that a mixed
file refuses — and says so in its own docstring, because the refusal was right under the requirement
as it then stood.

## What is still not fixed

`#190`. The column union is read from the **first participant**, and a floor row's 28 columns are a
strict subset of a normalised row's 36 — measured, same order in the common part. A mixed file is now
writable at this layer and still wrong at the command's, so `#190` is the only thing left between
here and one written end to end. Unreachable with the real copy either way: `0 of 18`.
