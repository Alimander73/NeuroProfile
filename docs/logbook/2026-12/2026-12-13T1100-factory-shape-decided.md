---
date: 2026-12-13
type: decision
refs: [ADR-0004, ADR-0005, PRD-002]
---

# The factory's shape is decided, and factory work stops pretending to be product

Four decisions in one commit, all of them the owner's, all of them taken **before** any orchestrator
code exists — which is the order `workflow.md` asks for and the reason this entry is a `decision`.

## What was read first

`ADR-0004` carried two unmet prerequisites. The first is now discharged in part: the reference's four
orchestrator files were read on 2026-12-13, downloaded from `rerades/cars` into the session
scratchpad and read there, never executed.

| File | Size | What it is |
| --- | --- | --- |
| `factory/orchestrator.ts` | 31,127 B | the logic: gates, worktrees, ledger, state |
| `factory/run.ts` | 14,652 B | the CLI |
| `factory/merge.ts` | 32,035 B | auto-merge of agent pull requests |
| `factory/trust.ts` | 12,367 B | the trust ladder |

Measured, not inferred: the reference's whole `factory/` is **24 files and ~320 KB of TypeScript**
(`gh api /repos/rerades/cars/contents/factory`), of which the evaluation machinery alone — `evals.ts`,
`eval-run.ts`, `eval-researcher.ts`, `verify-data.ts` — is **108 KB**. `orchestrator.ts` imports one
module and uses it on one line (676); `run.ts`, `merge.ts` and `trust.ts` import each other.

And the central fact: the orchestrator is **a wrapper around the Claude Code CLI in headless mode**.
`buildCommand` shells out to `claude -p <task> --agent … --model … --max-turns … --max-budget-usd …
--permission-mode … --setting-sources project --strict-mcp-config`. `checkCanRun` is a pure function
of (config, agent, clock, ledger rows) with seven gates, and **every input it needs is already
declared in this repository's `factory/budgets.yaml`**, written against the reference on 2026-12-08.
Two per-agent fields are missing here: `permission_mode` and `denied_tools`.

## The decisions

**1. Factory work is not a product story** (`workflow.md`, third track). No PRD, no `PRD-` number;
one issue per piece citing the **ADR point** it implements where a product story would cite `RF` and
`CA`. Rejected: a PRD for the factory, which would copy `ADR-0004`'s twelve numbered points under
another name and answer half its form "none" forever. Rejected harder: leaving it unwritten, because
this path was **already taken silently** — the guard, the budget declaration and the ledger entered
in commit `f2ff720`, with no PRD, no epic and no issue, and the only issues this repository has ever
had are `#26`–`#33` and `#50`, all of `PRD-001`. The same shape of drift as point 12.

Its cost was concrete and is paid in the same commit: two boxes of `definition-of-done.md` were
written assuming a PRD (*"every `CA` cited in the issue"*, *"lists the `RF` and `CA` it covers"*) and
would have become unanswerable. They now name the ADR point as well. **The box is not loosened — it
is told what it is ticked against**, and the test that must be seen to fail stays mandatory.

