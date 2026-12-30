"""What the participant was doing, and what the label may **not** claim.

Story `#31` of `PRD-001`: requirements `RF-8`, `RF-9` and `RF-10`, criterion `CA-4`.

This module exists to refuse three things, and all three are documented defects rather than
hypotheticals.

## 1. Seven bands read as eight

The dataset is called *8-level*. The project's own founding specification repeats it — *"tarea de
cálculo mental con ocho niveles de dificultad"* — and it is wrong. There are **seven** Q-value
bands, Q1 `0.6-1.5` through Q7 `6.0-6.9`, ten questions each, seventy in total.

`DS-003`'s datasheet states the consequence:

> A pipeline that reads "8 levels" and expects eight task difficulties will either find seven, or
> will quietly train on baseline-versus-task while reporting an eight-class difficulty result.

So `difficulty_problems` compares the file against a **declared** shape and the mismatch is loud.
The seven is not a figure copied out of a datasheet to save reading one: it **is** the check, it
sits in one named constant with its source beside it, and the file is what has the last word.

*Corrected 2026-12-11, story `#50`, on the owner's closure of `Q-011`.* This section used to end
with *"and `baseline` as the eighth value of `difficulty_range`"*. **No events file of any of the 18
participants carries that value**, and this module refused all 18 because of it. The eighth level is
real and it is **a window delimited by a marker**, not a value of a column: the 60 s of fixation
that follow `started_tutorial_artihmetic`. `baseline_window` derives it, and `difficulty_problems`
now fails if `baseline` turns up as a *value*, because that would be a release this reader has never
seen.

## 1b. Rows that are not trials, tolerated

Half the rows of the real table carry `difficulty_range = n/a`, and this module used to report that
as "an absent difficulty is not a band". They are not unlabelled trials: `Q-009` established that
each question produces **two** rows — a **cue** when the input box appears, carrying no label, and
an **outcome** when the answer is confirmed, carrying the label — plus four block markers.

The fix is **not** to stop checking those rows. Every unlabelled row has to be either a cue — the
underscored spelling of a band present **in the same file** — or one of the dataset's four declared
block markers. Anything else is named and raises. A reader that accepts what it does not understand
is how the two-row structure went unnoticed for a day.

## 2. Training on gaps

Acquisition dropouts are annotated rather than removed. Annotated is better than silent, and it is
only better if somebody reads it, so dropout rows are separated into `annotations` and reach the
consumer there — requirement `RF-10`. **Nothing is dropped**: this module does not reject a trial,
repair anything or filter anything. That is preprocessing (`RF-9`), and `Q-007`'s thresholds —
closed 2026-12-22 — are applied by the layer that first computes a number, not here.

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
from neuroprofile.refusal import RefusalError

__all__ = [
    "BASELINE",
    "BASELINE_MARKER",
    "BASELINE_SECONDS",
    "BLOCK_MARKERS",
    "DIFFICULTY_FIELD",
    "DROPPED_SAMPLES_FIELD",
    "DROPOUT_STREAM",
    "DS003_DIFFICULTY",
    "MAY_NOT_CLAIM",
    "STREAM_COLUMN",
    "TRIAL_TYPE_FIELD",
    "TUTORIAL_FIELD",
    "BaselineWindow",
    "DifficultyShape",
    "Dropout",
    "Dropouts",
    "Event",
    "Events",
    "EventsError",
    "Label",
    "LabelKind",
    "baseline_window",
    "block_counts",
    "cue_form",
    "difficulty_problems",
    "dropouts",
    "read_events",
    "require_difficulty_shape",
]

DIFFICULTY_FIELD = "difficulty_range"
TRIAL_TYPE_FIELD = "trial_type"
TUTORIAL_FIELD = "istutorial"
BASELINE = "baseline"
"""The word, kept because it is what the dataset's README calls the block.

It is **not** a value of `DIFFICULTY_FIELD` in any of the 18 released participants. It is kept so
that `difficulty_problems` can fail by name if a release ever carries it there.
"""

BASELINE_MARKER = "started_tutorial_artihmetic"
"""The marker that opens `DS-003`'s baseline block.

