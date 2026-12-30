# Current state

**Where the work stands.** This file was `CLAUDE.md`'s *Current state* section until 2026-12-30, and
its contents moved here **unedited**. The reason is in
[`../tests/test_canon_size.py`](../tests/test_canon_size.py): the canon is loaded in every session
and is the most expensive text in the project, so it carries the **rules**, which change slowly. The
state changes with every piece of work, and it had grown to 60 % of the canon — **4,804 bytes against
3,147 of rules** — which is why three separate edits in one evening had to pay for a fact by deleting
another.

**What belongs here**: what is done, the numbers the work produced, which questions closed and when,
what the referent was measured to do. **What does not**: anything an agent must obey. A rule found
here is in the wrong file — move it to `CLAUDE.md`, which has the room now.

Every claim here is reported with the command or the document that produced it, and an inference is
labelled as one. Where a figure and this file disagree, the PRD, the datasheet or the logbook entry
that owns it wins, and this file is corrected.

---

`src/neuroprofile/data/` and `signal/` exist: `PRD-001`'s readers, `PRD-002`'s epocher and
`PRD-003`'s features, **all three `done`**, so the real copy gives **1,260 epochs of 1,500 samples**, **13 rejected** by `Q-007` and **149,640
features** over the 1,247 survivors, each with `RF-11`'s 13 provenance fields and `RF-13`'s 8
caveats. The **acquisition command is the only module that may reach the network**. **Rows are not
samples**: 9,032 annotations cover 18,543, 8,137 inside the windows. Still absent: **models, web**;
`PRD-004` is **`done`** (2026-12-28): `neuroprofile features` writes the rows, the records beside
them and the `sha256` of both — **all three or none**, the same bytes twice, **nothing read before
its checksum matches**, no way to skip, and the run **reports its own walk**.
**Nothing is a result**: no split, no model, no metric, no interval. **`Q-004`/`Q-005` closed
2026-12-29**: every result carries **three floors** — chance/majority, one band-power feature
**frozen before any score**, the published **0.269** with its protocol — in **balanced accuracy**, as
**per-participant scores with median and IQR**, never a symmetric interval. **The third floor is qualified**: the
0.269 is cited with **`Q-019`**. Nothing in `src/` computes a metric yet.

`Q-001`-`Q-003` closed 2026-12-08 and -09: the datasets are chosen (`DS-003` first and
alone; original COG-BCI second, its `DS-004` written; `DS-001` third and conditional), the split
policy is accepted, and the label is decided in two levels — the
**construct** is cognitive load relative to the individual's own capacity, the **first pipeline's
label** is `DS-003`'s `difficulty_range`, nominal item difficulty, never experienced load. A
result on one label is never reported as evidence about another.

`PRD-001` (ingestion) is **`done`**, scope `DS-003` alone. **Neither the reader nor
the epocher rejects anything**: rejection starts in `signal/rejection.py`. **`Q-007`'s rule**, closed
2026-12-22: above **35 dropped samples** or **100 µV RMS** an epoch is rejected, the proportion
reported per band. `DS-004` gates COG-BCI, a later PRD.

The `ADR-0003` download was approved 2026-12-10, EEG only, **widened to every modality**:
`DS-003` is on disk, `eeg/` + `ecg/` + `pupil/`, **209 files, 900,160,531 bytes**, every checksum
verified, **nothing reads ECG or pupillometry**, the manifest versioned, the bytes not. **18
participants, no session level.**

**`Q-009`–`Q-012` closed 2026-12-11**: the **cue** is the underscored row and the calc window is
`[cue − 6 s, cue)`; tutorial items are **in**; the baseline is **not a
class** but the 60 s window after `started_tutorial_artihmetic`.
`Q-013` closed the same day: Butterworth order 3, **2-40 Hz**, applied **zero-phase** (which squares
the response) to the **19 EEG channels** only; `Q-014` closed 2026-12-22: five bands, two carrying
their attenuation. **`Q-015` closed**: a reference and a labelled window **share no sample**, so the
baseline is truncated in samples where they meet — `RF-10`. **`ADR-0006`**: MNE is a **tool at two
call sites** - reading and filtering - never the architecture, and a test keeps its objects out of
`signal/`. Fitting a per-participant transform on labelled trials is **refused with its reason**;
the footing is the fixation window; the **named** path is enforced (`#63`). **`Q-016` is open**:
whether that rule reaches `C-2`/`C-3`, the strict reading provisional.

**`stage2`, `stage4`, `stage5` and `stage6` of the referent are read first-hand, each with its
`sha256`.** It does **not** subtract the channel mean and does not detrend; its filter is MNE's
zero-phase IIR, measured identical to ours. Two divergences stand, recorded and **not** fixed:
`PRD-002` §3's exclusion of **notch, interpolation and average reference** is a divergence from it,
not the match it was kept as; and **`Q-019` closed 2026-12-29 and was corrected 2026-12-30**. It
measured the referent rescaling **15 of `DS-003`'s 18 participants by 1e-6** — but that was its
`v1.0.6` code run on our `v1.1.0` data. **The referent targets `ds007262` v1.0.6; this project holds
v1.1.0, verified by `sha256`**, and the dataset's own `CHANGES` says v1.0.6's EEG was **scaled by
10⁶ and not true microvolts**. **The third floor is a figure computed on a version its maintainers
have since corrected.**

**The factory has run since 2026-12-15.** Factory work takes **no PRD**: its own track in
`workflow.md`, one issue per piece citing its ADR point. Three defects only running found:
`--max-turns` is **not a flag**, `USER` was missing from the child environment, `max_usd_per_run:
0.5` sat **below the floor**. Window `21:00-07:00`, ceilings `3.0` a run and `15` a month —
**plan allowance, not money**: no overage. The `QA & Validation Engineer` **reports and never
approves**: four boxes left to the owner, its inference marked as inference. **The guard has still never refused a real agent action.** The
ladder waits for five merged agent pull requests. Six roles stay `planned`, the `EEG Data
Engineer` among them.
