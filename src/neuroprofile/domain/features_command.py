"""`neuroprofile features`: the command that writes the table down.

Story `#140` of `PRD-004`: requirements `RF-3`, `RF-4`, `RF-5` and `RF-9`, criteria `CA-2` and
`CA-3`.

## Why the command is here and not in `data/`

It chains `data/` and `signal/`, and `docs/architecture/overview.md` puts that in this layer. It
builds no path and opens no file: `data/dataset.py` turns the two command-line strings into a
dataset, and `data/tables.py` writes. The owner chose this arrangement on 2026-12-28 over putting
the chain in the entry point.

## Why the rows stream

`DS-003` reports 149,640 features. Holding them all to write them would be holding eighteen
recordings' worth of rows for no reason: the writer takes an iterable, so one participant is read,
reported and written before the next is opened.

The columns still have to be known before the first row is written, so the first row is taken from
the stream and put back in front of it. That also makes the columns **derived from the data rather
than declared twice**, which is the same reason `RF-4` says the row is `declared()` written without
reinterpretation.

## The one place this reads `PRD-004` as having two requirements that pull apart

`RF-4` says the table's columns are `ReportedFeature.declared()`'s keys. `RF-6`, which is story
`#141`, says `RF-13`'s caveats travel **in a file beside the table**. But `declared()` merges the
caveats in, so taking `RF-4` literally would write eight sentences on each of 149,640 rows — the
same eight, since a caveat belongs to the table and not to the row.

This writes the provenance columns and leaves the caveats out, which is what makes `#141` possible
rather than contradictory. **It is reported in the pull request rather than resolved in code**, as
`workflow.md` requires: the owner decides whether `RF-4` should say so in as many words.
"""

from __future__ import annotations

import argparse
import itertools
from collections.abc import Iterator, Sequence

from ..data.dataset import DatasetError, OpenDataset, open_dataset
from ..data.tables import TableError, destination_for, write_table
from ..signal.provenance import RF_11_FIELDS
from .reporting import MACHINE_PATHS, Reported, caveat_keys, reported_tables, rows_of

EXIT_OK = 0
"""The table was written."""

EXIT_NOT_REPORTABLE = 1
"""A row could not state a provenance field, so nothing was written (`RF-5`)."""

EXIT_UNUSABLE_INPUT = 2
"""The manifest or the dataset directory could not be read. `checksums` uses `2` for this too."""


def walk(dataset: OpenDataset) -> Iterator[Reported]:
    """Each participant reported in turn, one recording in memory at a time."""
    for participant in dataset.participants:
        recording = dataset.recording_of(participant)
        yield reported_tables(
            recording,
            dataset.samples_of(recording),
            dataset.events_of(recording),
            dataset=dataset.manifest.id,
            dataset_version=dataset.version,
        )


def main(argv: Sequence[str] | None = None, prog: str | None = None) -> int:
    """`neuroprofile features <manifest> <data dir>`."""
    parser = argparse.ArgumentParser(
        prog=prog or "python -m neuroprofile.domain.features_command",
        description="Write every reported feature of a dataset, with where each came from.",
    )
    parser.add_argument("manifest", help="path to data/manifests/DS-NNN-slug.yaml")
    parser.add_argument("root", help="the directory the dataset's files are in")
    parser.add_argument(
        "--output",
        default=None,
        help="directory to write into; defaults to data/processed/",
    )
    arguments = parser.parse_args(argv)

    try:
        dataset = open_dataset(arguments.manifest, arguments.root)
    except DatasetError as unusable:
        print(f"{parser.prog}: {unusable}")
        return EXIT_UNUSABLE_INPUT

    walking = walk(dataset)
    first = next((r for r in walking if r.tables), None)
    if first is None:
        print(f"{parser.prog}: {dataset.manifest.id} reported no features")
        return EXIT_NOT_REPORTABLE

    # The columns come from the data rather than from a second list, and the caveats are asked of
    # the table that carries them. Both from the first participant, who is already in memory.
    left_out = caveat_keys(first.tables[0]) | MACHINE_PATHS
    head = rows_of(first.tables, without=left_out)
    # Both shapes of row are in one table's 120 — 95 per channel and 25 per region — so the union
    # over the first participant is the union over all of them, and it is derived rather than
    # listed. A channel row leaves `region` empty and a region row leaves `channel` empty.
    columns = tuple(dict.fromkeys(name for row in head for name in row))
    rows = itertools.chain(
        head, (row for rest in walking for row in rows_of(rest.tables, without=left_out))
    )
    destination = destination_for(dataset.manifest.id, arguments.output)

    try:
        written = write_table(rows, columns, destination, required=RF_11_FIELDS)
    except TableError as refused:
        print(f"{parser.prog}: nothing was written. {refused}")
        return EXIT_NOT_REPORTABLE

    print(f"wrote {written:,} rows to {destination.as_posix()}")
    return EXIT_OK
