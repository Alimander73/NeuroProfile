---
date: 2026-12-30
type: decision
refs: [Q-019, Q-004, C-1, DS-003, CLAUDE.md]
---

# The third floor was computed on a release of `DS-003` that has since been corrected

## What the owner asked for, and what it turned into

Two things: **fix two documents that still called `Q-019` open**, and **measure the difference
between `ds007262` v1.0.6 — the version the referent targets — and v1.1.0, the one on this disk**.
The second one answered a question that had been put to the referent's authors sixteen hours
earlier, and it answered it against the reading this repository had recorded.

## First: a defect of mine from yesterday

Closing `Q-019` on 2026-12-29 updated [`open-questions.md`](../../science/open-questions.md) and
`docs/README.md` and **left two other documents saying it was open**:

- [`validation-protocol.md`](../../science/validation-protocol.md), in `C-1`'s *Reporting* line —
  *"it is cited with that question, which is **open**"*.
- `docs/current-state.md` — *"`Q-019` is open"*. That one was stale in `CLAUDE.md` overnight and was
  **moved verbatim** into the new file this morning. The verbatim move was right; not re-reading what
  was being moved was not.

**Three documents stated a status and one of them was the question itself.** The link checker cannot
see this, and nothing else can either.

## What was measured

From the referent's `docs/reproducibility.md` (**7,063 B**, `sha256 4ac8c57f…`, `HTTP 200`) — a file
nobody here had opened — and from OpenNeuro's published snapshots.

| Measured | Result |
| --- | --- |
| Version the referent targets | **v1.0.6**, in `reproducibility.md`'s own download command |
| Version on this disk | **v1.1.0**, by bytes: `sub-001`'s `.eeg` is `sha256 e07c82e1…`, the v1.1.0 annex key exactly; v1.0.6's is `dbeabc72…` |
| Files differing between snapshots | **38** over **42 commits** — every participant's `.eeg` and `events.tsv` |
| What `events.tsv` gained | One appended column, `response_time`. **304 rows in both**, other columns unchanged |

**Until today the claim that this disk holds v1.1.0 rested on a DOI string in
`dataset_description.json`.** It now rests on a checksum.

## What the dataset's own `CHANGES` says

> Corrected EEG amplitude scaling — in v1.0.6 and earlier the EEG channels were inadvertently scaled
> by 10⁶ during XDF→BIDS conversion and weren't true microvolts; they're now in correct µV […]
> anyone who used EEG amplitudes from an earlier version should re-download.

## What that does to `Q-019`, by its own rule

`Q-019`'s closure table, written on 2026-12-29 **before anything was asked**, said that an answer
meaning the heuristic *"never ran as read, or ran on different data"* obliges the section to **say it
is wrong**. That row now applies, and the answer came from the dataset rather than from the authors.

**`ensure_eeg_data_in_volts` is not a heuristic that misfires. It is the fix for exactly this
defect.** The 15-of-18 split measured on 2026-12-29 came from running **v1.0.6 code against v1.1.0
data**.

*Inference, with its assumption named:* if *"scaled by 10⁶"* is a uniform factor, v1.0.6's `p95` for
all 18 participants is **5,917 to 79,087**, all far above the `1e-2` threshold, so the heuristic takes
**one branch for all 18** and there is **one scale, not two**. The assumption is the `CHANGES`
sentence; **v1.0.6's bytes were not downloaded**, because adopting a dataset version is the owner's.

**What stands:** both readings of 2026-12-29. The model does consume the scale-carrying features and
nothing does re-standardise per participant. What falls is the premise that there were two scales.

## What replaces it, and it is worse for the floor

The third floor's problem was never the heuristic. It is that **the published 0.269 was computed on a
release whose maintainers have since corrected the EEG amplitudes** and told anyone who used them to
re-download. This project holds the corrected one.

That is now recorded where the floor is stated — `C-1`'s *Reporting* line — and not only in a
datasheet, which is where it had been sitting since 2026-12-23 without reaching the place people read
before publishing a number.

**This project's own numbers are undisturbed.** The large amplitudes here are a DC offset, not signal:
after the 2–40 Hz band-pass, `Q-007` rejected **2 epochs of 1,260** on the 100 µV RMS rule.

## Three things left for the owner, none of them done here

1. **Whether to reopen `Q-019`.** The agent's view: no. A question is reopened to run a test, and the
   test that remains — the split manifest — is still outside this repository.
2. **Whether to measure v1.0.6's bytes** and replace the inference with a measurement.
3. ~~**Whether to correct the public issue.**~~ ***Taken the same day, 12:13 UTC.*** The issue
   carries [a correction](https://github.com/LMBooth/Arithmetic_Workload_Estimation/issues/1#issuecomment-8220491700) and is **closed as `not_planned`**: their heuristic is the fix for
   the v1.0.6 defect rather than a misfire, **the split-manifest request is withdrawn** instead of
   restated, and they are told that v1.1.0 postdates their last push by twelve days. The comment does
   **not** certify the 0.269 — the uniform-branch reading is an inference, and a clean bill of health
   would be the original issue's error in reverse.

   **One thing this cost, recorded because it was avoidable.** The first issue was opened on a reading
   that had not yet included `docs/reproducibility.md`, a 7 KB file in the same repository. Four files
   of that repository were read first-hand with digests before anyone opened its documentation.

## What did not change

No code, no requirement, no criterion, no metric. The floor still stands and is still cited.
