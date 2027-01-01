# Validation protocol

- **Status:** accepted
- **Date:** 2026-12-08
- **Accepted 2026-12-08** by the owner. From here the three rules are in force: every reported
  metric names its claim, and a number produced by a split that does not license its claim is not
  reported.

Answers `Q-003`, which closed on acceptance. The canon reserves the validation methodology, the
splits and the leakage rules to the owner; writing this down was an agent's job, deciding it was
not.

Unlike an ADR this file is expected to change — a rule per new claim, a row per new dataset. What
may **not** change quietly is the floor: C-1 is the minimum for anything to be reported at all, and
relaxing it is a decision for the owner with a dated note here, not an edit.

## Why this is a document and not an ADR

`Q-003` asks for "a written split policy in a validation protocol document", and the shape fits:
this file gains a rule whenever a claim or a dataset is added, while an accepted ADR is immutable.
The decisions *behind* it are elsewhere and are not restated here — `CLAUDE.md` reserves the
methodology to the owner, and the specification's section 7 names the claims.

## The rule that comes before the rules

**A metric without a named claim is not a result.** Every reported number carries three things or it
is not reported:

1. the claim it supports, from the table below;
2. the split that licenses that claim;
3. the `ops/runs/` row of the run that produced it (ADR-0004, point 8).

This is `CLAUDE.md`'s "nothing is invented" applied to evaluation. A bare accuracy figure is not a
weaker result than a labelled one; it is not a result.

## The three claims

The specification's section 7 requires leakage prevention *"especialmente entre sesiones y
participantes"* and generalisation *"entre personas y dispositivos"*. All three claims below are
therefore in scope by the owner's own statement, and each needs its own rule and its own number.
They are not alternatives.

### C-1 — Unseen participant

> *The model works on a person it has never seen.*

- **Unit that may not cross the split:** the participant.
- **Rule:** no epoch, trial or segment from a test participant appears in training — and **nothing
  fitted on the training side may have seen them either.** Normalisers, ICA decompositions,
  channel-rejection decisions, feature scalers and any hyperparameter chosen by looking at scores
  all count. Fitting a scaler on the whole dataset leaks without a single epoch crossing over.
- **Protocol:** leave-one-participant-out at or below about twenty participants, where a single
  split is a lottery; grouped *k*-fold above that, with the seed recorded.
- **Reporting:** the per-participant scores, their **median** and their **interquartile range**;
  a percentile bootstrap over participants where a single interval is wanted. Never a bare mean,
  never a mean with a symmetric interval, and never a figure without the split that produced it.
  **The primary metric is balanced accuracy.** *Decided by the owner on 2026-12-29, closing
  `Q-005`, which this line pointed at while it was open.* Every result also carries `Q-004`'s
  **three floors** — chance and majority class, a single frozen band-power feature, and the
  published group-holdout figure with its protocol. ***Qualified the same day:*** *the third floor's
  protocol now includes* `Q-019` — *the referent rescales* **15 of `DS-003`'s 18 participants by
  1e-6 and leaves 3 unchanged**, *its model consumes the scale-carrying features, and nothing
  re-standardises per participant. The floor stands; it is cited with that question.* ***Corrected
  2026-12-30***: *that question* **closed** *on 2026-12-29 and this line still called it open — and
  the qualification itself is now the weaker of two. The referent's pipeline targets* `ds007262`
  **v1.0.6**; *this project holds* **v1.1.0**, *verified by* `sha256` *against the dataset's own
  annex keys. The dataset's* `CHANGES` *records that in* **v1.0.6 and earlier the EEG channels were
  inadvertently scaled by 10⁶ and were not true microvolts**, *corrected in v1.1.0, with* **"anyone
  who used EEG amplitudes from an earlier version should re-download"**. *So the third floor is a
  figure computed on a version of the dataset its maintainers have since corrected. The floor still
  stands and is still cited with* `Q-019`, *which now carries both facts.* ***Amended 2027-01-01 by
  the owner: the third floor's figure is* **0.201**, *not 0.269.* The publication's scenario table
  was read first-hand that day and the 0.269 turned out to be a mean across **five class scenarios**
  — 8, 7, 7, 4 and 3 classes, every one carrying a `baseline` class — **and across four modalities**,
  two of them unread by this project. Floor 3 for `DS-003` is now the per-cell figure at the nearest
  cardinality: **0.201 balanced accuracy, EEG alone, group-holdout (leave-two-participants-out × 5),
  a seven-class scenario including a `baseline` class with one band dropped, the best of eleven
  models with per-fold inner selection, 13 of 18 participants, 153 features, 6 s windows** — read
  from two cells that agree, `omit_easiest` and `omit_hardest` — **cited with that protocol and with
  `Q-019`**, which is unchanged because it is the same run on the same release. *Two costs travel
  with it and are not smoothed over:* **0.201 is a maximum over eleven models and ours is one frozen
  model**, and **no scenario matches a seven-class problem without a baseline class**, which is what
  `Q-011` leaves this project with. The floor is the nearest honest number, not an equivalent one.
  The decision and the three candidates are in [`open-questions.md`](open-questions.md)'s `Q-004`.
