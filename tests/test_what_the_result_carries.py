"""`RF-11`, `RF-13` and `CA-7` of `PRD-005`: what the features carried and what this may not claim.

Story `#206` of epic `#198`. The caveats are read from the file `neuroprofile features` actually
wrote, not from a hand-made fixture, because the point of the story is that **they are inherited
rather than restated** and a fixture would be this module restating them.
"""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from neuroprofile.domain.features_command import main as features
from neuroprofile.models.claims import (
    CAVEAT_PREFIX,
    MAY_NOT_CLAIM,
    REJECTION,
    BandRejection,
    ClaimError,
    covers,
    inherited_from,
    rejection_per_band,
)

EXIT_OK = 0


@pytest.fixture
def records(readable_dataset: tuple[Path, Path, int], tmp_path: Path) -> list[dict[str, str]]:
    """The file beside the table, as `PRD-004`'s own command wrote it."""
    manifest, root, _ = readable_dataset
    output = tmp_path / "processed"
    output.mkdir()
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_OK
    with (output / "DS-003-features-caveats.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


@pytest.fixture
def two_participants(
    two_readable_participants: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> list[dict[str, str]]:
    """The same file, for a table with **two** participants rather than one.

    Story `#225` needs it because `Q-007`'s rule is per participant and a single participant
    cannot tell a rule per participant from a rule per dataset - which is how the wrong one
    shipped in `#218`.
    """
    manifest, root, _ = two_readable_participants
    output = tmp_path / "two"
    output.mkdir()
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_OK
    with (output / "DS-003-features-caveats.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


# --- RF-11: every caveat the features carry reaches the result --------------------------------


def test_every_caveat_the_table_carries_is_inherited(records: list[dict[str, str]]) -> None:
    written = {
        row["key"].removeprefix(CAVEAT_PREFIX)
        for row in records
        if row["key"].startswith(CAVEAT_PREFIX)
    }
    carried = {key for key, _ in inherited_from(records).caveats}
    assert carried == written
    assert written >= {"label", "bands", "rejection", "normalisation", "not-a-result"}


def test_the_sentences_arrive_unrephrased(records: list[dict[str, str]]) -> None:
    """`RF-11` inherits. A sentence rewritten on the way is a sentence nobody agreed to."""
    original = {row["value"] for row in records if row["key"].startswith(CAVEAT_PREFIX)}
    for _, value in inherited_from(records).caveats:
        assert value in original


def test_a_caveat_that_differs_per_epoch_is_carried_in_full(
    records: list[dict[str, str]],
) -> None:
    """The `label` caveat names the band of the epoch it is about, so there is more than one.

    Keeping one of them would assert of every epoch something true of one - the defect
    `reporting.py` records at its `_once` set, arriving by another door.
    """
    written = {row["value"] for row in records if row["key"] == f"{CAVEAT_PREFIX}label"}
    carried = {value for key, value in inherited_from(records).caveats if key == "label"}
    assert len(written) > 1, "if the label caveat were the same on every epoch, this proves less"
    assert carried == written


def test_each_participant_keeps_their_own_rejection_sentence(
    two_participants: list[dict[str, str]],
) -> None:
    """`Q-007`'s rule is computed over **one participant's** epochs, so each writes their own.

    Until story `#225` this module refused a second sentence, saying the rule was over the whole
    dataset and two of them meant two datasets were read. The sentence itself settles it: it reads
    *"Over 9 epochs of sub-001"*, **naming the participant it is about**. Two sentences mean two
    participants and say so in their own words.
    """
    carried = inherited_from(two_participants).rejection
    assert [who.participant for who in carried] == ["sub-001", "sub-002"]
    for who in carried:
        sentence = next(
            row["value"]
            for row in two_participants
            if row["key"] == REJECTION and row["participant"] == who.participant
        )
        assert f"epochs of {who.participant}" in sentence
        assert who.bands


def test_the_figures_are_kept_apart_and_never_added_up() -> None:
    """What `two_participants` cannot show: both of them reject nothing, so identical figures.

    Built by hand rather than measured, because the point is a shape and not a number: two
    participants whose losses differ keep them, and no band is summed into a figure no caveat
    states.
    """
    rows = [
        {
            "scope": "epoch",
            "participant": "sub-001",
            "key": REJECTION,
            "value": "0.6-1.5 1 of 4 (25.00%), 1 by dropped samples and 0 by RMS",
        },
        {
            "scope": "epoch",
            "participant": "sub-002",
            "key": REJECTION,
            "value": "0.6-1.5 3 of 4 (75.00%), 0 by dropped samples and 3 by RMS",
        },
    ]
    carried = inherited_from(rows).rejection
    assert [(who.participant, who.bands[0].rejected) for who in carried] == [
        ("sub-001", 1),
        ("sub-002", 3),
    ]
    assert [band.rejected for band in inherited_from(rows).bands_rejected] == [1, 3], (
        "4 of 8 would be a figure no caveat states and nobody agreed to"
    )


def test_eighteen_participants_would_not_be_refused(
    two_participants: list[dict[str, str]],
) -> None:
    """The defect's actual cost: `DS-003` has eighteen and the old rule refused at the second."""
    many = list(two_participants)
    for index in range(3, 19):
        who = f"sub-{index:03d}"
        many += [
            {**row, "participant": who}
            for row in two_participants
            if row.get("participant") == "sub-001"
        ]
    assert len(inherited_from(many).rejection) == 18


def test_the_one_participant_fixture_could_not_have_shown_this(
    records: list[dict[str, str]],
) -> None:
    """Why the wrong rule passed: the fixture the story was written against has one sentence.

    Kept as a test rather than a comment so that the day this fixture gains a participant, the
    reasoning above fails out loud instead of quietly ceasing to be true.
    """
    said = {row["value"] for row in records if row["key"] == REJECTION}
    assert len(said) == 1
    assert len(inherited_from(records).rejection) == 1


def test_the_same_participant_read_twice_is_refused(records: list[dict[str, str]]) -> None:
    """What two sentences **do** mean: one participant's epochs read twice."""
    doubled = [
        *records,
        {
            "scope": "epoch",
            "participant": "sub-001",
            "key": REJECTION,
            "value": "0.6-1.5 1 of 2 (50.00%), 1 by dropped samples and 0 by RMS",
        },
    ]
    with pytest.raises(ClaimError, match="read twice"):
        inherited_from(doubled)


def test_the_delta_and_highbeta_sentence_reaches_the_result(
    records: list[dict[str, str]],
) -> None:
    """`Q-014`'s sentence, which `RF-11` names explicitly."""
    carried = dict(inherited_from(records).caveats)
    assert "no result on delta or highbeta is evidence about the brain" in carried["bands"]


def test_a_table_with_no_caveats_is_refused() -> None:
    with pytest.raises(ClaimError, match="carries no caveat"):
        inherited_from([{"scope": "dataset", "key": "dataset", "value": "DS-003"}])


def test_a_table_whose_caveats_omit_the_rejection_is_refused(
    records: list[dict[str, str]],
) -> None:
    kept = [row for row in records if row["key"] != REJECTION]
    with pytest.raises(ClaimError, match="not in the table to be recounted"):
        inherited_from(kept)


# --- CA-7: per band, zero as zero, each criterion apart ---------------------------------------


def test_the_rejection_reaches_the_result_per_band(records: list[dict[str, str]]) -> None:
    bands = inherited_from(records).bands_rejected
    assert len(bands) > 1, "one band is a total wearing a band's name"
    assert len({band.band for band in bands}) == len(bands)


def test_zero_is_written_as_zero(records: list[dict[str, str]]) -> None:
    """*An absent number and a zero are indistinguishable to a reader and opposite in meaning.*"""
    for band in inherited_from(records).bands_rejected:
        assert band.considered > 0
        assert f"{band.rejected} of {band.considered}" in band.stated()
        if band.rejected == 0:
            assert "0 of" in band.stated()
            assert "0.00%" in band.stated()


def test_each_criterion_is_counted_apart(records: list[dict[str, str]]) -> None:
    for band in inherited_from(records).bands_rejected:
        assert "by dropped samples" in band.stated()
        assert "by RMS" in band.stated()
        assert band.by_dropped + band.by_rms >= band.rejected or band.rejected == 0


def test_a_rejection_caveat_that_is_only_a_total_is_refused() -> None:
    """`CA-7`: *a result that aggregates them* fails."""
    with pytest.raises(ClaimError, match="names no difficulty band"):
        rejection_per_band("13 of 1260 epochs were rejected (1.03%)")


def test_a_rejection_caveat_naming_a_band_twice_is_refused() -> None:
    twice = (
        "0.6-1.5 0 of 2 (0.00%), 0 by dropped samples and 0 by RMS; "
        "0.6-1.5 1 of 2 (50.00%), 1 by dropped samples and 0 by RMS"
    )
    with pytest.raises(ClaimError, match="names a band twice"):
        rejection_per_band(twice)


def test_a_result_that_drops_a_band_the_scores_cover_is_refused(
    records: list[dict[str, str]],
) -> None:
    """`CA-7`: *a result that drops a band* fails, and the scores say which bands there were."""
    present = [band.band for band in inherited_from(records).bands_rejected]
    with pytest.raises(ClaimError, match="missing"):
        inherited_from(records, labels=[*present, "9.9-99.9"])


def test_a_result_covering_exactly_its_bands_is_accepted(records: list[dict[str, str]]) -> None:
    present = [band.band for band in inherited_from(records).bands_rejected]
    assert inherited_from(records, labels=present).rejection


def test_the_proportion_of_an_empty_band_is_zero_and_not_an_error() -> None:
    assert BandRejection("0.6-1.5", 0, 0, 0, 0).proportion == 0.0


def test_covers_checks_nothing_when_no_band_is_named() -> None:
    """The default exists so a caller that has no labels yet is not forced to invent one."""
    covers((), [])
    covers((BandRejection("0.6-1.5", 0, 2, 0, 0),), [])
    with pytest.raises(ClaimError, match="missing"):
        covers((), ["0.6-1.5"])


# --- RF-13: what the result may not claim -----------------------------------------------------


def test_the_three_sentences_travel_with_the_result(records: list[dict[str, str]]) -> None:
    rows = inherited_from(records).declared()
    forbidden = [row for row in rows if row["scope"] == "may-not-claim"]
    assert len(forbidden) == len(MAY_NOT_CLAIM) == 3
    assert {row["key"] for row in forbidden} == {
        "experienced-load",
        "other-claims",
        "floor-three",
    }


def test_each_sentence_names_where_it_was_decided(records: list[dict[str, str]]) -> None:
    """A sentence whose source nobody can name is a number whose command nobody can name."""
    for _, sentence in MAY_NOT_CLAIM:
        assert "PRD-005 section 3" in sentence
        assert "RF-13" in sentence


def test_the_label_sentence_says_the_label_is_nominal_difficulty() -> None:
    carried = dict(MAY_NOT_CLAIM)["experienced-load"]
    assert "nominal item difficulty" in carried
    assert "before any participant saw it" in carried
    assert "never reported as evidence about another" in carried


def test_the_floor_sentence_names_the_amended_figure_and_refuses_the_old() -> None:
    carried = dict(MAY_NOT_CLAIM)["floor-three"]
    assert "0.201" in carried
    assert "never the 0.269" in carried
    assert "Q-019" in carried
    assert "v1.0.6" in carried and "v1.1.0" in carried


def test_the_other_claims_sentence_says_c2_and_c3_are_not_askable() -> None:
    carried = dict(MAY_NOT_CLAIM)["other-claims"]
    assert "C-2 or C-3" in carried
    assert "neither question is even askable" in carried


# --- the two travel together ------------------------------------------------------------------


def test_what_was_inherited_and_what_is_forbidden_are_one_list(
    records: list[dict[str, str]],
) -> None:
    """`RF-13`, in `PRD-004`'s `RF-6` shape: the two are written together or neither is."""
    rows = inherited_from(records).declared()
    scopes = {row["scope"] for row in rows}
    assert scopes == {"inherited", "rejection", "may-not-claim"}
    assert all(row["value"].strip() for row in rows)


def test_no_sentence_here_is_invented(records: list[dict[str, str]]) -> None:
    """Every row is a caveat the table wrote or one of §3's three. There is no third source."""
    written = {row["value"] for row in records if row["key"].startswith(CAVEAT_PREFIX)}
    quoted = {sentence for _, sentence in MAY_NOT_CLAIM}
    for row in inherited_from(records).declared():
        if row["scope"] == "rejection":
            continue
        assert row["value"] in written | quoted, row["key"]
