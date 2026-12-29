---
date: 2026-12-29
type: decision
refs: [Q-019, Q-004, Q-018, C-1, RF-15, PRD-002, DS-003, "#160", "#153"]
---

# `Q-019` is opened, not closed, and it is the first question here raised by a reading looking for something else

The owner chose **option 2 of issue `#160`** on 2026-12-29: the finding becomes a question in
[`open-questions.md`](../../science/open-questions.md) rather than a `wontfix` or an immediate
measurement. `Q-019` is therefore **open**, which is the point of it — this entry records an opening
and not an answer.

## What the question is

**Does the referent's unit heuristic put `DS-003`'s participants on two different scales, and does
that reach `C-1`?**

Issue `#153` went to `analysis_pipeline/stage2_preprocess.py` to answer something else — whether it
subtracts the channel mean before filtering, which it does not — and found on the way that
`ensure_eeg_data_in_volts` (line 383, from `eeg_units.py`) is not the no-op it resembles. It infers
*volts or microvolts* **from the data itself** and multiplies the recording by `1e-6` when a
percentile of the median-centred amplitude exceeds `1e-2 V`.

Measured on the real copy, all 18 recordings, with the program and its unedited output in
[`2026-12-29T1251-stage2-read-with-a-digest.md`](2026-12-29T1251-stage2-read-with-a-digest.md) §6:
that percentile runs **0.005917488 to 0.079086600 V** against a **1e-2 V** threshold, so **15
participants are rescaled by 1e-6 and 3 are returned unchanged** — `sub-011`, `sub-014`, `sub-020`.
**Two distinct scale factors inside one dataset.**

## Why it is a question and not a note, which is the whole of the decision

The finding was already written down, with its digests and its program, in a merged logbook entry.
Filing it as a question costs something and had to earn it. **It earns it through `Q-004`.**

`Q-004` closed earlier the same day making the published **0.269** one of the **three floors** every
result of this project must carry, *with its protocol*. **A floor is a claim about what a number
means.** If that number was computed over features differing by 10¹² between two groups of the same
18 participants, then what the floor measures is **in question** — not shown to be wrong, and *not
established either*. `Q-004` did not weigh it because nobody had read the file when it closed.

So the sequence matters and is worth stating plainly: the question exists because a floor was adopted
in the morning and a reading in the afternoon found something the floor's adoption had not
considered. **Neither is a mistake**; the second is what reading first-hand is for.

## What was rejected, and why

**`wontfix`** was the cheapest and was defensible: nothing in `src/` computes a metric, so no number
of ours moves either way. It was declined because *nothing waits on it today* is an argument about
timing and not about truth, and the floor will be used before anybody re-reads a logbook entry.

**Measuring it now** — reading `stage5` and `stage6` first-hand — is **option A inside `Q-019`** and
remains the agent's recommendation. It was not done today because the owner's instruction was to
open the question, and because opening it is what fixes the ordering problem: a question is read
before `Q-004`'s floor is used, and a logbook entry is not.

## What `Q-019` carries

Its two settling tests are specific enough to answer, which is the file's own standard — *a question
with no answerable test is an opinion*:

1. **Which features the published model consumed.** Only relative features, ratios and normalised
   quantities → the factor cancels and this closes on a measurement, changing nothing. Any
   scale-carrying feature → it does not.
2. **Whether anything downstream re-standardises per participant**, which would absorb a constant
   factor — and would itself be worth recording, since `Q-012` is about exactly that operation on our
   side.

Four options with verdicts, the recommendation on **A**: read `stage5` and `stage6` with digests, the
procedure already proven twice. **B** leaves it open and unmeasured, **C** would drop the 0.269 as a
floor (an over-correction on an inference, and it would reopen `Q-004`), **D** would reproduce the
referent's run (decisive, disproportionate, and its dependencies are unpinned). **No code changes
under any of the four.**

## Observation and inference, kept apart in the question itself

*Observation:* the referent applies a per-participant, data-dependent 10⁶ scale factor to 15 of 18
participants and not to the other 3. *Inference, and only that:* a heuristic written to catch a
mislabelled unit appears to be tripped by drift, in which case the referent's **absolute** band power
(`eeg_abs_*`, V² under `RF-15`'s `scaling="density"`) differs by 10¹² between those groups while its
relative, ratio and normalised features do not. **`Q-019` states which is which and does not resolve
the second.**

## What this changed, and what it did not

- `open-questions.md` carries `Q-019`, and **`Next free identifier` moves from `Q-019` to `Q-020`** —
  the line the file itself records having got wrong once before, on 2026-12-11.
- `docs/README.md`'s count moves from **fifteen of eighteen** to **fifteen of nineteen** in a dated
  correction, the four remaining being `Q-006`, `Q-008`, `Q-016` and `Q-019`. **The numerator does not
  move**: a question was opened, not closed.
- Issue `#160` **closes when the pull request carrying this entry merges** — it says `Closes #160`,
  and the issue's own *what closing this looks like* named a question in `open-questions.md` as one of
  three ways. It is still open as this is written, which is the accurate state and not a formality:
  the owner has not merged yet.
- **`CLAUDE.md` is untouched.** It carries no count of questions and names `Q-016` as the open one by
  way of example; adding `Q-019` would cost bytes against an 8,000-byte ceiling a test enforces, and
  what comes out to make room is the owner's call and not this entry's.
- **No requirement, no criterion, no figure and no line of `src/`.** `PRD-002` stays `done`,
  `PRD-003` stays `done`, `Q-004` is **not** reopened and the 0.269 is **not** withdrawn — it is
  reported with its protocol, as `Q-004` already requires, and `Q-019` is now part of that protocol.
