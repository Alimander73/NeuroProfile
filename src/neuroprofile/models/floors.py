"""`RF-7`, `RF-8` and `RF-9` of `PRD-005`: no score is written without its three floors.

This is what turns eighteen numbers into a **result**. `Q-004` requires three floors and `CA-4`
makes fewer than three unwritable: `Result` refuses to exist without all of them, and without the
**split each was obtained under**, because a floor whose split is unstated is a number a reader
will compare against something it was never measured beside.

**Floor 3 is 0.201**, the owner's amendment of 2027-01-01, and **never the 0.269** - which is a
mean across five label spaces and four modalities, two of which this project does not read.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import numpy as np

from ..refusal import RefusalError
from .estimator import Design
from .floor import FLOOR
from .folds import Split
from .scoring import Scores, score_folds

__all__ = [
    "FORBIDDEN_FIGURE",
    "PROTOCOL_CLAUSES",
    "TIERS",
    "PUBLISHED_FIGURE",
    "QUALIFICATION",
    "Floor",
    "FloorError",
    "Result",
    "chance_and_majority",
    "frozen_feature_floor",
    "published_floor",
]

PUBLISHED_FIGURE = 0.201
"""Floor 3, per cell. `Q-004` as the owner amended it on 2027-01-01."""

FORBIDDEN_FIGURE = 0.269
"""What floor 3 is **not**, and what `CA-5` fails on appearing as floor 3 at all.

A mean across **five label spaces** - 8, 7, 7, 4 and 3 classes, each carrying a `baseline` class -
and across **four modalities**, two of which this project does not read. `features.py` and
`provenance.py` still name it in caveats (`#196`); **those sentences are not floor 3 and are not
wrong about what they say**, which is why the check below is written against this field and not
across the repository's text.
"""

QUALIFICATION = "Q-019"
"""`Q-004`'s qualification: *whoever cites the floor cites `Q-019` with it.*

Not decoration. It carries the referent's unit heuristic and the dataset-version correction, so a
figure quoted without it is quoted without the two things that make it comparable.
"""

PROTOCOL_CLAUSES: tuple[str, ...] = (
    "EEG alone",
    "group-holdout (leave-two-participants-out x 5)",
    "a seven-class scenario that includes a baseline class with one difficulty band dropped",
    "the best of eleven models with per-fold inner selection",
    "13 of the 18 participants",
    "153 features",
    "6 s windows",
)
"""`RF-8`'s sentence, clause by clause. **Floor 3 omitting any one of them fails `CA-5`.**

Read from two cells that agree, `omit_easiest` (logistic regression) and `omit_hardest` (random
forest), on the same run and the same release as `Q-019`.
"""

COSTS: tuple[str, ...] = (
    "0.201 is a maximum over eleven models and RF-19 fits one, frozen",
    "no scenario matches seven Q-value bands without a baseline class, so this is the nearest "
    "honest number and not an equivalent one: a result that clears it has not matched the "
    "referent",
)
"""The two costs `RF-8` writes **into** the floor, so that clearing it cannot be misread."""

FLOOR_1 = "chance and the majority class"
FLOOR_2 = "the frozen single-feature floor"
FLOOR_3 = "the published group-holdout figure"
TIERS: Mapping[int, str] = {1: FLOOR_1, 2: FLOOR_2, 3: FLOOR_3}
"""`Q-004`'s three, by tier.

