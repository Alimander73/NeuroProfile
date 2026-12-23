"""Where one trial is, in seconds, and the row it is **not** anchored to.

Story `#59` of `PRD-002`: requirements `RF-2`, `RF-3`, `RF-4` and the part of `RF-8` that is about
the table; criteria `CA-1`, `CA-2` and `CA-3`.

This module reads no sample and opens no file. It takes the `Events` that
[`events.py`](events.py) read and writes the **trial table**: one record per question, saying
between which two seconds the participant was doing the arithmetic, which band it was, what they
answered and whether it was a tutorial item. Cutting signal out of those seconds is story `#60`.

## Why a whole module exists to compute `onset - 6`

Because this repository already got it wrong, and the wrong version looked right. For most of
2026-12-10 its documents stated that the underscored row of `DS-003`'s events table was the
question's onset. It is **the input box appearing, six seconds after the question**, and the
question's own onset is marked by nothing at all. So:

| Row of a pair | What it marks | What it carries |
| --- | --- | --- |
| underscored, `0_6_1_5` | the **cue**: the input box appears | nothing but `response_time` |
| dotted, `0.6-1.5` | the answer is confirmed | `difficulty_range`, `outcome`, `istutorial` |

A six-second window from the row that carries the label covers the period **after the answer**. The
label is present, the duration is 6 s, a number comes out, and the number is about the wrong
seconds. `Q-009` closed on the rule this module implements and `CA-1` is where it stops being
prose: **an epoch is never anchored on the row that carries the label.**

## What it refuses, and why each refusal is a defect that was met rather than imagined

- **A cue with no paired outcome** (`CA-2`). Dropping it silently changes the denominator of every
  later number, and a per-band count that is quietly 69 instead of 70 is unfalsifiable afterwards.
- **A trial outside every block, or a block that never closes.** A missing block marker means the
  trials around it belong to no block, and the tutorial footing of `Q-010` is counted per block.
- **A tutorial flag that disagrees with the block the trial sits in.** Two sources say the same
  thing in `DS-003` - the `istutorial` column and the block brackets - and `CLAUDE.md`'s rule for
  one fact declared twice is that the two must be asserted to agree.
- **A calc window that would begin before second 0**, which BIDS makes exactly "before the
  recording starts". It is visible in the table without reading a byte of signal, so it is refused
  here; `#60` still has to check the window against the samples that actually exist.

## What it does *not* decide

Nothing is rejected for quality, by this module or by any other in this layer: `PRD-002` §3 rejects
nothing, which was the condition under which this epic could run while `Q-007` was open, and remains
true after its closure on 2026-12-22. The
counts are reported and asserted nowhere: a band with nine trials instead of ten can be a truncated
file or a legitimate consequence of the dropouts `PRD-001` exposes, and only a human can tell which.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from enum import StrEnum

from neuroprofile.data.events import (
    BASELINE_MARKER,
    BLOCK_MARKERS,
    DS003_DIFFICULTY,
    TRIAL_TYPE_FIELD,
    TUTORIAL_FIELD,
    DifficultyShape,
    Event,
    Events,
    EventsError,
    Label,
    LabelKind,
    cue_form,
    difficulty_problems,
)
from neuroprofile.data.tsv import NOT_APPLICABLE

__all__ = [
    "CALC_SECONDS",
    "CLOSES_BLOCK",
    "FINISHED_MAIN",
    "FINISHED_TUTORIAL",
    "OPENS_BLOCK",
    "STARTED_MAIN",
    "TUTORIAL_VALUES",
    "Block",
    "BlockSpan",
    "Trial",
    "TrialTable",
    "TutorialItems",
    "trial_problems",
    "trial_table",
]

CALC_SECONDS = 6.0
"""How long the question was on screen before the cue. **Not a parameter.**

`singleShot(6000, DoAnswerInputRoutine)` in `mainExperiment.py` of `LMBooth/QT-arithmetic_study`,
the program that ran the experiment; `--trial-duration` defaults to the same 6.0 in the authors'
`build_trial_table.py`, described as *"Expected calculation window duration in seconds before each
cue marker"*, and their default profile epochs `window_mode: calc_fixed`, `fixed_window_s: 6.0`.

