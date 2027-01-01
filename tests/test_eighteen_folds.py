"""`RF-2`, `RF-3` and `CA-1` of `PRD-005`: the folds, and the checker called on them.

Story `#201` of epic `#198`. `validation.py` was written on 2026-12-13 and **no pipeline had ever
built a fold with it**; these are the first folds it has been asked to judge.

`CA-1` asks for the leakage assertion **over folds this pipeline actually builds, not over a
fixture**, which is why everything here starts from rows written by `neuroprofile features` and
goes through `models/folds.py`'s own code path. `DS-003` has 18 participants and the synthetic
fixture has one, so a second is made by **relabelling a copy of the real participant's rows**: the
rows are real, the split is this pipeline's, and what is synthetic is said here rather than
implied.
"""

from __future__ import annotations

import csv
from collections.abc import Mapping
from pathlib import Path

import pytest

from neuroprofile.domain.features_command import main as features
from neuroprofile.models.folds import (
    BASIS_COLUMN,
    PARTICIPANT_COLUMN,
    WINDOW_COLUMN,
    FoldError,
    epochs_of,
    footing_of,
    split_of,
)
from neuroprofile.signal.features import CLAIM
from neuroprofile.validation import (
    FIXATION_MARKER,
    Epoch,
    LeakageError,
    assert_clean,
    leave_one_group_out,
)

EXIT_OK = 0


