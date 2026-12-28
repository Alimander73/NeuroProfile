---
date: 2026-12-28
type: milestone
refs: ["#140", "#138", PRD-004, PRD-003, RF-4, RF-5, RF-9, CA-2, CA-3, RF-11, ADR-0003]
---

# Story `#140`: a figure reaches a file, and **the first table this repository has ever written**

```text
$ uv run neuroprofile features data/manifests/DS-003-arithmetic-8-level.yaml <path to data/raw/DS-003>
wrote 149,640 rows to data/processed/DS-003-features.csv
```

Until today every figure this project computes lived in a Python object that existed only while a
program was running. `PRD-003` closed this morning with 149,640 of them and no way to look at one
without writing a program. **That is over.**

## Verified over the written file, which is what `CA-3` asks for

Not over the objects that produced it — the file, read back:

| Checked on `data/processed/DS-003-features.csv` | |
| --- | --- |
| rows | **149,640** — the number the owner verified on 2026-12-27, reproduced by a command |
| columns | **59** |
| rows missing one of `RF-11`'s 13 fields | **0** |
| all 13 provenance fields present as columns | **yes** |
| participants | **18** |
| scopes | `channel` and `region` |
| rows carrying an absolute path | **0** |
| bytes | 696,048,973 |

## The owner's decision on where the chaining lives

Six steps sit between a recording on disk and `feature_table_of` — read, filter, epoch, foot,
screen, report — and until today they existed only inside walks quoted in logbook entries.

They could not go in `signal/`, which may not touch disk, nor in `data/`, which may not depend on
`signal/` without inverting the direction the architecture draws. `docs/architecture/overview.md`
had already named this: *there is still no CLI: nothing in this repository chains the layers end to
end, **which is a structural question and the owner's***.

**He chose `domain/`** on 2026-12-28, over putting the chain in the entry point. So
`domain/reporting.py` is the first module of a layer the diagram has carried since the start, and
the rule it satisfies was written for the other consumer: *`api/` never imports `signal/` directly —
it goes through a service in `domain/`.*

The split that follows: `data/dataset.py` turns two command-line strings into an open dataset,
`domain/reporting.py` chains and returns objects, `data/tables.py` writes. **Nothing above `data/`
builds a path**, and `cli.py` still knows three things about each command and no more.

## Two findings the real copy produced and no fixture would have

### A region row states no channel

The first run refused at **row 95** — the first per-region row after 19 channels by 5 bands:

```text
neuroprofile features: nothing was written. row 95 cannot state channel,
channel_as_the_referent_names_it; row 95 carries aggregation, channels_averaged, region,
which is not a column
```

The two shapes of row **do not declare the same keys**, which `RF-4` had quietly assumed. The fix is
the honest reading of `RF-5`: it is about **provenance fields**, not about every column. A row now
leaves another shape's columns empty, and `required=RF_11_FIELDS` is what it must be able to state.

The columns are the union over the first participant's 120 rows, which contains both shapes — so
they are **derived** rather than listed twice.

### `trials_source` carries the username of whoever ran it

```text
/Users/<name>/Developer/Claude/NeuroProfile/data/raw/DS-003/sub-001/eeg/..._events.tsv
```

A table is written to be read elsewhere, and a username is not a property of a band power.
`PRD-003` spells that field absolute and `PRD-003` is `done`, so this was **put to the owner rather
than fixed in passing**. His decision: leave the column out. None of `RF_11_FIELDS` is lost, so
`RF-5` still holds, and rewriting the value would be the reinterpretation `RF-4` forbids.

`MACHINE_PATHS` is the explicit half. **The half that protects is a test over the output**: no cell
may contain an absolute path, whatever its key is called — so a second field that grows one is
caught without that list being edited. Verified on the real copy: **0 of 149,640**.

## Reported and not resolved: the table is 664 MB

**24 of the 59 columns are identical on every row** — `attenuation_source` at 536 characters,
`filter_source` at 535, `cancellation` at 489 — 2,565 characters per row repeated 149,640 times.
Writing them once would make the table **311 MB instead of 681**.

It is the same shape as the caveats: *things that belong to the table* mixed with *things that
belong to the row*, because `declared()` was built to describe one figure completely and not to feed
a CSV. **The owner decided to settle it in story `#141`**, which already creates a file beside the
table — one place, one amendment to `RF-4`, and this story delivers what its PRD asks rather than
changing it on the way.

## `RF-5`: *writes nothing* means nothing, including half a file

Rows stream, so a failure can happen after 149,639 good ones. They go to a `.partial` beside the
destination, renamed over it only when the last row is written.

The mutation that proves why is worth recording. **Writing straight to the destination still passes
the test that nothing is left behind** — the error path unlinks it — and fails a different one: it
*destroys the table that was already there*. Two tests, two distinct claims:

| Mutation | What failed |
| --- | --- |
| The temporary file becomes the destination | `test_an_earlier_table_survives_a_failed_run` — **and not** the one about leaving nothing behind |
| `required` is ignored | four tests, including both `RF-5` refusals |
| The line terminator goes back to `csv`'s default | `test_the_line_ending_does_not_depend_on_the_platform` — `\r\n` would make two platforms disagree byte for byte |
| `MACHINE_PATHS` is emptied | both path tests, including the one that does not read it |
| `rows_of` ignores what it was told to leave out | three tests |

## What this story does not do

No caveats file — story `#141`, and until it lands this command writes something `RF-6` would refuse
to deliver, which is said in `#140`'s own text rather than papered over. No digests and no
determinism guarantee: `#142`. **No checksum is verified before reading**: `ADR-0003` point 4
requires it and `#143` is where it lands, so today this reads whatever the root holds.

Nothing here is a result. `CA-7` and `CA-8` are the owner's.
