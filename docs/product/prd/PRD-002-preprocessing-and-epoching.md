---
id: PRD-002
status: done
priority: high
depends_on: [PRD-001]
epic: 57
---

# PRD-002 — Preprocessing and epoching: `DS-003`'s calc windows, labelled and leak-free

## 1. Problem

This repository can say what is inside `DS-003` and cannot produce **one segment of signal**.
`PRD-001` reports participants, sessions, channels, the sampling rate, recordings and events, all
from the dataset's own metadata. Nothing cuts an epoch, so step 2 of the
[analysis cycle](../../architecture/overview.md) is `planned` and so is everything after it.

**The problem was never "write an epocher".** It is that an epocher written before 2026-12-11 would
have produced a plausible number about the wrong seconds, and this project has the receipt: for most
of 2026-12-10 its own documents stated that the underscored row of `DS-003`'s events table was the
question's onset. It is the **input box, six seconds later**, and the question's onset is marked by
nothing. A six-second window from the row that carries the label covers the period **after the
answer** — the label is present, the duration is 6 s, a number comes out, and the number is about
the wrong seconds.

Four questions had to close before this layer could exist, and all four now have: `Q-009` (what one
trial is), `Q-010` (whether the tutorial items count), `Q-011` (where the baseline is) and `Q-012`
(what a per-participant feature is normalised against). This PRD is the first one whose entire
purpose is to **execute decisions that are already written**, which is also why every acceptance
criterion below points at one.

The reader served is the one decided on 2026-12-09, the researcher exploring datasets, one step
further on: from *what is in this dataset* to *what can legitimately be cut out of it*.

## 2. Outcome

With `DS-003` on disk, from this repository, and **without inventing a single parameter**:

1. **Cut the calc window of every trial** — `[cue − 6.0 s, cue)` — with its label taken from the
   paired outcome row, exactly as `Q-009` fixed it.
2. **Keep 70 and 63 both reachable** behind an explicit flag, so that the footing of any later
   number is a choice somebody made and not a default nobody saw (`Q-010`).
3. **Cut the baseline window** — `[onset(started_tutorial_artihmetic), +60 s)` — per participant,
   and deliver it **beside** the epochs as a reference, never as a class (`Q-011`).
4. **Make the admissible normalisation the only easy one**: the reference window reaches whatever
   computes features, and a transform fitted on labelled trials is refused (`Q-012` and
   `validation-protocol.md`).
5. **Refuse loudly** anything derived from a different marker, a different duration or a different
   row, because every one of those failures looks like success.

The owner can tell whether it happened by running it against the real copy and reading four
numbers: 18 participants, 70 trials each, of which 7 tutorial and 63 main, and one baseline window
per participant.

## 3. Out of scope

Written so that nobody builds it by inference:

- **No model, no metric, no result.** A number is a later PRD and an experiment under
  [`workflow.md`](../../process/workflow.md)'s *Experiments are not stories*.
- **No feature extraction.** PSD, band power and anything else belong to a later PRD. This layer
  delivers **signal and the reference window**; computing a ratio against that window is the next
  layer's job. The division is deliberate: this PRD guarantees that the **right window** arrives,
  which is the part that was nearly got wrong.
- **No rejection, of recordings or of epochs.** `Q-007` is open, and this layer **reports** dropped
  samples per window and rejects nothing — the same stance that let `PRD-001` run with `Q-007`
  open, and the condition under which this one may too.

  *`Q-007` closed 2026-12-22, and this exclusion is unchanged.* The owner took option B: an epoch is
  rejected above **35 dropped samples** or above **100 µV RMS** over the 19 EEG channels, 13 trials
  of 1,260 on `DS-003`. **This layer still rejects nothing**, by `CA-6`, and the closure does not
  amend that: the per-window counts `RF-6` emits are what make the criterion applicable one layer
  later, and the layer that applies it is the one that first computes a number. The sentence above
  is left standing as the record of why this PRD could ship with the question open.
- **No artifact handling**: no ICA, no interpolation, no re-referencing. Each of those is a
  decision nobody has taken, and `DS-003` documents its linked-ear reference in prose only.
- **No second dataset.** `DS-003` alone, as `Q-001` left it. `DS-004` gates ingestion from COG-BCI
  and belongs to its own PRD.

## 4. Functional requirements

- **RF-1 — Signal is read through the `PRD-001` layer.** No path is built here, and
  `src/neuroprofile/signal/` receives data rather than finding it.
- **RF-2 — The trial table is derived from the events table**, giving per trial: the cue onset, the
  calc window, the answer window, the band, the outcome and `istutorial` — pairing cue to outcome
  first-in-first-out per band, as `Q-009` recorded.