@pytest.fixture
def real_rows(readable_dataset: tuple[Path, Path, int], tmp_path: Path) -> list[dict[str, str]]:
    """Every row of a table `PRD-004`'s own command wrote, for one real participant."""
    manifest, root, _ = readable_dataset
    output = tmp_path / "processed"
    output.mkdir()
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_OK
    with (output / "DS-003-features.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def with_a_second_participant(rows: list[dict[str, str]], name: str) -> list[dict[str, str]]:
    """The same real rows under another participant id. The copy is the only synthetic part."""
    copied = [dict(row) for row in rows]
    for row in copied:
        row[PARTICIPANT_COLUMN] = name
        row[BASIS_COLUMN] = row[BASIS_COLUMN].replace(rows[0][PARTICIPANT_COLUMN], name, 1)
    return [*rows, *copied]


# --- RF-2: the split is leave-one-participant-out, and validation.py builds it ----------------


def test_one_fold_per_participant_with_that_participant_held_out(
    real_rows: list[dict[str, str]],
) -> None:
    rows = with_a_second_participant(real_rows, "sub-777")
    split = split_of(rows)
    assert split.participants == 2
    assert {fold.held_out for fold in split.folds} == {"sub-001", "sub-777"}
    for fold in split.folds:
        assert {epoch.participant for epoch in fold.test} == {fold.held_out}
        assert fold.held_out not in {epoch.participant for epoch in fold.train}
    assert split.epochs == 2 * len({(r["participant"], r["trial"]) for r in real_rows})


def test_one_epoch_per_epoch_and_not_one_per_row(real_rows: list[dict[str, str]]) -> None:
    """The table carries 120 rows for each epoch; a split on rows would hold out 1/120 of one."""
    epochs = epochs_of(real_rows)
    assert len(epochs) == len({(row["participant"], row["trial"]) for row in real_rows})
    assert len(epochs) < len(real_rows)
    assert len({epoch.offset_s for epoch in epochs}) == len(epochs), (
        "two epochs of one participant share a window start, so a fold cannot be joined back to "
        "its rows"
    )


def test_a_single_participant_cannot_be_split(real_rows: list[dict[str, str]]) -> None:
    """`validation.py`'s own refusal, reached through this pipeline: one unit is not a claim."""
    with pytest.raises(ValueError, match="needs at least two units"):
        split_of(real_rows)


# --- CA-1: a split that puts one participant on both sides fails ------------------------------


def test_a_participant_on_both_sides_is_caught_over_folds_this_pipeline_builds(
    real_rows: list[dict[str, str]],
) -> None:
    """`CA-1`. The epochs are this pipeline's, from real rows; only the split is made wrong."""
    rows = with_a_second_participant(real_rows, "sub-777")
    split = split_of(rows)
    fold = split.folds[0]
    leaking_train = (*fold.train, fold.test[0])
    with pytest.raises(LeakageError, match="unseen-participant"):
        assert_clean(leaking_train, fold.test, claim=CLAIM)


def test_every_fold_this_pipeline_returns_is_already_clean(
    real_rows: list[dict[str, str]],
) -> None:
    """`RF-3`: the check is not advice a caller may take. It has already happened."""
    split = split_of(with_a_second_participant(real_rows, "sub-777"))
    for fold in split.folds:
        assert_clean(fold.train, fold.test, claim=CLAIM)


# --- RF-3: the footing is judged by the checker, not by this layer ----------------------------


def test_the_footing_read_off_the_table_is_the_fixation_window(
    real_rows: list[dict[str, str]],
) -> None:
    footing = footing_of(real_rows)
    assert footing.marker == FIXATION_MARKER
    assert footing.labelled_trials == 0
    assert footing.per_participant


def test_a_footing_from_another_segment_is_refused_by_the_checker(
    real_rows: list[dict[str, str]],
) -> None:
    """Refused **by `validation.py`**, with `Q-012`'s reason, and not by a rule restated here."""
    rows = with_a_second_participant(real_rows, "sub-777")
    for row in rows:
        row[BASIS_COLUMN] = row[BASIS_COLUMN].replace(FIXATION_MARKER, "first_task_block")
    with pytest.raises(LeakageError, match="the only segment Q-012 established"):
        split_of(rows)


def test_two_footings_in_one_table_are_refused(real_rows: list[dict[str, str]]) -> None:
    rows = with_a_second_participant(real_rows, "sub-777")
    rows[-1][BASIS_COLUMN] = rows[-1][BASIS_COLUMN].replace(FIXATION_MARKER, "something_else")
    with pytest.raises(FoldError, match="2 different normalisation segments"):
        split_of(rows)


# --- the trap a constant session would have left open -----------------------------------------


@pytest.mark.parametrize("claim", ["unseen-session", "unseen-device"])
def test_another_claim_is_refused_rather_than_answered_cleanly(
    real_rows: list[dict[str, str]], claim: str
) -> None:
    """The epochs carry a constant session and device, so `unseen-session` would group exactly as
    `unseen-participant` does and come back **clean while licensing nothing**."""
    rows = with_a_second_participant(real_rows, "sub-777")
    with pytest.raises(FoldError, match="licenses nothing"):
        split_of(rows, claim=claim)


def test_the_trap_is_real_and_not_hypothetical(real_rows: list[dict[str, str]]) -> None:
    """Why the guard above exists: the checker finds **nothing wrong** with the wrong claim.

    A leave-one-participant-out fold holds out one participant whole, so no `(participant,
    session)` key is on both sides whatever `session` holds. `assert_clean` therefore passes for
    `unseen-session` over every fold here - correctly, since nothing is on both sides - and a
    caller reading that as licence would be reporting a claim about **unseen sessions** from a
    split that never varied one. The checker is not wrong; the claim was never the split's to make.
    """
    split = split_of(with_a_second_participant(real_rows, "sub-777"))
    for fold in split.folds:
        assert_clean(fold.train, fold.test, claim="unseen-session")
    grouped_as_sessions = tuple(
        leave_one_group_out(
            epochs_of(with_a_second_participant(real_rows, "sub-777")), claim="unseen-session"
        )
    )
    assert [fold.test for fold in grouped_as_sessions] == [fold.test for fold in split.folds], (
        "the two claims group identically here, which is exactly why split_of refuses the other"
    )


# --- tables a split cannot be built from ------------------------------------------------------


def test_a_row_that_cannot_say_which_epoch_it_is_refused(real_rows: list[dict[str, str]]) -> None:
    rows: list[Mapping[str, str]] = [dict(real_rows[0], trial="")]
    with pytest.raises(FoldError, match="has no trial"):
        epochs_of(rows)


def test_a_window_that_does_not_begin_with_its_start_is_refused(
    real_rows: list[dict[str, str]],
) -> None:
    rows = [dict(real_rows[0], **{WINDOW_COLUMN: "somewhere in the middle"})]
    with pytest.raises(FoldError, match="does not begin with the window's start"):
        epochs_of(rows)


def test_a_basis_that_names_no_segment_is_refused(real_rows: list[dict[str, str]]) -> None:
    rows = [dict(real_rows[0], **{BASIS_COLUMN: "normalised, somehow"})]
    with pytest.raises(FoldError, match="does not name the segment"):
        footing_of(rows)


def test_an_empty_table_is_refused() -> None:
    with pytest.raises(FoldError, match="no rows"):
        epochs_of([])


def test_the_epochs_say_what_ds_003_does_not_have(real_rows: list[dict[str, str]]) -> None:
    """Not a plausible `"1"`: a value that says what is missing, so nobody reads a session in."""
    epoch: Epoch = epochs_of(real_rows)[0]
    assert "no session level" in epoch.session
    assert "one device" in epoch.device
