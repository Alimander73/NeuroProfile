"""What the participant was doing, and what the label may **not** claim.

Story `#31` of `PRD-001`: requirements `RF-8`, `RF-9` and `RF-10`, criterion `CA-4`.

This module exists to refuse three things, and all three are documented defects rather than
hypotheticals.

## 1. Seven bands read as eight

The dataset is called *8-level*. The project's own founding specification repeats it — *"tarea de
cálculo mental con ocho niveles de dificultad"* — and it is wrong. `DS-003`'s README and the
publication by one of its own authors agree: **seven Q-value bands plus a baseline.** Q1 `0.6-1.5`
through Q7 `6.0-6.9`, ten questions each, seventy in total, and `baseline` as the eighth value of
`difficulty_range`.

`DS-003`'s datasheet states the consequence:

> A pipeline that reads "8 levels" and expects eight task difficulties will either find seven, or
> will quietly train on baseline-versus-task while reporting an eight-class difficulty result.

So `difficulty_problems` compares the file against a **declared** shape and the mismatch is loud.
The seven is not a figure copied out of a datasheet to save reading one: it **is** the check, it
sits in one named constant with its source beside it, and the file is what has the last word.

## 2. Training on gaps

Acquisition dropouts are annotated rather than removed. Annotated is better than silent, and it is
only better if somebody reads it, so dropout rows are separated into `annotations` and reach the
consumer there — requirement `RF-10`. **Nothing is dropped**: this module does not reject a trial,
repair anything or filter anything. That is preprocessing, and `Q-007` is open (`RF-9`).

## 3. A proxy presented as a measurement

`Q-002` closed in two levels. The **construct** this product models is cognitive load relative to
the individual's own capacity. The **label this dataset carries** is `difficulty_range`: a property
of the *question*, computed before any participant saw it, identical for everyone. The publication
says it in nearly this repository's own words — *"not a direct measurement of each participant's
experienced cognitive load."*

**No datasheet in this repository documents a label for the construct.** So a `Label` cannot be
obtained from this module without naming its `LabelKind`, and the kind carries the sentence saying
what it may not claim. Raw values are available through `values_of`; a *label* is not available
without stating what kind of quantity it is.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from neuroprofile.data.tsv import TableError, read_table

__all__ = [
    "BASELINE",
    "DIFFICULTY_FIELD",
    "DROPOUT_STREAM",
    "DS003_DIFFICULTY",
    "MAY_NOT_CLAIM",
    "STREAM_COLUMN",
    "TRIAL_TYPE_FIELD",
    "DifficultyShape",
    "Event",
    "Events",
    "EventsError",
    "Label",
    "LabelKind",
    "difficulty_problems",
    "read_events",
    "require_difficulty_shape",
]

DIFFICULTY_FIELD = "difficulty_range"
TRIAL_TYPE_FIELD = "trial_type"
BASELINE = "baseline"

STREAM_COLUMN = "marker_stream"
DROPOUT_STREAM = "UoHDataOffsetStream"
"""The stream `DS-003` annotates acquisition dropouts in.

**Not read from the real file.** `DS-003` is not downloaded. Its datasheet records that *"events
also carry a `marker_stream` column"* and that *"acquisition dropouts are annotated in a
`UoHDataOffsetStream`"*, and this module's reading of how those two sentences fit together is a
hypothesis: rows whose `marker_stream` is this value are annotations, not trials.