- **RF-3 — The calc window is `[cue − 6.0 s, cue)`.** The 6.0 s is **not a parameter**: it is the
  protocol's presentation duration, and a different length is a different experiment.
- **RF-4 — The tutorial flag selects 70 or 63**, and neither is reachable without naming it.
- **RF-5 — The baseline window is `[onset(started_tutorial_artihmetic), +60 s)`**, one per
  participant, emitted beside the epochs and labelled as a reference, not as a condition.
  *Amended 2026-12-13 by `Q-015`'s closure:* where that window would reach into a labelled trial's
  calc window it is truncated in **samples**, which `RF-10` states. The 60 s is unchanged and still
  `Q-011`'s; what changed is what happens in the one sample where two correct windows meet.
- **RF-6 — Dropped samples are counted inside every window emitted**, from the dataset's own
  annotations, and reported. Nothing is rejected.

  *Implemented 2026-12-13 by story `#62`, with two things worth stating.* **Rows are not samples**:
  `DS-003` carries **9,032 annotation rows covering 18,543 samples**, and counts in this repository
  had reported the first number as if it were the second. And the count is the **intersection** of
  an annotation with the window, in samples, under the same half-open rule as every other window
  here — an annotation that ends exactly where a window begins contributes nothing, one that begins
  inside contributes the part that is inside, and the output says how many straddled an edge.
  Measured: **8,137** dropped samples inside the 1,260 calc windows, **1,163 trials (92.3 %)** with
  at least one, worst **113** of 1,500, and **1,207** inside the 18 reference windows. Nothing was
  rejected, which `CA-6` asserts and a count-of-trials-against-epochs tripwire enforces.
- **RF-7 — Filtering is applied with declared parameters**, which `Q-013` decided on 2026-12-11,
  and the parameters travel with the output:

  | Parameter | Value |
  | --- | --- |
  | method | IIR Butterworth |
  | order | **3** |
  | high-pass | **2.0 Hz** |
  | low-pass | **40.0 Hz** |

  These are the referent's published values, adopted for comparability with the only `C-1` figure
  this project has to beat. **The four values are not defaults and must not be changed without
  reopening `Q-013`**, and a test asserts that what the output declares is what was applied —
  parameters that travel but do not match are worse than none.

  Two consequences `Q-013` measured, which this layer records and does not act on: on a 2-40 Hz
  signal `delta` and `highbeta` are in part a measure of the filter, and residual 50 Hz mains is
  attenuated rather than excluded. **Which bands may be computed on this signal is `Q-014`** and
  belongs to the feature-extraction PRD; this layer computes none.

  *`Q-014` closed 2026-12-22, option D, and this requirement is unchanged.* All five of the
  referent's bands may be computed, and each band-power feature must carry **the measured
  attenuation of its band under the filter that produced it**. That obligation falls on the
  feature-extraction PRD, which does not exist; what it rests on is here, because `RF-7`'s parameters
  and phase already travel with the output and `MEASURED_RESPONSE` in `signal/filters.py` is where
  the attenuation is measured rather than computed.

  *Amended 2026-12-13 by story `#61`, which applied the filter and measured it.* Two things the
  four values above do not say, and both change what the filter is:

  - **The phase.** `ADR-0006` read the referent's `stage2_preprocess.py`: MNE's `method="iir"` is
    **zero-phase**, forward and backward, which squares the magnitude response. The same four
    values applied once or twice are two different filters — at either edge of the band, one pass
    leaves 50.00 % of the power and two leave 25.00 % — so the phase is part of the declaration and
    travels with the output. **Measured, not computed**: at 50 Hz, 14.25 % survives one pass and
    **2.03 %** the two that are applied, which supersedes the 20.8 % `Q-013` recorded from the
    arithmetic of a lone third-order stage.
  - **Which channels.** The owner decided on 2026-12-13, option A: the filter is applied to the
    channels `channels.tsv` declares as **EEG** and to no others. `DS-003` declares 19 EEG channels
    and five that are not — one ECG and four MISC, with no unit at all, one of them a constant and
    two at a rail for most of the recording — and a band-pass over a constant returns zeros that
    look exactly like clean signal. The output says which rows it left behind. Measured the same
    day: **the ECG channel is `D1` in seven participants and `D3` in eleven**, so the selection is
    read from the dataset's own declaration and never from a channel's name or position.
- **RF-8 — It refuses, with the reason, rather than guessing:** a missing block marker; a cue with
  no paired outcome; a window that would begin before the recording starts; and the **duplicate
  `started_arithmetic`** that `sub-006` and `sub-008` carry, which has to be handled explicitly
  because taking the wrong one of the two moves a whole block.
