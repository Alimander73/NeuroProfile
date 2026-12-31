"""Chaining the layers for one participant, so that a figure can be reported.

Story `#140` of `PRD-004`: the half of `RF-3` and `RF-4` that is not about files.

## What this is for

`PRD-003` ends with `feature_table_of`, which turns one surviving epoch into 120 reported features.
Between a recording on disk and that call there are six steps — read, filter, epoch, foot, screen,
report — and until now they existed only inside walks quoted in logbook entries. Each walk wrote
them again, and the `CA-9` walk and the `#122` walk had to agree by inspection.

Here they are once.

## Why it is in `domain/` and takes no path

`docs/architecture/overview.md`'s second rule: **no module outside `data/` builds a filesystem
path**. `signal/` may not read, and the layer that may read is the one that may not know about
`signal/` without inverting the direction the diagram draws.

So this service receives what `data/` has already read — samples, channels, events — and returns
what `signal/` computed. It opens nothing, names no path, and imports neither `pathlib` nor `csv`.
The caller reads before and writes after.

## What belongs to the table and what belongs to the row

Story `#141` adds the other half of that question. `ReportedFeature.declared()` describes **one
figure completely** - which is what `PRD-003` built it for - so it merges in things that are true of
the whole table: the caveats, the filter's own 535-character source, the operator's sentence about
what a zero means. Written as columns, those are 2,565 characters repeated 149,640 times.

`Beside` is where the split is made and, more importantly, where it is **checked**: a key is written
once only if every row states it and states the same value, and a row that disagrees is a refusal
rather than a value silently flattened.

## `RF-8`: the walk the owner has been running by hand

Story `#144`. For four days the figures of this pipeline were checked by pasting a program out of
a logbook entry and reading what it printed; that walk is how `PRD-003`'s `CA-9` and `CA-10` were
ticked and how the 13 rejections were first reproduced independently.

`Walk` is that walk, as an object the command fills while it streams. Every figure in it is the one
the rows were written from - it holds the `RejectionReport` each participant already carried rather
than counting a second time, because **a report whose numbers are computed another way is a report
that can disagree with the table beside it**.

It builds lines and prints nothing: printing is the command's, as writing is `data/`'s.

## What it does not decide

Not the output format, not where anything is written, not which participants to walk. Those belong
to the command, which is in `data/` because they are all about files.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field

from ..data.brainvision import Samples
from ..data.events import Events, baseline_window, dropouts
from ..data.recordings import Recording
from ..data.trials import TutorialItems, trial_table
from ..signal.features import footing_powers_of
from ..signal.filtering import filter_samples
from ..signal.normalisation import footing_of
from ..signal.provenance import (
    ONLY_WITH_A_FOOTING,
    FeatureTable,
    ReportedFeature,
    feature_table_of,
    floor_table_of,
)
from ..signal.rejection import BandCount, RejectionReport, screen
from ..signal.windows import epoch_recording

MACHINE_PATHS: frozenset[str] = frozenset({"trials_source"})
"""Declared keys whose value is an absolute path on the machine that ran the command.

`trials_source` names the events file the trials were read from, and `PRD-003` spells it absolute:
on the real copy it reads `/Users/<name>/.../DS-003/sub-001/eeg/..._events.tsv`. A table is written
to be read elsewhere, and a username is not a property of a band power.

It is left out of the written table rather than rewritten, by the owner's decision of 2026-12-28:
none of `RF_11_FIELDS` is lost, so `RF-5` still holds, and rewriting the value would be the
reinterpretation `RF-4` forbids. Whether `PRD-003` should spell it relative in the first place is
reported to the owner and not decided here.

