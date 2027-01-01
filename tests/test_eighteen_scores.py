"""`RF-10`, `RF-14` and `CA-6` of `PRD-005`: the scores, in the shape `Q-005` chose.

Story `#203` of epic `#198`. `CA-9` holds throughout and is the reason these tests look the way
they do: **no test here asserts the value of a score.** Everything runs on the synthetic
participant, and a balanced accuracy computed on a generated signal is a figure about a generated
signal. What is asserted is the **shape**: how many figures, what they rest on, what the object
refuses to offer, and that the definition used matches the standard one.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Literal

import numpy as np
import pytest
from sklearn.metrics import balanced_accuracy_score  # type: ignore[import-untyped]

from neuroprofile.domain.features_command import main as features
from neuroprofile.models.estimator import design_of
from neuroprofile.models.folds import BASIS_COLUMN, split_of
from neuroprofile.models.scoring import (
    NORMALISED,
    ON_THE_FLOOR,
    QUARTILE_METHOD,
    ParticipantScore,
    ScoreError,
    Scores,
    balanced_accuracy,
    normalisation_of,
    score_folds,
)

EXIT_OK = 0
SHIFT = 0.5
FLOOR_BASIS = (
    "sub-777: RF-10's floor: no per-participant normalisation, because this participant's "
    "reference window fails RF-14"
)


@pytest.fixture
def real_rows(readable_dataset: tuple[Path, Path, int], tmp_path: Path) -> list[dict[str, str]]:
    manifest, root, _ = readable_dataset
    output = tmp_path / "processed"
    output.mkdir()
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_OK
    with (output / "DS-003-features.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def two_participants(rows: list[dict[str, str]], name: str) -> list[dict[str, str]]:
    """The real rows again under another id, shifted so the two halves are not identical."""
    copied = [dict(row) for row in rows]
    for row in copied:
        row["participant"] = name
        row[BASIS_COLUMN] = row[BASIS_COLUMN].replace(rows[0]["participant"], name, 1)
        if row["scope"] == "channel":
            row["feature"] = str(float(row["feature"]) + SHIFT)
    return [*rows, *copied]


@pytest.fixture
def scored(real_rows: list[dict[str, str]]) -> Scores:
    rows = two_participants(real_rows, "sub-777")
    return score_folds(design_of(rows), split_of(rows), normalisation_of(rows))


# --- the definition, checked against the standard one ----------------------------------------


@pytest.mark.parametrize(
    ("truth", "predicted"),
    [
        (["a", "a", "b", "b"], ["a", "b", "b", "b"]),
        (["a", "b", "c", "a", "b", "c"], ["a", "b", "c", "a", "b", "c"]),
        (["a", "b", "c", "a", "b", "c"], ["c", "c", "c", "c", "c", "c"]),
        (["a"] * 9 + ["b"], ["a"] * 10),
        (["a", "b", "c", "d", "e", "f", "g"], ["a", "a", "c", "d", "g", "f", "g"]),
    ],
)
def test_the_definition_written_here_is_the_standard_one(
    truth: list[str], predicted: list[str]
) -> None:
    """`balanced_accuracy` is computed here so `SKLEARN_ALLOWED` keeps one name. This is the price.

    Writing a metric down instead of importing it is only defensible while *written down* has not
    become *drifted*, and that is a thing to assert rather than to intend.
    """
    assert balanced_accuracy(truth, predicted) == pytest.approx(
        float(balanced_accuracy_score(truth, predicted))
    )


def test_a_class_absent_from_the_held_out_set_is_not_a_recall_of_zero() -> None:
    """About ten test epochs per class per participant, so a class can be missing from a fold."""
    assert balanced_accuracy(["a", "b"], ["a", "b"]) == 1.0


@pytest.mark.parametrize(
    ("truth", "predicted", "reason"),
    [(["a"], ["a", "b"], "not a score"), ([], [], "no labels")],
)
def test_a_score_that_cannot_be_computed_is_refused(
    truth: list[str], predicted: list[str], reason: str
) -> None:
    with pytest.raises(ScoreError, match=reason):
        balanced_accuracy(truth, predicted)


# --- CA-6: never a mean, never a symmetric interval ------------------------------------------


def test_the_object_offers_no_mean(scored: Scores) -> None:
    """`CA-6`, as an absence that is asserted rather than trusted.

    `Q-005` forbids the bare mean and the mean with a symmetric interval. A property that can be
    read off the object is a property a caller will eventually report, so there is none to read.
    """
    assert not hasattr(scored, "mean")
    assert not any("mean" in name for name in dir(scored) if not name.startswith("_"))


def test_no_reported_key_is_a_mean_or_a_symmetric_interval(scored: Scores) -> None:
    keys = set(scored.declared())
    assert keys == {
        "participants",
        "balanced_accuracy_median",
        "balanced_accuracy_q1",
        "balanced_accuracy_q3",
        "quartile_method",
        "per_participant",
        "on_the_floor",
    }, f"the reported keys have changed: {sorted(keys)}. CA-6 is about what a reader meets."
    assert not any("mean" in key or "±" in key for key in keys)
    assert "±" not in str(scored)


def test_the_scores_stay_in_the_output_as_the_evidence(scored: Scores) -> None:
    """`RF-10`: the per-participant scores are **not** summarised away."""
    reported = scored.declared()["per_participant"]
    assert len(scored.participants) == 2
    for score in scored.participants:
        assert score.participant in reported


def test_the_median_and_the_quartiles_are_what_is_reported(scored: Scores) -> None:
    first, third = scored.quartiles
    assert first <= scored.median <= third
    assert scored.interquartile_range == pytest.approx(third - first)


def separating_scores() -> Scores:
    """Eighteen figures on which the conventions **disagree**, which the fixture's do not.

    Measured 2027-01-01 rather than assumed: the fixture's two participants both score
    `0.142857...`, which is `1/7` and is chance, so every one of `numpy`'s nine interpolations
    returns the same pair on them. A test of *which* convention is used had to be built on figures
    that can tell the conventions apart, and `test_the_fixture_could_not_have_shown_this` below
    states that fact rather than leaving it as a thing someone has to rediscover.
    """
    figures = [round(0.14 + step * 0.023, 4) for step in range(18)]
    return Scores(
        participants=tuple(
            ParticipantScore(
                participant=f"sub-{step:03d}",
                balanced_accuracy=figure,
                classes_present=7,
                epochs=70,
                normalisation=NORMALISED,
            )
            for step, figure in enumerate(figures)
        )
    )


CONVENTIONS: tuple[Literal["linear", "lower", "higher", "midpoint", "nearest"], ...] = (
    "linear",
    "lower",
    "higher",
    "midpoint",
    "nearest",
)
"""Five of `numpy`'s nine, enough to show they disagree without pretending to enumerate them."""