`Q-009` fixed it on 2026-12-10: *a different window length is a different experiment, not a
different setting*. The 3 s / 50 % overlap profile the authors also ship stays available as an
experiment under `workflow.md`'s *Experiments are not stories*, never as a value of this constant.
"""

FINISHED_TUTORIAL = "finished_tutorial_arithmetic"
STARTED_MAIN = "started_arithmetic"
FINISHED_MAIN = "finished_arithmetic"

TUTORIAL_VALUES: Mapping[str, bool] = {"true": True, "false": False}
"""How `DS-003` spells the tutorial flag. Anything else is a file this reader has not seen."""


class Block(StrEnum):
    """The two blocks of `DS-003`'s protocol. A trial belongs to exactly one of them."""

    TUTORIAL = "tutorial"
    MAIN = "main"


OPENS_BLOCK: Mapping[str, Block] = {
    BASELINE_MARKER: Block.TUTORIAL,
    STARTED_MAIN: Block.MAIN,
}
"""Which marker opens which block.

`started_tutorial_artihmetic` opens the tutorial block **and** the baseline window inside it: the
first 60 s of that block are the fixation `Q-011` derived, and the tutorial items come after. The
two readings do not compete - `baseline_window` never looks at a trial, and this module never looks
at the fixation.
"""

CLOSES_BLOCK: Mapping[str, Block] = {
    FINISHED_TUTORIAL: Block.TUTORIAL,
    FINISHED_MAIN: Block.MAIN,
}
"""Which marker closes which block. Together with `OPENS_BLOCK`, exactly `BLOCK_MARKERS`."""


class TutorialItems(StrEnum):
    """Whether the seven tutorial items are in the table. `Q-010`'s footing, named out loud.

    `Q-010` decided on 2026-12-11 that they are **in**, with 70 as the primary footing and 63
    reported beside it. `RF-4` asks that neither number be reachable without naming it, so this
    enum has no default anywhere and `trial_table` takes it keyword-only: a caller that wants 63
    says 63, and a reader of that call site can see which footing a later number stands on.
    """

    INCLUDED = "included"
    EXCLUDED = "excluded"


@dataclass(frozen=True, slots=True)
class Trial:
    """One question, in seconds from the start of the recording.

    Both windows are half-open, `[start, end)`, so that two consecutive windows never share a
    sample. `calc_end_s` **is** `cue_onset_s`: the six seconds end where the input box appears.
    """

    index: int
    band: str
    field: str
    block: Block
    is_tutorial: bool
    cue_onset_s: float
    calc_start_s: float
    calc_end_s: float
    answer_start_s: float
    answer_end_s: float
    cue_line: int
    outcome_line: int

    @property
    def calc_duration_s(self) -> float:
        return self.calc_end_s - self.calc_start_s

    @property
    def answer_duration_s(self) -> float:
        """The answer window's length, which is the cue row's `response_time`.

        Typing time, not reaction time: measured over `DS-003`'s 1,260 trials it runs from 0.282 s
        to 62.8 s, so it cannot contain the 6 s presentation and the labelled row sits an arbitrary
        distance after the arithmetic.
        """
        return self.answer_end_s - self.answer_start_s

    def label(self, *, kind: LabelKind) -> Label:
        """This trial's label, which requires naming what kind of quantity it is.

        The same rule as `Events.labels`, for the same reason: `DS-003`'s `difficulty_range` is a
        property of the question, computed before any participant saw it, and no datasheet in this
        repository documents a label for the construct `Q-002` names.
        """
        return Label(field=self.field, kind=kind, value=self.band)

    def __str__(self) -> str:
        return (
            f"trial {self.index} ({self.band}, {self.block}"
            f"{', tutorial' if self.is_tutorial else ''}): "
            f"calc [{self.calc_start_s:.6f}, {self.calc_end_s:.6f}) s"
        )


@dataclass(frozen=True, slots=True)
class BlockSpan:
    """One block as the markers delimit it, **including one that contains no trial**.

    `sub-006` and `sub-008` each carry a second `started_arithmetic`, and measured on the real copy
    it sits *after* `finished_arithmetic` with no cue following it: it opens a block that contains
    nothing. Recording it as an empty span is the explicit handling `RF-8` asks for - the duplicate
    is reported, no trial changes block, and nothing is chosen between two markers by position.
    """

    kind: Block
    opened_by: str
    opened_on_line: int
    opened_at_s: float
    closed_at_s: float | None
    trials: int

    @property
    def is_empty(self) -> bool:
        return self.trials == 0

    def __str__(self) -> str:
        closed = "never closed" if self.closed_at_s is None else f"{self.closed_at_s:.6f} s"
        return (
            f"{self.kind} block from {self.opened_by!r} at {self.opened_at_s:.6f} s "
            f"(line {self.opened_on_line}) to {closed}, {self.trials} trial(s)"
        )


