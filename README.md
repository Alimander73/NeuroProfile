# NeuroProfile

Experimental platform that analyses electroencephalography (EEG) recordings to study **cognitive
workload**, and builds an individual cognitive profile from them over time. The long-term goal is
a *Cognitive Digital Twin*: a computational representation of a person's cognitive patterns.

**This is research and education software. It is not a diagnostic device**, it does not measure
intelligence and it does not replace the judgement of a health professional.

## Status

Bootstrap. The repository currently holds the project contract — the canon, the vision, the
process and the first three architecture decisions — plus the test suite that enforces that
contract. No EEG pipeline, model or interface exists yet.

## Getting started

Works the same on **Windows** and **macOS**. The only prerequisite is [uv](https://docs.astral.sh/uv/),
which installs the pinned Python itself, so you do not need a system Python of any particular
version.

```bash
# macOS
brew install uv

# Windows (PowerShell)
winget install --id=astral-sh.uv -e
```

Then, in both:

```bash
uv sync --all-groups     # creates .venv with the Python pinned in .python-version
uv run pytest            # runs the checks
uv run ruff check .      # lint
```

Every command goes through `uv run`, which is why there are no shell scripts in this repository:
see [ADR-0002](docs/architecture/adr/0002-cross-platform-toolchain.md) and
[docs/process/platforms.md](docs/process/platforms.md).

## Where to look

| Path | Contents |
|---|---|
| [CLAUDE.md](CLAUDE.md) | The canon: the rules every working session obeys |
| [docs/README.md](docs/README.md) | The documentation map and the reading order |
| [docs/product/vision.md](docs/product/vision.md) | What the product is, and what it is not |
| [docs/architecture/adr/](docs/architecture/adr/) | Decisions in force, numbered and immutable |
| [docs/science/open-questions.md](docs/science/open-questions.md) | What is **not** settled yet |
| [docs/process/workflow.md](docs/process/workflow.md) | How work flows from PRD to merged pull request |
| [docs/logbook/](docs/logbook/) | What was done and why, one file per entry |

## Data

EEG recordings are **not** stored in this repository. What is versioned is a manifest per dataset
with its licence, its file list and a `sha256` per file, so that any result can be traced back to
the exact bytes it was computed from. See [ADR-0003](docs/architecture/adr/0003-eeg-data-outside-git.md)
and [data/README.md](data/README.md).

## Licence

The code is **[Apache-2.0](LICENSE)**, decided by the owner on 2026-12-08.

Until that date this section read *"no licence is granted"*, which made the repository readable and
forkable while being formally all rights reserved — the most ambiguous of the available states, and
the one least compatible with a stated audience of research and education. Apache-2.0 over MIT for
its explicit patent grant, which is not decorative in software that will carry models.

**What this licence does not cover, because it is the part that will actually be got wrong:**

- **EEG recordings are never in this repository** ([ADR-0003](docs/architecture/adr/0003-eeg-data-outside-git.md)).
  Each dataset keeps the licence its providers set, and the manifest records it.
- **`DS-003` and `DS-001` are CC0. The original COG-BCI release is CC-BY-SA-4.0**, and share-alike
  propagates into derived artefacts. Nothing here relaxes that: a derived artefact from a
  share-alike dataset lives in a separately licensed tree, and no published feature table mixes it
  with the CC0 candidates — a condition of use recorded with `Q-001`'s verdicts.
- **Whether a trained model counts as an adaptation of its training data is a legal question this
  project has not answered**, and an agent must not answer it. It is recorded in `DS-002`'s sheet
  and it is unchanged by this file.
