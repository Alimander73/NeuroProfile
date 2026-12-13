# ADR-0004 — The agent factory: permissions, budget and the record

- **Status:** accepted
- **Date:** 2026-12-08
- **Accepted 2026-12-08** by the owner. From this line on the decision is immutable: it is
  superseded, or amended with a dated note, never edited.
- **Amended 2026-12-08:** point 4 of the Decision says that with no `FACTORY_AGENT` in the
  environment the guard "blocks nothing, so interactive work in this repository is unaffected."
  **That sentence is false as written, and it was observed to be false on the day this ADR was
  accepted.** Every `Bash`, `Write` and `Edit` call in the 14:50 session was refused, with no
  `FACTORY_AGENT` set anywhere, because `.claude/settings.json` had been read while
  `feat/factory-guard` was checked out and the hook configuration stayed in the session's memory
  after a branch change removed `guard_paths.py` from the working tree. A `PreToolUse` hook that
  cannot start blocks the tool exactly as if it had denied it, so the guard was neither inert nor
  enforcing: the repository was unusable, inside a factory run or outside one. The incident is
  recorded in
  [`2026-12-08T1450-the-guard-blocked-the-session.md`](../../logbook/2026-12/2026-12-08T1450-the-guard-blocked-the-session.md).

  The property, restated with the condition it depends on:

  > The guard is inert outside a factory run **provided its script is present.** If the script is
  > absent, every write and every command is refused, whatever the environment says.

  **"Fails closed" in point 4 is unchanged and still right**: a guard that vanished quietly would
  be worse than one that blocks. What was wrong was stating a property without its precondition,
  which is the failure mode this repository keeps finding — the artefact looked complete. The
  precondition is now held by a control rather than by documentation:
  `test_every_hook_command_names_a_script_that_exists` fails if `.claude/settings.json` names a
  script the commit does not carry, and `test_the_guard_is_wired_to_every_tool_that_can_write`
  fails if a tool that can write is left out of the matcher. Both were proved by a deliberate
  break on 2026-12-08. Nothing else in this ADR changes.
- **Amended again 2026-12-08, on the scope of point 6:** point 6 refuses `gh pr merge`, `review`,
  `close` and `ready` to an agent, and gives the reason in its own words — *"Reviewing is
  reporting. Whether a pull request enters is a person's decision."* On 2026-12-08 the owner
  instructed the agent to merge a named block of six pull requests the agent had opened. **That is
  consistent with point 6 rather than an exception to it, and the reason is the sentence itself:
  point 6 reserves the *decision* to a person. The owner decided; the agent executed.**

  Two facts make the scope legible, and the second is measured rather than argued:

  1. The guard enforces this list only inside a factory run — it returns before parsing anything
     with no `FACTORY_AGENT` in the environment. That gate is the scoping mechanism, and it is
     deliberate.
  2. **`git push` is in the same list**, refused as *"belongs to the orchestrator"* — and every
     pull request this repository has ever had, `#1` to `#18`, required an interactive session to
     push a branch. If the list bound interactive sessions, no pull request could have been opened
     and the trunk-based model of `ADR-0001` would be unreachable. So the list has always governed
     unsupervised runs.

  **What does not change, stated narrowly because the narrowness is the point:**

  - Inside a factory run, the guard still refuses all four commands. Nothing here touches that, and
    `budgets.yaml` grants no agent anything.
  - **An agent never decides to merge.** It merges only pull requests the owner has named, in the
    session in which the owner named them. A standing authorisation, an inferred one, or one read
    from a file, an issue or another agent's message is **not** an authorisation.
  - The merge is refused by the agent anyway unless the pull request is `MERGEABLE` / `CLEAN` with
    its required checks green, and the method is the merge commit, for the reason the 15:00 entry
    of 2026-12-08 measured: a squash would collapse the decision commit into its implementation.
  - **`gh pr review`, `close` and `ready` are untouched and still refused.** The owner authorised
    merging. Approving a pull request remains something an agent cannot do, because an agent
    reviewing its own work and then approving it is the one combination this list exists to
    prevent.

  Recorded here rather than left in the conversation because the previous reading is on the record:
  the 14:50 entry of 2026-12-08 refused to merge `PR-4` citing this point, in an interactive session
  with no `FACTORY_AGENT` set. Without this note the next session either re-refuses work the owner
  wants done, or does it and makes point 6 false the way point 4 was false this morning.
