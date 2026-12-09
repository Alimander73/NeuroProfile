---
date: 2026-12-09
type: decision
refs: [Q-006, VISION]
---

# The researcher is served first, and reading §8 turned a preference into an entailment

## The decision

Taken by the owner on 2026-12-09: **the audience served first is the researcher exploring
datasets.** `vision.md`'s product question is closed, and with the licence closed on 2026-12-08
**no product question remains open.**

## What reading the specification changed

`vision.md` had said the MVP *"leans towards the former and this is not yet decided"*, and the
recommendation given to the owner was built on that lean plus a logbook summary of §8 from the
2026-12-08T1340 audit. Before writing it down, §8 was read — `sed -n '152,169p'` on the
specification the owner produced on 2026-12-08 — and the argument got much stronger than a lean.

**Nine of the ten MVP functionalities are plural-cohort operations**, and the first of them is
*"cargar datasets EEG públicos"*. Which means:

> **The MVP has no way for an individual to produce data about themselves.**

`vision.md`'s own *What it is NOT* already excludes acquisition from the first phase — *"not a
product that acquires its own EEG data in the first phase: it starts from public scientific
datasets."* So the individual-tracking audience is **not a road not taken. It is unreachable from
here**, and it has been unreachable since the vision was written on 2026-12-07. The question read
as a choice between two options when one of them was already closed off by a decision taken
elsewhere in the same document.

That is worth recording as its own small finding: **a question can be open in one document and
already answered by another**, and this one sat open for two days because nobody put §8 and *What it
is NOT* side by side.

## The distinction the decision does not blur

§8's ninth item is *"consultar un perfil individual básico"* — individual-shaped, and it stays in
scope. It is served **to a researcher looking at a participant in a public dataset**, not to a
person looking at themselves.

> The two audiences differ in **whose data it is**, not in what the screen shows.

That matters because it is the sentence that stops this decision from being read as dropping the
individual profile. The individual audience is the Cognitive Digital Twin, which `vision.md` keeps
as the long-term goal and which `Q-006` gates: whether anything transfers across devices and
montages is an empirical question, and a personal profile is worthless if the answer is no.

## Who this reader is, since "researcher" is not precise enough on its own

§8 closes with a line that was not in the logbook's summary of it:

> *"La interfaz deberá facilitar la exploración de los datos y los resultados sin exigir al usuario
> conocimientos avanzados de procesamiento de señales."*

So the first audience is a **researcher exploring datasets, not an EEG signal-processing
specialist.** Someone studying attention, fatigue or workload who should not have to know what an
ICA decomposition is to read a result. That constrains `PRD-001` and every interface after it more
than the word "researcher" does on its own, and it would have been lost by taking the decision from
the summary.

## Why this was the cheap half of the strategic block

It closes a question, costs one document, and unblocks writing `PRD-001` from §8 rather than from an
invented feature list — the gap the 2026-12-08T1340 audit found and left deliberately open:
*"§8, the MVP's ten functional requirements, is captured nowhere in the repository … That is PRD
material."*

## Alternatives discarded

- **The individual tracking their own profile, first.** Not available, per the entailment above:
  without acquisition there is no individual to track. Choosing it would have required reopening
  *What it is NOT*, which is a far larger decision than an audience ordering.
- **Serve both and decide later.** Rejected. It is the status quo that left the question open for
  two days, and an MVP with two audiences has neither — the ten functionalities of §8 are a single
  coherent tool for one of them.
- **Capture §8's ten requirements in `vision.md` as part of this change.** Rejected: they are PRD
  material by the 1340 audit's own conclusion, and copying them into the vision would put the
  feature list in two places before the PRD that owns it exists.
- **Delete the two closed product questions from `vision.md`.** Rejected, and the section now says
  why: what a question was and why it closed is the part worth reading later.

## What was measured

| Claim | Command |
| --- | --- |
| §8 lists ten MVP functionalities; nine are plural-cohort; the first is *"cargar datasets EEG públicos"* | `sed -n '152,169p' ~/Desktop/NeuroProfile.txt` |
| The specification is still on disk, 14 717 bytes | `ls -la ~/Desktop/NeuroProfile.txt` |
| Suite and contract pass, **116 passed** | `uv run --frozen pytest -q` |
| Lint, format, types clean | `uv run --frozen ruff check .`, `ruff format --check .`, `mypy` |
| This entry's timestamp | `date "+%Y-%m-%dT%H%M %Z"` → `2026-12-09T2252 CET` |

## What was deliberately not done

- **§8's ten requirements were not copied into the repository.** They belong to `PRD-001`.
- **`What it is NOT` was not touched.** It already said the thing that decided this, which is the
  point of the entry.
- **No scientific question was touched.** `Q-006` is referenced because it gates the other audience;
  its status is unchanged.

## Pending

| Pending | Owner |
| --- | --- |
| Whether `PRD-001` or `DS-004` comes first — a choice, not a dependency | the owner |
| `PRD-001`, starting from §8 as a researcher-facing tool | whoever writes it |
| `ADR-0003`'s approval to download `DS-003` | the owner |