- **Available in:** [DS-001](datasets/DS-001-cognitive-overload-and-rest.md) (124),
  [DS-002](datasets/DS-002-neuroergonomic-2021.md) (15, so leave-one-out),
  [DS-003](datasets/DS-003-arithmetic-8-level.md) (18).

**Added 2026-12-11, on the owner's decision closing `Q-012`.** The rule above forbids a
*training-side* fit that has seen the test participant. It says nothing about the opposite shape — a
transform fitted **per participant on that participant's own data**, which every held-out
participant also gets. That shape is not what the rule above forbids, and it is **not unconditionally
allowed either**:

> **A per-participant transform may be fitted on a held-out participant's own data only when the
> segment it is fitted on carries no condition.** If that segment contains labelled trials, the
> transform has seen the fold's class distribution, and it is forbidden until this protocol says
> otherwise with its own rule.

Applied to `DS-003`, which is the only dataset on disk:

| Fitted on | Carries a condition? | Status |
| --- | --- | --- |
| The 60 s fixation, `[onset(started_tutorial_artihmetic), +60 s)` | **No** — no trial, no band, no label is inside it | **allowed**, and it is `Q-012`'s primary choice |
| That participant's own labelled trials (a per-participant z-score) | **Yes** | **forbidden for now.** Deferred by `Q-012`, admissible only with a rule of its own here |
| The reference pipeline's window, `[first started_arithmetic − 60 s, …)` | **Yes** — measured: 40.25 – 58.28 s of tutorial trials, in 18 of 18 | **never**, and not because of leakage: it is simply not rest |

***Asserted since 2026-12-13 by story `#63`.*** It was prose when it was written, and that is what
*The part that makes it real* below recorded. `normalisation_violations` in
`../../src/neuroprofile/validation.py` now judges a declaration of what a per-participant transform
was fitted on, and `../../src/neuroprofile/signal/normalisation.py` refuses to hand over the samples
of a labelled trial to a fit.

> ***The refusal now stands in front of something — 2026-12-27, story `#121`.*** Until today nothing
> in this repository divided anything by a footing, so `#63`'s refusal guarded a door with no room
> behind it; `PRD-002`'s `CA-5` said as much. `signal/features.py` is that room: it computes
> `PRD-003`'s `RF-17`, `log10(power / footing)` for the same band and the same channel or region,
> and it asks `normalisation_violations` about the footing's own declaration before it divides
> anything. A footing from another window is now refused **twice** — once in this layer's words,
> naming `RF-9` and `CA-6`, and once by the checker, which faults the marker in the declaration —
> and the second lock was seen holding with the first removed. **What was allowed and what was
> forbidden above has not changed**, and neither has the limit below: nothing prevents somebody
> concatenating epoch arrays by hand.

