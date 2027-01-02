"""Every gate is exercised in both directions, because a gate nobody saw refuse is decoration.

`ADR-0004`'s *Consequences* puts it in those words, and `docs/process/workflow.md`'s factory track
repeats it rather than waiving it. So each gate below gets a state that violates **only** it, and
the file ends with a negative control: a clean state is allowed. Without that control a function
that refused everything would pass every test above it.

`ADR-0005` point 2 asks for one thing more than a refusal: *a denial without a reason is just a
retry.* So every test here asserts the reason as well as the verdict.
"""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from factory import gates  # noqa: E402 - the factory is not an installed package

# 03:00 Europe/Madrid on a winter day: inside the bootstrap window of 01:00-07:00.
NOW = datetime(2026, 12, 14, 2, 0, tzinfo=UTC)
HOST = "the-declared-machine.local"

# The two commits of the dry run of 2026-12-22 at 19:22, kept rather than invented: `MERGED` is the
# merge of `#102`, which `origin/main` already pointed at, and `BEHIND` is the commit the launching
# checkout's working tree was still on. Issue `#103`.
MERGED = "da3b29755499e3bb6fbf760c24b18b0aa66af436"
BEHIND = "787ea5fb416bb47881821e106db43a57b728d0d5"

CONFIG: dict[str, Any] = {
    "global": {
        "launch_host": HOST,
        "max_concurrent_runs": 1,
        "max_runs_per_day": 4,
        "allowed_hours": "01:00-07:00",
        "timezone": "Europe/Madrid",
        "period": "monthly",
        "max_usd_per_period": 20,
        "stop_file": "factory/STOP",
        "auto_pr": True,
        "auto_merge": False,
    },
    "agents": {
        "qa": {
            "max_runs_per_day": 2,
            "max_usd_per_period": 5,
            "max_usd_per_run": 0.5,
            "max_turns_per_run": 20,
            "write_paths": ["docs/logbook/"],
            "allowed_tools": ["Read"],
            "network": False,
        }
    },
}


def row(**overrides: Any) -> dict[str, Any]:
    """A ledger row of the same shape `factory/ledger.py` writes."""
    return {
        "run_id": "r-0001",
        "agent": "qa",
        "task": "#81",
        "branch": "agent/qa/r-0001",
        "started": "2026-12-14T02:00:00Z",
        "finished": "2026-12-14T02:04:00Z",
        "outcome": "finished",
        "turns": 7,
        "usd": 0.11,
        "host": HOST,
        **overrides,
    }


def verdict(**overrides: Any) -> gates.Verdict:
    """The check with everything clean except what a test changes."""
    call: dict[str, Any] = {
        "budgets": CONFIG,
        "agent": "qa",
        "now": NOW,
        "host": HOST,
        "rows": [],
        "stopped": False,
        "runs_in_flight": 0,
        "launching_commit": MERGED,
        "run_commit": MERGED,
        "missing_tools": (),
    }
    call.update(overrides)
    return gates.check(**call)


# --- the negative control, first, because every test below it depends on it being true ------


def test_a_clean_state_is_allowed() -> None:
    """A function that refused everything would pass all nine gate tests and be worthless."""
    answer = verdict()
    assert answer.allowed, answer.reasons
    assert answer.reasons == ()


# --- gate 1: the stop switch ---------------------------------------------------------------


def test_the_stop_file_stops_the_factory() -> None:
    answer = verdict(stopped=True)
    assert not answer.allowed
    assert any("factory/STOP" in reason for reason in answer.reasons)


# --- gate 2: an undeclared agent has no limits ---------------------------------------------


def test_an_undeclared_agent_gets_no_run() -> None:
    """Not a formality: with no entry there is no ceiling to check, so allowing it would run an
    agent under no limit at all."""
    answer = verdict(agent="nobody")
    assert not answer.allowed
    assert any("not declared" in reason for reason in answer.reasons)


def test_an_undeclared_agent_is_refused_before_its_ceilings_are_read() -> None:
    """Its reasons name the declaration and not a ceiling, because there is no ceiling to name."""
    answer = verdict(agent="nobody")
    assert not any("USD" in reason for reason in answer.reasons)


# --- gate 3: one machine launches the factory (ADR-0005) -----------------------------------


