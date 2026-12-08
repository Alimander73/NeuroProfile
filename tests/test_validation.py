"""Q-003 says the test is the part that makes the policy real. This is that test.

Every rule is asserted in both directions. The positive controls hand the checker a split that
leaks and require a refusal; the negative controls hand it a split that is legitimately permissive
and require it to stay quiet. Only the second kind can catch a checker that refuses everything, and
a checker that refuses everything is the one people switch off.

The splitters and the checker are crossed on purpose: every fold a splitter produces is handed to
the checker, so a bug would have to exist identically in both to pass.
"""

from __future__ import annotations

import pytest

from neuroprofile.validation import (
    CLAIMS,
    Epoch,
    LeakageError,
    assert_clean,
    grouped_k_fold,
    groups_of,
    leave_one_group_out,
    violations,
)


def cohort(
    participants: int = 6, sessions: int = 2, epochs: int = 5, device: str = "actichamp-62"
) -> list[Epoch]:
    """A synthetic cohort. No signal, because a split decision never looks at one."""
    return [
        Epoch(participant=f"sub-{p:03d}", session=f"ses-{s}", device=device, offset_s=e * 2.0)
        for p in range(1, participants + 1)
        for s in range(1, sessions + 1)
        for e in range(epochs)
    ]


# --- the failure this module exists to prevent --------------------------------------------


def test_a_random_split_over_epochs_is_refused() -> None:
    """The positive control that matters: the split everybody reaches for first.

    Interleaving epochs puts the same participant on both sides. It is the split that produces the
    publishable-looking number, and it licenses nothing.
    """
    epochs = cohort()
    train, test = epochs[0::2], epochs[1::2]
    problems = violations(train, test, claim="unseen-participant")
    assert problems, "a random split over epochs was accepted"
    assert len(problems) == 6, "every participant should have been named"
    with pytest.raises(LeakageError):
        assert_clean(train, test, claim="unseen-participant")


def test_one_contaminated_participant_is_enough_to_refuse() -> None:
    """A single leaked unit is a leak. There is no acceptable amount."""
    epochs = cohort()
    held = [e for e in epochs if e.participant == "sub-001"]
    train = [e for e in epochs if e.participant != "sub-001"] + held[:1]
    problems = violations(train, held, claim="unseen-participant")
    assert len(problems) == 1
    assert "sub-001" in problems[0]
    assert "unseen-participant" in problems[0]


def test_a_clean_participant_split_passes() -> None:
    """Negative control. Without it, refusing everything would satisfy the tests above."""
    epochs = cohort()
    train = [e for e in epochs if e.participant not in {"sub-005", "sub-006"}]
    test = [e for e in epochs if e.participant in {"sub-005", "sub-006"}]
    assert violations(train, test, claim="unseen-participant") == []
    assert_clean(train, test, claim="unseen-participant")


# --- each claim checks its own unit and not another ---------------------------------------


def test_an_unseen_session_split_may_share_participants() -> None:
    """The negative control that keeps the checker honest about what each claim means.

    For an unseen-session claim the participant appearing on both sides is the design, not a leak.
    A checker that flagged it would be teaching people to ignore it.
    """
    epochs = cohort(participants=4, sessions=2)
    train = [e for e in epochs if e.session == "ses-1"]
    test = [e for e in epochs if e.session == "ses-2"]
    assert violations(train, test, claim="unseen-session") == []
    # And the same split must not be mistaken for the stronger claim.
    assert violations(train, test, claim="unseen-participant")


def test_the_same_session_on_both_sides_is_refused() -> None:
    epochs = cohort(participants=2, sessions=2)
    train, test = epochs[0::2], epochs[1::2]
    assert violations(train, test, claim="unseen-session")


def test_the_device_claim_is_only_about_the_device() -> None:
    a = cohort(participants=3, device="brainproducts-64")
    b = cohort(participants=3, device="mobile-19")
    assert violations(a, b, claim="unseen-device") == []
    # Same participants on both sides: fine for a device claim, fatal for a participant one.
    assert violations(a, b, claim="unseen-participant")
    assert violations(a, a, claim="unseen-device")