The tier and not the name is what `Result` counts, because **floor 1 is one floor with two
figures** - chance and the majority class - and counting names would make it two, or make a
result that carries only one of them look complete.
"""


class FloorError(RefusalError):
    """A floor that cannot be written, or a result that would be written without one."""


@dataclass(frozen=True, slots=True)
class Floor:
    """One floor, **with the split it was obtained under** - which `CA-4` makes mandatory."""

    tier: int
    name: str
    figure: float
    split: str
    basis: str

    def __post_init__(self) -> None:
        if self.tier not in TIERS:
            raise FloorError(
                f"floor tier {self.tier} is not one of Q-004's three: {sorted(TIERS)}."
            )
        if self.name != TIERS[self.tier]:
            raise FloorError(
                f"floor tier {self.tier} is {TIERS[self.tier]!r} and this one is {self.name!r}."
            )
        if not self.split.strip():
            raise FloorError(
                f"floor {self.name!r} states no split. CA-4: a floor without the split it was "
                "obtained under is a number a reader will compare against something it was never "
                "measured beside."
            )
        if not self.basis.strip():
            raise FloorError(f"floor {self.name!r} states no basis, so it cannot be read.")

    def declared(self) -> Mapping[str, str]:
        return {
            "floor": self.name,
            "tier": str(self.tier),
            "figure": f"{self.figure:.6f}",
            "split": self.split,
            "basis": self.basis,
        }


def chance_and_majority(labels: Iterable[str]) -> tuple[Floor, Floor]:
    """`RF-9`'s floor 1, computed **over the evaluated set** and not quoted from the PRD.

    On `DS-003`'s survivors these are 14.29 % and 14.43 %, 0.14 points apart because `Q-007`'s
    rejection is nearly uniform - `Q-004`'s arithmetic over `[177, 178, 178, 178, 178, 178, 180]`,
    labelled there as arithmetic and not as measurement.

    **The reason travels with the figure**, which is the whole of `RF-9`: floor 1 catches a
    pipeline that is **broken**, not one that is **empty**, and a reader who is not told that will
    read clearing it as an achievement.
    """
    seen = list(labels)
    if not seen:
        raise FloorError("no evaluated labels, so there is no set to take chance over.")
    counts = {label: seen.count(label) for label in set(seen)}
    classes = len(counts)
    warning = (
        "floor 1 catches a pipeline that is broken, not one that is empty: clearing it is not an "
        "achievement"
    )
    chance = Floor(
        tier=1,
        name=FLOOR_1,
        figure=1.0 / classes,
        split="the evaluated set itself, over all eighteen folds",
        basis=f"1 / {classes} classes present; {warning}",
    )
    majority = Floor(
        tier=1,
        name=FLOOR_1,
        figure=max(counts.values()) / len(seen),
        split="the evaluated set itself, over all eighteen folds",
        basis=(
            f"the largest of {classes} classes, {max(counts.values())} of {len(seen)} epoch(s); "
            f"{warning}"
        ),
    )
    return chance, majority


def frozen_feature_floor(design: Design, split: Split, normalisation: Mapping[str, str]) -> Floor:
    """`RF-7`'s floor 2: `RF-1`'s one frozen feature, **under the same eighteen folds**.

    The same `split` object the result was scored with is passed in, so *the same folds* is a fact
    about the call and not a promise in a docstring. The feature was frozen in the repository's
    history **before any score could be read**, which `CA-3` asserts from git itself.
    """
    column = f"{FLOOR.site}:{FLOOR.band}"
    if column not in design.columns:
        raise FloorError(
            f"the frozen floor is {column!r} and the design carries {len(design.columns)} "
            "column(s) without it. RF-1's feature has to be in the matrix it is a floor for."
        )

    index = design.columns.index(column)
    reduced = Design(
        x=np.ascontiguousarray(design.x[:, [index]]),
        y=design.y,
        epochs=design.epochs,
        columns=(column,),
        dropped=design.dropped,
    )
    scores = score_folds(reduced, split, normalisation)
    first, third = scores.quartiles
    return Floor(
        tier=2,
        name=FLOOR_2,
        figure=scores.median,
        split="the same eighteen folds, leave-one-participant-out",
        basis=(
            f"{column} as RF-17's log10(power / footing), the one feature frozen by RF-1 before "
            f"any score was read; same two steps and same values as RF-19, so the difference from "
            f"the result is the feature set and never the machinery; median with IQR "
            f"[{first:.6f}, {third:.6f}] over {len(scores.participants)} participant(s)"
        ),
    )


def published_floor() -> Floor:
    """`RF-8`'s floor 3: **0.201, with its protocol and `Q-019`, and never as a bare number.**"""
    return Floor(
        tier=3,
        name=FLOOR_3,
        figure=PUBLISHED_FIGURE,
        split="group-holdout (leave-two-participants-out x 5), 13 of the 18 participants",
        basis=(
            "the published figure, per cell: "
            + "; ".join(PROTOCOL_CLAUSES)
            + f" - cited with {QUALIFICATION}, which carries the referent's unit heuristic and "
            "the dataset-version correction. Read from two cells that agree, omit_easiest "
            "(logistic regression) and omit_hardest (random forest). Two costs travel with it: "
            + "; ".join(COSTS)
            + f". This is not the {FORBIDDEN_FIGURE}, which is a mean across five label spaces "
            "and four modalities."
        ),
    )