- **RF-9 — Every epoch carries its provenance**: participant, trial index, band, `istutorial`,
  window bounds, filter parameters and the dataset version from the manifest. An epoch that cannot
  say where it came from is not reportable under `CLAUDE.md`'s "nothing is invented".
- **RF-10 — A reference window and a labelled window share no sample.** Added 2026-12-13 by the
  owner's closure of `Q-015`, option E. Where the baseline window of `RF-5` would reach into a calc
  window of `RF-3`, it keeps every sample that is **not** inside a labelled window, and **declares
  the truncation**: that it happened, how many samples it cost, and against which trial. Stated in
  samples rather than seconds because that is where it is decidable — measured on the real copy, the
  two windows overlap in **two** participants in seconds and in **one** in samples, by **one sample
  of 15,000**, and a rule in seconds would shorten the other participant's reference to remove
  nothing. A window that was shortened and does not say so is the silent difference this repository
  exists to refuse.

## 5. Non-functional requirements

- **RNF-1 — The filesystem boundary of `PRD-001` holds.** Only `src/neuroprofile/data/` touches
  files; `src/neuroprofile/signal/` takes arrays and returns arrays. `PRD-001`'s `CA-5` already
  asserts this and must keep passing.
- **RNF-2 — No network, from any module in this layer.**
- **RNF-3 — No module asks which operating system it is on**, and a test asserts it (ADR-0002).
- **RNF-4 — `mypy` strict, no per-file exceptions.**
- **RNF-5 — The suite runs with `data/raw/` absent**, on fixtures that are built rather than
  mocked.
- **RNF-6 — Deterministic.** The same recording and the same parameters produce bit-identical
  epochs, because an experiment record that cannot be reproduced is a diary.

## 6. Acceptance criteria

Each one points at a decision already written, and the last two are the owner's.

- **CA-1 — An epoch anchored on the labelled row fails a test.** This is the obligation `Q-009`
  created and left untracked except in prose; this criterion is where it becomes code.
- **CA-2 — A cue with no paired outcome is refused**, named, and never silently dropped — because a
  silently dropped trial changes the denominator of every later number.
- **CA-3 — 70 and 63 are both reachable and neither is silent.** A test fails if the tutorial flag
  is ignored, and a test asserts the counts are 70, 7 and 63 on a fixture.
- **CA-4 — A baseline window derived from anything but `started_tutorial_artihmetic` + 60 s fails a
  test**, including the plausible wrong answer: stretching it to the first trial, which is **66 s**
  and wrong by exactly the six seconds the first question was on screen.
- **CA-5 — A per-participant transform fitted on labelled trials fails a test.** `Q-012` deferred
  that option and `validation-protocol.md` forbids it until it has a rule of its own; this is the
  assertion both documents say they are owed.

  ***Implemented 2026-12-13 by story `#63`, in two halves.*** `signal/normalisation.py` holds the
  samples: a footing comes from the reference window only, and asking for one over labelled trials
  — a trial, a list of them, the whole `Epochs` container, or a bare array — is **refused with its
  reason**, naming `Q-012`, the protocol's `C-1` rule, what the leak is, and the admissible path.
  `validation.normalisation_violations` holds the rule: it judges a **declaration** of what a
  transform was fitted on and never touches an array, so `CA-7` still holds. The two cross in a
  test, as `violations` and the splitters do. **The limit, stated rather than implied:** nothing
  prevents concatenating `epoch.data` by hand; what is enforced is the named path, the refusal and
  the assertion, and claiming a sandbox would be an overclaim.

  **Raised as `Q-016` on 2026-12-13, the same day.** The protocol writes this rule under claim `C-1`
  and says nothing about `C-2` or `C-3`, where the participant may legitimately appear on both
  sides. The checker applies the same rule to each — the strict direction — and the owner's answer,
  option D, was to **give that reading a question number rather than confirm it or change it**. The
  behaviour is unchanged and provisional; it is settled when a dataset supporting `C-2` is on disk.
  Measured: `DS-003` has no session level, so nothing can run under `C-2` today.
- **CA-6 — Dropped samples are reported per window, and nothing is rejected.** A test fails if any
  epoch is dropped by this layer for any reason.
- **CA-7 — The whole suite passes with no network and with `data/raw/` absent.**
- **CA-8 — *Owner only.* The owner ran this layer against the real downloaded copy** and the counts
  match: 18 participants, 70 trials each, 7 tutorial and 63 main, one baseline window per
  participant. As in `PRD-001`, this is the criterion that separates a layer that works from one
  that passes its own fixtures.

  ***Ticked 2026-12-13 by the owner***, who ran the walk over all 18 `*_events.tsv` of the
  downloaded copy and read the three verdict lines: `participants: 18`, `all 70/7/63: True`,
  `one 60.000 s baseline each: True`. The agent had run the same command, and that is **not** what
  this criterion asks: it asks that the owner did. The command is in the logbook entry for this
  tick, so the figures travel with what produced them.