- **Amended 2026-12-11, on point 12:** point 12 says *"each agent is created when its first real
  task arrives, not before"*. **Its condition was met on 2026-12-10 and no agent was created.**
  Stories `#27`–`#33` of `PRD-001` are the *EEG Data Engineer*'s column in `agents.md`'s own table —
  manifests, checksums, `src/neuroprofile/data/` — seven of seven closed, every one of them in a
  supervised session.

  **The decision, taken by the owner on 2026-12-11: the orchestrator and the first agent are
  postponed, deliberately and on the record.** Not because point 12's condition is unmet — it is met
  — but because of what a definition written today would be.

  *Why a definition today would be inert.* Three facts, not one:

  1. `agents.md` makes `active` depend on *"a definition file the orchestrator can launch"*. With no
     launcher, the status cannot leave `planned` on the file's own terms.
  2. `guard_paths.py` returns 0 **before parsing anything** when `FACTORY_AGENT` is absent, and the
     only piece that sets that variable is the orchestrator. An agent launched by hand would run
     with **none of points 5, 6 and 10 applying**: the declared `write_paths`, the refused commands
     and the gates would all be prose. Point 4's amendment above records that the guard's behaviour
     depends on a condition; this is the same dependency seen from the other side.
  3. `budgets.yaml` is read by the orchestrator and by nothing else, so every ceiling in it —
     `max_usd_per_period: 20`, `max_runs_per_day: 4`, `allowed_hours`, `stop_file` — has no reader.

  Which is `agents.md`'s own sentence applied to the factory itself: *a rule that only exists in an
  instruction file is a request.*

  *What this amendment changes.* **Nothing in the Decision.** It removes **point 12 as the
  explanation of why there is no orchestrator**, because that explanation has expired.
  `factory/README.md`, `docs/process/agents.md` and `budgets.yaml`'s comment above `agents: {}` all
  cited point 12 for a state it no longer accounts for; all three carry a dated correction as of
  today.

  *The trigger, written down so that the next session does not have to guess.* The orchestrator and
  the first agent are built when **a PRD exists whose stories do not decide science** — the
  preprocessing PRD that `Q-010`, `Q-011` and `Q-012` will bound is the expected one. The reason is
  not scheduling: almost everything open today is the owner's to decide, and an agent cannot take
  those decisions, so a first agent built now would have no task that is not science.

  Two prerequisites, both already on this ADR's record and neither satisfied:

  - the four files of the reference's orchestrator — `orchestrator.ts`, `run.ts`, `merge.ts`,
    `trust.ts` — **have never been read**, and the *Options considered* section claims nothing about
    them on purpose;
  - *What to watch* requires **a separate ADR for the two-machine problem before the factory runs
    unattended**, and the Windows-and-macOS requirement makes two machines the likely state rather
    than a hypothesis.

  *What is explicitly not decided here.* Whether the orchestrator is built at all, in what order
  against the product, and whether the first agent is the `EEG Data Engineer`. This note records a
  **postponement and its trigger**, not a plan. Nothing else in this ADR changes.
