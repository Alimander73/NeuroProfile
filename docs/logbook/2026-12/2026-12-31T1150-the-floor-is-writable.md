---
date: 2026-12-31
type: decision
refs: [PRD-003, PRD-004, "#190", "#185", "#189", RF-4, RF-5, RF-10, RF-11, Q-017]
---

# An amendment one day old, honoured everywhere except the place that refuses

`#190` was opened about the column union. Measuring it first found something the issue did not
contain, and it is the eighth of the same kind:

```text
TableError: required but not a column: footing_power_v2
```

`write_table` refuses **before reading a row**, because the command passed `required=RF_11_FIELDS`
and `footing_power_v2` is one of the thirteen. So a floor table could not be written **in either
participant order**, and `#185` and `#189` had both landed believing otherwise.

`RF-11` was amended on 2026-12-31 by `#185`: the footing's value is required **where there is a
footing**. `ReportedFeature.missing()` honours it. `data/tables.py` never heard of it — and it
cannot, because it is the layer that does not know what a feature is, by design.

**The amendment was one day old.** It was written in this repository, by the same hand, after six
findings of exactly this shape.

## Each layer checks what it can know

`required` is now `REQUIRED_OF_EVERY_ROW`: `RF-11`'s thirteen without the one that needs a footing,
**derived** from `ONLY_WITH_A_FOOTING` and not spelled a second time. The footing-dependent half is
already enforced one layer up by `checked`, which both `feature_table_of` and `floor_table_of` return
through and which does know what a floor is.

Telling `data/tables.py` about floors was the other option and would have been a layering violation
dressed as a fix: that module is handed rows and column names and is deliberately ignorant of what a
feature is (`ADR`-level, stated in its own module docstring).

## And then the column union, which was the issue's own subject

```text
columns of a normalised row   36
columns of a floor row        28
only in the normalised one     8
only in the floor row          0
same relative order          yes
```

A strict subset. The writer refuses an unexpected column, so reading the union off the first
participant made the outcome depend on **which participant sorts first**: `sub-001` on the floor was
a refusal for all eighteen, `sub-018` on the floor was a file. The same dataset, the same figures,
two outcomes decided by a name — and the order is `Recordings.participants`' sort, which is
alphabetical and nothing about the science.

`columns_for` takes the union with `ONLY_WITH_A_FOOTING`. A column no row fills is written empty,
the way `region` has always been on a channel row.

## What was rejected, and it is the lesson of the day before

**A declared tuple of all 65 columns.** It would be a second source of truth for an order the code
already fixes — and `#189` had, that same morning, taken exactly such a list out of this layer. The
distinction worth keeping: **a declared constant is right when it describes the code and wrong when
it predicts the data.** `SAME_ON_EVERY_ROW` predicted which values would coincide, and `#185` made it
false. `ONLY_WITH_A_FOOTING` describes which columns one of two types yields, which is a fact about
the code, and the test measures it against both real declarations.

## Seen to fail

```text
ImportError: cannot import name 'columns_for' from 'neuroprofile.domain.reporting'
TableError: required but not a column: footing_power_v2
```

`1,288 passed`, five tests added, two of them positive controls: every floor row states everything
required of every row, and `ONLY_WITH_A_FOOTING` is the measured difference between the two shapes
in both directions — a floor row carrying a column a normalised row has not would mean the union is
not the normalised shape and the header could not be built from it.

`written_pair`, the helper whose docstring promises *the writer the command uses and not a copy of
it*, now makes the command's two calls. A helper passing all thirteen would have been testing a
command nobody runs.

## Stated, not hidden

Where the first epoch is on the floor, the eight columns land at the **end** of the header rather
than in the declaration's own place. Every run of one dataset agrees with every other; what differs
is the column order between a dataset whose first participant is on the floor and one whose first is
not. `RF-4` fixes a table's columns against its own declaration and asks nothing of two datasets. If
that is not good enough it is a follow-up and not a silent choice.

Still `0 of 18` on `DS-003`, so none of this has been exercised against a recording.
