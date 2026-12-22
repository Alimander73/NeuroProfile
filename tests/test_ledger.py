"""The ledger refuses incomplete rows, and that refusal is the point.

ADR-0004, point 8: no metric is reported without the run that produced it. A row missing its cost
or its outcome is exactly the row somebody would later quote as evidence, so `append` raises
instead of writing what it has.

ADR-0005, point 3 adds one field to that list and one reason for it: every row records the machine
it ran on, because the one-launching-machine gate is only as strong as the orchestrator being the
only launcher, so a violation has to be visible after the fact as well as refused before it.

Issue #101 adds the eleventh for the same kind of reason: every row records how many tool calls the
guard refused. `ADR-0004`'s "What to watch" says a guard with no proof that it refuses is
decoration, and until that field existed no row could say whether anything had been refused at all
- the only place a refusal survived was `ops/traces/`, which `.gitignore` excludes on purpose.
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from factory import ledger  # noqa: E402 - the factory is not an installed package

WHEN = datetime(2026, 12, 8, 2, 30, tzinfo=UTC)
ROW = {
    "run_id": "r-0001",
    "agent": "researcher",
    "task": "Q-001",
    "branch": "agent/researcher/r-0001",
    "started": "2026-12-08T02:30:00Z",
    "finished": "2026-12-08T02:41:00Z",
    "outcome": "finished",
    "turns": 18,
    "usd": 0.42,
    "host": "MacBook-Pro-de-Vincenzo-2.local",
    "denials": 0,
    "commits": 1,
}


def test_the_row_lands_in_the_month_it_belongs_to(tmp_path: Path) -> None:
    path = ledger.append(ROW, root=tmp_path, when=WHEN)
    assert path == tmp_path / "ops" / "runs" / "2026-12.jsonl"
    assert json.loads(path.read_text(encoding="utf-8").strip()) == ROW


def test_a_second_row_is_appended_not_substituted(tmp_path: Path) -> None:
    """Append-only is the property that makes the ledger evidence rather than a status file."""
    ledger.append(ROW, root=tmp_path, when=WHEN)
    ledger.append({**ROW, "run_id": "r-0002"}, root=tmp_path, when=WHEN)
    lines = (tmp_path / "ops" / "runs" / "2026-12.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["run_id"] for line in lines] == ["r-0001", "r-0002"]


def test_the_lines_end_with_a_newline_on_every_platform(tmp_path: Path) -> None:
    """ADR-0002, point 2: the ledger has to read identically on Windows and macOS."""
    path = ledger.append(ROW, root=tmp_path, when=WHEN)
    assert path.read_bytes().endswith(b"}\n")
    assert b"\r" not in path.read_bytes()


@pytest.mark.parametrize("missing", sorted(ledger.REQUIRED))
def test_an_incomplete_row_is_refused(tmp_path: Path, missing: str) -> None:
    """Positive control, once per required field: nothing partial reaches the file."""
    row = {key: value for key, value in ROW.items() if key != missing}
    with pytest.raises(ValueError, match=missing):
        ledger.append(row, root=tmp_path, when=WHEN)
    assert not (tmp_path / "ops").exists(), "a refused row still created the file"


def test_a_row_says_which_machine_it_ran_on() -> None:
    """ADR-0005, point 3. Without this field the ledger cannot answer the one question the
    one-launching-machine decision leaves open: whether a run came from the declared machine.

    The refusal itself is covered by the parametrised control above, which is parametrised over
    `REQUIRED` and therefore starts asserting this field the moment it joins the tuple.
    """
    assert "host" in ledger.REQUIRED


def test_a_row_says_whether_anything_was_refused() -> None:
    """Issue #101. A run whose row cannot say that it was refused nothing is a run nobody can tell
    apart from a run that was never checked.

    Zero is a claim and absence is not, which is why this is a required field and not one that
    appears only when it is non-zero. The refusal of a row without it is covered by the
    parametrised control above, which reads `REQUIRED` and therefore starts asserting this field
    the moment it joins the tuple.
    """
    assert "denials" in ledger.REQUIRED


def test_a_row_says_how_much_work_survived_the_run() -> None:
    """Issue `#106`, found by the fire drill of 2026-12-22.

    The drill's agent wrote its logbook entry, nobody committed it, and `close_workspace` removed
    the worktree with the file inside: the branch carried no commits and the row could not say so.
    A run that produced nothing and a run whose work was thrown away read the same, and `#105` had
    to recover the file from a transcript the repository does not version.

    Zero is a claim here too - the run produced nothing - and absence is not. The refusal of a row
    without this key is covered by the parametrised control above, which reads `REQUIRED`.
    """
    assert "commits" in ledger.REQUIRED


def test_an_unknown_outcome_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="unknown outcome"):
        ledger.append({**ROW, "outcome": "probably fine"}, root=tmp_path, when=WHEN)


def test_a_complete_row_is_accepted(tmp_path: Path) -> None:
    """Negative control: a writer that refused everything would pass every test above."""
    assert ledger.append(ROW, root=tmp_path, when=WHEN).exists()