- **Amended 2026-12-11, later the same day, deciding what the note above left open:** the owner
  decided the three questions that amendment deferred.

  1. **The orchestrator is built.** Not abandoned, not conditional on anything beyond the trigger
     already recorded above.
  2. **The product goes first**, up to and including the first end-to-end result. The factory buys
     **unattended throughput**, and there is nothing to put through it: one PRD exists, and the
     bottleneck is decisions reserved to the owner that no agent may take. The counter-argument was
     weighed and is on the record — in this project the methodology is part of what is being built,
     not only the means — and it did not win, for a reason worth keeping: *building an orchestrator
     before there is a repeatable task teaches how to build an orchestrator, not how to operate a
     factory.* `ops/runs/` stays empty either way until there are tasks.
  3. **The first agent is the `QA & Validation Engineer`, not the `EEG Data Engineer`.** This
     reverses the expectation the rest of the repository carried, and the criterion is **blast
     radius when it is wrong**:

     | | `EEG Data Engineer` | `QA & Validation Engineer` |
     | --- | --- | --- |
     | Writes in | `data/manifests/`, `src/neuroprofile/data/`, `src/neuroprofile/signal/` | **pull request comments** — the smallest path in `agents.md`'s table |
     | Its first available task | preprocessing: the most science-adjacent code in the project | checking the definition of done, which has four owner-only boxes and no systematic checker |
     | Cost of a wrong run | a **plausible number about the wrong seconds** — the exact failure this project produced by hand on 2026-12-10 | a wrong comment on a pull request |

     And a secondary effect that is the point rather than a bonus: a QA agent commenting on the pull
     requests of supervised sessions **fills `ops/runs/` with cheap rows**, which is the only way the
     ceilings in `budgets.yaml` get raised *with evidence from the ledger* rather than by decree —
     which is what point 9 and that file both ask for, and what neither can have while the ledger is
     empty.

  *Still not decided, and not by this note either:* when the orchestrator is written, what it is
  written in, and how it is scheduled on two platforms. The trigger in the amendment above is
  unchanged, and so are its two unmet prerequisites. Nothing in the Decision changes.
- **Amended 2026-12-13, answering the three the note above left open, and revising the `when` it
  fixed.** The reference's four orchestrator files were read on 2026-12-13 — the first of the two
  prerequisites, discharged for the architecture and for the control core, **not** for `merge.ts`
  and `trust.ts` in detail, which this note's point 4 removes from scope. What was read, with the
  figures that decide the rest: the reference's `factory/` is **24 files and ~320 KB of
  TypeScript**; `orchestrator.ts` is one import from standalone and uses it in one line, while
  `run.ts`, `merge.ts` and `trust.ts` are mutually coupled; and the orchestrator is a **wrapper
  around the Claude Code CLI in headless mode** (`claude -p <task> --agent … --max-budget-usd …
  --setting-sources project --strict-mcp-config`).

  1. **In what: Python, with uv.** Forced by `ADR-0002`, where Node is only for `web/`. The
     reference's TypeScript is therefore **reimplemented, not ported**, and that is itself an
     argument for the smallest version that runs.
  2. **How it is scheduled on two platforms: it is not.** `ADR-0005` declares a single launching
     machine, so one scheduler is needed and not two. This answers the third open question by
     removing it.
  3. **When: once `PRD-002`'s stories are cut** — not after the first end-to-end result, which is
     what the 2026-12-11 note fixed. **This revises that note's point 2, and the reason it is
     revised is inside the same note.** Its justification was that "there is nothing to put through
     it", and its point 3 then chose as first agent the `QA & Validation Engineer`, whose work —
     checking the definition of done on pull requests — **depends on no part of the product and is
     available today**. The two decisions were taken together and pull against each other by
     exactly that much. What the factory buys here is not throughput: `guard_paths.py` is proven in
     tests and **has never been exercised in a real run**, because nothing sets `FACTORY_AGENT`, and
     the eight `bootstrap` numbers of `budgets.yaml` cannot be raised with ledger evidence while the
     ledger is empty. `ops/runs/` stays empty until the orchestrator exists; that is the cost being
     paid, not a side effect.
  4. **What it is: seven steps, and the five subsystems that are left out.** The orchestrator
     checks the gates of `budgets.yaml`, opens a worktree, launches the agent with its limits,
     keeps the trace, closes the worktree, opens the pull request if the run succeeded and
     `auto_pr` is on, and appends one ledger row. Left out, each for its own reason: **auto-merge**
     (`auto_merge: false` makes it moot at rung 0), **the trust ladder** (see point 6),
     **the queue** (there is no backlog of agent tasks), **automated evals** (the reference's are
     108 KB of the 320) and **telemetry** (no decision exists on it here). An agent definition and
     a `budgets.yaml` entry are part of the work, not a sequel to it.
  5. **Five details of the reference are copied verbatim**, because each is operational scar tissue
     and none is inferable: `FACTORY_AGENT` in the child's environment, which is **what wakes this
     repository's guard**; a shell that is not the person's, because their `.zshrc` aliases broke
     runs; one retry when authentication fails, because an interactive session rotates the token;
     the worktree cut from `origin/main` and not `HEAD`; and the state branch merged with a merge
     commit, never squashed.
  6. **The trust ladder is deferred with a written trigger: the fifth merged agent pull request**,
     which is the first moment `STREAK = 5` could report anything other than rung 0. Three of its
     four `unclean` causes are unmeasurable here today, and the reference's own ladder grants
     nothing: *"a level 1 merges nothing for now"*, for want of a gate it never built.

  *Still not decided here.* Whether the factory's own work needs a PRD was decided the same day, in
  `workflow.md`, not in this ADR. And a gap this reading found is **recorded, not decided**: the
  protected list of `guard_paths.py` has eight prefixes to the reference's five, but **`.github/` is
  in neither**. Adding it is recommended as part of the orchestrator's work; it is a tightening of a
  security control and belongs in an issue, not in a note. Nothing in the Decision changes.
