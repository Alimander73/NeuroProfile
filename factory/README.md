# The factory

The supervised multi-agent machinery. [ADR-0004](../docs/architecture/adr/0004-the-agent-factory.md)
governs it and was accepted on 2026-12-08.

**What exists today.** The guard, the budget declaration, the budget check, the ledger and - since
2026-12-13, issue `#79` - the orchestrator. It is the piece that sets `FACTORY_AGENT`, so it is what
makes the guard anything other than a dormant script. **One agent exists**, since 2026-12-13 and issue `#81`: the `QA & Validation Engineer`, chosen over
the `EEG Data Engineer` on blast radius (`ADR-0004`, amended 2026-12-11). Six roles of
`../docs/process/agents.md` stay `planned`, because `ADR-0004` point 12 creates an agent when its
first real task arrives and not as a catalogue.

*Corrected 2026-12-11.* The clause after "because" has expired. **Point 12's condition was met on
2026-12-10**: stories `#27`–`#33` of `PRD-001` were the *EEG Data Engineer*'s work and all seven
closed, in supervised sessions, and no agent was created. What exists today is the same, and the
reason is now a different one — a definition written before an orchestrator exists would be inert,
because this guard is dormant without `FACTORY_AGENT` and `budgets.yaml` has no other reader. The
owner postponed the orchestrator on 2026-12-11 and `ADR-0004` carries the postponement and the
condition that ends it.

| File | What it is |
| --- | --- |
| `budgets.yaml` | the single declaration of what each agent may do, and of which machine may launch the factory (`global.launch_host`, ADR-0005 point 1). Its `agents` map is empty on purpose |
| `orchestrator.py` | the steps of one run: the gates, the worktree, the launch, the trace, **the commit of whatever the agent left behind**, the close, the pull request, the row. It is also what reads git for the tenth gate, since `gates.py` reads nothing |
| `run.py` | the command - `uv run python -m factory.run --agent <name> --task <text>`, plus `--status` and `--dry-run`, which launch nothing |
| `gates.py` | the budget check: ten gates, every one that refuses says why. Pure - no clock, no filesystem, no subprocess, no git |
| `ledger.py` | the only writer of `../ops/runs/YYYY-MM.jsonl`; refuses incomplete rows |
| `../.claude/hooks/guard_paths.py` | the `PreToolUse` guard that refuses what ADR-0004 forbids, over nine protected prefixes: the eight of point 5 and `.github/`, added by issue `#80`. Its network gate names `gh` whole since issue `#89`, and since issue `#101` every refusal is appended to the log named by `FACTORY_DENIAL_LOG` |
| `../.claude/settings.json` | wires the guard on `Write`, `Edit`, `MultiEdit`, `NotebookEdit` and `Bash` |
| `../.claude/agents/` | one definition file per agent. Its name, the key in `budgets.yaml` and the `--agent` the orchestrator passes are **one string**, which a test asserts |
| `STOP` | not in the repository, and gitignored. While the file exists, no new run starts |

## How the guard behaves, and why it is safe to have it wired now

It exits 0 immediately when `FACTORY_AGENT` is absent from the environment, before parsing
anything. So it is inert during interactive work, and a defect in its parsing cannot block a
person. Inside a factory run it denies with exit code 2 and the reason on stderr, which is what
reaches the agent that tried.

`gates.py` fails closed for the same reason and in the same direction: a ceiling that is not a
number, a window it cannot parse, a timezone that does not exist or a ledger row whose `started`
cannot be placed in a day each **refuse the run** and say which one it was. `ADR-0005` names the
failure being avoided — a budget that stops counting **silently** — so anything unreadable has to
mean stop rather than carry on with a smaller total.

## What refuses a run

Ten gates, and the tenth is not about the budget. In order: the `STOP` file; an agent that is not
declared; a machine that is not `global.launch_host`; the hours; the runs recorded today, globally
and for this agent; the spend this period, globally and for this agent; the runs already in flight;
and — since 2026-12-22 and issue `#103` — **the commit of the checkout that is launching.**

That last one exists because `run.py` imports the orchestrator from the checkout the file sits in
while `orchestrator.py` cuts the run's worktree from `origin/main` (`ADR-0004`, amended 2026-12-13,
point 5). When those two commits differ, the code deciding the run is not the code the agent gets.
A dry run on 2026-12-22 at 19:22 was exactly that: `#102` merged, the launching working tree still
at `787ea5f`, so the agent would have had the new guard and the orchestrator would have been the old
one — a guard refusing and recording nothing because nobody told it where, and a row from a `ledger`
whose `REQUIRED` had no `denials`. The run would have come out `finished` and proved nothing, and
both `--status` and `--dry-run` said `allowed`.

