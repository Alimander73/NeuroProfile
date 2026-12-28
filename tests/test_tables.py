"""A table reaches a file, or nothing does.

Story `#140` of `PRD-004`: requirements `RF-4`, `RF-5` and `RF-9`, criteria `CA-2` and `CA-3`.

Every assertion here reads the **written file**. Checking the rows before they are handed to the
writer would prove that two copies of one mapping agree, which is not the claim `CA-3` makes: it
says *checked over the written file and not over the objects that produced it*.

Nothing here reads a dataset and nothing reaches the network. Every byte is written into
`tmp_path`.
"""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from neuroprofile.data.tables import PROCESSED, TableError, destination_for, write_table

COLUMNS = ("participant", "trial", "band", "region")
REQUIRED = ("participant", "trial")


def rows_in(path: Path) -> list[dict[str, str]]:
    """The file as a reader of it would see it."""
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


# --- RF-9: where a derived table goes ------------------------------------------------------


def test_the_destination_is_derived_from_the_dataset_and_sits_under_processed() -> None:
    """`RF-9`. `.gitignore` already holds `data/processed/`, so the table cannot reach Git."""
    destination = destination_for("DS-003")
    assert destination.parent == PROCESSED
    assert "DS-003" in destination.name


def test_two_datasets_cannot_overwrite_one_another() -> None:
    """The name carries the dataset, so running the command twice is not a silent loss."""
    assert destination_for("DS-003") != destination_for("DS-004")


def test_output_overrides_the_directory_and_keeps_the_name(tmp_path: Path) -> None:
    """`--output` arrives as a string, so that no layer above `data/` builds a path."""
    chosen = destination_for("DS-003", str(tmp_path))
    assert chosen.parent == tmp_path
    assert chosen.name == destination_for("DS-003").name


# --- RF-4: the row is what it declares, written without reinterpretation -------------------


def test_the_columns_are_the_ones_given_and_in_that_order(tmp_path: Path) -> None:
    """`RF-4`: the order is the mapping's, not alphabetical and not whatever `csv` prefers."""
    target = tmp_path / "t.csv"
    write_table(
        [{"participant": "sub-001", "trial": "1", "band": "delta", "region": ""}], COLUMNS, target
    )
    with target.open(encoding="utf-8") as handle:
        assert handle.readline().strip() == ",".join(COLUMNS)


def test_a_value_is_written_as_it_was_given(tmp_path: Path) -> None:
    """Nothing is rounded, reformatted or re-spelled on the way to the file."""
    awkward = '[1, 4) = 1,500 samples "quoted" and, comma\'d'
    target = tmp_path / "t.csv"
    write_table(
        [{"participant": "sub-001", "trial": awkward, "band": "", "region": ""}], COLUMNS, target
    )
    assert rows_in(target)[0]["trial"] == awkward


def test_a_row_may_leave_a_column_empty_when_it_is_not_required(tmp_path: Path) -> None:
    """Found on the real copy at row 95: a region row states no channel, and that is not a fault."""
    target = tmp_path / "t.csv"
    written = write_table(
        [
            {"participant": "sub-001", "trial": "1", "band": "delta", "region": ""},
            {"participant": "sub-001", "trial": "1", "band": "", "region": "frontal"},
        ],
        COLUMNS,
        target,
        required=REQUIRED,
    )
    assert written == 2
    assert [row["region"] for row in rows_in(target)] == ["", "frontal"]


# --- RF-5: a row that cannot declare a provenance field is not written ---------------------


def test_a_row_that_cannot_state_a_required_field_is_refused(tmp_path: Path) -> None:
    """`RF-5`, and the refusal names the field rather than saying the row is bad."""
    with pytest.raises(TableError) as refused:
        write_table(
            [{"participant": "", "trial": "1", "band": "delta", "region": ""}],
            COLUMNS,
            tmp_path / "t.csv",
            required=REQUIRED,
        )
    assert "participant" in str(refused.value)


def test_a_field_of_only_whitespace_is_not_a_field(tmp_path: Path) -> None:
    """A space is not a declaration, and a table full of them would pass a presence check."""
    with pytest.raises(TableError):
        write_table(
            [{"participant": "   ", "trial": "1", "band": "", "region": ""}],
            COLUMNS,
            tmp_path / "t.csv",
            required=REQUIRED,
        )


def test_nothing_is_written_when_the_broken_row_is_the_last(tmp_path: Path) -> None:
    """`RF-5` says *writes nothing*, and the hard case is a failure after a thousand good rows."""
    target = tmp_path / "t.csv"
    rows = [
        {"participant": "sub-001", "trial": str(n), "band": "", "region": ""} for n in range(1000)
    ]
    rows.append({"participant": "", "trial": "1000", "band": "", "region": ""})
    with pytest.raises(TableError):
        write_table(rows, COLUMNS, target, required=REQUIRED)
    assert not target.exists(), "the destination was written despite a row being refused"
    assert list(tmp_path.iterdir()) == [], (
        f"a partial file was left behind: {list(tmp_path.iterdir())}"
    )


def test_an_earlier_table_survives_a_failed_run(tmp_path: Path) -> None:
    """The destination is left as it was found, which is what the rename-at-the-end buys."""
    target = tmp_path / "t.csv"
    write_table(
        [{"participant": "sub-001", "trial": "1", "band": "", "region": ""}], COLUMNS, target
    )
    before = target.read_bytes()
    with pytest.raises(TableError):
        write_table(
            [{"participant": "", "trial": "2", "band": "", "region": ""}],
            COLUMNS,
            target,
            required=REQUIRED,
        )
    assert target.read_bytes() == before, "a failed run damaged the table that was already there"


def test_a_row_carrying_an_unknown_column_is_refused(tmp_path: Path) -> None:
    """A key nobody asked for is a row from somewhere else, not a column to invent."""
    with pytest.raises(TableError) as refused:
        write_table(
            [{"participant": "sub-001", "trial": "1", "band": "", "region": "", "surprise": "x"}],
            COLUMNS,
            tmp_path / "t.csv",
            required=REQUIRED,
        )
    assert "surprise" in str(refused.value)


def test_a_required_column_that_is_not_a_column_is_refused(tmp_path: Path) -> None:
    """Asking for a field the table has no column for would silently require nothing."""
    with pytest.raises(TableError):
        write_table(
            [{"participant": "sub-001"}], ("participant",), tmp_path / "t.csv", required=("trial",)
        )


def test_a_table_with_no_columns_states_nothing(tmp_path: Path) -> None:
    with pytest.raises(TableError):
        write_table([], (), tmp_path / "t.csv")


# --- the file is the same on both platforms ------------------------------------------------


def test_the_line_ending_does_not_depend_on_the_platform(tmp_path: Path) -> None:
    """`RNF-1`. `csv` writes `\\r\\n` by default, so two platforms would disagree byte for byte."""
    target = tmp_path / "t.csv"
    write_table(
        [{"participant": "sub-001", "trial": "1", "band": "", "region": ""}], COLUMNS, target
    )
    assert b"\r\n" not in target.read_bytes()