@dataclass(frozen=True, slots=True)
class TrialTable:
    """The trials of one recording, with the footing they were counted on written on them."""

    source: str
    trials: tuple[Trial, ...]
    tutorial: TutorialItems
    blocks: tuple[BlockSpan, ...]
    calc_seconds: float = CALC_SECONDS

    def __len__(self) -> int:
        return len(self.trials)

    def counts(self) -> dict[str, int]:
        """How many trials, of which tutorial and main. `Q-010`'s three numbers, reported.

        On the full table of a `DS-003` participant these are 70, 7 and 63. Asserted nowhere: a
        count below the protocol's can mean a truncated file or the dropouts `PRD-001` exposes.
        """
        tutorial = sum(1 for trial in self.trials if trial.is_tutorial)
        return {
            "trials": len(self.trials),
            "tutorial": tutorial,
            "main": len(self.trials) - tutorial,
        }

    def bands(self) -> tuple[str, ...]:
        return tuple(sorted({trial.band for trial in self.trials}))

    def empty_blocks(self) -> tuple[BlockSpan, ...]:
        """The blocks that contain no trial, so a caller can see the duplicate marker."""
        return tuple(span for span in self.blocks if span.is_empty)

    def labels(self, *, kind: LabelKind) -> tuple[Label, ...]:
        """Every trial's label, in table order, each carrying what it may not claim."""
        return tuple(trial.label(kind=kind) for trial in self.trials)


def trial_problems(events: Events, shape: DifficultyShape = DS003_DIFFICULTY) -> list[str]:
    """Everything that stops a trial table being derived from this events table.

    An empty list means `trial_table` will return one. The list is what `trial_table` raises with,
    exposed separately for the same reason `difficulty_problems` is: a test can read the message
    without catching an exception, and a message nobody reads is not a refusal.
    """
    return _derive(events, shape)[2]


def trial_table(
    events: Events,
    *,
    tutorial: TutorialItems,
    shape: DifficultyShape = DS003_DIFFICULTY,
) -> TrialTable:
    """The trial table of one recording, or `EventsError` listing every problem at once.

    `tutorial` is keyword-only and has no default: requirement `RF-4`. `INCLUDED` is `Q-010`'s
    primary footing and `EXCLUDED` is the 63 reported beside it, and neither arrives by accident.
    """
    trials, blocks, problems = _derive(events, shape)
    if problems:
        raise EventsError(events.source, problems)
    kept = (
        trials
        if tutorial is TutorialItems.INCLUDED
        else tuple(trial for trial in trials if not trial.is_tutorial)
    )
    return TrialTable(
        source=events.source,
        trials=kept,
        tutorial=tutorial,
        blocks=blocks,
        calc_seconds=CALC_SECONDS,
    )


@dataclass(slots=True)
class _OpenBlock:
    """A block being walked. Mutable on purpose; it becomes a frozen `BlockSpan` at the end."""

    kind: Block
    opened_by: str
    opened_on_line: int
    opened_at_s: float
    closed_at_s: float | None = None
    cues: list[Event] = field(default_factory=list)

    def frozen(self) -> BlockSpan:
        return BlockSpan(
            kind=self.kind,
            opened_by=self.opened_by,
            opened_on_line=self.opened_on_line,
            opened_at_s=self.opened_at_s,
            closed_at_s=self.closed_at_s,
            trials=len(self.cues),
        )


