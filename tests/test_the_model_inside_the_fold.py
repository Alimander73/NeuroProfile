"""`RF-4`, `RF-5`, `RF-19`, `RF-20` and `CA-2` of `PRD-005`: the model, fitted inside the fold.

Story `#202` of epic `#198`. The first module in this repository that fits anything, and the
reason `tests/test_floor_ordering.py`'s real assertion stops skipping today: `CA-3` now has a
module that imports the estimator to order against the frozen floor's commit.

`CA-9` still holds here: everything runs on the synthetic participant, with no network and
`data/raw/` absent, and **no test asserts the value of a score**. A balanced accuracy computed on a
generated signal is a figure about a generated signal, which is why the assertions below are about
*shapes, parameters and what was fitted on what* and never about how well anything did.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression  # type: ignore[import-untyped]
from sklearn.preprocessing import StandardScaler  # type: ignore[import-untyped]

from neuroprofile.domain.features_command import main as features
from neuroprofile.models.estimator import (
    CLASSIFIER,
    STANDARDISER,
    DesignError,
    design_of,
    fit_inside,
    pipeline,
)
from neuroprofile.models.folds import split_of
from neuroprofile.signal.bands import BANDS, REGIONS

EXIT_OK = 0
CHANNELS = len({channel for region in REGIONS.regions for channel in region.channels})
SHIFT = 0.5
"""What the synthetic second participant's figures are moved by. See `two_participants`."""


