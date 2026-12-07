# Glossary

Domain vocabulary. A term defined here is used with this meaning everywhere in the repository, and
nowhere is it redefined.

## Signal and acquisition

- **EEG** — electroencephalography: the electrical activity of the brain recorded at the scalp.
- **Channel** — one recording electrode, named by its position (`Fz`, `Cz`, `Pz`, `O1`...).
- **Montage** — the spatial layout of the channels, and the reference used.
- **Sampling rate** — samples per second per channel, in Hz.
- **Artifact** — signal that does not come from brain activity: blinks, muscle, line noise,
  electrode movement.
- **ICA** — independent component analysis, commonly used to isolate and remove artifacts.
- **Epoch** — a fixed-length segment of signal, usually aligned to an event or a task block.

## Features

- **PSD** — power spectral density: how signal power distributes across frequencies.
- **Frequency band** — a conventional frequency range. Delta (~0.5-4 Hz), theta (~4-8 Hz), alpha
  (~8-13 Hz), beta (~13-30 Hz), gamma (>30 Hz). The exact edges are a per-study decision and must
  be stated wherever they are used.
- **Band power** — the power within one band, absolute or relative to total power.

## Experiment

- **Participant** — one person in a dataset. The unit that must not leak across a train/test
  split.
- **Session** — one recording appointment with one participant. A participant may have several.
- **Run** — one continuous recording within a session.
- **Condition** — the experimental manipulation a segment belongs to, for example rest or a
  difficulty level.
- **Task** — what the participant does. Examples in the candidate datasets: *n-back* (working
  memory), mental arithmetic, and *MATB-II* (a multi-attribute multitasking battery).
- **Behavioural performance** — what the participant actually achieved: accuracy, reaction time,
  errors.
- **NASA-TLX** — a subjective questionnaire of perceived workload. A self-report, not a
  measurement of brain activity.

## Modelling

- **Cognitive workload** — the mental effort required to process information, sustain attention or
  solve a task. **It is not directly observable in EEG.** In this project a model learns the
  association between signal patterns and *experimentally defined conditions*; the condition is
  the label, and the label is not the construct.
- **Label** — the target value a model is trained against. Always recorded with where it came from
  and whether it is a condition, a behavioural measure or a self-report.
- **Baseline** — a reference result, from the literature or from a trivial model, that a new model
  must beat for its score to mean anything.
- **Data leakage** — any route by which information from the evaluation set reaches training.
  Here, chiefly: segments of the same participant, or of the same session, on both sides of a
  split.
- **Generalisation** — whether a model holds up on unseen participants, unseen sessions or a
  different device. Three different claims, never conflated.
- **Calibration** — whether a reported confidence matches the observed frequency of being right.

## Product

- **Cognitive profile** — the accumulated individual representation of a person's patterns across
  sessions.
- **Cognitive Digital Twin** — the long-term goal: a dynamic computational profile. See
  [`vision.md`](vision.md).
- **Manifest** — the versioned record of a dataset: identity, licence, file list and `sha256` per
  file. See [ADR-0003](../architecture/adr/0003-eeg-data-outside-git.md).
