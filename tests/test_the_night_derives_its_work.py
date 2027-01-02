"""Issue `#227`: what the factory does on a night nobody typed anything.

`ADR-0004` point 11 hands the schedule to launchd and Task Scheduler. These tests are the other
half - that a timer firing at 21:00 has something to run, and knows when it has nothing.

**The runner is injected in every test and no `gh` is ever executed.** A test that called the real
`gh` would derive work from this repository's actual pull requests, which is the one thing a test
of a deriver must not do: it would report on them.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from factory import gates, orchestrator, work  # noqa: E402 - not an installed package
from factory import run as factory_run  # noqa: E402

ROOT = Path("/nowhere")
"""Deliberately not a real checkout. Nothing here may touch one."""


def _done(stdout: str = "null", code: int = 0) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(args=["gh"], returncode=code, stdout=stdout, stderr="")


class Fake:
    """A `gh` that answers from a script, and remembers what it was asked."""

    def __init__(
        self,
        listed: subprocess.CompletedProcess[str],
        viewed: dict[int, subprocess.CompletedProcess[str]] | None = None,
        view_default: subprocess.CompletedProcess[str] | None = None,
    ) -> None:
        self.listed = listed
        self.viewed = viewed or {}
        self.view_default = view_default or _done(json.dumps({"comments": []}))
        self.calls: list[list[str]] = []

    def __call__(self, argv: Sequence[str], **_: Any) -> subprocess.CompletedProcess[str]:
        self.calls.append(list(argv))
        if "list" in argv:
            return self.listed
        if "view" in argv:
            number = int(argv[argv.index("view") + 1])
            return self.viewed.get(number, self.view_default)
        raise AssertionError(f"the deriver ran something unexpected: {list(argv)}")


def _open(*numbers_and_drafts: tuple[int, bool]) -> subprocess.CompletedProcess[str]:
    return _done(json.dumps([{"number": n, "isDraft": draft} for n, draft in numbers_and_drafts]))


def _with_report(number: int) -> subprocess.CompletedProcess[str]:
    return _done(json.dumps({"comments": [{"body": f"{work.heading_for(number)}\n\nHead `abc`."}]}))


# --- the rule itself --------------------------------------------------------------------------


def test_a_pull_request_that_already_has_its_report_is_skipped() -> None:
    """Not a test of the order: only one candidate here is unreported."""
    gh = Fake(_open((226, False), (227, False)), viewed={226: _with_report(226)})
    assert work.tonights_task(ROOT, "qa-validation-engineer", runner=gh) == work.task_for(227)
    assert gh.calls, "a deriver that asked nothing would pass every test here"


def test_with_two_waiting_the_older_one_goes_first() -> None:
    """The previous test would pass on any order, since only one candidate was unreported.

    This one has two waiting, so it fails if the list is walked newest first - and `gh pr list`
    returns newest first, which is why the deriver sorts rather than trusting the order it got.
    """
    gh = Fake(_open((227, False), (226, False)))
    assert work.tonights_task(ROOT, "qa-validation-engineer", runner=gh) == work.task_for(226)


def test_a_repository_with_nothing_open_asks_for_nothing() -> None:
    gh = Fake(_open())
    assert work.tonights_task(ROOT, "qa-validation-engineer", runner=gh) == work.NOTHING_TO_DO


def test_a_repository_whose_pull_requests_are_all_reported_asks_for_nothing() -> None:
    """The quiet night, which is the common one and must not look like a refusal."""
    gh = Fake(_open((226, False)), viewed={226: _with_report(226)})
    assert work.tonights_task(ROOT, "qa-validation-engineer", runner=gh) == work.NOTHING_TO_DO


def test_a_draft_is_not_work() -> None:
    """A draft is an author saying the work is not ready to be read."""
    gh = Fake(_open((226, True)))
    assert work.tonights_task(ROOT, "qa-validation-engineer", runner=gh) == work.NOTHING_TO_DO
    assert not any("view" in call for call in gh.calls), "a draft should not even be looked at"


def test_a_report_for_another_pull_request_does_not_count_as_this_one_s() -> None:
    """The marker carries the number, so #227's report cannot silence #226."""
    gh = Fake(_open((226, False)), viewed={226: _with_report(999)})
    assert work.tonights_task(ROOT, "qa-validation-engineer", runner=gh) == work.task_for(226)


def test_a_comment_that_merely_mentions_the_heading_later_is_not_a_report() -> None:
    """The heading is the comment's **first** line, so quoting it in prose does not mark it."""
    quoting = _done(
        json.dumps({"comments": [{"body": f"I was about to write {work.heading_for(226)}"}]})
    )
    gh = Fake(_open((226, False)), viewed={226: quoting})
    assert work.tonights_task(ROOT, "qa-validation-engineer", runner=gh) == work.task_for(226)


# --- the marker, and why it is the heading and not the author ----------------------------------


def test_the_task_names_the_heading_the_rule_looks_for() -> None:
    """Otherwise the marker would be the agent's discretion and the rule would be a hope."""
    assert work.heading_for(226) in work.task_for(226)


