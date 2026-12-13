---
date: 2026-12-13
type: decision
refs: [PRD-002, RF-6, CA-6, Q-007, Q-012, ADR-0004]
---

# Story `#62`: rows are not samples, and nothing is thrown away

Every window emitted — epoch and reference alike — now says how many samples `DS-003` itself marked
as dropped inside it. Nothing is rejected: not one epoch, not one recording, for any reason.

## The finding, which is a correction of this repository's own arithmetic

`DS-003`'s dropout annotations are rows with an onset, a duration and a **count**. This repository
has been carrying **9,032** as the number of dropped samples. It is the number of annotation
**rows**; they cover **18,543 samples**.

| | Rows | Samples |
| --- | --- | --- |
| `sub-001`, the lightest | 159 | 236 |
| `sub-008`, the heaviest | 1,082 | 2,897 |
| **All 18** | **9,032** | **18,543** |

`Q-007` carried the error in its denominator — *"8,209 of the 9,032 annotated"* compared a count of
samples against a count of rows — and it is corrected there, with the two figures that moved and the
one conclusion that did not.

## Counted as an intersection, not as a lookup

An annotation occupies the samples its own seconds cover, under the same half-open rule as every
other window in this layer, and what a window reports is the **intersection**. So an annotation that
ends exactly where a window begins contributes nothing; one that begins inside contributes the part
that is inside; and the output says how many **straddled** an edge, because a count that silently
rounded a boundary annotation in or out would be the quietest way to be wrong here.

That is also why two of `Q-007`'s numbers moved: the morning's walk counted an annotation's whole
declared size whenever its onset fell inside a window. Intersecting instead takes **8,209 down to
8,137** and the worst single trial from **125 to 113** of 1,500. **The eleven trials over the
referent's threshold are the same eleven, in the same five participants**, so what that question
would cost is unchanged.

| Measured over all 18, 2026-12-13 | Result |
| --- | --- |
| Dropped samples inside the 1,260 calc windows | **8,137** |
| Trials with at least one | **1,163 of 1,260 — 92.3 %** |
| Worst single trial | **113** of 1,500 samples |
| Trials over the referent's `max_dropped_samples_eeg: 35.0` | **11** |
| Dropped samples inside the 18 **reference** windows | **1,207** |

That last row is new and belongs to `Q-012` as much as to `Q-007`: **the baseline this project
normalises against is missing samples too.** Nobody had counted them.

A fact declared twice, checked: `duration` in seconds and `dropped_samples` as a count say the same
thing at 250 Hz, where one sample is 4 ms. **Every one of the 9,032 rows agrees with itself.**

## Two ways the count could have been a lie, and what closes them

**Reporting zero by passing nothing.** `dropouts` has no default on `epoch_recording`, and the
annotations carry the table they were read from: annotations whose source is not the trial table's
are **refused**, so a count of somebody else's losses cannot be presented as this recording's.

**Rejecting quietly.** `CA-6` asks for a test that fails if any epoch is dropped here for any
reason. Beyond the tests, the layer carries a tripwire: if it is ever handed more trials than it
emits epochs, it refuses, and the message names `Q-007` as the reason it must not. Seen to fire —
with a `max_dropped_samples_eeg`-style filter spliced in, the run stops with *"this layer was handed
1 trials and emitted 0 epochs"*.

## Why the refusal to reject is the whole point

`Q-007` is open. This layer reporting instead of rejecting is the condition under which the epic may
run with it open, exactly as `PRD-001` ran. The temptation is concrete and was refused once already:
`sub-008` is an outlier on two axes at once — 2,897 dropped samples against `sub-001`'s 236 — and
`data_quality_overall` says `pass` for all 18. Inheriting somebody else's QC thresholds is the
mistake `PRD-001` declined to make.

So a window that is **100 % dropped samples is still emitted**, with its array and its count beside
it, and a participant built to look unusable keeps every one of its epochs. Both are tests.

## Seen to fail before merge

| Broken to | Output |
| --- | --- |
| drop an epoch above 35 dropped samples (`CA-6`) | `WindowError: this layer was handed 1 trials and emitted 0 epochs` |
| count an annotation touching an edge as inside | `assert 1 == 0` |
| report the recording's total on every epoch | `assert 303 == 3` |
| count rows as samples | `assert 3 == 16` |

## What is still not done

`#63`, the last of the epic: a transform fitted on labelled trials is refused. And `CA-8` remains
the owner's.
