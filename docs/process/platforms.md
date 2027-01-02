# Platforms

NeuroProfile must work on **Windows and macOS**. Since 2026-12-08 the CI matrix covers both, plus
Linux as the baseline (ADR-0002, point 4 as amended). The development machine is a Mac, so Windows
is the platform that no human exercises day to day, and the CI job on `windows-latest` exists
precisely for that reason ([ADR-0002](../architecture/adr/0002-cross-platform-toolchain.md)).

## Rules

| Concern | Rule |
|---|---|
| Python version | Pinned in `.python-version`, installed by `uv`. Never the system interpreter |
| Dependencies | `pyproject.toml` plus the committed `uv.lock`. Never installed ad hoc |
| Commands | Everything through `uv run`. **No `.sh`, no `.ps1`, no `Makefile`** |
| Automation | A Python module invoked as `uv run python -m neuroprofile.<tool>`, never a shell script |
| Paths | `pathlib` only. Never a separator written by hand, never a drive letter, never `~` expanded manually |
| Filesystem access | Only `src/neuroprofile/data/`. Everything else receives paths |
| OS detection | **No application module asks which operating system it is on.** If one needs to, that is a decision, and it goes in the `data/` layer with a test |
| Line endings | Decided by `.gitattributes` (`* text=auto eol=lf`), not by `core.autocrlf` |
| Temporary files | `tempfile`, never a hard-coded `/tmp` |
| Case sensitivity | Treat the filesystem as case-sensitive. macOS is usually not, so a wrong-case import passes here and fails on Linux CI |
| Encoding | Always pass `encoding="utf-8"` explicitly when opening text. The default differs by platform |
| Long paths | Keep paths under 200 characters. Windows has limits that Unix does not |

## Known differences to watch

- **Line endings.** `core.autocrlf` was unset on the development machine on 2026-12-07. Without
  `.gitattributes`, a Windows checkout would differ byte for byte and every diff would be noise.
- **File locking.** Windows refuses to delete or rename a file that is still open. Code that
  writes a file and immediately replaces it works on macOS and fails there, which is why atomic
  writes belong in one place.
- **Atomic rename.** `os.replace` is atomic on both, `os.rename` is not on Windows when the target
  exists. Use `os.replace` or `Path.replace`.
- **File permissions.** `chmod` is largely a no-op on Windows: an assertion about an exact
  permission bit is an assertion about the operating system. Assert the mode on one platform and
  the absence of an execute bit on all.
- **Multiprocessing.** The default start method differs (`fork` on macOS historically, `spawn` on
  Windows), which matters for parallel preprocessing: anything passed to a worker must be
  picklable.
- **MNE-Python and BLAS threading.** Thread defaults differ across platforms, so a timing
  measurement is only comparable within one platform. State the platform next to any timing.

## Scheduling the factory

[`ADR-0004`](../architecture/adr/0004-the-agent-factory.md) point 11: *the orchestrator is a plain
command, **so that scheduling is the operator's and not the repository's***, and names this file as
where the schedule is written. It was not written until 2027-01-02 (issue `#227`), so the point was
a sentence for three weeks and the factory ran only when a person typed a command.

**Nothing below is in the repository.** A plist and a scheduled task are machine configuration, and
`ADR-0002` forbids a `.sh` or a `.ps1` here, so the schedule lives in the operator's own account on
the machine that launches. What the repository provides is the command it calls.

### The command a schedule calls

```bash
uv run python -m factory.run --agent qa-validation-engineer --derive
```

`--derive` is the half that makes a schedule worth having: it asks the repository what is waiting
instead of being told (`factory/work.py`). Its exit codes are what a scheduler's log should be read
by:

| Code | Meaning |
|---|---|
| `0` | the command did what was asked - **including a night with nothing to derive** |
| `1` | a gate refused, and said which |
| `2` | a run started and failed |

A quiet night is `0` on purpose. A scheduler told `1` on every quiet night teaches its reader to
ignore the log, and then the one night a gate really refuses goes unread.

### macOS: launchd

