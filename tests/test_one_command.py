"""`neuroprofile baseline`, story `#225` of epic `#198` - **the one the slice missed**.

Nine stories built the pieces and none of them had an entry point, so three halves of already
merged requirements had never run: `RF-16`'s exit `2`, `RF-17`'s command, and `RF-1` part 3 as an
order of runs rather than a refusal nobody had called. They run here.

Nothing is executed on `DS-003`. Every figure below comes from the synthetic fixture, and a
figure computed on generated signal is a figure about generated signal.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from neuroprofile.cli import main as cli
from neuroprofile.data.baseline_output import CAVEATS, SCORES, SUMMARY
from neuroprofile.data.experiments import FLOOR_RUN, MODEL_RUN, agree, rows_of
from neuroprofile.domain.baseline_command import EXIT_OK, EXIT_UNUSABLE_INPUT, main
from neuroprofile.domain.features_command import main as features

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def written_table(
    two_readable_participants: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> Path:
    """`PRD-004`'s table, written by its own command, as `RF-15` requires it to be read.

    Two participants, because `C-1` cannot be claimed from one: `validation.py` refuses a split
    over a single unit, which is the rule working rather than an inconvenience.
    """
    manifest, root, _ = two_readable_participants
    processed = tmp_path / "processed"
    processed.mkdir()
    assert features([str(manifest), str(root), "--output", str(processed)]) == EXIT_OK
    return processed / "DS-003-features.csv"


def invoke(table: Path, *, out: Path, ledger: Path) -> int:
    return main([str(table), "--output", str(out), "--ledger", str(ledger)])


# --- the command runs, and RF-1 part 3 is an order of runs --------------------------------------


def test_the_command_writes_a_result(written_table: Path, tmp_path: Path) -> None:
    out, ledger = tmp_path / "out", tmp_path / "runs.csv"
    assert invoke(written_table, out=out, ledger=ledger) == EXIT_OK
    for name in (SCORES, CAVEATS, SUMMARY):
        assert (out / name).exists(), f"{name} was not written"


def test_the_ledger_opens_with_the_floor(written_table: Path, tmp_path: Path) -> None:
    """`RF-1` part 3 **as a run order**, which no story could exercise before this one.

    `#199` guarantees the commit order from git's history; `append` refuses a model row that would
    be first. This asserts the thing both exist for: that one invocation, on a clean ledger, puts
    the floor's row first. Without it the order would be the order these statements happen to be
    written in, which is the shape `RF-1` exists to refuse.
    """
    out, ledger = tmp_path / "out", tmp_path / "runs.csv"
    assert invoke(written_table, out=out, ledger=ledger) == EXIT_OK
    kinds = [row["kind"] for row in rows_of(ledger)]
    assert kinds == [FLOOR_RUN, MODEL_RUN], f"the ledger reads {kinds}"


def test_the_floors_row_names_the_commit_that_froze_the_constant(
    written_table: Path, tmp_path: Path
) -> None:
    out, ledger = tmp_path / "out", tmp_path / "runs.csv"
    assert invoke(written_table, out=out, ledger=ledger) == EXIT_OK
    first = rows_of(ledger)[0]
    assert len(first["frozen_floor_commit"]) == 40, first["frozen_floor_commit"]
    assert first["pipeline_commit"], "a run that cannot name its commit cannot be recorded"


# --- RF-18 and CA-8, by running it twice --------------------------------------------------------


def test_two_runs_agree_on_everything_but_the_clock(written_table: Path, tmp_path: Path) -> None:
    """`CA-8`, measured by **running the command twice**, not by simulating a second run."""
    first_out, second_out = tmp_path / "one", tmp_path / "two"
    ledger = tmp_path / "runs.csv"
    assert invoke(written_table, out=first_out, ledger=ledger) == EXIT_OK
    assert invoke(written_table, out=second_out, ledger=ledger) == EXIT_OK

    for name in (SCORES, CAVEATS, SUMMARY):
        assert (first_out / name).read_bytes() == (second_out / name).read_bytes(), (
            f"{name} differs between two runs, so CA-8 cannot hold"
        )

    rows = rows_of(ledger)
    assert agree(rows[:2], rows[2:]), "the two runs disagree on more than the clock"


def test_the_runtime_is_the_only_field_that_may_differ(written_table: Path, tmp_path: Path) -> None:
    """The exception `CA-8` is granted is one named field, and this says which."""
    ledger = tmp_path / "runs.csv"
    assert invoke(written_table, out=tmp_path / "one", ledger=ledger) == EXIT_OK
    assert invoke(written_table, out=tmp_path / "two", ledger=ledger) == EXIT_OK
    rows = rows_of(ledger)
    differing = {key for key in rows[0] if rows[0][key] != rows[2][key]} | {
        key for key in rows[1] if rows[1][key] != rows[3][key]
    }
    assert differing <= {"runtime_seconds"}, f"these fields also differ between runs: {differing}"


# --- RF-16's exit 2, which has been prose since #200 --------------------------------------------


def test_a_table_that_is_not_there_refuses_with_exit_two(tmp_path: Path) -> None:
    assert main([str(tmp_path / "absent.csv"), "--ledger", str(tmp_path / "runs.csv")]) == (
        EXIT_UNUSABLE_INPUT
    )


def test_a_tampered_table_refuses_with_exit_two(written_table: Path, tmp_path: Path) -> None:
    """`RF-15`: read only after the digest matches. A changed byte is a different table."""
    written_table.write_text(
        written_table.read_text(encoding="utf-8").replace("channel", "channeI", 1), encoding="utf-8"
    )
    assert invoke(written_table, out=tmp_path / "out", ledger=tmp_path / "runs.csv") == (
        EXIT_UNUSABLE_INPUT
    )


def test_the_caveats_being_absent_refuses_rather_than_reporting_without_them(
    written_table: Path, tmp_path: Path
) -> None:
    """`RF-11`: a result whose caveats were not found would travel without them."""
    beside = written_table.with_name("DS-003-features-caveats.csv")
    beside.unlink()
    assert invoke(written_table, out=tmp_path / "out", ledger=tmp_path / "runs.csv") == (
        EXIT_UNUSABLE_INPUT
    )


def test_a_refusal_writes_no_result(written_table: Path, tmp_path: Path) -> None:
    """`RF-16`: *it refuses rather than producing a plausible number* - and leaves none behind."""
    out = tmp_path / "out"
    written_table.write_text("participant,trial\nsub-001,1\n", encoding="utf-8")
    assert invoke(written_table, out=out, ledger=tmp_path / "runs.csv") == EXIT_UNUSABLE_INPUT
    assert not (out / SUMMARY).exists(), "a refused run left a result behind"


def test_the_refusal_says_why(written_table: Path, tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    """A denial without a reason is just a retry, which is this repository's own phrase."""
    (written_table.parent / "DS-003-features-caveats.csv").unlink()
    invoke(written_table, out=tmp_path / "out", ledger=tmp_path / "runs.csv")
    printed = capsys.readouterr().out
    assert "caveats" in printed.lower(), printed


