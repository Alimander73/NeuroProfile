# Definition of Done

A story is finished when **all** of these hold. Four of them cannot be satisfied by an agent on
its own, which is deliberate.

## Always

- [ ] Every `CA` cited in the issue — or, for factory work, every `ADR` point it cites, since that
      work carries no `CA` (`workflow.md`) — has at least one automated test that **fails if the
      criterion is broken**. A test that has never been seen to fail is a line that executes, not a
      check.
- [ ] CI is green on every platform in the matrix (lint, tests).
- [ ] The affected documentation is updated in the same pull request: PRD, ADR, glossary,
      architecture overview.
- [ ] A logbook entry exists in the same commit, in `docs/logbook/YYYY-MM/`.
- [ ] The pull request references the issue and lists the `RF` and `CA` it covers, or the `ADR`
      points for factory work.
- [ ] No secret, credential or personal datum was added, and nothing was written to `data/raw/`
      from a test.
- [ ] If it fixes a defect introduced by a merged pull request, the title starts with `fix` and
      cites that pull request, so escaped defects can be counted.

## When it touches the filesystem

- [ ] No path is built by string concatenation; `pathlib` only.
- [ ] No module outside `src/neuroprofile/data/` touches the filesystem.
- [ ] No module asks which operating system it is on, and a test asserts it.

## When it touches data

- [ ] Every input is covered by a manifest, and its checksum is verified before use
      ([ADR-0003](../architecture/adr/0003-eeg-data-outside-git.md)).
- [ ] The test suite cannot read or write real data, and cannot reach the network. Not mocked:
      unbuildable.

## When it touches a model or a metric

- [ ] The split follows the validation protocol, and a test fails if epochs of one participant
      land on both sides.
- [ ] The result is in the experiment record with its seed, split, dataset version and pipeline
      commit. A metric quoted without its row does not count.
- [ ] A baseline is reported next to it (`Q-004`).
- [ ] Uncertainty across participants is reported, not a bare single number (`Q-005`).
- [ ] The write-up states what the model may **not** claim, given its label type (`Q-002`).

## Only the owner can tick these

- [ ] The acceptance criteria were exercised against the running software, not only in tests.
- [ ] Anything affecting scope, architecture, scientific methodology or validation was approved
      explicitly.
- [ ] A release was accepted.
- [ ] A dataset was approved before being downloaded.
