# Architecture overview

> **Target architecture.** It states where each piece will live so that the first pieces do not have
> to be moved. Each component carries its status, and `planned` means exactly that: no code exists.
>
> *Amended 2026-12-13, story `#60`:* the banner said *"nothing in this document is implemented yet"*
> and that is no longer true. `data/` has been real since `PRD-001` and **`src/neuroprofile/signal/`
> now exists**, with the two rules below asserted over it. `api/`, `domain/`, `models/` and `web/`
> are still planned, and the statuses below say which is which.

## The analysis cycle

The product follows one cycle, taken from the project specification. Each step is a component with
a boundary, so that a later dimension (attention, fatigue) can reuse the steps before it.

| # | Step | What it does | Status |
|---|---|---|---|
| 1 | **Ingestion** | Register a dataset from its manifest, verify checksums, expose participants, sessions, channels and recordings | **in progress** — [`PRD-001`](../product/prd/PRD-001-dataset-ingestion.md); **done** — PRD-001, stories `#27`–`#33`: the manifest loader, verification, the participant set, channels, sessions and recordings, the events table with the label's own disclaimer attached, the registry that makes "which bytes produced this number" answerable, and the acquisition command that fetched `DS-003` on 2026-12-10 |
| 2 | **Contextualisation** | Attach the task, its conditions and the observed behavioural performance to each segment | planned |
| 3 | **Preprocessing** | Filter, re-reference, reject or repair artifacts, segment into epochs | **in progress** — [`PRD-002`](../product/prd/PRD-002-preprocessing-and-epoching.md), epic `#57`. **Segmentation exists** (`#60`, `signal/windows.py`): every trial's `[cue - 6 s, cue)` window and the reference beside it, cut in samples, carrying their provenance. Reading the samples is `#58`. Filtering is `#61`, and its parameters are `Q-013`'s. **Nothing is rejected or repaired** — that is a scope statement, not a gap: `#62` counts dropped samples without discarding a trial. `Q-007` **closed 2026-12-22** (option B: an epoch is rejected above 35 dropped samples or above 100 µV RMS, 13 trials of 1,260 on `DS-003`) and **this stage is unchanged** — the criterion is applied by the layer that first computes a number, which story `#118` did on 2026-12-27 in `signal/rejection.py`, and a test fails if it ever migrates back here. Repair is still nobody's decision |
| 4 | **Feature extraction** | Spectral and temporal features per epoch and channel | **in progress** — [`PRD-003`](../product/prd/PRD-003-feature-extraction.md), epic `#116`. **A spectrum exists** (`#117`, `signal/spectra.py`): the Welch PSD of an epoch, a reference or a footing, with `RF-15`'s nine parameters declared in one constant instead of seven of them inherited from whatever `scipy` defaults to. **Rejection exists** (`#118`, `signal/rejection.py`): `Q-007`'s rule and `Q-017`'s translation of it in one constant, applied before anything is computed from a sample, with the proportion rejected per difficulty band **travelling with** the epochs that survived it and a failed reference window dropping its participant to `RF-10`'s floor by name rather than out of the set. **A band power exists** (`#119`, `signal/bands.py`): `RF-2`'s five bands and no others in one constant, integrated trapezoidally over `[fmin, fmax)` per channel — 19 × 5 = 95 absolute figures — with the referent's five regions **derived from those figures by a mean**, 25 more, through `ROI_CHANNELS` verbatim and its own alias table; a montage the map does not cover 19 of 19 is refused, a band outside the five is refused, and `numpy` integrates so `scipy` still has one call site. **Every figure carries its band's measured attenuation** (`#120`, `signal/attenuation.py`): `RF-3`'s pair at **both** edges of every band, read from `MEASURED_RESPONSE` and never computed from the nominal parameters, on a figure whose field has no default — so `Q-014`'s option D travels with the feature instead of depending on a caveat somebody remembers to write, and a clean band carries its two zeros written out. `RF-4` was discharged by measurement in the same story: **8, 13 and 30 Hz** were measured with story `#61`'s own command, which closes the last six of the ten band edges, and **30 Hz came back at 81.72 %** rather than clean. The filter reaches that figure through the samples' own provenance (`RF-5`), so no caller passes an attenuation, a frequency or a filter, and a spectrum with no filter or one the table was not measured on is refused. **A feature exists** (`#121`, `signal/features.py`): `RF-17`'s `log10(power / footing)` for the same band and the same channel or region, against the participant's own 60 s fixation window and nothing else — the first number here that is relative to an individual's own rest rather than absolute. The divisor comes from `rejection`'s own verdict and no caller passes one, so a **failed** footing yields nothing at all rather than a figure (`CA-11`), a footing from any other window is refused twice — in this layer's words and again by `validation.normalisation_violations`, which judges the declaration without touching an array (`CA-6`) — and a **zero** footing is refused with its reason instead of a `0`, an `inf` or an `"n/a"`. **The pair travels beside every figure**, both band powers in V², so the referent's `cur - base` is reconstructible exactly and a table comparing a result with the published 0.269 can say what it is comparing. Ten times the figure is the same figure in dB and there is no path to a decibel number that drops the unit; the 5-against-59 segment asymmetry `RF-17` inherits and does not fix is read off the two spectra and carried in every declaration. **Run against the real copy** on 2026-12-27 on the owner's ask, by extending the `CA-9` walk: every figure that criterion names reproduces and **149,640 features** come out, 120 per surviving epoch, with `sub-003`'s truncated footing showing as 5 segments against **58** where the other seventeen show 59 — so a caveat written down instead of measured would have been wrong for one participant in eighteen. **A figure says where it came from and a table says what it may not claim** (`#122`, `signal/provenance.py`): `RF-11`'s thirteen fields on **every** row — participant, trial, difficulty band, `istutorial`, the window bounds **in samples**, the filter with its phase, the attenuation of its band at both edges, the normalisation footing and its **value** in that band, the rejection criteria in force and the dataset version from the manifest — inherited from `#119`, `#120` and `#121` wherever they already existed and never spelled a second way, with the list itself a named constant so that a row missing one is refused rather than noticed. The reportable path takes a `rejection.Survivor` and not a `BandPowers`, which is the shape decision that lets `RF-12`'s refusal no earlier story could ask exist at all: **a rejected epoch offered to the feature path is refused, with the reason it was rejected for** — and beside it a declared filter that is not `RF-7`'s, phase included, which `RF-5`'s own narrower check cannot see; an epoch whose length is not the 1,500 samples `PRD-002` guarantees; a band outside `RF-2`, in `RF-12`'s terms where a report is read and `BandError` underneath; and an epoch that cannot name its dataset version. `RF-13`'s sentences are an **object on every row** — the label, the two bands that are in part a measurement of the filter, the normalisation, the rejection proportion per difficulty band, the 5-against-59 segment asymmetry, the unit, the pair and the fact that none of this is a result — every number in them derived from the figures rather than typed, and a table missing one of them is **refused before a reader sees a figure**. The two named bands stay `delta` and `highbeta`, the owner's list of 2026-12-27 and not a reading of the measurement, which would also have named `beta` and `theta`. **Run against the real copy** the same day: **149,640** reported features, **none** missing a field, all **13** rejected epochs refused, and **two** distinct estimator caveats because `sub-003`'s truncated footing averages 58 segments where the other seventeen average 59. Every requirement of `PRD-003` now has code and both owner-only criteria are met, so what remains of the epic is `workflow.md`'s step 8 — and there is still **no CLI**: nothing in this repository chains the layers end to end, which is a structural question and the owner's — the walk is a logbook entry, not a committed script. `RF-18` adds `scipy` as a runtime dependency, called from that one module and asserted there; `ADR-0006` is unchanged and MNE still has two call sites |
| 5 | **Modelling** | Experimental classifiers or estimators over those features, with declared splits | planned |
| 6 | **Interpretation** | Present results, confidence and limitations, separating data from inference | planned |
| 7 | **Personalisation** | Compare a result against the person's own history | planned |
| 8 | **Profile evolution** | Update the individual cognitive profile | planned |

