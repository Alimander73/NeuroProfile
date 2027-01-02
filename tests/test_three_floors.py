"""`RF-7`, `RF-8`, `RF-9`, `CA-4` and `CA-5` of `PRD-005`: no score is written alone.

Story `#204` of epic `#198`. This is the story that turns eighteen numbers into a **result**, and
every test here is about what cannot be written rather than about what any figure is. `CA-9` still
holds: nothing asserts the value of a score computed on the synthetic participant.
"""

from __future__ import annotations

import csv
from dataclasses import replace
from pathlib import Path

import pytest

from neuroprofile.domain.features_command import main as features
from neuroprofile.models.estimator import design_of
from neuroprofile.models.floor import FLOOR
from neuroprofile.models.floors import (
    FLOOR_1,
    FLOOR_2,
    FLOOR_3,
    FORBIDDEN_FIGURE,
    PROTOCOL_CLAUSES,
    PUBLISHED_FIGURE,
    QUALIFICATION,
    Floor,
    FloorError,
    Result,
    chance_and_majority,
    frozen_feature_floor,
    published_floor,
)
from neuroprofile.models.folds import BASIS_COLUMN, split_of
from neuroprofile.models.scoring import Scores, normalisation_of, score_folds

EXIT_OK = 0
SHIFT = 0.5


