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
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

PROCESSED = Path("data") / "processed"
"""Where a derived table goes. `.gitignore` holds this path already, and `ADR-0003` line 93 says
derived artifacts are not versioned today."""

SUFFIX = ".csv"
"""`RNF-2`: the standard library writes this one, so reporting a table adds no dependency.
`CA-8` is where the owner says whether it stays."""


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
    if not columns:
        raise TableError(["a table with no columns states nothing"])
    unknown = [name for name in required if name not in columns]
    if unknown:
        raise TableError([f"required but not a column: {', '.join(unknown)}"])

    destination.parent.mkdir(parents=True, exist_ok=True)
    working = destination.with_name(destination.name + ".partial")
    written = 0
    try:
        with working.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle, fieldnames=list(columns), lineterminator="\n", restval=""
            )
            writer.writeheader()
            for index, row in enumerate(rows):
                problems = _problems(row, columns, required, f"row {index}")
                if problems:
                    raise TableError(problems)
                writer.writerow(row)
                written += 1
        working.replace(destination)
    except BaseException:
        working.unlink(missing_ok=True)
        raise
    return written
