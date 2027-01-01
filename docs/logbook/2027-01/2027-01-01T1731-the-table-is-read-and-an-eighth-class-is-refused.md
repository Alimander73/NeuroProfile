---
date: 2027-01-01
type: milestone
refs: [PRD-005, RF-6, RF-15, RF-16, RF-17, RNF-2, CA-9, Q-010, Q-011, ADR-0003, "#198", "#200", "#202"]
---

# The table is read, and an eighth class is refused with the reason

Story `#200`. `PRD-004`'s table becomes this pipeline's input, and an input that cannot be trusted
**stops the run** instead of producing a plausible number.

## What was measured before anything was written

The table's shape was not assumed: one was written with the synthetic participant and its header
read. **39 columns**, and the label arrives in `difficulty_band`. That is how the seam below was
found rather than guessed at.

## The seam, named rather than hidden

**The label cell is a sentence, not a value.** `provenance.py` composes
`0.6-1.5 (difficulty_range, DS-003's own column; Q-002's label)`, so recovering the band means
parsing prose this layer did not write. It is parsed strictly - the cell must still name
`difficulty_range` or the row is refused - and the docstring says what it is.

The clean fix is a column carrying the bare band, which is a change to `PRD-004`'s output and
therefore a change of scope. **Reported, not taken.**

## `RF-15` verifies every file, not only the table

The digests document names the table **and the caveats**, and both are checked. Verifying the
table alone would check the numbers and leave what they may not claim unchecked, and the caveats
are what `RF-11` has to carry to the result: the half that matters more.

No second extraction path was built, which `RF-15` forbids: the hashing is `checksums.digest`, the
manifest's location is `tables.digests_for`, the entries are `tables.Digest`. A reader that hashed
its own way would be a second opinion about the same bytes.

## Why `RF-6` is not a consequence of `RF-15`

The test that matters is the one where **nothing is corrupt**: a table rebuilt with a `baseline`
label and its digests **recomputed to match**. Every byte is the byte the document describes,
`RF-15` is satisfied, and the table is still one this pipeline refuses. A digest proves a file is
the file that was written; it says nothing about whether what was written should be trained on.

`Q-011`'s trap in `events.py`'s own words: a reader who believes there are eight levels *"will
quietly train on baseline-versus-task while reporting an eight-class difficulty result"*. Baseline
against task is the easiest contrast in the dataset and the furthest from the construct, so **the
mistake does not look like a mistake - it looks like a good result.**

**Seven is not spelled in the new module.** It is `DS003_DIFFICULTY.task_bands`, declared in
`events.py` with its source, so the model layer cannot drift from the layer that reads the files.

And fewer than seven is **not** refused: one participant's table legitimately holds a subset, and
coverage is the split's to judge - `#201`'s - not a label counter's.

## `RF-17` had a test and no guard

`test_no_module_reaches_the_network` skips whatever `NETWORK_ALLOWED` names, so it would have
passed just as happily with a second name in the set - the same hole
`test_mne_is_called_from_exactly_the_two_places_adr_0006_fixed` was written to close for MNE. A
guard now asserts the set names the acquisition command **alone**, which is what `RF-17` says.
*A requirement whose only test can be satisfied by editing a constant is not being checked.*

## What is not done

**No command maps these refusals to exit `2`.** `refusal.py` fixes the convention and
`features_command` already honours it, but this pipeline has no entry point yet, so the exit code
half of `RF-16` is unexercised until one exists. Said here rather than left to be discovered.

**Nothing is fitted and nothing is scored.** No fold, no estimator, no metric. `RF-1`'s own
ordering check still skips, because `main` still carries no module that imports the estimator -
that is `#202`.

`uv run pytest`: 1347 passed, 5 skipped. `ruff check`, `ruff format --check` and `mypy` clean.