def every_convention(scores: Scores) -> dict[str, tuple[float, float]]:
    """What each convention would report for these figures, keyed by its name.

    Built as a mapping rather than compared one at a time because the record states a **string**,
    and a string cannot be handed to `numpy` as an interpolation without first being shown to name
    one. Looking it up here is that check, and it is the test's assertion rather than a `cast`:
    casting would assert the very thing in question.
    """
    figures = np.asarray(scores.figures, dtype=np.float64)
    return {
        method: (
            float(np.percentile(figures, 25.0, method=method)),
            float(np.percentile(figures, 75.0, method=method)),
        )
        for method in CONVENTIONS
    }


def test_the_quartiles_come_from_the_convention_the_record_names() -> None:
    """The record may not say one thing and the arithmetic do another.

    This is the part with teeth. `quartiles` and `declared()["quartile_method"]` are two
    expressions of one choice, and two expressions of one rule drift unless something holds them
    together. Comparing the reported string with the constant it was read from holds nothing: it
    is true whatever the constant says, which is how `QUARTILE_METHOD` could be changed with the
    whole suite green.
    """
    scores = separating_scores()
    answers = every_convention(scores)
    stated = scores.declared()["quartile_method"]
    assert stated in answers, (
        f"the record names {stated!r}, which is not a convention numpy offers, so nothing can "
        "reproduce the figures it reports"
    )
    assert scores.quartiles == pytest.approx(answers[stated])


def test_that_check_is_not_vacuous_on_these_figures() -> None:
    """Without this, the test above passes on any data where the conventions agree.

    Four tests written on 2027-01-01 were right about their subject and empty about their
    evidence, because the data made the right answer and the wrong one look identical (`#220`).
    This asserts the evidence separately from the claim.
    """
    spread = set(every_convention(separating_scores()).values())
    assert len(spread) > 1, (
        f"the conventions agree on these eighteen figures ({spread}), so the test above would "
        "pass under any of them and proves nothing"
    )


def test_the_fixture_could_not_have_shown_this(scored: Scores) -> None:
    """Why the check above builds its own figures instead of using the fixture's.

    Both synthetic participants score `1/7` exactly - chance, on generated signal - and every
    convention returns the same pair on two equal figures. Stated as an assertion so that a
    fixture which one day stops being degenerate does not leave this reasoning silently stale.
    """
    spread = set(every_convention(scored).values())
    assert len(spread) == 1, (
        f"the fixture's figures now separate the conventions ({spread}); separating_scores() was "
        "written because they did not, and that reason should be re-read rather than assumed"
    )


