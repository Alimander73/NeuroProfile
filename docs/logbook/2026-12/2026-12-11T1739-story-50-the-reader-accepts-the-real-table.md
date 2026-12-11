---
date: 2026-12-11
type: milestone
refs: [PRD-001, Q-009, Q-010, Q-011, CA-4, CA-9]
---

# Story `#50`: the reader accepts the real events table, and did not become lenient to do it

## What changed

`require_difficulty_shape` refused **all 18** participants of `DS-003`. It now refuses **none**.

It was refusing for two reasons and it was right about both, given what it had been told:

1. it required `baseline` among the values of `difficulty_range`, and **no events file carries it**;
2. it read every row with `difficulty_range = n/a` as an unlabelled trial, and **half the rows are
   not trials** — they are the cue rows and the block markers of `Q-009`'s structure.

The owner closed `Q-011` and `Q-010` on 2026-12-11, so the reader could be made **right** instead of
lenient.

## The part that matters: it did not get more permissive

Deleting the `n/a` complaint would have made the file pass and left the reader accepting anything.
What replaced it is a stricter check than the one removed:

> **Every unlabelled row must be either a cue of a band present in the same file, or one of four
> declared block markers.** Anything else is named, counted, and raises.

And the cue's spelling is **derived from the file's own bands** — `0.6-1.5` → `0_6_1_5` — not matched
against a pattern this repository invented. That is the substitution the conversion package applied,
and deriving it means a release that spells cues differently is **refused** rather than quietly
mis-read.

The direction of the old `DROPOUT_STREAM` hypothesis is preserved by the same check: if dropouts are
not marked the way that constant guesses, they stay trials, become unlabelled rows that are neither
cue nor marker, and get named. The test that asserted this still asserts it, through the new
message.

## `CA-9`: the baseline window, and the six seconds that make the wrong one look right

`baseline_window` returns `[onset(started_tutorial_artihmetic), +60 s)` and **never looks at a
trial**. The plausible wrong answer is to stretch the window to the first trial, and the arithmetic
is why it is dangerous: the first cue lands **66 s** after the marker, because the first question
spends 6 s on screen. A window reaching for the trial is wrong by exactly those six seconds in every
participant, and nothing about it looks wrong.

The fixture reproduces that arithmetic on purpose — its first cue is at 66.0 s — so the test is
testing the trap and not just the happy path.

A duplicate marker is **refused rather than chosen**: `DS-003` is known to carry duplicate block
markers, and taking either of two would move the whole window.

## Every new check was seen to fail

The definition of done asks for it, and a mutated copy of the package was run against the unchanged
suite in a scratch directory — **no file in the repository was modified to do this**:

| Mutation | Result |
| --- | --- |
| the window reaches for the first trial instead of +60 s | **2 failed** — `..._comes_from_the_marker`, `..._does_not_stretch_to_the_first_trial` |
| stop refusing `baseline` as a *value* of the column | **1 failed** — `..._is_refused_as_an_unknown_shape` |
| tolerate unlabelled rows that are neither cue nor marker | **4 failed**, including the dropout-hypothesis test |
| `block_counts` stops telling tutorial from main | **1 failed** — `..._counts_are_reported` |

## `CA-8`, walked through the public readers against the real copy

`read_events`, `require_difficulty_shape`, `block_counts`, `baseline_window` on all 18 participants:

| Measured | Result |
| --- | --- |
| Participants read with no refusal | **18 of 18** (it was 0 of 18) |
| Distinct band tuples across the 18 | **1** — `0.6-1.5` … `6.0-6.9`, seven |
| Distinct (labelled, tutorial, main) | **1** — **70 / 7 / 63, identical in all 18** |
| Baseline window duration, distinct values | **{60.0}** |
| Baseline window start | 12.290 s to 123.028 s |
| Dropout annotation rows kept | 159 to 1,082 per participant, **9,032 in total**, none dropped |

The 70 / 7 / 63 is `Q-010`'s footing confirmed on the real data, and it is the same split the
reference pipeline declares in its own defaults. **`CA-8` is the owner's to tick**: these are the
numbers, and the walk is a command, not a claim.

## Two process notes

- **Epic `#26` had been closed while `PRD-001` was still `in-progress`.** Reopened. An epic that
  closes before its PRD makes the next story look like it has no home.
- **One design decision worth keeping.** `labels()` stayed **strict** — it still refuses a table
  where any row lacks the label — and the caller narrows the table with `only_labelled()` instead.
  Asking for the label of every row of the real table is the wrong question, and the answer to a
  wrong question must not be a relaxed check.

## What was not done

**No signal was cut.** The calc window `[cue − 6 s, cue)` belongs to `PRD-002`, which is `draft` and
blocked on `Q-013`. This story derives the baseline window's **bounds** because ingestion reports
what the dataset contains; cutting samples from it is the next layer's.

`PRD-001` is **not** moved to `done`: `CA-8` is the owner's, and so is step 8 of `workflow.md`.
