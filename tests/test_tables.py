"""A table reaches a file, or nothing does — and never without the file beside it.

Story `#140` of `PRD-004`: requirements `RF-4`, `RF-5` and `RF-9`, criteria `CA-2` and `CA-3`.
Story `#141`: `RF-6` and `CA-4`, which is why every test here now writes **two** files. The
single-file writer went with it: the command writes a pair, and a test exercising a path the
command no longer takes is a test of nothing.

Every assertion here reads the **written file**. Checking the rows before they are handed to the
writer would prove that two copies of one mapping agree, which is not the claim `CA-3` makes: it
says *checked over the written file and not over the objects that produced it*.

Nothing here reads a dataset and nothing reaches the network. Every byte is written into
`tmp_path`.
"""

from __future__ import annotations

import csv
import hashlib
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

import pytest
import yaml

from neuroprofile.data import tables
from neuroprofile.data.tables import (
    PROCESSED,
    Draft,
    TableError,
    Written,
    beside_for,
    destination_for,
    write_both,
)

COLUMNS = ("participant", "trial", "band", "region")
REQUIRED = ("participant", "trial")
ASIDE = ("scope", "key", "value")
TOOL = "neuroprofile features"
ASIDE_ROWS: tuple[dict[str, str], ...] = ({"scope": "dataset", "key": "unit", "value": "V**2"},)


def rows_in(path: Path) -> list[dict[str, str]]:
    """The file as a reader of it would see it."""
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def aside(destination: Path, rows: Iterable[Mapping[str, str]] = ASIDE_ROWS) -> Draft:
    """A stand-in for what the command puts beside the table, with nothing of `signal/` in it."""
    return Draft(rows=rows, columns=ASIDE, destination=beside_for(destination), required=ASIDE)


def write(
    rows: Iterable[Mapping[str, str]],
    columns: Sequence[str],
    destination: Path,
    required: Sequence[str] = (),
    beside: Iterable[Mapping[str, str]] = ASIDE_ROWS,
) -> Written:
    """The pair, as the command writes it: the table, and the file beside it."""
    return write_both(
        Draft(rows=rows, columns=columns, destination=destination, required=required),
        lambda: aside(destination, beside),
        TOOL,
    )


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
    write(
        [{"participant": "sub-001", "trial": "1", "band": "delta", "region": ""}], COLUMNS, target
    )
    with target.open(encoding="utf-8") as handle:
        assert handle.readline().strip() == ",".join(COLUMNS)


def test_a_value_is_written_as_it_was_given(tmp_path: Path) -> None:
    """Nothing is rounded, reformatted or re-spelled on the way to the file."""
    awkward = '[1, 4) = 1,500 samples "quoted" and, comma\'d'
    target = tmp_path / "t.csv"
    write([{"participant": "sub-001", "trial": awkward, "band": "", "region": ""}], COLUMNS, target)
    assert rows_in(target)[0]["trial"] == awkward


def test_a_row_may_leave_a_column_empty_when_it_is_not_required(tmp_path: Path) -> None:
    """Found on the real copy at row 95: a region row states no channel, and that is not a fault."""
    target = tmp_path / "t.csv"
    written = write(
        [
            {"participant": "sub-001", "trial": "1", "band": "delta", "region": ""},
            {"participant": "sub-001", "trial": "1", "band": "", "region": "frontal"},
        ],
        COLUMNS,
        target,
        required=REQUIRED,
    )
    assert written.table == 2
    assert [row["region"] for row in rows_in(target)] == ["", "frontal"]


# --- RF-5: a row that cannot declare a provenance field is not written ---------------------


def test_a_row_that_cannot_state_a_required_field_is_refused(tmp_path: Path) -> None:
    """`RF-5`, and the refusal names the field rather than saying the row is bad."""
    with pytest.raises(TableError) as refused:
        write(
            [{"participant": "", "trial": "1", "band": "delta", "region": ""}],
            COLUMNS,
            tmp_path / "t.csv",
            required=REQUIRED,
        )
    assert "participant" in str(refused.value)


