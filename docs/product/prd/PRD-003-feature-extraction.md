---
id: PRD-003
status: done
priority: high
depends_on: [PRD-001, PRD-002]
epic: 116
---

# PRD-003 — Feature extraction: the first numbers this repository computes, each carrying what it may not claim

## 1. Problem

`PRD-002` delivers 1,260 epochs of 1,500 samples and 18 reference windows, filtered, labelled and
leak-free — and **not one number is computed from them**. Step 3 of the
[analysis cycle](../../architecture/overview.md) is `planned`, and so is everything after it.

**This is the layer where three obligations fall due at once**, which is why it is written before any
of its code exists. Each of the three was closed by the owner with the sentence *this is
documentation, and documentation is not enforcement* attached to it:

- **`Q-007`, closed 2026-12-22**, says what rejects an epoch — and says it *"is adopted on paper and
  applied nowhere"*, because `PRD-002` is `done` with `CA-6` intact and rejects nothing. The rule
  belongs to **the first layer that computes a number**, and that layer is this one.
- **`Q-014`, closed 2026-12-22**, says which frequency bands may be computed on a 2-40 Hz signal and
  what each band-power figure must carry — and says in terms that **`PRD-003` is not written by that
  closure**.
- **`Q-012`, closed 2026-12-11**, says what a per-participant feature is normalised against.
  `PRD-002` built the refusal and the footing; nothing has yet **normalised a feature**, because no
  feature exists.

Three closures, three obligations, and a pattern this repository has already paid for twice: a rule
that lives in prose is a rule nobody can check. `RF-7` made the filter parameters *not an argument
any caller passes*; story `#63` made the forbidden normalisation a *refusal* rather than a
recommendation; `Q-015`'s option E beat option A because it was checkable over the output. This PRD
exists to apply that same shape to the three rules above **in the layer where breaking them would
first produce a plausible number**.

The reader served is the one decided on 2026-12-09, the researcher exploring datasets, one step
further on again: from *what can legitimately be cut out of this dataset* to *what can legitimately
be computed from it, and what the figure may not be read as saying*.

**A collision of words this document keeps apart everywhere, because the code already carries
both.** A **difficulty band** is `DS-003`'s `difficulty_range` — seven of them, 180 trials each, and
it is what `Epoch.band` holds in `signal/windows.py`. A **frequency band** is `delta`, `theta`,
`alpha`, `beta` or `highbeta`. Neither is ever written here as a bare *band*. The third collision
`PRD-002` inherited still applies: `Q-004`'s **baseline** is a trivial score to beat, `DS-003`'s is
a rest condition, and this document means the second one.

## 2. Outcome

From the epochs `PRD-002` emits, without inventing a parameter and without deciding a question that
is the owner's:

1. **A band-power feature exists**, over the referent's five frequency bands and no others, named as
   the referent names them (`Q-014`).
2. **Every band-power figure states the attenuation of its own frequency band** under the filter
   that produced its samples — measured, never computed — so a table that omits the caveat is
   **detectable** and not merely reprehensible (`Q-014`, option D).