Three consequences worth knowing before reading the code:

- **The `git fetch` is step 1, not step 2.** It moved out of `open_workspace` and in front of the
  gates, because at 19:22 the working tree and the unrefreshed local `origin/main` were the same
  commit: a gate comparing those two would have called them equal. A fetch that fails refuses the
  run rather than trusting the ref it could not refresh.
- **`--status` reaches no network, and so compares what this checkout already knows.** `ADR-0005`
  point 4 keeps the other machine able to ask, and that machine may be offline. `--dry-run`
  rehearses a run, so it refreshes first, like a run.
- **The comparison is the whole commit**, not `factory/` alone. The owner chose that on 2026-12-22
  over the narrower version: a list of the directories that matter is a list that goes stale, which
  is this same defect in a new place. The cost is a refusal whenever the launching checkout is
  behind on anything at all, and the refusal names both commits so that the fix is one `git pull`.

It **fails closed**: any error inside the guard denies the call. A guard that allows whatever it
failed to understand is decoration, which is why `tests/test_guard_paths.py` asserts the denials
rather than describing them.

Since issue `#101` it also **leaves a record a run outlives**: one JSON line per refusal in the file
`FACTORY_DENIAL_LOG` names, which `orchestrator.py` counts into the ledger row. The record is
subordinate to the refusal and the order says so — the reason reaches the agent first, the line is
written second, and the write can fail without changing anything: a log that cannot be opened leaves
the door shut, which `test_a_log_that_cannot_be_written_still_refuses` is there to prove.

Its prerequisite is `uv` on `PATH`, since `../.claude/settings.json` invokes it with `uv run`
(ADR-0002 forbids shell scripts, and `uv run` is the one invocation that is identical on Windows
and macOS).

## Who commits an agent's work

**The agent does, and the orchestrator holds when it forgets** — decided by the owner on 2026-12-22
after the fire drill, over the two narrower options (the orchestrator alone, or the instruction
alone).

Nothing ever forbade an agent from committing. `git push` is the only git verb in the guard's
`BANNED`, and a `Bash` call is checked against that list and the network list, never against the
protected prefixes. What was missing was the job: `.claude/agents/qa-validation-engineer.md` never
mentioned committing, so the drill's agent reasoned from `ADR-0004` point 6 that it was not its to
do, wrote its logbook entry, left it uncommitted, and `close_workspace` removed the worktree with
the file inside it. The branch carried no commits, so step 6 pushed nothing and `gh pr create` had
nothing to open. The entry was recovered from the CLI's session transcript, which this repository
does not version.

So there are two expressions of one rule, the same pair the guard and the definition already form:

- The **definition** tells the agent to commit its own work, because the commit message is written
  by whoever did the work and in this repository that is part of the work.
- `rescue_work` in `orchestrator.py` runs **before** `close_workspace`, and inside the same
  `finally`, so a launch that raised does not take the work either. It commits only a worktree that
  is dirty, it fails closed when `git status` cannot be read, and the message of a rescue says it
  is a rescue: `<agent>: work of run <run_id> rescued by the orchestrator`. That format is
  `CLAUDE.md`'s own for an autonomous agent run, and until this function existed it had no reader.

The row then says how much survived: `commits`, the twelfth required key, counted as
`origin/main..<branch>`. Zero is a claim — the run produced nothing — and absence is not.

## What it does not cover

Shell redirection is not parsed, so `> path` and `tee path` are checked only against the banned
commands, not against the protected list. The interpreter escapes that would make that trivial —
`python -c` and friends — are banned instead. This is written here, and in the guard's own
docstring, so that nobody mistakes silence for coverage.

The guard activates on an environment variable, so its authority ends where the convention that
only the orchestrator launches agents ends. ADR-0004 records this as a known limitation rather
than hiding it.

The network gate names commands, not sockets. `gh` joined `curl`, `wget`, `ssh`, `scp`, `rsync` and
git's remote verbs on 2026-12-14 (issue `#89`) — before that, `network: false` withheld nothing from
an agent that reached GitHub through `gh api`, a gap recorded on 2026-12-13 rather than exploited.
`gh` is named whole and not by subcommand, because every subcommand that does anything talks to
api.github.com and a list of the ones that transfer data is a list the next subcommand escapes. What
is still not covered: the names are anchored to command position, so `FOO=1 gh api` and
`xargs gh api` are not matched, exactly as they are not for `curl`; and an interpreter that opens a
socket itself is not a named command at all — `python -c` is banned outright, which is the escape
that was worth closing, and a script in a file is not. The gate is a declaration with teeth, not a
sandbox.