Spelled with **the dataset's own typo** — *artihmetic* — because that is the literal string in every
`trial_type` column and in `task-arithmetic_events.json`'s level list. Correcting the spelling here
would make the reader look for a row that does not exist.
"""

BASELINE_SECONDS = 60.0
"""How long the fixation lasts, from the program that ran the experiment.

`singleShot(60000, self.DoRoutine)` in `mainExperiment.py` of `LMBooth/QT-arithmetic_study`, which
`DS-003`'s README links. Confirmed on all 18 participants to within 28 ms, and **not a parameter**:
`Q-011` fixed it, and the plausible wrong answer — stretching the window to the first trial — is
**66 s**, six of which are the first question on screen.
"""

BLOCK_MARKERS: frozenset[str] = frozenset(
    {
        BASELINE_MARKER,
        "finished_tutorial_arithmetic",
        "started_arithmetic",
        "finished_arithmetic",
    }
)
"""The four rows that mark a block rather than a question.

Read from `task-arithmetic_events.json`, the dataset's own column dictionary, which lists nineteen
`trial_type` levels: seven bands, seven cue spellings, `dropped_samples`, and these four. Only
`started_tutorial_artihmetic` carries the typo.
"""

DROPPED_SAMPLES_FIELD = "dropped_samples"
"""How many samples one dropout annotation says were lost. A column, and `DS-003`'s own count."""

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


class EventsError(RefusalError):
    """An events table cannot be read, or it does not have the shape it was declared to have.

    A `RefusalError` since `#176`: every problem it carries is about the table's own contents - a
    missing column, a band count that disagrees with `DS003_DIFFICULTY`, a cue with no outcome.
    """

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

    def labelled(self, field: str = DIFFICULTY_FIELD) -> tuple[Event, ...]:
        """The rows that carry a value in `field`.

        In `DS-003` these are the **outcome** rows, one per question — the moment the answer was
        confirmed. `Q-009`: they are not the rows an epoch is anchored to.
        """
        if field not in self.columns:
            raise KeyError(f"{self.source} has no column {field!r}; it has {list(self.columns)}")
        return tuple(trial for trial in self.trials if trial.fields[field] is not None)

    def unlabelled(self, field: str = DIFFICULTY_FIELD) -> tuple[Event, ...]:
        """The rows that carry no value in `field`: cues and block markers, in `DS-003`.

        Being unlabelled is not a defect here and it is not a licence either — every one of these
        has to be accounted for by name, which is what `difficulty_problems` does.
        """
        if field not in self.columns:
            raise KeyError(f"{self.source} has no column {field!r}; it has {list(self.columns)}")
        return tuple(trial for trial in self.trials if trial.fields[field] is None)

    def only_labelled(self, field: str = DIFFICULTY_FIELD) -> Events:
        """The same table narrowed to the rows that carry `field`, annotations kept.

        Added 2026-12-11, story `#50`, so that `labels` can stay **strict**. On `DS-003`'s real
        table, asking for the label of every row is the wrong question — half of them are cues and
        block markers — and the answer to the wrong question should not be a relaxed check. The
        caller narrows the table and `labels` then refuses a labelled row whose label is absent,
        which is a real defect rather than the structure.
        """
        return Events(
            source=f"{self.source} (rows carrying {field})",
            columns=self.columns,
            trials=self.labelled(field),
            annotations=self.annotations,
        )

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
    """The shape a difficulty column is declared to have, with where the declaration comes from.

    *Changed 2026-12-11, story `#50`.* The `baseline` field is gone. It declared the baseline as a
    **value** of `field`, which no events file carries; it is a window, and `baseline_marker` and
    `baseline_seconds` declare it as one.
    """

    field: str
    task_bands: int
    source: str
    baseline_marker: str = BASELINE_MARKER
    baseline_seconds: float = BASELINE_SECONDS
    block_markers: frozenset[str] = BLOCK_MARKERS


