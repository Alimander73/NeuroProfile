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
`ops/runs/`), and **no orchestrator and no agents** — ADR-0004 point 12.
`src/neuroprofile/data/` now exists: the manifest loader and
verification (`#27`-`#28`, `python -m neuroprofile.data.checksums`), the BIDS table reader and the
participant set that honours `analysis_included` (`#29`), sessions, channels and recordings (`#30`),
the events table with the label carrying what it may not claim (`#31`, seven bands and a baseline,
never eight), the registry that separates "not present" from "not verified" (`#32`), the acquisition
command, the only one that may reach the network (`#33`), and the real table accepted without
becoming lenient (`#50`). **That layer is finished — `PRD-001` is `done`.** `PRD-002` is
`in-progress`: the trial table (`#59`), the sample reader (`#58`), the windows (`#60`), the filter
(`#61`) and the dropout count (`#62`), so **`signal/` exists** and the real copy gives 1,260 epochs
of 1,500 samples. **Rows are not samples**: 9,032 annotations cover
18,543, 8,137 inside the windows; nothing is rejected. Still absent: models, web.

`Q-001`-`Q-003` closed on 2026-12-08 and 2026-12-09: the datasets are chosen (`DS-003` first and
alone; original COG-BCI second, its `DS-004` written; `DS-001` third and conditional), the split
policy is accepted, and the label is decided in two levels — the
**construct** is cognitive load relative to the individual's own capacity, the **first pipeline's
label** is `DS-003`'s `difficulty_range`, nominal item difficulty and never experienced load. A
result on one label is never reported as evidence about another.

`PRD-001` (dataset ingestion) is **`done`** since 2026-12-11, scope `DS-003` alone. Its scope ends
where `Q-007` begins — **neither layer rejects anything**, and that is the condition under which
both may run with `Q-007` open. `DS-004` gates ingestion from COG-BCI, a later PRD, not this one.

Its epic `#26` is **closed**. The owner approved the
`ADR-0003` download on 2026-12-10, EEG only, and **widened it to every modality on 2026-12-11**:
`DS-003` is on disk, `eeg/` + `ecg/` + `pupil/`, **209 files, 900,160,531 bytes**, every checksum
verified,
`sourcedata/` left behind on purpose, **nothing reads ECG or pupillometry**, and the manifest is
versioned while the bytes are not. **18 participants, no session level.**

**`Q-009`–`Q-012` closed on 2026-12-11**: the **cue** is the underscored row and the calc window is
`[cue − 6 s, cue)`; tutorial items are **in**, 70 primary and 63 beside it; the baseline is **not a
class** but the 60 s window after `started_tutorial_artihmetic`.
`Q-013` closed the same day: Butterworth order 3, **2-40 Hz**; `Q-014` is open, which bands that
signal allows. **`Q-015` closed**: a reference and a labelled window **share no sample**, so the
baseline is truncated in samples where they meet — `RF-10`. `PRD-002`'s epic is
**`#57`**, its six stories `#58`-`#63` **all done**, so only the owner's `CA-8` stands between it
and `done`. **`ADR-0006`**: MNE is a **tool at two call sites** - reading and filtering -
never the architecture, and a test keeps its objects out of `signal/`. The referent applies `RF-7`'s
values **zero-phase**, which squares the response; `#61` filters the **19 EEG channels** only.
`#63` discharged what `Q-012` and the protocol both said they owed: fitting a per-participant
transform on labelled trials is **refused with its reason**; the footing is the fixation window;
the **named** path is enforced, not a sandbox. It also raised **`Q-016`**: whether that rule
reaches `C-2` and `C-3` is open and the strict reading is provisional.

`ADR-0004` point 12 says an agent is created when its first real task arrives. Those **fourteen**
stories were done in supervised sessions and **no agent was created** — a recorded postponement
since 2026-12-11, not a drift. `agents.md` still marks all seven roles `planned`.

**2026-12-13 settled the factory's shape**, the reference's four orchestrator files read at last:
Python with uv, **seven steps in, five subsystems out**, the trust ladder deferred to the fifth
merged agent pull request, and **`ADR-0005`: one declared machine launches the factory**. Its
trigger - `PRD-002`'s stories cut, a third `ADR-0004` amendment - was **met the same day, so the
orchestrator is the next factory work**. Factory work needs **no PRD**: its own track in
`workflow.md`, one issue per piece citing the ADR point it implements. Still **nothing has run** -
`ops/runs/` is empty and the guard has never refused anything outside a test.
