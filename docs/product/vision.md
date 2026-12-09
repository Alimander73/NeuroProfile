---
id: VISION
status: draft
updated: 2026-12-09
---

# Product vision

## What it is

A platform that analyses EEG recordings taken while a person performs cognitive tasks, looks for
patterns associated with their level of **cognitive workload**, and builds up an individual
profile of their neurophysiological behaviour over time.

The premise is that people do not respond identically to the same task. So beyond general
patterns, NeuroProfile is meant to learn the individual characteristics of each person.

## For whom

Initially, research and education: anyone studying attention, fatigue, mental workload or
cognitive performance, in neuroergonomics, training or high-demand professional settings.

## Principles

0. **An inference is not a measurement.** EEG does not measure cognitive workload. The product
   always separates observed data, model output and interpretation, and never presents an
   algorithmic inference as a direct measurement of a mental state.
1. **Scientific quality first.** Reproducible baselines, proper train/test separation, no data
   leakage between sessions or participants, and reported uncertainty. High accuracy on a single
   dataset does not validate a model.
2. **Traceable data.** Every result can be traced to the exact dataset version and bytes it came
   from, and to the commit of the pipeline that produced it.
3. **Measured, never estimated.** A number in this repository is accompanied by the command that
   produced it.
4. **Progressive personalisation.** General models trained on public datasets first; individual
   adaptation only once there is evidence it helps.
5. **Modular by dimension.** Cognitive workload is the first dimension. Attention, mental fatigue
   and others must be addable without rebuilding the product.
6. **Built with a supervised agent factory.** The documentation has to work as a contract for
   agents, and the human owner approves anything affecting scientific direction, scope,
   architecture, validation or releases.

## Scope: the first dimension

**Cognitive workload.** The MVP studies whether, and to what extent, EEG patterns distinguish
different cognitive load conditions during controlled tasks, relating them to spectral features,
frequency band activity, temporal variation, experimental condition and behavioural performance.

Later dimensions, conditional on adequate data and validation: attention, mental fatigue,
evolution of cognitive performance, between-session recovery and variability.

## What it is NOT

- **Not a medical device.** No diagnosis, no clinical decisions, no screening for pathology. A
  clinical orientation would require a new phase of research, clinical validation, risk management
  and regulatory assessment under the European framework, MDR included where applicable.
- Not a measure of intelligence, ability or personality.
- Not a real-time consumer application, and not a product that acquires its own EEG data in the
  first phase: it starts from public scientific datasets.
- Not a generative-AI interpreter of EEG. Generative models may explain results in words; they do
  not produce them. The pipelines and the ML models do, and they must be reproducible.

## The Cognitive Digital Twin

The long-term goal. Not a model of the brain: an individual computational profile that accumulates
EEG patterns, responses to tasks of differing difficulty, between-session variability, the
relation between EEG activity and behavioural performance, and explicit confidence and data
quality indicators.

## Open questions

Scientific ones are tracked in [`../science/open-questions.md`](../science/open-questions.md).

Product ones: **none open as of 2026-12-09.** Both are kept below with their answers rather than
deleted, because what a question was and why it closed is the part worth reading later. A new
product question is added here as a question, not as a decision somebody already took.

- ~~Which audience is served first: a researcher exploring datasets, or an individual tracking
  their own profile?~~ **Closed 2026-12-09 by the owner: the researcher exploring datasets.** It
  turned out not to be a preference. The specification's §8 was read rather than recalled: nine of
  its ten MVP functionalities are plural-cohort operations, and the first is *"cargar datasets EEG
  públicos"*. **The MVP has no way for an individual to produce data about themselves** —
  acquisition is out of the first phase, as *What it is NOT* says above — so the individual-tracking
  audience is not a road not taken, it is unreachable from here.
  The one individual-shaped item, *"consultar un perfil individual básico"*, stays in scope and is
  served **to a researcher looking at a participant in a public dataset**. The two audiences differ
  in whose data it is, not in what the screen shows. The individual audience is the Cognitive
  Digital Twin above, gated on `Q-006`.
  And §8's closing line says who this reader is not: the interface must support exploration *"sin
  exigir al usuario conocimientos avanzados de procesamiento de señales"* — a researcher exploring
  datasets, not an EEG signal-processing specialist.
- ~~Is the licence open or closed?~~ **Closed 2026-12-08: the code is Apache-2.0**, chosen for
  its patent grant over MIT, and open because the audience is research and education. It does
  not cover the datasets, which are never in the repository and keep their providers' terms —
  including COG-BCI's share-alike. See [`../../LICENSE`](../../LICENSE) and the Licence section
  of [`../../README.md`](../../README.md).
