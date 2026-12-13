---
date: 2026-12-13
type: milestone
refs: [PRD-002, RF-5, RF-8, RF-9, RF-10, RNF-1, RNF-6, CA-4, CA-10, Q-011, Q-015, ADR-0006]
---

# Story `#60`: the first segment of signal, and the sample where two correct windows meet

`src/neuroprofile/signal/` exists. The package the architecture had carried as `planned` since the
first day now holds one module, `windows.py`, and the repository can produce **an epoch**: the
1,500 samples of one trial's calc window, with everything needed to say what they are.

Measured on the real copy, all 18 participants, every byte read: **1,260 epochs, every one of them
exactly 1,500 samples**, and a reference of **15,000 samples for seventeen participants and 14,999
for `sub-003`**, which is `Q-015` arriving in code three hours after the owner closed it.

## The convention, and why it was not a question for the owner

I was going to put the sampling convention to the owner, because `CA-10` left it to this story.
Then I measured it and there was nothing to choose. A window `[a, b)` in seconds becomes the samples
whose instant falls inside it — `ceil(a·rate)` to `ceil(b·rate)` — and because six seconds is a
whole number of sample periods at 250 Hz, **all 1,260 real windows come to 1,500 samples under that
rule**, with no variation for any rounding rule to fix.

What remained was a one-sample offset, and that was already decided: the exact rule is the only one
under which *"a reference window and a labelled window share no sample"* is decidable, because two
adjacent half-open windows under it can never share an index. It is also the convention `Q-015` was
measured in. Choosing differently would have left this morning's record describing a different rule
from the code, so the decision was `Q-015`'s and not mine.

Every span therefore carries three things: the seconds it was **asked** for, the samples it
**became**, and the drift between them — up to one sample period, 4 ms here. *A window reported in
seconds it does not occupy is a measurement nobody can check.*

What the referent does is **not** claimed. Its configuration declares `window_mode: calc_fixed` and
`fixed_window_s: 6.0`; its slicing code was not read. The agreement asserted here is with `DS-003`'s
published seconds, not with anybody's implementation.

## The baseline cannot be a class, because the field does not exist

`Q-011` decided the baseline is a reference and not a condition, and `PRD-001`'s `CA-4` already
refuses `baseline` as a *value* of the label. One layer up the same decision is kept a cheaper way:
`Reference` has **no `band`, no `label`, no `condition` field at all**. Not unset — absent. The
baseline cannot be appended to a list of labelled epochs by accident, because there is nothing to
append it as. *The cheapest way to keep a decision is to make the alternative unrepresentable.*

## A test that passed when it should have failed

`CA-4`'s plausible wrong answer is stretching the reference to the first trial, 66 s instead of 60.
Broken that way, the test **passed** — and the reason is worth keeping. A 66 s reference now runs
into the first trial's calc window, so `RF-10` truncated its tail back off the trial and handed back
**exactly 15,000 samples**. One requirement had silently repaired another's violation, and a test
that only counted samples could not see it.

The test now asserts the window **asked** for before the samples it became, and the mutation fails
where it should: `assert 76.0 == 70.0 ± 7.0e-05`. Two correct requirements can mask each other, and
the only reason this surfaced is that `CLAUDE.md` makes every refusal be *seen* to fail.

## What it refuses, and what it does not

`RF-8`'s remaining halves: a window that would begin before the recording does, or end after it
ends, refused with its reason rather than silently shortened — *a shortened window is a different
measurement wearing the same label*. And one refusal that `RF-10` implies and nobody had written
down: a labelled window strictly **inside** the reference would leave a hole in it, and a window
with a hole in the middle is not a window. `RF-10` shortens an end; it does not patch a gap. No
participant of `DS-003` does this, and if one ever does the recording needs a human.

Nothing is rejected on quality — `Q-007` is open and that is `#62`'s and the owner's. Nothing is
resampled. Nothing is filtered: provenance says `filter_parameters: None`, and **`None` means
unfiltered, not unknown**, which is a true statement an epoch makes about itself until `#61` fills
it in.

## Seen to fail before merge

| Broken to | Output |
| --- | --- |
| stretch the reference to the first trial (`CA-4`) | `assert 76.0 == 70.0 ± 7.0e-05` |
| shift every window one sample (`CA-10`'s convention) | `assert 17501 == 17500` |
| give the manifest version a default (`RF-9`) | `assert '' is <dataclasses._MISSING_TYPE …>` |
| give the reference a band (`CA-4`, one layer up) | `a Reference can carry a class: {'band'}` |
| skip the `RF-10` truncation | `assert False … truncation=None).was_truncated` |

## On the real copy

```text
samples per calc window, over every participant: [1500]
reference sizes: [14999, 15000]
truncations declared:
  sub-003: truncated by 1 of 15000 samples to share none with trial 1
```

`sub-008`, the other participant whose windows meet in seconds, shares **no sample** and is not
truncated — which is exactly why `Q-015` was decided in samples and not in seconds. A rule in
seconds would have shortened that participant's reference to remove nothing.