def test_the_heading_is_the_one_the_agent_already_wrote_unprompted() -> None:
    """Measured from the 2026-12-15 run's own comment on #90, not invented for this module."""
    assert work.heading_for(90) == "## QA report: #90 against the definition of done"


# --- stop rather than guess ---------------------------------------------------------------------


def test_a_gh_that_fails_to_list_derives_nothing_rather_than_guessing() -> None:
    gh = Fake(_done("", code=1))
    assert work.tonights_task(ROOT, "qa-validation-engineer", runner=gh) == work.NOTHING_TO_DO


def test_unreadable_comments_count_as_already_reported() -> None:
    """The conservative direction for a brake is the one that does less: no duplicate report."""
    gh = Fake(_open((226, False)), view_default=_done("", code=1))
    assert work.tonights_task(ROOT, "qa-validation-engineer", runner=gh) == work.NOTHING_TO_DO
    assert work.reported_on(ROOT, 226, runner=gh) is True


def test_nonsense_from_gh_is_not_read_as_work() -> None:
    gh = Fake(_done("this is not json"))
    assert work.open_pull_requests(ROOT, runner=gh) == ()


# --- an agent with no rule ----------------------------------------------------------------------


def test_an_agent_with_no_rule_is_refused_and_told_to_use_task() -> None:
    """Deriving nothing and having no rule are opposite facts and must not share an answer."""
    with pytest.raises(work.NoDeriver, match="--task is required for it"):
        work.tonights_task(ROOT, "ml-engineer", runner=Fake(_open()))


def test_only_the_one_agent_that_exists_has_a_rule() -> None:
    """`ADR-0004` point 12's reasoning: the general queue waits for a second kind of work."""
    assert sorted(work.DERIVERS) == ["qa-validation-engineer"]


# --- the exit codes a scheduler reads -------------------------------------------------------------


def _gates_allow(monkeypatch: pytest.MonkeyPatch) -> None:
    """Let the gates through, so the test below is about `run.py` and not about the hour."""
    monkeypatch.setattr(orchestrator, "status", lambda **k: (gates.Verdict(()), []))


def test_a_quiet_night_exits_zero_and_launches_nothing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """`1` means a gate refused. A scheduler told `1` every quiet night stops reading the log."""
    _gates_allow(monkeypatch)
    monkeypatch.setattr(work, "tonights_task", lambda *a, **k: work.NOTHING_TO_DO)
    monkeypatch.setattr(
        orchestrator, "start", lambda **k: pytest.fail("nothing should have been launched")
    )
    assert factory_run.main(["--agent", "qa-validation-engineer", "--derive"]) == 0
    assert "asking for nothing" in capsys.readouterr().out


def test_an_agent_with_no_rule_exits_one(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _gates_allow(monkeypatch)
    assert factory_run.main(["--agent", "ml-engineer", "--derive"]) == 1
    assert "--task is required for it" in capsys.readouterr().err


def test_derive_and_task_together_are_refused(capsys: pytest.CaptureFixture[str]) -> None:
    """One says the repository decides what runs and the other says the operator does."""
    assert factory_run.main(["--agent", "qa-validation-engineer", "--derive", "--task", "x"]) == 1
    assert "contradict each other" in capsys.readouterr().err


def test_status_and_dry_run_still_launch_nothing_with_derive() -> None:
    """`ADR-0005` point 4: the gate is on launching, not on the command."""
    assert factory_run.main(["--agent", "qa-validation-engineer", "--status"]) == 0


# --- issue #229: a missing tool is not a quiet night ---------------------------------------------


def test_the_observation_is_injected_and_not_looked_up() -> None:
    """`gates.py` takes observations; `tools_missing` is where the world is actually asked."""
    assert orchestrator.tools_missing(which=lambda _: None) == orchestrator.REQUIRED_COMMANDS
    assert orchestrator.tools_missing(which=lambda _: "/usr/local/bin/x") == ()
    assert set(orchestrator.REQUIRED_COMMANDS) == {"git", "gh", "claude"}


def test_a_deriver_whose_command_vanishes_stops_rather_than_raising() -> None:
    """Second line of defence, for a tool that goes away between the gate and the call."""

    def gone(argv: Sequence[str], **_: Any) -> subprocess.CompletedProcess[str]:
        raise FileNotFoundError(2, "No such file or directory", argv[0])

    assert work.open_pull_requests(ROOT, runner=gone) == ()
    assert work.tonights_task(ROOT, "qa-validation-engineer", runner=gone) == work.NOTHING_TO_DO


def test_the_gates_are_asked_before_the_repository_is(monkeypatch: pytest.MonkeyPatch) -> None:
    """Order, not tidiness: a refused night must cost no API call and raise no traceback."""
    asked: list[str] = []

    def gated(**_: object) -> tuple[gates.Verdict, list[object]]:
        asked.append("gates")
        return gates.Verdict(("nope",)), []

    def derived(*_: object, **__: object) -> str:
        asked.append("repository")
        return work.NOTHING_TO_DO

    monkeypatch.setattr(orchestrator, "status", gated)
    monkeypatch.setattr(work, "tonights_task", derived)
    assert factory_run.main(["--agent", "qa-validation-engineer", "--derive"]) == 1
    assert asked == ["gates"], "the repository was asked although a gate had already refused"