This is the floor. Nothing below it is reported at all.

### C-2 — Unseen session

> *The model works on that person on another day, with the cap replaced.*

- **Unit that may not cross the split:** the session, within the participant. The participant
  **may** appear on both sides; that is the design, not a leak.
- **Rule:** no epoch from a test session appears in training, nor in anything fitted on training.
- **Precondition:** at least two sessions per participant, **counted in the files**. Satisfied for
  `DS-002` on 2026-12-08: all 15 participants hold exactly `ses-1` and `ses-2`, counted by listing
  the subject directories, not by reading a summary.
- **Available in:** `DS-002` only. **`DS-003` has one session per participant, so this claim is
  unavailable there** — and its absence is stated, never approximated by a within-session split.
- **Two sessions is the minimum resolution this claim can have**, and it has two consequences that
  must both be honoured:
  1. The protocol is **leave-one-session-out, which with two sessions is exactly two folds**. There
     is no third fold to average away a bad one.
  2. **Both directions are reported.** Training on `ses-1` and testing on `ses-2` asks whether the
     model survives a later day; the reverse asks whether it survives an earlier one. With two
     sessions these are different numbers and reporting only the favourable one would be a choice
     disguised as a protocol.

This is the claim the product's own promise rests on. A cognitive profile that evolves over time is
a claim about sessions, not about participants.

### C-3 — Unseen device

> *The model works on different hardware.*

- **Unit that may not cross the split:** the device.
- **Rule:** train on one dataset's hardware, test on another's. **No single candidate supports this
  claim**: it exists only between datasets — 64-channel Brain Products, 62-channel ActiCHamp at
  500 Hz, 19-channel mobile at 250 Hz.
- **Preconditions, both documented in the run's record:** the channel intersection used, and the
  re-referencing applied. `DS-002` is referenced to Fpz and `DS-003` to linked ears; comparing them
  without saying so compares two different quantities.
- **Honest limit:** a failure here can be the hardware, the montage, the reference, the population,
  the task or the label definition. **This claim is weak by construction and is reported as weak.**
  It answers "did it transfer", never "why it did not".

## What is never reported as a result

- **A random split over epochs.** It licenses only "the model works on more data from the same
  people, the same day, the same cap". The project does not report that number, because the number
  itself is not wrong — the sentence people read into it is.
- **A single dataset.** The specification is explicit: *"un resultado de alta precisión sobre un
  único dataset no será suficiente para considerar validado el modelo"*. One dataset yields a
  result. Validation needs more than one.
- **A mean without its dispersion**, for any claim (`Q-005`) — and since that question closed on
  2026-12-29, not a mean at all: the per-participant scores, their median and their interquartile
  range.

## What a rejection obliges

**Added 2026-12-22, on the owner's decision closing `Q-007`.** That question closed with option B:
an epoch is rejected if **more than 35 of its samples are dropped** or if its **RMS over the 19 EEG
channels exceeds 100 µV**, applied identically to every condition. The decision, what each number
is, what it costs on `DS-003` and the three alternatives that were live are in
[`open-questions.md`](open-questions.md). What belongs **here** is the half of it that is a
reporting rule, because this is the file that says what a reported number must carry:

> **A metric computed on a set that anything was rejected from carries the proportion rejected per
> condition.** Not the total, and not a sentence saying that fixed criteria were applied: the
> proportion **per class**, so that an asymmetry is visible without anybody being asked to trust
> that there is none.

Three things it means, stated so they are not read as narrower than they are:

- **It holds whatever the criteria are.** The rule is written over *rejection*, not over `Q-007`'s
  two thresholds. A criterion added later, or a repair, is covered the day it is added.
- **Zero is reported as zero.** A layer that rejects nothing says so with a number, which is what
  lets `PRD-001` and `PRD-002` be checked rather than believed.
