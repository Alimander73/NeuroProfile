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

## `RF-7`: what was written can be checked, by anyone, later

Story `#142` adds a third file, and `RF-6`'s *together or neither* now covers all three. It carries
each written file's `sha256` **in the shape the manifest already uses for the data it describes** —
`path`, `bytes`, `sha256`, under `files:`, with an `integrity:` block beside them — so a reader who
can check `DS-003` can check this with the same eyes and the same command.

Two decisions in it are worth their lines:

- **The digest is taken of the temporary file, before the rename.** Same bytes, and it means the
  destination is never in place unhashed.
- **There is no date in it.** The manifest's `integrity.hashed` records a human act at a moment;
  this records the bytes of a file the command has just written, and `RF-13` asks for *the same
  inputs produce byte-identical outputs*. A date is not an input. It would make two runs differ on
  the stroke of midnight and agree by luck the rest of the time, which is the worst of both.

The one file with no digest is the digests file: nothing can carry its own.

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

import yaml

from .checksums import digest

PROCESSED = Path("data") / "processed"
"""Where a derived table goes. `.gitignore` holds this path already, and `ADR-0003` line 93 says
derived artifacts are not versioned today."""

SUFFIX = ".csv"
"""`RNF-2`: the standard library writes this one, so reporting a table adds no dependency.
`CA-8` is where the owner says whether it stays."""

DIGESTS = "digests"
"""What the file carrying the `sha256` of the others is called (`RF-7`)."""

DIGESTS_SUFFIX = ".yaml"
"""The manifests are YAML and this is their shape, so a reader needs no second parser."""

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
class Digest:
    """One written file as the manifest spells one: the name, the bytes counted, the `sha256`.

    `bytes` is **counted while hashing** and not read off `stat`, which is `checksums`' own
    doctrine: a report that trusts the metadata of the thing it was verifying reports a number it
    did not measure.
    """

    path: str
    bytes: int
    sha256: str

    def declared(self) -> dict[str, object]:
        """The three keys the manifest uses for a file, in the manifest's own order."""
        return {"path": self.path, "bytes": self.bytes, "sha256": self.sha256}


@dataclass(frozen=True, slots=True)
class Written:
    """How many rows reached each file, and the digest of every file written (`RF-6`, `RF-7`).

    `digests` is in the order the files were written — the table, then the file beside it — which
    is stated here rather than left to whatever the loop happened to do (`RF-13`).
    """

    table: int
    beside: int
    digests: tuple[Digest, ...]
    manifest: Path


def digests_for(destination: Path) -> Path:
    """Where the `sha256` of everything this command wrote goes (`RF-7`), beside the table."""
    return destination.with_name(f"{destination.stem}-{DIGESTS}{DIGESTS_SUFFIX}")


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


def _digest_of(destination: Path) -> Digest:
    """The temporary file's `sha256`, recorded under the name it is about to be renamed to."""
    found, read = digest(_partial_of(destination))
    return Digest(path=destination.name, bytes=read, sha256=found)


def _digests_document(digests: Sequence[Digest], tool: str) -> str:
    """The digests in the manifest's own shape: `files:`, and an `integrity:` block beside them.

    `sort_keys=False` because the manifest spells `path`, `bytes`, `sha256` in that order and a
    reader comparing the two files should not have to notice that one of them is alphabetical.
    """
    return yaml.safe_dump(
        {
            "files": [entry.declared() for entry in digests],
            "integrity": {"tool": tool, "total_bytes": sum(entry.bytes for entry in digests)},
        },
        sort_keys=False,
        allow_unicode=True,
    )


def write_both(table: Draft, beside: Callable[[], Draft], tool: str) -> Written:
    """Write a table, the file beside it and the digests of both, or write none of them.

    `RF-6` and `RF-7`. `beside` is a callable and not a draft because its rows do not exist yet
    when this is called: what belongs beside the table is gathered **while** the table's rows
    stream past, and asking for it first would mean holding every row in memory to find out.

    `tool` is what the digests name as the thing that wrote them, the way a manifest's
    `integrity.tool` names the command that hashed it. It is a constant of the caller and never
    the `prog` it was invoked by, or two runs of one command would differ by how it was typed.

    No destination is touched until every temporary file is complete. They are then renamed with
    the table **last**, so that the only window left — three `replace` calls over files already
    written — falls where `RF-6` cares least: a reader finding caveats with no table has nothing to
    misquote, and a table whose caveats are missing is the artifact the requirement exists to
    prevent.
    """
    manifest = digests_for(table.destination)
    partials = [_partial_of(table.destination)]
    try:
        rows = _stream(table)
        second = beside()
        partials.append(_partial_of(second.destination))
        records = _stream(second)
        digests = (_digest_of(table.destination), _digest_of(second.destination))
        partials.append(_partial_of(manifest))
        with _partial_of(manifest).open("w", encoding="utf-8", newline="") as handle:
            handle.write(_digests_document(digests, tool))
        _partial_of(second.destination).replace(second.destination)
        _partial_of(manifest).replace(manifest)
        _partial_of(table.destination).replace(table.destination)
    except BaseException:
        for partial in partials:
            partial.unlink(missing_ok=True)
        raise
    return Written(table=rows, beside=records, digests=digests, manifest=manifest)
