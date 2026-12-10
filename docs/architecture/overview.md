# Architecture overview

> **Target architecture. Nothing in this document is implemented yet.** It states where each piece
> will live so that the first pieces do not have to be moved. Each component carries its status,
> and `planned` means exactly that: no code exists.

## The analysis cycle

The product follows one cycle, taken from the project specification. Each step is a component with
a boundary, so that a later dimension (attention, fatigue) can reuse the steps before it.

| # | Step | What it does | Status |
|---|---|---|---|
| 1 | **Ingestion** | Register a dataset from its manifest, verify checksums, expose participants, sessions, channels and recordings | **in progress** — [`PRD-001`](../product/prd/PRD-001-dataset-ingestion.md); **done** — PRD-001, stories `#27`–`#33`: the manifest loader, verification, the participant set, channels, sessions and recordings, the events table with the label's own disclaimer attached, the registry that makes "which bytes produced this number" answerable, and the acquisition command that fetched `DS-003` on 2026-12-10 |
| 2 | **Contextualisation** | Attach the task, its conditions and the observed behavioural performance to each segment | planned |
| 3 | **Preprocessing** | Filter, re-reference, reject or repair artifacts, segment into epochs | planned |
| 4 | **Feature extraction** | Spectral and temporal features per epoch and channel | planned |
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
src/neuroprofile/signal/  Preprocessing and feature extraction (MNE-Python).
src/neuroprofile/models/  Training and evaluation (scikit-learn, PyTorch where justified).
src/neuroprofile/data/    Manifests, checksums, dataset readers. The only layer that touches disk.
```

Two rules follow from this, and each becomes a test in the task that creates the thing it protects
(not before: a rule asserted over code that does not exist is not asserted):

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