- **It is a reporting rule and not a floor.** `C-1` stays the floor. A result that publishes its
  rejection proportions and crosses a split it does not license is still not a result.

Measured on `DS-003`, the only dataset on disk, and recorded here so the rule arrives with its cost:
the two criteria together reject **13 trials of 1,260 — 1.03 %** — spread 3, 2, 2, 2, 2, 2, 0 from
the easiest difficulty band to the hardest, in six participants. **No participant is rejected**:
`Q-007` adopted no participant-level criterion, and the referent's own has never been measured here.

**The rule is written per epoch, and the reference window is not an epoch.** Whether the same two
thresholds reach the window every per-participant feature is divided by was
[`Q-017`](open-questions.md), raised 2026-12-23 and **closed the same day by the owner with option
D**, on the measurement of its eighteen footings. The reference window **is** judged, and on its own
terms:

> **Above 100 µV RMS over the 19 EEG channels, or above 350 dropped samples of 15,000**, a
> reference window fails. The amplitude threshold is `Q-007`'s, transferred unchanged because RMS
> does not grow with the window; the dropped-sample threshold is `Q-007`'s 35 of 1,500 **rescaled**
> to the same 2.3 %, because a count does. A participant whose reference window fails falls back to
> `Q-012`'s floor — **no per-participant normalisation, named per participant beside the figure** —
> and is **not excluded**.

Measured on `DS-003` and recorded here so this criterion also arrives with its cost: **it rejects no
participant.** The worst footing carries 1.053 % dropped against the 2.3 % limit, and the loudest is
50.57 µV against 100 — both under half. The proportion rule above covers it the day a layer carries
it; today it covers epochs only, because **nothing yet applies this**.