## Layers and the rule that protects them

```text
web/                      React + TypeScript. Presentation only.
  |  HTTP
src/neuroprofile/api/     FastAPI. Transport and validation. No signal processing, no modelling.
src/neuroprofile/domain/  Entities and rules: participant, session, epoch, condition, split.
src/neuroprofile/signal/  Preprocessing and feature extraction (MNE-Python, scipy for the PSD).
src/neuroprofile/models/  Training and evaluation (scikit-learn, PyTorch where justified).
src/neuroprofile/data/    Manifests, checksums, dataset readers. The only layer that touches disk.
```

***`domain/` exists since 2026-12-28***, *story* `#140` *of* `PRD-004`: *the first module in it is*
`domain/reporting.py`, *and the reason is the first rule below read for the other consumer. The
reporting command has to chain the layers end to end;* `signal/` *may not touch disk and* `data/`
*is the only layer that may, so the chaining belongs to neither. The owner chose this layer that day
over putting the chain in the entry point — which is the* **structural question** *this document said
was his when it recorded that nothing chained the layers. Nothing in* `domain/` *touches the
filesystem: a service receives what* `data/` *has already read and returns objects, and the caller
writes them.*

Two rules follow from this, and each becomes a test in the task that creates the thing it protects
(not before: a rule asserted over code that does not exist is not asserted). *Since 2026-12-13 the
second one is asserted over `signal/` too, and `ADR-0006` added a third: only the two call sites it
names may import MNE, so no MNE object crosses into `signal/`.*