def _derive(
    events: Events, shape: DifficultyShape
) -> tuple[tuple[Trial, ...], tuple[BlockSpan, ...], list[str]]:
    """Walk the table once, pair the rows, and build the trials. The whole module, in order."""
    missing = [
        column
        for column in (TRIAL_TYPE_FIELD, shape.field, TUTORIAL_FIELD)
        if not events.has(column)
    ]
    if missing:
        return (
            (),
            (),
            [
                f"a trial table needs the column(s) {missing}, and this table has "
                f"{list(events.columns)}. Q-009's rule is written in terms of them: the cue is a "
                f"{TRIAL_TYPE_FIELD}, the label is a {shape.field}, and Q-010's footing is a "
                f"{TUTORIAL_FIELD}"
            ],
        )

    shape_problems = difficulty_problems(events, shape)
    if shape_problems:
        return (
            (),
            (),
            [
                "the events table does not have the shape a trial table is derived from, so no "
                "trial was paired. What is wrong with it:",
                *shape_problems,
            ],
        )

    problems: list[str] = []
    spans, cues, outcomes, block_of = _walk(events, shape, problems)
    pairs = _pair_fifo(cues, outcomes, events.source, problems)
    trials = _build(pairs, block_of, shape, problems)
    return trials, tuple(span.frozen() for span in spans), problems


def _walk(
    events: Events, shape: DifficultyShape, problems: list[str]
) -> tuple[list[_OpenBlock], list[tuple[Event, str]], list[tuple[Event, str]], dict[int, Block]]:
    """One pass in file order: open and close blocks, and sort the rows into cues and outcomes."""
    bands_by_cue = _bands_by_cue(events, shape, problems)
    spans: list[_OpenBlock] = []
    cues: list[tuple[Event, str]] = []
    outcomes: list[tuple[Event, str]] = []
    block_of: dict[int, Block] = {}
    standing: _OpenBlock | None = None

    for row in events.trials:
        written = row.fields[TRIAL_TYPE_FIELD]
        marker = NOT_APPLICABLE if written is None else written
        if marker in OPENS_BLOCK:
            if standing is not None:
                problems.append(
                    f"line {row.number}: {marker!r} opens the {OPENS_BLOCK[marker]} block while "
                    f"the {standing.kind} block opened on line {standing.opened_on_line} is still "
                    "open. A block that never closes means a missing block marker, and the trials "
                    "around it belong to neither block"
                )
            standing = _OpenBlock(
                kind=OPENS_BLOCK[marker],
                opened_by=marker,
                opened_on_line=row.number,
                opened_at_s=row.onset_s,
            )
            spans.append(standing)
            continue
        if marker in CLOSES_BLOCK:
            if standing is None:
                problems.append(
                    f"line {row.number}: {marker!r} closes a {CLOSES_BLOCK[marker]} block that was "
                    "never opened, so the marker that opens it is missing from this table"
                )
            elif standing.kind is not CLOSES_BLOCK[marker]:
                problems.append(
                    f"line {row.number}: {marker!r} closes a {CLOSES_BLOCK[marker]} block, but the "
                    f"block standing open since line {standing.opened_on_line} is a "
                    f"{standing.kind} one. One of the two markers is missing"
                )
            else:
                standing.closed_at_s = row.onset_s
            standing = None
            continue
        label = row.fields[shape.field]
        if label is not None:
            outcomes.append((row, label))
            continue
        band = bands_by_cue.get(marker)
        if band is None:
            problems.append(
                f"line {row.number}: {marker!r} carries no {shape.field} and is neither a cue of a "
                f"band in this file nor a declared block marker {sorted(BLOCK_MARKERS)}"
            )
            continue
        cues.append((row, band))
        if standing is None:
            problems.append(
                f"line {row.number}: the cue {marker!r} is outside every block, so there is no "
                "block marker saying whether it is a tutorial item or an experiment one"
            )
            continue
        standing.cues.append(row)
        block_of[row.number] = standing.kind
    return spans, cues, outcomes, block_of


def _bands_by_cue(events: Events, shape: DifficultyShape, problems: list[str]) -> dict[str, str]:
    """How each band present in this file spells its cue row, inverted.

    Derived from the bands the file itself carries, never matched against a pattern: that is what
    makes a release spelling cues differently get refused instead of silently mis-read.
    """
    bands = sorted(
        {value for row in events.labelled(shape.field) if (value := row.fields[shape.field])}
    )
    by_cue: dict[str, str] = {}
    for band in bands:
        spelling = cue_form(band)
        if spelling in by_cue:
            problems.append(
                f"the bands {by_cue[spelling]!r} and {band!r} are spelled the same way in a cue "
                f"row ({spelling!r}), so a cue cannot be attributed to one of them"
            )
            continue
        by_cue[spelling] = band
    return by_cue


