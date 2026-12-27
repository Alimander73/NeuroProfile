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
| 4 | **Feature extraction** | Spectral and temporal features per epoch and channel | **in progress** — [`PRD-003`](../product/prd/PRD-003-feature-extraction.md), epic `#116`. **A spectrum exists** (`#117`, `signal/spectra.py`): the Welch PSD of an epoch, a reference or a footing, with `RF-15`'s nine parameters declared in one constant instead of seven of them inherited from whatever `scipy` defaults to. **Rejection exists** (`#118`, `signal/rejection.py`): `Q-007`'s rule and `Q-017`'s translation of it in one constant, applied before anything is computed from a sample, with the proportion rejected per difficulty band **travelling with** the epochs that survived it and a failed reference window dropping its participant to `RF-10`'s floor by name rather than out of the set. **A band power exists** (`#119`, `signal/bands.py`): `RF-2`'s five bands and no others in one constant, integrated trapezoidally over `[fmin, fmax)` per channel — 19 × 5 = 95 absolute figures — with the referent's five regions **derived from those figures by a mean**, 25 more, through `ROI_CHANNELS` verbatim and its own alias table; a montage the map does not cover 19 of 19 is refused, a band outside the five is refused, and `numpy` integrates so `scipy` still has one call site. **Every figure carries its band's measured attenuation** (`#120`, `signal/attenuation.py`): `RF-3`'s pair at **both** edges of every band, read from `MEASURED_RESPONSE` and never computed from the nominal parameters, on a figure whose field has no default — so `Q-014`'s option D travels with the feature instead of depending on a caveat somebody remembers to write, and a clean band carries its two zeros written out. `RF-4` was discharged by measurement in the same story: **8, 13 and 30 Hz** were measured with story `#61`'s own command, which closes the last six of the ten band edges, and **30 Hz came back at 81.72 %** rather than clean. The filter reaches that figure through the samples' own provenance (`RF-5`), so no caller passes an attenuation, a frequency or a filter, and a spectrum with no filter or one the table was not measured on is refused. **No feature is reportable yet** — that is a scope statement and not a gap: the figure is absolute and qualified, and what is still missing is its footing (`#121`) and its provenance list and caveat table (`#122`). `RF-18` adds `scipy` as a runtime dependency, called from that one module and asserted there; `ADR-0006` is unchanged and MNE still has two call sites |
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

Two rules follow from this, and each becomes a test in the task that creates the thing it protects
(not before: a rule asserted over code that does not exist is not asserted). *Since 2026-12-13 the
second one is asserted over `signal/` too, and `ADR-0006` added a third: only the two call sites it
names may import MNE, so no MNE object crosses into `signal/`.*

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
