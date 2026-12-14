"""`factory/budgets.yaml` is the declaration the whole factory reads, so it is asserted.

The `agents` map is empty today (ADR-0004, point 12: an agent arrives with its first task). An
assertion parametrised over an empty map is not an assertion, so the agent rules live in a
function that is exercised against a deliberately bad entry instead. When the first agent is
declared, the same function starts checking it for real.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, cast

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / ".claude" / "hooks"))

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


def test_every_declared_agent_is_well_formed() -> None:
    """Since 2026-12-13 this loop is no longer passing over an empty map: it checks the
    `qa-validation-engineer` entry that issue #81 declared."""
    agents = budgets()["agents"] or {}
    assert agents, "this test proves nothing against an empty agents map"
    problems = [p for name, entry in agents.items() for p in agent_problems(name, entry)]
    assert not problems, f"factory/budgets.yaml: {problems}"
