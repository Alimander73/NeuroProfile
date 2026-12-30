---
date: 2026-12-30
type: milestone
refs: ["#174", "#155", RF-6, RF-13, PRD-004]
---

# `#174`'s second refusal stops being a claim about the source and becomes a test of the command

Closed the loop opened four hours earlier. When `#155` was fixed this afternoon, one of its two
refusals could not be provoked: samples are read **lazily**, so the first participant is read at
`next(walking)` and every later one **inside `write_both`**, as the rows are pulled through the
generator. Nothing could reach the second moment, because no fixture built a readable recording, so
the invariant was pinned with `inspect.getsource(...).count("except SamplesError") == 2` and the
limit was written down rather than hidden.

The fixture arrived at 16:38. This entry is what it was for.

## The dataset the second refusal needed

`first_reads_second_does_not`: `sub-001` reads and reports, `sub-002` **verifies and cannot be
read**. Only the `.eeg` differs — 32 arbitrary bytes against a header that still declares 19
channels at 4 bytes a sample — and the manifest records *those* 32 bytes with their digest, so the
file passes `ADR-0003`'s check exactly as the issue said it would. `channels.tsv`, the sidecar and
the events table are left valid on purpose: `read_recordings` reads the channel table when the
dataset is **opened**, so breaking it would move the refusal earlier and test something else.

The order is not incidental and does not need to be arranged: `participants` is sorted and stated
(`RF-13`), so `sub-001` is walked first and `sub-002` is reached while the first participant's rows
are already streaming into `write_both`. That is the only way to arrive at the second catch.

## What is now asserted, where a claim about the source used to sit

| | |
| --- | --- |
| exit code | **2**, unusable input, not `1` |
| the output directory | **exists and is empty** |
| what is said | *nothing was written*, and `sub-002/eeg/sub-002_task-arithmetic_eeg.vhdr` |

The middle row is the interesting one, and it differs from the first participant's refusal by more
than a detail. That one never creates the directory at all. This one has **already written rows**:
`_stream` makes the directory and fills a `.partial`. What `write_both` guarantees is that no
destination is ever touched — every partial is unlinked on the way out — so what a reader finds is a
directory holding **none of the three files**. *All three or none* (`RF-6`), at the one moment where
the difference is visible.

## Seen to fail

With the second `except SamplesError` removed:

```
uv run pytest tests/test_features_command.py tests/test_dataset.py -q   →   4 failed, 18 passed
```

The three new tests, and the source-level one that was standing in for them.

## The test that was removed, and why removing it is the point

`test_both_places_that_read_samples_refuse_rather_than_raise` is **gone**, and an obituary sits in
its place in `tests/test_dataset.py` saying what it asserted, why it existed and what replaced it. A
test that reads the source **alongside** tests that run the code is a decoration: it would break on
a refactor that changed nothing, and it would pass on a catch that caught the wrong thing. It was
honest while it was the only thing possible. It is not kept "just in case", because what it was
standing in for is here now.

For the same reason, the fixture's own docstring was amended rather than left standing: it said that
second refusal *had to be pinned over the source*, which was true at 16:38 and false by 16:52. The
same failure mode this repository keeps finding in itself — a claim that was true when written and
was never revisited when the thing it described changed.

## What did not change

**Nothing in `src/`.** No requirement, no criterion, no metric, no model, no split. `#175` and
`#176` are untouched and still the owner's to decide, including the `ProvenanceError` the mutation
of 16:38 demonstrated. The suite goes from 1,244 to **1,246**: three tests added, one removed.
