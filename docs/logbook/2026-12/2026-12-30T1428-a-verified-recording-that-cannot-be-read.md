---
date: 2026-12-30
type: decision
refs: ["#155", "#143", PRD-004, ADR-0003, RF-10]
---

# `#155`: a recording that verifies and cannot be read is refused, in the two places it is read

Reported by story `#143` of `PRD-004` on 2026-12-28 and deliberately not fixed there, because it sat
outside every requirement of that PRD. Closed today, with the fix the issue itself specified.

## What was wrong, and the measurement that showed it

`ADR-0003`'s verification answers *are these the bytes we were given?* and nothing more. A dataset
can be byte-perfect and internally inconsistent, and `neuroprofile features` caught `DatasetError`
from `open_dataset` and `TableError`/`ReportingError` from the writer — and **nothing** from the
reader. `SamplesError` ended the run in a Python traceback instead of a sentence.

No fixture had to be built to show it. The dataset `tests/test_dataset.py` already had for `RF-10`
is the case: a `.vhdr` of one version line and an `.eeg` of 32 arbitrary bytes, **both matching
their manifest**. Running the command on it before the fix:

```
uv run pytest tests/test_dataset.py -k "verifies_and_cannot" -x -q
```

gave `neuroprofile.data.brainvision.SamplesError` at `brainvision.py:329`, naming
`sub-001/eeg/sub-001_task-arithmetic_eeg.vhdr` and six problems — the right information, in the
wrong shape, with a stack trace around it.

## The decision: two places, because the rows stream

The issue said *catch it where `DatasetError` is already caught*. That is **not enough**, and
finding out why is what this entry is for. Samples are read **lazily**, so a recording reaches the
reader at two different moments:

| When | Where it surfaces | Exit |
| --- | --- | --- |
| the first participant | `next(walking)` | `2` |
| every later participant | inside `write_both`, as the rows are pulled | `2` |

One `except` at the first moment would leave a dataset whose first recording happens to read ending
in the same traceback at its fifth. Both now refuse. The second sentence adds *nothing was written*
and can promise it: `write_both` unlinks every partial file on any exception before re-raising. The
first needs no such promise — no destination has been touched yet, and the test asserts the output
directory was never created at all.

**`2` and not `1`**, which is the other half of the decision: `EXIT_NOT_REPORTABLE` says *this run
could not state what it was asked to state*, a fault of the run. This is unusable input, a fault of
the file, fixed elsewhere, and it shares its code with a checksum that does not match.

## What was discarded

- **One catch site**, for the reason above.
- **A behavioural test of the second site.** It needs a dataset whose first recording *reads and
  reports*, and no fixture in this repository builds a readable `DS-003` recording — every test of
  the pipeline above the reader builds its `FeatureTable` objects directly. Rather than patch the
  walk and assert the mock, the invariant is pinned over the source, and the test says in its own
  docstring why it is shaped that way. **Reported, not faked.**
- **Catching the `KeyError`** `brainvision.py` raises for a channel its header does not declare.
  Catching `KeyError` at a command boundary also catches programming mistakes. Whether it becomes
  an error type of its own is the owner's decision; the issue called it separate and it stays
  separate.

## What this is not

Not a change to verification, which is working exactly as `ADR-0003` point 4 says. Not a new
requirement and not a new criterion. **No metric, no split, no model** — there is still no result in
this repository. The exposure this closes grows when `DS-004` gates ingestion from COG-BCI, a
different recording system and a later PRD; on `DS-003` all 209 files verify and all read, and this
has never happened.

## Seen to fail

`definition-of-done.md` asks for the test, not the claim. Both catches were removed in turn and
`uv run pytest tests/test_dataset.py -q` run on the mutation:

| Mutation | Result |
| --- | --- |
| the first catch removed | **4 failed**, 9 passed — the three behavioural tests and the source one |
| the second catch removed | **1 failed**, 12 passed — only the source one, which is what it is for |

The second row is the honest limit of this work: the only thing standing between a later edit and a
traceback at the fifth participant is a test that reads the source. It is stated here rather than
left for someone to discover.

Checks on the branch: `uv run pytest -q` → **1,238 passed, 4 skipped**; `uv run ruff check .` →
clean; `uv run mypy` → no issues in 68 source files.