- **CA-9 — *Owner only.* The owner closed `Q-013`**, so the filter parameters in `RF-7` are a
  decision and not a default.

  ***Ticked 2026-12-11 by the owner***: option A, the referent exactly — IIR Butterworth, order 3,
  2.0-40.0 Hz. `RF-7` carries the four values and `Q-013` carries the cost. The criterion asked that
  they be a decision rather than a default, and the record shows the alternatives that were live
  when it was taken, including the one rejected on sight.
- **CA-10 — No sample index appears in both a reference window and a labelled window**, and a test
  fails if one does. Added 2026-12-13 with `RF-10`, on `Q-015`'s closure. Asserted over the output
  and not over the arithmetic that produced it, because the sampling convention is story `#60`'s to
  fix and this criterion must hold under any of them. The test fails too if a truncated reference
  window does not say that it was truncated: `Q-012` normalises against that window, and a reference
  that quietly changed length is a divisor nobody can reconstruct.

## 7. Scientific dependencies

**Datasets assumed:** `DS-003` (OpenNeuro `ds007262` v1.1.0) and no other.

| Question | Status | Does it block this PRD? |
|---|---|---|
| [`Q-002`](../../science/open-questions.md) — what the label is | closed 2026-12-09 | No. It **is** the label: `difficulty_range`, nominal item difficulty, never experienced load |
| `Q-009` — what one trial is | closed 2026-12-10 | No. It is `RF-3` and `CA-1` |
| `Q-010` — do the tutorial items count | closed 2026-12-11 | No. It is `RF-4` and `CA-3`: 70 primary, 63 reported beside it |
| `Q-011` — where the baseline is | closed 2026-12-11 | No. It is `RF-5` and `CA-4`, and it is **not** a class |
| `Q-012` — the normalisation reference | closed 2026-12-11 for the first pipeline | No. It is `CA-5`, and the window is `Q-011`'s |
| `Q-003` — which split | closed 2026-12-08 | No. No split is built here, but `CA-5` exists because `C-1`'s rule reaches into this layer |
| `Q-007` — what rejects a recording | **closed 2026-12-22** | **No, and it did not block it while open either, only because this layer rejects nothing.** `RF-6` and `CA-6` are what make that true rather than claimed, and they are unchanged by the closure: the thresholds option B adopted are applied one layer later |
| `Q-004`, `Q-005` — the baseline to beat, and the metric | **both closed 2026-12-29**, option A in each | No, and neither did while open: this PRD produces no number to compare. What they fix lands on the PRD that first computes a metric |
| **`Q-013`** — the filter band and method | **closed 2026-12-11** | **No longer.** `RF-7` carries its four values and `CA-9` is ticked |
| `Q-014` — which bands may be computed on a 2-40 Hz signal | **closed 2026-12-22**, opened by `Q-013`'s closure | **No**, and it never did: this PRD computes no features. Option D leaves an obligation on the feature-extraction PRD, and the thing that obligation reads — the filter's measured response, travelling with the output — already exists here |
| **`Q-015`** — may the reference window share samples with a labelled trial | **closed 2026-12-13**, opened the same day by `#59`'s `CA-8` walk | No. It **is** `RF-10` and `CA-10`, and story `#60` applies them |

A collision of words this PRD inherits and must not blur: `Q-004`'s **baseline** is a trivial score
a result must beat; `DS-003`'s **baseline** is a rest condition. This document means the second one
everywhere.

## 8. Open questions

**One blocks, and it is the reason this PRD is `draft`:** `Q-013` — the filter band and method.
Everything else it depends on is closed.

> *Closed 2026-12-11.* `Q-013` was decided the same day it was opened: option A, the referent
> exactly, order 3, 2.0-40.0 Hz. **Nothing blocks this PRD now.** Its closure opened `Q-014` —
> which bands may be computed on a 2-40 Hz signal — which does **not** block this PRD, because this
> layer extracts no features. The sentence above is left standing as the record of why the PRD was
> written `draft`.

Moving this PRD to `ready` is [workflow](../../process/workflow.md) step 3 and **the owner's
alone**, as it was for `PRD-001` on 2026-12-10.

