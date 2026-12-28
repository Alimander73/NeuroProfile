"""Writing a table of reported features, and refusing to write a broken one.

Story `#140` of `PRD-004`: requirements `RF-5` and `RF-9`, and the half of `RF-4` that is about
files.

## Why this knows nothing about features

It is handed rows and the columns they go in. It does not import `signal/`, does not know what a
band is, and cannot tell a provenance field from any other key.

That is the direction `docs/architecture/overview.md` draws: `data/` is the only layer that touches
disk, and a reader of a dataset has no business depending on the layer that interprets it. What
decides the columns is `domain/reporting.py`, which is allowed to know both.

## Required columns and the rest

`RF-5` is about **provenance fields**, not about every column. A table of `DS-003` features has
both shapes of row in it: a per-channel figure states `channel`, a per-region figure states
`region`, `aggregation` and `channels_averaged`, and neither states the other's. Found on the real
copy at row 95, which is the first region row after 19 channels by 5 bands.

So the caller passes `columns` — every column the table has — and `required`, the ones a row must
be able to state. A row leaves the others empty, and that is not a defect: it is a region row being
asked for a channel.

## `RF-6`: two files, written together or not at all

Story `#141` adds the file beside the table. The rows of the second are known only once the first
has streamed whole — what is the same on every row cannot be known before the last row — so
`write_both` takes the second as a **callable**, which is the honest shape of that dependency
rather than a flag.

Neither destination is touched until both temporary files are complete, and the file beside the
table is renamed **first**. The window in which one exists and the other does not is two `replace`
calls wide, and that ordering decides which way it falls: a caveats file with no table beside it is
a reader finding nothing to misread, and a table with no caveats is exactly what `RF-6` exists to
prevent.

## `RF-5`: *writes nothing* means nothing, including half a file

A row that cannot declare a provenance field is not written — and neither is any other row, even
when the broken one is the last of 149,640. Two things make that true rather than likely:

1. Every row is checked against `columns` as it is written, so the failure is immediate and names
   the row.
2. The rows go to a temporary file beside the destination, which is renamed over it only once the
   last row is written. A run that fails leaves the destination as it found it — absent, or holding
   the previous table whole.

Checking first and writing afterwards would have needed every row in memory at once. Writing and
checking as it goes, into a file that is not the destination until it is complete, needs one row.
"""

from __future__ import annotations

import csv
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

PROCESSED = Path("data") / "processed"
"""Where a derived table goes. `.gitignore` holds this path already, and `ADR-0003` line 93 says
derived artifacts are not versioned today."""

SUFFIX = ".csv"
"""`RNF-2`: the standard library writes this one, so reporting a table adds no dependency.
`CA-8` is where the owner says whether it stays."""

BESIDE = "caveats"
"""What the file beside the table is called, after the thing `RF-6` exists for.

It carries the other declarations that belong to the table as well (`RF-4`, amended 2026-12-28),
and it is still named for the caveats: a reader who deletes a file called `caveats` knows what they
are deleting, and a reader who finds one knows what to read before quoting a number.
"""


class TableError(ValueError):
    """A row that cannot be written, with every problem named rather than the first."""

    def __init__(self, problems: Sequence[str]) -> None:
        self.problems = tuple(problems)
        super().__init__("; ".join(self.problems))


def destination_for(dataset: str, output: str | None = None) -> Path:
    """Where this dataset's table goes, derived from the manifest's own id (`RF-9`).

    `output` is `--output` as it arrived from the command line, a string or nothing, so that the
    layer holding the command never builds a path. The name is the dataset's, so two datasets
    cannot overwrite one another by running the same command twice.
    """
    directory = Path(output) if output else PROCESSED
    return directory / f"{dataset}-features{SUFFIX}"