DS003_DIFFICULTY = DifficultyShape(
    field=DIFFICULTY_FIELD,
    task_bands=7,
    source=(
        "DS-003's README and Booth, Mehmood and Zeinali (2026), Bioengineering 13(7) 820: seven "
        "Q-value bands, Q1 0.6-1.5 to Q7 6.0-6.9. The dataset's name and the project "
        "specification both say eight, and the eighth is the baseline window, not a band"
    ),
)
"""`DS-003`'s declared shape. The file has the last word: a disagreement raises."""


@dataclass(frozen=True, slots=True)
class BaselineWindow:
    """The rest block of one recording, in seconds from the start of that recording."""

    start_s: float
    end_s: float
    marker: str
    source: str

    @property
    def duration_s(self) -> float:
        return self.end_s - self.start_s

    def __str__(self) -> str:
        return f"[{self.start_s:.6f}, {self.end_s:.6f}) s from {self.marker!r}"


@dataclass(frozen=True, slots=True)
class Dropout:
    """One acquisition dropout, as `DS-003` annotates it: when it happened and how much was lost.

    The dataset declares the same fact twice - `duration` in seconds and `dropped_samples` as a
    count - and this keeps both, because a fact declared twice is a fact that can be checked. At
    250 Hz one sample is 4 ms, so a three-sample dropout is a 0.012 s row; measured on all 18
    participants on 2026-12-13, **every one of the 9,032 rows agrees with itself**.
    """

    onset_s: float
    duration_s: float
    samples: int
    line: int

    @property
    def end_s(self) -> float:
        return self.onset_s + self.duration_s

    def declares_its_own_duration(self, rate_hz: float) -> bool:
        """Whether the seconds and the count say the same thing at this sampling rate."""
        return abs(self.duration_s - self.samples / rate_hz) < 1e-9

    def __str__(self) -> str:
        return f"{self.samples} samples at {self.onset_s:.6f} s (line {self.line})"


@dataclass(frozen=True, slots=True)
class Dropouts:
    """Every dropout of one recording, carrying the table they were read from.

    `source` is not decoration. A consumer that counts dropped samples inside a window has to be
    handed the annotations of **the same recording** as the windows, and this is what lets it check
    rather than trust: `signal/windows.py` refuses annotations whose source is not the trial
    table's. Without it, the honest-looking way to report zero dropped samples is to pass none.
    """

    source: str
    items: tuple[Dropout, ...]

    def __len__(self) -> int:
        return len(self.items)

    @property
    def samples(self) -> int:
        """Every dropped sample in the recording, which is **not** what any window may report."""
        return sum(dropout.samples for dropout in self.items)

    def disagreeing(self, rate_hz: float) -> tuple[Dropout, ...]:
        return tuple(
            dropout for dropout in self.items if not dropout.declares_its_own_duration(rate_hz)
        )

    def __str__(self) -> str:
        return f"{len(self.items)} annotations covering {self.samples} samples in {self.source}"


def dropouts(events: Events) -> Dropouts:
    """The dropout annotations `read_events` kept, read as counts rather than as rows.

    **Rows are not samples.** `DS-003` carries **9,032 annotation rows covering 18,543 samples**
    across the 18 participants, from 159 rows (236 samples) in `sub-001` to 1,082 rows (2,897
    samples) in `sub-008` - measured 2026-12-13, when story `#62` found that earlier counts in this
    repository had reported the row count as if it were the sample count. Nothing is rejected here
    and nothing is rejected in any layer that exists: `RF-6`. `Q-007` closed on 2026-12-22 with a
    per-epoch threshold of 35 dropped samples, which is read from counts like these and applied
    nowhere yet.
    """
    problems: list[str] = []
    parsed: list[Dropout] = []
    for row in events.annotations:
        if DROPPED_SAMPLES_FIELD not in row.fields:
            problems.append(
                f"line {row.number} is a dropout annotation and the table has no "
                f"{DROPPED_SAMPLES_FIELD!r} column, so how much was lost is not recorded; it has "
                f"{list(events.columns)}"
            )
            continue
        written = row.fields[DROPPED_SAMPLES_FIELD]
        if written is None or not written.strip().isdigit():
            problems.append(
                f"line {row.number} declares {DROPPED_SAMPLES_FIELD}={written!r}, which is not a "
                "count of samples. A dropout whose size cannot be read is not counted as zero"
            )
            continue
        parsed.append(
            Dropout(
                onset_s=row.onset_s,
                duration_s=row.duration_s,
                samples=int(written.strip()),
                line=row.number,
            )
        )
    if problems:
        raise EventsError(events.source, problems)
    return Dropouts(source=events.source, items=tuple(parsed))