- **Noted 2026-12-13, hours after the amendment above: its trigger is met.** `PRD-002`'s stories were
  cut the same day — epic `#57`, stories `#58`–`#63` — so *"once `PRD-002`'s stories are cut"* is
  **satisfied**, and the orchestrator is the next piece of factory work rather than a pending
  condition. This note records a fact, not a decision, and changes nothing. The two prerequisites are
  now **one**: the reference's orchestrator files were read on 2026-12-13, and the two-machine problem
  has its ADR (`ADR-0005`) — so what remains before anything runs unattended is the orchestrator
  itself. `ops/runs/` is still empty and the guard has still never refused anything in a real run.

## Context

`CLAUDE.md` says no factory exists, and `../../process/agents.md` lists seven roles with every
row marked `planned`. The owner's second objective for this project is to learn the way of working
of the reference repository `rerades/cars`, so the shape of the factory is not a matter of taste:
it is the thing being learnt.

That repository was read directly on 2026-12-08 rather than recalled. What is below is what its
files say.

| Fact | Where it was read |
| --- | --- |
| `factory/budgets.yaml` declares, per agent: `model`, `max_runs_per_day`, `max_usd_per_period`, `max_usd_per_run`, `max_turns_per_run`, `api_key_env`, `write_paths`, `allowed_tools`, `network` | the file itself |
| It declares globally: `max_concurrent_runs`, `max_runs_per_day`, `on_rate_limit`, `allowed_hours`, `timezone`, `default_model`, `period`, `max_usd_per_period`, `stop_file: factory/STOP`, `auto_pr`, `auto_merge` | same |
| Every number carries an inline comment with the date it changed and the measurement that justified it — *"25 -> 40 on 2026-11-12: the run was cut at 26 turns and 0.81 USD"* | same |
| Ten agent definitions: architect, designer, developer, devops, planner, product, researcher, retoucher, retro, reviewer | `.claude/agents/` |
| Two hooks, `guard_paths.ts` and `log_action.ts`, wired as `PreToolUse` on `Write\|Edit\|MultiEdit\|NotebookEdit\|Bash` and `PostToolUse` on those plus `WebFetch\|WebSearch` | `.claude/settings.json` |
| The guard reads the hook JSON on stdin and **blocks with exit code 2 and the reason on stderr**; outside a factory run, with no `FACTORY_AGENT` in the environment, it blocks nothing | `.claude/hooks/guard_paths.ts` |
| An internal error inside the guard calls the same `deny()` as a violation | same |
| Paths no agent may write, whatever its `write_paths`: `factory/`, `.claude/`, `.git/`, `.secrets/`, `ops/runs/` | same |
| Commands refused outright, each with its reason: `git push` *("reserved to the orchestrator")*, `git checkout\|switch main`, `rm -rf`, `sudo`, anything naming `.secrets`, `curl … \| sh`, installing an undeclared package, running a package not in the manifest, and `gh pr merge\|review\|close\|ready` *("approving, closing or merging a pull request is not an agent's job")* | same |
| A monthly append-only ledger, one file per month | `ops/runs/2026-09.jsonl` … `2026-12.jsonl` |
| Its `main` is **not protected**, and it declares no rulesets | `gh api /repos/rerades/cars/branches/main --jq '.protected'` → `false` |