3. **The rejection rule is applied**, identically to every condition, and the proportion rejected is
   reported **per difficulty band** (`Q-007`, option B, and
   [`validation-protocol.md`](../../science/validation-protocol.md)'s *What a rejection obliges*).
4. **A per-participant feature is normalised against the fixation reference and nothing else**, with
   the inadmissible fit refused where it is asked for rather than discouraged in prose (`Q-012`) —
   and **that reference is itself judged**, on its own terms, so the divisor is not the one quantity
   nobody looked at (`Q-017`).
5. **Every figure carries what it may not claim**: the label is nominal item difficulty (`Q-002`),
   and a `delta` or `highbeta` result on this signal is not evidence about the brain (`Q-014`).

The owner can tell whether it happened by running it against the real copy and reading five numbers
he already has from the evidence `Q-007` closed on: **1,260 epochs in**, **13 rejected** —
spread **3, 2, 2, 2, 2, 2, 0** from the easiest difficulty band to the hardest, in six
participants — **1,247 out**, **five frequency bands on each**, and **18 footings**, one per
participant.

## 3. Out of scope

Written so that nobody builds it by inference, and two of these are the reason this PRD could exist
while `Q-004` and `Q-005` were open. ***Both closed 2026-12-29***, *on the owner's option A in each;
the exclusions below are unchanged, because they were never conditional on the answers — only on
this layer producing no score:*

- **No metric, no model, no result.** Nothing here is trained, scored or compared against the
  published 0.269. `Q-005` (which metric, and how uncertainty is reported) and `Q-004` (the
  baseline to beat) are **closed since 2026-12-29**, and this layer produces no number that either
  one governs. A feature is not a metric; the moment a feature feeds a classifier, both questions
  **govern** that work — while they were open they blocked it — which is a later PRD and an
  experiment under [`workflow.md`](../../process/workflow.md)'s *Experiments are not stories*.
- **No split, no fold, no cross-validation.** `Q-003` is closed and `validation.py` already holds
  the splitters; this layer builds no split. It only has to leave one buildable, which is what
  `RF-11`'s provenance is for.
- **No artifact handling.** No ICA, no interpolation, no re-referencing, no channel repair.
  **Rejecting an epoch and repairing one are different things**, and `Q-007` decided only the first:
  its closure says so in terms. `PRD-002` §3's exclusion holds here unchanged and stays a choice
  rather than an absence (`ADR-0006`, Consequences).
- **No participant-level rejection.** `Q-007` adopted no participant criterion and the referent's
  stage-1 QC has **never been measured on `DS-003`**. `sub-008` keeps 69 of its 70 trials, and
  excluding it stays refused on `PRD-002` §8's reasoning. **`Q-017` kept it that way on
  2026-12-23**: a participant whose reference window fails `RF-14` falls back to the floor, **named
  per participant**, and exclusion — its option C — was discarded for `Q-007`'s own reason.
- **No change to `PRD-002`.** That layer is `done` and still rejects nothing: `RF-6` and `CA-6` are
  unchanged, and its per-window dropped counts are exactly what makes the rule here applicable. The
  rejection is **not** retrofitted into `signal/windows.py`.
- **No second dataset.** `DS-003` alone. `Q-007`'s thresholds were measured here and nowhere else,
  and its closure says so; `DS-004` gates ingestion from COG-BCI and belongs to its own PRD.
- **No second modality.** `ecg/` and `pupil/` are on disk and nothing reads them. A pupil-diameter
  feature is `Q-004`'s business.
- **No claim about what the RMS-by-difficulty gradient is.** `Q-007` recorded it as an observation —
  median RMS falls 36.54 → 30.72 µV from the easiest difficulty band to the hardest — and refused to
  interpret it. This layer makes band-resolved power computable, which is what separating the
  hypotheses would need, and **interprets nothing**.

## 4. Functional requirements

Each is traceable to the decision that created it. Numbers are never renumbered.

- **RF-1 — Features are computed from what `PRD-002` emits, through its types.** `Epochs`,
  `Epoch`, `Reference` and `Footing` in, features out. No path is built here, no file is opened, and
  `PRD-001`'s `CA-5` and `PRD-002`'s `RNF-1` both keep passing.
- **RF-2 — The five frequency bands are the referent's, named as the referent names them**
  (`Q-014`, option D): `delta` (1.0-4.0 Hz), `theta` (4.0-8.0 Hz), `alpha` (8.0-13.0 Hz), `beta`
  (13.0-30.0 Hz), `highbeta` (30.0-40.0 Hz). A band this list does not contain is **not computable**
  by the named path, because computing a band the referent does not define is a new question and not
  this one biting harder.
- **RF-3 — Every band-power figure carries the measured attenuation of its own frequency band under
  the filter that produced its samples** (`Q-014`, obligation 2). The figure is read from
  `MEASURED_RESPONSE` in [`src/neuroprofile/signal/filters.py`](../../../src/neuroprofile/signal/filters.py)
  — measured on 2026-12-13 by story `#61` with the command quoted in that story's logbook entry —
  and is **never computed from the nominal parameters**, because that arithmetic has been wrong
  twice: `Q-013` recorded 1.5 % at 1 Hz and 20.8 % at 50 Hz from the response of a lone third-order
  stage, and the measurement is 1.25 % and 14.25 % on one pass, 0.02 % and 2.03 % under the
  zero-phase application `RF-7` actually applies.

  **The attenuation of a frequency band is stated at both of its edges**, not as one number: `delta`
  is 0.02 % at 1 Hz and 98.79 % at 4 Hz, and a single figure hides which end of the band is missing.
  A band that is clean carries its figures too — **zero is reported as zero**, the same rule
  `validation-protocol.md` writes for rejection proportions, because an absent caveat and a caveat
  of zero are indistinguishable to a reader.
- **RF-4 — `MEASURED_RESPONSE` is extended by measurement, not by interpolation.** Read on
  2026-12-23, it holds seven frequencies — 1, 2, 4, 10, 20, 40 and 50 Hz — and **three of them are
  absent: 8, 13 and 30 Hz.** Counted the way `RF-3` asks, in **bands rather than in frequencies**,
  that is **six of the ten edges** and **four of the five bands**: `theta` needs 8, `alpha` needs 8
  and 13, `beta` needs 13 and 30, `highbeta` needs 30. **Only `delta` can state both of its edges
  today.** The count in bands is the one that sizes the work, which is why both are written here.
  The three are measured with story `#61`'s own command and added to that table in the same change
  that first needs them. Reading a figure off the curve between two measured points, or off the
  analytic response, is the failure `RF-3` exists to prevent, arrived at from inside.
- **RF-5 — The attenuation is not an argument any caller passes.** It is derived from the
  `FilterParameters` the samples already carry — `RF-7`'s *declared equals applied*, which
  `signal/filtering.py` made hold by construction — so a feature computed from samples filtered any
  other way either carries that filter's measured response or is refused. A caller cannot supply a
  flattering number, and a feature cannot exist without one.
- **RF-6 — An epoch is rejected if more than 35 of its samples are dropped, or if its RMS over the
  19 EEG channels exceeds 100 µV** (`Q-007`, option B). Applied **identically to every condition**:
  one rule, no per-band threshold, no per-participant threshold, no exception.
  - The **dropped-sample count is `PRD-002`'s** — `RF-6` of that PRD, the intersection of the
    dataset's own annotations with the window, in samples, under the same half-open rule. It is not
    recounted here.
  - The **RMS is computed on the filtered signal**, over all 19 EEG channels of the epoch together,
    as the evidence `Q-007` closed on computed it:
    `float(np.sqrt(np.mean(epoch.data.astype(np.float64) ** 2))) * 1e6`, the command in the logbook
    entry `2026-12-13T2144-q-007-asymmetry-measured.md`. Applying the same threshold to unfiltered
    samples would reject a different set and the 13 would not reproduce.

    **This is a reading of the decision and not a restatement of it, and it is marked as one.**
    `Q-007` says *"its RMS over the 19 EEG channels"*, which a reader could take as one figure per
    channel; this PRD resolves it to **one figure over the nineteen together** by pinning it to the
    command that produced the 13, rather than by choosing between the two readings itself. Per
    channel is a different criterion with a different cost, and nobody has measured it. If the owner
    reads his own sentence the other way, the number to re-measure is the 13.
  - **The two criteria are disjoint and both are needed**, which is measured and not assumed: on
    `DS-003` the eleven trials the first rejects and the two the second rejects **share no trial**,
    and the one the dropped count cannot see is `sub-005`'s epoch at position 1 — **1,390.9 µV RMS,
    peak 14,887.6 µV**, an electrode settling, whose dropped count is 7.

  *Amended 2026-12-23 by `Q-017`'s closure, which this requirement's own wording raised.* **This
  requirement governs epochs, and only epochs.** As drafted on 2026-12-23 it also carried the
  reading that the **reference window is therefore judged by nothing** — `Q-007`'s rule is written
  per epoch, and a reference window is not an epoch. That reading was given a number the same day,
  measured, and **decided against**: `Q-017` closed with option **D**, and the divisor is now
  judged by **`RF-14`**. Nothing here changes — the thresholds, the counting and the 13 of 1,260
  are untouched — and what changes is that this is no longer the whole of the rule.
- **RF-7 — A rejected epoch never reaches a feature.** Rejection happens before anything is
  computed, so a feature table has one row per **surviving** epoch and the denominator of every
  later number is the surviving set, stated. The rejection lives in this layer; `PRD-002` keeps
  rejecting nothing.
- **RF-8 — The proportion rejected is reported per difficulty band**, and it travels with the
  feature table rather than being computable from it on request
  (`validation-protocol.md`, *What a rejection obliges*). Four things it states, because each one is
  a way the figure could mislead:
  1. The proportion **per difficulty band**, not only the total, so an asymmetry is visible without
     anybody being asked to trust that there is none.
  2. **Zero as zero.** A run that rejects nothing says so with a number.
  3. **Which footing it is over** — 70 trials per participant or 63 (`PRD-002`'s `RF-4`). The
     13-of-1,260 figure is over **70**, tutorial items included, and a proportion over 63 is a
     different denominator.
  4. **Each criterion's count separately**, so that a change to either is visible, and **each
     criterion's provenance**: `dropped > 35` is the referent's own `max_dropped_samples_eeg: 35.0`,
     and `RMS > 100 µV` is **not the referent's** — the reference pipeline has no voltage criterion
     at all. `Q-007`'s closure requires that provenance wherever the criterion is reported.
- **RF-9 — A per-participant feature is normalised against the fixation reference and nothing
  else** (`Q-012`). The footing comes from `signal/normalisation.py`'s `footing_of`, which yields a
  segment that carries no condition, and the transform's declaration is judged by
  `validation.normalisation_violations`. Asking for a footing over labelled trials is **refused with
  its reason**, as it already is; this PRD is where that refusal first stands in front of something
  that would otherwise have been computed.

  > ***Amended 2026-12-24.*** What the footing is used **for** is `RF-17`: a base-10 logarithmic
  > ratio. `Q-012` decided the footing and left the operator open, and §8 C is where it closed.
- **RF-10 — The floor is reachable and named: no per-participant normalisation at all**, reported
  beside the normalised figure (`Q-012`'s floor, which is also what the publication does inside each
  fold). Neither is a default nobody saw: naming which one a table is over is required the same way
  `PRD-002`'s `RF-4` requires naming 70 or 63.

  *Amended 2026-12-23 by `Q-017`'s closure.* The floor is no longer only an option reported beside
  the primary: it is also **where a participant lands when its footing fails `RF-14`**, named per
  participant beside the figure. So this requirement now has two callers, and the second one is not
  a choice anybody makes.

  > ***Amended 2026-12-31 by the owner, closing `#185`, option C.*** The second caller needed one
  > thing the first never did: **what the figure on a floor row is**, inside a table whose other
  > rows are normalised. Caller one never had to answer it, because there every row is on the floor
  > and the table is homogeneous. The answer is that there is **no figure**: `RF-17`'s operator is a
  > ratio and the floor has no divisor, so the ratio and everything derived from it are **absent** —
  > not `0`, not `inf`, not an `"n/a"` string, which is the shape `RF-17` already chose one
  > requirement away for a footing of zero. What a floor row **does** carry is the epoch's own band
  > power with its whole declaration, and `normalisation_basis` saying why the rest is missing.
  >
  > **An absent column is not a dropped participant**, and the distinction is the whole of the
  > decision. The rows are in the table, counted, named and provenanced; one derived column is
  > missing. `Q-017` discarded exclusion on 2026-12-23 and this is not it by another name.
  >
  > The rows go in **the same file** as the normalised ones, which is this requirement's own answer
  > for caller one and what `RF-6` of `PRD-004` refused to double on 2026-12-28.
- **RF-11 — Every feature carries its provenance**: participant, trial index, difficulty band,
  `istutorial`, window bounds in samples, the filter parameters **with their phase**, the
  attenuation of its frequency band, the normalisation footing (or its absence), the rejection
  criteria in force, and the dataset version from the manifest. A feature that cannot say where it
  came from is not reportable under `CLAUDE.md`'s *nothing is invented*.

  > ***Amended 2026-12-31 with `RF-10`, closing `#185`.*** The footing's value is required **where
  > there is a footing**. On `RF-10`'s floor there is none, so that one field is absent and
  > `normalisation_basis` carries the reason in its place — the field whose job has always been to
  > say which of `Q-012`'s two footings a figure is over. Every other field of this list is required
  > on a floor row exactly as on any other: the floor costs a divisor, not a provenance.

  > ***Amended 2026-12-24 with `RF-17`.*** The normalisation footing is carried as **its value in
  > that band**, for that channel or region, and not only as which window it came from. The
  > difference between the two was invisible while the operator was undecided and is load-bearing
  > now: without the value, the referent's subtraction cannot be reconstructed from a logarithmic
  > ratio, and the comparability `Q-013`, `Q-014` and §8 A were each decided to protect would be lost
  > in the one place nobody would look for it.
- **RF-12 — It refuses, with the reason, rather than guessing:** samples whose declared filter is
  not `RF-7`'s; an epoch whose length is not the 1,500 samples `PRD-002` guarantees; a frequency
  band outside `RF-2`; a rejected epoch offered to the feature path; an attenuation figure for a
  frequency not in `MEASURED_RESPONSE`; and a footing that carries a condition.
- **RF-13 — Every table carries what it may not claim.** The label is `difficulty_range`, **nominal
  item difficulty and never experienced load** (`Q-002`), and **no result on `delta` or `highbeta`
  is evidence about the brain on this signal** (`Q-014`): a `delta` figure here is a measurement of
  2-4 Hz wearing a 1-4 Hz label, and `highbeta` ends on a -6 dB edge with residual 50 Hz mains at
  2.03 % just beyond it. These sentences travel with the figures, not with the documentation.
- **RF-14 — The reference window is judged too, and on its own terms.** Added 2026-12-23 by the
  owner's closure of `Q-017`, option **D** with option **B**'s consequence, hours after the
  measurement option **E** asked for was taken. A reference window **fails** if its RMS over the 19
  EEG channels exceeds **100 µV**, or if more than **350 of its 15,000 samples** are dropped. A
  participant whose footing fails **falls back to `RF-10`'s floor** — no per-participant
  normalisation, **named per participant beside the figure** — and is **not excluded**.

  **Why the two thresholds do not move together**, which is the whole of the question and the thing
  an implementation gets wrong by being faithful: **100 µV RMS is a mean of squares and does not
  grow with the window**, so it transfers unchanged; **35 dropped samples is a sum and does grow**,
  so it rescales to the same **2.3 %** — 350 of 15,000. **`Q-017` does not contradict `Q-007`; it
  translates it.** Carrying 35 onto a window ten times longer is not the same criterion applied
  faithfully, it is a criterion **ten times stricter** applied by accident, and that is all the
  measurement's *"14 of 18 footings clear 35"* ever meant: every one of the eighteen sits below
  **1.1 %** of its own length.

  **What it costs on `DS-003`: nothing, with margin on both axes.** Measured 2026-12-23 over all 18
  footings — the command and its raw output are in
  `docs/logbook/2026-12/2026-12-23T0929-q-017-the-eighteen-footings-measured.md`, the figures under
  `Q-017`'s own evidence section. Worst footing `sub-004`, **158 dropped samples — 1.053 %** against
  a 2.3 % limit; loudest `sub-005`, **50.57 µV** against 100; RMS across the eighteen **19.25 to
  50.57 µV**, median 38.61. **No participant changes and none is named today.**

  **One reading this requirement applies and marks as one**, in the shape `RF-6`'s RMS reading is
  marked: the threshold is written as the **absolute 350** the owner wrote, and `RF-10` of `PRD-002`
  truncates `sub-003`'s reference to **14,999 samples**, where the same 2.3 % is 349.98. The two
  readings differ by **at most one sample** and every footing is below half the limit on either, so
  this PRD applies the absolute figure and says so rather than rescaling per window behind the
  owner's sentence.

  **What this requirement does not claim**, carried from the closure word for word: **zero of
  eighteen over a threshold is not a quality certificate.** An RMS is one number for a whole 60 s
  window and for all 19 channels at once, so it cannot see a brief artefact or one bad channel
  diluted by eighteen good ones — which is exactly how a 1,390.9 µV epoch lives inside a recording
  whose footing reads 50.57 µV.

- **RF-15 — The spectrum is Welch's, with the referent's parameters written out rather than
  inherited.** Added 2026-12-24 by the owner's answer to §8 A: **option A1 with the parameters
  stated**, a variant proposed with the answer beside the two this document carried. The estimator
  is **Welch**. The segment is the referent's own expression,
  `min(n_samples, max(int(round(sfreq * 2.0)), 64))` — **500 samples, 2.0 s** at `DS-003`'s 250 Hz,
  and the same expression serves the 60 s reference window, where `min` never binds. A band power is
  the **trapezoidal integral of the density over the half-open interval** `[fmin, fmax)`, which is
  the referent's `_band_power`, and an interval with no bin yields **zero, not `nan`**.

  **The seven parameters the referent leaves to `scipy`'s defaults are named here, not inherited**:
  `noverlap = nperseg // 2` (250 samples, 50 %), a **periodic Hann** window, `nfft = nperseg`,
  `detrend="constant"` — the segment mean is removed — `scaling="density"`, so the integrated
  quantity is V²/Hz and a band power is V², one-sided, and segments averaged by the **mean**.

  **Read, not assumed.** `analysis_pipeline/stage4_extract_features.py`, 45,073 B, `sha256
  57ff65f5dcee6a16f12e944d68422c88c9c3188d1a923faa19902efd2ccf5757`, lines 369-370 and 314-323,
  with the fetch command and the literal extractions in
  `docs/logbook/2026-12/2026-12-23T1012-stage4-read-first-hand.md`.

  **Why written and not inherited**, which is the whole of the answer: the referent passes **four**
  arguments and inherits **seven**, its own `requirements.txt` says `scipy>=1.10` — **unpinned** —
  and those seven were resolved against **this repository's `scipy` 1.18.1**, with no verification
  that any of them has been stable since 1.10. Inherited, a dependency upgrade can move a published
  number and nothing fails. Written, a test fails instead. The precedent is `RF-7`, where the
  filter's parameters stopped being an argument any caller passes, and `Q-014`'s option D over its
  option C: **checkable over the output** rather than resting on a default staying put.

  *Corrected 2026-12-27: this paragraph said the referent inherits **eight** defaults, and seven
  are. Counted against the signature, `scipy.signal.welch` takes eleven parameters, the referent
  passes `x`, `fs`, `nperseg` and `axis`, and the remainder is `window`, `noverlap`, `nfft`,
  `detrend`, `return_onesided`, `scaling` and `average` — seven. Three counts are in play and each
  is right about something different: **seven** inherited; **eight** values in `CA-12`, because
  `nperseg` is one of them and the referent computes rather than inherits it; and **nine** fields in
  the constant story #117 wrote, because it names the estimator too. Nothing this requirement
  demands changes: all of them are written, and none is an argument a caller passes.*

  **What this therefore claims, at its own size**: these are the referent's parameters **as they
  resolve with `scipy` 1.18.1**, not "the referent's parameters" without qualification. That
  sentence is the one a table may carry.

  **What it does not decide**: which library computes it. That is §8 D, still open and the owner's.
  If D lands on its option D3 these eight values are the specification our own implementation must
  meet, not a thing to re-derive.

  **What the grid it fixes makes countable.** At **0.5 Hz** resolution — 251 bins to Nyquist — the
  five bands of `RF-2` hold `delta` **6** bins, `theta` **8**, `alpha` **10**, `beta` **34**,
  `highbeta` **20**; the 1,500-sample epoch averages **5** segments and the 60 s footing **59**
  (**58** for `sub-003`'s 14,999). Two consequences are named here rather than left implicit. The two
  grids **coincide exactly**, which is what makes a difference between a feature and its footing well
  defined — and they **do not carry the same variance**, 5 segments against 59, which `RF-9`'s
  operator inherits whatever §8 C decides. And `Q-014`'s caveat becomes a count: **three of `delta`'s
  six bins sit at or below the filter's own 2 Hz corner** — 1.0, 1.5 and 2.0 Hz, where the measured
  survival is **0.02 %** at 1 Hz and **25.00 %** at 2 Hz — so *"a measurement of 2-4 Hz wearing a
  1-4 Hz label"* has a number under it. The other three bins lie between 2 and 4 Hz and are
  **unmeasured**; `RF-4` forbids reading them off the curve.

- **RF-16 — The band power is computed per channel, and the region of interest is derived from it by
  a mean.** Added 2026-12-24 by the owner's answer to §8 B, option **B3**. The primary object is
  **per channel**: 19 channels × `RF-2`'s five bands = **95 absolute figures per epoch**. The
  **five regions are derived**, not computed separately — `frontal`, `central`, `parietal`,
  `temporal`, `occipital`, each the **mean of its own channels' band powers**, which is **25 further
  figures**. Both objects are emitted and each carries `RF-3`'s attenuation pair and `RF-11`'s
  provenance, with the channel or the region named in it.

  **The derivation is exact, not an approximation**, which is why B3 costs what it costs and nothing
  more: the referent computes its PSD **per channel** (line 370) and averages into a region with
  `np.nanmean` (line 386), so a region figure derived from our per-channel figures **is** the
  referent's figure rather than a second route to something near it. One object and its summary, not
  two measurements that can disagree.

  **The map is the referent's, verbatim and never re-derived**: `ROI_CHANNELS`, lines 28-35 —
  `frontal` Fp1, Fp2, F3, F4, F7, F8, Fz (7); `central` C3, C4, Cz (3); `parietal` P3, P4, Pz (3);
  `temporal` T7, T8, P7, P8 (4); `occipital` O1, O2 (2) — applied through the referent's own alias
  table `_normalize_ch_name` (lines 262-276): `T3→T7`, `T4→T8`, `T5→P7`, `T6→P8`. Against `DS-003`'s
  19 channels that is **19 of 19 assigned, none left over and none missing**, 7+3+3+4+2. The map was
  written for this montage; `Oz` appears in the alias table and in no region, and `DS-003` has no
  `Oz`.

  **A region is the mean of powers, never the power of a mean.** The channels' samples are not
  averaged and then transformed; each channel's spectrum is estimated under `RF-15` and the region
  averages the **band powers**. The distinction is not pedantry — averaging samples across channels
  first is a different quantity, and it is the one a reader would assume had not been taken.

  **What this does not decide.** Whether the **relative** features and the three ratios the referent
  also emits per region are ever computed: §2 puts **absolute** band power in scope and nothing else,
  and the ratio-of-means those features use is a question for whatever asks for them. And the two
  per-channel features the referent singles out by name — the F4−F3 alpha asymmetry and Fz theta —
  become **derivable** under this requirement without a special case, which is not the same as being
  adopted. Neither is adopted here.

- **RF-17 — A feature is expressed against its footing as a base-10 logarithmic ratio.** Added
  2026-12-24 by the owner's answer to §8 C, option **C3**, which is `Q-012`'s unfinished half: that
  closure decided **what** the footing is and left **what is done with it** open. The feature is
  `log10(power / footing)` for the same band and the same channel or region — zero when the epoch
  matches its own rest, symmetric around it, and **ten times this figure is the same number in dB**,
  which is a unit a table may use as long as it says which one it is using.

  **Why a logarithm of a ratio and not the referent's subtraction.** Three reasons, and the first is
  the construct's: `Q-002` chose **cognitive load relative to the individual's own capacity**, and a
  difference of absolute powers keeps that individual's scale inside the number — twice the
  amplitude, twice the difference — which is the part `C-1` has to survive. Second, the footing
  passes through **the same filter and the same grid** (`RF-15`), so a ratio **cancels the band's
  attenuation** while a difference is multiplied by it: in `delta`, where the measured survival runs
  from 0.02 % at 1 Hz to 98.79 % at 4 Hz, a subtraction is shrunk by the filter and a ratio is not.
  Third, band power is multiplicative in its behaviour; a logarithm puts it on the scale where
  doubling and halving are the same distance from rest.

  **Stated precisely, because the loose version over-claims**: the cancellation is **exact only if
  the spectral shape within the band is the same on both sides**. Where it is not, what survives is a
  gain-weighted ratio, which is far less attenuation-bound than a difference and is **not**
  attenuation-free. `RF-3`'s caveat therefore still travels with every figure: a ratio of two
  mislabelled band powers is still mislabelled.

  **The referent's operator is not lost, and no third object is emitted.** `RF-11` carries the
  footing with every feature, so the **pair** — the epoch's band power and the footing's band power —
  travels beside the figure and the referent's `cur - base` is **reconstructible exactly**, as is a
  plain ratio. **Any figure compared with the published 0.269 is the reconstructed difference, and a
  table making that comparison says so.**

  **What is refused rather than guessed** (`RF-12`'s shape): a footing of zero in a band makes the
  ratio undefined, so the feature is **refused with its reason** instead of being emitted as a `0`,
  an `inf` or an `"n/a"` string. On `RF-2`'s five bands over the 0.5 Hz grid no band is empty —
  `delta` has six bins — so this is a tripwire rather than an expected path, and a **failed** footing
  is already `RF-14`'s business and lands on `RF-10`'s floor.

  **The caveat this operator carries into every table, and does not fix**: the two sides of the ratio
  are **not equally well estimated**. Under `RF-15` the epoch averages **5** Welch segments and the
  60 s footing **59**, so the numerator is far the noisier, and a logarithm of a ratio of two noisy
  estimates is **biased, not merely noisy**. The logarithm does not repair that; the figure carries
  it where it is reported.

- **RF-18 — The spectrum is computed by `scipy`, declared by the piece that first needs it, and
  called from one named place.** Added 2026-12-24 by the owner's answer to §8 D, option **D2**.
  `scipy.signal.welch` computes the PSD `RF-15` parameterises, with every one of those parameters
  **passed explicitly** rather than left to the library.

  **`ADR-0006` is not amended, and D1 is declined on a fact rather than on a preference.** D1 was
  right *if and only if* the referent computed its PSD through MNE. It does not: `grep -n "mne\."`
  over its 1,236 lines returns **one line**, 680, which reads a `.fif`; the spectrum is `scipy`'s at
  line 370 and its epochs never pass through MNE at all. So the argument that decided `ADR-0006`
  itself — match the **application** and not only the parameters — points here at `scipy`, and
  **two MNE call sites still means two**.

  **`scipy` is not a new install; it is an undeclared one.** It is present in this environment only
  as **MNE's transitive dependency** — `uv pip show scipy` reports `Required-by: mne` and no
  `pyproject.toml` names it. That is precisely the shape `ADR-0002` point 6 exists to prevent and the
  shape issue `#78` found in `tzdata`, where the factory's portability rested on a package nobody had
  declared. So it is **declared by the story that first computes a spectrum**, in this repository's
  own terms: `scipy>=1.18`, the version these parameters were resolved against, with the comment
  naming the story — not the referent's unpinned `>=1.10`, which `RF-15` is written so as not to
  inherit.

  **One call site, asserted.** `scipy.signal.welch` is called from the single module that computes
  the PSD and from nowhere else, named in a test the way `MNE_ALLOWED` names MNE's two in
  `tests/test_layer_boundaries.py`. This **extends `ADR-0006`'s discipline by analogy and does not
  widen its boundary**: the ADR's rule is about MNE, and `scipy` takes a numpy array and returns
  numpy arrays, so nothing of its own crosses into `signal/` to be contained in the first place.

  **What this does not license.** It is a dependency for **one estimator**, not a licence to reach
  for `scipy.signal`'s filters, resamplers or anything else: `RF-7`'s filter stays MNE's at
  `ADR-0006`'s second call site, and a second use of `scipy` is a new decision with its own reason.

## 5. Non-functional requirements

- **RNF-1 — The filesystem boundary holds.** Only `src/neuroprofile/data/` touches files.
- **RNF-2 — No network, from any module in this layer.**
- **RNF-3 — No module asks which operating system it is on**, and a test asserts it (`ADR-0002`).
- **RNF-4 — `mypy` strict, no per-file exceptions.**
- **RNF-5 — The suite runs with `data/raw/` absent**, on fixtures that are built rather than mocked.
- **RNF-6 — Deterministic.** The same epochs and the same parameters produce bit-identical features.
  An estimator with a random component, if one is ever chosen, carries its seed into `RF-11`'s
  provenance.
- **RNF-7 — `ADR-0006`'s boundary holds, whatever §8's library question is answered with.** MNE may
  be called from the two places that ADR names, no MNE object crosses into
  `src/neuroprofile/signal/`, and `MNE_ALLOWED` in `tests/test_layer_boundaries.py` lists exactly
  the call sites in force. **A third call site is an amendment to `ADR-0006` and the owner's**, not
  a line added to a test.

## 6. Acceptance criteria

Each points at a decision already written. The last two are the owner's and cannot be satisfied by
an agent.

- **CA-1 — A band-power figure emitted without its frequency band's measured attenuation fails a
  test.** `Q-014`'s obligation 3, in the shape `RF-7`'s *declared equals applied* and `#63`'s
  refusal both took: it holds by construction, not by discipline.
- **CA-2 — An attenuation computed from the nominal parameters fails a test.** The test is written
  against the two figures that were wrong: a feature carrying 1.5 % at 1 Hz, or 20.8 % at 50 Hz,
  fails, because those are the analytic response of a lone third-order stage and not this filter's.
- **CA-3 — A frequency band outside `RF-2`'s five is not computable by the named path**, and a test
  fails if one becomes so. The test also fails if a band's edges drift from the referent's.
- **CA-4 — The rejection rule is exercised at its own boundaries.** An epoch with 36 dropped samples
  is rejected and one with 35 is kept; an epoch above 100 µV RMS is rejected and one below is kept;
  **the two are shown to be independent**, each firing on an epoch the other passes. A test fails if
  a threshold is read from a configuration rather than from this PRD.
- **CA-5 — A per-difficulty-band rejection proportion that is absent, aggregated or silently over
  the wrong denominator fails a test.** Zero is reported as zero, each criterion is counted
  separately, and the footing — 70 or 63 — is named.
- **CA-6 — A transform fitted on labelled trials fails a test**, and a feature normalised against
  anything but the fixation footing fails a test. `PRD-002`'s `CA-5` asserted the refusal with
  nothing behind it to compute; this asserts it with something.
- **CA-7 — `PRD-002` still rejects nothing**, and its `CA-6` keeps passing after this layer exists.
  A test fails if the rejection migrated into the epoching layer.
- **CA-8 — The whole suite passes with no network and with `data/raw/` absent**, and the
  `ADR-0006` boundary test passes with `MNE_ALLOWED` naming exactly the call sites in force.
- **CA-9 — *Owner only.* The owner ran this layer against the real downloaded copy** and read:
  1,260 epochs in, **13 rejected, spread 3, 2, 2, 2, 2, 2, 0** from the easiest difficulty band to
  the hardest across six participants, 1,247 out, five frequency bands each with its attenuation,
  and 18 footings. As in `PRD-001` and `PRD-002`, this is the criterion that separates a layer that
  works from one that passes its own fixtures — and here it has a second job: **it is the first
  independent reproduction of the 13**, which until now exists only in the measurement `Q-007` was
  closed on.

  > ***Met 2026-12-27.*** The owner ran the layer against the real copy himself and read every
  > figure this criterion names: **1,260 epochs in, 13 rejected** with the spread
  > **3, 2, 2, 2, 2, 2, 0** from the easiest difficulty band to the hardest across **six
  > participants** — `sub-005`, `sub-008`, `sub-011`, `sub-012`, `sub-013`, `sub-020` — **1,247
  > out**, the **five** frequency bands each with its attenuation, and **18 footings, none failed**.
  > He extracted what he ran from the command quoted whole in
  > `docs/logbook/2026-12/2026-12-27T1728-the-ca-9-walk-and-what-it-found.md`, so what ran is what
  > the logbook says. **The second job is done with it**: an agent had walked the same path from a
  > different checkout hours earlier and read the same figures, so the 13 now has an **independent
  > reproduction** and no longer exists only inside the measurement `Q-007` was closed on. That
  > agent's first run **refused all 1,260 epochs**, which is the failure this criterion exists for:
  > `DS-003` spells two electrodes `FP1` and `FP2` where `ROI_CHANNELS` spells them `Fp1` and `Fp2`,
  > and the suite was green with the defect because its fixture took the channel names from the
  > dataset card rather than from the files. **This does not move the PRD to `done`**: stories #121
  > and #122 are unstarted, so `RF-12` and `RF-17` have no code.
- **CA-10 — *Owner only.* The owner answered §8's questions**, so that the estimator, the
  aggregation, the normalisation operator and the library are decisions and not defaults. Until he
  has, this PRD stays `draft` and no story is cut.

  > ***Met 2026-12-24.*** All four are answered: the estimator and its parameters are `RF-15` and
  > `CA-12`, the aggregation is `RF-16` and `CA-13`, the normalisation operator is `RF-17` and
  > `CA-14`, and the library is `RF-18` and `CA-15`. Four decisions, four requirements, four tests —
  > and none of them a default. **This criterion no longer holds the PRD in `draft`**; what does is
  > `workflow.md` step 3, which is the owner's and is not a criterion. ***Taken 2026-12-24***: the
  > owner moved this PRD to **`ready`** the same day, so neither holds it now. `epic` is still
  > `null`, which is step 4.
- **CA-11 — The divisor is judged, and judged in its own unit.** Added 2026-12-23 with `RF-14`.
  Four things fail a test: a reference window above either threshold that is not failed; **a failed
  footing whose participant is excluded** rather than dropped to `RF-10`'s floor; a figure computed
  against a failed footing at all; and a table that does not **name per participant** which of the
  two footings a figure is over. The fifth is the one this criterion exists for: **carrying
  `Q-007`'s 35 onto the 15,000-sample window fails a test**, with the number written against it —
  on `DS-003` that error fails **14 of 18** footings while the rule fails **none**, so the test can
  tell the unit error from the rule by its cost.
- **CA-12 — A spectrum parameter that is inherited rather than stated fails a test.** Added
  2026-12-24 with `RF-15`. The eight values live in **one place**, in `RF-5`'s shape — not an
  argument a caller chooses — and a test asserts every one of them, so a `scipy` release that moves
  a default breaks a test instead of a figure. Three more fail: a call site that passes only the
  referent's four arguments and leaves the rest to the library; a band power integrated over a
  **closed** interval rather than `[fmin, fmax)`; and a grid other than the one `nperseg` fixes,
  with the bin counts written against it at 250 Hz — `delta` 6, `theta` 8, `alpha` 10, `beta` 34,
  `highbeta` 20.
- **CA-13 — The region is the referent's map and the mean of its channels, and a test says so.**
  Added 2026-12-24 with `RF-16`. Four things fail: a region map that is not the referent's
  `ROI_CHANNELS` applied through its own alias table; a montage in which the map does not assign
  **19 of 19** channels, so a dataset it was not written for cannot pass silently; a region figure
  that is not the mean of its channels' band powers, **with the samples-averaged-first variant
  failing by name**; and a per-channel figure emitted without its channel in `RF-11`'s provenance, or
  a region figure without its region.
- **CA-14 — The operator is the logarithmic ratio, and the pair that reconstructs the referent's is
  there.** Added 2026-12-24 with `RF-17`. Five things fail a test: a footing-referenced feature that
  is a difference, a plain ratio or a z-score instead of `log10(power / footing)`; a figure whose
  provenance does not carry **both** band powers, since without the pair the referent's subtraction
  is not reconstructible and the comparison with the 0.269 is gone; a feature emitted at all against
  a **zero** footing, which is refused with its reason rather than written as `0`, `inf` or `"n/a"`;
  a table in dB that does not say it is in dB, or in log10 that does not say so either; and a
  reported figure that does not carry the **5-against-59** segment asymmetry `RF-17` names.
- **CA-15 — `scipy` is declared, called from one place, and MNE has not gained a third call site.**
  Added 2026-12-24 with `RF-18`. Four things fail: `scipy` used while absent from
  `pyproject.toml`'s runtime dependencies, which is the `tzdata` failure caught before it happens;
  a call to `scipy.signal.welch` from any module but the one the test names; a call that leaves a
  parameter to the library instead of passing `RF-15`'s eight, which is `CA-12` seen from the other
  side; and `MNE_ALLOWED` grown past the two call sites `ADR-0006` fixed — still an amendment and
  still the owner's, whatever this answer says.

## 7. Scientific dependencies

**Datasets assumed:** `DS-003` (OpenNeuro `ds007262` v1.1.0) and no other. **18 participants, no
session level**, 19 EEG channels, 250 Hz.

| Question | Status | Does it block this PRD? |
|---|---|---|
| [`Q-002`](../../science/open-questions.md) — what the label is | closed 2026-12-09 | No. It is `RF-13`: nominal item difficulty, never experienced load |
| `Q-003` — which split | closed 2026-12-08 | No. No split is built here; `RF-11`'s provenance is what leaves one buildable |
| `Q-007` — what rejects a recording | **closed 2026-12-22**, option B | **No longer, and this PRD is where it stops being documentation.** It is `RF-6`, `RF-7`, `RF-8`, `CA-4` and `CA-5` |
| `Q-009`-`Q-011` — the trial, the tutorial items, the baseline window | closed 2026-12-10 and 2026-12-11 | No. They are `PRD-002`'s, and this layer consumes their output |
| `Q-012` — the normalisation reference | closed 2026-12-11 for the first pipeline | No for **what** the footing is — the fixation window, `RF-9`. The **operator** applied against it was never decided: §8, question **C** |
| `Q-013` — the filter band and method | closed 2026-12-11 | No. Its four values and their zero-phase application are settled and are not reopened here |
| `Q-014` — which frequency bands may be computed | **closed 2026-12-22**, option D | **No longer.** It is `RF-2` to `RF-5`, `CA-1`, `CA-2` and `CA-3`. It is **not a feature list**, which is why §8 exists |
| `Q-015` — may the reference share samples with a labelled trial | closed 2026-12-13 | No. `PRD-002`'s `RF-10` guarantees it; this layer inherits the guarantee and the declared truncation |
| `Q-016` — does `C-1`'s normalisation rule hold under `C-2` and `C-3` | **open** | **No.** `DS-003` has no session level, so nothing can run under `C-2` today, and `RF-9` applies the strict reading the checker already applies |
| **`Q-017`** — does the rejection rule reach the reference window | **closed 2026-12-23**, option D with option B's consequence — raised, measured and decided the same day, by this PRD's drafting | **No longer.** It is **`RF-14`** and **`CA-11`**, and it amended `RF-6` and `RF-10`. The divisor is judged on its own terms: 100 µV transfers, 35 rescales to 350 of 15,000, and a failed footing falls to the floor rather than out of the set |
| `Q-004` — the baseline to beat | **closed 2026-12-29**, option A | **No.** This PRD computes no result to compare. It now **obliges** the PRD that does, with three floors rather than one |
| `Q-005` — which metric, and how uncertainty is reported | **closed 2026-12-29**, option A | **No. It bounded this PRD rather than blocking it** — see §8, whose reasoning is kept and amended rather than rewritten |
| `Q-006`, `Q-008` | **open** | No. Both are about datasets this PRD does not touch |

## 8. Open questions

### What `Q-005` did to this PRD, since it was open and this is the layer that first computes numbers

> ***Amended 2026-12-29: `Q-004` and `Q-005` are closed***, both on the owner's option A. Nothing
> below changes, because the bound this section describes was never about which metric was chosen —
> it was about this layer computing no score at all, and that is still true. What the closures add
> is that the later work this section hands the questions to now has **the answers** rather than the
> questions: balanced accuracy, leave-one-participant-out, the per-participant scores with their
> median and interquartile range, and three floors to clear. The present tense below is kept as it
> was written.

**`Q-005` does not block this PRD. It bounds it**, and §3's first exclusion is where the bound is
written.

`Q-005` asks which metric a result is reported in and how uncertainty across participants is
expressed. Every obligation it carries — a mean never reported without its dispersion, an estimator
chosen with its reason — attaches to **a number about how well a model does**. This layer produces
no such number: a band power is a measurement of a signal, not a score of a predictor, and nothing
here is trained, held out or compared with the published 0.269.

So the bound, stated as a rule rather than as a hope: **the moment any output of this layer feeds a
classifier, `Q-005` blocks that work and `Q-004` blocks interpreting its result.** That is a later
PRD and an experiment under `workflow.md`'s own path, and §3 excludes it here precisely so that this
PRD can be built while both stay open. The same reasoning let `PRD-001` and `PRD-002` ship with
`Q-007` open, and the condition was the same shape: *the layer does not do the thing the open
question governs.*

One consequence worth naming, because it is the way this could go wrong quietly: the rejection
proportion of `RF-8` **is** a number this layer reports. It is a count of what was discarded, not a
measure of anything's performance, and `validation-protocol.md` already fixes how it is reported —
per condition, beside whatever was computed on the survivors. It does not reopen `Q-005`.

### The four decisions that are the owner's, and that keep this PRD in `draft`

> ***Amended 2026-12-24: all four are answered.*** **A** is `RF-15` and `CA-12`, **B** is `RF-16`
> and `CA-13`, **C** is `RF-17` and `CA-14` — which also amended `RF-9` and `RF-11` — and **D** is
> `RF-18` and `CA-15`. **`CA-10` is met.** This section is kept as it was asked, with each question
> carrying its answer where it was asked. **Moving this PRD to `ready` is
> [workflow](../../process/workflow.md) step 3 and the owner's alone**, and **he took it the same
> day**: this PRD is `ready`, `epic` is still `null`, and no story is cut — step 4 and step 5 are
> where those happen. The heading keeps its count and its wording because the four questions are
> what this section asked; which of them is still a question is said here and at each one, and none
> of them is.

`Q-014`'s closure says in terms that it is **not a feature list**: it decided which frequency bands
may be computed and what each figure must carry, not what computes them or what else is computed.
What remains is below. Each is a decision whose wrong answer still produces a plausible number,
which is this repository's definition of a question worth asking before the code.

**They are listed in the order they have to be answered, and they are not one message.**
[`workflow.md`](../../process/workflow.md): *a message carrying five questions receives one answer
and four assumptions.* **Question A comes first and may change the recommendation on B and D.**

#### A — What computes the spectrum, and with which parameters?

> ***Answered 2026-12-24: option A1 with the parameters stated.*** The owner took the variant
> proposed with the answer rather than either option below: **the referent's estimator and every one
> of its parameters, written out in our code instead of inherited from `scipy`'s defaults.** It is
> `RF-15`, its test is `CA-12`, and the reason is `RF-7`'s and `Q-014` option D's: a value that
> holds because a library's default has not changed is not a value this repository can report.
> **A2 was live** and is not discarded as unreasonable — it is discarded for `Q-014` option B's
> reason, that it weakens the 0.269 comparison *less visibly* than changing the filter would.
> The paragraphs below are kept as they were asked, with two dated corrections.

A band power is an integral over a power spectral density, and the PSD has parameters — the
estimator, the segment length, the overlap, the window, the scaling. On a 1,500-sample epoch at
250 Hz these are not cosmetic: the segment length sets the frequency resolution, and at 1 Hz
resolution a `delta` band of 1-4 Hz contains three usable bins.

> ***Corrected 2026-12-24.*** That worked example was the arithmetic of a resolution the referent
> does not use. Its segment is 2.0 s, so the resolution is **0.5 Hz** and `delta` holds **six** bins,
> the first at 1.0 Hz (`RF-15`). The point the example was making survives and is sharper: three of
> those six sit at or below the filter's 2 Hz corner.

- **A1 — Adopt the referent's estimator exactly**, as `Q-010`, `Q-013` and `Q-007` each adopted the
  referent's choice, for the same reason: the one candidate that arrived with a comparable `C-1`
  figure arrived with its preprocessing published, and comparability is why this dataset was chosen.
- **A2 — Choose our own and document it**, accepting that the 0.269 comparison is then weakened in a
  way that is **less visible** than changing the filter would be — the argument that discarded
  `Q-014`'s option B.

**Recommended: A1, with a precondition stated as a limit.** `analysis_pipeline/stage4_extract_features.py`
is recorded in this repository only for **what it does with the baseline window** and for the band
definitions it declares. **Its PSD code has not been read here**, and nothing in this document
describes it. So A1 means: read it first, record what it does with its command, and then adopt — the
procedure `ADR-0006` followed for `stage2`, after `PRD-002` §8 had once stated a conclusion about
`stage2` more strongly than the evidence allowed.

> ***Discharged 2026-12-23***, before the answer and not after it: the file was fetched with its
> `sha256`, read, and recorded in
> `docs/logbook/2026-12/2026-12-23T1012-stage4-read-first-hand.md` — **`scipy.signal.welch`**, a
> **2 s** segment, a trapezoidal integral over `[fmin, fmax)`, band power **per ROI**, and a **plain
> subtraction** against the footing. That reading answered nothing by itself and said so; what it
> did was make A answerable, and it moved **B** and **D** as well, each noted at its own question.
> It also recorded its own fault openly: the first push of that entry presented one block as a
> quotation when it was a condensation, which is why every block there is now a literal extraction.

#### B — Per channel, or per region of interest?

> ***Answered 2026-12-24: option B3.*** Per channel as the primary object, the five regions derived
> from it by a mean. `RF-16` and `CA-13` carry it, with the two conditions the answer was given
> with: the map is the referent's **verbatim**, and a region is the **mean of powers** and never the
> power of a mean. **B1 and B2 were both live.** B1 was discarded for making the topographic claim in
> the layer that measures, where nothing downstream can undo it; B2 for dropping the comparison with
> the 0.269 and leaving the aggregation step unwritten. B3 is chosen because here the comparability
> is **free and reversible**: the referent averages per-channel band powers itself, so the region is
> this layer's own figures summarised, not a second measurement.

> ***Still open, and its precondition is met, 2026-12-24.*** The reading settled the factual half:
> the referent defines `ROI_CHANNELS` at lines 28-35 — `frontal` 7, `central` 3, `parietal` 3,
> `temporal` 4, `occipital` 2 — and with its own `_normalize_ch_name` alias table (`T3→T7`, `T4→T8`,
> `T5→P7`, `T6→P8`) `DS-003`'s **19 channels map 19 of 19, none left over and none missing**. So B1
> and B3 no longer require guessing a map. Two facts belong with the choice: the referent emits **no
> per-channel band power at all**, and it singles out **two channels by name** — an F4−F3 alpha
> asymmetry and Fz theta. **No option is adopted here.**

Nineteen EEG channels × five frequency bands is **95 features per epoch**; the referent emits band
power **per ROI**, which is fewer features and a different object. Both are defensible and they are
not the same experiment: an ROI definition is a claim about where the signal is, and a per-channel
feature set leaves that claim to whatever consumes it.

- **B1 — Per ROI, the referent's**, for comparability, which requires reading its ROI definitions
  rather than guessing them.
- **B2 — Per channel**, deciding nothing about topography here and leaving aggregation to a later
  layer.
- **B3 — Both**, per channel as the primary and the ROI aggregation derived from it.

**Recommended: B3**, if and only if A's reading confirms the referent's ROI definitions — a derived
aggregation costs little and keeps the comparison available — and **B2** if it does not, because
inventing an ROI map is exactly the kind of decision that produces a plausible number about
something nobody chose.

#### C — Which operator expresses a feature against its footing?

`Q-012` decided **what** the footing is and left the operator untouched. A ratio, a log-ratio, a
difference and a z-score over the reference's own distribution are different quantities with
different failure modes, and the reference window has **1,207 dropped samples across the 18**, so a
divisor is not above suspicion. The referent emits a `_delta_base` name for its heart-rate feature,
which **this repository read for ECG and never for band power** — it is not evidence about what it
does to EEG features and is not used as such here.

This is `Q-012`'s unfinished half and the owner's: it is the operator that turns an absolute
measurement into the construct `Q-002` chose. **No option is recommended before A's reading**, which
may settle it the same way it settles A.

> ***Answered 2026-12-24: option C3.*** A **base-10 logarithmic ratio**, `log10(power / footing)`,
> is the feature; the pair it is computed from travels in `RF-11`'s provenance, so the referent's
> subtraction is **reconstructible exactly** and no third object is emitted. `RF-17` and `CA-14`
> carry it, and `RF-11` is amended to carry the footing's **value** and not only its window.
> **C1, the referent's subtraction, was live** and is discarded for the construct's reason — it keeps
> the participant's own scale inside the number — and because the footing passes through the same
> filter, so a difference is multiplied by the band's attenuation where a ratio cancels it.
> **A plain ratio was live** and is discarded for being asymmetric. **A z-score over the footing's
> own 59 Welch segments was live, and is not the z-score `Q-012` deferred** — it touches no label —
> but it mixes estimator variance with physiological variability in one number and has no referent.

> ***Still open, and the reading is in, 2026-12-24.*** The referent uses **subtraction and only
> subtraction**: `cur - base` on absolute band power per ROI (lines 871-881), and the same operator
> for its ECG and pupil features (lines 922, 968, 973). It is **narrower than its own name**: three
> bands only — `theta`, `alpha`, `beta`, with `delta` and `highbeta` getting none — absolute
> features only, no per-channel counterpart, and a missing side writes the string `"n/a"` rather than
> a number. Its baseline PSD is **the same code on the same grid** (line 737), which is what makes a
> difference well defined — over **59** segments against an epoch's **5**, which is the asymmetry
> `RF-15` records. §8 C's refusal to read `_delta_base` as evidence about EEG was right, and that it
> turned out to agree **does not make the inference sound retroactively**. **No option is adopted
> here.**

#### D — MNE, `scipy`, or neither?

> ***Answered 2026-12-24: option D2.*** **`scipy`**, declared by the story that first computes a
> spectrum — `scipy>=1.18`, the version `RF-15`'s parameters were resolved against — and called from
> **one named place**, asserted the way `MNE_ALLOWED` asserts MNE's two. `RF-18` and `CA-15` carry
> it. **`ADR-0006` is not amended**: D1's condition failed on the reading, so there is no third MNE
> call site and the argument that decided that ADR points at `scipy` here. **D3 was live** and is
> discarded for proving nothing about equivalence while making `RF-15`'s eight parameters a
> specification somebody must re-implement and verify — with the periodic Hann window's own
> normalisation under `scaling="density"` as the place a re-implementation drifts quietly.

> ***Still open, and one option fell, 2026-12-24.*** The reading settled the factual half: the
> referent computes its spectrum with **`scipy.signal.welch`** (imported line 16, called line 370,
> `grep -n "welch"` returns one line) and uses **MNE exactly once**, at line 680, to read a `.fif` —
> it computes no spectrum through MNE and its epochs never pass through it. So **D1's condition
> fails**: matching the application cannot be an argument for a third MNE call site, and the
> `ADR-0006` amendment D1 would need has lost the reason that would have justified it. One fact
> belongs with D2: **`scipy` is already installed here, but only as MNE's transitive dependency and
> declared in no `pyproject.toml`** — which is exactly the shape `ADR-0002` point 6 exists to
> prevent, and the shape `tzdata` was declared to fix. **No option is adopted here.**

`ADR-0006` says in its Consequences that whether feature extraction uses MNE, `scipy` or neither is
**this PRD's decision**, that **two call sites means two**, and — noted there on 2026-12-22 — that
the attenuation `RF-3` carries comes from `MEASURED_RESPONSE`, on our side of that boundary either
way.

- **D1 — MNE, as a third call site.** An amendment to `ADR-0006`, which is a structural change and
  **the owner's** under `CLAUDE.md`. Right if and only if A1's reading shows the referent computes
  its PSD through MNE, because then matching the application — not only the parameters — is the same
  argument that decided `ADR-0006` itself.
- **D2 — `scipy`.** A new runtime dependency under `ADR-0002` point 6, declared by the piece that
  first needs it. Right if the referent's estimator is `scipy`'s, and also the cheapest way to match
  a documented estimator without widening `ADR-0006`.
- **D3 — Neither**: a Welch estimator over `numpy`, which is already a dependency. The smallest
  surface and the one that proves nothing about equivalence with the referent.

**Recommended: decide D after A**, and whichever it is, `RNF-7` and `CA-8` hold unchanged — the
boundary is asserted by a test that names the call sites in force, which is what makes `ADR-0006`
point 3 a boundary rather than a sentence.

### The reading this PRD applied, and that closed against it the same day: `Q-017`

**Does the rejection rule reach the fixation reference window?** `Q-007` is written **per epoch**,
and the reference window is not an epoch: it carries no condition, `PRD-002` gives it no `band` and
no label by construction, and it is what every per-participant feature is divided by. So either the
rule reaches it or **nothing judges the divisor**.

This PRD was drafted on the literal reading — epochs only, `RF-6` — and said so. The whole of that
reading's life was one day, and it is worth keeping because of how it ended:

1. **It was raised rather than applied in silence.** Drafting `RF-6` is what found it; §8 recorded
   it and recommended giving it a number instead of deciding it here, on `Q-016`'s precedent.
2. **The owner gave it one**, `Q-017`, with five options and **no recommendation**, because the
   number that would price three of them did not exist: the RMS of a reference window had never been
   computed in this repository.
3. **It was measured**, which was option **E** — all 18 footings, dropped samples and RMS, with the
   command and its raw output in the logbook and the figures under the question.
4. **It closed against the reading this PRD applied**, option **D** with option **B**'s consequence,
   the same day: the divisor **is** judged, the amplitude threshold transfers unchanged, the
   dropped-sample threshold **rescales** to the same 2.3 %, and a failed footing falls back to the
   floor rather than out of the set.

**So this PRD changed.** `RF-14` and `CA-11` carry the rule, `RF-6` is amended to say that it
governs epochs and no longer the whole of it, and `RF-10`'s floor has a second caller that is not a
choice anybody makes. **Option A is not what this document applies any more**, and the sentence that
said it does is amended rather than deleted, because *why* it said it is the useful part.

**What the measurement did not buy, stated because it is the tempting misreading.** `D` costs
nothing on `DS-003` — zero footings fail, with margin on both axes — and that is a fact about this
dataset, not a verdict that the footings are clean. Zero of eighteen over a threshold is not a
quality certificate, and `RF-14` carries that caveat into every table rather than leaving it here.

### Recorded as *not* open, because each was asked and answered while writing this

1. **Whether this layer may reject, given that `PRD-001` and `PRD-002` both refuse to.** It may, and
   it must: their refusal was conditional on `Q-007` being open, stated in both PRDs as the
   condition under which they could ship. `Q-007` closed on 2026-12-22 and named *the first layer
   that computes a number* as where the rule applies.
2. **Whether to also adopt the referent's stage-1 participant QC.** No. `Q-007`'s closure declines
   it explicitly, and its cost has never been measured on `DS-003`. Adopting a threshold whose cost
   is unknown is the thing that question exists to refuse.
3. **Whether `delta` should simply be dropped, since 0.02 % of its lower edge survives.** No —
   that is `Q-014`'s option B, discarded by the owner on 2026-12-22 because it breaks comparability
   with the 0.269 **less visibly** than changing the filter would. If it is ever wanted it is a
   sensitivity experiment reported beside a result, never the rule.
4. **Whether the attenuation could be carried in the documentation instead of on the feature.** No.
   That is option C, which the owner discarded for option D on the ground that this project has
   twice paid to learn that prose does not hold on its own.

**Moving this PRD to `ready` is [workflow](../../process/workflow.md) step 3 and the owner's
alone**, as it was for `PRD-001` on 2026-12-10 and `PRD-002` on 2026-12-11. It stays `draft` with
`epic: null` and no story cut until §8's four questions are answered.

> ***Taken 2026-12-24.*** The four were answered the same day and the owner moved this PRD to
> **`ready`**, the third of this repository's PRDs to reach it. What that does **not** grant is said
> where it belongs, in the logbook entry of the move and in `CA-9` and `CA-10`: `ready` opens step 4,
> the epic, and step 5, the stories — it is **not** permission to compute a feature, which needs a
> story and a pull request like everything else here, and it changes **no** requirement, criterion or
> figure in this document.

## 9. History

| Date | Change | Reason |
|---|---|---|
| 2026-12-30 | `RF-16`'s and `RF-17`'s refusals reach the person running the command (`#182`, option C) | Both requirements ask for a **refusal with its reason** — a montage the frozen map was not written for, and a band power of zero where `log10(power / footing)` is undefined — and both were raised as plain `ValueError`s that `neuroprofile features` did not catch, so each ended in a **traceback** rather than in the sentence the requirement asks for. `#176`'s rule gave the distinction a name and `#182` applied it to the **two sites of these modules a dataset can reach**, measured by driving the command into each: one electrode labelled `Oz` instead of `O2`, and one electrode flat from end to end, which is what a disconnected one writes to disk. Both now print the reason and exit `2`, with nothing written. **No requirement, criterion or figure changes** and no existing caller changed behaviour: the two new classes inherit the old family as well as `RefusalError`. The other four sites of `MontageError` and `FeatureError` were **left alone on purpose** and `#182` stays open for them — `tests/test_refusal.py` asserts that they are still neither, so *undecided* keeps meaning *unchanged*. `PRD-003` stays `done` |
| 2026-12-29 | The **eight → seven** correction reaches the code (`#154`) | The correction of 2026-12-27 was made here and in `tests/test_spectra.py`, and `signal/spectra.py` went on saying **eight inherited** four times: three in its module docstring and once inside `WELCH.source`, two sentences after that same string says seven. Every assertion in the test file passed throughout, because **none of them reads the file** — the four counts are asserted over objects, and the objects were never wrong. Corrected, and a test now reads the module's own text: it must say *seven* where it names what the referent inherits, with the word taken from `INHERITED_FROM_SCIPY` rather than typed, and the English word for 8 must appear nowhere in that file — `CA-12`'s eight is a real count and belongs here or beside the other three in the test, where it cannot be read as the inherited one. **No value, figure or written byte changes**: `WELCH.source` reaches no output file, checked by grep over the 2026-12-28 run of `neuroprofile features` on the real copy, and the two digests of that run are unchanged after this edit. `PRD-003` stays `done` |
| 2026-12-27 | **`CA-9` ticked by the owner** | He ran the layer against the real downloaded copy himself and read every figure the criterion names: 1,260 in, **13 rejected**, spread **3, 2, 2, 2, 2, 2, 0** across six participants, 1,247 out, five bands each with its attenuation, 18 footings none failed. He extracted the command from the logbook entry that quotes it, and an agent's run from a different checkout hours earlier read the same, so the criterion's **second job** — the first independent reproduction of the 13 — is done with it. That agent's first run refused all 1,260 epochs on an `FP1`/`FP2` defect of story #119 that the whole suite was blind to, which is the failure this criterion exists for. **Both owner-only criteria are now met**; the PRD is **not** `done`, because stories #121 and #122 are unstarted and `RF-12` and `RF-17` have no code |
| 2026-12-27 | `RF-15`'s inherited count, **eight → seven** | A miscount in the explanatory sentence, found while verifying story #117's pull request, which flagged the gap between `CA-12`'s eight and its constant's nine. Counted against `scipy.signal.welch`'s signature: four passed, seven inherited. `CA-12`'s eight and the constant's nine are both right about something else and stand. **No requirement changes** |
| 2026-12-24 | **`epic: 116`**, and six stories cut | `workflow.md` steps 4 and 5, on the owner's instruction and hours after step 3. The epic is [#116](https://github.com/Alimander73/NeuroProfile/issues/116) and the stories are #117 to #122, cut in dependency order and each named by what becomes possible: the spectrum and its parameters; rejection and the count per band; band power per channel and per region; the attenuation measured and carried; the footing operator; provenance, refusals and the caveats. **Every one of the eighteen requirements is cited exactly once**, and every criterion but `CA-9` and `CA-10`, which are the owner's. #117 and #118 depend on nothing and can run in parallel; #122 depends on all. No code yet: a story is an issue until a branch and a pull request answer it |
| 2026-12-24 | **`status: ready`** | `workflow.md` step 3, the owner's alone, taken the same day the four questions of §8 were answered and hours after `Q-017` closed against this document's own reading. No blocking question remains: of the five still open — `Q-004`, `Q-005`, `Q-006`, `Q-008` and `Q-016` — none governs what this layer does, and §3's first exclusion is where that bound is written. Nothing else changed: no requirement, no criterion and no figure, `epic` is still `null` and no story is cut |
| 2026-12-24 | **`RF-18`** and **`CA-15`** added; §8 D answered, **`CA-10` met** | The owner answered §8 **D** with option **D2**: `scipy` computes the spectrum, declared by the story that first needs it as `scipy>=1.18` and called from one named place. **`ADR-0006` is not amended**: D1 was right only if the referent computed its PSD through MNE, and the reading shows it uses MNE once, to read a `.fif`, while the spectrum is `scipy`'s — so the argument that decided that ADR points here at `scipy`, and two MNE call sites still means two. `scipy` was never a new install, only an **undeclared** one: present as MNE's transitive dependency and named in no `pyproject.toml`, which is `ADR-0002` point 6's own shape and `tzdata`'s. D3 was live and was discarded for proving nothing about equivalence while turning `RF-15`'s eight parameters into a specification somebody must re-implement. With this, **all four of §8's questions are answered and `CA-10` is met**; the PRD stays `draft` because moving it to `ready` is workflow step 3 and the owner's |
| 2026-12-24 | **`RF-17`** and **`CA-14`** added, `RF-9` and `RF-11` amended; §8 C answered | The owner answered §8 **C** — `Q-012`'s unfinished half — with option **C3**: a feature is `log10(power / footing)`. Three reasons, the construct's first: `Q-002` chose load **relative to the individual's own capacity**, and a difference of absolute powers keeps that individual's scale inside the number, which is what `C-1` must survive. Second, the footing passes through the same filter and grid, so a ratio **cancels the band's attenuation** — exactly where the within-band shape matches, approximately otherwise — while a difference is multiplied by it, which bites hardest in the two bands `Q-014` flagged. Third, band power is multiplicative and a logarithm is the scale where doubling and halving are the same distance from rest. **Nothing is lost**: `RF-11` now carries the footing's **value** per band, so the referent's `cur - base` is reconstructible exactly and a figure compared with the 0.269 is that reconstruction, said out loud. The 5-against-59 segment asymmetry of `RF-15` is named as a caveat the operator carries and does not fix. **D stays open**, so `CA-10` is unmet and the PRD stays `draft` |
| 2026-12-24 | **`RF-16`** and **`CA-13`** added; §8 B answered | The owner answered §8 **B** with option **B3**: the band power is computed **per channel** — 19 × 5 = 95 figures — and the referent's five regions are **derived from it by a mean**, 25 more. The derivation is exact rather than approximate, which is the whole reason the option is cheap: the referent estimates its PSD per channel (line 370) and averages into a region with `np.nanmean` (line 386), so a derived region figure **is** its figure. Two conditions came with the answer and are written into the requirement: the map is `ROI_CHANNELS` verbatim through the referent's own alias table, which assigns **19 of 19** of `DS-003`'s channels, and a region is the **mean of powers**, never the power of a mean. **B1** was live and was discarded for making the topographic claim where nothing downstream can undo it; **B2** for leaving the aggregation unwritten and the 0.269 comparison unavailable. **C and D stay open**, so `CA-10` is unmet and the PRD stays `draft` |
| 2026-12-24 | **`RF-15`** and **`CA-12`** added; §8 A answered, with its worked example and its precondition corrected in place | The owner answered §8 **A** with option **A1 and the parameters stated**: Welch, the referent's own `nperseg` expression — 500 samples, 2.0 s at 250 Hz — and the seven defaults it inherits written out instead, because `scipy>=1.10` is unpinned upstream and the eight values were resolved against this repository's 1.18.1 with no check that any is stable since 1.10. Inherited, an upgrade moves a number and nothing fails; written, a test does. Same argument as `RF-7` and as `Q-014`'s option D. The grid it fixes is 0.5 Hz, which makes `Q-014`'s caveat countable — three of `delta`'s six bins are at or below the filter's 2 Hz corner — and leaves a 5-against-59 segment asymmetry between an epoch and its footing for §8 C to inherit. **B, C and D stay open**, so `CA-10` is unmet and the PRD stays `draft` |
| 2026-12-23 | **`RF-14`** and **`CA-11`** added, `RF-6` and `RF-10` amended, §8 rewritten | `Q-017` closed the same day it was raised by this PRD's own drafting, with option **D** and option **B**'s consequence, and it closed **against the reading this document applied**: the reference window is judged, `100 µV` transfers unchanged because an RMS does not grow with the window, `35` rescales to **350 of 15,000** because a sum does, and a failed footing falls back to `RF-10`'s floor named per participant rather than out of the set. Measured first, which is what made closing it cheap: zero of eighteen footings fail, worst `sub-004` at 1.053 % against 2.3 %, loudest `sub-005` at 50.57 µV against 100. Requirements are never renumbered, so `RF-6` keeps its thresholds and gains a dated note saying it governs epochs. `main` itself asked for this: `Q-017`'s closure records that merging this PRD unchanged would put a contradiction into it |
| 2026-12-23 | Created, `draft` | Written the day after `Q-007` and `Q-014` closed, so that the decisions precede the code (`workflow.md`). Both closures say in terms that they do not write this PRD and that their obligations are documentation until a PRD carries them: `RF-2` to `RF-8` are where they stop being documentation. `Q-012`'s unfinished half — the operator, not the footing — is raised in §8 rather than answered, as are the estimator, the aggregation and the library `ADR-0006` reserves to this PRD. Nothing here decides science: the frequency bands are `Q-014`'s, the thresholds are `Q-007`'s, the footing is `Q-012`'s, the filter is `Q-013`'s and the single dataset is `Q-001`'s |
