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

Not decided yet. **The repository is public and no licence is granted**, which means the work is
readable and forkable while being formally all rights reserved — the most ambiguous of the
available states. It is tracked as an open question rather than silently assumed, and it became
more urgent on 2026-12-08 when the repository was published.