def test_another_machine_cannot_launch_the_factory() -> None:
    answer = verdict(host="someone-elses-laptop.local")
    assert not answer.allowed
    assert any("someone-elses-laptop.local" in reason for reason in answer.reasons)
    assert any(HOST in reason for reason in answer.reasons), "the refusal must say which machine"


def test_the_comparison_ignores_case_because_host_names_do() -> None:
    assert verdict(host=HOST.upper()).allowed


def test_a_near_match_is_not_a_match() -> None:
    """`platform.node()` returns the full name; a bare short name is a different string and the
    refusal says so rather than guessing that they meant the same machine."""
    answer = verdict(host="the-declared-machine")
    assert not answer.allowed
    assert any("the-declared-machine" in reason for reason in answer.reasons)


def test_an_undeclared_launch_host_refuses_rather_than_waving_through() -> None:
    """Fails closed: with nothing to compare against, every machine would pass."""
    config = {**CONFIG, "global": {**CONFIG["global"], "launch_host": ""}}
    answer = verdict(budgets=config)
    assert not answer.allowed
    assert any("launch_host" in reason for reason in answer.reasons)


# --- gate 4: the hours ---------------------------------------------------------------------


def test_a_run_outside_the_window_is_refused() -> None:
    answer = verdict(now=datetime(2026, 12, 14, 12, 0, tzinfo=UTC))
    assert not answer.allowed
    assert any("01:00-07:00" in reason for reason in answer.reasons)


def test_the_window_is_read_in_the_declared_timezone_not_in_utc() -> None:
    """02:00 UTC is 03:00 in Madrid in winter, so a UTC reading of the same instant would also be
    inside the window and prove nothing. 00:30 UTC is 01:30 in Madrid: inside the window, outside
    it in UTC. The gate must allow it."""
    assert verdict(now=datetime(2026, 12, 14, 0, 30, tzinfo=UTC)).allowed


def test_the_end_of_the_window_is_the_end() -> None:
    """07:00 Madrid is 06:00 UTC in winter. ADR-0004's budget file says a run in flight at 07:00
    finishes and no new one starts, so the boundary excludes."""
    assert not verdict(now=datetime(2026, 12, 14, 6, 0, tzinfo=UTC)).allowed


def test_a_window_that_crosses_midnight_is_understood() -> None:
    config = {**CONFIG, "global": {**CONFIG["global"], "allowed_hours": "22:00-06:00"}}
    assert verdict(budgets=config, now=datetime(2026, 12, 14, 22, 30, tzinfo=UTC)).allowed
    assert not verdict(budgets=config, now=datetime(2026, 12, 14, 12, 0, tzinfo=UTC)).allowed


def test_an_unreadable_window_refuses_rather_than_running_all_night() -> None:
    config = {**CONFIG, "global": {**CONFIG["global"], "allowed_hours": "whenever"}}
    answer = verdict(budgets=config)
    assert not answer.allowed
    assert any("allowed_hours" in reason for reason in answer.reasons)


def test_an_unknown_timezone_refuses() -> None:
    config = {**CONFIG, "global": {**CONFIG["global"], "timezone": "Mars/Olympus_Mons"}}
    answer = verdict(budgets=config)
    assert not answer.allowed
    assert any("timezone" in reason for reason in answer.reasons)


# --- gates 5 and 6: runs per day -----------------------------------------------------------


def test_the_global_daily_ceiling_counts_every_agent() -> None:
    rows = [row(run_id=f"r-{n}", agent="someone-else") for n in range(4)]
    answer = verdict(rows=rows)
    assert not answer.allowed
    assert any("max_runs_per_day" in reason for reason in answer.reasons)


def test_the_agent_s_own_daily_ceiling_counts_only_its_own_runs() -> None:
    answer = verdict(rows=[row(run_id="r-1"), row(run_id="r-2")])
    assert not answer.allowed
    assert any("qa" in reason and "2" in reason for reason in answer.reasons)


def test_yesterday_s_runs_do_not_count_against_today() -> None:
    """A ledger that never forgets would stop the factory permanently after four runs."""
    rows = [
        row(run_id=f"r-{n}", started="2026-12-13T02:00:00Z", finished="2026-12-13T02:04:00Z")
        for n in range(4)
    ]
    assert verdict(rows=rows).allowed