The list is the explicit half. The half that protects is a test over the **written file**: no cell
may contain an absolute path, so a second key that grows one is caught without this being edited.
"""


@dataclass(frozen=True, slots=True)
class Reported:
    """One participant's reportable tables, and the screening that decided which they are.

    `screening` is kept rather than recomputed because `Q-007`'s rule requires the proportion
    rejected to be reported per band, and a count derived a second way is a count that can disagree
    with the rows beside it.
    """

    participant: str
    tables: tuple[FeatureTable, ...]
    screening: RejectionReport

    @property
    def n_rows(self) -> int:
        return sum(table.n_rows for table in self.tables)


def reported_tables(
    recording: Recording,
    samples: Samples,
    events: Events,
    *,
    dataset: str,
    dataset_version: str,
) -> Reported:
    """Every reportable table of one recording: read, filter, epoch, foot, screen, report.

    `samples` and `events` arrive already read, from the layer that may read them. The steps and
    their order are the `CA-9` walk's, which is the order `PRD-002` and `PRD-003` fixed between
    them: nothing here chooses a parameter, and every one it uses is declared by the layer that
    owns it.
    """
    epochs = epoch_recording(
        filter_samples(samples, recording.channels),
        trial_table(events, tutorial=TutorialItems.INCLUDED),
        baseline_window(events),
        participant=recording.participant,
        dataset=dataset,
        dataset_version=dataset_version,
        dropouts=dropouts(events),
    )
    screened = screen(epochs, footing_of(epochs.reference))
    # RF-10's floor, reachable since 2026-12-31 (#185, option C). A participant whose reference
    # window fails RF-14 falls here and is NOT excluded - Q-017 discarded exclusion on 2026-12-23 -
    # so its epochs are still reported, with the ratio and the pair absent rather than guessed.
    # Before this branch existed, footing_powers_of's refusal escaped into the command and ended
    # the run for every participant, which is worse than the exclusion Q-017 rejected.
    if screened.footing.failed:
        tables = tuple(
            floor_table_of(survivor, screened.footing) for survivor in screened.survivors
        )
    else:
        rest = footing_powers_of(screened.footing)
        tables = tuple(feature_table_of(survivor, rest) for survivor in screened.survivors)
    return Reported(
        participant=recording.participant,
        tables=tables,
        screening=screened.report,
    )


def caveat_keys(table: FeatureTable) -> frozenset[str]:
    """Which of a row's declared keys belong to the table rather than to the row.

    Asked of the caveats themselves rather than listed here, so a ninth caveat needs no edit.
    """
    return frozenset(table.caveats.declared())


def columns_for(head: Sequence[Mapping[str, str]]) -> tuple[str, ...]:
    """Every column the table may hold, from the rows of its **first** epoch (`RF-4`, `#190`).

    `RF-4` says the columns are the declaration's keys in its order, and the first epoch's 120 rows
    hold both of the shapes that differ by which of `channel` and `region` is empty. `#185` added a
    third: a row on `RF-10`'s floor carries eight columns fewer. Since the writer refuses a column
    it was not told about, reading the union off the first participant alone made the command's
    outcome depend on **which participant sorts first** - `sub-001` on the floor was a `TableError`
    for all eighteen and `sub-018` on the floor was a file, the same dataset either way.

    So the union is taken with `ONLY_WITH_A_FOOTING`, which is the whole of the difference between
    the two shapes and is measured against both. A column no row fills is written empty, the way
    `region` is on a channel row.

    **Stated, not hidden**: where the first epoch is on the floor, the eight land at the end rather
    than in the declaration's own place. Every run of one dataset agrees with every other - the
    participant order is `Recordings.participants`' sort - so a file is reproducible. What differs
    is the column order between a dataset whose first participant is on the floor and one whose
    first is not. `RF-4` fixes a table's columns against its own declaration, and asks nothing of
    two datasets.
    """
    seen = tuple(dict.fromkeys(name for row in head for name in row))
    return seen + tuple(sorted(name for name in ONLY_WITH_A_FOOTING if name not in seen))


def rows_of(
    tables: Sequence[FeatureTable], without: frozenset[str] = frozenset()
) -> list[dict[str, str]]:
    """Every reported feature of every table, as the mapping it declares about itself.

    `RF-4` says the row is `ReportedFeature.declared()` written without reinterpretation, so this
    reinterprets nothing: it calls it and keeps what comes back, less the keys `without` names.

    `without` exists because a caveat belongs to the **table** and is the same object on all 120 of
    its rows. Writing them per row would put eight identical sentences on each of 149,640 rows, and
    `RF-6` puts them in the file beside the table. The caller passes `caveat_keys`, or uses
    `Beside`, which decides the same thing and checks it.
    """
    return [_stripped(row, without) for table in tables for row in table.rows]


def _stripped(row: ReportedFeature, without: frozenset[str]) -> dict[str, str]:
    """One row's declaration, less the keys that belong to the table rather than to it."""
    return {name: value for name, value in row.declared().items() if name not in without}