*Amended 2026-12-30 with the owner's decision on issue `#176`: one module, `neuroprofile/refusal.py`,
is imported by both `data/` and `signal/`, and that is deliberate.* It holds two base classes and
nothing else — `RefusalError`, *this input cannot be processed*, and `InvariantError`, *this code
contradicts itself* — so that the reporting command can catch **one** base instead of a list of
exception names that was always one module behind. *It imports nothing at all, from this package or
outside it, which is what keeps a shared module from becoming the place the layers leak into each
other. The measurement behind the rule is in* `#176`*'s comments and the rule itself is asserted in*
`tests/test_refusal.py`*: five of the ten families the walk can raise are* **guards**, *not
refusals, and a test keeps them from quietly becoming refusals.*

- **`api/` never imports `signal/` or `models/` directly** — it goes through a service in
  `domain/`, so that the pipeline can run without a web server.
- **No module outside `data/` builds a filesystem path, and no module asks which operating system
  it is on.** This is what keeps Windows and macOS from diverging; see
  [ADR-0002](adr/0002-cross-platform-toolchain.md) and [`../process/platforms.md`](../process/platforms.md).
  **Asserted since 2026-12-10** by `tests/test_layer_boundaries.py`, statically over the source, with
  a positive control per rule — the task that created the first module in `data/` is the task that
  could finally assert it. The same file asserts that no module reaches the network (`RNF-6`), with
  an allowlist that is empty and that story `#33` will add exactly one name to.

## Planned technology

Decided in the specification, confirmed where an ADR exists:

| Concern | Choice | Where decided |
|---|---|---|
| Backend | Python + FastAPI | specification |
| EEG processing | MNE-Python | specification |
| Machine learning | scikit-learn; PyTorch where it is justified | specification |
| Frontend | React + TypeScript | specification |
| Visualisation | Plotly | specification |
| Generative AI | Gemini API, to explain results only — never to interpret the signal | specification |
| Toolchain and Python version | uv, pinned interpreter | [ADR-0002](adr/0002-cross-platform-toolchain.md) |
| Dataset storage | manifests in Git, bytes outside | [ADR-0003](adr/0003-eeg-data-outside-git.md) |

Dependencies are added by the task that first needs them, with the reason in its pull request. The
project declares none it is not using.

## Experiment record

Every training or evaluation run appends a row to `ops/experiments/` recording at least: the
dataset manifest and version, the split definition, the random seed, the pipeline commit, the
metrics and the runtime. A result that is not in that record does not exist for the purposes of
this project. The directory is created by the task that runs the first experiment.