**2. The orchestrator: Python, seven steps, five subsystems out.** In and out, with the reason for
each exclusion, in `ADR-0004`'s third amendment. Left out: auto-merge (moot at rung 0 with
`auto_merge: false`), the trust ladder, the queue (no backlog of agent tasks exists), automated evals
(108 of the reference's 320 KB) and telemetry (undecided here). The language is forced by `ADR-0002`,
so this is a **reimplementation and not a port** — itself an argument for the smallest version.

Five details are copied verbatim because each is operational scar tissue and none is inferable:
`FACTORY_AGENT` in the child's environment — **which is what wakes this repository's guard**; a shell
that is not the person's, because their `.zshrc` aliases broke runs upstream; one retry on
authentication failure, because an interactive session rotates the token; the worktree cut from
`origin/main` and not `HEAD`; and the state branch merged with a merge commit, never squashed.

**3. The `when` moved, and it revises a decision taken two days ago.** `ADR-0004`'s 2026-12-11 note
fixed the orchestrator after *the first end-to-end result*, because "there is nothing to put through
it". The revision's reason is **inside that same note**: its point 3 chose the `QA & Validation
Engineer` as first agent, whose work — checking the definition of done on pull requests — depends on
no part of the product and is available today. The two points were taken together and pull against
each other by exactly that much. The new `when` is **once `PRD-002`'s stories are cut**.

What the factory buys here is explicitly **not throughput**: `guard_paths.py` is proven in tests and
has never been exercised in a real run, because nothing sets `FACTORY_AGENT`; and the eight
`bootstrap` numbers of `budgets.yaml` cannot be raised with ledger evidence while the ledger is
empty. The risk of this direction is recorded too, and it is not cost: building factory is more
entertaining than closing scientific questions, and the bottleneck of this project is still the
owner's decisions.

**4. `ADR-0005`: one declared machine launches the factory.** `ADR-0004` required an ADR for the
two-machine problem before anything runs unattended. The reference's `ADR-0013` — read in full, 242
lines — does **not** solve it and says so under *bad or to watch*: *"if one day there are two machines
launching the factory, this ADR is not enough."* It solves a different problem, and solves it from an
observed failure: a working copy dirtied every night and a task list showing 21 when 7 remained.

With two launchers: the lock is a local file the other machine cannot see; `checkCanRun` reads a
ledger whose unpushed rows are invisible, so **the budget undercounts silently**, which is the whole
safety mechanism of point 3; and two writers on one state branch lose rows. Rejected: a remote lock
built on git (every run would need the network, and a crashed run strands the lock for a person to
clear); recording the machine and detecting two afterwards (kept as a *part* of the decision, not as
the decision, because "you find out next morning" is not a brake). One distinction carries the ADR:
*the project must run on both platforms* is about the code, and is **not** *the factory must launch
from both*, which nothing requires.

**5. The trust ladder waits, with a written trigger: the fifth merged agent pull request** — the
first moment `STREAK = 5` could report anything but rung 0. Three of its four `unclean` causes are
unmeasurable here (no Reviewer labelling `review:changes`, no convention that a fix cites what it
fixes), and the reference's own ladder grants nothing: its header records *"a level 1 merges nothing
for now"*, for want of a gate it never built. Nothing is lost by waiting, because what the ladder
needs — merged pull requests, their files, their CI, who committed after they opened — lives in git
and GitHub and stays there.

## Recorded, not decided

`guard_paths.py` protects eight prefixes to the reference's five, and is stricter where it matters for
a scientific project: an agent here cannot touch `docs/science/` or `tests/`, so it cannot change
**what counts as a correct result**. But **`.github/` is in neither list**. This is not an open door —
an agent writes only inside its granted `write_paths` — what is missing is the override that ignores
any grant. Adding it is recommended as part of the orchestrator's work and belongs in an issue.

An earlier claim in this session that the reference treats CI configuration as untouchable "in both
places" was wrong, and is corrected here: `.github/` appears only in `trust.ts`'s `NEVER_ALONE`, which
governs trust areas, not writes.

## The limit of the reading

The four files are 1,893 lines and **they were not read in full**. Read closely: the header docblocks
of all four, `orchestrator.ts`'s exported surface, `checkCanRun`, `buildCommand`, `RESULT_INSTRUCTION`,
`classify`, `openWorkspace`, `closeWorkspace`, `execute`, the configuration types, all of `trust.ts`'s
event logic, and `factory/README.md`. **Not read:** the CLI body, `merge.ts`'s merge rules in detail,
and the seven imported modules. The prerequisite in `ADR-0004` is therefore discharged **for the
architecture and the control core, not for `merge.ts` and `trust.ts`** — which this amendment removes
from scope. If either is ever brought back in, that prerequisite reopens.
