"""The orchestrator is asserted without launching anything, and that is the whole design.

Every child process goes through one injected `runner`, so these tests see the exact argument list
and the exact environment that would reach the Claude Code CLI, `git` and `gh` — and none of them
runs. What matters most is asserted here rather than hoped for after a real run:

- ``FACTORY_AGENT`` reaches the child, because nothing else in this repository sets it and
  ``.claude/hooks/guard_paths.py`` returns 0 before parsing anything without it. If this is wrong,
  a run executes with **none** of `ADR-0004` points 5, 6 and 10 applying.
- ``FACTORY_REPO`` is the worktree and not the main checkout, because the guard resolves every path
  against it.
- A refused gate writes no row, opens no worktree and launches nothing.
- The person's own shell does not reach the child.

The CLI itself is not installed on this machine, so what cannot be asserted here is that it accepts
these flags. That is said in the module's own docstring rather than left for a reader to discover.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from factory import orchestrator, run  # noqa: E402 - the factory is not an installed package

NOW = datetime(2026, 12, 14, 2, 0, tzinfo=UTC)


def FOUND(name: str) -> str:  # noqa: N802 - a constant-shaped stub, named like one
    """Every command resolvable, injected so these tests say nothing about the machine.

    Gate 11 (issue #229) refuses a run whose commands are not on PATH. Without this the suite
    asserted that **this developer's laptop** has `claude` installed: it passed here and failed on
    all three CI platforms, where it is not. `gates.py`'s rule - observations are arguments - has to
    reach the tests too, or the gate tests the runner instead of the code.
    """
    return f"/usr/local/bin/{name}"


HOST = "the-declared-machine.local"

# The two commits of the dry run of 2026-12-22 at 19:22 (issue `#103`): the merge of `#102`, which
# `origin/main` pointed at, and the commit the launching checkout's working tree was still on.
MERGED = "da3b29755499e3bb6fbf760c24b18b0aa66af436"
BEHIND = "787ea5fb416bb47881821e106db43a57b728d0d5"

BUDGETS: dict[str, Any] = {
    "billing": {"mode": "subscription"},
    "global": {
        "launch_host": HOST,
        "max_concurrent_runs": 1,
        "max_runs_per_day": 4,
        "on_rate_limit": "pause_until_next_window",
        "allowed_hours": "01:00-07:00",
        "timezone": "Europe/Madrid",
        "default_model": "claude-sonnet-5-5",
        "period": "monthly",
        "max_usd_per_period": 20,
        "stop_file": "factory/STOP",
        "auto_pr": True,
        "auto_merge": False,
    },
    "agents": {
        "qa": {
            "model": "claude-haiku-5-5",
            "max_runs_per_day": 2,
            "max_usd_per_period": 5,
            "max_usd_per_run": 0.5,
            "max_turns_per_run": 20,
            "permission_mode": "acceptEdits",
            "write_paths": ["docs/logbook/"],
            "allowed_tools": ["Read", "Grep"],
            "denied_tools": ["WebFetch"],
            "network": False,
        }
    },
}

# What a person's own shell puts in an environment, and what upstream's `.zshrc` aliases broke.
PERSON_ENV = {
    "PATH": "/usr/bin",
    "HOME": "/Users/someone",
    "USER": "someone",
    "SHELL": "/bin/zsh",
    "ZDOTDIR": "/Users/someone/.config/zsh",
    "BASH_ENV": "/Users/someone/.bashrc",
    "ENV": "/Users/someone/.shinit",
    "ANTHROPIC_API_KEY": "not-this-one-either",
}

DONE = json.dumps({"total_cost_usd": 0.07, "num_turns": 5, "is_error": False})


def completed(
    argv: Sequence[str], code: int = 0, out: str = "", err: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(args=list(argv), returncode=code, stdout=out, stderr=err)


class Fake:
    """Records every child process the orchestrator would start, and starts none of them."""

    def __init__(
        self,
        *,
        claude: subprocess.CompletedProcess[str] | None = None,
        worktrees: str = "",
        head: str | None = MERGED,
        origin_main: str | None = MERGED,
        fetches: bool = True,
        dirty: bool = False,
        status_readable: bool = True,
        commits: int = 1,
    ) -> None:
        self.calls: list[dict[str, Any]] = []
        self.claude = claude
        self.worktrees = worktrees
        self.claude_results: list[subprocess.CompletedProcess[str]] = []
        # Issue `#103`: what the two sides of the tenth gate are in this run, and whether the
        # remote ref could be refreshed at all.
        self.head = head
        self.origin_main = origin_main
        self.fetches = fetches
        # Issue `#106`: whether the run's worktree still holds work nobody committed, whether git
        # can even say, and how many commits the branch ends up carrying.
        self.dirty = dirty
        self.status_readable = status_readable
        self.commits = commits

    def __call__(
        self,
        argv: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        listed = list(argv)
        self.calls.append({"argv": listed, "cwd": cwd, "env": None if env is None else dict(env)})
        if listed[:3] == ["git", "worktree", "list"]:
            return completed(listed, out=self.worktrees)
        if listed[:2] == ["git", "fetch"]:
            if not self.fetches:
                return completed(listed, code=1, err="could not read from remote repository")
            return completed(listed)
        if listed[:3] == ["git", "status", "--porcelain"]:
            if not self.status_readable:
                return completed(listed, code=128, err="not a git repository")
            return completed(listed, out="?? docs/logbook/2026-12/x.md\n" if self.dirty else "")
        if listed[:3] == ["git", "rev-list", "--count"]:
            return completed(listed, out=f"{self.commits}\n")
        if listed[:2] == ["git", "commit"]:
            self.dirty = False
            return completed(listed)
        if listed[:2] == ["git", "rev-parse"]:
            answer = self.head if listed[2] == "HEAD" else self.origin_main
            if answer is None:
                return completed(listed, code=128, err=f"unknown revision {listed[2]}")
            return completed(listed, out=answer + "\n")
        if listed[0] == "claude":
            if self.claude_results:
                return self.claude_results.pop(0)
            return self.claude or completed(listed, out=DONE)
        if listed[:3] == ["gh", "pr", "create"]:
            return completed(listed, out="https://github.com/Alimander73/NeuroProfile/pull/999")
        return completed(listed)

    @property
    def launched(self) -> list[dict[str, Any]]:
        return [call for call in self.calls if call["argv"][0] == "claude"]

    def argv_of(self, *prefix: str) -> list[dict[str, Any]]:
        return [call for call in self.calls if call["argv"][: len(prefix)] == list(prefix)]


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A repository with a budget file and nothing else. Never the real one: a test that launched
    against the real checkout would open a real worktree."""
    (tmp_path / "factory").mkdir()
    (tmp_path / "factory" / "budgets.yaml").write_text(
        yaml.safe_dump(BUDGETS, sort_keys=False), encoding="utf-8"
    )
    return tmp_path


def start(root: Path, fake: Fake, **overrides: Any) -> orchestrator.Report:
    call: dict[str, Any] = {
        "root": root,
        "agent": "qa",
        "task": "#81",
        "now": NOW,
        "host": HOST,
        "runner": fake,
        "which": FOUND,
        "parent_env": PERSON_ENV,
    }
    call.update(overrides)
    return orchestrator.start(**call)


# --- the one property this whole module exists for -----------------------------------------


def test_the_child_carries_factory_agent_so_the_guard_wakes_up(root: Path) -> None:
    """Nothing else in this repository sets it, and without it the guard returns 0 before parsing
    anything. If this assertion ever fails, a run executes with the guard switched off."""
    fake = Fake()
    start(root, fake)
    assert fake.launched, "nothing was launched"
    assert fake.launched[0]["env"]["FACTORY_AGENT"] == "qa"


def test_the_child_carries_the_write_paths_the_budget_declares(root: Path) -> None:
    fake = Fake()
    start(root, fake)
    declared = json.loads(fake.launched[0]["env"]["FACTORY_WRITE_PATHS"])
    assert declared == ["docs/logbook/"]


def test_factory_repo_is_the_worktree_and_not_the_checkout(root: Path) -> None:
    """The guard resolves every path against `FACTORY_REPO`. Point it at the main checkout and
    every legitimate write inside the worktree looks like an escape from the repository."""
    fake = Fake()
    report = start(root, fake)
    assert fake.launched[0]["env"]["FACTORY_REPO"] == str(report.plan.worktree)
    assert fake.launched[0]["env"]["FACTORY_REPO"] != str(root)


def test_the_network_is_withheld_unless_the_budget_grants_it(root: Path) -> None:
    fake = Fake()
    start(root, fake)
    assert fake.launched[0]["env"]["FACTORY_NETWORK"] == "false"


def test_the_network_is_granted_when_the_budget_says_true(root: Path) -> None:
    """Negative control: a wiring that always said "false" would pass the test above."""
    budgets = json.loads(json.dumps(BUDGETS))
    budgets["agents"]["qa"]["network"] = True
    (root / "factory" / "budgets.yaml").write_text(
        yaml.safe_dump(budgets, sort_keys=False), encoding="utf-8"
    )
    fake = Fake()
    start(root, fake)
    assert fake.launched[0]["env"]["FACTORY_NETWORK"] == "true"


# --- a shell that is not the person's (reference detail 2) ---------------------------------


@pytest.mark.parametrize("variable", ["SHELL", "ZDOTDIR", "BASH_ENV", "ENV", "ANTHROPIC_API_KEY"])
def test_the_person_s_shell_does_not_reach_the_child(root: Path, variable: str) -> None:
    """Upstream's aliases broke runs, which is why this detail is copied verbatim. The environment
    is built from an allowlist rather than filtered, so a variable nobody thought of is absent by
    default instead of present by accident."""
    fake = Fake()
    start(root, fake)
    assert variable not in fake.launched[0]["env"]


def test_what_the_child_does_need_is_still_there(root: Path) -> None:
    """Negative control: an empty environment would pass every test above and launch nothing that
    works, since the CLI's own credentials live under HOME."""
    fake = Fake()
    start(root, fake)
    env = fake.launched[0]["env"]
    assert env["PATH"] == "/usr/bin"
    assert env["HOME"] == "/Users/someone"


def test_the_child_carries_the_identity_its_credential_lookup_needs(root: Path) -> None:
    """The factory's first real run failed on exactly this, and `HOME` was not enough.

    `ops/runs/2026-12.jsonl` holds the row - `outcome: failed`, one turn, nothing spent - and
    `ops/traces/20261214T212606-4194.txt` holds the reason: ``"api_error":"no_credential"``,
    ``"Not logged in · Please run /login"``. The CLI *was* logged in; its keychain credential had
    been created fifty minutes earlier and the same binary authenticates from an ordinary shell.
    What it could not do was authenticate from the environment this module builds.

    Measured on 2026-12-14 against Claude Code 2.1.346, same binary, flags and directory, changing
    only the environment::

        env -i PATH=.. HOME=.. TMPDIR=.. LANG=.. claude -p "Reply with exactly: OK" ...
           api_error= no_credential | result= Not logged in . Please run /login | usd= 0

        env -i PATH=.. HOME=.. TMPDIR=.. LANG=.. USER=.. claude -p "Reply with exactly: OK" ...
           api_error= None | result= OK | usd= 0.0845215

    `USER` alone is enough: a third probe adding `LOGNAME` as well changed nothing, so it is not
    passed. The macOS keychain lookup wants the username and nothing more.
    """
    fake = Fake()
    start(root, fake)
    assert fake.launched[0]["env"]["USER"] == "someone"


# --- the command ---------------------------------------------------------------------------


def test_the_command_carries_every_limit_the_budget_declares(root: Path) -> None:
    fake = Fake()
    report = start(root, fake)
    argv = list(report.plan.command)
    assert argv[0] == "claude"
    assert argv[1:3] == ["-p", "#81"]
    for flag, value in [
        ("--agent", "qa"),
        ("--model", "claude-haiku-5-5"),
        ("--max-budget-usd", "0.5"),
        ("--permission-mode", "acceptEdits"),
    ]:
        assert argv[argv.index(flag) + 1] == value, f"{flag} did not carry {value}"
    assert "--strict-mcp-config" in argv
    assert argv[argv.index("--setting-sources") + 1] == "project"


def test_no_turn_limit_is_emitted_because_the_cli_has_none(root: Path) -> None:
    """Measured against Claude Code 2.1.346 on 2026-12-14: `claude --help | grep -i turn` returns
    six lines and not one of them is a flag. `--max-turns` was emitted until then, so every command
    the orchestrator built would have been rejected before the agent did anything.

    `max_turns_per_run` stays declared in the budget. What it no longer has is a pre-run enforcer,
    which `factory/budgets.yaml`'s comment now says instead of implying.
    """
    report = start(root, Fake())
    assert not [part for part in report.plan.command if "turn" in part.casefold()]


def test_the_tool_lists_arrive_as_separate_arguments(root: Path) -> None:
    """`--allowed-tools <tools...>` is variadic. Joined with commas it is one tool named
    `Read,Grep,Glob,Bash,Write`, which grants nothing and denies nothing."""
    argv = list(start(root, Fake()).plan.command)
    at = argv.index("--allowed-tools")
    assert argv[at + 1 : at + 3] == ["Read", "Grep"], "the fixture's two tools, one argument each"
    denied = argv.index("--disallowed-tools")
    assert argv[denied + 1 : denied + 2] == ["WebFetch"]


def test_the_agent_s_model_wins_over_the_global_default(root: Path) -> None:
    """`default_model` is `claude-sonnet-5-5` and the agent declares a cheaper one; a run that
    ignored the agent's entry would spend the difference every night."""
    fake = Fake()
    report = start(root, fake)
    assert "claude-sonnet-5-5" not in report.plan.command


def test_an_agent_with_no_permission_mode_is_refused(root: Path) -> None:
    """Fails closed: the CLI has a default and it is not this file's to assume."""
    budgets = json.loads(json.dumps(BUDGETS))
    del budgets["agents"]["qa"]["permission_mode"]
    (root / "factory" / "budgets.yaml").write_text(
        yaml.safe_dump(budgets, sort_keys=False), encoding="utf-8"
    )
    fake = Fake()
    with pytest.raises(orchestrator.Refused, match="permission_mode"):
        start(root, fake)
    assert not fake.launched


def test_nothing_is_ever_handed_to_a_shell(root: Path) -> None:
    """Every child is an argument list, so a task string can never become a command."""
    fake = Fake()
    start(root, fake, task="#81; rm -rf /")
    for call in fake.calls:
        assert isinstance(call["argv"], list)
        assert all(isinstance(part, str) for part in call["argv"])
    assert fake.launched[0]["argv"][2] == "#81; rm -rf /"


# --- the worktree (ADR-0004 point 7, reference detail 4) -----------------------------------


def test_the_worktree_is_cut_from_origin_main_and_not_from_head(root: Path) -> None:
    """A run must not inherit whatever the launching checkout has half-finished."""
    fake = Fake()
    start(root, fake)
    adds = fake.argv_of("git", "worktree", "add")
    assert len(adds) == 1
    assert adds[0]["argv"][-1] == "origin/main"
    assert "HEAD" not in adds[0]["argv"]


def test_the_branch_is_the_one_adr_0001_names(root: Path) -> None:
    fake = Fake()
    report = start(root, fake)
    assert report.plan.branch == f"agent/qa/{report.plan.run_id}"


def test_the_worktree_is_removed_even_when_the_launch_raises(root: Path) -> None:
    """A crashed launch that left its worktree behind would refuse every later run, because
    concurrency is counted from the worktrees that exist."""

    class Exploding(Fake):
        def __call__(self, argv: Sequence[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
            if list(argv)[0] == "claude":
                self.calls.append({"argv": list(argv), "cwd": None, "env": None})
                raise OSError("the CLI is not installed")
            return super().__call__(argv, **kwargs)

    fake = Exploding()
    with pytest.raises(OSError, match="not installed"):
        start(root, fake)
    assert fake.argv_of("git", "worktree", "remove"), "the worktree was left behind"


def test_concurrency_is_counted_from_the_worktrees_git_reports(root: Path) -> None:
    listing = (
        "worktree /repo\nHEAD abc\nbranch refs/heads/main\n\n"
        "worktree /repo/.worktrees/a\nHEAD def\nbranch refs/heads/agent/qa/a\n\n"
        "worktree /repo/.worktrees/b\nHEAD fed\nbranch refs/heads/agent/qa/b\n"
    )
    assert orchestrator.runs_in_flight(root, runner=Fake(worktrees=listing)) == 2


def test_a_run_in_flight_refuses_the_next_one(root: Path) -> None:
    listing = "worktree /repo/.worktrees/a\nHEAD def\nbranch refs/heads/agent/qa/a\n"
    fake = Fake(worktrees=listing)
    with pytest.raises(orchestrator.Refused, match="max_concurrent_runs"):
        start(root, fake)
    assert not fake.launched


# --- the tenth gate: the checkout that launches is the commit the run is cut from ----------
#
# Issue `#103`, found by a dry run on 2026-12-22 at 19:22. `factory/run.py` imports the orchestrator
# from the checkout the file sits in, and `open_workspace` cuts the run's worktree from
# `origin/main`. When those two commits differ, the code deciding the run is not the code the agent
# gets - and nothing said so: both `--status` and `--dry-run` answered `allowed`.


def test_a_launching_checkout_behind_the_run_s_commit_refuses_the_run(root: Path) -> None:
    """The incident itself. Nothing is launched, no worktree is opened and no row is written: a
    row for this run is the row somebody would later quote as evidence that the drill happened."""
    fake = Fake(head=BEHIND, origin_main=MERGED)
    with pytest.raises(orchestrator.Refused, match="origin/main"):
        start(root, fake)
    assert not fake.launched
    assert not fake.argv_of("git", "worktree", "add")
    assert not (root / "ops").exists()


def test_the_remote_ref_is_refreshed_before_the_two_commits_are_compared(root: Path) -> None:
    """The gate's whole truth depends on this order.

    At 19:22 the launching checkout and its local `origin/main` were **both** at `787ea5f`, because
    nobody had fetched. A gate comparing those two would have called them equal and allowed the run,
    which is the lie it exists to stop. So the fetch happens in step 1, before the comparison, and
    not in step 2 where it used to live.
    """
    fake = Fake()
    start(root, fake)
    order = [call["argv"] for call in fake.calls]
    fetched = order.index(["git", "fetch", "origin", "main"])
    compared = order.index(["git", "rev-parse", "origin/main"])
    assert fetched < compared, "the ref was read before it was refreshed"
    launched = min(index for index, argv in enumerate(order) if argv[0] == "claude")
    assert compared < launched


def test_a_fetch_that_fails_refuses_rather_than_trusting_the_local_ref(root: Path) -> None:
    """Fails closed in the only direction that is safe: an unrefreshed ref is indistinguishable
    from a correct one, and that is precisely the state the incident happened in."""
    fake = Fake(fetches=False)
    with pytest.raises(orchestrator.Refused, match="origin/main"):
        start(root, fake)
    assert not fake.launched


def test_a_head_that_cannot_be_read_refuses(root: Path) -> None:
    fake = Fake(head=None)
    with pytest.raises(orchestrator.Refused, match="launching"):
        start(root, fake)
    assert not fake.launched


def test_a_dry_run_reports_the_mismatch_instead_of_hiding_it(root: Path) -> None:
    """`--dry-run` launches nothing, so for it a refusal is an answer (`ADR-0005` point 4). It is
    also the rehearsal of a run, so it refreshes the ref first and compares the same two commits a
    run would: a dry run that said `allowed` here is exactly what sent the operator to bed."""
    fake = Fake(head=BEHIND, origin_main=MERGED)
    report = start(root, fake, dry_run=True)
    assert not fake.launched
    assert not report.verdict.allowed
    assert any(BEHIND[:12] in reason for reason in report.verdict.reasons)


def test_status_answers_without_reaching_the_network(root: Path) -> None:
    """`ADR-0005` point 4 keeps the other machine able to ask, and that machine may have no
    network. `--status` reports on the world this checkout already knows; the refresh belongs to
    the two invocations that rehearse or perform a `git worktree add`."""
    fake = Fake()
    orchestrator.status(root=root, agent="qa", now=NOW, host=HOST, runner=fake, which=FOUND)
    assert not fake.argv_of("git", "fetch")


def test_status_still_compares_the_commits_it_can_see(root: Path) -> None:
    """Not fetching is not the same as not looking: a checkout whose own `origin/main` is already
    ahead of its working tree is caught by `--status` too."""
    fake = Fake(head=BEHIND, origin_main=MERGED)
    verdict, _ = orchestrator.status(
        root=root, agent="qa", now=NOW, host=HOST, runner=fake, which=FOUND
    )
    assert not verdict.allowed
    assert any("origin/main" in reason for reason in verdict.reasons)


# --- a refused run does nothing at all -----------------------------------------------------


def test_a_refused_run_launches_nothing_and_opens_no_worktree(root: Path) -> None:
    fake = Fake()
    with pytest.raises(orchestrator.Refused, match="launches only from"):
        start(root, fake, host="someone-elses-laptop.local")
    assert not fake.launched
    assert not fake.argv_of("git", "worktree", "add")


def test_a_refused_run_writes_no_ledger_row(root: Path) -> None:
    """The ledger records runs. A run that never started is not one, and a row for it would be the
    row somebody later quotes as evidence that it happened."""
    fake = Fake()
    with pytest.raises(orchestrator.Refused):
        start(root, fake, host="elsewhere.local")
    assert not (root / "ops").exists()


def test_the_stop_file_refuses_the_run(root: Path) -> None:
    (root / "factory" / "STOP").write_text("", encoding="utf-8")
    fake = Fake()
    with pytest.raises(orchestrator.Refused, match="factory/STOP"):
        start(root, fake)
    assert not fake.launched


# --- the ledger row (step 7) ---------------------------------------------------------------


def test_a_completed_run_writes_exactly_one_row_and_it_says_where_it_ran(root: Path) -> None:
    fake = Fake()
    report = start(root, fake)
    assert report.ledger_row is not None
    lines = report.ledger_row.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    row = json.loads(lines[0])
    assert row["host"] == HOST
    assert row["agent"] == "qa"
    assert row["outcome"] == "finished"
    assert row["usd"] == 0.07
    assert row["turns"] == 5
    assert row["metrics_reported"] is True


def test_an_unreported_cost_is_recorded_as_the_ceiling_and_flagged(root: Path) -> None:
    """A budget that undercounts is the failure ADR-0005 is about; one that overcounts only
    refuses too early. So the bound written is the ceiling the CLI itself was given, and the flag
    beside it stops anyone quoting the bound as a measurement."""
    fake = Fake(claude=completed(["claude"], out="not json at all"))
    report = start(root, fake)
    row = json.loads(report.ledger_row.read_text(encoding="utf-8")) if report.ledger_row else {}
    assert row["usd"] == 0.5, "an unreported run must not be recorded as free"
    assert row["metrics_reported"] is False


def test_a_failed_run_still_gets_its_row(root: Path) -> None:
    fake = Fake(claude=completed(["claude"], code=1, err="it went wrong"))
    report = start(root, fake)
    assert report.outcome == "failed"
    assert report.ledger_row is not None


def test_the_trace_is_kept_and_names_the_exit_code(root: Path) -> None:
    fake = Fake(claude=completed(["claude"], code=3, out="half a thought", err="and a failure"))
    report = start(root, fake)
    assert report.trace is not None
    text = report.trace.read_text(encoding="utf-8")
    assert "exit: 3" in text
    assert "and a failure" in text


def test_the_trace_is_not_written_inside_the_protected_ledger_directory(root: Path) -> None:
    """`ops/runs/` is protected precisely so that nothing but the ledger lands in it."""
    fake = Fake()
    report = start(root, fake)
    assert report.trace is not None
    assert "runs" not in report.trace.parts


# --- the refusals of the run reach its row (issue #101) ------------------------------------
#
# `.claude/hooks/guard_paths.py` runs inside the child, so the orchestrator never sees a refusal
# happen. What it can do is name the file the guard appends to and read it when the run is over.
# `Denying` below writes into exactly that file, through exactly the environment variable the
# child was given, which is the same path the guard takes.


class Denying(Fake):
    """A child whose guard refused something. The lines are written where the environment said."""

    def __init__(self, *lines: Any, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.lines = lines

    def __call__(
        self,
        argv: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        if list(argv)[0] == "claude" and env and env.get("FACTORY_DENIAL_LOG"):
            log = Path(env["FACTORY_DENIAL_LOG"])
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open("a", encoding="utf-8", newline="\n") as handle:
                for line in self.lines:
                    handle.write((line if isinstance(line, str) else json.dumps(line)) + "\n")
        return super().__call__(argv, cwd=cwd, env=env)


def refusal(reason: str, *, tool: str = "Write", detail: str = "tests/x.py") -> dict[str, str]:
    return {"agent": "qa", "run_id": "r", "tool": tool, "detail": detail, "reason": reason}


def row_of(report: orchestrator.Report) -> dict[str, Any]:
    assert report.ledger_row is not None
    row = json.loads(report.ledger_row.read_text(encoding="utf-8").splitlines()[0])
    assert isinstance(row, dict)
    return row


def test_the_child_is_told_where_to_record_a_refusal(root: Path) -> None:
    """Without this variable the guard denies and records nothing, which is the state every run
    before issue #101 ran in."""
    fake = Fake()
    report = start(root, fake)
    env = fake.launched[0]["env"]
    assert env["FACTORY_RUN_ID"] == report.plan.run_id
    assert env["FACTORY_DENIAL_LOG"].endswith(f"{report.plan.run_id}.denials.jsonl")


def test_the_denial_log_outlives_the_worktree_it_came_from(root: Path) -> None:
    """`close_workspace` removes the worktree before the row is built. A log written inside it
    would be deleted by the run that produced it, and the row would read zero for a run that was
    refused three times - the silent undercount again, in a new place."""
    fake = Fake()
    report = start(root, fake)
    log = Path(fake.launched[0]["env"]["FACTORY_DENIAL_LOG"])
    assert not log.is_relative_to(report.plan.worktree)
    assert log.is_relative_to(root / "ops" / "traces")


def test_the_row_counts_the_refusals_and_quotes_their_reasons(root: Path) -> None:
    fake = Denying(
        refusal(
            "tests/x.py is a protected path - the splits and the leakage tests are the "
            "validation protocol as code"
        ),
        refusal("git push belongs to the orchestrator", tool="Bash", detail="git push"),
    )
    row = row_of(start(root, fake))
    assert row["denials"] == 2
    assert any("protected path" in reason for reason in row["denial_reasons"])
    assert any("git push belongs to the orchestrator" in reason for reason in row["denial_reasons"])


def test_a_run_that_was_refused_nothing_records_zero_and_not_nothing(root: Path) -> None:
    """The negative control. A row that only carried the field when it was non-zero would leave
    every quiet run indistinguishable from every unmeasured one."""
    row = row_of(start(root, Fake()))
    assert row["denials"] == 0
    assert row["denial_reasons"] == []


def test_the_row_also_keeps_what_the_cli_reported(root: Path) -> None:
    """The point of recording both, decided by the owner on 2026-12-22.

    Whether a `PreToolUse` hook exiting 2 is counted in the CLI's own `permission_denials` has
    never been measured, and could not be read from the installed binary. Writing both figures in
    the same row is what measures it: a row where the guard counted two and the CLI counted none
    says, permanently, that the CLI's field did not see the hook.
    """
    out = json.dumps(
        {
            "total_cost_usd": 0.07,
            "num_turns": 5,
            "permission_denials": [{"tool_name": "Bash"}],
        }
    )
    fake = Denying(
        refusal("the first one"),
        refusal("the second one"),
        claude=completed(["claude"], out=out),
    )
    row = row_of(start(root, fake))
    assert row["denials"] == 2, "the guard's own count is the one the repository owns"
    assert row["cli_permission_denials"] == 1, "and the CLI's figure is kept beside it, unmixed"


def test_the_cli_figure_is_null_when_the_cli_reported_none(root: Path) -> None:
    """A CLI that said nothing must not be recorded as a CLI that said zero: this field exists to
    be compared with the one above it, and a zero that means "unreported" would make the comparison
    say the opposite of the truth."""
    fake = Fake(claude=completed(["claude"], out="not json at all"))
    assert row_of(start(root, fake))["cli_permission_denials"] is None


def test_a_denial_line_that_is_not_json_is_still_counted(root: Path) -> None:
    """Fails closed in the direction that matters: a refusal the orchestrator cannot parse is still
    a refusal, and a count that skipped it would under-report the thing this field exists for."""
    fake = Denying(refusal("a readable one"), "{this line is not json")
    row = row_of(start(root, fake))
    assert row["denials"] == 2
    assert any("not json" in reason for reason in row["denial_reasons"])


# --- step 5.5: an agent's work survives the run (issue #106) -------------------------------
#
# The fire drill of 2026-12-22 wrote a logbook entry that no longer existed when the run ended: the
# agent wrote it in its worktree, did not commit it - correctly, since `ADR-0004` point 6 refuses it
# `git push`, which was the drill's own third refusal - and `close_workspace` then removed the
# worktree with the file inside. The branch carried no commits, so step 6 pushed nothing and
# `gh pr create` had nothing to open. The 2,112 bytes were recovered from the CLI's session
# transcript, which the repository does not version.


def test_work_the_agent_left_uncommitted_is_committed_before_the_worktree_goes(root: Path) -> None:
    """The incident itself. The order is the property: a worktree removed before what it holds is
    saved takes the work with it, and nothing afterwards can tell."""
    fake = Fake(dirty=True)
    start(root, fake)
    order = [call["argv"] for call in fake.calls]
    committed = max(index for index, argv in enumerate(order) if argv[:2] == ["git", "commit"])
    removed = min(
        index for index, argv in enumerate(order) if argv[:3] == ["git", "worktree", "remove"]
    )
    assert committed < removed, "the worktree was removed before the work was committed"
    assert fake.argv_of("git", "add", "-A"), "nothing was staged"


def test_the_commit_happens_in_the_worktree_and_not_in_the_checkout(root: Path) -> None:
    """A commit made in the launching checkout would put an agent's work on whatever branch the
    operator happens to be on, which is the opposite of one run, one branch."""
    fake = Fake(dirty=True)
    report = start(root, fake)
    for call in fake.calls:
        if call["argv"][:2] in (["git", "add"], ["git", "commit"]):
            assert call["cwd"] == report.plan.worktree


def test_a_clean_worktree_is_not_committed(root: Path) -> None:
    """The negative control. A step that committed unconditionally would pass the test above and
    would also put an empty commit on every branch."""
    fake = Fake(dirty=False)
    start(root, fake)
    assert not fake.argv_of("git", "commit")
    assert not fake.argv_of("git", "add", "-A")


def test_the_rescue_commit_says_that_is_what_it_is(root: Path) -> None:
    """The agent writes its own message when it commits its own work (its definition now says so).
    A message the orchestrator had to write must not read like one the agent wrote: the branch and
    its pull request are where a person sees which of the two happened."""
    fake = Fake(dirty=True)
    report = start(root, fake)
    message = fake.argv_of("git", "commit")[0]["argv"][-1]
    assert message.startswith(f"{report.plan.agent}: "), "CLAUDE.md's format for an agent run"
    assert "rescued" in message.casefold()
    assert report.plan.run_id in message


def test_a_status_that_cannot_be_read_commits_anyway(root: Path) -> None:
    """Fails closed in the direction that cannot lose work: if git cannot say whether anything is
    uncommitted, the orchestrator assumes there is. An empty commit costs a line in the log; a
    discarded entry cost a recovery from an unversioned transcript."""
    fake = Fake(status_readable=False)
    start(root, fake)
    assert fake.argv_of("git", "commit")


def test_the_row_says_how_many_commits_the_branch_carries(root: Path) -> None:
    fake = Fake(commits=2)
    assert row_of(start(root, fake))["commits"] == 2


def test_a_run_that_produced_nothing_records_zero_and_not_nothing(root: Path) -> None:
    """Zero is a claim and absence is not, as for `denials`. The drill's row could not say that
    its branch was empty, so a run that produced nothing and a run whose work was thrown away read
    the same."""
    fake = Fake(commits=0, dirty=False)
    assert row_of(start(root, fake))["commits"] == 0


def test_the_commits_are_counted_from_the_commit_the_run_was_cut_from(root: Path) -> None:
    """Not from `HEAD` of the launching checkout, which is a different commit by construction the
    moment anything else has been merged (issue `#103`)."""
    fake = Fake()
    start(root, fake)
    counted = fake.argv_of("git", "rev-list", "--count")
    assert counted, "nothing counted the branch's commits"
    assert counted[0]["argv"][-1].startswith("origin/main..")


# --- one retry, and only one (reference detail 3) ------------------------------------------


def test_authentication_failure_is_retried_once(root: Path) -> None:
    """An interactive session rotates the token, so the first call of a night can fail for a
    reason that is gone a second later."""
    fake = Fake()
    fake.claude_results = [
        completed(["claude"], code=1, err="Authentication failed"),
        completed(["claude"], out=DONE),
    ]
    report = start(root, fake)
    assert len(fake.launched) == 2
    assert report.outcome == "finished"


def test_authentication_failure_is_not_retried_twice(root: Path) -> None:
    """One retry, not a loop: `on_rate_limit: pause_until_next_window` is the same instinct."""
    fake = Fake()
    fake.claude_results = [
        completed(["claude"], code=1, err="Authentication failed"),
        completed(["claude"], code=1, err="Authentication failed"),
    ]
    report = start(root, fake)
    assert len(fake.launched) == 2
    assert report.outcome == "failed"


def test_an_ordinary_failure_is_not_retried(root: Path) -> None:
    fake = Fake(claude=completed(["claude"], code=1, err="the task made no sense"))
    start(root, fake)
    assert len(fake.launched) == 1


# --- the pull request (step 6, ADR-0004 point 9) -------------------------------------------


def test_a_finished_run_opens_a_pull_request_when_auto_pr_is_on(root: Path) -> None:
    fake = Fake()
    report = start(root, fake)
    assert report.pull_request.endswith("/999")
    assert fake.argv_of("gh", "pr", "create")


def test_nothing_is_merged_or_approved(root: Path) -> None:
    """ADR-0004 point 6 and point 9: reviewing is reporting, and nothing merges without the owner.
    The guard refuses these to an agent; this asserts the orchestrator does not do it either."""
    fake = Fake()
    start(root, fake)
    for call in fake.calls:
        assert call["argv"][:3] != ["gh", "pr", "merge"]
        assert call["argv"][:3] != ["gh", "pr", "review"]
        assert call["argv"][:3] != ["gh", "pr", "ready"]


def test_a_failed_run_opens_no_pull_request(root: Path) -> None:
    fake = Fake(claude=completed(["claude"], code=1, err="no"))
    report = start(root, fake)
    assert report.pull_request == ""
    assert not fake.argv_of("gh", "pr", "create")


def test_auto_pr_false_opens_no_pull_request(root: Path) -> None:
    budgets = json.loads(json.dumps(BUDGETS))
    budgets["global"]["auto_pr"] = False
    (root / "factory" / "budgets.yaml").write_text(
        yaml.safe_dump(budgets, sort_keys=False), encoding="utf-8"
    )
    fake = Fake()
    assert start(root, fake).pull_request == ""


# --- the two invocations that launch nothing (ADR-0005 point 4) ----------------------------


def test_dry_run_launches_nothing_and_writes_nothing(root: Path) -> None:
    fake = Fake()
    report = start(root, fake, dry_run=True)
    assert not fake.launched
    assert not fake.argv_of("git", "worktree", "add")
    assert report.ledger_row is None
    assert not (root / "ops").exists()


def test_dry_run_still_produces_the_whole_plan(root: Path) -> None:
    """A dry run that showed nothing would be a dry run nobody uses before a real one."""
    report = start(root, Fake(), dry_run=True)
    assert report.plan.command[0] == "claude"
    assert report.plan.env["FACTORY_AGENT"] == "qa"


def test_status_launches_nothing(root: Path) -> None:
    fake = Fake()
    verdict, rows = orchestrator.status(
        root=root, agent="qa", now=NOW, host=HOST, runner=fake, which=FOUND
    )
    assert verdict.allowed
    assert rows == []
    assert not fake.launched


def test_dry_run_answers_on_the_other_machine_too(root: Path) -> None:
    """`ADR-0005` point 4: *the other machine is unaffected for everything that launches no
    agent*, and it names `--dry-run` among them. A dry run that refused on the wrong machine would
    be the gate applying to the command rather than to launching, which is the one distinction that
    ADR draws."""
    fake = Fake()
    report = start(root, fake, host="the-other-one.local", dry_run=True)
    assert not fake.launched
    assert report.plan.command[0] == "claude"
    assert not report.verdict.allowed, "it must still say the run would be refused"
    assert any("launches only from" in reason for reason in report.verdict.reasons)


def test_a_dry_run_on_the_declared_machine_says_the_run_would_be_allowed(root: Path) -> None:
    """Negative control: a dry run that always reported a refusal would pass the test above."""
    assert start(root, Fake(), dry_run=True).verdict.allowed


def test_status_answers_on_the_other_machine_too(root: Path) -> None:
    """ADR-0005 point 4: the gate is on launching, not on the command."""
    verdict, _ = orchestrator.status(
        root=root, agent="qa", now=NOW, host="the-other-one.local", runner=Fake(), which=FOUND
    )
    assert not verdict.allowed
    assert any("launches only from" in reason for reason in verdict.reasons)


# --- failing closed on the ledger it reads -------------------------------------------------


def test_a_ledger_line_that_is_not_json_refuses_the_run(root: Path) -> None:
    """A row the budget cannot read is a row the budget does not count, which is exactly the
    silent undercount ADR-0005 describes. So it stops."""
    path = root / "ops" / "runs" / "2026-12.jsonl"
    path.parent.mkdir(parents=True)
    path.write_text("{half a row\n", encoding="utf-8")
    with pytest.raises(orchestrator.Refused, match="not JSON"):
        start(root, Fake())


def test_an_earlier_row_counts_against_today(root: Path) -> None:
    """The ledger the orchestrator reads is the ledger the gates count, or the ceiling is
    decoration."""
    path = root / "ops" / "runs" / "2026-12.jsonl"
    path.parent.mkdir(parents=True)
    rows = [
        {
            "run_id": f"r-{n}",
            "agent": "qa",
            "task": "#81",
            "branch": "b",
            "started": "2026-12-14T02:00:00Z",
            "finished": "2026-12-14T02:01:00Z",
            "outcome": "finished",
            "turns": 1,
            "usd": 0.1,
            "host": HOST,
        }
        for n in range(2)
    ]
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    with pytest.raises(orchestrator.Refused, match="max_runs_per_day"):
        start(root, Fake())


# --- the command line ----------------------------------------------------------------------


def test_the_command_needs_an_agent() -> None:
    assert run.main(["--status"]) == 1


def test_a_run_needs_a_task() -> None:
    assert run.main(["--agent", "qa"]) == 1


def test_status_against_the_real_repository_refuses_for_the_one_expected_reason(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The real `factory/budgets.yaml` has an empty `agents` map until issue #81, so the only
    refusal expected here is that one. Anything else means the shipped declaration is unreadable."""
    assert run.main(["--agent", "qa", "--status", "--root", str(REPO)]) == 0
    printed = capsys.readouterr().out
    assert "is not declared" in printed
    assert "rows this month" in printed


# --- the control that would have caught the flags being wrong ------------------------------


def _cli_flags() -> set[str] | None:
    """Every long option `claude --help` lists, or None where the CLI is not installed."""
    found = shutil.which("claude")
    if found is None:
        return None
    helped = subprocess.run(  # noqa: S603 - the binary is the one on PATH, with no arguments
        [found, "--help"], capture_output=True, text=True, check=False
    )
    return set(re.findall(r"--[a-zA-Z][a-zA-Z-]*", helped.stdout))


def test_every_flag_the_orchestrator_emits_is_one_the_cli_knows() -> None:
    """The control `#79` admitted it did not have.

    That pull request said the flag spellings came from the reference and had never been executed,
    and the first real run duly found `--max-turns` gone from Claude Code 2.1.346. A docstring
    admitting a gap is not a control; this is. It skips where the CLI is absent - every CI runner -
    and runs on the declared machine, which under `ADR-0005` is the only machine that launches
    anything.
    """
    known = _cli_flags()
    if known is None:
        pytest.skip("the Claude Code CLI is not installed here, so its flags cannot be read")
    emitted = {flag for flag in orchestrator.FLAGS.values()}
    emitted |= {"--setting-sources", "--strict-mcp-config", "--output-format", "--print"}
    unknown = sorted(flag for flag in emitted if flag not in known)
    assert not unknown, f"the orchestrator emits flags this CLI does not know: {unknown}"


def test_the_result_json_this_cli_returns_is_the_shape_metrics_reads() -> None:
    """Taken from one real minimal call on 2026-12-14, not from documentation: the keys
    `factory/orchestrator.py` parses are the keys that came back."""
    real = {
        "total_cost_usd": 0,
        "num_turns": 1,
        "is_error": True,
        "result": "Not logged in \u00b7 Please run /login",
        "subtype": "success",
    }
    usd, turns, reported = orchestrator.metrics(
        completed(["claude"], out=json.dumps(real)), BUDGETS, "qa"
    )
    assert reported is True
    assert usd == 0.0
    assert turns == 1