def test_the_day_is_the_day_in_the_declared_timezone() -> None:
    """23:30 UTC on the 13th is 00:30 Madrid on the 14th, so it belongs to today's count. Counting
    in UTC would place it yesterday and let a fifth run through."""
    rows = [
        row(run_id=f"r-{n}", started="2026-12-13T23:30:00Z", finished="2026-12-13T23:34:00Z")
        for n in range(4)
    ]
    assert not verdict(rows=rows).allowed


# --- gates 7 and 8: the money --------------------------------------------------------------


def test_the_global_period_ceiling_counts_every_agent() -> None:
    rows = [row(run_id=f"r-{n}", agent="someone-else", usd=7.0) for n in range(3)]
    answer = verdict(rows=rows)
    assert not answer.allowed
    assert any("20" in reason and "USD" in reason for reason in answer.reasons)


def test_the_agent_s_own_period_ceiling_counts_only_its_own_runs() -> None:
    answer = verdict(rows=[row(run_id="r-1", usd=5.0)])
    assert not answer.allowed
    assert any("qa" in reason and "USD" in reason for reason in answer.reasons)


def test_a_ceiling_exactly_reached_is_reached() -> None:
    """A ceiling that allows the run which lands exactly on it is not a ceiling."""
    rows = [row(run_id=f"r-{n}", agent="someone-else", usd=10.0) for n in range(2)]
    assert not verdict(rows=rows).allowed


def test_last_month_s_spend_does_not_count_against_this_month() -> None:
    rows = [
        row(run_id=f"r-{n}", agent="x", usd=7.0, started="2026-11-20T02:00:00Z") for n in range(3)
    ]
    assert verdict(rows=rows).allowed


def test_a_period_this_gate_does_not_understand_refuses() -> None:
    config = {**CONFIG, "global": {**CONFIG["global"], "period": "quarterly"}}
    answer = verdict(budgets=config)
    assert not answer.allowed
    assert any("period" in reason for reason in answer.reasons)


# --- gate 9: concurrency -------------------------------------------------------------------


def test_a_second_concurrent_run_is_refused() -> None:
    answer = verdict(runs_in_flight=1)
    assert not answer.allowed
    assert any("max_concurrent_runs" in reason for reason in answer.reasons)


# --- gate 10: the checkout that launches is the commit the run is cut from -----------------
#
# Issue `#103`. The orchestrator cuts the run's worktree from `origin/main` and not from `HEAD`
# (`ADR-0004`, amended 2026-12-13, point 5), so when the launching checkout sits on another commit
# the code deciding the run is not the code the agent gets. On 2026-12-22 that was a guard told
# nowhere to record its refusals and a ledger that did not know `denials` existed - and the run
# would have come out `finished` regardless.


def test_a_launching_checkout_behind_the_commit_the_run_uses_is_refused() -> None:
    """The dry run of 2026-12-22 at 19:22, as a test."""
    answer = verdict(launching_commit=BEHIND, run_commit=MERGED)
    assert not answer.allowed
    assert len(answer.reasons) == 1


def test_the_refusal_names_both_commits_because_one_of_them_is_the_fix() -> None:
    """`ADR-0005` point 2: a denial without a reason is just a retry. The operator needs to know
    which commit to move to, not only that two of them differ."""
    reason = verdict(launching_commit=BEHIND, run_commit=MERGED).reasons[0]
    assert BEHIND[:12] in reason
    assert MERGED[:12] in reason
    assert "origin/main" in reason


def test_the_same_commit_on_both_sides_is_allowed() -> None:
    """The negative control for this gate: a gate that refused whenever it was asked would pass
    every test above it."""
    assert verdict(launching_commit=MERGED, run_commit=MERGED).allowed


def test_a_launching_commit_that_cannot_be_read_refuses() -> None:
    """Fails closed, like the rest of the module: a commit nobody could read is not a commit that
    matches."""
    answer = verdict(launching_commit=None)
    assert not answer.allowed
    assert any("launching" in reason for reason in answer.reasons)


def test_a_run_commit_that_cannot_be_read_refuses() -> None:
    """Which is also how a failed `git fetch` arrives here: the orchestrator passes None rather
    than the local ref, because the local ref is exactly what cannot be trusted."""
    answer = verdict(run_commit=None)
    assert not answer.allowed
    assert any("origin/main" in reason for reason in answer.reasons)


def test_neither_commit_readable_says_both_rather_than_the_first() -> None:
    answer = verdict(launching_commit=None, run_commit=None)
    assert len(answer.reasons) == 2


