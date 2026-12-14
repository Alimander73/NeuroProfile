---
date: 2026-12-13
type: milestone
refs: [ADR-0004, ADR-0005, issue-78]
---

# Every ceiling in `budgets.yaml` has a reader, and twenty-six of them were seen to refuse

Third of the five pieces of factory work cut today. `factory/gates.py` implements `ADR-0004`
points 2, 3 and 9 and point 4 of its 2026-12-13 amendment — *the orchestrator checks the gates of
`budgets.yaml`* — and `ADR-0005` point 2, which decides **where** the one-launching-machine check
goes: *"a gate beside the others of the budget check"*, denying with its reason *"like every other
gate: a denial without a reason is just a retry."*

## What was prose until now

`factory/budgets.yaml` was written on 2026-12-08 against the reference and has been read by
**nothing** since. `max_usd_per_period: 20`, `max_runs_per_day: 4`, `allowed_hours: "01:00-07:00"`,
`timezone: Europe/Madrid`, `max_concurrent_runs: 1`, `stop_file: factory/STOP` — six declarations
with no reader, which `ADR-0004`'s 2026-12-11 amendment named as one of the three reasons a first
agent would have been inert.

Nine gates now read them: the stop switch; an undeclared agent; the host; the hours; runs per day,
globally and for the agent; the spend over the period, globally and for the agent; and concurrency.

## It is pure, and that is the reason the refusals are provable

`check()` takes the configuration, the instant, the host, the ledger rows, whether the stop file
exists and how many runs are in flight. It reads no clock, opens no file and spawns nothing. The
caller observes the world; this module only judges it.

That is not tidiness. A gate inside a function that also launches a subprocess can only be tested
by not launching it, which tests the skip and not the gate. Pure, each of the nine gets a state that
violates **only** it.

## Twenty-six refusals, seen

`workflow.md`'s factory track does not waive the test that must be seen to fail, so the proof was
produced rather than asserted: `check()` was replaced, for one run of the suite, with the shape of a
gate function that nobody ever saw refuse —

```python
def check(...) -> Verdict:
    """Deliberately broken for one run of the suite: it refuses nothing."""
    return Verdict(())
```

```
26 failed, 10 passed in 0.36s
```

**The ten that passed are the ten that assert something is allowed.** A permissive gate satisfies
every negative control and fails every positive one, which is exactly why both directions are in the
file: `test_a_clean_state_is_allowed` is first in it, because without that one a function refusing
everything would pass the other twenty-six and be worthless.

Restored, the suite is `681 passed, 3 skipped` against this branch's parent, with `ruff check .`,
`ruff format --check .` and `mypy` clean.

## Four decisions inside the module, each of which could have gone the other way

**Every gate that refuses is reported, not the first one found.** The reference denies on the first.
An operator reading `--status` wants the list; a refusal that hides the other four turns one reading
into five.

**An undeclared agent returns immediately**, before any ceiling is named, because there is no
ceiling to name. A test asserts the refusal mentions the declaration and not a USD figure.

**The day and the month are the day and the month in `global.timezone`, not in UTC.** This is not
decoration: a row at 23:30 UTC on the 13th is 00:30 in Madrid on the 14th, so counting in UTC would
place it yesterday and **let a fifth run through a ceiling of four.** The test uses exactly that
instant. For the same reason `01:30` Madrid is inside the window while the same instant in UTC is
outside it, and the gate must allow it.

**Anything unreadable refuses the run.** A ceiling that is not a number, a window that is not
`HH:MM-HH:MM`, a timezone that does not resolve, a row whose `started` carries no timezone, a row
whose `usd` is a string. `ADR-0005` names the failure mode being avoided — a budget that **stops
counting silently** — so an uncounted row has to mean stop, not carry on with a smaller total. The
refusal names the row by its `run_id`.

The boundary is half-open, `[start, end)`: `budgets.yaml` says a run in flight at 07:00 finishes and
no new one starts, so 07:00 itself refuses. A window whose end precedes its start crosses midnight,
which the bootstrap value does not need and the next one might.

## A dependency this found, resting on nobody's declaration

`zoneinfo` resolves `Europe/Madrid` through the operating system's time-zone database. **Windows
ships none**, so there it resolves only through the `tzdata` package. Measured here:

```
$ uv run python -c "import zoneinfo; print(zoneinfo.TZPATH)"
('/usr/share/zoneinfo', '/usr/lib/zoneinfo', '/usr/share/lib/zoneinfo', '/etc/zoneinfo')
$ uv tree | grep -B1 tzdata
        └── python-dateutil v4.0.0
            └── tzdata v2026.6
```

Four system paths on macOS, which is why this gap is invisible on the development machine; and
`tzdata` present only as a **transitive dependency of `python-dateutil`**, itself pulled in by
`mne` through `matplotlib`. So the factory's behaviour on half the platforms this project claims
rested on a package nobody had declared and any resolver could have dropped. It is declared now,
with that reason, by the piece that first needed it (`ADR-0002` point 6). `windows-latest` in the
matrix is what checks it.

## What this does not do

It launches nothing. `#79` is the orchestrator that calls this function, observes the stop file and
the runs in flight, and spends the money. Until then `ops/runs/` is still empty and the guard has
still never refused anything outside a test.