> ***Moved to `ready` 2026-12-11 by the owner.*** He reviewed the five exclusions of §3 and kept
> them as written. Nothing in this PRD decides science: the calc window is `Q-009`, the 70/63
> footing is `Q-010`, the baseline window is `Q-011`, the normalisation reference is `Q-012`, the
> filter is `Q-013` and the single dataset is `Q-001` — all six closed by the owner before this
> document asked for anything.
>
> **The exclusion that was actually open was artifact handling**, and it was kept on evidence rather
> than on preference: the reference pipeline's `stage2` block declares **four keys and all four are
> the filter** — no ICA, no interpolation, no re-referencing, no notch, no resampling. Keeping §3's
> exclusion therefore matches the referent, which is the same comparability argument as `Q-010` and
> `Q-013`. *The limit of that evidence, stated:* it comes from the configuration that parameterises
> `stage2`, and `stage2.py` itself was never read.
>
> ***Corrected 2026-12-13, having read it.*** `analysis_pipeline/stage2_preprocess.py` (34,678 B) was
> obtained and read. **It imports `mne.preprocessing.ICA` and runs `fastica`** — so the sentence above,
> *"no ICA"*, was stated more strongly than its evidence allowed: a `stage2` config block holding only
> filter keys did not mean the stage only filters. The **conclusion stands and now rests on a
> measurement**: ICA is gated by `--run-ica`, declared `action="store_true"` and therefore **off by
> default**, and the baseline profile's `stage2` block does not set it. So the run behind the figure
> this project compares itself against had no ICA — but the capability exists upstream, one flag away,
> and §3's exclusion is this project's choice rather than an absence in the referent.
>
> Three other facts the same file settles. The referent **reads BrainVision with
> `mne.io.read_raw_brainvision`** and **filters with MNE's own IIR path** —
> `method="iir", iir_params={"order": 3, "ftype": "butter"}` — whose default phase is **zero**, so the
> magnitude response is **squared**. `RF-7`'s four values therefore do not by themselves reproduce the
> referent's filter, and story `#61` must match the **application** as well; this is recorded here
> because `Q-013` adopted those values *for comparability*. And `stage3`'s own block confirms
> `window_mode: calc_fixed`, `fixed_window_s: 6.0` — `RF-3` — alongside
> `max_dropped_samples_eeg: 35.0`, the per-trial threshold `Q-007` records as a referent and §3
> deliberately does not adopt.
>
> ***Corrected again 2026-12-29, under issue*** `#153`, ***and this time against three of the five.***
> The correction above fixed *"no ICA"* and left *"no interpolation, no re-referencing, no notch"*
> standing on exactly the evidence it had just declared insufficient — a `stage2` config block holding
> only filter keys. Read first-hand, on a copy with a digest (**34,678 B**, `sha256 78a40256…`,
> `HTTP 200`, branch `main`; the full reading, with line numbers, is in
> [`2026-12-29T1251-stage2-read-with-a-digest.md`](../../logbook/2026-12/2026-12-29T1251-stage2-read-with-a-digest.md)):
>
> | Claim | What the file does | Line | Holds? |
> | --- | --- | --- | --- |
> | no ICA | `--run-ica`, `store_true`, **off** by default; profile does not set it | 735, 428 | **yes** |
> | no resampling | nothing resamples EEG | — | **yes** |
> | no notch | `--eeg-notch-hz` **`default=50.0`**, enabled at 250 Hz → **it runs** | 707, 390-393 | **no** |
> | no interpolation | `--eeg-interpolate-bads` **`default=True`**, acting on any channel the file's own detector flags | 722-728, 418-423 | **no** |
> | no re-referencing | `set_eeg_reference("average", projection=False)`, **behind no flag** | 426 | **no** |
>
> **ICA survived the 2026-12-13 correction because it is a capability that is *off* by default; these
> three are *on*.** The run profile's `stage2` block overrides none of them. So the paragraph above is
> right that the exclusion was kept on evidence and **wrong about what the evidence said**: on this
> reading §3's exclusions are a **divergence** from the referent rather than a match with it, which is
> the reverse of the comparability argument the owner kept them on. **§3 is not amended and no
> requirement moves**: this PRD is `done`, changing its scope is the owner's, and what this reading
> owes him is the finding and its consequence for `C-1`, not a fix. What `RF-7` rests on is unaffected
> and was re-verified the same day — see `ADR-0006`'s 2026-12-29 note.
>
> *One further observation from the same reading, recorded because it touches this layer's inputs and
> nothing in §3 anticipates it:* the referent applies a **per-participant, data-dependent 10⁶ scale
> factor** to the EEG, inferring volts or microvolts from the data itself, and on `DS-003` it rescales
> **15 of the 18 participants and leaves 3 unchanged**. This pipeline applies no data-dependent
> scaling at all. *Measured, with its program, in the entry above; it is an* **observation**, *the
> consequence for* `C-1` *is an* **inference**, *and both are the owner's.* **Filed as issue** `#160`
> *on 2026-12-29 so that it is not rediscovered, with three ways to close it and none of them taken
> here.*
>
> **`epic` stays `null` and no story is cut yet, deliberately.** *(Resolved 2026-12-13: the factory
> decision was taken, `epic` is now `#57` and six stories are cut — `#58` to `#63`. The paragraph
> below stands as the record of why they were not cut on 2026-12-11.)* Steps 4 and 5 wait on a decision
> this PRD does not contain: its stories are the first in this repository that **decide no science**,
> which is the condition `ADR-0004` recorded on 2026-12-11 for building the orchestrator and
> creating the first agent. Cutting them before that decision would settle it by omission — the
> drift that amendment exists to prevent. `ready` is therefore honest about this PRD and silent
> about where its work runs.

