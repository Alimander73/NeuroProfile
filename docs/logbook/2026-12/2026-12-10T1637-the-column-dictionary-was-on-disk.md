---
date: 2026-12-10
type: decision
refs: [DS-003, Q-009, Q-010, Q-011, Q-007, PRD-001]
---

# The dataset's own column dictionary was on disk, and nobody read it

## What happened

Three questions were opened this morning from the real copy of `DS-003` — `Q-009` (what is one
trial), `Q-010` (do the tutorial items count), `Q-011` (is there a baseline). Each said what would
settle it, and two of the three named the authors or the publication.

**Two of the three were answerable from files already on disk**, versioned in the manifest since the
download: `task-arithmetic_events.json`, the dataset's own BIDS column dictionary, and `README.md`
at its root. The walk that opened the questions went straight to the TSVs through the readers and
read neither.

**A dataset's column dictionary is the first thing to read, and here it was the last.** That is the
lesson of this entry; everything below is the content.

## `Q-009` — the two rows are stimulus and response

The sidecar calls the dotted `trial_type` *"Arithmetic trial with difficulty_range=…"* and the
underscored one *"Task marker"* — which names the asymmetry without resolving the timing. The
arithmetic resolves it:

| Measured | Result |
| --- | --- |
| `onset(underscored) + response_time == onset(dotted)` | **1,260 pairs, largest disagreement 0.000000000 s, 0 failures** |
| Does the band of the pair agree? | **0 mismatches in 1,260 pairs** |

The underscored row is when the question appeared; the dotted row is when the participant answered,
exactly `response_time` later, in every pair of every participant.

**The row that carries the label is not the row an epoch is anchored to.** A six-second window from
the dotted onset starts at the answer and covers the period *after* the arithmetic. The label is
present, the duration is 6 s, a number comes out, and the number is about the wrong seconds.

## `Q-010` — one tutorial item per band

Ten per band, of which **one is tutorial and nine are real**, identically in every participant
checked. So the README's *"70 questions, 10 at each difficulty level"* counts the tutorial item, and
the figure this repository has quoted all along is the inclusive one.

The question is therefore sharper than it looked: not whether seven rows matter, but whether
`DS-003`'s binding constraint is **ten per band and 70 trials** or **nine and 63** — and under which
of the two the published **0.269** was obtained.

## `Q-011` — the baseline is in the protocol, not in the data

`README.md`: *"Baseline for 60 seconds and then 70 questions…"*. The block exists. It is labelled
nowhere — not in `difficulty_range`, not among the sidecar's nineteen `trial_type` levels.

It falls between `started_tutorial_artihmetic` and the first tutorial item, and that interval is
**not 60 s**: **67.1 s** to **96.9 s** across the 18. Sixty seconds are in there and the file does
not say from where, so selecting the block means choosing its boundaries oneself.

**So the datasheet was wrong about the column and right about the protocol** — which is a different
correction from the one made this morning, and a narrower one.

## The correction this entry owes

This morning's entry and the datasheet both said the linked-ear reference *"comes from the
publication, not the data"*. **It is in the dataset**, in `README.md`, which also lists the 19
channel names.

The measurement was right — `EEGReference` really is absent from every `_eeg.json` — and **the
inference was wrong**: the check looked in one file and concluded about the dataset. What is true is
narrower and still worth knowing: the reference is documented **in prose and not in the
machine-readable sidecar**, so no reader can pick it up and `read_recordings` correctly returns
`None`. A gap in the dataset's BIDS metadata, not in the dataset.

Both places carry a dated correction rather than a rewrite.

## Two anomalies, recorded so they are not rediscovered

- **`sub-006` and `sub-008` carry a second `started_arithmetic`**, after `finished_arithmetic`, with
  no trials after it. That is the 145th row those two have and the other 16 do not.
- **`sub-008` is an outlier on two axes at once**: 1,331 s of task against `sub-001`'s 538, and
  2,897 dropped samples against 236. **`data_quality_overall` says `pass` for all 18**, so the
  dataset's own QC column will filter nothing and `Q-007` has to decide alone.

And one correction of a number this project produced today: the `-577 s` and `-1336 s` gaps reported
in conversation for `sub-006` and `sub-008` were **an artifact of the measuring script** — a mapping
keyed by marker name kept the second `started_arithmetic` and discarded the first. The duplicate
marker is real; those two numbers were not.

## What was deliberately not done

**No question was closed.** `Q-009` and `Q-010` no longer need an outside source, and that is not
the same as being decided: the anchoring rule and the tutorial decision are scope and experimental
conditions, which `CLAUDE.md` reserves to the owner. Each question now carries its evidence and
states what is left to decide.

**No reader was changed.** `require_difficulty_shape` still refuses the real events file, and it
should: the shape it checks assumes one labelled row per trial, and until the owner writes the
anchoring rule there is no agreed shape to check against.

**The datasheet's original claims were not edited** — the tutorial and band rows gained pointers to
the questions, and everything else went into a dated section beneath.
