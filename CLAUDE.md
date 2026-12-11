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
2. `docs/logbook/` — what was done and **why**. Start with the current month.
3. `docs/product/vision.md` and the PRD you were assigned.
4. `docs/architecture/adr/` — the decisions in force.
5. `docs/science/open-questions.md` — what is **not** decided yet. Nothing downstream of an open
   question is settled.
6. `docs/process/workflow.md` and `definition-of-done.md`.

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

Bootstrap. The repository holds the contract, the checks that enforce it, and the factory's
enforcement: the canon, the vision, the process, ADR-0001 to ADR-0004, and the suite that asserts
all of it.

The factory has its guard, its budget declaration and its ledger (`factory/`, `.claude/hooks/`,
`ops/runs/`), and **no orchestrator and no agents** — ADR-0004 point 12: an agent is created when
its first real task arrives. `src/neuroprofile/data/` now exists: the manifest loader (`#27`) and
verification (`#28`, `python -m neuroprofile.data.checksums`), a strict BIDS table reader and the
participant set that honours `analysis_included` (`#29`), and sessions, channels and recordings
read from the BIDS layout (`#30`), and the events table with the label carrying what it may not
claim (`#31`, seven bands and a baseline, never eight), and the registry derived from
`data/manifests/` that separates "not present" from "not verified" (`#32`), and the acquisition
command, the only one that may reach the network (`#33`), and the real table accepted without
becoming lenient (`#50`). **That layer is finished — `PRD-001` is `done`.** Still absent:
preprocessing (`PRD-002`, `draft`, blocked on `Q-013`), models, web.

`Q-001` and `Q-003` closed on 2026-12-08 and `Q-002` on 2026-12-09: the datasets are chosen
(`DS-003` first and alone; original COG-BCI second, its `DS-004` written 2026-12-10; `DS-001` third
and conditional), the split policy is accepted, and the label is decided in two levels — the
**construct** is cognitive load relative to the individual's own capacity, the **first pipeline's
label** is `DS-003`'s `difficulty_range`, nominal item difficulty and never experienced load. A
result on one label is never reported as evidence about another. Nothing has been downloaded —
that is a separate approval (ADR-0003).

`PRD-001` (dataset ingestion) is **`done`** since 2026-12-11, written and accepted 2026-12-10 from §8 of the
specification: scope `DS-003` alone, 11 `RF`, 6 `RNF`, 8 `CA` of which two are the owner's. Its
scope ends where `Q-007` begins — this layer **rejects nothing**, and that is the condition under
which it may run with `Q-007` open. `DS-004` gates ingestion from COG-BCI, a later PRD, not this
one.

Its epic is `#26`, **closed**: eight stories, `#27`–`#33` and `#50`. The owner approved the
`ADR-0003` download on 2026-12-10 — **`DS-003` is on disk, EEG only**, 135 files, 397,328,122
bytes, every checksum verified, and the manifest is versioned while the bytes are not.

Reading the real copy with the readers built against fixtures opened **`Q-009`, `Q-010` and
`Q-011`**: the events table holds two rows per question so `difficulty_range` is `n/a` on half of
them, seven of the 70 questions per participant are tutorial items, and **the `baseline` value the
datasheet promised does not exist**. Three of its claims were confirmed exactly — 18 and not 20,
250 Hz, and 19 EEG channels of 24 total.

**All four closed on 2026-12-11**, plus `Q-012` which the upstream pipeline's own code opened:
the **cue** is the underscored row and the calc window is `[cue − 6 s, cue)` (`Q-009`); tutorial
items are **in**, 70 primary and 63 reported beside it (`Q-010`); the baseline is **not a class**
but the 60 s window after `started_tutorial_artihmetic` (`Q-011`); and normalisation is against
that window (`Q-012`). Story `#50` then made the reader accept the real table — it refused **18 of
18** participants and now refuses **none**, and it got **stricter** doing it: every unlabelled row
must be a cue of a band present in the same file or one of four declared block markers. `Q-013`
(filter band and method) was opened writing `PRD-002` and **blocks it**; `PRD-002` is `draft`.
Nothing downstream of `Q-013` is settled.

`ADR-0004` point 12 says an agent is created when its first real task arrives. Those **seven**
stories were done in supervised sessions and **no agent was created**: `agents.md` requires a
definition **the orchestrator can launch**, there is no orchestrator, and one written today would be
inert. `docs/process/agents.md` still marks all seven roles `planned`.

Since **2026-12-11 that is a recorded decision and not a drift**: the owner postponed the
orchestrator and the first agent, `ADR-0004` carries the amendment with the three reasons a
definition today would be inert, and the condition that ends the postponement — **a PRD whose
stories do not decide science**, expected to be the preprocessing one that `Q-010`, `Q-011` and
`Q-012` will bound. Two prerequisites are on the record and unmet: the reference's four orchestrator
files have never been read, and the two-machine problem needs its own ADR before the factory runs
unattended. So `planned` no longer means "its task has not arrived".