@dataclass(frozen=True, slots=True)
class Draft:
    """One file's worth of table: the rows, the columns they go in, and where it goes.

    `rows` may be an iterator, and usually is: the reporting command streams 149,640 of them.
    """

    rows: Iterable[Mapping[str, str]]
    columns: Sequence[str]
    destination: Path
    required: Sequence[str] = field(default=())


@dataclass(frozen=True, slots=True)
class Written:
    """How many rows reached each file. Both numbers, or neither file (`RF-6`)."""

    table: int
    beside: int


def beside_for(destination: Path) -> Path:
    """Where this table's caveats go: beside it, named after it (`RF-6`).

    Derived from the table's own path rather than from the dataset a second time, so the two cannot
    be told to live in different directories.
    """
    return destination.with_name(f"{destination.stem}-{BESIDE}{destination.suffix}")


def _problems(
    row: Mapping[str, str], columns: Sequence[str], required: Sequence[str], where: str
) -> list[str]:
    """What stops this row being written: a required field it cannot state, or an unknown column."""
    missing = [name for name in required if not str(row.get(name, "")).strip()]
    unexpected = [name for name in row if name not in columns]
    problems = []
    if missing:
        problems.append(f"{where} cannot state {', '.join(missing)}")
    if unexpected:
        problems.append(f"{where} carries {', '.join(sorted(unexpected))}, which is not a column")
    return problems


def _partial_of(destination: Path) -> Path:
    """The file the rows actually go to, beside the destination and never over it."""
    return destination.with_name(destination.name + ".partial")


def _stream(draft: Draft) -> int:
    """Every row of one draft into its temporary file. Returns how many were written.

    The temporary file is left in place: the caller renames it, because `RF-6` says two files are
    written together or neither is, and a rename here would make the first one final too early.
    """
    if not draft.columns:
        raise TableError(["a table with no columns states nothing"])
    unknown = [name for name in draft.required if name not in draft.columns]
    if unknown:
        raise TableError([f"required but not a column: {', '.join(unknown)}"])

    draft.destination.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with _partial_of(draft.destination).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(draft.columns), lineterminator="\n", restval=""
        )
        writer.writeheader()
        for index, row in enumerate(draft.rows):
            problems = _problems(row, draft.columns, draft.required, f"row {index}")
            if problems:
                raise TableError(problems)
            writer.writerow(row)
            written += 1
    return written


def write_table(
    rows: Iterable[Mapping[str, str]],
    columns: Sequence[str],
    destination: Path,
    required: Sequence[str] = (),
) -> int:
    """Write every row under `columns`, or write nothing at all. Returns how many were written.

    `required` names the columns a row must be able to state — `RF_11_FIELDS` when the caller is
    the reporting command. Raises `TableError` naming the row and what it could not state. The
    destination is untouched when that happens, because the rows went to a temporary file that is
    never renamed.
    """
    draft = Draft(rows=rows, columns=columns, destination=destination, required=required)
    try:
        written = _stream(draft)
        _partial_of(destination).replace(destination)
    except BaseException:
        _partial_of(destination).unlink(missing_ok=True)
        raise
    return written


def write_both(table: Draft, beside: Callable[[], Draft]) -> Written:
    """Write a table and the file beside it, or write neither (`RF-6`).

    `beside` is a callable and not a draft because its rows do not exist yet when this is called:
    what belongs beside the table is gathered **while** the table's rows stream past, and asking for
    it first would mean holding every row in memory to find out.

    Neither destination is touched until both temporary files are complete. The file beside the
    table is renamed first, so that the only window left — two `replace` calls, both files already
    written — falls on the side `RF-6` cares less about: a reader finding caveats with no table has
    nothing to misquote.
    """
    drafts = [table]
    try:
        rows = _stream(table)
        second = beside()
        drafts.append(second)
        records = _stream(second)
        _partial_of(second.destination).replace(second.destination)
        _partial_of(table.destination).replace(table.destination)
    except BaseException:
        for draft in drafts:
            _partial_of(draft.destination).unlink(missing_ok=True)
        raise
    return Written(table=rows, beside=records)
