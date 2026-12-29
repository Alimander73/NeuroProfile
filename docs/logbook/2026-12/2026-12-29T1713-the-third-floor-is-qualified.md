---
date: 2026-12-29
type: decision
refs: [Q-004, Q-019, C-1, "#153", "#160", DS-003]
---

# The third floor is qualified on the day it was adopted, and the rule is not edited

The owner took the qualification on 2026-12-29, hours after closing `Q-004` on option A. **`Q-004`'s
rule gains a dated note; its text is untouched.** That is the whole shape of this change, and the
shape is the decision: a closed question is amended with a note or superseded, never edited.

## What was qualified, and what was not

**Floor 3 keeps its place.** *The published group-holdout figure on the same dataset, cited with its
protocol and never as a bare number* — for `DS-003`, **0.269** balanced accuracy, leave-two-
participants-out five times over. Nothing about that sentence changes.

**What changes is that *"with its protocol"* now has something specific to cite.** `Q-019`, opened
earlier the same day out of issue `#153`'s reading, measured that the referent infers volts or
microvolts **from the data itself** and, on `DS-003`, **rescales 15 of the 18 participants by 1e-6
and leaves 3 unchanged** — `sub-011`, `sub-014`, `sub-020`. Reading `stage5` and `stage6` first-hand
the same afternoon shut both doors that would have made this harmless: the published model consumes
the **scale-carrying** features (`_select_feature_columns` is a denylist; the profile selects none),
and **nothing re-standardises per participant** (every pipeline step is fitted per column over the
pooled training fold).

So from today the floor travels as **three sentences, kept apart on purpose**:

- **Observation.** 0.269 was obtained under leave-two-participants-out × 5, on features that for 3 of
  18 participants are carried on a scale 10⁶ from the other 15.
- **Inference, and only that.** That difference reaches the matrix the models were fitted on.
- **Unknown, and not knowable from the referent's repository.** Whether any of the five held-out
  pairs contained one of those three. The split manifest is a run artefact, and
  `analysis_pipeline/reports/` on `main` holds a **0-byte `.gitkeep`**.

## Why a qualification and not something stronger or weaker

**Not weaker — a logbook entry would not have reached the floor.** The reading already existed, with
digests, in two merged entries. What the floor needed was not the evidence but a **pointer the next
reader cannot miss**: `Q-004` is what a future result will be checked against, and nobody re-reads a
December logbook before reporting a number in March.

**Not stronger — the floor is not withdrawn and `Q-004` is not reopened.** Option **C** inside
`Q-019` would have dropped the 0.269 until the question was answered, and it was rejected there for a
reason that still holds: it would discard the only `C-1` figure this project has **on an inference**,
and the one thing that would settle the inference is precisely the thing the referent's repository
cannot supply. A figure that fails 0.269 is still a figure that fails 0.269.

**What the middle option buys** is the only thing actually at issue: the comparison may no longer be
reported as a **bare protocol** either. Whoever cites the floor cites `Q-019` with it, and **`Q-019`
is open** — which is the honest state, not a formality.

## Where it is written, and the three places it had to be

One fact declared in several places must be asserted to agree, or the index rots — the lesson
`tests/test_docs_contract.py` taught this repository on 2026-12-13.

- **`open-questions.md`, `Q-004`** — a dated note after the rule's blockquote. **The blockquote is
  not edited.** This is the substantive statement; the other two point at it.
- **`validation-protocol.md`, `C-1`'s *Reporting* line** — the line that already listed the three
  floors now says the third one's protocol includes `Q-019`.
- **`docs/README.md`** — the narrative sentence that carries the baremo.
- **`Q-019` itself** closes the loop: its *what is now before the owner* paragraph records that the
  qualification was taken, that it stays open, and that what would still close it is which held-out
  pairs ran.

## What this does not touch

**No requirement, no criterion, no figure, no line of `src/`.** The metric is still balanced accuracy
(`Q-005`), the split is still `C-1`, the three floors are still three, and `PRD-001` to `PRD-004` stay
`done`. **`CLAUDE.md` is untouched**: it carries no statement of the floors, and its 8,000-byte ceiling
makes what would come out to make room the owner's call.

**And nothing here is a result.** Nothing in `src/` computes a metric yet, so no number of this
project has ever been compared against any of the three floors. This qualification exists so that the
first one that is will be compared against a floor whose limits are written down beside it.
