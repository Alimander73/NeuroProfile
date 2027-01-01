"""`RF-6` of `PRD-005`: the label is `DS-003`'s seven Q-value bands, and `baseline` is not a class.

`Q-011`, closed 2026-12-11, measured that **no events file of any of the 18 participants carries
`baseline` in `difficulty_range`**. The rest block is a 60 s window, not a band. The owner
confirmed it on 2027-01-01 answering §8 `A` with option `A1`, which makes seven a **decision** and
no longer an inheritance.

The trap this module exists for is written in `events.py`'s own docstring: a reader who believes
there are eight levels *"will quietly train on baseline-versus-task while reporting an eight-class
difficulty result"*. Baseline against task is the easiest contrast in the dataset and the one
furthest from the construct, so the mistake does not look like a mistake - **it looks like a good
result.** `RF-6` therefore refuses with the reason rather than reporting with a caveat.

**Seven is not spelled here.** It is `DS003_DIFFICULTY.task_bands`, which `events.py` declares with
its source, so this layer cannot drift from the layer that reads the files.

What this module does **not** do: it does not decide which epochs are in. Tutorial items are in
(`Q-010`), the baseline window is not a class (`Q-011`), and both were settled before this PRD.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from ..data.events import BASELINE, DS003_DIFFICULTY, DifficultyShape
from ..refusal import RefusalError

__all__ = ["LABEL_COLUMN", "LabelError", "LabelSpace", "band_of", "label_space_of"]

LABEL_COLUMN = "difficulty_band"
"""The column `PRD-004`'s table carries the label in (`provenance.py`'s `RF-11` field)."""

_DECLARES = "difficulty_range"
"""What the table's own label cell says it is, and what this layer checks it still says.

The cell is a **sentence** and not a bare value - `0.6-1.5 (difficulty_range, DS-003's own column;
Q-002's label)` - composed one layer down by `provenance.py`. Recovering the band means parsing
prose this layer did not write, which is a seam and is named as one in `#200`'s pull request rather
than hidden behind a regular expression that happens to work today.
"""


class LabelError(RefusalError):
    """A label space this pipeline will not train on, named rather than silently accepted."""


@dataclass(frozen=True, slots=True)
class LabelSpace:
    """The classes a table actually holds, counted rather than assumed."""

    labels: tuple[str, ...]
    rows: int
    shape: DifficultyShape

    @property
    def classes(self) -> int:
        return len(self.labels)

    def __str__(self) -> str:
        return (
            f"{self.classes} class(es) over {self.rows:,} row(s): {', '.join(self.labels)} "
            f"(declared shape: {self.shape.task_bands} task bands, baseline is not one of them)"
        )


def band_of(value: str, *, shape: DifficultyShape = DS003_DIFFICULTY) -> str:
    """The Q-value band a table's label cell names, or a refusal saying what it found instead."""
    text = value.strip()
    if not text:
        raise LabelError(
            f"a row's {LABEL_COLUMN} is empty. Every reported row carries one - it is in "
            "REQUIRED_OF_EVERY_ROW - so a table with an empty one is not a table this pipeline "
            "wrote."
        )
    band, _, rest = text.partition(" (")
    if not rest or _DECLARES not in rest:
        raise LabelError(
            f"a row's {LABEL_COLUMN} is {value!r}, which does not name {shape.field}. The column "
            f"this pipeline labels on is {shape.field}: {shape.source}. A column that no longer "
            "says what it is cannot be read as if it did."
        )
    if band == BASELINE:
        raise LabelError(
            f"a row's {LABEL_COLUMN} is {BASELINE!r}, which Q-011 closed on 2026-12-11 is not a "
            "class: the rest block is a 60 s window and no events file of the 18 participants "
            "carries it in difficulty_range. Training on it means training on baseline against "
            "task - the easiest contrast in the dataset and the furthest from the construct - "
            "while reporting a difficulty result."
        )
    return band


def label_space_of(
    rows: Iterable[Mapping[str, str]], *, shape: DifficultyShape = DS003_DIFFICULTY
) -> LabelSpace:
    """Every class a table holds, refusing one more than `DS-003` declares (`RF-6`).

    **More than the declared count is refused; fewer is not.** Eight classes means `baseline` got
    in, or a band was invented, and either makes the result a measurement of something nobody
    asked about. Fewer means this table covers part of the dataset, which a single participant's
    table legitimately does and which the split - not this function - is the place to judge.
    """
    seen: dict[str, None] = {}
    counted = 0
    for row in rows:
        if LABEL_COLUMN not in row:
            raise LabelError(
                f"the table has no {LABEL_COLUMN} column. PRD-004 requires it of every reported "
                "row, so this is either not that table or not all of it."
            )
        counted += 1
        seen.setdefault(band_of(row[LABEL_COLUMN], shape=shape), None)
        if len(seen) > shape.task_bands:
            raise LabelError(
                f"the table holds {len(seen)} classes and DS-003 declares {shape.task_bands}: "
                f"{', '.join(sorted(seen))}. {shape.source}. RF-6 refuses an eighth class with "
                "the reason rather than reporting it with a caveat."
            )
    if counted == 0:
        raise LabelError(
            "the table has no rows. A label space of nothing is not a label space, and every "
            "floor computed against it would be a division by zero wearing a number."
        )
    return LabelSpace(labels=tuple(sorted(seen)), rows=counted, shape=shape)