OF_THE_EPOCH_S_TABLE: frozenset[str] = frozenset(
    {
        "base",
        "cancellation",
        "decibels",
        "epoch_segments",
        "expression",
        "feature_unit",
        "label",
        "operator",
        "symmetry",
        "unit",
        "zero_means",
    }
)
"""The declared keys that belong to **one epoch's table**, written once per epoch (`RF-4`, amended).

Ten keys, and they are the **operator's**: `RF-17`'s expression, its unit, what its zero means, what
cancels in it, and the segment counts the asymmetry is measured over. On `RF-10`'s floor there is no
operator, so a floor row states none of them - measured against the floor row's own declaration by
`test_what_is_written_once_for_the_dataset_is_what_a_floor_row_can_also_state`, and not against a
second list that could drift from this one.

**They were dataset-scope until 2026-12-31** (`#189`), and that only looked right while every table
was of one kind. Written once for a dataset holding a floor participant, each of them asserts of
149,640 rows something true of some - the defect `aggregation`'s absence from the set below was
already guarding against, arriving by the other door.

**Why not measured from the rows instead**, which is what `#189` first asked for: the rows
**stream** - a row is stripped before it is written and the next participant is not yet open - so
which keys agree over all of them is not knowable until the last has been read. That reading needs
the whole table in memory or a second pass over the dataset, and the owner chose neither.

A floor table records **none** of these, rather than a value saying it has no operator: the same
rule as its columns under `#185`'s option C, where what does not exist is absent and not spelled.
"""

SAME_ON_EVERY_ROW: frozenset[str] = frozenset(
    {
        "attenuation_measured_under",
        "attenuation_source",
        "channels_recorded",
        "dataset",
        "estimator",
        "filter_source",
        "integration",
        "pair_unit",
        "sampling_frequency",
    }
)
"""The declared keys whose value this pipeline writes **once for the dataset** (`RF-4`, amended).

Ten keys, **measured and not assumed** - every one of them took a single value over all 149,640 rows
of the real copy, counted by the command the logbook entry of 2026-12-28 quotes.
`attenuation_source` at 536 characters and `filter_source` at 535 carry most of the cost between
them.

**Ten more were here until 2026-12-31** and are now `OF_THE_EPOCH_S_TABLE`, by the owner's decision
closing `#189`: they are the operator's, a floor row states none of them, and a key written once for
a dataset with a floor participant would say of every row something true of some. `cancellation` at
489 characters and `label` at 227 went with them, so their saving is now per epoch and this set's is
still per dataset.

What is left here is the half a floor row states too, which is what makes the split **checkable**:
the test reads the floor row's own declaration and names any key that comes back here and cannot.

**Four constants are deliberately absent.** `filter`, `filter_phase`, `rejection_criteria` and
`dataset_version` take one value too, and they are four of `RF_11_FIELDS`: `RF-4` asks for a column
for each of the thirteen, and a provenance field a reader has to look up in another file is not a
column. They cost 252 characters a row and they stay.

**`aggregation` is absent for a different reason**, and it is the reason this list is checkable:
only a region row states it, so writing it once would say of 149,640 rows something true of 31,175.
`Beside` refuses a key that not every row states, so the list cannot quietly grow one - which is
also why `#140` counted 24 identical columns where this names 20 plus the four that stay.

The list is the explicit half. The half that protects is the check in `Beside`: **every row states
it, and states the same value**, or nothing is written. A key that stops being constant - a second
dataset, a participant recorded at another rate - is a refusal naming the key, not a table whose
sidecar quietly says something false about a third of its rows.
"""

DATASET_SCOPE = "dataset"
"""A record true of every row the table holds."""

EPOCH_SCOPE = "epoch"
"""A record true of one epoch's rows, named by the participant and trial they carry."""

