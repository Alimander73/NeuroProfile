"""`RF-4`, `RF-5`, `RF-19` and `RF-20` of `PRD-005`: a model fitted inside the fold.

The first module in this repository that fits anything. It may exist only because
`models/floor.py` was committed before it: `CA-3` reads the repository's own history and fails
unless the frozen floor's constant is an ancestor of this file's first commit, because `Q-004`
requires floor 2 to be named **before any score is read** and a floor named afterwards is
indistinguishable from one named in advance by looking at the result.

**Two steps and no more** (`RF-19`, the owner's `B1` of 2027-01-01): a standardiser fitted inside
the fold, then the classifier. The same two steps, with the same values, fit `RF-1`'s floor on its
one feature - so **the difference between the floor and the result is the feature set and never
the machinery**.

**Every value is written out** (`RF-5`), including the ones that are `scikit-learn`'s defaults,
for `PRD-003`'s `RF-15` reason: *a value that holds because a library's default has not changed is
not a value this repository can report.*
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from sklearn import __version__ as _sklearn_version  # type: ignore[import-untyped]
from sklearn.linear_model import LogisticRegression  # type: ignore[import-untyped]
from sklearn.pipeline import Pipeline  # type: ignore[import-untyped]
from sklearn.preprocessing import StandardScaler  # type: ignore[import-untyped]

from ..refusal import RefusalError
from ..signal.bands import BANDS, REGIONS, Scope
from ..validation import Epoch, Fold
from .folds import PARTICIPANT_COLUMN, TRIAL_COLUMN, epochs_of
from .labels import LABEL_COLUMN, band_of

__all__ = [
    "Design",
    "Fitted",
    "STANDARDISER",
    "CLASSIFIER",
    "design_of",
    "fit_inside",
    "pipeline",
    "version",
]

_CHANNELS: tuple[str, ...] = tuple(
    sorted({channel for region in REGIONS.regions for channel in region.channels})
)
"""Every channel `REGIONS` covers, sorted, which is the set the 95 figures are emitted over."""

SCOPE_COLUMN = "scope"

CHANNEL_COLUMN = "channel_as_the_referent_names_it"
"""The referent's spelling, because `_CHANNELS` above is `REGIONS` and `REGIONS` is the referent's
`ROI_CHANNELS` verbatim. Reading the table's own `channel` column instead compared two vocabularies.

