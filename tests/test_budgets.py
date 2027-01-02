"""`factory/budgets.yaml` is the declaration the whole factory reads, so it is asserted.

The `agents` map is empty today (ADR-0004, point 12: an agent arrives with its first task). An
assertion parametrised over an empty map is not an assertion, so the agent rules live in a
function that is exercised against a deliberately bad entry instead. When the first agent is
declared, the same function starts checking it for real.
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from typing import Any, cast
from zoneinfo import ZoneInfo

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / ".claude" / "hooks"))

from factory import gates  # noqa: E402 - the factory is not an installed package
from guard_paths import PROTECTED  # noqa: E402 - the hook is a script, not an installed package

BUDGETS = REPO / "factory" / "budgets.yaml"

GLOBAL_KEYS = (
    "launch_host",
    "max_concurrent_runs",
    "max_runs_per_day",
    "on_rate_limit",
    "allowed_hours",
    "timezone",
    "period",
    "max_usd_per_period",
    "stop_file",
    "auto_pr",
    "auto_merge",
)
AGENT_KEYS = (
    # `model` is ADR-0004 point 2's own list and was missing from this tuple until 2026-12-13.
    # `permission_mode` is required by factory/orchestrator.py, which refuses an agent that
    # declares none: the CLI has a default and it is not this file's to assume.
    "model",
    "permission_mode",
    "max_runs_per_day",
    "max_usd_per_period",
    "max_usd_per_run",
    "max_turns_per_run",
    "write_paths",
    "allowed_tools",
    "network",
)
# Whatever a budget says, the guard refuses these. Granting one here would be a declaration that
# contradicts the enforcement, which is worse than either on its own.
UNGRANTABLE = (
    ".github/",
    "factory/",
    ".claude/",
    ".git/",
    ".secrets/",
    "ops/runs/",
    "docs/architecture/adr/",
    "docs/science/",
    "tests/",
)


def budgets() -> dict[str, Any]:
    return cast("dict[str, Any]", yaml.safe_load(BUDGETS.read_text(encoding="utf-8")))


def agent_problems(name: str, entry: object) -> list[str]:
    """Everything wrong with one agent declaration. Empty means it is well formed."""
    if not isinstance(entry, dict):
        return [f"{name} is {type(entry).__name__}, not a mapping"]
    problems = [f"{name} is missing {key}" for key in AGENT_KEYS if key not in entry]
    paths = entry.get("write_paths")
    if not isinstance(paths, list) or not paths:
        problems.append(f"{name} declares no write_paths")
        return problems
    if not any(str(p).startswith("docs/logbook/") for p in paths):
        # docs/process/agents.md: the rule that a task records what it did in the same commit
        # applies to agents too, so every agent needs the logbook in its write paths.
        problems.append(f"{name} cannot write docs/logbook/, so it cannot record what it did")
    for path in paths:
        for forbidden in UNGRANTABLE:
            if str(path).startswith(forbidden):
                problems.append(f"{name} is granted {path}, which the guard refuses anyway")
    return problems


# --- the file itself -----------------------------------------------------------------------


def test_budgets_parses() -> None:
    assert isinstance(budgets(), dict)


def test_the_global_block_declares_every_key_the_orchestrator_reads() -> None:
    missing = [key for key in GLOBAL_KEYS if key not in budgets()["global"]]
    assert not missing, f"factory/budgets.yaml global block is missing {missing}"


def test_the_stop_file_is_where_the_adr_says_and_is_never_committed() -> None:
    """A committed STOP file would stop the factory for everyone, permanently."""
    assert budgets()["global"]["stop_file"] == "factory/STOP"
    gitignore = (REPO / ".gitignore").read_text(encoding="utf-8")
    assert "factory/STOP" in gitignore, "factory/STOP must be gitignored"


def test_the_launching_machine_is_declared_and_is_a_name() -> None:
    """ADR-0005, point 1: one machine launches the factory, and it is declared here.

    A non-empty string, because `platform.node()` returns `""` where a host name cannot be
    determined, and a declaration that equals that would let an unnameable machine launch the
    factory. The gate is only as strong as what it compares against.
    """
    declared = budgets()["global"]["launch_host"]
    assert isinstance(declared, str) and declared.strip(), (
        f"global.launch_host is {declared!r}; ADR-0005 point 1 needs the machine's name"
    )


def test_the_switches_are_booleans_not_strings() -> None:
    settings = budgets()["global"]
    for key in ("auto_pr", "auto_merge"):
        assert isinstance(settings[key], bool), f"{key} is {settings[key]!r}, not a boolean"


def test_billing_mode_is_one_of_the_two_phases() -> None:
    assert budgets()["billing"]["mode"] in {"subscription", "api"}


# --- the agent rules, exercised whether or not an agent exists -----------------------------


def test_the_agent_check_catches_a_bad_declaration() -> None:
    """Positive control. Without it, the loop below passes over an empty map and proves nothing."""
    problems = agent_problems(
        "careless",
        {
            "max_runs_per_day": 1,
            "max_usd_per_period": 1,
            "max_usd_per_run": 1,
            "max_turns_per_run": 1,
            "write_paths": ["docs/science/", "tests/"],
            "allowed_tools": ["Read"],
            "network": False,
        },
    )
    assert any("docs/science/" in p for p in problems)
    assert any("tests/" in p for p in problems)
    assert any("docs/logbook/" in p for p in problems)


def test_the_agent_check_accepts_a_sound_declaration() -> None:
    """Negative control: a checker that rejects everything would pass the test above."""
    assert not agent_problems(
        "researcher",
        {
            "model": "claude-sonnet-5-5",
            "permission_mode": "acceptEdits",
            "max_runs_per_day": 2,
            "max_usd_per_period": 5,
            "max_usd_per_run": 1.5,
            "max_turns_per_run": 30,
            "write_paths": ["data/manifests/", "docs/logbook/"],
            "allowed_tools": ["Read", "WebSearch"],
            "network": True,
        },
    )


def test_the_ungrantable_list_is_the_guard_s_own_list() -> None:
    """The two lists were copied by hand and nothing held them together.

    `UNGRANTABLE` above exists to catch a budget that declares what the guard refuses anyway. If it
    drifts from `PROTECTED` it stops catching exactly the grant nobody thought of - which is the
    only kind that gets written. So the declaration is checked against the enforcement rather than
    against a second copy of it.
    """
    assert set(UNGRANTABLE) == {prefix for prefix, _ in PROTECTED}


def _window_admits(moment: datetime) -> bool:
    """Whether the **declared** window admits `moment`, asked of the gate rather than of a copy.

    Every other argument is made harmless on purpose - the declared host, no rows, no stop file,
    nothing in flight - so that the only gate left to refuse is the one about hours.
    """
    config = budgets()
    verdict = gates.check(
        budgets=config,
        agent="qa-validation-engineer",
        now=moment,
        host=str(config["global"]["launch_host"]),
        rows=[],
        missing_tools=(),
        stopped=False,
        runs_in_flight=0,
        launching_commit="da3b29755499e3bb6fbf760c24b18b0aa66af436",
        run_commit="da3b29755499e3bb6fbf760c24b18b0aa66af436",
    )
    return not [reason for reason in verdict.reasons if "allowed_hours" in reason]


def test_the_declared_window_admits_the_evening_and_still_refuses_the_working_day() -> None:
    """The property the owner decided on 2026-12-14, not the string he decided it as.

    The window was `01:00-07:00` because that is outside the hours he works interactively, which is
    the right reason **for an unattended run**. At rung 0 nobody runs unattended: a person reads
    every run, and that person is awake in the evening and not at 01:00. The factory's first run was
    refused at 22:07 by this very gate, and waiting for 01:00 would have bought it no supervision at
    all - only a later start with nobody watching.

    Pinning the literal `"21:00-07:00"` would assert nothing: it would restate the file. This
    asserts what the change was **for**, so it still holds if the hours are tuned again, and it
    refuses the
    one thing the change must not become - a factory open all day. It also puts the gate's
    midnight crossing against the real declaration, where until now it had only been seen to work
    against fixtures.
    """
    assert _window_admits(datetime(2026, 12, 14, 21, 7, tzinfo=ZoneInfo("Europe/Madrid"))), (
        "the evening is when a person is there to read the run"
    )
    assert _window_admits(datetime(2026, 12, 15, 3, 0, tzinfo=ZoneInfo("Europe/Madrid"))), (
        "the small hours stay in, so the window still crosses midnight"
    )
    assert not _window_admits(datetime(2026, 12, 15, 12, 0, tzinfo=ZoneInfo("Europe/Madrid"))), (
        "a factory open during the working day is the thing this must not become"
    )


# One turn of `claude-sonnet-5-5` through Claude Code 2.1.346, answering the single word `OK`,
# measured on 2026-12-14 on the declared machine, taken from the CLI's own JSON:
#
#   claude -p "Reply with exactly: OK" --max-budget-usd 0.05 --output-format json
#      is_error= True | total_cost_usd= 0.35685 | num_turns= 1
#
# Five probes that day ranged from 0.0726695 to 0.35685 depending on how much context was loaded.
# The dearest is the one used here: a ceiling argued from the cheapest observation is not a ceiling.
MEASURED_TURN_USD = 0.35685


def test_a_run_s_ceiling_affords_more_than_one_turn() -> None:
    """A ceiling below the floor of the task is not a budget, it is a guaranteed failure.

    `max_usd_per_run` is the **only** brake that acts before a run, and the first real run showed it
    cannot even act then: `--max-budget-usd` is read *after* a turn, so a cap of `0.05` still
    produced a turn costing `0.35685` and only then refused to go on. Whatever the cap says, the
    first turn happens.

    One turn cannot be a review. The `QA & Validation Engineer` must at minimum read something and
    then report what it read, so a ceiling that affords one turn and not two guarantees the run ends
    as `failed` partway through - and the ledger would record a budget failure where the real event
    was a ceiling set below the floor of the task.

    "More than one turn" is not a number picked for this test: it is the least the agent's own job
    description requires. The figure it is measured against is, and it carries the command that
    produced it above.
    """
    for name, entry in (budgets()["agents"] or {}).items():
        ceiling = float(entry["max_usd_per_run"])
        assert ceiling > 2 * MEASURED_TURN_USD, (
            f"{name}: max_usd_per_run {ceiling} does not afford two turns at "
            f"{MEASURED_TURN_USD} each, and one turn cannot be a review"
        )


def test_a_period_affords_more_than_one_run() -> None:
    """The companion that stops the first ceiling being raised on its own.

    This one already held before 2026-12-14 and must keep holding after: a monthly ceiling that one
    run at the per-run ceiling can exhaust is a ceiling spent the first time it is used. It is the
    assertion that would catch `max_usd_per_run` being raised while `max_usd_per_period` stayed
    where it was - which is exactly the half-change this repository would otherwise have made.
    """
    for name, entry in (budgets()["agents"] or {}).items():
        per_run = float(entry["max_usd_per_run"])
        per_period = float(entry["max_usd_per_period"])
        assert per_period >= 2 * per_run, (
            f"{name}: max_usd_per_period {per_period} is exhausted by one run of {per_run}"
        )


def test_every_declared_agent_is_well_formed() -> None:
    """Since 2026-12-13 this loop is no longer passing over an empty map: it checks the
    `qa-validation-engineer` entry that issue #81 declared."""
    agents = budgets()["agents"] or {}
    assert agents, "this test proves nothing against an empty agents map"
    problems = [p for name, entry in agents.items() for p in agent_problems(name, entry)]
    assert not problems, f"factory/budgets.yaml: {problems}"