@pytest.fixture
def real_rows(readable_dataset: tuple[Path, Path, int], tmp_path: Path) -> list[dict[str, str]]:
    manifest, root, _ = readable_dataset
    output = tmp_path / "processed"
    output.mkdir()
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_OK
    with (output / "DS-003-features.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def two_participants(rows: list[dict[str, str]], name: str) -> list[dict[str, str]]:
    """The real rows again under another participant id, **shifted**.

    The shift is not decoration. An exact copy gives the two halves the same mean, so
    `test_the_standardiser_sees_the_training_side_only` would pass with a scaler fitted across the
    whole matrix - the assertion would be true and empty. The first version of that test was
    exactly that, and it failed here, which is the one place it was allowed to.

    `SHIFT` is a constant and not a random draw, so two runs agree (`RF-18`).
    """
    copied = [dict(row) for row in rows]
    for row in copied:
        row["participant"] = name
        row["normalisation_basis"] = row["normalisation_basis"].replace(
            rows[0]["participant"], name, 1
        )
        if row["scope"] == "channel":
            row["feature"] = str(float(row["feature"]) + SHIFT)
    return [*rows, *copied]


# --- RF-20: the 95 per-channel figures, and the regions read and dropped ----------------------


def test_the_matrix_is_nineteen_channels_by_five_bands(real_rows: list[dict[str, str]]) -> None:
    design = design_of(real_rows)
    assert design.x.shape[1] == CHANNELS * len(BANDS) == 95
    assert design.x.shape[0] == len(design.y) == len(design.epochs)


def test_the_region_figures_are_read_and_recorded_not_merely_absent(
    real_rows: list[dict[str, str]],
) -> None:
    """`RF-20`: *which of the 120 columns reached the model* is a recorded fact."""
    assert design.dropped if (design := design_of(real_rows)) else False
    assert len(design.columns) + len(design.dropped) == 120
    assert all(":" in name for name in design.dropped)


def test_the_column_order_is_fixed_and_not_incidental(real_rows: list[dict[str, str]]) -> None:
    """`RF-18`: two runs over one table must agree, so the order cannot depend on row arrival."""
    assert design_of(real_rows).columns == design_of(list(reversed(real_rows))).columns


def test_an_epoch_missing_a_figure_is_refused(real_rows: list[dict[str, str]]) -> None:
    kept = [row for row in real_rows if not (row["scope"] == "channel" and row["band"] == "alpha")]
    with pytest.raises(DesignError, match="missing"):
        design_of(kept)


def test_a_figure_that_is_not_a_number_is_refused(real_rows: list[dict[str, str]]) -> None:
    rows = [dict(row) for row in real_rows]
    rows[0]["feature"] = "about minus seventeen"
    with pytest.raises(DesignError, match="is not a number"):
        design_of(rows)


def test_a_scope_that_is_neither_channel_nor_region_is_refused(
    real_rows: list[dict[str, str]],
) -> None:
    rows = [dict(row) for row in real_rows]
    rows[0]["scope"] = "hemisphere"
    with pytest.raises(DesignError, match="neither"):
        design_of(rows)


# --- CA-2: the eight values, asserted off the fitted object ----------------------------------


def test_the_two_steps_are_the_two_rf_19_names() -> None:
    built = pipeline()
    assert [name for name, _ in built.steps] == ["standardiser", "classifier"]
    assert isinstance(built.named_steps["standardiser"], StandardScaler)
    assert isinstance(built.named_steps["classifier"], LogisticRegression)


def test_every_value_is_asserted_off_the_fitted_object(real_rows: list[dict[str, str]]) -> None:
    """`CA-2`: off the fitted object, not off the call. A call can be right and the object wrong."""
    design = design_of(two_participants(real_rows, "sub-777"))
    split = split_of(two_participants(real_rows, "sub-777"))
    fitted = fit_inside(design, split.folds[0])
    scaler = fitted.model.named_steps["standardiser"]
    classifier = fitted.model.named_steps["classifier"]
    assert (scaler.with_mean, scaler.with_std) == (
        STANDARDISER["with_mean"],
        STANDARDISER["with_std"],
    )
    for name, value in CLASSIFIER.items():
        assert getattr(classifier, name) == value, name
    assert hasattr(scaler, "mean_"), "the standardiser was not fitted"
    assert hasattr(classifier, "coef_"), "the classifier was not fitted"


def test_it_is_one_softmax_and_not_one_fit_per_class(real_rows: list[dict[str, str]]) -> None:
    """`RF-19`'s behaviour, asserted rather than requested.

    `multi_class` is deliberately not passed - `scikit-learn` is removing it - so the requirement
    is on what the fitted object does. Under a multinomial fit `predict_proba` **is** the softmax
    of `decision_function`; under one-against-rest it is a normalisation of per-class sigmoids and
    the two disagree.
    """
    rows = two_participants(real_rows, "sub-777")
    design = design_of(rows)
    fitted = fit_inside(design, split_of(rows).folds[0])
    if len(set(design.y)) < 3:
        pytest.skip("fewer than three classes in this fixture, so softmax and OvR coincide")
    scores = fitted.model.decision_function(design.x)
    shifted = scores - scores.max(axis=1, keepdims=True)
    softmax = np.exp(shifted) / np.exp(shifted).sum(axis=1, keepdims=True)
    np.testing.assert_allclose(fitted.model.predict_proba(design.x), softmax, atol=1e-10)


def test_there_is_no_way_to_get_a_different_estimator_out_of_this_module() -> None:
    """`RF-5` and `CA-2`: a hyperparameter a caller can pass in can be chosen after a score."""
    import inspect

    assert inspect.signature(pipeline).parameters == {}


# --- RF-4: fitted on the training side alone -------------------------------------------------


def test_the_standardiser_sees_the_training_side_only(real_rows: list[dict[str, str]]) -> None:
    """`C-1`: *fitting a scaler on the whole dataset leaks without a single epoch crossing over.*"""
    rows = two_participants(real_rows, "sub-777")
    design = design_of(rows)
    fold = split_of(rows).folds[0]
    fitted = fit_inside(design, fold)
    training = [
        position for position, epoch in enumerate(design.epochs) if epoch in set(fold.train)
    ]
    expected = design.x[training].mean(axis=0)
    np.testing.assert_allclose(fitted.model.named_steps["standardiser"].mean_, expected)
    assert not np.allclose(fitted.model.named_steps["standardiser"].mean_, design.x.mean(axis=0)), (
        "the standardiser's mean equals the whole dataset's, so it was fitted across the fold"
    )
    assert fitted.trained_on == len(training)
    assert fitted.held_out == len(fold.test)


def test_a_fold_with_an_empty_side_is_refused(real_rows: list[dict[str, str]]) -> None:
    rows = two_participants(real_rows, "sub-777")
    design = design_of(rows)
    fold = split_of(rows).folds[0]
    empty = type(fold)(claim=fold.claim, held_out=fold.held_out, train=fold.train, test=())
    with pytest.raises(DesignError, match="empty side"):
        fit_inside(design, empty)


# --- issue #231: two vocabularies for the same nineteen electrodes ----------------------------

#: `DS-003`'s own montage spelling for the six electrodes the referent renames. Taken from the
#: table this repository wrote on 2027-01-02, not from memory: `data/processed/DS-003-features.csv`
#: spells them the older 10-20 way and `channel_as_the_referent_names_it` the referent's.
THE_DATASET_SPELLS_THEM: dict[str, str] = {
    "Fp1": "FP1",
    "Fp2": "FP2",
    "T7": "T3",
    "T8": "T4",
    "P7": "T5",
    "P8": "T6",
}


def as_ds003_spells_them(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """The same rows with the two name columns actually differing, as the real table has them.

    The synthetic fixture names its channels the referent's way, so in it the alias table is the
    **identity** and the two columns are equal - which is why thirteen passing tests could not see
    that the model compared one vocabulary against the other. This puts the difference back.
    """
    renamed = [dict(row) for row in rows]
    for row in renamed:
        if row["scope"] == "channel":
            referent = row["channel_as_the_referent_names_it"]
            row["channel"] = THE_DATASET_SPELLS_THEM.get(referent, referent)
    return renamed


def test_the_fixture_hides_this_because_its_alias_table_is_the_identity(
    real_rows: list[dict[str, str]],
) -> None:
    """Stated as an assertion so that the day the fixture changes, the reasoning below fails loudly
    instead of going quietly out of date."""
    channel_rows = [row for row in real_rows if row["scope"] == "channel"]
    assert channel_rows
    assert all(row["channel"] == row["channel_as_the_referent_names_it"] for row in channel_rows)


def test_six_of_nineteen_are_spelled_differently_in_the_real_table(
    real_rows: list[dict[str, str]],
) -> None:
    """The negative control for the test below: without a difference it would assert nothing."""
    renamed = as_ds003_spells_them(real_rows)
    differ = {
        row["channel_as_the_referent_names_it"]
        for row in renamed
        if row["scope"] == "channel" and row["channel"] != row["channel_as_the_referent_names_it"]
    }
    assert differ == set(THE_DATASET_SPELLS_THEM), differ
    assert len(differ) * len(BANDS) == 30, "the count the command reported missing"


def test_the_model_reads_the_vocabulary_its_channel_set_is_written_in(
    real_rows: list[dict[str, str]],
) -> None:
    """Issue #231. `_CHANNELS` is `REGIONS`, and `REGIONS` is the referent's `ROI_CHANNELS`
    verbatim, so the figures have to be keyed by the referent's names.

    Reading the table's own `channel` column instead lost exactly the six electrodes `DS-003`
    spells the older way, and the command refused on the real data with *"epoch sub-001 trial 1 is
    missing 30 of 95 per-channel figures, the first being 'Fp1:delta'"* - correct arithmetic about
    a comparison that should never have been made.
    """
    design = design_of(as_ds003_spells_them(real_rows))
    assert design.x.shape[1] == CHANNELS * len(BANDS) == 95
    assert "Fp1:delta" in design.columns
    assert not any(name.startswith(("FP1:", "T3:", "T5:")) for name in design.columns)