BESIDE_COLUMNS: tuple[str, ...] = ("scope", "participant", "trial", "key", "value")
"""The file beside the table: what the record is about, and the declaration itself.

`participant` and `trial` are empty at `DATASET_SCOPE` and filled at `EPOCH_SCOPE`, where they are
the table's own two columns of the same name - so a reader joins the two files with what the table
already carries and the command invents no identifier.
"""


@dataclass(frozen=True, slots=True)
class Walk:
    """What one walk of a dataset saw, in the words `RF-8` asks for on standard output.

    Nothing here is counted a second time: every figure is read off the `RejectionReport` that
    travelled with the rows, which is the same object the caveats beside the table quote. The
    order is stated - participants in the order they were walked, which `Recordings.participants`
    sorts, and bands sorted by name so that two runs print the same lines (`RF-13`).
    """

    dataset: str
    version: str
    files_verified: int
    bytes_verified: int
    reports: list[RejectionReport] = field(default_factory=list)

    def saw(self, reported: Reported) -> Reported:
        """Keep what this participant's screening said, and hand the participant back unchanged."""
        self.reports.append(reported.screening)
        return reported

    @property
    def participants(self) -> tuple[str, ...]:
        return tuple(report.participant for report in self.reports)

    @property
    def considered(self) -> int:
        return sum(report.considered for report in self.reports)

    @property
    def rejected(self) -> int:
        return sum(report.rejected for report in self.reports)

    @property
    def kept(self) -> int:
        return self.considered - self.rejected

    @property
    def proportion(self) -> float:
        """Zero is a proportion and not an absence, which is `signal/rejection.py`'s own rule."""
        return self.rejected / self.considered if self.considered else 0.0

    @property
    def by_dropped(self) -> int:
        return sum(report.by_dropped for report in self.reports)

    @property
    def by_rms(self) -> int:
        return sum(report.by_rms for report in self.reports)

    @property
    def per_band(self) -> tuple[BandCount, ...]:
        """One count per difficulty band over the whole dataset, each band's own denominator.

        `Q-007`'s rule requires the proportion **per band** and never only as a total, and a walk
        over eighteen participants has eighteen counts of each band to add up. `BandCount` is
        `signal/rejection.py`'s own type, so the merged line is spelled by the module that spells
        the per-participant one.
        """
        merged: dict[str, list[int]] = {}
        for report in self.reports:
            for count in report.per_band:
                totals = merged.setdefault(count.band, [0, 0, 0, 0])
                totals[0] += count.considered
                totals[1] += count.rejected
                totals[2] += count.by_dropped
                totals[3] += count.by_rms
        return tuple(
            BandCount(
                band=band,
                considered=totals[0],
                rejected=totals[1],
                by_dropped=totals[2],
                by_rms=totals[3],
            )
            for band, totals in sorted(merged.items())
        )

    @property
    def footings_at_the_floor(self) -> tuple[str, ...]:
        """Participants whose reference window failed, so `RF-10`'s floor applies to them."""
        return tuple(report.participant for report in self.reports if report.footing.failed)

    def lines(self, rows: int, caveats: int) -> list[str]:
        """`RF-8`'s report: what was written, what was rejected and by which threshold.

        `rows` and `caveats` are what the writer said it wrote, not what this expected it to -
        the two are compared by the reader seeing them on the same screen, and by the test that
        asserts the agreement.
        """
        limits = self.reports[0].rule.declared()
        said = [
            f"{self.dataset} {self.version}: {len(self.participants)} participant(s), "
            f"{self.files_verified:,} file(s) and {self.bytes_verified:,} byte(s) verified "
            f"against the manifest before anything was read (ADR-0003 point 4)",
            f"{self.considered:,} epochs considered, {self.rejected:,} rejected "
            f"({100 * self.proportion:.2f}%), {self.kept:,} kept",
            f"  {self.by_dropped:,} by dropped samples ({limits['epoch_dropped_limit']}) "
            f"and {self.by_rms:,} by RMS ({limits['rms_limit_uv']}) - two thresholds that do not "
            f"come from the same place, and the caveats beside the table carry both",
            "rejected per difficulty band, which Q-007 requires and a total cannot replace:",
            *(f"  {count}" for count in self.per_band),
        ]
        if self.footings_at_the_floor:
            said.append(
                f"at RF-10's floor, no per-participant normalisation: "
                f"{', '.join(self.footings_at_the_floor)}"
            )
        said += [
            f"{rows:,} rows written over {self.kept:,} surviving epochs",
            f"{caveats:,} records beside them, carrying what these figures may not claim",
        ]
        return said


