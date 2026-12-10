"""The strict reader for BIDS' tab-separated tables, and each thing it refuses.

Story #29 of PRD-001. Shared with story #30.

Every fixture is a string. Nothing reads a dataset, nothing reaches the network, and the two tests
that touch disk write into `tmp_path`.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from neuroprofile.data.tsv import NOT_APPLICABLE, TableError, parse_table, read_table

HEADER = "participant_id\tage\tsex\n"
BODY = "sub-001\t24\tM\nsub-003\t31\tF\n"


def refused(text: str) -> tuple[str, ...]:
    with pytest.raises(TableError) as raised:
        parse_table(text, source="<test>")
    return raised.value.problems


def mentioning(problems: tuple[str, ...], needle: str) -> bool:
    return any(needle in problem for problem in problems)


# --- the passing case ----------------------------------------------------------------------


def test_a_well_formed_table_parses() -> None:
    table = parse_table(HEADER + BODY, source="<test>")
    assert table.columns == ("participant_id", "age", "sex")
    assert len(table) == 2
    assert table.column("participant_id") == ("sub-001", "sub-003")
    assert [row.number for row in table] == [2, 3]


def test_nothing_is_coerced() -> None:
    """`difficulty_range` holds values like `0.6-1.5`; a reader that guesses types breaks on it."""
    table = parse_table("q\n0.6-1.5\n24\n", source="<test>")
    assert table.column("q") == ("0.6-1.5", "24")


def test_n_a_becomes_none_and_the_raw_value_is_not_kept() -> None:
    table = parse_table(f"participant_id\tage\nsub-001\t{NOT_APPLICABLE}\n", source="<test>")
    assert table.rows[0].get("age") is None


def test_a_trailing_newline_is_not_a_row() -> None:
    assert len(parse_table(HEADER + BODY, source="<test>")) == 2


def test_require_returns_a_present_value() -> None:
    table = parse_table(HEADER + BODY, source="<test>")
    assert table.rows[0].require("age") == "24"


# --- what it refuses -----------------------------------------------------------------------


def test_a_ragged_row_is_refused() -> None:
    """Read leniently, a short row shifts every value after the gap into the wrong column."""
    problems = refused(HEADER + "sub-001\t24\nsub-003\t31\tF\n")
    assert mentioning(problems, "2 field(s) against 3 column(s)")
    assert mentioning(problems, "shifts every value")


def test_a_longer_row_is_refused_too() -> None:
    assert mentioning(refused(HEADER + "sub-001\t24\tM\textra\n"), "4 field(s) against 3")


def test_an_empty_field_is_refused_because_bids_spells_absence_n_a() -> None:
    assert mentioning(refused(HEADER + "sub-001\t\tM\n"), "the field is empty")


def test_a_blank_line_between_records_is_refused() -> None:
    assert mentioning(refused(HEADER + "sub-001\t24\tM\n\nsub-003\t31\tF\n"), "is blank")


def test_a_repeated_column_name_is_refused() -> None:
    assert mentioning(refused("age\tage\n24\t31\n"), "cannot be addressed")


def test_an_unnamed_column_is_refused() -> None:
    assert mentioning(refused("participant_id\t\nsub-001\tx\n"), "has no name")


def test_a_header_with_no_records_is_refused() -> None:
    assert mentioning(refused(HEADER), "a header and no records")


def test_an_empty_file_is_refused() -> None:
    assert mentioning(refused(""), "the file is empty")


def test_every_problem_is_reported_not_only_the_first() -> None:
    problems = refused(HEADER + "sub-001\t24\nsub-003\t31\tF\textra\n")
    assert len(problems) >= 2, problems


def test_the_error_names_its_source() -> None:
    with pytest.raises(TableError, match="participants.tsv"):
        parse_table("", source="participants.tsv")


# --- the accessors, and their refusals ----------------------------------------------------


def test_asking_for_a_column_that_is_not_there_raises() -> None:
    table = parse_table(HEADER + BODY, source="<test>")
    with pytest.raises(KeyError, match="handedness"):
        table.column("handedness")
    assert table.has("age") and not table.has("handedness")


def test_asking_a_row_for_a_column_that_is_not_there_raises() -> None:
    table = parse_table(HEADER + BODY, source="<test>")
    with pytest.raises(KeyError, match="handedness"):
        table.rows[0].get("handedness")


def test_require_refuses_an_n_a_where_the_row_depends_on_it() -> None:
    table = parse_table(f"participant_id\tage\nsub-001\t{NOT_APPLICABLE}\n", source="<test>")
    with pytest.raises(TableError, match="required"):
        table.rows[0].require("age")


# --- the one filesystem touch --------------------------------------------------------------


def test_read_table_reads_a_file(tmp_path: Path) -> None:
    path = tmp_path / "participants.tsv"
    path.write_text(HEADER + BODY, encoding="utf-8")
    assert read_table(path).column("sex") == ("M", "F")


def test_read_table_names_the_file_in_its_problems(tmp_path: Path) -> None:
    path = tmp_path / "participants.tsv"
    path.write_text(HEADER + "sub-001\t24\n", encoding="utf-8")
    with pytest.raises(TableError, match="participants.tsv"):
        read_table(path)