The last row is the one that reframes everything. The enforcement is not in GitHub's settings. It
is in the factory: a hook that fails closed, a file that declares what each agent may touch, and a
ledger an agent cannot write. Two logbook entries of this repository were spent chasing a branch
protection `403` that guarded a capability the reference does not use.

## Options considered

**Run every agent by hand, interactively, with no factory.** Rejected. It works, and it is what
has happened so far, but it leaves no record that outlives the conversation, no ceiling on cost,
and no mechanism that holds when an instruction is forgotten. `CLAUDE.md` already asserts rules
that nothing enforces.

**Copy the reference factory as it stands.** Rejected, and this is the clearest case of a
reference practice that does not fit. It is TypeScript run with `node`, and ADR-0002 pins Python
with `uv`. It is scheduled with `factory/launchd/*.plist.example`, and launchd exists only on
macOS, which would break the Windows half of a requirement the owner set before any code was
written. The *mechanisms* transfer; the implementation does not.

**Declare permissions only in the Claude Code settings allowlist, with no hook.** Rejected. An
allowlist decides which tools may run. It does not decide which paths may be written, and it
cannot fail closed: there is no place in it to say *"if you cannot tell, refuse"*.

**Rely on the agent's instructions to keep it inside its paths.** Rejected. An instruction is not
an enforcement. The entire value of the guard is that it holds precisely when the instruction is
forgotten, misread, or outweighed by a plausible-looking local reason — which is the normal failure
mode, not an exotic one.

**Adopt the reference's current settings wholesale, `auto_merge: true` included.** Rejected, and
the reason generalises. That repository reached `auto_merge: true` after months of runs recorded in
`ops/runs/`, and its own budget file still carries `retoucher_auto_merge: false` for the agent that
has not earned it. Copying the endpoint without the evidence copies someone else's accumulated
trust. The mechanism is adopted; the rung is not.

## Decision

1. The factory lives in `factory/` in this repository, with `.claude/` beside it, as settled on
   2026-12-07. It is extracted to its own repository only when there is something reusable to
   extract.

2. `factory/budgets.yaml` is the single declaration of what an agent may do, with the same shape as
   the reference: a `global` block, an `agents` block, and per agent `write_paths`,
   `allowed_tools`, `network`, `model` and the `max_*` ceilings. `global.stop_file` is
   `factory/STOP`: if the file exists, no new run starts.

3. **Every number in it carries an inline comment with the date it changed and the measurement that
   justified the change.** This is adopted deliberately and as a rule, not as a style: it makes a
   budget a measured quantity with a history instead of a guess that nobody dares touch.

4. A `PreToolUse` hook, `.claude/hooks/guard_paths.py`, invoked with `uv run`, blocks a violating
   call with exit code 2 and the reason on stderr. **It fails closed**: an internal error in the
   guard denies the action rather than allowing it. With no `FACTORY_AGENT` in the environment it
   blocks nothing, so interactive work in this repository is unaffected.

