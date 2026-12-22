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
| `orchestrator.py` | the seven steps of one run: the gates, the worktree, the launch, the trace, the close, the pull request, the row |
| `run.py` | the command - `uv run python -m factory.run --agent <name> --task <text>`, plus `--status` and `--dry-run`, which launch nothing |
| `gates.py` | the budget check: nine gates, every one that refuses says why. Pure - no clock, no filesystem, no subprocess |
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
