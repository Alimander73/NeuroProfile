---
date: 2026-12-08
type: decision
refs: [ADR-0003, Q-001, DS-001, DS-002, DS-003]
---

# The code is Apache-2.0, and the ambiguous state ends

## The decision

Taken by the owner on 2026-12-08: **the code is Apache-2.0.** The official text is in
[`LICENSE`](../../../LICENSE), `pyproject.toml` declares it, `README.md`'s Licence section is
rewritten, and the product question in `vision.md` is closed.

## Why it was urgent rather than tidy

Since 2026-12-08 the repository has been **public with no licence granted**. `README.md` described
that state accurately and called it *"the most ambiguous of the available states"*: readable,
forkable, and formally all rights reserved. That is worse than either alternative. A reader who
wants to reuse the work cannot, a reader who does anyway is infringing, and a project whose stated
audience is *"research and education: anyone studying attention, fatigue, mental workload or
cognitive performance"* was inviting exactly the use it forbade.

## Why Apache-2.0

| Alternative | Why not |
| --- | --- |
| **MIT** | Shorter and more common, and it would have been a defensible answer. Apache-2.0 adds an **explicit patent grant** and a patent-retaliation clause, which is not decorative in software that will carry models and may touch methods somebody has filed on |
| **Closed, or all rights reserved deliberately** | Contradicts the vision's audience, and the repository is already public |
| **GPL-3.0 or AGPL-3.0** | Copyleft on the code would add a second propagating obligation alongside the one COG-BCI's share-alike already creates on the data side. One propagating licence to reason about is enough while the data policy is still being built |
| **CC-BY-4.0 for everything** | Creative Commons does not recommend its licences for software, and it has no patent grant |

## What the licence does not cover, which is the part that will actually be got wrong

Recorded in `README.md` rather than only here, because this is the sentence somebody will need:

- **EEG recordings are never in this repository** (`ADR-0003`). Each dataset keeps the licence its
  providers set, and the manifest records it.
- **`DS-003` and `DS-001` are CC0. The original COG-BCI release is CC-BY-SA-4.0**, and share-alike
  propagates into derived artefacts. A file at the root of the repository does not and cannot
  relax that. The condition of use recorded with `Q-001`'s verdicts still stands in full: derived
  artefacts from COG-BCI live in a separately licensed tree from the first write, and no published
  feature table mixes them with the CC0 candidates.
- **Whether a trained model is an adaptation of its training data is a legal question this project
  has not answered**, and `DS-002`'s sheet says an agent must not answer it. Adding a code licence
  does not answer it either.

The risk of putting a licence at the root is precisely that it reads as covering everything. That
is why all three exclusions are in the user-facing file and not only in the logbook.

## What was measured

| Claim | Command |
| --- | --- |
| The licence text is the official one, not retyped | `gh api /licenses/apache-2.0 --jq '.body' > LICENSE` — 202 lines, 11 358 bytes |
| The package metadata carries it | `uv run python -c "from importlib.metadata import metadata; …"` → `License-Expression: Apache-2.0`, `License-File: ['LICENSE']` |
| Suite and contract pass, **116 passed** | `uv run --frozen pytest -q` |
| Lint and format clean | `uv run --frozen ruff check .`, `uv run --frozen ruff format --check .` |
| Every internal link still resolves, the new ones included | `tests/test_docs_contract.py::test_every_internal_link_resolves` |

Fetching the text through the API rather than writing it out is deliberate: a licence altered by a
typo is not the licence it names, and this is the one file in the repository where the bytes are
the contract in the legal sense and not only in this project's sense.

## What was deliberately not done, and what it leaves open

- **The appendix's copyright line reads `Copyright 2026 Alimander73`** — the identity the
  repository is published under. Whether it should carry a legal name or an institution instead is
  the owner's, and it is the kind of thing that is cheap to change now and awkward after a fork.
- **No licence header was added to any source file.** Apache-2.0's appendix recommends one; with
  three Python modules it would be boilerplate ahead of the code it protects. Worth revisiting when
  `src/` is a pipeline rather than a module.
- **No separate licence for `docs/`.** The root `LICENSE` covers the repository's own content,
  documentation included, and Apache-2.0 is a software licence applied to prose. A dual licence —
  Apache-2.0 for code, CC-BY-4.0 for `docs/` — is a common and defensible arrangement, and it is
  **not** taken here because it was not what was authorised. Listed below.
- **No `NOTICE` file.** Apache-2.0 makes it optional and there is nothing to attribute yet.

## Pending

| Pending | Owner |
| --- | --- |
| Whether the copyright line carries a legal name or an institution rather than a handle | the owner |
| Whether `docs/` gets CC-BY-4.0 separately from the code | the owner |
| A licence header convention in `src/`, once there is a pipeline | whoever writes it |
