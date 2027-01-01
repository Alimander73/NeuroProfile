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
- [ ] **`Q-004`'s three floors** are reported next to it, each with its own split: the chance
      level and the majority class, a single band-power feature named and frozen before any score
      was read, and the published group-holdout figure with its protocol — for `DS-003`, **0.201**
      since the owner's amendment of 2027-01-01: **EEG alone, group-holdout, a seven-class scenario
      carrying a `baseline` class with one band dropped, best of eleven models, 13 of 18
      participants**, and `Q-019` with it. *Not* the 0.269, which is a mean across five class
      scenarios and four modalities.
- [ ] **`Q-005`'s reporting rule** is obeyed: the metric is **balanced accuracy**, and what is
      reported is the **per-participant scores**, their **median** and their **interquartile
      range** — never a bare single number and never a mean with a symmetric interval.
- [ ] The write-up states what the model may **not** claim, given its label type (`Q-002`).

## Only the owner can tick these

**Where the tick is recorded: a comment by the owner on the pull request, before it is merged.**
Not a chat message and not a spoken yes — a chat is not the repository. The comment names the box
and says what was exercised or approved: for the first box, the command and what it printed, so a
later reader sees the evidence and not the claim. Where a pull request was merged with one of these
outstanding, the comment goes on it afterwards and says so.

The pull request and not the logbook, because that is where the agent already reports, where a
reviewer already looks, and it travels with the merge record. The logbook is the right place for
the *reason* behind a decision and the wrong place for an audit trail that has to sit beside the
change.

Nothing refuses a merge with one of these outstanding. The first line of this document already says
a story is finished when **all** of these hold, so an outstanding box means the story is not
finished even where the pull request is merged. Decided 2026-12-16, after `#90` was merged with one
outstanding and there was nowhere to record it: four boxes with no place to be ticked were a
property stated without its precondition, which is the failure this repository keeps finding.

- [ ] The acceptance criteria were exercised against the running software, not only in tests.
- [ ] Anything affecting scope, architecture, scientific methodology or validation was approved
      explicitly.
- [ ] A release was accepted.
- [ ] A dataset was approved before being downloaded.
