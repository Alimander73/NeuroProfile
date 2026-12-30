---
date: 2026-12-30
type: note
refs: ["#155", "#175", "#176", "#174", ADR-0003, ADR-0006, PRD-002]
---

# What measuring `#155`'s leftover turned up: one question that cannot fire, one traceback that can

`#155` closed this afternoon in `#174`. It had left one thing explicitly undecided — the `KeyError`
`brainvision.py` raises for a channel its header does not declare — and the owner asked for that to
be written up as an issue rather than decided in passing. Measuring it to write it up turned up a
second thing nobody was looking for.

## Why there is an entry for work that changed no code

Opening an issue leaves nothing in Git, so the logbook rule did not require this. It is here because
**the repository would otherwise say nothing about either finding**, and one of them is a traceback
reachable from today's command. An issue is a good place to decide something and a poor place to be
found from: nothing in `docs/` points at GitHub.

## `#175` — the `KeyError`, and the measurement that made it a question and not a bug

Two call sites, both a channel looked up **by name**: `Samples.unit_of` and `Samples.channel`. The
figure that decides how urgent it is:

```
grep -rn "\.channel(\|unit_of(" src/ tests/ | grep -v "def channel\|def unit_of"
```

**Four lines, all four in `tests/test_brainvision.py`.** Nothing in `src/` addresses a channel by
name — `signal/filtering.py` lines `channels.tsv` up against the signal **by index** and compares the
names row by row. So this `KeyError` is **unreachable from `neuroprofile features`**: no dataset,
however inconsistent, can provoke it. It is an accessor's refusal with no caller.

That is the whole reason it is labelled `question` and `blocked` and not `bug`. It becomes real the
day a caller asks for a channel by a name it did not read from the file it is reading — a montage
constant, a region, `DS-004`'s different recording system. Three options are recorded with their
cost, including the one `#155` already refused (catching `KeyError` at the boundary, which also
catches programming mistakes). The recommendation is an error type of its own subclassing
`SamplesError`, because `#174` already built the catch it would travel on — **and it is the owner's,
not taken.**

## `#176` — the door that is open, found while measuring the one that is shut

`signal/filtering.py` does not raise `SamplesError`. It raises `FilterError`, which is **not a
subclass of it**, and:

```
grep -rn "FilterError" src/ | grep -v "signal/filtering.py"   →   nothing
```

`reported_tables` calls `filter_samples` at `domain/reporting.py:121` with no `try`, and the command
catches `DatasetError`, `SamplesError`, `TableError` and `ReportingError`. So a `channels.tsv` that
contradicts its own header still ends in a traceback. **`#174` closed the half of the family that
goes through the reader and this is the other half**, which the pull request could not have claimed
to cover because nobody had looked.

The distinction that came out of reading all nine problems, and that decides the exit code:

| Whose fault | How many | Examples |
| --- | --- | --- |
| the files | **6** | counts that cannot be lined up, names that disagree row by row, nothing declared `EEG`, a channel not in volts, a channel holding `NaN`, 40 Hz at or above **this recording's** Nyquist |
| the repository's own declaration | **3** | order below 1, high-pass at or above low-pass, high-pass at or below zero |

`DS003_FILTER` is frozen and `reported_tables` passes no parameters, so those last three fail only if
the repository contradicts itself: a programming mistake wearing the same exception as a bad file —
**the same tension as the `KeyError`, in the same layer.** The Nyquist check sits with the files
because it compares a constant against the recording's own sampling rate.

So the issue says what closing it must **not** do: not report the three declaration problems as
unusable input, and not make `filtering.py` raise `SamplesError` to get the catch for free. Widening
what the reader's error means so a filter's refusal fits inside it puts one layer's vocabulary in
another's, and `ADR-0006` keeps them apart.

## The same gap, named twice in one day from two directions

Both issues end at the same missing thing: **no fixture in this repository builds a readable
`DS-003` recording.** Every test of the pipeline above the reader builds its `FeatureTable` objects
directly. That is why `#174`'s second catch is pinned over the source instead of exercised, and it is
why `#176` cannot be given a behavioural test as things stand. `tests/test_brainvision.py` has the
triplet writer; what is missing is a path from there to the command, and a test module may not import
another one (story `#139`).

Building that fixture is the real work inside `#176` and it would retire `#174`'s source-level test
as a side effect. Named here rather than left to be rediscovered a third time.

## What did not change

**No code, no test, no requirement, no criterion.** Nothing was decided: both issues are open and
both decisions are the owner's. `#175` is `question`/`blocked`, `#176` is `bug`. No split, no model,
no metric, no interval — **there is still no result in this repository.** On `DS-003` all 209 files
verify, all read and all filter, so neither finding has ever happened on the data we hold.