def test_an_empty_side_is_a_problem_not_a_pass() -> None:
    epochs = cohort()
    assert "the test side is empty" in violations(epochs, [], claim="unseen-participant")
    assert "the training side is empty" in violations([], epochs, claim="unseen-participant")


def test_an_unknown_claim_is_refused_rather_than_guessed() -> None:
    with pytest.raises(ValueError, match="unknown claim"):
        violations(cohort(), cohort(), claim="unseen-weather")


# --- the splitters, each fold certified by the checker -------------------------------------


@pytest.mark.parametrize("claim", sorted(CLAIMS))
def test_every_fold_of_leave_one_out_is_clean(claim: str) -> None:
    epochs = cohort(participants=4, sessions=2) + cohort(participants=4, device="mobile-19")
    for fold in leave_one_group_out(epochs, claim=claim):
        assert violations(fold.train, fold.test, claim=claim) == [], fold.held_out


def test_leave_one_out_holds_every_unit_out_exactly_once() -> None:
    epochs = cohort(participants=5)
    folds = list(leave_one_group_out(epochs, claim="unseen-participant"))
    assert [f.held_out for f in folds] == [f"sub-{p:03d}" for p in range(1, 6)]
    assert sum(len(f.test) for f in folds) == len(epochs), "the test sides must tile the data"


def test_leave_one_out_refuses_a_single_unit() -> None:
    """A claim about unseen units cannot be made from one unit, and silence here would hide that."""
    epochs = cohort(participants=1)
    with pytest.raises(ValueError, match="at least two units"):
        list(leave_one_group_out(epochs, claim="unseen-participant"))


@pytest.mark.parametrize("folds", [2, 3, 5])
def test_every_fold_of_grouped_k_fold_is_clean(folds: int) -> None:
    epochs = cohort(participants=10)
    produced = list(grouped_k_fold(epochs, claim="unseen-participant", folds=folds, seed=7))
    assert len(produced) == folds
    for fold in produced:
        assert violations(fold.train, fold.test, claim="unseen-participant") == []


def test_grouped_k_fold_partitions_the_data() -> None:
    epochs = cohort(participants=9)
    produced = list(grouped_k_fold(epochs, claim="unseen-participant", folds=3, seed=7))
    assert sum(len(f.test) for f in produced) == len(epochs)
    seen = [e for f in produced for e in f.test]
    assert len(set(seen)) == len(set(epochs)), "an epoch was tested twice or not at all"


def test_grouped_k_fold_is_reproducible_from_its_seed() -> None:
    """An unrecorded shuffle makes a reported number impossible to reproduce."""
    epochs = cohort(participants=8)

    def held(seed: int) -> list[object]:
        folds = grouped_k_fold(epochs, claim="unseen-participant", folds=4, seed=seed)
        return [f.held_out for f in folds]

    one, same, other = held(1), held(1), held(2)
    assert one == same
    assert one != other, "two seeds produced the same partition; the shuffle is not doing anything"


def test_grouped_k_fold_refuses_more_folds_than_units() -> None:
    with pytest.raises(ValueError, match="cannot fill"):
        list(grouped_k_fold(cohort(participants=3), claim="unseen-participant", folds=5, seed=1))


def test_one_fold_is_not_a_split() -> None:
    with pytest.raises(ValueError, match="not a split"):
        list(grouped_k_fold(cohort(), claim="unseen-participant", folds=1, seed=1))


# --- grouping ------------------------------------------------------------------------------


def test_groups_are_the_unit_the_claim_treats_as_indivisible() -> None:
    epochs = cohort(participants=3, sessions=2, epochs=4)
    assert len(groups_of(epochs, claim="unseen-participant")) == 3
    assert len(groups_of(epochs, claim="unseen-session")) == 6
    assert len(groups_of(epochs, claim="unseen-device")) == 1