Found on 2027-01-02 by running this on `DS-003` for the first time, issue `#231`. The table carries
both names by design (`PRD-003`'s writer emits `channel_as_the_referent_names_it` beside `channel`),
and `DS-003`'s montage spells six of the nineteen the older way - `FP1 FP2 T3 T4 T5 T6` against the
referent's `Fp1 Fp2 T7 T8 P7 P8`. Six channels times five bands is the **30 of 95** figures the
command reported missing, first `Fp1:delta`. The synthetic fixture names its channels the
referent's way, so there the alias table is the identity and no test could see this."""
BAND_COLUMN = "band"
FIGURE_COLUMN = "feature"

STANDARDISER: dict[str, bool] = {"with_mean": True, "with_std": True}
"""`RF-19`'s standardiser, written out. Both are `scikit-learn`'s defaults and both are stated."""

CLASSIFIER: dict[str, object] = {
    "alpha": 1.0,
    "l1_ratio": 0.0,
    "solver": "lbfgs",
    "tol": 1e-4,
    "fit_intercept": True,
    "class_weight": None,
    "max_iter": 1000,
}
"""`RF-19`'s classifier as amended 2027-01-01, all seven values, **none inherited**.

`alpha=1.0` **is** `C=1.0` and `l1_ratio=0.0` **is** `penalty="l2"`: `scikit-learn` 1.10 removed
`penalty` and deprecated `C`, and the amendment carries the measurement that the two fits are
identical - coefficients, intercepts and predictions, difference `0.0`. Measured on one version
and one machine, with the command in the requirement, and **not a proof**.

`alpha=1.0` is the library's own default written out as this project's choice, and `RF-19` says
plainly what that means: a value picked **with no evidence behind it, because `C-1` forbids picking
it with evidence**. `RF-20` adds that nothing may be tuned to compensate for the feature count, and
`RF-21` writes the shape any later selection must take. **Do not tune it here, and do not "just
check" another value** - that check is a score read, which is the leak `C-1` names.

`solver` and `max_iter` are no longer defaults written out: 1.10 moved them to `"auto"` and `100`.
They are **departures** now, which is why stating them matters more after the amendment than
before it.

`multi_class` is deliberately absent: `scikit-learn` is removing it, and passing it would name a
parameter the library is taking away. The requirement is on the **behaviour** - one softmax over
the classes, not one fit per class against the rest - which is why `CA-2` asserts it over the
fitted object and not over the call. `penalty` was in exactly that position on 2027-01-01, and the
same reasoning answered it the same way.
"""


class DesignError(RefusalError):
    """A table that cannot become a design matrix, named rather than silently reshaped."""


@dataclass(frozen=True, slots=True)
class Design:
    """The matrix, the labels, and what was dropped to build them.

    `dropped` is not bookkeeping: `RF-20` requires *which of the 120 columns reached the model* to
    be a recorded fact and not something to re-derive from the code, and `RF-12`'s row carries it.
    """

    x: NDArray[np.float64]
    y: tuple[str, ...]
    epochs: tuple[Epoch, ...]
    columns: tuple[str, ...]
    dropped: tuple[str, ...]

    def __str__(self) -> str:
        return (
            f"{self.x.shape[0]:,} epoch(s) x {self.x.shape[1]} feature(s), "
            f"{len(set(self.y))} class(es); {len(self.dropped)} region figure(s) read and dropped"
        )


@dataclass(frozen=True, slots=True)
class Fitted:
    """One fold's fitted pipeline, with the rows it was fitted on and the rows held out."""

    fold: Fold
    model: Pipeline
    rows_trained: tuple[int, ...]
    rows_held_out: tuple[int, ...]

    @property
    def trained_on(self) -> int:
        return len(self.rows_trained)

    @property
    def held_out(self) -> int:
        return len(self.rows_held_out)


def version() -> str:
    """The estimator library's version, for `RF-12`'s row.

    It lives here because `SKLEARN_ALLOWED` names exactly one module and a second import would
    make that list two names long for a version string. A caller that needs the figure asks the
    one module permitted to know it.
    """
    return str(_sklearn_version)


def pipeline() -> Pipeline:
    """`RF-19`'s two steps, with every value written out. **Takes no arguments, by requirement.**

    `RF-5` and `CA-2`: a hyperparameter a caller can pass in is a hyperparameter that can be chosen
    after a score is read, which is exactly the leak `C-1` names. There is no `**kwargs`, no
    `C: float = 1.0`, and no way to get a different estimator out of this module.
    """
    return Pipeline(
        steps=[
            ("standardiser", StandardScaler(**STANDARDISER)),
            ("classifier", LogisticRegression(**CLASSIFIER)),
        ]
    )


def _figure_columns() -> tuple[str, ...]:
    """The 95 per-channel figures' names, in a fixed order (`RF-18`).

    Sorted by channel and then by `BANDS`' own order, which is stated rather than incidental: two
    runs over one table must produce byte-identical output, and a column order that depended on
    which row arrived first would not.
    """
    return tuple(f"{channel}:{band}" for channel in _CHANNELS for band in BANDS.names)


def design_of(rows: Iterable[Mapping[str, str]]) -> Design:
    """The design matrix `RF-20` describes: 95 per-channel figures, no region figure.

    The region rows are **read and dropped**, not filtered out upstream, so that the count is a
    measured fact about this table rather than an assumption about what the writer emitted.
    """
    material = list(rows)
    per_epoch: dict[tuple[str, str], dict[str, float]] = {}
    labels: dict[tuple[str, str], str] = {}
    dropped: set[str] = set()
    for row in material:
        scope = row.get(SCOPE_COLUMN, "")
        if scope == Scope.REGION:
            dropped.add(f"{row.get('region', '')}:{row.get(BAND_COLUMN, '')}")
            continue
        if scope != Scope.CHANNEL:
            raise DesignError(
                f"a row's {SCOPE_COLUMN} is {scope!r}, which is neither {Scope.CHANNEL!r} nor "
                f"{Scope.REGION!r}. PRD-003 emits those two and nothing else."
            )
        key = (row[PARTICIPANT_COLUMN], row[TRIAL_COLUMN])
        name = f"{row[CHANNEL_COLUMN]}:{row[BAND_COLUMN]}"
        try:
            per_epoch.setdefault(key, {})[name] = float(row[FIGURE_COLUMN])
        except ValueError as unreadable:
            raise DesignError(
                f"a row's {FIGURE_COLUMN} is {row[FIGURE_COLUMN]!r}, which is not a number. "
                "PRD-003 writes RF-17's log10(power / footing) there."
            ) from unreadable
        labels[key] = band_of(row[LABEL_COLUMN])

    epochs = epochs_of(material)
    columns = _figure_columns()
    matrix = np.empty((len(epochs), len(columns)), dtype=np.float64)
    ordered = list(per_epoch)
    if len(ordered) != len(epochs):
        raise DesignError(
            f"{len(epochs)} epoch(s) in the table and {len(ordered)} with per-channel figures. "
            "Every epoch carries all 95 or the matrix would have a hole in it."
        )
    for position, key in enumerate(ordered):
        figures = per_epoch[key]
        missing = [name for name in columns if name not in figures]
        if missing:
            raise DesignError(
                f"epoch {key[0]} trial {key[1]} is missing {len(missing)} of {len(columns)} "
                f"per-channel figures, the first being {missing[0]!r}. RF-20 is 19 channels x "
                "five bands and a model cannot be fitted on part of a row."
            )
        if len(figures) != len(columns):
            raise DesignError(
                f"epoch {key[0]} trial {key[1]} carries {len(figures)} per-channel figures and "
                f"RF-20 is {len(columns)}. A channel this montage was not written for reached the "
                "table."
            )
        matrix[position] = [figures[name] for name in columns]
    return Design(
        x=matrix,
        y=tuple(labels[key] for key in ordered),
        epochs=epochs,
        columns=columns,
        dropped=tuple(sorted(dropped)),
    )


def fit_inside(design: Design, fold: Fold) -> Fitted:
    """Fit `RF-19`'s pipeline on this fold's **training side alone** (`RF-4`).

    `C-1` in its own words: *fitting a scaler on the whole dataset leaks without a single epoch
    crossing over.* So the standardiser is inside the `Pipeline` and the `Pipeline` sees the
    training rows only; nothing here touches `design.x` as a whole.
    """
    training = set(fold.train)
    held = set(fold.test)
    rows = [position for position, epoch in enumerate(design.epochs) if epoch in training]
    out = [position for position, epoch in enumerate(design.epochs) if epoch in held]
    if not rows or not out:
        raise DesignError(
            f"fold {fold.held_out!r} has {len(rows)} training row(s) and {len(out)} held out. "
            "A fold with an empty side produces a figure that looks like a result."
        )
    model = pipeline()
    model.fit(design.x[rows], [design.y[position] for position in rows])
    return Fitted(fold=fold, model=model, rows_trained=tuple(rows), rows_held_out=tuple(out))