# --- what the result carries --------------------------------------------------------------------


def test_the_result_carries_its_three_floors(written_table: Path, tmp_path: Path) -> None:
    out, ledger = tmp_path / "out", tmp_path / "runs.csv"
    assert invoke(written_table, out=out, ledger=ledger) == EXIT_OK
    stated = json.loads((out / SUMMARY).read_text(encoding="utf-8"))
    for key in ("floor_1_1_figure", "floor_1_2_figure", "floor_2_figure", "floor_3_figure"):
        assert key in stated, f"the result does not carry {key}"
    assert "floor_4_figure" not in stated
    assert not any("mean" in key for key in stated), "Q-005 forbids the bare mean"


def test_the_caveats_travel_with_the_result(written_table: Path, tmp_path: Path) -> None:
    out, ledger = tmp_path / "out", tmp_path / "runs.csv"
    assert invoke(written_table, out=out, ledger=ledger) == EXIT_OK
    with (out / CAVEATS).open(encoding="utf-8", newline="") as handle:
        scopes = {row["scope"] for row in csv.DictReader(handle)}
    assert scopes == {"inherited", "rejection", "may-not-claim"}, scopes


def test_the_command_is_reachable_as_neuroprofile_baseline(
    written_table: Path, tmp_path: Path
) -> None:
    """Registered in `COMMANDS`, or it is not a command a person can type."""
    assert (
        cli(
            [
                "baseline",
                str(written_table),
                "--output",
                str(tmp_path / "out"),
                "--ledger",
                str(tmp_path / "runs.csv"),
            ]
        )
        == EXIT_OK
    )
