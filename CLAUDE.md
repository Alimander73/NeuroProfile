# NeuroProfile

Experimental platform that analyses EEG recordings to study cognitive workload and build an
individual cognitive profile. Research and education only: **not a diagnostic device**.

## Environment

Python is pinned in `.python-version` and managed by **uv** (ADR-0002). Node is only for `web/`.
The project must work on **Windows and macOS**: no shell scripts, no OS-specific paths.

```bash
uv sync --all-groups     # create the environment
uv run pytest            # tests
uv run ruff check .      # lint
uv run mypy              # types, strict, no per-file exceptions
uv run ruff format .     # format
```

## Read this before working

1. `docs/README.md` — the documentation map and the reading order.
2. `docs/current-state.md` — where the work stands: what is done, the numbers, the questions
   closed. **It is state and not rules**, and it is the file that changes.
3. `docs/logbook/` — what was done and **why**. Start with the current month.
4. `docs/product/vision.md` and the PRD you were assigned.
5. `docs/architecture/adr/` — the decisions in force.
6. `docs/science/open-questions.md` — what is **not** decided yet. Nothing downstream of an open
   question is settled.
7. `docs/process/workflow.md` and `definition-of-done.md`.

## Repository rules

- **The documentation is the contract.** A change of scope goes into the PRD first and into the
  code second.
- **Everything enters through a pull request.** Never commit directly to `main` (ADR-0001).
- **Nothing is invented.** A number is reported with the command that produced it. A model output
  is never presented as a measurement of a mental state.
- **An inference is not a measurement.** Observed data, model output and interpretation are
  labelled separately, always.
- **EEG data never enters Git** (ADR-0003). What is versioned is the manifest with its `sha256`.
- **Secrets**: `.secrets/` is in `.gitignore`, is never read and is never committed. API keys
  never travel in a chat message. Since 2026-12-08 GitHub **push protection** refuses a push
  carrying a recognised credential, so this rule has a mechanism and not only discipline behind
  it. A push rejected for a secret is never worked around: the key is rotated.
- **Languages**: the repository is **entirely in English** — code, comments, documentation,
  commits, branches, issues and pull requests. The conversation with the owner is in Spanish.
- **Commit format**: `type(scope): subject`, in English. An autonomous agent run commits as
  `<agent>: subject`.

## Ask first

Do not decide these alone; they belong to the owner (Product Owner and Human in the Loop):

- The scientific hypothesis and the scope.
- Which datasets are used, and under which experimental conditions.
- The architecture, and any structural change.
- Anything touching the validation methodology, the splits or the leakage rules.
- Accepting a release.

## Logbook (mandatory)

Any task that leaves changes updates the logbook **in the same commit**: one file per entry in
`docs/logbook/YYYY-MM/`, named `YYYY-MM-DDTHHMM-<slug>.md`. One file per entry so that two
parallel pull requests never touch the same path. Use `decision` when there is a reason worth
remembering and alternatives that were discarded, `milestone` for something finished, `note` for
the rest.

## Current state

It is in [`docs/current-state.md`](docs/current-state.md), step 2 of the reading order, because it
changes with the work while this file changes with the rules. **Read it before you touch anything.**

What it holds that **binds you even if you read nothing else**:

- **Nothing is a result.** No split, no model, no metric, no interval exists yet, and `src/` computes
  none. No number from this repository may be reported as one.
- **Every result carries three floors** — chance/majority, one band-power feature frozen before any
  score is read, and the published **0.201** (EEG, per cell) with its protocol, which cites `Q-019` —
  in **balanced accuracy**, as per-participant scores with **median and IQR**, never a symmetric
  interval (`Q-004`/`Q-005`, closed 2026-12-29; floor 3 amended 2027-01-01, **never 0.269**).
- **The acquisition command is the only module that may reach the network** (`ADR-0003`).
- **Rejection starts in `signal/rejection.py`.** Neither the reader nor the epocher rejects anything.
- **A result on one label is never reported as evidence about another.** The construct is cognitive
  load relative to the individual's own capacity; the first pipeline's label is `DS-003`'s
  `difficulty_range`, nominal item difficulty and never experienced load.
- **`Q-016` is open**, and nothing downstream of an open question is settled.