def test_a_field_of_only_whitespace_is_not_a_field(tmp_path: Path) -> None:
    """A space is not a declaration, and a table full of them would pass a presence check."""
    with pytest.raises(TableError):
        write(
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
        write(rows, COLUMNS, target, required=REQUIRED)
    assert not target.exists(), "the destination was written despite a row being refused"
    assert list(tmp_path.iterdir()) == [], (
        f"a partial file was left behind: {list(tmp_path.iterdir())}"
    )


def test_an_earlier_table_survives_a_failed_run(tmp_path: Path) -> None:
    """The destination is left as it was found, which is what the rename-at-the-end buys."""
    target = tmp_path / "t.csv"
    write([{"participant": "sub-001", "trial": "1", "band": "", "region": ""}], COLUMNS, target)
    before = target.read_bytes()
    with pytest.raises(TableError):
        write(
            [{"participant": "", "trial": "2", "band": "", "region": ""}],
            COLUMNS,
            target,
            required=REQUIRED,
        )
    assert target.read_bytes() == before, "a failed run damaged the table that was already there"


def test_a_row_carrying_an_unknown_column_is_refused(tmp_path: Path) -> None:
    """A key nobody asked for is a row from somewhere else, not a column to invent."""
    with pytest.raises(TableError) as refused:
        write(
            [{"participant": "sub-001", "trial": "1", "band": "", "region": "", "surprise": "x"}],
            COLUMNS,
            tmp_path / "t.csv",
            required=REQUIRED,
        )
    assert "surprise" in str(refused.value)


def test_a_required_column_that_is_not_a_column_is_refused(tmp_path: Path) -> None:
    """Asking for a field the table has no column for would silently require nothing."""
    with pytest.raises(TableError):
        write(
            [{"participant": "sub-001"}], ("participant",), tmp_path / "t.csv", required=("trial",)
        )


def test_a_table_with_no_columns_states_nothing(tmp_path: Path) -> None:
    with pytest.raises(TableError):
        write([], (), tmp_path / "t.csv")


# --- the file is the same on both platforms ------------------------------------------------


def test_the_line_ending_does_not_depend_on_the_platform(tmp_path: Path) -> None:
    """`RNF-1`. `csv` writes `\\r\\n` by default, so two platforms would disagree byte for byte."""
    target = tmp_path / "t.csv"
    write([{"participant": "sub-001", "trial": "1", "band": "", "region": ""}], COLUMNS, target)
    assert b"\r\n" not in target.read_bytes()


# --- RF-6: two files, written together or neither ------------------------------------------


def test_the_file_beside_the_table_is_named_after_it_and_sits_with_it(tmp_path: Path) -> None:
    """`RF-6`: *beside it*. Derived from the table's path, so the two cannot be separated."""
    table = destination_for("DS-003", str(tmp_path))
    caveats = beside_for(table)
    assert caveats.parent == table.parent
    assert caveats.stem.startswith(table.stem)
    assert caveats != table


def test_both_files_are_written_and_both_are_counted(tmp_path: Path) -> None:
    target = tmp_path / "t.csv"
    written = write(
        [{"participant": "sub-001", "trial": "1", "band": "delta", "region": ""}],
        COLUMNS,
        target,
        required=REQUIRED,
    )
    assert (written.table, written.beside) == (1, 1)
    assert target.exists() and beside_for(target).exists()
    assert rows_in(beside_for(target))[0]["value"] == "V**2"


def test_neither_file_is_written_when_the_one_beside_the_table_is_refused(
    tmp_path: Path,
) -> None:
    """`CA-4`. The table's own rows are faultless; the file beside it cannot be written.

    This is the failure `RF-6` is about, and the ordering that makes it a failure at all: a writer
    that finished the table before looking at the caveats would leave exactly the artifact the
    requirement forbids — a figure on disk that cannot say what it may not claim.
    """
    target = tmp_path / "t.csv"
    with pytest.raises(TableError):
        write(
            [{"participant": "sub-001", "trial": "1", "band": "delta", "region": ""}],
            COLUMNS,
            target,
            required=REQUIRED,
            beside=[{"scope": "dataset", "key": "", "value": "V**2"}],
        )
    assert not target.exists(), "the table was written without the file beside it"
    assert list(tmp_path.iterdir()) == [], (
        f"something was left behind: {sorted(p.name for p in tmp_path.iterdir())}"
    )


def test_an_earlier_pair_survives_a_run_that_could_not_write_the_second_file(
    tmp_path: Path,
) -> None:
    """A failed run leaves the pair that was there, whole and still agreeing with each other."""
    target = tmp_path / "t.csv"
    write(
        [{"participant": "sub-001", "trial": "1", "band": "delta", "region": ""}], COLUMNS, target
    )
    before = (target.read_bytes(), beside_for(target).read_bytes())
    with pytest.raises(TableError):
        write(
            [{"participant": "sub-002", "trial": "2", "band": "alpha", "region": ""}],
            COLUMNS,
            target,
            beside=[{"scope": "", "key": "unit", "value": "V**2"}],
        )
    assert (target.read_bytes(), beside_for(target).read_bytes()) == before


def test_the_table_is_not_in_place_while_the_file_beside_it_is_being_built(
    tmp_path: Path,
) -> None:
    """The second draft is asked for only once the rows have streamed, and before anything lands.

    Asserted from inside the callable, which is the only place the intermediate state exists.
    """
    target = tmp_path / "t.csv"
    seen: list[bool] = []

    def beside() -> Draft:
        seen.append(target.exists())
        return aside(target)

    write_both(
        Draft(rows=[{"participant": "sub-001"}], columns=("participant",), destination=target),
        beside,
        TOOL,
    )
    assert seen == [False], "the table was already in place when its caveats were asked for"
    assert target.exists()


# --- RF-7 and RF-13: what was written can be checked, and twice gives the same bytes -------


def document_in(path: Path) -> dict[str, object]:
    """The digests as a reader with a YAML parser sees them — the manifests' own parser."""
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def pair(tmp_path: Path, participant: str = "sub-001") -> Written:
    """One run of the writer, into a directory of its own."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    return write(
        [{"participant": participant, "trial": "1", "band": "delta", "region": ""}],
        COLUMNS,
        tmp_path / "DS-003-features.csv",
        required=REQUIRED,
    )


def test_every_file_written_is_accompanied_by_its_sha256(tmp_path: Path) -> None:
    """`RF-7`. Recomputed here with `hashlib` rather than with the function under test."""
    written = pair(tmp_path)
    recorded = {entry.path: entry.sha256 for entry in written.digests}
    assert set(recorded) == {"DS-003-features.csv", "DS-003-features-caveats.csv"}
    for name, stated in recorded.items():
        assert stated == hashlib.sha256((tmp_path / name).read_bytes()).hexdigest(), (
            f"the digest recorded for {name} is not the digest of {name}"
        )


def test_the_digests_are_written_in_the_shape_the_manifest_uses(tmp_path: Path) -> None:
    """`RF-7`: *in the same shape the manifest uses for the data it describes*."""
    written = pair(tmp_path)
    document = document_in(written.manifest)
    files = document["files"]
    assert isinstance(files, list)
    for entry in files:
        assert list(entry) == ["path", "bytes", "sha256"]
    assert list(document) == ["files", "integrity"]


def test_the_bytes_recorded_are_the_bytes_the_file_has(tmp_path: Path) -> None:
    """Counted while hashing, so a file whose length the digests got wrong is a failure here."""
    written = pair(tmp_path)
    for entry in written.digests:
        assert entry.bytes == (tmp_path / entry.path).stat().st_size
    assert document_in(written.manifest)["integrity"] == {
        "tool": TOOL,
        "total_bytes": sum(entry.bytes for entry in written.digests),
    }


def test_nothing_dated_reaches_the_digests(tmp_path: Path) -> None:
    """`RF-13`. A manifest records when a person hashed it; a date is not an input of this.

    Asserted as *these keys and no others* rather than as *no key called `hashed`*: a timestamp
    under any name fails this, and a reader who adds one has to come here and say so.
    """
    written = pair(tmp_path)
    document = document_in(written.manifest)
    integrity = document["integrity"]
    assert isinstance(integrity, dict)
    assert sorted(integrity) == ["tool", "total_bytes"]


def test_the_digests_are_in_the_order_the_files_were_written(tmp_path: Path) -> None:
    """`RF-13`: *stated, not incidental*. The table, then the file beside it."""
    written = pair(tmp_path)
    assert [entry.path for entry in written.digests] == [
        "DS-003-features.csv",
        "DS-003-features-caveats.csv",
    ]


def test_two_runs_over_the_same_rows_give_byte_identical_files(tmp_path: Path) -> None:
    """`CA-5`, and comparing bytes is the only way this can fail for the right reason.

    A test comparing parsed contents would pass while the files differed in ordering, spacing or
    line endings — and line endings are where `RNF-1`'s two platforms bite.
    """
    first = pair(tmp_path / "first")
    second = pair(tmp_path / "second")
    for one, other in zip(
        [first.manifest, *(tmp_path / "first" / e.path for e in first.digests)],
        [second.manifest, *(tmp_path / "second" / e.path for e in second.digests)],
        strict=True,
    ):
        assert one.read_bytes() == other.read_bytes(), f"{one.name} differs between two runs"
    assert first.digests == second.digests


def test_a_run_over_different_rows_does_not_give_the_same_bytes(tmp_path: Path) -> None:
    """The positive control: a test that passed whatever was written would pass above too."""
    first = pair(tmp_path / "first")
    other = pair(tmp_path / "other", participant="sub-002")
    assert first.digests != other.digests


def test_the_line_ending_of_the_digests_does_not_depend_on_the_platform(tmp_path: Path) -> None:
    """`RNF-1`. Text written through `open` would grow `\\r\\n` on Windows and break `CA-5`."""
    assert b"\r\n" not in pair(tmp_path).manifest.read_bytes()


def test_no_file_survives_a_run_whose_digests_cannot_be_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`RF-6` covers all three: the table and its caveats are complete and still land nowhere."""

    def refuse(digests: object, tool: str) -> str:
        raise OSError("the digests could not be written")

    monkeypatch.setattr(tables, "_digests_document", refuse)
    with pytest.raises(OSError, match="digests"):
        pair(tmp_path)
    assert sorted(path.name for path in tmp_path.iterdir()) == []
