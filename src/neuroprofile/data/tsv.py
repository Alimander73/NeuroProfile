"""A strict reader for the tab-separated tables BIDS puts beside a recording.

`participants.tsv`, `channels.tsv`, `*_events.tsv`: the same shape every time — a header row, one
record per line, tabs between fields, and `n/a` where a value is absent. BIDS says so, so this
module does not negotiate.

It is strict in three places, and each of them is a defect this project has already met in a
different form:

- **A ragged row is an error.** A row with fewer fields than the header, read leniently, shifts
  every value after the gap into the wrong column. Nothing fails; the numbers are just wrong.
- **`n/a` is `None`, and an empty field is an error.** BIDS has a spelling for "no value", so a
  blank is not that spelling — it is a file somebody edited.
- **Nothing is coerced.** Every field comes back as the string it was. A reader that guesses
  integers is a reader that turns `0.6-1.5` into something or refuses it, and `difficulty_range`
  values look exactly like that.

Shared by stories `#29` and `#30`, which read three of these tables between them.
"""

from __future__ import annotations

import csv
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

__all__ = ["NOT_APPLICABLE", "Row", "Table", "TableError", "parse_table", "read_table"]

NOT_APPLICABLE = "n/a"
"""BIDS' spelling for an absent value. An empty field is not this, and is refused."""


class TableError(ValueError):
    """A tab-separated table is not shaped the way BIDS says it is."""

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source} is not a usable BIDS table:\n{listing}")


@dataclass(frozen=True, slots=True)
class Row:
    """One record. `number` is the line in the file, so a problem can be pointed at."""

    number: int
    fields: Mapping[str, str | None]

    def get(self, column: str) -> str | None:
        """The value, or `None` where the file said `n/a`. Raises if the column is not there."""
        if column not in self.fields:
            raise KeyError(f"line {self.number} has no column {column!r}")
        return self.fields[column]

    def require(self, column: str) -> str:
        """The value, refusing `n/a`. For a column whose absence makes the row meaningless."""
        value = self.get(column)
        if value is None:
            raise TableError(f"line {self.number}", [f"{column} is n/a, and it is required"])
        return value


@dataclass(frozen=True, slots=True)
class Table:
    """A validated table: its columns in file order, and its rows."""

    source: str
    columns: tuple[str, ...]
    rows: tuple[Row, ...]

    def __iter__(self) -> Iterator[Row]:
        return iter(self.rows)

    def __len__(self) -> int:
        return len(self.rows)

    def has(self, column: str) -> bool:
        return column in self.columns

    def column(self, name: str) -> tuple[str | None, ...]:
        """One column's values, in file order."""
        if name not in self.columns:
            raise KeyError(f"{self.source} has no column {name!r}; it has {list(self.columns)}")
        return tuple(row.fields[name] for row in self.rows)


def read_table(path: Path) -> Table:
    """The table at `path`, validated. Raises `TableError` listing every problem."""
    return parse_table(path.read_text(encoding="utf-8"), source=path.as_posix())


def parse_table(text: str, *, source: str) -> Table:
    """Validate a tab-separated document and build it. Raises `TableError` with every problem."""
    problems: list[str] = []
    lines = list(csv.reader(text.splitlines(), delimiter="\t"))
    if not lines:
        raise TableError(source, ["the file is empty"])

    header = tuple(lines[0])
    if not header or header == ("",):
        problems.append("the header row is empty")
    for index, column in enumerate(header):
        if not column.strip():
            problems.append(f"column {index + 1} of the header has no name")
    duplicates = sorted({c for c in header if header.count(c) > 1})
    if duplicates:
        problems.append(f"the header repeats {duplicates}, so a column cannot be addressed")

    rows: list[Row] = []
    for offset, fields in enumerate(lines[1:], start=2):
        if not fields or fields == [""]:
            # A trailing newline is normal and is not a row; a blank line between records is a
            # file somebody edited, and the line number says which.
            problems.append(f"line {offset} is blank")
            continue
        if len(fields) != len(header):
            problems.append(
                f"line {offset} has {len(fields)} field(s) against {len(header)} column(s); "
                "a ragged row read leniently shifts every value after the gap"
            )
            continue
        values: dict[str, str | None] = {}
        for column, value in zip(header, fields, strict=True):
            if value == NOT_APPLICABLE:
                values[column] = None
            elif value == "":
                problems.append(
                    f"line {offset}, column {column!r}: the field is empty. "
                    f"BIDS spells an absent value {NOT_APPLICABLE!r}, so a blank is not one"
                )
            else:
                values[column] = value
        rows.append(Row(number=offset, fields=values))

    if not rows and not problems:
        problems.append("the table has a header and no records")
    if problems:
        raise TableError(source, problems)
    return Table(source=source, columns=header, rows=tuple(rows))
