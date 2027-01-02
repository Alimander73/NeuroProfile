"""`RF-10` and `RF-14` of `PRD-005`: eighteen scores in the shape `Q-005` chose.

**Never a bare mean, and never a mean with a symmetric interval.** `Q-005` closed on 2026-12-29
with the per-participant form because eighteen participants is few and *a symmetric interval
around a mean asserts a symmetry nobody has checked*. The median and the interquartile range say
what the eighteen did; a mean plus or minus something says what a distribution would have done if
it were a shape it may not be. So `Scores` **has no mean**, and `CA-6` asserts that rather than
trusting it.

The eighteen scores **stay in the output as the evidence**, not summarised away.

**This module writes no floor**, and a score without its three floors is not reportable at all
(`CA-4`). Until story `#204` lands, what this produces is something `RF-7` would refuse to
deliver.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

import numpy as np

from ..refusal import RefusalError
from .estimator import Design, fit_inside
from .folds import BASIS_COLUMN, PARTICIPANT_COLUMN, Split

__all__ = [
    "NORMALISED",
    "ON_THE_FLOOR",
    "ParticipantScore",
    "ScoreError",
    "Scores",
    "balanced_accuracy",
    "normalisation_of",
    "score_folds",
]

FLOOR_SENTENCE = "RF-10's floor"
"""What `rejection.py` writes into `normalisation_basis` for a participant on the floor."""

NORMALISED = "normalised"
ON_THE_FLOOR = "on PRD-003's RF-10 floor"

QUARTILE_METHOD: Literal["linear"] = "linear"
"""How the quartiles are interpolated, stated because `CA-8` wants two runs to agree.

