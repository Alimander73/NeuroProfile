---
date: 2026-12-13
type: milestone
refs: [PRD-002, Q-009, Q-010, RF-2, RF-3, RF-4, RF-8, CA-1, CA-2, CA-3]
---

# Story `#59`: the trial table, and the row it is **not** anchored to

The first code of `PRD-002`, and the first story of this repository that decides no science: every
rule it implements was closed before it was written. `src/neuroprofile/data/trials.py` derives the
trial table from the events table `PRD-001` already reads — per trial the cue onset, the calc
window, the answer window, the band, the outcome row it was paired with and `istutorial` — and
`tests/test_trials.py` asserts it in 34 tests. It reads no sample, opens no file and rejects
nothing.

`CA-1` is the point of it. `Q-009` created an obligation on 2026-12-10 and left it recorded only in
prose: *when an epocher exists, a test must fail if an epoch is anchored on the labelled row.* It
exists now, and the obligation is discharged in `open-questions.md` with a dated note.

## Measured on the real copy before any of it was written

Four numbers, from reading the 18 `*_events.tsv` with `uv run python` (the same loop is in the pull
request body, so it can be re-run):

| Measured | Result |
| --- | --- |
| Cue rows, and whether each sits inside a block | **1,260**, every one inside a block |
| `cue.onset + response_time == outcome.onset` | **1,260 of 1,260**, no disagreement |
| The earliest cue of all 18 participants | **78.296655 s**, so no calc window reaches behind the recording's start |
| What the duplicate `started_arithmetic` of `sub-006` and `sub-008` delimits | **nothing**: it sits *after* `finished_arithmetic`, with zero cues following it |

And after it was written, the same reader against the same copy: **18 of 18 read, 70 / 7 / 63
identical in all 18, seven bands, every calc window exactly 6.0 s, and exactly two empty blocks —
`sub-006` and `sub-008`**. `CA-8` stays the owner's; this is the measurement he walks, not his tick.

## The issue's own illustration was wrong, and this is the correction

`#59` asked for a test seen to fail by *"taking the first `started_arithmetic` of the two in
`sub-006`"*. Measured, the **first one is the correct block start** and the second opens a block that
contains no trial, so that test cannot be written as specified — the failure is the mirror of it.
What replaces it is the failure the measurement does support: **a block chosen by position at all**.
`test_a_block_is_not_chosen_by_position` builds two experiment blocks, each bracketing its own
trials, and an implementation that hangs every trial off one `started_arithmetic` reports `[10]`
where the file says `[7, 3]`. The issue carries a dated note, as `#60`'s did on 2026-12-13 when its
500 Hz illustration turned out to be 250.

## The four refusals, each seen to fail before merge

Quoted from the runs, with the implementation deliberately broken one way at a time:

- **Anchored on the labelled row** (`CA-1`): `assert 62.0 != (68.0 - 6.0)`, and
  `assert 68.0 == 66.0` where the calc window should end where the answer window begins.
- **An unpaired cue dropped instead of named** (`CA-2`): `Failed: DID NOT RAISE EventsError`, with
  69 trials reported as if nothing had happened.
- **The tutorial flag ignored** (`CA-3`): `{'tutorial': 7} != {'tutorial': 0}` and
  `{'trials': 70} != {'trials': 63}` — the 63-footing silently returning 70.
- **A block chosen by position** (`RF-8`): `assert [10] == [7, 3]`.

## What was decided, and what was discarded

**The module lives in `data/`, beside the events reader.** Not in `signal/`, which `RNF-1` keeps to
arrays in and arrays out and which has no array to take here; and not in a new `domain/`, which the
architecture overview reserves for entities and which nothing has needed yet — creating it is a
structural change and `CLAUDE.md` reserves those to the owner. A test asserts the module imports no
path module and calls no `open`: it sits in the layer permitted to touch disk and touches none, so
there is no second place where a path could be built.

**Pairing is first-in-first-out per band**, which is `Q-009`'s rule and the authors'
`build_trial_table.py`. Measured, it agrees exactly with pairing by adjacency on all 18 — the rows
strictly alternate — and the decided rule is the one implemented anyway: a file where the two
disagree is a file nobody has seen, and it should not be read by the rule that happens to work here
too. `test_the_pairing_is_first_in_first_out_per_band_and_not_by_adjacency` interleaves two bands so
that the two rules give different labels.

**The duplicate `started_arithmetic` becomes an empty `BlockSpan`, reported**, and this is
deliberately *not* what `baseline_window` does with a duplicate baseline marker, which refuses. The
two cases are different: a second baseline marker moves the one window that marker derives and there
is no way to tell which is meant, while a second `started_arithmetic` delimits a block whose contents
can be counted — and when the count is zero, emptiness is a fact rather than an ambiguity. Refusing
instead would refuse `sub-006` and `sub-008` outright, which is the inherited-QC mistake `PRD-001`
declined to make.

**One refusal more than the issue asked for:** a cue less than 6.0 s into the recording would give a
calc window beginning before second 0, which BIDS makes exactly "before the recording starts". It is
visible in the table without reading a byte, so it is refused here; `#60` still has to check a window
against the samples that actually exist. The window is **not** shortened and the trial is **not**
dropped — both would report a number about seconds that were never recorded.

**The tutorial flag is cross-checked against the block the trial sits in**, because `DS-003` declares
that fact twice — the `istutorial` column and the block brackets — and `CLAUDE.md`'s rule for one
fact declared in two places is that the two are asserted to agree. This earned its keep immediately:
in a fixture built to drop one outcome row, the cross-check caught the *mis-pairing* that followed,
where first-in-first-out quietly handed a tutorial cue the label of an experiment trial. FIFO alone
accepts that; the block does not.

**The trial index is not renumbered by the tutorial footing.** Trial 1 of the 70-footing and trial 1
of the 63-footing would otherwise be two different questions with the same name, and a provenance
field that means two things is worse than none.

## What this does not leave behind

No sample is read, no epoch is cut, nothing is filtered and nothing is rejected. `#58` still carries
the reading of BrainVision samples, `#60` cuts the windows and completes `RF-9`'s provenance, `#61`
is the filter and its phase, `#62` counts dropped samples per window and `#63` refuses the leaky fit.
`Q-007` stays open and this layer still rejects nothing, which is the condition under which the epic
may run at all.