@dataclass(frozen=True, slots=True)
class Result:
    """Scores **and** their three floors. `CA-4`: fewer than three and this cannot be built.

    The refusal is in the constructor rather than in a reviewer's attention, which is the same
    reasoning `RF-11`'s field list uses: *a feature missing a provenance field fails* is a
    property of the output or it is a habit.
    """

    scores: Scores
    floors: tuple[Floor, ...]

    def __post_init__(self) -> None:
        carried = {floor.tier for floor in self.floors}
        missing = [TIERS[tier] for tier in sorted(TIERS) if tier not in carried]
        if missing:
            raise FloorError(
                f"a result with {len(carried)} of the three floors Q-004 requires, missing "
                f"{missing}. CA-4: a result carrying fewer than three is not written, because a "
                "score that travels alone is a score a reader will compare against nothing."
            )
        third = [floor for floor in self.floors if floor.tier == 3]
        for floor in third:
            self._check_the_published_floor(floor)

    @staticmethod
    def _check_the_published_floor(floor: Floor) -> None:
        """`CA-5`, **against the floor's own field** and not across the repository's text.

        `#196` is open: `features.py` and `provenance.py` name the 0.269 in caveats on every
        reported row. Those sentences are **not floor 3** and are not wrong about what they say, so
        a check written loosely would catch them and this one deliberately does not.
        """
        if abs(floor.figure - FORBIDDEN_FIGURE) < 1e-9:
            raise FloorError(
                f"floor 3 is {floor.figure}, which is the {FORBIDDEN_FIGURE} Q-004 superseded on "
                "2027-01-01. That number is a mean across five label spaces and four modalities, "
                "two of which this project does not read."
            )
        if QUALIFICATION not in floor.basis:
            raise FloorError(
                f"floor 3 is written without {QUALIFICATION}. Q-004's qualification says whoever "
                "cites the floor cites it, because it carries the referent's unit heuristic and "
                "the dataset-version correction."
            )
        absent = [clause for clause in PROTOCOL_CLAUSES if clause not in floor.basis]
        if absent:
            raise FloorError(
                f"floor 3's protocol omits {len(absent)} clause(s), the first being "
                f"{absent[0]!r}. RF-8 is a specific sentence and a protocol missing a clause "
                "describes a run that did not happen."
            )

    def declared(self) -> Mapping[str, str]:
        stated = dict(self.scores.declared())
        grouped: dict[int, list[Floor]] = {}
        for floor in self.floors:
            grouped.setdefault(floor.tier, []).append(floor)
        for tier, group in sorted(grouped.items()):
            for position, floor in enumerate(group, start=1):
                # Floor 1 is one floor with two figures, so its keys are numbered and the
                # others are not. A reader meets floor_1_1, floor_1_2, floor_2, floor_3 -
                # never a floor_4, which there is no such thing as.
                prefix = f"floor_{tier}" if len(group) == 1 else f"floor_{tier}_{position}"
                for key, value in floor.declared().items():
                    stated[f"{prefix}_{key}"] = value
        stated["one_epoch"] = f"{self.scores.one_epoch:.6f}"
        for floor in self.floors:
            if floor.tier == 2:
                stated["epochs_above_floor_2"] = f"{self.scores.epochs_between(floor.figure):.2f}"
                stated["participants_above_floor_2"] = str(self.scores.above(floor.figure))
        return stated

    def margin_sentence(self) -> str:
        """`RF-10` as extended 2027-01-02: the median's distance from `RF-1`'s floor, in epochs.

        Floor 2 and not the others, because floor 2 is the one asking whether `RF-20`'s 95 figures
        beat the one figure frozen before any score was read. On the first real run the median
        cleared it by **exactly half of one epoch** with ten of eighteen above it, and the
        median with its range alone would have read as a model that beats one frozen feature. It
        does not distinguishably, and `CLAUDE.md`'s *an inference is not a measurement* is what
        makes that difference the reader's to be told rather than the reader's to derive.
        """
        second = [floor for floor in self.floors if floor.tier == 2]
        if not second:
            raise FloorError(
                "the result carries no floor 2, so RF-10's margin has nothing to be measured "
                "against. CA-4 already refuses a result with fewer than three floors."
            )
        floor = second[0]
        epochs = self.scores.epochs_between(floor.figure)
        above = self.scores.above(floor.figure)
        verb = "clears" if epochs > 0 else "sits below"
        return (
            f"the median {verb} {floor.name} by {abs(self.scores.median - floor.figure):.3f}, "
            f"which is {abs(epochs):.2f} of one epoch "
            f"(one epoch = {self.scores.one_epoch:.4f}, measured from the folds); "
            f"{above} of {len(self.scores.participants)} participant(s) are above it"
        )

    def __str__(self) -> str:
        """The floors as a person reads them, each line naming **which** figure it is.

        Floor 1 is one floor with two figures, so `name` alone printed the same label twice with
        two different numbers - `0.143` and `0.144` on `DS-003` - and a reader could not tell
        chance from the majority class. Found on 2027-01-02 in the first real run (issue `#231`).
        The `basis` already distinguishes them and is already written to the record; what was
        missing was printing it. Its leading clause is taken, not the whole string, because the
        rest of `basis` is the same warning on every floor-1 line.
        """
        lines = [str(self.scores), f"  {self.margin_sentence()}"]
        for floor in self.floors:
            which = floor.basis.split(";")[0].strip()
            named = f"{floor.name} ({which})" if which else floor.name
            lines.append(f"  floor - {named}: {floor.figure:.3f} ({floor.split})")
        return "\n".join(lines)