The direction of the error is chosen. If the hypothesis is wrong, the dropout rows stay trials,
their `difficulty_range` is not one of the seven bands, and `difficulty_problems` **fails loudly**
with the offending values in the message. What cannot happen is a dropout being silently counted as
a trial of a real band. Criterion `CA-8` settles it.
"""


class LabelKind(StrEnum):
    """What kind of quantity a label is. Naming it is mandatory; see `MAY_NOT_CLAIM`."""

    NOMINAL_ITEM_DIFFICULTY = "nominal item difficulty"
    CONDITION = "experimental condition"


MAY_NOT_CLAIM: Mapping[LabelKind, str] = {
    LabelKind.NOMINAL_ITEM_DIFFICULTY: (
        "a property of the question, computed before any participant saw it and identical for "
        "everyone. Never a measurement of experienced cognitive load, and never evidence about "
        "the construct Q-002 names - cognitive load relative to the individual's own capacity - "
        "for which no datasheet in this repository documents a label."
    ),
    LabelKind.CONDITION: (
        "what the participant was asked to do, not what they experienced. A model that "
        "discriminates it discriminates the task, not the person's state."
    ),
}


class EventsError(ValueError):
    """An events table cannot be read, or it does not have the shape it was declared to have."""

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source}:\n{listing}")


@dataclass(frozen=True, slots=True)
class Label:
    """A label value that cannot travel without its field and what it may not claim."""

    field: str
    kind: LabelKind
    value: str

    @property
    def may_not_claim(self) -> str:
        return MAY_NOT_CLAIM[self.kind]

    def __str__(self) -> str:
        return f"{self.field}={self.value} ({self.kind})"


@dataclass(frozen=True, slots=True)
class Event:
    """One row of `*_events.tsv`: when, how long, and every column as the file holds it."""

    number: int
    onset_s: float
    duration_s: float
    fields: Mapping[str, str | None]

    def value_of(self, field: str) -> str | None:
        if field not in self.fields:
            raise KeyError(f"line {self.number} has no column {field!r}")
        return self.fields[field]


@dataclass(frozen=True, slots=True)
class Events:
    """The trials of one recording, with the dropout annotations kept beside them."""

    source: str
    columns: tuple[str, ...]
    trials: tuple[Event, ...]
    annotations: tuple[Event, ...]

    def __len__(self) -> int:
        """How many trials. Annotations are not trials and are not counted here."""
        return len(self.trials)

    def has(self, field: str) -> bool:
        return field in self.columns

    def values_of(self, field: str) -> tuple[str | None, ...]:
        """Every trial's raw value for a column, in file order. No type is attached."""
        if field not in self.columns:
            raise KeyError(f"{self.source} has no column {field!r}; it has {list(self.columns)}")
        return tuple(trial.fields[field] for trial in self.trials)

    def labels(self, field: str, *, kind: LabelKind) -> tuple[Label, ...]:
        """Labels for a column, which requires naming what kind of quantity it is.

        Requirement `RF-9`. The `kind` is not inferred from the column name and has no default:
        a caller that wants a label has to say what it is a label *of*, and the kind then carries
        the sentence saying what it may not claim. `values_of` is there for anyone who only wants
        the strings.
        """
        values = self.values_of(field)
        missing = sum(1 for value in values if value is None)
        if missing:
            raise EventsError(
                self.source,
                [
                    f"{field} is n/a on {missing} trial(s), so it cannot be a label. "
                    "An absent label is not a class."
                ],
            )
        return tuple(Label(field=field, kind=kind, value=value) for value in values if value)


@dataclass(frozen=True, slots=True)
class DifficultyShape:
    """The shape a difficulty column is declared to have, with where the declaration comes from."""

    field: str
    baseline: str
    task_bands: int
    source: str


DS003_DIFFICULTY = DifficultyShape(
    field=DIFFICULTY_FIELD,
    baseline=BASELINE,
    task_bands=7,
    source=(
        "DS-003's README and Booth, Mehmood and Zeinali (2026), Bioengineering 13(7) 820: "
        "seven Q-value bands, Q1 0.6-1.5 to Q7 6.0-6.9, plus a baseline. The dataset's name and "
        "the project specification both say eight, and both are wrong"
    ),
)
"""`DS-003`'s declared shape. The file has the last word: a disagreement raises."""


