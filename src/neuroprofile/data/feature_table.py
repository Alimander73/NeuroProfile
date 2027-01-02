"""`RF-15` and `RF-16` of `PRD-005`: `PRD-004`'s table, read only after its digest matches.

`ADR-0003` point 4 is the shape: **a mismatch is an error, never a warning.** The acquisition
command verifies a dataset against its manifest before a byte of it is read, and this is the same
doctrine one layer further on - the table `neuroprofile features` wrote is verified against the
digests that command wrote beside it before a row of it reaches anything that could turn it into a
number.

**No second extraction path exists** (`RF-15`), and none is built here either: the hashing is
`checksums.digest`, the manifest's location is `tables.digests_for`, and the entries are the
`tables.Digest` the writer used. A reader that hashed its own way would be a second opinion about
the same bytes, which is the thing `ADR-0003` exists to prevent.

This module lives in `data/` because it opens files, which is the only layer allowed to
(`RNF-2`, `tests/test_layer_boundaries.py`). It knows nothing about what a feature is: it hands
back rows.
"""

from __future__ import annotations

import csv
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from ..refusal import RefusalError
from .checksums import digest
from .tables import Digest, digests_for

__all__ = ["TableError", "Verified", "declared_in", "read_beside", "rows_of", "verify"]


class TableError(RefusalError):
    """What is wrong with the table, or with what `PRD-004` wrote beside it."""


@dataclass(frozen=True, slots=True)
class Verified:
    """What was checked before anything was read, so a caller can report it rather than claim it."""

    table: Path
    manifest: Path
    files: tuple[Digest, ...]

    @property
    def bytes_verified(self) -> int:
        return sum(entry.bytes for entry in self.files)

    def __str__(self) -> str:
        return (
            f"{self.table.name}: {len(self.files)} file(s) and {self.bytes_verified:,} byte(s) "
            f"verified against {self.manifest.name} before anything was read (ADR-0003 point 4)"
        )


def declared_in(manifest: Path) -> tuple[Digest, ...]:
    """The files a digests document names, in the order it names them.

    Every refusal here is a `RefusalError`: the input cannot be processed and nothing about it is
    this program's fault, which is the distinction `refusal.py` draws.
    """
    if not manifest.is_file():
        raise RefusalError(
            f"no digests beside the table: {manifest} does not exist. "
            "`neuroprofile features` writes it with the table, so a table without one was either "
            "moved away from it or written by something else. RF-15 reads the table only after "
            "its digest matches, and there is nothing to match it against."
        )
    try:
        document: Any = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    except yaml.YAMLError as unreadable:
        raise RefusalError(
            f"the digests document {manifest} is not readable YAML: {unreadable}"
        ) from unreadable
    if not isinstance(document, Mapping) or not isinstance(document.get("files"), Sequence):
        raise RefusalError(
            f"the digests document {manifest} has no `files:` list. "
            "`tables.write_both` writes one entry per file it wrote, each with `path`, `bytes` "
            "and `sha256`."
        )
    entries: list[Digest] = []
    for position, entry in enumerate(document["files"], start=1):
        if not isinstance(entry, Mapping) or not {"path", "bytes", "sha256"} <= set(entry):
            raise RefusalError(
                f"entry {position} of {manifest} does not name a path, a byte count and a "
                "sha256. All three are how a manifest spells a file, and two of them are not "
                "enough to verify it."
            )
        entries.append(
            Digest(path=str(entry["path"]), bytes=int(entry["bytes"]), sha256=str(entry["sha256"]))
        )
    if not entries:
        raise RefusalError(
            f"{manifest} lists no files at all. An empty manifest verifies everything, which is "
            "the same as verifying nothing."
        )
    return tuple(entries)


def verify(table: Path) -> Verified:
    """Check every file the table's digests document names, or refuse saying which one failed.

    **Every file, and not only the table.** The document names the caveats file too, and the
    caveats are what `RF-11` has to carry to the result: verifying the table alone would check the
    numbers and leave what they may not claim unchecked, which is the half that matters more.
    """
    manifest = digests_for(table)
    entries = declared_in(manifest)
    named = {entry.path: entry for entry in entries}
    if table.name not in named:
        raise RefusalError(
            f"{manifest.name} does not name {table.name}: it names "
            f"{', '.join(sorted(named)) or 'nothing'}. A digests document belonging to another "
            "table cannot verify this one."
        )
    for entry in entries:
        beside = table.with_name(entry.path)
        if not beside.is_file():
            raise RefusalError(
                f"{manifest.name} names {entry.path}, which is not beside the table. The files "
                "were written together and one of them has been removed or moved since."
            )
        found, read = digest(beside)
        if read != entry.bytes or found != entry.sha256:
            raise RefusalError(
                f"{entry.path} is not the file {manifest.name} describes: "
                f"{read:,} bytes and sha256 {found} against the declared {entry.bytes:,} bytes "
                f"and {entry.sha256}. ADR-0003 point 4: a mismatch is an error and never a "
                "warning, so nothing is read."
            )
    return Verified(table=table, manifest=manifest, files=entries)


def rows_of(table: str | Path) -> tuple[Verified, Iterator[Mapping[str, str]]]:
    """The table's rows, **after** it has been verified, with what was verified beside them.

    The verification is not lazy and the rows are: the check has to happen before the first row
    leaves, or a caller could consume half a table and only then be told it was the wrong one. The
    `Verified` is handed back rather than printed so that the layer holding the command decides
    what a person is told.
    """
    named = Path(table)
    verified = verify(named)
    return verified, _stream(named)


def read_beside(table: str | Path) -> tuple[dict[str, str], ...]:
    """The caveats `PRD-004` wrote beside the table, named after it rather than passed in.

    A caveats file a caller may point elsewhere is a caveats file that can describe figures other
    than these, which is why the name is derived and not an argument. Here rather than in the
    command because the data layer is the only one that may open a file
    (`docs/architecture/overview.md`).
    """
    named = Path(table)
    beside = named.with_name(named.name.replace("-features.csv", "-features-caveats.csv"))
    if not beside.exists():
        raise TableError(
            f"{beside.name} is not beside {named.name}. RF-11 carries what the features carried, "
            "and a result whose caveats were not found is a result that would travel without them."
        )
    with beside.open(encoding="utf-8", newline="") as handle:
        return tuple(dict(row) for row in csv.DictReader(handle))


def _stream(table: Path) -> Iterator[Mapping[str, str]]:
    with table.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise RefusalError(
                f"{table.name} has no header row. Its digest matched, so this is the file that "
                "was written: an empty table is not a table with no rows."
            )
        yield from reader
