---
date: 2027-01-02
type: decision
refs: ["#198", RF-10, RF-12, CA-8]
---

# The unit in the record, and the heading that has to match

Reported on closing epic `#198` and decided by the owner the same hour. `RF-10`'s margin reached
the result JSON and the screen and **not `RF-12`'s row**, so a later reader holding only the record
could not rebuild the sentence `RF-10` requires.

Floor 2's figure **is** recoverable from the record: a run writes two rows, the floor's first, and
the floor row's median *is* floor 2. The **unit** is not, because the row carries `participants`
and not how many epochs were held out. One column closes it, and `one_epoch` is that column.

## What adding it exposed, which is the larger of the two

`append` wrote the header **only when the file did not exist**. So `COLUMNS` gaining a column would
have written twenty-one values under a twenty-column heading **and said nothing**. Measured rather
than argued, by removing the new guard and appending:

```
heading has 20 columns, the row has 21
and csv.DictReader reads the overflow as: ['1.000']
```

The runtime lands in a nameless bucket and every column after the new one is read as its
neighbour. **A record whose readings are shifted is worse than no record**, because it is a record
nobody can tell is wrong.

`append` now refuses a heading that is not `COLUMNS`, naming what is absent and what it does not
recognise. A refusal and not a rewrite: migrating a record is a deliberate act with a reason, and
the reason belongs in a commit message, not in a library reshaping a file somebody may be reading.

## The ten rows, left blank

The record had ten rows when this was found - five runs of 2027-01-02, two each, the floor's
first. They are migrated in this same change and **left blank in the new column**. The unit for
those runs was `1/70`; it is known and it is not written in, because a record states what it
observed and not what was worked out afterwards. A blank says *this run did not record it*, which
is true, and `0.014286` would say *this run recorded it*, which is not.

## One thing to notice about the shape of today

The column was a two-line change. The defect it uncovered had been latent since `#205` wrote the
record, reachable only by the record **gaining a column** - which had never happened. That is the
fourth time today a mechanism turned out to be armed at something that was not there, and the
second time the attempted fix was what exposed the real one.
