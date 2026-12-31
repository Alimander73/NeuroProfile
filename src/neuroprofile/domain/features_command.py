"""`neuroprofile features`: the command that writes the table down.

Story `#140` of `PRD-004`: requirements `RF-3`, `RF-4`, `RF-5` and `RF-9`, criteria `CA-2` and
`CA-3`.

## Why the command is here and not in `data/`

It chains `data/` and `signal/`, and `docs/architecture/overview.md` puts that in this layer. It
builds no path and opens no file: `data/dataset.py` turns the two command-line strings into a
dataset, and `data/tables.py` writes. The owner chose this arrangement on 2026-12-28 over putting
the chain in the entry point.

## `RF-8`: the report is filled from the objects the rows came from

The walk is one pass. `rows_of_walk` keeps each participant's `RejectionReport` as its rows go by,
so the figures printed at the end are the ones the table was written from and not a second count
of the same thing. A report that can disagree with the table beside it is worse than no report.

## Why the rows stream

`DS-003` reports 149,640 features. Holding them all to write them would be holding eighteen
recordings' worth of rows for no reason: the writer takes an iterable, so one participant is read,
reported and written before the next is opened.

The columns still have to be known before the first row is written, so the first row is taken from
the stream and put back in front of it. That also makes the columns **derived from the data rather
than declared twice**, which is the same reason `RF-4` says the row is `declared()` written without
reinterpretation.

## The two requirements that pulled apart, and how the owner settled them

`RF-4` said the table's columns are `ReportedFeature.declared()`'s keys. `RF-6` says `RF-13`'s
caveats travel **in a file beside the table**. But `declared()` merges the caveats in, so taking
`RF-4` literally would write eight sentences on each of 149,640 rows — the same eight, since a
caveat belongs to the table and not to the row. Story `#140` reported that rather than resolving
it, together with what it measured: **24 of the 59 columns identical on every row**.

Both were settled by the owner on 2026-12-28 and `RF-4` was amended before this code was written:
what belongs to the table is written **once**, beside it. This command therefore writes two files
and `RF-6` makes that one act — `write_both` touches neither destination until both are complete.

## Issue `#176`: one base, not a list of names

*Amended 2026-12-30.* These three `except` clauses named four exception types and the walk's
modules raise ten more, so the list was always one module behind. They now catch `RefusalError`,
which means **this input cannot be processed** whoever raised it, and nothing else: an
`InvariantError` is this repository contradicting itself and ends in a traceback on purpose, where
the person who can fix it is reading the stack. `refusal.py` carries the rule and `#176`'s comments
carry the measurement it rests on — **five of the ten families are invariants only**, so the rule
closes fewer doors than counting the families suggested and the right ones.

`TableError` and `ReportingError` keep their own clause and their own exit code: *this run could
not state what it was asked to state* is a fault of the run, not of the input, and the two codes
answer different questions for whoever reads them.

## Issue `#155`: samples are read in two places, so they are refused in two places

Reported by story `#143` and closed 2026-12-30. A recording that **verifies and cannot be read** is
a case `open_dataset` cannot see, so catching it there is not enough — and because the rows stream,
it does not arrive in one place either:

| When | Where it surfaces | What is said |
| --- | --- | --- |
| the first participant | `next(walking)` | the file, and what is wrong with it |
| every later one | inside `write_both`, as the rows are pulled | the same, and *nothing written* |

Since `#176` both clauses catch `RefusalError`, so the same two places now also refuse an events
table that contradicts itself (`EventsError`) and a recording the declared filter cannot be applied
to (`FilterError`) — with no third clause, which is the point of the base.

Both exit `EXIT_UNUSABLE_INPUT`. The second sentence can promise that nothing was written because
`write_both` unlinks every partial file on any exception before re-raising, which the first does not
need to promise: no destination has been touched yet.

The `KeyError` `brainvision.py` raises for a channel its header does not declare is **left as it
is**, deliberately: catching `KeyError` at a command boundary also catches programming mistakes, so
whether it becomes an error type of its own is the owner's decision and not this fix's.
"""

from __future__ import annotations

import argparse
import itertools
from collections.abc import Iterator, Sequence

from ..data.dataset import OpenDataset, open_dataset
from ..data.tables import Draft, TableError, beside_for, destination_for, write_both
from ..refusal import RefusalError
from ..signal.provenance import REQUIRED_OF_EVERY_ROW
from .reporting import (
    BESIDE_COLUMNS,
    Beside,
    Reported,
    ReportingError,
    Walk,
    columns_for,
    reported_tables,
)