def read_events(path: Path) -> Events:
    """The events of one recording. Raises `EventsError` listing every problem."""
    try:
        table = read_table(path)
    except TableError as error:
        raise EventsError(error.source, error.problems) from error

    problems: list[str] = []
    missing = [column for column in ("onset", "duration") if not table.has(column)]
    if missing:
        raise EventsError(
            table.source,
            [
                f"BIDS requires the column(s) {missing} in an events table; "
                f"it has {list(table.columns)}"
            ],
        )

    trials: list[Event] = []
    annotations: list[Event] = []
    for row in table:
        onset = _seconds(row.fields.get("onset"), "onset", row.number, problems)
        duration = _seconds(row.fields.get("duration"), "duration", row.number, problems)
        if onset is None or duration is None:
            continue
        event = Event(
            number=row.number, onset_s=onset, duration_s=duration, fields=dict(row.fields)
        )
        if row.fields.get(STREAM_COLUMN) == DROPOUT_STREAM:
            annotations.append(event)
        else:
            trials.append(event)

    if not trials and not problems:
        problems.append(
            "every row is a dropout annotation and none is a trial. "
            "Nothing was dropped - there was nothing to drop"
        )
    if problems:
        raise EventsError(table.source, problems)
    return Events(
        source=table.source,
        columns=table.columns,
        trials=tuple(trials),
        annotations=tuple(annotations),
    )


def difficulty_problems(events: Events, shape: DifficultyShape = DS003_DIFFICULTY) -> list[str]:
    """Where the file's difficulty column disagrees with the shape it was declared to have."""
    if not events.has(shape.field):
        return [
            f"there is no {shape.field!r} column, so no difficulty label can be read; "
            f"it has {list(events.columns)}"
        ]

    values = events.values_of(shape.field)
    absent = sum(1 for value in values if value is None)
    if absent:
        present = sorted({value for value in values if value is not None})
        return [
            f"{shape.field} is n/a on {absent} of {len(values)} trial(s). An absent difficulty is "
            f"not a band, and it is not the baseline either. The {len(present)} value(s) that are "
            f"present: {present}. If most rows are unlabelled, the table may not hold one row per "
            "trial - see Q-008"
        ]

    distinct = {value for value in values if value is not None}
    bands = sorted(distinct - {shape.baseline})
    problems: list[str] = []
    if shape.baseline not in distinct:
        problems.append(
            f"{shape.baseline!r} is not among the {shape.field} values. Without it, a model "
            f"trained here is discriminating task difficulty only, and the eighth level of the "
            f"dataset's own name is the baseline. Found: {sorted(distinct)}"
        )
    if len(bands) != shape.task_bands:
        problems.append(
            f"{shape.field} has {len(bands)} task band(s) beside {shape.baseline!r}, and "
            f"{shape.task_bands} were declared. Found: {bands}. "
            f"Declared by: {shape.source}"
        )
    return problems


def require_difficulty_shape(
    events: Events, shape: DifficultyShape = DS003_DIFFICULTY
) -> tuple[str, ...]:
    """The task bands, in sorted order, or `EventsError`. The loud failure `RF-8` asks for.

    Raises rather than returning a flag so that a pipeline reading eight bands where seven were
    declared stops instead of reporting an eight-class result.
    """
    problems = difficulty_problems(events, shape)
    if problems:
        raise EventsError(events.source, problems)
    values = {value for value in events.values_of(shape.field) if value is not None}
    return tuple(sorted(values - {shape.baseline}))


def trial_counts(events: Events, field: str = DIFFICULTY_FIELD) -> dict[str, int]:
    """How many trials carry each value, for a human to read.

    Deliberately not a check. `DS-003`'s README says ten questions per band, and a count below ten
    can mean a truncated file **or** a legitimate consequence of the dropouts `RF-10` exposes.
    Reporting the counts lets somebody tell which; asserting them would make the second case look
    like the first.
    """
    counts: dict[str, int] = {}
    for value in events.values_of(field):
        if value is not None:
            counts[value] = counts.get(value, 0) + 1
    return counts


def _seconds(raw: str | None, column: str, line: int, problems: list[str]) -> float | None:
    if raw is None:
        problems.append(f"line {line}: {column} is n/a, and an event without it has no place")
        return None
    try:
        value = float(raw)
    except ValueError:
        problems.append(f"line {line}: {column} is {raw!r}, which is not a number of seconds")
        return None
    if column == "duration" and value < 0:
        problems.append(f"line {line}: duration is {value}, and an event cannot last less than 0")
        return None
    if column == "onset" and value < 0:
        problems.append(
            f"line {line}: onset is {value}. BIDS measures onset from the start of the "
            "recording, so a negative one is an event before the recording began"
        )
        return None
    return value
