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
enforcement: the canon, the vision, the process, ADR-0001 to ADR-0006, and the suite that asserts
all of it.

`src/neuroprofile/data/` and `signal/` exist: `PRD-001`'s readers, `PRD-002`'s epocher and
`PRD-003`'s features, **all three `done`** (`PRD-003` 2026-12-28, `CA-9`/`CA-10` ticked), so the real copy gives **1,260 epochs of 1,500 samples**, **13 rejected** by `Q-007` (**11** dropped, **2** RMS) and **149,640
features** over the 1,247 survivors, each with `RF-11`'s 13 provenance fields and `RF-13`'s 8
caveats. The **acquisition command is the only module that may reach the network**. **Rows are not
samples**: 9,032 annotations cover 18,543, 8,137 inside the windows; **the reader and the epocher
reject nothing**: rejection starts in `signal/rejection.py`. Still absent: **models, web**;
`PRD-004` is **`done`** (2026-12-28, `CA-7`/`CA-8` ticked): `neuroprofile features` writes **three files**: 149,640 rows in 39 columns with the 13
fields, **9,996 records beside them** (caveats and what else is the table's) and the `sha256` of
both. **All three or none**, the same bytes twice, and **nothing is read before its
checksum matches**, with no way to skip it. The run **reports its own walk**: epochs
considered, rejected by which threshold, the proportion **per band**.
**Nothing is a result**: no split, no model, no metric, no interval; `Q-004`, `Q-005` open.

`Q-001`-`Q-003` closed 2026-12-08 and -09: the datasets are chosen (`DS-003` first and
alone; original COG-BCI second, its `DS-004` written; `DS-001` third and conditional), the split
policy is accepted, and the label is decided in two levels — the
**construct** is cognitive load relative to the individual's own capacity, the **first pipeline's
label** is `DS-003`'s `difficulty_range`, nominal item difficulty, never experienced load. A
result on one label is never reported as evidence about another.

`PRD-001` (ingestion) is **`done`** since 2026-12-11, scope `DS-003` alone. Its scope ends where
`Q-007` begins — **neither layer rejects anything**, none does after it closed 2026-12-22.
**`Q-007`'s rule**: above **35 dropped samples** or **100 µV RMS** an epoch is rejected, the proportion
reported per band. `DS-004` gates ingestion from COG-BCI, a later PRD, not
this one.

The owner approved the
`ADR-0003` download 2026-12-10, EEG only, **widened to every modality 2026-12-11**:
`DS-003` is on disk, `eeg/` + `ecg/` + `pupil/`, **209 files, 900,160,531 bytes**, every checksum verified,
`sourcedata/` left behind on purpose, **nothing reads ECG or pupillometry**, the manifest
versioned, the bytes not. **18 participants, no session level.**

**`Q-009`–`Q-012` closed 2026-12-11**: the **cue** is the underscored row and the calc window is
`[cue − 6 s, cue)`; tutorial items are **in**, 70 primary, 63 beside it; the baseline is **not a
class** but the 60 s window after `started_tutorial_artihmetic`.
`Q-013` closed the same day: Butterworth order 3, **2-40 Hz**; `Q-014` closed 2026-12-22: five
bands, two carrying their attenuation. **`Q-015` closed**: a reference and a labelled window **share
no sample**, so the baseline is truncated in samples where they meet — `RF-10`. `PRD-002`'s epic
`#57` is **closed**. **`ADR-0006`**: MNE is a **tool at two call sites** - reading and filtering -
never the architecture, and a test keeps its objects out of `signal/`.
`RF-7`'s values are applied **zero-phase**, squaring the response; `#61` filters the **19 EEG
channels** only.
`#63` discharged what `Q-012` and the protocol owed: fitting a per-participant transform on
labelled trials is **refused with its reason**; the footing is the fixation window; the **named**
path is enforced. It also raised **`Q-016`**: whether that rule
reaches `C-2` and `C-3` is open, the strict reading provisional.

**The factory has run since 2026-12-15.** Factory work takes **no PRD**: its own track in
`workflow.md`, one issue per piece citing the ADR point; `#77`-`#95` built it. `ops/runs/` holds **two
rows**, `failed` and **`finished`**: 11 turns, `0.408`, a 5,055-character report on `#90`.
Three defects only running found: `--max-turns` is **not a flag**, `USER` was missing from the
child's environment, `max_usd_per_run: 0.5` sat **below the floor**. Window `21:00-07:00`, ceilings `3.0`
a run and `15` a month — **plan allowance, not money**: the subscription has no overage. The `QA & Validation Engineer` **reports and never
approves**: four boxes left to the owner, its inference marked as inference. **The guard has still never refused a real
agent action.** The ladder waits for five merged agent pull requests. Six roles stay
`planned`, the `EEG Data Engineer` among them: fourteen of its stories ran supervised, a recorded
postponement.