Recorded as *not* open, because each was asked and answered while writing this:

1. **Whether the normalisation itself belongs here.** It does not. This layer delivers the
   reference window and refuses the inadmissible fit; computing a ratio is the feature layer's.
   Splitting it this way keeps the part that was nearly got wrong — *which* window — in the layer
   whose tests are about windows.
2. **Whether to inherit the reference pipeline's per-trial QC thresholds.** No. They are recorded in
   `Q-007` as a referent and not adopted, and this layer rejects nothing.

   *Amended 2026-12-22 by `Q-007`'s closure, and the answer for this PRD is the same.* The owner
   adopted `max_dropped_samples_eeg: 35.0` — the per-trial threshold — **and a second criterion the
   referent does not have**, `RMS > 100 µV`. Neither is inherited **here**: this layer rejects
   nothing, and what changed is that the threshold now exists to be applied downstream instead of
   sitting unadopted. The referent's **stage-1 participant** thresholds remain not adopted and
   unmeasured on `DS-003`.
3. **Whether `sub-008` should be excluded**, being an outlier on two axes at once (1,331 s of task
   against `sub-001`'s 538, and 2,897 dropped samples against 236). **No** — that is exactly the
   inherited-QC mistake `PRD-001` refused to make, and `data_quality_overall` says `pass` for all
   18. It is `Q-007`'s to decide, with the proportion rejected per condition reported.

## 9. History

| Date | Change | Reason |
|---|---|---|
| 2026-12-22 | `Q-014` closed; **no requirement or criterion of this PRD changed** | The owner took option D: all five of the referent's bands are computed and **each band-power feature carries the measured attenuation of its band under the filter that produced it**, so an omitted caveat is detectable. Recorded here because `RF-7` names this question and §7's table carried it as open. The obligation falls on the feature-extraction PRD, which does not exist and which **this closure does not write**; what it will read is already here, since `RF-7`'s parameters and phase travel with the output and `MEASURED_RESPONSE` measures the response instead of computing it |
| 2026-12-22 | `Q-007` closed; **no requirement or criterion of this PRD changed** | The owner took option B — an epoch is rejected above **35 dropped samples** or above **100 µV RMS** over the 19 EEG channels, **13 trials of 1,260, 1.03 %**, in six participants. Recorded here because §3's *no rejection* exclusion and §7's question table both named this question, and both are now annotated rather than left stale. `RF-6` and `CA-6` stand: this layer still rejects nothing, and its per-window counts are what make the criterion applicable one layer later. The reporting half of the decision — the proportion rejected per condition, beside any result — went into `validation-protocol.md`, not here |
| 2026-12-13 | **`CA-8` ticked by the owner and this PRD moved to `done`** | The owner ran the layer against the real downloaded copy and read 18 participants, 70 trials each, 7 tutorial and 63 main, and one 60.000 s baseline window per participant. With the six stories of epic `#57` closed and both owner-only criteria ticked — `CA-9` on 2026-12-11, `CA-8` today — every criterion of this PRD is met. The epic is closed with it |
| 2026-12-13 | Story `#63` implemented: a transform fitted on labelled trials is refused | `CA-5`, and the part of `RF-5` that makes the admissible option reachable. Closes the last story of epic `#57`. Two halves: `signal/normalisation.py` refuses to hand labelled trials to a fit, naming `Q-012` and the protocol; `validation.normalisation_violations` judges a declaration without touching an array, so the rule holds with `data/raw/` absent. Both documents that said they were owed this assertion — `Q-012`'s *"owes the test that enforces it"* and the protocol's *"this rule is prose and nothing asserts it"* — are updated rather than left stale. Open and flagged: the rule is written under `C-1` only, and the checker's extension of it to `C-2` and `C-3` is the module's reading, awaiting the owner |
| 2026-12-13 | Story `#62` implemented: dropped samples are counted and nothing is thrown away | `RF-6` and `CA-6`. `data/events.py` reads the annotations as **counts** (`Dropout`, `Dropouts`) and `signal/windows.py` counts the **intersection** with each window, epochs and reference alike. Found on the way: **rows are not samples** — 9,032 annotation rows cover 18,543 samples, and `Q-007`'s denominator had been the row count; corrected there, with the figures it changes. Every row's `duration` agrees with its `dropped_samples` count at 250 Hz in all 18. Nothing is rejected: a window that is **100 % dropped samples is still emitted**, a participant built to look unusable keeps every epoch, and a tripwire refuses to return fewer epochs than the table has trials, naming `Q-007` as the reason. The annotations must come from the same events table as the trials, so reporting zero by passing none is not available |
| 2026-12-13 | Story `#61` implemented: the filter travels with what it filtered | `signal/filters.py` declares what a filter is and `signal/filtering.py` applies it, the second and last of `ADR-0006`'s call sites. 29 tests on synthetic sinusoids, so attenuation is computed from input and output rather than eyeballed. The parameters are not an argument any caller passes: filtered samples carry the filter that made them and `epoch_recording` reads it off the signal, so `RF-7`'s *declared equals applied* holds **by construction**. The response was measured rather than computed, which corrected two figures `Q-013` had recorded from the arithmetic of a lone third-order stage: at 50 Hz **14.25 %** of power survives one pass and **2.03 %** the zero-phase application, not 20.8 % and 4.3 %. The owner chose option A for channels: 19 EEG filtered, the other five named and left. Found while measuring: **the ECG channel is `D1` in seven participants and `D3` in eleven**, and `Samples` claimed `V` for five channels that declare no unit — a defect in `#58` fixed here, so a unit is now carried per channel |
| 2026-12-13 | Story `#60` implemented: windows are cut, and say which samples they were | `src/neuroprofile/signal/` exists. Requirements `RF-5`, `RF-8` in its remaining part, `RF-9`, `RF-10` and `RNF-6`, with criteria `CA-4` and `CA-10`. 26 tests on a recording whose every sample carries its own index, so a window off by one comes out as the wrong number. **The convention is the exact half-open rule** — `ceil(a·rate)` to `ceil(b·rate)` — chosen because it is the one under which `RF-10` is decidable and the one `Q-015` was measured in, not because it changes the count: six seconds is a whole number of sample periods, so **all 1,260 real windows are 1,500 samples** either way. `Reference` carries **no band, no label and no class field at all**, which keeps `Q-011`'s decision by making the alternative unrepresentable. On the real copy: 1,260 epochs of 1,500 samples, references of 15,000 except `sub-003`'s 14,999, truncation declared, and no sample shared with any labelled window. One refusal added that `RF-10` implied and nobody had written: a labelled window strictly **inside** a reference is refused rather than patched, because a window with a hole in the middle is not a window |
| 2026-12-13 | Story `#58` implemented: the samples can be read | `src/neuroprofile/data/brainvision.py` and 25 tests. Requirement `RF-1`, `RNF-2` to `RNF-4`, criterion `CA-7`, and `PRD-001`'s `CA-5` under pressure for the first time. A `Recording` in, a frozen `Samples` out: a `numpy` array of `(channels, samples)` **in volts**, with the names, the rate and the unit beside it. `ADR-0006`'s boundary is now a **test** — only `MNE_ALLOWED` may import MNE — seen to fail against a real `signal/` module that imported `mne` and took a `Path`. The header's claims are checked rather than believed: the declared variant, the channel count **against the binary's exact size**, the rate against the sidecar, the names against `channels.tsv`, and a `DataFile` that points anywhere but beside the header. MNE reads a header declaring four channels over a binary holding three **without complaining**, which is why the size check exists. MNE is **BSD-3-Clause**, verified from the installed `LICENSE.txt`; the environment goes from 10 to 39 packages, `pooch` and `mne.datasets` join the network check's banned list, and `macos-latest` returns to the pull-request matrix with `ADR-0001` amended rather than left stale |
| 2026-12-13 | `Q-015` closed: **`RF-10`** and **`CA-10`** added, `RF-5` amended | The owner took option **E** the day the walk opened the question: a reference window and a labelled window **share no sample**, the baseline is truncated in **samples** where they meet, and the truncation is declared. Stated in samples because that is where it is decidable — two participants overlap in seconds, **one** in samples, by **one sample of 15,000**. Rejected: **A**, the same rule in seconds, which would shorten `sub-008`'s reference to remove nothing; **B**, dropping the first trial of the two participants, which would spend `CA-3`'s *70 / 7 / 63 identical in all 18* on five milliseconds of timer jitter; **D**, report and change nothing, which leaves the guarantee resting on whoever reads the report. **C** was dissolved by measurement rather than rejected. Requirements and criteria are never renumbered, so `RF-10` and `CA-10` are new numbers and nothing above moves |
| 2026-12-13 | `CA-8` **walked** after `#59`, and it found two things | Run by the agent on the owner's explicit, exceptional instruction; **the tick stays the owner's** and is recommended at the closure of epic `#57`. What holds: 18 of 18, 70 / 7 / 63, seven bands, every window 6.0 s, one baseline of 60.000 s each, no window overlapping its neighbour or passing the end of the recording, and the answer window equal to `response_time` in **1,260 of 1,260** — a check against a column the trial table never reads. What it found: the baseline window and the first calc window **overlap by 1.374 samples in `sub-003` and 0.084 in `sub-008`** (timer jitter puts the first cue at 65.994504–66.028216 s rather than 66.000), written up as **`Q-015`** and not fixed; and dropped samples sit inside **92.3%** of calc windows while the referent's `max_dropped_samples_eeg: 35.0` would reject only **11 of 1,260**, recorded in `Q-007`. Both belong to `#60` and `#62`, not to `#59` |
| 2026-12-13 | `ready` → **`in-progress`** | `workflow.md`'s state once step 6 begins, as `PRD-001` moved when `#27` was implemented. The first code of this PRD is on disk |
| 2026-12-13 | Story `#59` implemented: the trial table | `src/neuroprofile/data/trials.py` and 34 tests. Requirements `RF-2`, `RF-3`, `RF-4` and the part of `RF-8` that is about the table; criteria **`CA-1`**, **`CA-2`** and **`CA-3`**. The calc window is `[cue − 6.0 s, cue)` and `CA-1` discharges in code the obligation `Q-009` left in prose on 2026-12-10. Pairing is first-in-first-out **per band**, which measured on all 18 agrees exactly with adjacency and is implemented as decided regardless. Three refusals the issue asked for — an unpaired cue, a missing block marker, the duplicate `started_arithmetic` — and one more it did not: a calc window that would begin before second 0. Measured against the real copy: **18 of 18, 70 / 7 / 63 identical, seven bands, every window exactly 6.0 s**, and the duplicate marker of `sub-006` and `sub-008` recorded as an **empty block** rather than chosen between. `CA-8` stays the owner's |
| 2026-12-13 | `ADR-0006`: **MNE as a tool, not as the architecture**; `#58` unblocked | The structural choice `#58` was opened `blocked` on. MNE may be called from **two places only** — reading in `#58`, filtering in `#61` — and no MNE object crosses into `src/neuroprofile/signal/`, which a test asserts, so `RNF-1` and `RNF-6` survive. What decided it was the filter and not the reader: the referent's `stage2_preprocess.py` applies `RF-7`'s values **zero-phase**, which squares the magnitude response, so the four values alone do not reproduce the filter `Q-013` adopted for comparability. `RF-7`'s output now declares the phase beside the four values |
| 2026-12-13 | **`epic: 57`**, six stories cut: `#58`–`#63` | `workflow.md` steps 4 and 5, which waited two days on a decision this PRD does not contain. The factory's shape was decided on 2026-12-13 — `ADR-0004`'s third amendment and `ADR-0005` — so cutting these stories no longer settles it by omission. Sliced as: read the samples (`#58`, **`blocked`** on a structural choice reserved to the owner), the trial table (`#59`, independent of `#58` and startable today), cut the windows (`#60`), the filter (`#61`), dropped samples (`#62`), refuse the leaky fit (`#63`). `CA-8` stays the owner's and `PRD-002` cannot reach `done` without it |
| 2026-12-11 | `draft` → **`ready`** | `workflow.md` step 3, the owner's alone. He reviewed §3's five exclusions and kept them; the one genuinely open — artifact handling — was kept on the evidence that the referent's `stage2` declares only the four filter keys. **`epic` stays `null` and no story is cut**: steps 4 and 5 wait on the factory decision, because these are the first stories here that decide no science, which is `ADR-0004`'s condition for the orchestrator |
| 2026-12-11 | `Q-013` closed, `RF-7` carries its values, `CA-9` ticked | The owner took option A, the referent exactly: IIR Butterworth, order 3, 2.0-40.0 Hz. **Nothing blocks this PRD now**, and it stays `draft` because moving it to `ready` is `workflow.md` step 3 and the owner's alone. The closure opened `Q-014` — which bands may be computed on a 2-40 Hz signal — which does not block this PRD, because this layer extracts no features |
| 2026-12-11 | Created, `draft` | Written the same day `Q-010`, `Q-011` and `Q-012` closed, so that the decisions precede the code (`workflow.md`). `Q-013` opened while writing it: `RF-7` needs filter parameters, and defaulting them silently is what this repository's rules exist to prevent |