@pytest.fixture
def real_rows(readable_dataset: tuple[Path, Path, int], tmp_path: Path) -> list[dict[str, str]]:
    manifest, root, _ = readable_dataset
    output = tmp_path / "processed"
    output.mkdir()
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_OK
    with (output / "DS-003-features.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def two_participants(rows: list[dict[str, str]], name: str) -> list[dict[str, str]]:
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


@pytest.fixture
def three(real_rows: list[dict[str, str]], scored: Scores) -> tuple[Floor, ...]:
    rows = two_participants(real_rows, "sub-777")
    design, split = design_of(rows), split_of(rows)
    chance, majority = chance_and_majority(design.y)
    return (
        chance,
        majority,
        frozen_feature_floor(design, split, normalisation_of(rows)),
        published_floor(),
    )


# --- CA-4: fewer than three is not written ----------------------------------------------------


def test_a_result_carries_all_three(scored: Scores, three: tuple[Floor, ...]) -> None:
    result = Result(scores=scored, floors=three)
    assert {floor.name for floor in result.floors} == {FLOOR_1, FLOOR_2, FLOOR_3}


@pytest.mark.parametrize("dropped", [1, 2, 3])
def test_a_result_missing_any_floor_cannot_be_built(
    scored: Scores, three: tuple[Floor, ...], dropped: int
) -> None:
    """`CA-4`, once per floor, because a check that only tries one is a check for one."""
    kept = tuple(floor for floor in three if floor.tier != dropped)
    with pytest.raises(FloorError, match="fewer than three"):
        Result(scores=scored, floors=kept)


def test_a_result_with_no_floors_at_all_cannot_be_built(scored: Scores) -> None:
    with pytest.raises(FloorError, match="fewer than three"):
        Result(scores=scored, floors=())


def test_a_floor_without_its_split_cannot_be_built() -> None:
    """`CA-4`'s second half, and the refusal is in the type rather than in the result."""
    with pytest.raises(FloorError, match="states no split"):
        Floor(tier=1, name=FLOOR_1, figure=0.14, split="   ", basis="something")


def test_a_floor_without_a_basis_cannot_be_built() -> None:
    with pytest.raises(FloorError, match="states no basis"):
        Floor(tier=1, name=FLOOR_1, figure=0.14, split="the evaluated set", basis="")


def test_every_floor_in_a_result_names_its_split(three: tuple[Floor, ...]) -> None:
    for floor in three:
        assert floor.split.strip()
        assert floor.declared()["split"] == floor.split


# --- CA-5: floor 3, and what it may not be ----------------------------------------------------


def test_floor_three_is_the_amended_figure(three: tuple[Floor, ...]) -> None:
    published = next(floor for floor in three if floor.name == FLOOR_3)
    assert published.figure == PUBLISHED_FIGURE == 0.201


def test_the_superseded_figure_cannot_be_floor_three(
    scored: Scores, three: tuple[Floor, ...]
) -> None:
    """`CA-5`: **0.269 appearing as floor 3 at all** fails."""
    wrong = Floor(
        tier=3,
        name=FLOOR_3,
        figure=FORBIDDEN_FIGURE,
        split="group-holdout",
        basis=published_floor().basis,
    )
    others = tuple(floor for floor in three if floor.name != FLOOR_3)
    with pytest.raises(FloorError, match="superseded"):
        Result(scores=scored, floors=(*others, wrong))


def test_floor_three_without_the_qualification_fails(
    scored: Scores, three: tuple[Floor, ...]
) -> None:
    """`CA-5`: `Q-019` carries the unit heuristic and the dataset-version correction."""
    stripped = published_floor().basis.replace(QUALIFICATION, "a reference")
    wrong = Floor(
        tier=3, name=FLOOR_3, figure=PUBLISHED_FIGURE, split="group-holdout", basis=stripped
    )
    others = tuple(floor for floor in three if floor.name != FLOOR_3)
    with pytest.raises(FloorError, match=QUALIFICATION):
        Result(scores=scored, floors=(*others, wrong))


def test_floor_three_as_a_bare_number_fails(scored: Scores, three: tuple[Floor, ...]) -> None:
    wrong = Floor(
        tier=3, name=FLOOR_3, figure=PUBLISHED_FIGURE, split="group-holdout", basis="0.201"
    )
    others = tuple(floor for floor in three if floor.name != FLOOR_3)
    with pytest.raises(FloorError, match=QUALIFICATION):
        Result(scores=scored, floors=(*others, wrong))


@pytest.mark.parametrize("clause", PROTOCOL_CLAUSES)
def test_floor_three_missing_any_protocol_clause_fails(
    scored: Scores, three: tuple[Floor, ...], clause: str
) -> None:
    """`CA-5`, once per clause. A protocol missing a clause describes a run that did not happen."""
    stripped = published_floor().basis.replace(clause, "")
    wrong = Floor(
        tier=3, name=FLOOR_3, figure=PUBLISHED_FIGURE, split="group-holdout", basis=stripped
    )
    others = tuple(floor for floor in three if floor.name != FLOOR_3)
    with pytest.raises(FloorError, match="omits"):
        Result(scores=scored, floors=(*others, wrong))


def test_the_two_costs_travel_with_floor_three(three: tuple[Floor, ...]) -> None:
    """`RF-8`: they are written **into** the floor, so clearing it cannot be misread."""
    basis = next(floor for floor in three if floor.name == FLOOR_3).basis
    assert "maximum over eleven models" in basis
    assert "not an equivalent one" in basis
    assert "has not matched the referent" in basis


def test_the_check_is_against_the_floors_own_field_and_not_the_repositorys_text(
    scored: Scores, three: tuple[Floor, ...]
) -> None:
    """`#196` is open and this is the story most likely to run into it.

    `features.py` and `provenance.py` name the 0.269 in caveats on every reported row. Those
    sentences are **not floor 3** and are not wrong about what they say, so a result whose scores
    came from such a table is built without complaint. Leave `#196` to `#196`.
    """
    mentioning = Floor(
        tier=2,
        name=FLOOR_2,
        figure=0.2,
        split="the same eighteen folds",
        basis=f"a caveat elsewhere in this repository still names {FORBIDDEN_FIGURE} (#196)",
    )
    others = tuple(floor for floor in three if floor.name != FLOOR_2)
    assert Result(scores=scored, floors=(*others, mentioning)).floors


# --- RF-9: floor 1, and the reason that travels with it ---------------------------------------


def test_chance_and_the_majority_are_computed_over_the_evaluated_set(
    real_rows: list[dict[str, str]],
) -> None:
    design = design_of(two_participants(real_rows, "sub-777"))
    chance, majority = chance_and_majority(design.y)
    classes = len(set(design.y))
    assert chance.figure == pytest.approx(1.0 / classes)
    assert majority.figure >= chance.figure


def test_the_reason_travels_with_floor_one(real_rows: list[dict[str, str]]) -> None:
    """`RF-9`: a reader who is not told will read clearing it as an achievement."""
    for floor in chance_and_majority(design_of(two_participants(real_rows, "sub-777")).y):
        assert "broken, not one that is empty" in floor.basis
        assert "not an achievement" in floor.basis


def test_floor_one_over_no_labels_is_refused() -> None:
    with pytest.raises(FloorError, match="no evaluated labels"):
        chance_and_majority([])


# --- RF-7: floor 2 under the same folds -------------------------------------------------------


def test_floor_two_is_the_frozen_feature_under_the_same_folds(
    real_rows: list[dict[str, str]],
) -> None:
    """`RF-7`: *fitted and evaluated under the same eighteen folds*, as a fact about the call."""
    rows = two_participants(real_rows, "sub-777")
    design, split = design_of(rows), split_of(rows)
    floor = frozen_feature_floor(design, split, normalisation_of(rows))
    assert f"{FLOOR.site}:{FLOOR.band}" in floor.basis
    assert "same eighteen folds" in floor.split
    assert "before any score was read" in floor.basis


def test_floor_two_needs_its_feature_in_the_matrix(real_rows: list[dict[str, str]]) -> None:
    rows = two_participants(real_rows, "sub-777")
    design, split = design_of(rows), split_of(rows)
    without = type(design)(
        x=design.x[:, :1],
        y=design.y,
        epochs=design.epochs,
        columns=("somewhere:else",),
        dropped=design.dropped,
    )
    with pytest.raises(FloorError, match="has to be in the matrix"):
        frozen_feature_floor(without, split, normalisation_of(rows))


def test_floor_two_is_one_feature_and_the_result_is_ninety_five(
    real_rows: list[dict[str, str]],
) -> None:
    """The difference between the floor and the result is the feature set, never the machinery."""
    design = design_of(two_participants(real_rows, "sub-777"))
    assert len(design.columns) == 95
    assert f"{FLOOR.site}:{FLOOR.band}" in design.columns


# --- what a reported result carries -----------------------------------------------------------


def test_the_reported_row_carries_every_floor_with_its_split(
    scored: Scores, three: tuple[Floor, ...]
) -> None:
    stated = Result(scores=scored, floors=three).declared()
    assert sum(1 for key in stated if key.endswith("_split")) == len(three)
    assert "balanced_accuracy_median" in stated
    assert not any("mean" in key for key in stated), "CA-6 still holds once the floors are added"


def test_a_floor_whose_tier_and_name_disagree_cannot_be_built() -> None:
    """The tier is what `Result` counts, so a mislabelled one would count as the wrong floor."""
    with pytest.raises(FloorError, match="is 'the published group-holdout figure'"):
        Floor(tier=3, name=FLOOR_1, figure=0.2, split="somewhere", basis="something")
    with pytest.raises(FloorError, match="not one of Q-004's three"):
        Floor(tier=4, name=FLOOR_1, figure=0.2, split="somewhere", basis="something")


def test_floor_one_is_one_floor_with_two_figures_and_there_is_no_floor_four(
    scored: Scores, three: tuple[Floor, ...]
) -> None:
    """Counting names rather than tiers would make the three floors four."""
    stated = Result(scores=scored, floors=three).declared()
    assert len(three) == 4
    assert {floor.tier for floor in three} == {1, 2, 3}
    assert not any(key.startswith("floor_4") for key in stated)
    assert any(key.startswith("floor_1_1_") for key in stated)
    assert any(key.startswith("floor_1_2_") for key in stated)
    assert any(key.startswith("floor_3_figure") for key in stated)


# --- CA-13: the sentence carries the margin, in a unit measured from the folds ----------------


def test_the_sentence_states_the_margin_over_floor_two(
    scored: Scores, three: tuple[Floor, ...]
) -> None:
    """`RF-10` as extended 2027-01-02. The median alone read as a model that beats one frozen
    feature; on `DS-003` it cleared that floor by 0.47 of one epoch and did not, distinguishably."""
    printed = str(Result(scores=scored, floors=three))
    assert FLOOR_2 in printed
    assert "of one epoch" in printed
    assert "measured from the folds" in printed
    assert "participant(s) are above it" in printed


def test_the_margin_is_in_the_record_and_not_only_on_screen(
    scored: Scores, three: tuple[Floor, ...]
) -> None:
    """A figure printed and not written down is a figure the next reader has to take on trust."""
    stated = Result(scores=scored, floors=three).declared()
    assert {"one_epoch", "epochs_above_floor_2", "participants_above_floor_2"} <= set(stated)


def test_one_epoch_is_measured_from_the_folds_and_not_written_down(scored: Scores) -> None:
    """`CA-13`'s own half. A literal `1/70` would be right on `DS-003` and silently wrong on the
    next dataset, so the unit is asserted to **move with the folds**."""
    widest = max(score.epochs for score in scored.participants)
    assert scored.one_epoch == pytest.approx(1.0 / widest)
    assert scored.one_epoch != pytest.approx(1.0 / 70) or widest == 70, (
        "a hard-coded 1/70 would pass every other assertion in this file"
    )


def test_fewer_held_out_epochs_make_each_one_coarser(scored: Scores) -> None:
    """The negative control, and the one a literal cannot survive: the **same scores** over fewer
    epochs make each epoch coarser, so the same margin counts as fewer of them.

    Asserted exactly rather than as a ratio: the fixture holds out nine epochs and half of nine is
    four, so "twice as coarse" would be false arithmetic about a true property.
    """
    fewer = Scores(
        participants=tuple(
            replace(score, epochs=score.epochs // 2) for score in scored.participants
        )
    )
    widest = max(score.epochs for score in fewer.participants)
    assert fewer.one_epoch == pytest.approx(1.0 / widest)
    assert fewer.one_epoch > scored.one_epoch, "fewer epochs, coarser steps"
    assert fewer.median == scored.median, "only the unit moved, not the figure"
    assert abs(fewer.epochs_between(0.15)) < abs(scored.epochs_between(0.15))


def test_a_result_whose_floor_two_is_gone_cannot_state_the_margin(
    scored: Scores, three: tuple[Floor, ...]
) -> None:
    """`CA-4` already refuses such a result; this says the margin does not invent one either."""
    result = Result(scores=scored, floors=three)
    object.__setattr__(result, "floors", tuple(f for f in three if f.tier != 2))
    with pytest.raises(FloorError, match="no floor 2"):
        result.margin_sentence()