`numpy`'s default, written out for `RF-5`'s reason: a value that holds because a library's default
has not changed is not a value this repository can report. There are nine such conventions and
they disagree at eighteen points.
"""


class ScoreError(RefusalError):
    """A thing that cannot be scored, or a score that cannot be reported as `Q-005` requires."""


def balanced_accuracy(truth: Sequence[str], predicted: Sequence[str]) -> float:
    """The mean of the per-class recalls, over the classes **present in `truth`**.

    Computed here rather than imported, for one reason: `SKLEARN_ALLOWED` names one module, and
    that set is what `CA-3`'s definition of *a module that fits a model* rests on. The definition
    is therefore written down in this repository - and `tests/` asserts it equals
    `sklearn.metrics.balanced_accuracy_score`, so *written down* does not become *drifted*.

    **Classes absent from `truth` are not counted.** With about ten test epochs per class per
    participant a class can be missing from one participant's held-out set, and a recall of zero
    for a class nobody was asked about is not a recall.
    """
    if len(truth) != len(predicted):
        raise ScoreError(
            f"{len(truth)} true label(s) and {len(predicted)} predicted. A score over two "
            "different lengths is not a score."
        )
    if not truth:
        raise ScoreError("no labels to score. An empty held-out set produces no figure.")
    recalls = []
    for label in sorted(set(truth)):
        wanted = [position for position, value in enumerate(truth) if value == label]
        hit = sum(1 for position in wanted if predicted[position] == label)
        recalls.append(hit / len(wanted))
    return float(np.mean(recalls))


@dataclass(frozen=True, slots=True)
class ParticipantScore:
    """One participant's score, and what it rests on. `RF-14`'s column travels with it."""

    participant: str
    balanced_accuracy: float
    classes_present: int
    epochs: int
    normalisation: str

    def declared(self) -> Mapping[str, str]:
        return {
            "participant": self.participant,
            "balanced_accuracy": f"{self.balanced_accuracy:.6f}",
            "classes_present": str(self.classes_present),
            "epochs_held_out": str(self.epochs),
            "normalisation": self.normalisation,
        }


@dataclass(frozen=True, slots=True)
class Scores:
    """The eighteen, their median and their interquartile range. **There is no mean here.**

    The absence is the requirement, not an omission: `Q-005` forbids the bare mean and the
    symmetric interval, and `CA-6` asserts that this class offers neither. A property that can be
    read off the object is a property a caller will eventually report.
    """

    participants: tuple[ParticipantScore, ...]

    @property
    def figures(self) -> tuple[float, ...]:
        return tuple(score.balanced_accuracy for score in self.participants)

    @property
    def median(self) -> float:
        return float(np.median(self.figures))

    @property
    def quartiles(self) -> tuple[float, float]:
        """The first and third, by `QUARTILE_METHOD`. Reported as a pair, not as their width."""
        figures = np.asarray(self.figures, dtype=np.float64)
        first, third = np.percentile(figures, [25.0, 75.0], method=QUARTILE_METHOD)
        return float(first), float(third)

    @property
    def interquartile_range(self) -> float:
        third, first = self.quartiles[1], self.quartiles[0]
        return third - first

    @property
    def one_epoch(self) -> float:
        """The finest change a **single epoch** can make to one participant's balanced accuracy.

        `RF-10` as extended 2027-01-02 reports the margin over `RF-1`'s floor in this unit, and the
        unit is **measured from the folds** rather than written down. Balanced accuracy is the mean
        of `K` per-class recalls, so one epoch changing class in a held-out class of `n` epochs
        moves it by `1 / (K * n)`; with the held-out classes even that is `1 / epochs`, and the
        finest such step across the folds is over the participant who held out the most.

        A literal would be right on `DS-003` - `1/70 = 0.014286`, and **fifteen of the eighteen
        scores fall exactly on that grid**, the three that do not being the uneven folds - and
        silently wrong on the next dataset, which will not hold out seventy epochs. `CA-13` asserts
        it is derived and not typed.
        """
        widest = max(score.epochs for score in self.participants)
        if widest <= 0:
            raise ScoreError(
                "a participant held out no epoch at all, so the size of one epoch cannot be "
                "measured. RF-10's margin is reported in that unit and a result without it would "
                "state a distance with no scale."
            )
        return 1.0 / widest

    def epochs_between(self, figure: float) -> float:
        """How far the median sits from `figure`, counted in `one_epoch`. Signed."""
        return (self.median - figure) / self.one_epoch

    def above(self, figure: float) -> int:
        """How many of the participants are above `figure`. A count, not a test."""
        return sum(1 for score in self.figures if score > figure)

    def percentile_interval(self, *, seed: int, draws: int = 10_000) -> tuple[float, float]:
        """`RF-10`'s one permitted single interval: a **percentile bootstrap over participants**.

        Asymmetric by construction, which is the point. The seed is an argument and not a default
        because the row `RF-12` writes has to name it (`CA-8`), and a seed with a default is a seed
        nobody records.
        """
        figures = np.asarray(self.figures, dtype=np.float64)
        rng = np.random.default_rng(seed)
        drawn = rng.choice(figures, size=(draws, figures.size), replace=True)
        low, high = np.percentile(np.median(drawn, axis=1), [2.5, 97.5])
        return float(low), float(high)

    def declared(self) -> Mapping[str, str]:
        """What a reported row carries. **No key here is a mean or a symmetric interval.**"""
        first, third = self.quartiles
        return {
            "participants": str(len(self.participants)),
            "balanced_accuracy_median": f"{self.median:.6f}",
            "balanced_accuracy_q1": f"{first:.6f}",
            "balanced_accuracy_q3": f"{third:.6f}",
            "quartile_method": QUARTILE_METHOD,
            "per_participant": " ".join(
                f"{score.participant}={score.balanced_accuracy:.6f}" for score in self.participants
            ),
            "on_the_floor": str(
                sum(1 for score in self.participants if score.normalisation == ON_THE_FLOOR)
            ),
        }

    def __str__(self) -> str:
        first, third = self.quartiles
        return (
            f"balanced accuracy over {len(self.participants)} participant(s): "
            f"median {self.median:.3f}, IQR [{first:.3f}, {third:.3f}]"
        )


def normalisation_of(rows: Iterable[Mapping[str, str]]) -> Mapping[str, str]:
    """`RF-14`: per participant, normalised or on `PRD-003`'s `RF-10` floor.

    On `DS-003` **no participant falls to the floor** - measured, the worst footing carries
    1.053 % dropped against a 2.3 % limit and the loudest is 50.57 µV against 100. The column is
    written anyway, because *a property that is only true of today's dataset and is not stated
    becomes a surprise on the next one*.
    """
    seen: dict[str, str] = {}
    for row in rows:
        participant = row.get(PARTICIPANT_COLUMN, "")
        basis = row.get(BASIS_COLUMN, "")
        if not participant or not basis:
            raise ScoreError(
                f"a row names participant {participant!r} and basis {basis!r}. RF-14 is written "
                "per participant and needs both."
            )
        state = ON_THE_FLOOR if FLOOR_SENTENCE in basis else NORMALISED
        if seen.setdefault(participant, state) != state:
            raise ScoreError(
                f"{participant} is {seen[participant]} in one row and {state} in another. A "
                "participant is on one footing or the other, not both."
            )
    if not seen:
        raise ScoreError("no rows, so no participant to state a footing for.")
    return seen


def score_folds(design: Design, split: Split, normalisation: Mapping[str, str]) -> Scores:
    """One balanced accuracy per fold, which is one per participant (`RF-2`).

    Each fold is fitted on its training side alone by `fit_inside`, so nothing here re-opens
    `RF-4`: this function chooses no parameter, sees no score until every fold is fitted, and
    changes nothing on the basis of one.
    """
    scored = []
    for fold in split.folds:
        fitted = fit_inside(design, fold)
        held = list(fitted.rows_held_out)
        truth = [design.y[position] for position in held]
        predicted = [str(label) for label in fitted.model.predict(design.x[held])]
        participant = str(fold.held_out)
        if participant not in normalisation:
            raise ScoreError(
                f"{participant} has a fold and no footing stated. RF-14 is per participant and "
                "a participant without one cannot be reported."
            )
        scored.append(
            ParticipantScore(
                participant=participant,
                balanced_accuracy=balanced_accuracy(truth, predicted),
                classes_present=len(set(truth)),
                epochs=len(truth),
                normalisation=normalisation[participant],
            )
        )
    return Scores(participants=tuple(scored))