def _pair_fifo(
    cues: Sequence[tuple[Event, str]],
    outcomes: Sequence[tuple[Event, str]],
    source: str,
    problems: list[str],
) -> list[tuple[Event, Event, str]]:
    """Pair cue to outcome first-in-first-out **per band**, as `Q-009` recorded it.

    The authors' `build_trial_table.py` pairs them this way, and measured on all 18 participants of
    `DS-003` it agrees exactly with pairing by adjacency - the rows strictly alternate, cue then
    outcome, 1,260 pairs with zero band mismatches. The decided rule is the one implemented: a file
    where the two disagree is a file nobody has seen, and it should not be read by the rule that
    happens to work here too.
    """
    waiting: dict[str, list[Event]] = {}
    for cue, band in cues:
        waiting.setdefault(band, []).append(cue)
    paired: list[tuple[Event, Event, str]] = []
    for outcome, band in outcomes:
        queue = waiting.get(band, [])
        if not queue:
            problems.append(
                f"line {outcome.number}: an outcome row of band {band!r} has no cue waiting for "
                "it. Q-009 pairs them first-in-first-out per band, so an unpaired outcome means a "
                "cue is missing and the label belongs to a window that is not in this table"
            )
            continue
        paired.append((queue.pop(0), outcome, band))
    for band, queue in sorted(waiting.items()):
        for cue in queue:
            problems.append(
                f"line {cue.number}: the cue of band {band!r} has no paired outcome, so this trial "
                "has no label. It is named rather than dropped: a silently dropped trial changes "
                f"the denominator of every number later computed from {source}"
            )
    return paired


def _build(
    pairs: Sequence[tuple[Event, Event, str]],
    block_of: Mapping[int, Block],
    shape: DifficultyShape,
    problems: list[str],
) -> tuple[Trial, ...]:
    """Turn the pairs into trials, refusing the ones whose seconds or footing do not hold."""
    built: list[Trial] = []
    for cue, outcome, band in sorted(pairs, key=lambda pair: (pair[0].onset_s, pair[0].number)):
        block = block_of.get(cue.number)
        if block is None:
            continue
        raw = outcome.fields[TUTORIAL_FIELD]
        is_tutorial = TUTORIAL_VALUES.get(raw) if raw is not None else None
        if is_tutorial is None:
            problems.append(
                f"line {outcome.number}: {TUTORIAL_FIELD} is {raw!r}, and DS-003 spells it "
                f"{sorted(TUTORIAL_VALUES)}. Q-010's footing is counted from this column, so a "
                "value this reader does not know would silently land the trial on one side of it"
            )
            continue
        if is_tutorial is not (block is Block.TUTORIAL):
            problems.append(
                f"line {outcome.number}: {TUTORIAL_FIELD} is {raw!r} but this trial sits in the "
                f"{block} block. The column and the block markers say the same thing in DS-003, "
                "and when one fact is declared twice the two are asserted to agree"
            )
            continue
        calc_start = cue.onset_s - CALC_SECONDS
        if calc_start < 0.0:
            problems.append(
                f"line {cue.number}: the cue is at {cue.onset_s:.6f} s, so its calc window would "
                f"begin at {calc_start:.6f} s - before the recording starts, which BIDS measures "
                "onset from. The window is not shortened and the trial is not dropped: both would "
                "report a number about seconds that were never recorded"
            )
            continue
        if outcome.onset_s < cue.onset_s:
            problems.append(
                f"line {outcome.number}: the answer is confirmed at {outcome.onset_s:.6f} s, "
                f"before its cue at {cue.onset_s:.6f} s on line {cue.number}. The pairing is "
                "first-in-first-out per band, so this is a file whose rows are not in time order"
            )
            continue
        built.append(
            Trial(
                index=len(built) + 1,
                band=band,
                field=shape.field,
                block=block,
                is_tutorial=is_tutorial,
                cue_onset_s=cue.onset_s,
                calc_start_s=calc_start,
                calc_end_s=cue.onset_s,
                answer_start_s=cue.onset_s,
                answer_end_s=outcome.onset_s,
                cue_line=cue.number,
                outcome_line=outcome.number,
            )
        )
    return tuple(built)