def cue_form(band: str) -> str:
    """How a cue row spells a band.

    Derived from the band the file itself carries — `0.6-1.5` becomes `0_6_1_5` — and not matched
    against a pattern this repository invented. That is the substitution the conversion package
    applied (`LMBooth/QT-arithmetic_study`, `conversion_package`), and deriving it rather than
    guessing it means a release that spells cues differently is **refused** instead of silently
    mis-read.
    """
    return band.replace(".", "_").replace("-", "_")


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
    """Where the file's difficulty column disagrees with the shape it was declared to have.

    *Rewritten 2026-12-11, story `#50`.* It used to refuse the real table twice over: once for
    expecting `baseline` among the values, and once for reading the cue rows as unlabelled trials.
    It now checks the labelled rows against the declared band count, and **accounts for every
    unlabelled row by name** rather than tolerating it.
    """
    if not events.has(shape.field):
        return [
            f"there is no {shape.field!r} column, so no difficulty label can be read; "
            f"it has {list(events.columns)}"
        ]

    labelled = events.labelled(shape.field)
    if not labelled:
        return [
            f"no row carries a {shape.field}, so there is no difficulty label in this table at "
            f"all. {len(events.trials)} trial row(s) were read and every one is n/a"
        ]

    bands = sorted({value for row in labelled if (value := row.fields[shape.field]) is not None})
    problems: list[str] = []

    if BASELINE in bands:
        problems.append(
            f"{BASELINE!r} is a value of {shape.field} in this table. Q-011 established that "
            f"DS-003's baseline is a window - {shape.baseline_seconds:g} s from "
            f"{shape.baseline_marker!r} - and not a value of this column, so this file has a "
            "shape no reader here has seen. Refusing rather than guessing which it is"
        )
    task_bands = [band for band in bands if band != BASELINE]
    if len(task_bands) != shape.task_bands:
        problems.append(
            f"{shape.field} has {len(task_bands)} task band(s) and {shape.task_bands} were "
            f"declared. Found: {task_bands}. Declared by: {shape.source}"
        )

    problems.extend(_unaccounted_rows(events, shape, task_bands))
    return problems


def _unaccounted_rows(
    events: Events, shape: DifficultyShape, task_bands: Sequence[str]
) -> list[str]:
    """Unlabelled rows that are neither a cue of a present band nor a declared block marker.

    This is the check that replaces the old "an absent difficulty is not a band". Being unlabelled
    is expected in `DS-003`; being unlabelled **and unexplained** is not.
    """
    if not events.has(TRIAL_TYPE_FIELD):
        return [
            f"there is no {TRIAL_TYPE_FIELD!r} column, so the rows with no {shape.field} cannot "
            f"be accounted for; it has {list(events.columns)}"
        ]
    expected = {cue_form(band) for band in task_bands} | set(shape.block_markers)
    unexplained: dict[str, int] = {}
    for row in events.unlabelled(shape.field):
        kind = row.fields[TRIAL_TYPE_FIELD]
        name = "n/a" if kind is None else kind
        if name not in expected:
            unexplained[name] = unexplained.get(name, 0) + 1
    if not unexplained:
        return []
    listing = ", ".join(f"{name!r} x{count}" for name, count in sorted(unexplained.items()))
    problem = (
        f"{sum(unexplained.values())} row(s) carry no {shape.field} and are neither a cue of a "
        f"band in this file nor one of the declared block markers "
        f"{sorted(shape.block_markers)}: {listing}"
    )
    if task_bands:
        example = task_bands[0]
        problem += (
            f". A cue is a band with '.' and '-' written as '_', so {example!r} would be "
            f"{cue_form(example)!r} - see Q-009"
        )
    return [problem]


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
    return tuple(
        sorted(
            {
                value
                for row in events.labelled(shape.field)
                if (value := row.fields[shape.field]) is not None
            }
        )
    )


