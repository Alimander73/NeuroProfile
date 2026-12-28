---
date: 2026-12-28
type: decision
refs: [PRD-004, PRD-003, ADR-0003, ADR-0006, Q-004, Q-005, RF-11, RF-13]
---

# `PRD-004` drafted: the command that writes the table down

`PRD-003` closed this morning with 149,640 features over the real copy, each carrying 13 provenance
fields and 8 caveats, and **not one of them has ever been written to a file**. `PRD-004` is drafted
to fix exactly that and nothing else.

## The scope was the owner's, and it was asked before anything was written

Three readings of *"let's do the CLI"* were put to the owner with their costs:

1. **Report the table** — a command that runs the pipeline and writes the features out, with the
   `neuroprofile` entry point alongside.
2. **Only unify what exists** — an entry point over `acquire` and `checksums`, no new capability.
3. **The table plus a readable summary** — (1) and a subcommand printing the walk the owner has been
   running by hand.

**The owner chose (1)** on 2026-12-28. It is the one that discharges the real debt: *no table is
reported anywhere*. (2) is ergonomics and leaves the debt whole; (3) adds scope and format decisions
before anybody has read a single written row.

`CLAUDE.md` reserves scope to the owner, and `workflow.md` step 1 puts the PRD before the code. So
the question came first and no line of code was written in this pull request.

## What the draft says, in short

**One command**, `neuroprofile features <manifest> <data dir>`, writing a table under
`data/processed/` with one row per reported feature and a column for each of `RF-11`'s 13 provenance
fields, beside a file carrying `RF-13`'s 8 caveats. **The two are written together or neither is**,
because a table on disk without its caveats is the exact thing `RF-13` exists to prevent. Every file
gets its `sha256`. Two runs give identical bytes. Checksums are verified before anything is read, by
reusing `checksums` rather than reimplementing it. Rejected epochs do not reach the table and are
named in the report.

The existing `python -m neuroprofile.data.checksums` form keeps working, because
`data/manifests/_template.yaml`'s `integrity.tool` field names it and logbook entries quote it. **A
documented invocation is a contract with everything already written down.**

## The thing worth recording: nothing blocks it

This is the first PRD here whose scientific dependencies section says **no open question blocks it**,
and the draft states that positively rather than as an absence:

- **`Q-004`** (the baseline a result must beat) and **`Q-005`** (the metric and uncertainty) are
  about **results**, and this PRD produces none. It writes the input to that work.
- **`Q-006`** needs a model. **`Q-008`** is about COG-BCI, out of scope. **`Q-016`** is about what
  may be fitted, and this fits nothing.

Which is why it is the right next step and not an arbitrary one: with five questions open, the
reporting command is the only substantial work that none of them gates.

## Three decisions left to the owner rather than taken

**The output format.** CSV, because it adds no dependency — `RNF-2`. What would change it: a reader
that needs types, a table where text is the bottleneck, or a consumer reading Parquet natively. None
exists. **`CA-8` is where the owner answers**, and it is cheap now and expensive once something reads
the file.

**Whether the written table is versioned.** `ADR-0003` line 93 says derived artifacts are not
versioned today and anticipates *"a superseding ADR when the project produces derived data worth
sharing"*. This PRD produces exactly that for the first time, and **does not propose the ADR**:
`RF-9` keeps the output under an already-ignored path until one exists.

**Whether `neuroprofile` becomes the only documented invocation.** Retiring the `python -m` form
means editing `PRD-001`'s text and the logbook entries quoting it, and a logbook entry records what
was true when it was written.

## What the factory caught, again

`test_the_prd_index_agrees_with_the_prd_files` failed the moment the file existed: a new PRD the
index did not list. Fixed by listing it. That is the second time in two days a check refused
something before a human had to notice it, and the pattern is the same one `Q-014`'s option D and
`Q-015`'s option E chose — **assertable over the output rather than written in prose**.

## What this changes

Nothing executable. No code, no requirement of another PRD, no criterion, no figure. `PRD-004` is
`draft`, which `workflow.md` step 3 says only the owner moves to `ready`, and §7 of the draft is
written so that review can check that claim rather than take it.