EXIT_OK = 0
"""The table was written."""

EXIT_NOT_REPORTABLE = 1
"""A row could not state a provenance field, so nothing was written (`RF-5`, `RF-6`)."""

TOOL = "neuroprofile features"
"""What the digests name as the thing that wrote them (`RF-7`), as a manifest's `integrity.tool`
names the command that hashed it.

A constant and not `parser.prog`: `RF-2` keeps two ways of invoking this command, and two runs over
the same bytes must not differ by which of them was typed (`RF-13`).
"""

BESIDE_REQUIRED: tuple[str, ...] = ("scope", "key", "value")
"""What a record beside the table must be able to state.

Not `participant` and `trial`: a dataset-scope record leaves them empty on purpose, because it is
true of every row and naming one epoch would be the claim this file exists to avoid.
"""

EXIT_UNUSABLE_INPUT = 2
"""The input cannot be used: the manifest, the dataset directory, or a recording under it.

`checksums` uses `2` for this too. Issue `#155` added the third case, closed 2026-12-30: a
recording can **match its digest and still be unreadable**, because `ADR-0003`'s verification
answers *are these the bytes we were given?* and nothing more. That is unusable input and not an
unreportable run, so it shares this code with a checksum that does not match rather than taking
`EXIT_NOT_REPORTABLE`.
"""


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


def rows_of_walk(
    walking: Iterator[Reported], beside: Beside, walk_report: Walk
) -> Iterator[dict[str, str]]:
    """Each participant's rows, with its screening kept for the report (`RF-8`).

    One pass. The report is filled **from the same objects the rows came from**, so the figures it
    prints cannot disagree with the table beside it.
    """
    for reported in walking:
        yield from beside.rows_of(walk_report.saw(reported).tables)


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
    except RefusalError as unusable:
        print(f"{parser.prog}: {unusable}")
        return EXIT_UNUSABLE_INPUT

    walking = walk(dataset)
    try:
        first = next((r for r in walking if r.tables), None)
    except RefusalError as unreadable:
        print(f"{parser.prog}: {unreadable}")
        return EXIT_UNUSABLE_INPUT
    if first is None:
        print(f"{parser.prog}: {dataset.manifest.id} reported no features")
        return EXIT_NOT_REPORTABLE

    # What belongs to the table rather than to the row is gathered as the rows go past, so the
    # columns come from the data rather than from a second list. The first participant is already
    # in memory, and both shapes of row are in one table's 120 — 95 per channel and 25 per
    # region — so the union over him is the union over all of them: a channel row leaves `region`
    # empty and a region row leaves `channel` empty.
    beside = Beside()
    walked = Walk(
        dataset=dataset.manifest.id,
        version=dataset.version,
        files_verified=len(dataset.manifest.files),
        bytes_verified=dataset.verified,
    )
    head = list(beside.rows_of(walked.saw(first).tables))
    columns = columns_for(head)
    rows = itertools.chain(head, rows_of_walk(walking, beside, walked))
    destination = destination_for(dataset.manifest.id, arguments.output)
    caveats = beside_for(destination)

    try:
        written = write_both(
            Draft(
                rows=rows,
                columns=columns,
                destination=destination,
                required=REQUIRED_OF_EVERY_ROW,
            ),
            lambda: Draft(
                rows=beside.records(),
                columns=BESIDE_COLUMNS,
                destination=caveats,
                required=BESIDE_REQUIRED,
            ),
            TOOL,
        )
    except RefusalError as unreadable:
        print(f"{parser.prog}: nothing was written. {unreadable}")
        return EXIT_UNUSABLE_INPUT
    except (TableError, ReportingError) as refused:
        print(f"{parser.prog}: nothing was written. {refused}")
        return EXIT_NOT_REPORTABLE

    for line in walked.lines(rows=written.table, caveats=written.beside):
        print(line)
    print(f"wrote {written.table:,} rows to {destination.as_posix()}")
    print(f"and {written.beside:,} records beside it in {caveats.as_posix()}")
    for entry in written.digests:
        print(f"{entry.sha256}  {entry.path}  ({entry.bytes:,} bytes)")
    print(f"digests in {written.manifest.as_posix()}")
    return EXIT_OK