def baseline_window(events: Events, shape: DifficultyShape = DS003_DIFFICULTY) -> BaselineWindow:
    """The rest block, derived from its marker and from nothing else. Criterion `CA-9`.

    `[onset(started_tutorial_artihmetic), +60 s)`. The plausible wrong answer is to stretch the
    window to the first trial, and it is wrong by exactly the six seconds the first question spent
    on screen: the first cue lands **66 s** after the marker, not 60, in every one of the 18
    participants. So this function never looks at a trial.
    """
    if not events.has(TRIAL_TYPE_FIELD):
        raise EventsError(
            events.source,
            [
                f"there is no {TRIAL_TYPE_FIELD!r} column, so the baseline marker "
                f"{shape.baseline_marker!r} cannot be found; it has {list(events.columns)}"
            ],
        )
    marks = [row for row in events.trials if row.fields[TRIAL_TYPE_FIELD] == shape.baseline_marker]
    if not marks:
        raise EventsError(
            events.source,
            [
                f"no row has {TRIAL_TYPE_FIELD} == {shape.baseline_marker!r}, so this recording "
                "has no baseline window. Q-011 derives it from that marker and from nothing "
                "else, so there is nothing to fall back on"
            ],
        )
    if len(marks) > 1:
        lines = [row.number for row in marks]
        raise EventsError(
            events.source,
            [
                f"{len(marks)} rows have {TRIAL_TYPE_FIELD} == {shape.baseline_marker!r}, on "
                f"line(s) {lines}. Taking either one would move the whole window, and DS-003 is "
                "known to carry duplicate block markers - sub-006 and sub-008 each have a second "
                "started_arithmetic. Refusing rather than choosing one"
            ],
        )
    start = marks[0].onset_s
    return BaselineWindow(
        start_s=start,
        end_s=start + shape.baseline_seconds,
        marker=shape.baseline_marker,
        source=(
            f"singleShot({shape.baseline_seconds * 1000:.0f}, DoRoutine) in mainExperiment.py of "
            "LMBooth/QT-arithmetic_study, linked by DS-003's README; confirmed on all 18 "
            "participants to within 28 ms (Q-011, closed 2026-12-11)"
        ),
    )


def block_counts(events: Events, shape: DifficultyShape = DS003_DIFFICULTY) -> dict[str, int]:
    """How many labelled rows are tutorial and how many are the experiment. `Q-010`'s footing.

    `Q-010` decided that the tutorial items are **in**, with 70 as the primary footing and 63
    reported beside it. Neither number means anything unless it can be counted, so this reports
    all three and asserts none of them: a count below the protocol's can mean a truncated file or
    the dropouts `RF-10` exposes, and `trial_counts` says the same thing about bands.
    """
    if not events.has(TUTORIAL_FIELD):
        raise EventsError(
            events.source,
            [
                f"there is no {TUTORIAL_FIELD!r} column, so the tutorial items cannot be told "
                f"from the experiment's and Q-010's footing cannot be reported; it has "
                f"{list(events.columns)}"
            ],
        )
    labelled = events.labelled(shape.field)
    tutorial = sum(1 for row in labelled if row.fields[TUTORIAL_FIELD] == "true")
    return {
        "labelled": len(labelled),
        "tutorial": tutorial,
        "main": len(labelled) - tutorial,
    }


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