class ReportingError(ValueError):
    """A key that cannot be written once, with every row that disagrees named rather than the first.

    The same shape as `TableError` and `ProvenanceError`: `.problems`, because a caller fixing one
    should not discover the next on the following eleven-minute run.
    """

    def __init__(self, problems: Sequence[str]) -> None:
        self.problems = tuple(problems)
        super().__init__("; ".join(self.problems))


class Beside:
    """What belongs beside the table, gathered while the table's rows stream past it (`RF-6`).

    It is stateful on purpose and it is the only stateful thing in this layer. The rows stream -
    one participant is read, reported and written before the next is opened - so what goes in the
    second file is known only once the first has been written whole. Holding 149,640 rows to
    discover it afterwards would be holding the table in memory to avoid writing it twice.

    The order it returns is **stated and not incidental** (`RF-13`): the dataset-scope records
    first, in the order the declaration spells them, then one epoch's caveats after another in the
    order the epochs were reported, each in `Caveats`' own order.
    """

    def __init__(
        self,
        shared: frozenset[str] = SAME_ON_EVERY_ROW,
        of_the_table: frozenset[str] = OF_THE_EPOCH_S_TABLE,
    ) -> None:
        self.shared = shared
        self.of_the_table = of_the_table
        self._once: dict[str, str] = {}
        self._per_epoch: list[dict[str, str]] = []

    def rows_of(self, tables: Sequence[FeatureTable]) -> Iterator[dict[str, str]]:
        """Each table's rows, less what this gathers, yielded as they are read."""
        for table in tables:
            left_out = caveat_keys(table) | self.shared | self.of_the_table | MACHINE_PATHS
            self._gather(table)
            for row in table.rows:
                self._observe(row.declared(), table.source)
                yield _stripped(row, left_out)

    def records(self) -> list[dict[str, str]]:
        """Everything that belongs to the table rather than to a row, in the stated order."""
        return [
            {
                "scope": DATASET_SCOPE,
                "participant": "",
                "trial": "",
                "key": key,
                "value": value,
            }
            for key, value in self._once.items()
        ] + list(self._per_epoch)

    def _gather(self, table: FeatureTable) -> None:
        """One epoch's own keys and then its caveats, named by the participant and trial its rows
        already carry.

        `RF-4` as amended 2026-12-31. The table's own keys are read off the **first row's**
        declaration rather than from a list of values, so a key in `of_the_table` that this kind of
        table does not state is simply not recorded - which is what a floor table does with all ten
        of them. The order is the declaration's, after everything true of the whole dataset, because
        `RF-13` asks that the order be stated and not incidental.
        """
        stated = table.rows[0].declared() if table.rows else {}
        self._per_epoch += [
            {
                "scope": EPOCH_SCOPE,
                "participant": table.origin.participant,
                "trial": str(table.origin.trial),
                "key": key,
                "value": value,
            }
            for key, value in stated.items()
            if key in self.of_the_table
        ]
        self._per_epoch += [
            {
                "scope": EPOCH_SCOPE,
                "participant": table.origin.participant,
                "trial": str(table.origin.trial),
                "key": key,
                "value": value,
            }
            for key, value in table.caveats.declared().items()
        ]

    def _observe(self, declared: Mapping[str, str], where: str) -> None:
        """Hold every row to what the file beside the table says about it, or refuse."""
        problems = []
        for key in sorted(self.shared):
            if key not in declared:
                problems.append(
                    f"{where} does not state {key}, which is written once beside the table - a "
                    f"value written once has to be true of every row, and this row has no such key"
                )
                continue
            seen = self._once.setdefault(key, declared[key])
            if seen != declared[key]:
                problems.append(
                    f"{where} states {key} as {declared[key]!r} where an earlier row stated "
                    f"{seen!r}, so it is not the same on every row and cannot be written once"
                )
        if problems:
            raise ReportingError(problems)
