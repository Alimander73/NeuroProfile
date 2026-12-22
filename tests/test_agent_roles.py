"""`docs/process/agents.md` sets its own condition for `active`, and now something checks it.

That file says a row is `active` only when the role has *"a definition file the orchestrator can
launch, declared write paths and a budget"*. Until today the condition could not be met, because
there was no orchestrator; the status stayed `planned` truthfully and nothing asserted the rule.

Now that one row is `active`, the rule is a claim about the repository rather than a promise about
the future, so it is tested. Two expressions of one declaration — the budget's `allowed_tools` and
the definition file's `tools` — are compared against each other too: they drift unless something
holds them together, which is the same reason `UNGRANTABLE` is compared against the guard's
`PROTECTED` in `test_budgets.py`.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, NamedTuple, cast

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
TABLE = REPO / "docs" / "process" / "agents.md"
DEFINITIONS = REPO / ".claude" / "agents"
BUDGETS = REPO / "factory" / "budgets.yaml"


class Role(NamedTuple):
    name: str
    launched_as: str
    status: str


def roles() -> list[Role]:
    """The table of `docs/process/agents.md`, read rather than described."""
    found: list[Role] = []
    for line in TABLE.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 5 or cells[0] in {"Role", ""} or set(cells[0]) <= {"-", ":"}:
            continue
        found.append(Role(name=cells[0], launched_as=cells[3].strip("`"), status=cells[4]))
    return found


def budgets() -> dict[str, Any]:
    return cast("dict[str, Any]", yaml.safe_load(BUDGETS.read_text(encoding="utf-8")))


def frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, f"{path.name} carries no YAML frontmatter"
    return cast("dict[str, Any]", yaml.safe_load(match.group(1)))


# --- the table is readable at all ----------------------------------------------------------


def test_the_table_has_the_seven_roles_the_specification_named() -> None:
    assert len(roles()) == 7, [role.name for role in roles()]


def test_every_status_is_one_of_the_two_this_file_defines() -> None:
    assert {role.status for role in roles()} <= {"planned", "active"}


# --- the rule the file sets for itself -----------------------------------------------------


def test_an_active_role_has_a_definition_file_the_orchestrator_can_launch() -> None:
    """`agents.md`'s own criterion. A status that outran its definition file would be the thing
    that file warns about: a rule that exists only in an instruction file is a request."""
    for role in roles():
        if role.status != "active":
            continue
        assert role.launched_as, f"{role.name} is active and names no key to launch it by"
        assert (DEFINITIONS / f"{role.launched_as}.md").is_file(), (
            f"{role.name} is active but .claude/agents/{role.launched_as}.md does not exist"
        )


def test_an_active_role_has_a_budget() -> None:
    declared = budgets()["agents"] or {}
    for role in roles():
        if role.status != "active":
            continue
        assert role.launched_as in declared, f"{role.name} is active with no entry in budgets.yaml"


def test_a_planned_role_claims_no_key() -> None:
    """The other direction: a planned row that named a key would make the table a plan of
    something that exists."""
    for role in roles():
        if role.status == "planned":
            assert role.launched_as in {"", "-", "—"}, f"{role.name} is planned and names a key"


def test_every_declared_agent_appears_in_the_table_as_active() -> None:
    """A budget entry with no row would be an agent nobody can read about."""
    listed = {role.launched_as for role in roles() if role.status == "active"}
    assert set(budgets()["agents"] or {}) == listed


def test_at_least_one_role_is_active() -> None:
    """Positive control. Every assertion above passes over a table of seven `planned` rows and
    proves nothing, which is exactly the state this file was in until 2026-12-13."""
    assert any(role.status == "active" for role in roles())


# --- the two declarations of one agent agree -----------------------------------------------


def definition_paths() -> list[Path]:
    return sorted(DEFINITIONS.glob("*.md")) if DEFINITIONS.is_dir() else []


@pytest.mark.parametrize("path", definition_paths(), ids=lambda p: p.stem)
def test_the_definition_names_itself_after_its_file(path: Path) -> None:
    """The orchestrator passes the budget's key to `--agent`, so the key, the file name and the
    definition's own `name` have to be one string."""
    assert frontmatter(path)["name"] == path.stem


@pytest.mark.parametrize("path", definition_paths(), ids=lambda p: p.stem)
def test_the_definition_s_tools_are_the_tools_the_budget_grants(path: Path) -> None:
    """Two expressions of one declaration. The budget is what the orchestrator reads and the
    definition is what the CLI reads; a tool in one and not the other is a limit that applies on
    one path only."""
    granted = (budgets()["agents"] or {})[path.stem]["allowed_tools"]
    declared = [tool.strip() for tool in str(frontmatter(path)["tools"]).split(",")]
    assert declared == list(granted), f"{path.name}: tools {declared} against budget {granted}"


@pytest.mark.parametrize("path", definition_paths(), ids=lambda p: p.stem)
def test_the_definition_grants_no_tool_the_budget_denies(path: Path) -> None:
    entry = (budgets()["agents"] or {})[path.stem]
    declared = {tool.strip() for tool in str(frontmatter(path)["tools"]).split(",")}
    assert not declared & set(entry.get("denied_tools") or [])


@pytest.mark.parametrize("path", definition_paths(), ids=lambda p: p.stem)
def test_the_definition_says_it_never_approves(path: Path) -> None:
    """`ADR-0004` point 6 is enforced by the guard and stated in the definition, deliberately
    twice: the guard holds when the instruction is forgotten, and the instruction is what stops the
    agent trying in the first place."""
    body = path.read_text(encoding="utf-8").casefold()
    assert "never approve" in body or "never approves" in body


@pytest.mark.parametrize("path", definition_paths(), ids=lambda p: p.stem)
def test_the_definition_says_it_commits_its_own_work(path: Path) -> None:
    """Issue `#106`. The fire drill of 2026-12-22 produced a logbook entry that no longer existed
    when the run ended: the agent wrote it, did not commit it, and the worktree took it away.

    Nothing forbade the commit - `git push` is the only git verb in the guard's `BANNED` - so what
    was missing was the instruction. It is stated here and enforced in the orchestrator, the same
    pair as the test above: the instruction stops the agent leaving work behind, and the mechanism
    holds when the instruction is forgotten.

    A bare "commit" would pass against the line this definition already carried - *"the repository
    is entirely in English: your comment, any commit, any logbook entry"* - which mentions commits
    without ever asking for one. A test that passes before the change it is written for is
    decoration, so the phrase asserted is the instruction itself.
    """
    body = path.read_text(encoding="utf-8").casefold()
    assert "commit your own work" in body or "commit what you wrote" in body, (
        "the definition never tells this agent to commit what it wrote"
    )