5. Paths no agent may write, whatever its `write_paths` says:

   | Path | Why |
   | --- | --- |
   | `factory/` | an agent does not rewrite the rules that constrain it |
   | `.claude/` | nor its own definition |
   | `.git/`, `.secrets/` | as in the reference |
   | `ops/runs/` | nor the record of what it did |
   | `docs/architecture/adr/` | an accepted decision is not an agent's to change |
   | `docs/science/` | the open questions, the datasheets and the validation protocol are the owner's, per `CLAUDE.md` |
   | `tests/` | the splits and the leakage tests are the validation protocol expressed as code |

   The first four rows are the reference's list. The last three are this project's, and they exist
   because this project has a scientific contract that the reference has no equivalent of.

6. Commands refused outright, with the reference's list adapted to a Python repository: `git push`,
   which belongs to the orchestrator; `git checkout` or `switch` to `main`; `rm -rf`; `sudo`;
   anything naming `.secrets`; `curl … | sh`; installing a package that is not declared in
   `pyproject.toml`; running a package that is not declared; and `gh pr merge`, `review`, `close`
   or `ready`. **Reviewing is reporting. Whether a pull request enters is a person's decision.**

7. One run is one git worktree and one branch, `agent/<agent>/<run_id>`, which ADR-0001 already
   names.

8. The ledger is `ops/runs/YYYY-MM.jsonl`: one line per run, append-only, one file per month so
   that two runs never contend for the same path. The orchestrator writes it; agents cannot.
   **No metric is reported without its ledger row**, which is what `CLAUDE.md`'s "nothing is
   invented" means in practice.

9. The factory starts at `auto_pr: true`, `auto_merge: false`. An agent may open a pull request;
   nothing merges without the owner. Rungs are climbed with evidence from `ops/runs/`, recorded in
   a later ADR, never by decree.

10. Gates no agent may cross, in addition to the paths above: downloading a dataset that has no
    approved datasheet; changing the splits, the leakage rules or the validation protocol; and
    presenting a model output as a measurement of a mental state.

11. The orchestrator is a plain command, so that scheduling is the operator's and not the
    repository's. The reference schedules with launchd, which is macOS-only; here the schedule is
    launchd on macOS or Task Scheduler on Windows, documented in `../../process/platforms.md`, with
    no `.sh` and no `.ps1` in the repository, per ADR-0002.

12. Nothing above is built until this ADR is accepted, and each agent is created when its first
    real task arrives, not before. A catalogue of agents with no tasks is a catalogue of guesses.

## Consequences

**What this buys.** A rule that holds when the instruction is forgotten. A ceiling on cost that
exists before the first expensive night rather than after it. A record that makes every reported
number traceable to the run that produced it. And, as in the reference, no need for branch
protection: the merge gate is in the factory, where it can be read, tested and versioned.

**What it costs.** The guard is a second expression of rules that also live in prose, so the two
can drift; the prose is the contract and the guard is the enforcement, and when they disagree it is
a defect in one of them. A `write_paths` list will refuse legitimate work until it is tuned, and
every refusal is friction the owner feels. The hook runs on every write and every shell command, so
it has to be fast.

**What to watch.**

- **The guard needs positive controls.** A test must assert that a denial actually denies. This
  repository has already had one checker that could never have passed its own control, and it was
  the control that found it. A guard with no proof that it refuses is decoration.
- **The guard's authority rests on the orchestrator being the only launcher.** It activates on
  `FACTORY_AGENT` in the environment, exactly as the reference does, which means its reach ends
  where that convention ends. This is a known limitation, recorded rather than hidden.
- **Two machines.** The reference's own ADR-0013 declares the risk of a factory running from two
  places. The Windows-and-macOS requirement of this project turns that from a hypothesis into a
  likely state of affairs. Nothing here solves it; it needs its own ADR before the factory runs
  unattended.
