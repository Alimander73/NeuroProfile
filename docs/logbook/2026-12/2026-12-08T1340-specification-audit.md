---
date: 2026-12-08
type: note
refs: [Q-001, Q-002, Q-003, ADR-0003]
---

# The specification, audited against the repository

## What happened

The previous entry recorded that `~/Desktop/NeuroProfile.txt` was gone. The owner produced it the
same day. It was read in full and checked against what the repository claims it says.

## A claim of mine that was wrong

I wrote that the specification had held accession numbers the repository never copied in. **It
never held any.** For each of the three datasets it gives a name, a participant count, a channel
count, an approximate size and a stated licence — which is, field for field, exactly what
`ADR-0003` recorded.

So nothing was lost while the file was unavailable, and the re-identification in the datasheets was
not recovering something mislaid. It was establishing, for the first time anywhere in this project,
**which revision of which dataset** is meant. That is a more useful thing to have learnt than the
thing I thought I had learnt, and the correction is in the previous entry as well as here.

The canon's rule held rather than failed: whoever wrote `ADR-0003` copied in everything there was.

## What the specification confirms

| Repository document | Specification section | Agreement |
|---|---|---|
| `docs/process/agents.md`, seven roles | §10, seven profiles | exact, role for role |
| `CLAUDE.md`, "Ask first", five items | §13, mandatory human intervention | exact, item for item |
| `docs/product/vision.md`, principle that an inference is not a measurement | §4, *"no presentara una inferencia algoritmica como si fuera una medicion directa de un estado mental"* | exact |
| `vision.md`, not a medical device, MDR | §14 | exact |
| `ADR-0003`, the three candidates and their figures | §6 | exact |
| `architecture/overview.md`, planned technology | §9 | exact |

Six for six. The contract in the repository is a faithful rendering of the specification, in English,
which is what the canon requires.

## What the specification settles that was being treated as open

1. **`Q-003`'s premise.** The question treated the choice of generalisation claim as open. §7
   requires leakage prevention *"especialmente entre sesiones y participantes"* **and**
   generalisation *"entre personas y dispositivos"*. All three claims are in scope by the owner's
   own statement, so the protocol needs one rule per claim, not a choice between them. `Q-003` has
   been updated and no longer asks the owner a question it already contains the answer to.
2. **`Q-001`'s stopping condition.** STEW and LEMON are not candidates: §6 says other public
   datasets *"se podran evaluar"* **provided** their methodology and labels suit the objectives.
   They are a conditional option. `Q-001` therefore does not need datasheets for them in order to
   close — only the owner's verdict on the three.
3. **A validation requirement that was nowhere in the repository.** §7: *"un resultado de alta
   precision sobre un unico dataset no sera suficiente para considerar validado el modelo"*. Added
   to `Q-003`, because it decides the shape of the protocol: one dataset gives a result, not a
   validation.

## What it corroborates in the datasheets

- **`DS-002`, two sessions.** §6 says *"dos sesiones por participante"*, which agrees with the
  NEMAR metadata against the three sessions described in the wider literature. Two documents this
  project relies on now say two. Still unconfirmed against the files, and the sheet says so.
- **`DS-003`, eight levels.** §6 says *"ocho niveles de dificultad"*. The data has one baseline plus
  seven Q-value bands. **The misreading is inside the project's founding document**, not only in
  the dataset's name, which is where an unchecked number does the most damage. Recorded in the
  sheet.

## Two deviations from the specification, both the owner's and both deliberate

| Specification | What exists | Decided |
|---|---|---|
| §12: **two** repositories, Dark Factory and product, separate | **one** repository with `factory/` inside it | 2026-12-07, by the owner, recorded in the bootstrap entry |
| §9 and §12: **private** repositories | **public** | 2026-12-08, by the owner |

Neither is a drift. Both are choices taken with the specification open, and they are listed here so
that the next person to read §12 and the repository together is not confused by the difference.

The second one made a sentence in `README.md` false — *"the repository is private and no licence is
granted"* — and that has been corrected in the same commit as this entry. A canon that contradicts
the world is worse than no canon.

## The one real gap the audit found

**§8, the MVP's ten functional requirements, is captured nowhere in the repository.** `vision.md`
has the scope and `architecture/overview.md` has the target architecture, but the list itself —
load datasets, browse participants and sessions, visualise signals, basic processing, feature
extraction, run experimental models, results per participant and condition, compare sessions,
consult an individual profile, show explanations with limitations and confidence — exists only in
the specification.

That is PRD material, and PRD-001 is blocked on `Q-001` to `Q-003`, so the gap is legitimate rather
than an oversight. It is written down here so that whoever writes PRD-001 starts from §8 instead of
inventing a feature list.

## Pending, and who decides

| Pending | Who decides |
|---|---|
| The verdict on DS-001, DS-002 and DS-003 — the only thing `Q-001` now waits on | Owner |
| The validation protocol for `Q-003`, one rule per claim, with the leakage test | Owner approves; agent writes |
| Reading the three publications, which §6 requires before any dataset enters the pipeline | Owner approves the effort; agent does it |
| The licence, now that the repository is public | Owner |
| Carrying §8 into PRD-001 once `Q-001` to `Q-003` are closed | Owner approves the PRD |
