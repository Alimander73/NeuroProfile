"""The budget check: may this run start, and if not, why not.

`ADR-0004` point 2 makes ``factory/budgets.yaml`` the single declaration of what an agent may do,
and point 3 makes the budget the safety mechanism of the whole factory. Until this module existed
every ceiling in that file had **no reader at all**: `max_usd_per_period`, `max_runs_per_day`,
`allowed_hours` and `stop_file` were prose.

`ADR-0005` point 2 adds the ninth gate and says where it goes — *"a gate beside the others of the
budget check"* — and what it owes: *"a denial without a reason is just a retry."* So a refusal here
is never a bare `False`; it carries the sentence the operator or the agent reads.

**The tenth arrived on 2026-12-22, with issue `#103`**, and it is about the code rather than the
budget: the orchestrator cuts a run's worktree from ``origin/main`` and not from ``HEAD``
(`ADR-0004`, amended 2026-12-13, point 5), while ``factory/run.py`` imports that orchestrator from
the checkout the file sits in. When those two commits differ, the code deciding the run is not the
code the agent gets, and on 2026-12-22 that meant a guard with nowhere to record its refusals and a
ledger that did not know ``denials`` existed — with the run coming out ``finished`` either way. The
owner chose the gate over a warning, and chose it over the whole commit rather than over
``factory/`` alone: a list of the directories that matter is a list that goes stale.

**This module is pure.** It launches no process, writes no file, reads no clock and touches no
filesystem: the caller passes the configuration, the time, the host, the ledger rows it has read,
whether the stop file is there, how many runs are in flight and — since `#103` — the two commits
the tenth gate compares. **It does not read git either**, for the same reason it does not read the
clock. That is deliberate and it is the
reason every gate below can be seen to refuse in a test rather than inferred from a run that did
not happen.

**It fails closed**, like `.claude/hooks/guard_paths.py`. A ceiling that is not a number, a window
that cannot be parsed, a timezone that does not exist, a ledger row whose `started` cannot be placed
in a day — each of these refuses the run and says which one it was. The failure mode `ADR-0005`
describes is a budget that **stops counting silently**: anything unreadable here would be a row the
budget does not count, so unreadable means stop.

The order of the gates is the order of the reasons, and **every** gate that refuses is reported, not
just the first. An operator reading `--status` wants all of them; a refusal that hides the other
four turns one reading into five.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, tzinfo
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

Row = Mapping[str, Any]


@dataclass(frozen=True)
class Verdict:
    """What the gates decided, and in their own words.

    `reasons` is empty exactly when the run may start, so `allowed` is derived rather than stored:
    a verdict cannot be allowed *and* carry a refusal, which is a state a boolean field would make
    representable.
    """

    reasons: tuple[str, ...] = ()

    @property
    def allowed(self) -> bool:
        return not self.reasons

    def __str__(self) -> str:
        if self.allowed:
            return "allowed"
        return "refused: " + "; ".join(self.reasons)


def _zone(settings: Mapping[str, Any], reasons: list[str]) -> tzinfo | None:
    """The declared timezone, or None with a reason. Windows carries no tz database of its own, so
    this resolves through the `tzdata` package the project declares (ADR-0002)."""
    declared = settings.get("timezone")
    try:
        return ZoneInfo(str(declared))
    except (ZoneInfoNotFoundError, ValueError, TypeError) as error:
        reasons.append(f"global.timezone is {declared!r} and cannot be resolved ({error})")
        return None


def _window(settings: Mapping[str, Any], reasons: list[str]) -> tuple[time, time] | None:
    """`HH:MM-HH:MM`, or None with a reason. A window that cannot be read must not become a window
    that is always open."""
    declared = str(settings.get("allowed_hours", ""))
    try:
        start_text, end_text = declared.split("-")
        return time.fromisoformat(start_text.strip()), time.fromisoformat(end_text.strip())
    except ValueError:
        reasons.append(
            f"global.allowed_hours is {declared!r}, which is not HH:MM-HH:MM, "
            "so the gate cannot tell whether now is inside it"
        )
        return None


def _inside(window: tuple[time, time], moment: time) -> bool:
    """Half-open, `[start, end)`. `budgets.yaml` says a run in flight at the end of the window
    finishes and no new one starts, so the end excludes. A window whose end is before its start
    crosses midnight."""
    start, end = window
    if start <= end:
        return start <= moment < end
    return moment >= start or moment < end


def _ceiling(where: str, settings: Mapping[str, Any], key: str, reasons: list[str]) -> float | None:
    """A declared number, or None with a reason. A ceiling that is not a number is not a ceiling."""
    value = settings.get(key)
    if isinstance(value, bool) or not isinstance(value, int | float):
        reasons.append(f"{where}.{key} is {value!r}, not a number, so no ceiling can be applied")
        return None
    return float(value)


def _started(row: Row, zone: tzinfo, reasons: list[str]) -> datetime | None:
    """When a row ran, in the declared timezone, or None with a reason naming the row."""
    raw = row.get("started")
    try:
        moment = datetime.fromisoformat(str(raw))
    except ValueError:
        reasons.append(
            f"ledger row {row.get('run_id', '?')!r} has started={raw!r}, "
            "which is not an ISO-8601 instant, so the budget cannot count it"
        )
        return None
    if moment.tzinfo is None:
        reasons.append(
            f"ledger row {row.get('run_id', '?')!r} has started={raw!r} with no timezone; "
            "the gate refuses rather than assuming UTC, because a wrong day undercounts the budget"
        )
        return None
    return moment.astimezone(zone)


def _cost(row: Row, reasons: list[str]) -> float | None:
    value = row.get("usd")
    if isinstance(value, bool) or not isinstance(value, int | float):
        reasons.append(
            f"ledger row {row.get('run_id', '?')!r} has usd={value!r}, not a number, "
            "so the period's spend cannot be summed"
        )
        return None
    return float(value)


def _same_host(running_on: str, declared: str) -> bool:
    """Host names are case-insensitive and may carry a trailing dot; nothing else is normalised.
    A bare short name is a different string from the full one and is refused rather than guessed
    at, which is the direction `ADR-0005` chose: it stops rather than assumes."""
    return running_on.strip().rstrip(".").casefold() == declared.strip().rstrip(".").casefold()


def check(  # noqa: PLR0912, PLR0915 - one branch per gate; splitting them hides the list
    *,
    budgets: Mapping[str, Any],
    agent: str,
    now: datetime,
    host: str,
    rows: Sequence[Row],
    stopped: bool,
    runs_in_flight: int,
    launching_commit: str | None,
    run_commit: str | None,
    missing_tools: Sequence[str],
) -> Verdict:
    """Eleven gates. Every one that refuses says so, in `budgets.yaml`'s own vocabulary.

    `stopped` is whether `global.stop_file` exists and `runs_in_flight` how many runs the caller
    found already running: both are observations of the world, which is why they are arguments
    rather than something this module goes and looks up. `launching_commit` and `run_commit` are
    two more of them — the `HEAD` of the checkout that is launching, and the commit the run's
    worktree would be cut from — and either may be `None`, which means the caller could not read
    it. Neither has a default: a caller that forgot to look is refused by the type checker rather
    than waved through by a gate that compares nothing. `missing_tools` is the fifth observation
    and follows the same rule, for the same reason.
    """
    reasons: list[str] = []

    settings = budgets.get("global")
    if not isinstance(settings, Mapping):
        return Verdict(
            ("factory/budgets.yaml declares no global block, so not one ceiling can be read",)
        )

    # Gate 1: the stop switch. ADR-0004 point 2.
    if stopped:
        reasons.append(f"{settings.get('stop_file', 'the stop file')} exists, so no new run starts")

    # Gate 2: an undeclared agent has no ceilings, so it gets no run. Returning here rather than
    # carrying on is the point: every gate below reads that entry.
    declared_agents = budgets.get("agents") or {}
    entry = declared_agents.get(agent) if isinstance(declared_agents, Mapping) else None
    if not isinstance(entry, Mapping):
        reasons.append(
            f"{agent} is not declared in factory/budgets.yaml, "
            "and an undeclared agent has no ceilings"
        )
        return Verdict(tuple(reasons))

    # Gate 3: one machine launches the factory. ADR-0005 points 1 and 2.
    declared_host = str(settings.get("launch_host") or "").strip()
    if not declared_host:
        reasons.append(
            "global.launch_host is not declared (ADR-0005, point 1), and a gate with nothing to "
            "compare against would let every machine launch the factory"
        )
    elif not _same_host(host, declared_host):
        reasons.append(
            f"this is {host!r} and the factory launches only from {declared_host!r} "
            "(ADR-0005, point 1)"
        )

    zone = _zone(settings, reasons)
    window = _window(settings, reasons)

    if zone is not None:
        local = now.astimezone(zone)

        # Gate 4: the hours.
        if window is not None and not _inside(window, local.time()):
            reasons.append(
                f"{local:%H:%M} is outside global.allowed_hours "
                f"{settings.get('allowed_hours')!r} in {settings.get('timezone')}"
            )

        # Placing every row in the declared timezone, once, for the four ceilings below. A row
        # that cannot be placed refuses the run: an uncounted row is the silent undercount of
        # ADR-0005, and the budget is the only safety mechanism this factory has.
        placed: list[tuple[Row, datetime]] = []
        for one in rows:
            moment = _started(one, zone, reasons)
            if moment is not None:
                placed.append((one, moment))

        today: date = local.date()
        runs_today = [r for r, moment in placed if moment.date() == today]
        mine_today = [r for r in runs_today if r.get("agent") == agent]

        # Gates 5 and 6: runs per day, globally and for this agent.
        allowed_runs = _ceiling("global", settings, "max_runs_per_day", reasons)
        if allowed_runs is not None and len(runs_today) >= allowed_runs:
            reasons.append(
                f"{len(runs_today)} runs are already recorded for {today}, "
                f"and global.max_runs_per_day is {allowed_runs:g}"
            )
        mine_allowed = _ceiling(agent, entry, "max_runs_per_day", reasons)
        if mine_allowed is not None and len(mine_today) >= mine_allowed:
            reasons.append(
                f"{agent} has {len(mine_today)} runs on {today} and its max_runs_per_day "
                f"is {mine_allowed:g}"
            )

        # Gates 7 and 8: the money, globally and for this agent. Only `monthly` is understood, and
        # anything else refuses rather than silently summing the wrong window.
        period = str(settings.get("period", ""))
        if period != "monthly":
            reasons.append(
                f"global.period is {period!r} and the only period these gates understand is "
                "'monthly', so the spend cannot be summed over it"
            )
        else:
            month = (local.year, local.month)
            in_period = [(r, m) for r, m in placed if (m.year, m.month) == month]
            spent = 0.0
            mine_spent = 0.0
            for one, _ in in_period:
                amount = _cost(one, reasons)
                if amount is None:
                    continue
                spent += amount
                if one.get("agent") == agent:
                    mine_spent += amount
            budget = _ceiling("global", settings, "max_usd_per_period", reasons)
            if budget is not None and spent >= budget:
                reasons.append(
                    f"{spent:.2f} USD of global.max_usd_per_period {budget:g} USD is already "
                    f"spent in {local:%Y-%m}"
                )
            mine_budget = _ceiling(agent, entry, "max_usd_per_period", reasons)
            if mine_budget is not None and mine_spent >= mine_budget:
                reasons.append(
                    f"{agent} has spent {mine_spent:.2f} USD of its max_usd_per_period "
                    f"{mine_budget:g} USD in {local:%Y-%m}"
                )

    # Gate 9: concurrency. ADR-0004 point 2, and the reason the reference takes a lock at all.
    concurrent = _ceiling("global", settings, "max_concurrent_runs", reasons)
    if concurrent is not None and runs_in_flight >= concurrent:
        reasons.append(
            f"{runs_in_flight} run(s) are already in flight and global.max_concurrent_runs "
            f"is {concurrent:g}"
        )

    # Gate 10: the checkout that launches is the commit the run is cut from. Issue #103. Either
    # side unreadable refuses rather than matching: a commit nobody could read is not a commit
    # that agrees, and the direction of this module is to stop rather than to guess.
    if launching_commit is None:
        reasons.append(
            "the commit of the launching checkout could not be read, so the gate cannot tell "
            "whether the code deciding this run is the code the agent would get"
        )
    if run_commit is None:
        reasons.append(
            "origin/main could not be read after refreshing it, so the gate cannot tell which "
            "commit the run's worktree would be cut from"
        )
    if launching_commit is not None and run_commit is not None and launching_commit != run_commit:
        reasons.append(
            f"the checkout launching this run is at {launching_commit[:12]} and the run's worktree "
            f"would be cut from origin/main at {run_commit[:12]}, so the orchestrator deciding it "
            "is not the code the agent would run under (ADR-0004, amended 2026-12-13, point 5)"
        )

    # Gate 11: the commands a run executes are on PATH. Issue #229, found by the first scheduled
    # launch: launchd hands a job an empty PATH, so `gh` was not found and the deriver died with a
    # FileNotFoundError traceback instead of anything a reader could act on. A run that cannot
    # reach its own tools has not got as far as being refused for a good reason, and it must not
    # be mistaken for a quiet night.
    if missing_tools:
        reasons.append(
            f"the run needs {sorted(missing_tools)} and PATH has none of them. A scheduled launch "
            "inherits almost no PATH (launchd hands a job an empty one), so the schedule names the "
            "directory - docs/process/platforms.md"
        )

    return Verdict(tuple(reasons))
