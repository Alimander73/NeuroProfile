---
date: 2026-12-11
type: decision
refs: [ADR-0004, PRD-001, Q-010, Q-011, Q-012]
---

# The orchestrator is postponed, and point 12 stops being the reason

## What the owner asked

Whether the agents had started working, or the software was still being built. The answer was
neither, and checking it rather than recalling it turned up something worth a decision.

## What was measured, not recalled

| Check | Result |
| --- | --- |
| `ls -R .claude/` | `hooks/guard_paths.py`, `settings.json`, `worktrees/` — **no `agents/` directory**, so not one definition exists |
| `ls factory/` | `README.md`, `budgets.yaml`, `ledger.py` — **no orchestrator** |
| `ops/runs/` | `.gitkeep` and nothing else: **zero `.jsonl`, zero runs ever recorded** |
| `docs/process/agents.md` | **7 of 7 roles `planned`** |

**No agent has ever run.** Everything in this repository — the contract, the ADRs, the readers, the
download, `Q-009` — came out of supervised sessions. And a detail worth stating plainly: in those
sessions the guard is **dormant**, because `guard_paths.py` returns 0 before parsing anything when
`FACTORY_AGENT` is absent. None of the work done so far passed through the factory's restrictions.

## The thing that had quietly stopped being true

`ADR-0004` point 12: *"each agent is created when its first real task arrives, not before."*

**That condition was met on 2026-12-10.** Stories `#27`–`#33` of `PRD-001` are the *EEG Data
Engineer*'s row in `agents.md`'s own table — manifests, checksums, `src/neuroprofile/data/` — and
all seven closed. No agent was created.

Nothing broke: supervised work is **more** control than the factory gives, not less. But three
files were citing point 12 as the reason there is no orchestrator, and point 12 no longer accounts
for that state:

- `factory/README.md` — *"there is no orchestrator and there are no agents, **because** ADR-0004
  point 12…"*
- `docs/process/agents.md` — *"agents are created one at a time, when their first real task
  arrives"*
- `factory/budgets.yaml` — the comment above `agents: {}`

A justification that has expired is the exact shape of drift this project keeps catching: a precise
statement that stayed on the page after the thing it described changed.

## The decision

**The owner chose, on 2026-12-11, to record the postponement rather than build the orchestrator or
leave the gap unexplained.** Three options were put; this was option C.

| | Option | Outcome |
| --- | --- | --- |
| **A** | Nothing: carry on in supervised sessions | Not chosen. It leaves the expired justification on the page |
| **B** | Build the minimum orchestrator and the first agent | Not now. It becomes the trigger below |
| **C** | Record the postponement in writing, with its trigger condition | **Chosen** |

## Why a definition written today would be inert, in three facts

This is the content of the amendment, and the reason C is not merely bookkeeping:

1. **`agents.md`'s own criterion.** `active` requires *a definition file the orchestrator can
   launch*. With no launcher the status cannot leave `planned` on the file's own terms.
2. **The guard would be asleep.** `FACTORY_AGENT` is set by the orchestrator and by nothing else, so
   an agent launched by hand runs with **none of points 5, 6 and 10 applying** — declared
   `write_paths`, refused commands and gates all reduced to prose.
3. **The budget would have no reader.** `max_usd_per_period: 20`, `max_runs_per_day: 4`,
   `allowed_hours`, `stop_file`: all read by the orchestrator, by nothing else.

Which is `agents.md`'s own sentence turned on the factory: *a rule that only exists in an
instruction file is a request.*

## The trigger, so the next session does not have to guess

**The orchestrator and the first agent are built when a PRD exists whose stories do not decide
science** — expected to be the preprocessing PRD that `Q-010`, `Q-011` and `Q-012` will bound.

The reason is not scheduling. Almost everything open today is the owner's to decide, and an agent
cannot take those decisions, so a first agent built now would have no task that is not science.

Two prerequisites, both already on `ADR-0004`'s record and **neither satisfied**:

- the reference's four orchestrator files — `orchestrator.ts`, `run.ts`, `merge.ts`, `trust.ts` —
  **have never been read**, and `ADR-0004` claims nothing about them on purpose;
- *What to watch* requires **a separate ADR for the two-machine problem before the factory runs
  unattended**, and this project's Windows-and-macOS requirement makes two machines likely rather
  than hypothetical.

## What was written

- **`ADR-0004`**: a dated amendment under *Status*, **the body untouched**, as the two amendments of
  2026-12-08 did. It changes nothing in the Decision; it removes point 12 as the *explanation*.
- **`factory/README.md`**, **`docs/process/agents.md`**, **`factory/budgets.yaml`**: a dated
  correction each, beside the expired clause rather than instead of it. `agents.md` now says what
  `planned` means today: **not** "its task has not arrived".
- **`CLAUDE.md`**: the pointer to the amendment, and one number fixed — it said *"those six
  stories"* where the paragraph above it says seven, and seven is right.

## What was not done

No orchestrator, no agent definition, no entry in `budgets.yaml`'s `agents` map, no code. The
postponement is recorded; **whether the orchestrator is ever built, in what order, and whether the
first agent is the `EEG Data Engineer` are not decided** by this entry or by the amendment.

## The lesson

The repository was asked a question about itself and answered it from four commands. That is the
claim this methodology makes, and it held. What it did not do on its own was notice that one of its
reasons had expired — **a justification needs re-reading when the thing it justifies changes
state**, and nothing in the suite can assert that.