> ***Applied 2026-12-27 by story [`#118`](https://github.com/Alimander73/NeuroProfile/issues/118).***
> The sentence above was true for five days and is kept as it was written, because *why* it said so
> is the useful part: a reporting rule with nothing to report on is a rule nobody can check.
> `src/neuroprofile/signal/rejection.py` now carries both halves — `REJECTION` holds `Q-007`'s two
> thresholds and `Q-017`'s translation of them in one constant, and the proportion rejected
> **travels with the surviving epochs** rather than being computable from them on request, per
> difficulty band, zero as zero, each criterion counted apart with its provenance, and the trial set
> named. A failed reference window drops its participant to `Q-012`'s floor, **named**, and excludes
> nobody. `PRD-002` still rejects nothing, which a test asserts. What is **not** done here is
> `CA-9`: the 13 of 1,260 has not been reproduced against the real copy by this code, and that
> reproduction is the owner's.

> ***Reproduced 2026-12-27, and `CA-9` is ticked.*** The last sentence above is no longer what is
> missing. The owner ran the layer against the real copy and read the **13 of 1,260** with its
> spread **3, 2, 2, 2, 2, 2, 0** across six participants; an agent's run from a different checkout
> hours earlier read the same figures, so the reproduction exists **twice and by two hands**. The
> reporting rule this section states did not change, and nothing here is a new measurement: the
> command is quoted whole in
> `docs/logbook/2026-12/2026-12-27T1728-the-ca-9-walk-and-what-it-found.md`.

## What a band-power figure obliges

**Added 2026-12-22, on the owner's decision closing `Q-014`.** The filter is `Q-013`'s, 2-40 Hz
zero-phase, and two of the five bands the comparable pipeline computes straddle its own rolloff. The
owner took option **D**: all five bands are computed, and **each band-power feature carries the
measured attenuation of its own band under the filter that produced it**, so that an omitted caveat
is detectable instead of merely reprehensible. What belongs here is the reporting half:

> **A reported band-power figure carries the attenuation of its band under the filter that produced
> it.** Measured, not computed from the nominal parameters — that arithmetic has been wrong twice —
> and beside the figure, not in a footnote somewhere else.

Under `RF-7`'s zero-phase application, measured by story `#61` on 2026-12-13: `theta`, `alpha` and
`beta` are clean; **`delta` (1-4 Hz) retains 0.02 % of the power at 1 Hz**, which makes a feature
labelled 1-4 Hz a measurement of 2-4 Hz; **`highbeta` (30-40 Hz) ends on a -6 dB edge**, 25.00 % at
40 Hz, with residual 50 Hz mains at 2.03 % just beyond it.

**So no result on `delta` or `highbeta` is evidence about the brain on this signal**, and that
sentence travels with any such figure. Nothing in this repository computes a feature yet, so this is
a rule waiting for its first number rather than one being kept.

> ***Kept from 2026-12-27 by story [`#120`](https://github.com/Alimander73/NeuroProfile/issues/120)***,
> and one sentence above needs a correction it cannot make to itself. The rule is now kept by
> construction: every figure `src/neuroprofile/signal/bands.py` emits carries the measured
> attenuation of its own band **at both edges**, a figure cannot be built without one, and a clean
> band carries its zeros written out.
>
> **The paragraph above says `theta`, `alpha` and `beta` are clean, and that was measured on seven
> frequencies of which three band edges were missing.** With 8, 13 and 30 Hz measured on 2026-12-27
> by story `#61`'s own command, **`alpha` alone is clean at both of its edges**: `theta`'s lower edge
> is `delta`'s upper, **1.21 %** attenuated at 4 Hz, and **`beta`'s upper edge loses 18.28 % of the
> power at 30 Hz**, where 81.72 % survives. The sentence is left standing as the dated reading it
> was, and this is the figure that replaces it.
>
> **What a table must therefore say about `beta` was the owner's**, not an agent's: the sentence
> this protocol requires names `delta` and `highbeta`, `Q-014`'s closure permits no claim about
> those two and says nothing about a third, and widening it is a decision about what a result may
> claim. It was put to him on `#120`'s pull request with three options and a recommendation, and
> **he answered the same day with option A: the sentence above stays as it is, and `beta` is not
> named in it.** The reasons are with the decision, in `Q-014`.
>
> **So the rule this protocol writes is unchanged**, and what changed is only that the figure under
> it is measured at all ten band edges rather than seven. A `beta` figure carries 18.28 % at 30 Hz
> whichever way the sentence reads, which is why the sentence did not have to grow: `beta` keeps 17
> of its 34 bins under 1 % attenuation and loses 16.29 % on its highest, against `delta` losing
> three of six almost entirely and `highbeta` losing all twenty.

> ***Carried by a table from 2026-12-27, story [`#122`](https://github.com/Alimander73/NeuroProfile/issues/122).***
> The rule above says the sentence *travels with any such figure*, and until today it travelled on a
> **figure** — `bands.py`'s attenuation pair — while this file's own sentence about `delta` and
> `highbeta` travelled only here.
> [`src/neuroprofile/signal/provenance.py`](../../src/neuroprofile/signal/provenance.py) is where it
> stops being this file's: the sentence is a `Caveat` carried on **every reported row**, with each
> named band's measured pair read off that row's own figures, and a table that cannot state it is
> **refused** rather than published. What the two named bands are has not changed and was not an
> agent's to change — the list is a constant with option A's date on it and is deliberately not
> derived from the figures, which would have named `beta` and `theta`.
>
> **And the rejection half of this file now travels the same way.** *What a rejection obliges* above
> asks that a metric computed on a set anything was rejected from carry the proportion **per
> condition**; that proportion is now a caveat on every row too, per difficulty band, zero as zero,
> each criterion counted apart with its provenance and the trial set named — inherited from
> `RejectionReport` rather than restated, so the words a reader meets are the ones `#118` wrote.

## The part that makes it real

`../../src/neuroprofile/validation.py` executes the rules; `../../tests/test_validation.py` asserts
them. The prose above has never stopped a leak on its own.

The two halves are deliberately independent: `violations` reads a split and reports what is wrong
with it for a named claim, and never builds one; `leave_one_group_out` and `grouped_k_fold` build
splits and never judge them. The tests cross them, so a bug would have to exist identically in both
to pass. Every rule is asserted in both directions — a contaminated split must be refused, and a
legitimately permissive one (shared participants under C-2, shared participants under C-3) must be
allowed, because a checker that refuses everything is the one people switch off.

Degenerate input raises rather than returning something plausible: one participant, one fold, more
folds than units, an empty side. Each of those otherwise produces a figure that looks like a result.

**Written 2026-12-13, by stories `#60` and `#63`.** The per-participant normalisation rule added to
`C-1` above had no test, and it was recorded here as owed because this section is the one that
distinguishes a rule from a sentence. Both halves of it now fail:

- A baseline window derived from somewhere other than the fixation marker — `PRD-002`'s `CA-4`,
  asserted by story `#60`, including the plausible wrong answer of stretching it to the first trial.
- A per-participant transform fitted on labelled trials — `CA-5`, asserted by story `#63`.
  `normalisation_violations` here judges a **declaration** of what a transform was fitted on and
  never sees an array, which is what lets the rule hold with `data/raw/` absent; and
  `signal/normalisation.py` holds the samples and refuses to hand the wrong ones to a fit, naming
  `Q-012` so that whoever meets the refusal reads that the option is **deferred** rather than
  disliked. The two halves cross in a test, like `violations` and the splitters.

**What it does not do**, stated so that nobody reads more into it: nothing prevents somebody
concatenating epoch arrays by hand and fitting on those. The defence is the declaration, the refusal
on the named path and the assertion — not a sandbox.

**Open as [`Q-016`](open-questions.md#q-016--does-c-1s-per-participant-normalisation-rule-hold-under-c-2-and-c-3),
raised 2026-12-13 and given its number by the owner the same day.** The rule above is written under
`C-1`. This protocol says nothing about `C-2` or `C-3`, where the participant **may** legitimately
appear on both sides. The checker applies the same rule to all three — the strict direction — and
**that position is provisional**: it was an implementation's reading standing where a decision
belongs, and it stands only until a dataset that supports `C-2` is on disk and this protocol writes
the rule against files rather than against a hypothesis. Measured 2026-12-13: `DS-003` has **no
session level at all** in its 18 participants, so nothing can run under `C-2` today and the position
costs nothing while it waits.

## What this protocol does not cover yet

- ~~**The baseline** each result must beat (`Q-004`) and the metric and how uncertainty is
  expressed (`Q-005`).~~ **Both closed on 2026-12-29**, on the owner's option A in each: the three
  floors are in `Q-004`, the metric and the estimator are in `Q-005`, and `C-1`'s *Reporting* line
  above now states them instead of pointing at an open question. The sentence that stood here
  remains true of a split and is kept for it: *a split licenses a sentence; it does not say whether
  the number in it is any good.*
  *(What rejects a recording stood here until 2026-12-22, when `Q-007` closed; the reporting half of
  that decision is now the section **What a rejection obliges** above.)*
- **Dependence inside the training side.** Epochs adjacent in time are correlated even when no unit
  crosses the split. That inflates the *confidence* in a score rather than the score itself, so it
  belongs with `Q-005`, but it is written here so nobody reads C-1 as a guarantee of independence.
- **`DS-001`'s adaptive difficulty.** Its sequence length tracks each participant's own performance,
  so difficulty is confounded with ability. **No split repairs this**, because it is not leakage: it
  is a limit on what the label means. The datasheet carries it.
- **Label equivalence across datasets.** C-3 compares models trained on labels that are not the
  same quantity — `condition` in all three, but different conditions. `Q-002` governs that, and
  until it is settled a device-transfer number is a technical result, not a scientific one.
