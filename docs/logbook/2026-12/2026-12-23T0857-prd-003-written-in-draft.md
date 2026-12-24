---
date: 2026-12-23
type: decision
refs: [PRD-003, Q-005, Q-007, Q-012, Q-014, ADR-0006]
---

# `PRD-003` is written, in `draft`: the layer where three closures stop being documentation

`Q-007` and `Q-014` closed on 2026-12-22, and each closure ends with the same sentence in different words:
*this is documentation, and documentation is not enforcement*. `Q-012` has carried the same debt
since 2026-12-11 for its unfinished half. All three fall due in the **first layer that computes a
number**, and that layer had no PRD. It has one now, in `draft`, with `epic: null` and no story cut.

**Nothing else was written.** No code, no epic, no story, and the PRD was **not** moved to `ready`:
that is [`workflow.md`](../../process/workflow.md) step 3 and the owner's alone, as it was for
`PRD-001` on 2026-12-10 and `PRD-002` on 2026-12-11.

## What the three closures became

Requirements, not prose — which is the whole point of the exercise, and the shape `Q-014`'s own
obligation 3 asked for:

| Closure | Where it lives in `PRD-003` |
| --- | --- |
| `Q-014`, option D — five frequency bands, each figure carrying its **measured** attenuation | `RF-2` to `RF-5`, `CA-1`, `CA-2`, `CA-3` |
| `Q-007`, option B — `dropped > 35` **or** `RMS > 100 µV`, identically for every condition, reported per difficulty band | `RF-6`, `RF-7`, `RF-8`, `CA-4`, `CA-5` |
| `Q-012` — the footing is the fixation window, and a fit over labelled trials is refused | `RF-9`, `RF-10`, `CA-6` |

Three details the requirements had to pin down, because each is a way a correct-looking rule
produces the wrong set:

1. **The RMS is computed on the filtered signal**, over the 19 EEG channels together, with the
   expression the evidence `Q-007` closed on used —
   `float(np.sqrt(np.mean(epoch.data.astype(np.float64) ** 2))) * 1e6`, from
   `2026-12-13T2144-q-007-asymmetry-measured.md`. On unfiltered samples the same threshold rejects
   a different set and the **13 of 1,260** does not reproduce.
2. **The dropped count is `PRD-002`'s and is not recounted** — its `RF-6` intersection, in samples,
   under the same half-open rule. Recounting it here would be two denominators wearing one name.
3. **The attenuation is stated at both edges of a frequency band.** One number hides which end is
   missing: `delta` is 0.02 % at 1 Hz and 98.79 % at 4 Hz, and a clean band carries its figures too,
   because an absent caveat and a caveat of zero read identically.

## What reading `MEASURED_RESPONSE` turned up, and it is a requirement rather than a surprise

`signal/filters.py` holds the measured response at **seven** frequencies — 1, 2, 4, 10, 20, 40 and
50 Hz. `RF-2`'s five frequency bands have **ten edges**, and **three frequencies are absent: 8, 13
and 30 Hz**. Counted in bands, which is the count that sizes the work: **six of the ten edges** and
**four of the five bands** — `theta`, `alpha`, `beta` and `highbeta`. **Only `delta` can state both
of its edges today.**

```bash
sed -n '/^MEASURED_RESPONSE/,/^}/p' src/neuroprofile/signal/filters.py
```

So `RF-4` says what happens: they are **measured with story `#61`'s own command and added to that
table**, never interpolated between two measured points and never computed from the analytic
response. That arithmetic has already been wrong twice — `Q-013` recorded 1.5 % at 1 Hz and 20.8 %
at 50 Hz for a lone third-order stage, against 1.25 % and 14.25 % measured — and `CA-2` is written
against those two figures by name, so the wrong method fails a test rather than being noticed.

## What was deliberately left to the owner

Four decisions, in §8, each with labelled options and a recommendation, listed **in the order they
have to be answered** and explicitly not sent as one message (`workflow.md`: *a message carrying
five questions receives one answer and four assumptions*):

- **A — the estimator and its parameters.** Recommended: adopt the referent's, as `Q-010`, `Q-013`
  and `Q-007` each did — **with its precondition stated as a limit**, because
  `stage4_extract_features.py`'s PSD code **has not been read here**. This repository has recorded
  that file only for what it does with the baseline window and for the band definitions it declares.
  `PRD-002` §8 once stated a conclusion about `stage2` more strongly than its evidence allowed; the
  recommendation is written so that the same thing cannot happen about `stage4`.
- **B — per channel or per ROI.** 95 features an epoch against the referent's ROI aggregation.
- **C — the operator against the footing.** `Q-012` decided *what* the footing is and never the
  operator; ratio, log-ratio, difference and z-score are different quantities, and the reference
  window carries 1,207 dropped samples across the 18. No option is recommended before A is read.
- **D — MNE, `scipy` or neither.** `ADR-0006` reserves this to this PRD, and a **third MNE call
  site is an amendment to that ADR and the owner's**. Recommended: decide after A, since the whole
  argument for matching the referent's application rather than its parameters is `ADR-0006`'s own.

## The question this PRD raises and does not answer

**Does `Q-007`'s rule reach the fixation reference window?** It is written **per epoch**, and the
reference is not an epoch — no band, no label, by construction. It is also not pristine: **1,207
dropped samples across the 18 reference windows**, from `Q-007`'s own evidence, and **its RMS has
never been measured here**. The literal reading is that the rule does not reach it, which is what
`RF-6` implements, and the consequence is that **a participant with a bad footing keeps every
feature, each divided by that footing**.

Recommended, on the precedent `Q-016` set on 2026-12-13: **give the reading a number** in
`open-questions.md` rather than decide it inside a PRD. That file was not touched here, because this
task was to write one document.

> ***And it was numbered the same day.*** The owner opened it as **`Q-017`** on 2026-12-23, with
> five options and no recommendation — the RMS of a reference window has never been measured here,
> so three of the five have no price on them and *what would settle it* starts with measuring it.
> This PRD is unchanged: `RF-6` still applies the literal reading and now cites the question by
> number, and §7's table carries it. The question lives on the pull request that closed `Q-007` and
> `Q-014`, which merges first.

## Why `Q-005` does not block it

`Q-005` (which metric, and how uncertainty is expressed) is open and **bounds** this PRD instead of
blocking it. Everything it governs attaches to a number about how well a model does; a band power is
a measurement of a signal. §3 excludes every metric, model, split and result, which is the same
condition under which `PRD-001` and `PRD-002` shipped with `Q-007` open: *the layer does not do the
thing the open question governs.* The bound is written as a rule — the moment an output of this
layer feeds a classifier, `Q-005` blocks that work and `Q-004` blocks interpreting its result.
`Q-004` is open on the same footing and for the same reason.

## One thing a reader of `main` should know

The two closures this PRD is built on are in **pull request `#108`**, which is open and not merged.
Until it is, `Q-007` and `Q-014` read `open` on `main` and this document cites text that is not yet
there. **`#108` merges first**; nothing here changes if it does, and nothing here should be read as
closing anything on its own.