# --- failing closed on the ledger itself ---------------------------------------------------


def test_a_row_that_cannot_be_placed_in_time_refuses_the_run() -> None:
    """The silent undercount ADR-0005 describes: a row the budget cannot read is a row the budget
    does not count, and the budget is the only safety mechanism this factory has. So it stops."""
    answer = verdict(rows=[row(started="last Tuesday")])
    assert not answer.allowed
    assert any("r-0001" in reason for reason in answer.reasons)


def test_a_row_with_no_timezone_refuses_rather_than_assuming_utc() -> None:
    answer = verdict(rows=[row(started="2026-12-14T02:00:00")])
    assert not answer.allowed
    assert any("r-0001" in reason for reason in answer.reasons)


def test_a_row_whose_cost_is_not_a_number_refuses() -> None:
    answer = verdict(rows=[row(usd="about a dollar")])
    assert not answer.allowed
    assert any("r-0001" in reason for reason in answer.reasons)


def test_a_missing_global_block_refuses() -> None:
    answer = verdict(budgets={"agents": CONFIG["agents"]})
    assert not answer.allowed
    assert any("global" in reason for reason in answer.reasons)


def test_a_ceiling_that_is_not_a_number_refuses() -> None:
    config = {**CONFIG, "global": {**CONFIG["global"], "max_runs_per_day": "four"}}
    answer = verdict(budgets=config)
    assert not answer.allowed
    assert any("max_runs_per_day" in reason for reason in answer.reasons)


# --- more than one gate at a time ----------------------------------------------------------


def test_every_gate_that_refuses_says_so() -> None:
    """The operator reading `--status` wants all of them, not the first one found. A refusal that
    hides the other four turns one reading into five."""
    answer = verdict(stopped=True, host="elsewhere.local", runs_in_flight=1)
    assert len(answer.reasons) >= 3


def test_the_verdict_reads_as_one_message() -> None:
    answer = verdict(stopped=True)
    assert "factory/STOP" in str(answer)


# --- Gate 11: the commands a run executes are on PATH (issue #229) ---------------------------


def test_a_tool_that_is_not_on_path_is_refused_by_name() -> None:
    """The first scheduled launch died with `FileNotFoundError: 'gh'` before any gate had run.

    launchd hands a job an **empty** PATH and the factory had only ever run from a terminal, where
    `gh` is always there. `auto_pr` would have failed the same way - latent since the orchestrator
    was written, and reachable only by a run nobody launched by hand.
    """
    answer = verdict(missing_tools=("gh",))
    assert not answer.allowed
    assert any("gh" in reason and "PATH" in reason for reason in answer.reasons)


def test_that_gate_says_nothing_when_every_tool_is_there() -> None:
    """Without this the test above would pass on a gate that refused unconditionally."""
    assert verdict(missing_tools=()).allowed


def test_the_refusal_points_at_where_the_schedule_is_written() -> None:
    """A reader at 9am has the log and nothing else; the reason has to carry the next step."""
    assert "platforms.md" in verdict(missing_tools=("gh", "claude")).reasons[0]


# --- the declaration this repository actually ships ----------------------------------------


def test_the_real_budget_file_is_readable_by_this_gate() -> None:
    """`factory/budgets.yaml` is the file the orchestrator will pass in. A gate that only works on
    the fixture above would be a gate for a configuration nobody has.

    The only expected refusal is the agent's: the `agents` map is empty until issue #81.
    """
    import yaml

    real = yaml.safe_load((REPO / "factory" / "budgets.yaml").read_text(encoding="utf-8"))
    answer = gates.check(
        budgets=real,
        agent="qa",
        now=NOW,
        host=str(real["global"]["launch_host"]),
        rows=[],
        stopped=False,
        runs_in_flight=0,
        launching_commit=MERGED,
        run_commit=MERGED,
        missing_tools=(),
    )
    assert answer.reasons == (
        "qa is not declared in factory/budgets.yaml, and an undeclared agent has no ceilings",
    ), answer.reasons


@pytest.mark.parametrize("key", ["launch_host", "allowed_hours", "timezone", "period"])
def test_the_real_budget_file_declares_what_the_gates_read(key: str) -> None:
    import yaml

    real = yaml.safe_load((REPO / "factory" / "budgets.yaml").read_text(encoding="utf-8"))
    assert key in real["global"]