`~/Library/LaunchAgents/com.neuroprofile.factory.plist`, then
`launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.neuroprofile.factory.plist`. The hour
below is **21:05** and not 21:00: `global.allowed_hours` opens at 21:00 and a timer that fires on
the boundary is a timer that argues with a gate about the same minute.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.neuroprofile.factory</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/local/bin/uv</string>
    <string>run</string>
    <string>python</string>
    <string>-m</string>
    <string>factory.run</string>
    <string>--agent</string>
    <string>qa-validation-engineer</string>
    <string>--derive</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key>
    <string>/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:/path/to/node/bin</string>
  </dict>
  <key>WorkingDirectory</key><string>/path/to/NeuroProfile</string>
  <key>StartCalendarInterval</key>
  <dict><key>Hour</key><integer>21</integer><key>Minute</key><integer>5</integer></dict>
  <key>StandardOutPath</key><string>/tmp/neuroprofile-factory.log</string>
  <key>StandardErrorPath</key><string>/tmp/neuroprofile-factory.log</string>
</dict>
</plist>
```

Four things that are easy to get wrong and cost a night each. The first two are the same fact and
are listed apart because the first was written on 2027-01-02 and **the second was learnt an hour
later, by running it** (issue `#229`).

- **`uv` by absolute path.** `launchctl getenv PATH` prints nothing: a launchd job inherits
  **almost no `PATH`**, so a bare `uv` is not found and the job fails before reaching a gate. The
  path above is what `which uv` printed on the declared machine on 2027-01-02; check it rather
  than copying it.
- **`PATH` for the commands the run itself executes.** Naming `uv` absolutely is not enough,
  because the orchestrator then runs `git`, `gh` and `claude` as children. The first scheduled
  launch died with `FileNotFoundError: 'gh'`. Gate 11 now refuses this by name before a run
  starts, so the failure is a line in the log and not a traceback - but the cure is the `PATH`
  above. Note that `claude` installed through `nvm` sits under a **version-numbered** directory,
  so a Node upgrade moves it; gate 11 is what turns that from a silent quiet night into a refusal
  that says which command is missing.
- **`WorkingDirectory` is the launching checkout, not a worktree.** Gate 10 compares that
  checkout's commit with `origin/main` and refuses when they differ, so a plist pointing at a
  feature branch refuses every night.
- **No `RunAtLoad`.** With it, the job also runs whenever the machine wakes or the user logs in,
  which is a run outside the window arguing with the hours gate.

### Windows: Task Scheduler

```powershell
$action = New-ScheduledTaskAction -Execute "uv" `
  -Argument "run python -m factory.run --agent qa-validation-engineer --derive" `
  -WorkingDirectory "C:\path\to\NeuroProfile"
$trigger = New-ScheduledTaskTrigger -Daily -At 9:05PM
Register-ScheduledTask -TaskName "NeuroProfile factory" -Action $action -Trigger $trigger
```

This is typed into a PowerShell prompt and **not committed as a `.ps1`**, which is the same rule as
the macOS side: the repository holds no script for either platform.

Task Scheduler gives a task the machine's system `PATH` rather than an empty one, so it does not
need the macOS side's `EnvironmentVariables` block - but a tool installed only for the user, which
is where `claude` usually lands, is still not on it. **Gate 11 refuses that by name on either
platform**, which is the cross-platform half of the lesson: the check is in the repository and only
the cure is in the machine.

### What a schedule does not change

`auto_merge` stays `false` and `ADR-0004` point 6 stays in force: **reviewing is reporting**, and
whether a pull request enters is a person's decision. A scheduled night can produce a comment and a
ledger row, and nothing else. `factory/STOP` still stops everything, and deleting it starts nothing
until the next window.

## Setting up a second machine

```bash
# macOS
brew install uv
# Windows (PowerShell)
winget install --id=astral-sh.uv -e
```

```bash
uv sync --all-groups
uv run pytest
```

If those two commands do not produce an identical test result on both machines, that is a defect
in this document or in the toolchain, and it is reported as one.