def test_the_convention_is_numpys_default_written_out() -> None:
    """`RF-5`: a value that holds because a library's default has not changed is not reportable.

    Pinning the literal is the same move `CA-2` makes for the estimator's values, and it buys the
    same thing: changing the convention becomes a deliberate act that breaks a test and needs a
    note, rather than an edit that silently moves every interquartile range this project reports.
    """
    assert QUARTILE_METHOD == "linear"


def test_the_quartile_convention_is_stated_because_nine_of_them_disagree() -> None:
    """`CA-8` wants two runs to agree, and `numpy` offers nine interpolations that do not."""
    figures = [round(0.14 + step * 0.023, 4) for step in range(18)]
    assert len(figures) == 18, "eighteen, because that is the number this project will have"
    spread = {
        float(np.percentile(figures, 25.0, method=method))
        for method in ("linear", "lower", "higher", "midpoint", "nearest")
    }
    assert len(spread) > 1, (
        f"the five interpolations agree at eighteen points ({spread}), so naming one would be "
        "decoration. They do not: 0.25 x 17 is 4.25 and falls between two of them."
    )


# --- RF-10's one permitted single interval ----------------------------------------------------


def test_the_only_interval_is_a_percentile_bootstrap_over_participants(scored: Scores) -> None:
    low, high = scored.percentile_interval(seed=20270101, draws=500)
    assert low <= scored.median <= high
    assert scored.percentile_interval(seed=20270101, draws=500) == (low, high), (
        "two runs with one seed disagree, so CA-8 cannot hold"
    )


def test_the_seed_has_no_default(scored: Scores) -> None:
    """A seed with a default is a seed nobody records, and `CA-8` needs it in the row."""
    import inspect

    assert inspect.signature(scored.percentile_interval).parameters["seed"].default is (
        inspect.Parameter.empty
    )


# --- RF-14: the footing, per participant ------------------------------------------------------


def test_every_participant_is_normalised_on_this_dataset(real_rows: list[dict[str, str]]) -> None:
    """Measured, not assumed: `DS-003`'s worst footing is well inside `Q-017`'s limits."""
    stated = normalisation_of(two_participants(real_rows, "sub-777"))
    assert set(stated.values()) == {NORMALISED}


def test_the_floor_is_reported_when_it_happens(real_rows: list[dict[str, str]]) -> None:
    """The column is written anyway, because the property is today's dataset's and not the rule."""
    rows = two_participants(real_rows, "sub-777")
    for row in rows:
        if row["participant"] == "sub-777":
            row[BASIS_COLUMN] = FLOOR_BASIS
    stated = normalisation_of(rows)
    assert stated["sub-777"] == ON_THE_FLOOR
    assert stated["sub-001"] == NORMALISED


def test_one_participant_on_two_footings_is_refused(real_rows: list[dict[str, str]]) -> None:
    rows = two_participants(real_rows, "sub-777")
    rows[0][BASIS_COLUMN] = FLOOR_BASIS.replace("sub-777", "sub-001")
    with pytest.raises(ScoreError, match="not both"):
        normalisation_of(rows)


def test_a_participant_with_a_fold_and_no_footing_is_refused(
    real_rows: list[dict[str, str]],
) -> None:
    rows = two_participants(real_rows, "sub-777")
    design, split = design_of(rows), split_of(rows)
    with pytest.raises(ScoreError, match="no footing stated"):
        score_folds(design, split, {"sub-001": NORMALISED})


# --- the shape of the result ------------------------------------------------------------------


def test_one_score_per_participant_and_not_one_per_fold_of_something_else(
    scored: Scores, real_rows: list[dict[str, str]]
) -> None:
    rows = two_participants(real_rows, "sub-777")
    assert len(scored.participants) == len(split_of(rows).folds)
    assert {score.participant for score in scored.participants} == {"sub-001", "sub-777"}


def test_each_score_says_what_it_rests_on(scored: Scores) -> None:
    """Ten test epochs per class per participant is a property of the design, so it is stated."""
    for score in scored.participants:
        assert score.epochs > 0
        assert score.classes_present > 0
        assert 0.0 <= score.balanced_accuracy <= 1.0
        assert set(score.declared()) == {
            "participant",
            "balanced_accuracy",
            "classes_present",
            "epochs_held_out",
            "normalisation",
        }
