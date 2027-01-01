"""`RF-21` and `CA-12` of `PRD-005`: the rule for the PRD that first selects a hyperparameter.

Story `#207` of epic `#198`. **Last, and the only story whose subject does not exist.**

`CA-12` asks for something unusual and says why: each clause must be *a test that fails before it
passes, on a stub that selects*. Until a PRD selects something, **that stub is the only thing
these tests have to judge** - and a rule with nothing judging it is the shape `RF-1` exists to
refuse. So the stubs below are deliberately wrong selectors, one per clause, and each is **seen
to fail** against the clause it breaks and to pass the others.

Nothing here selects anything, names a grid or a candidate value, or touches `RF-19`'s frozen
`alpha=1.0`.
"""

from __future__ import annotations

import pytest

from neuroprofile.models.selection import (
    CLAUSES,
    FoldChoice,
    Selection,
    SelectionError,
    judge,
    judge_the_row,
)

PARTICIPANTS = tuple(f"sub-{number:03d}" for number in range(1, 19))
FIELD = "selected_per_fold"


def honest_choice(held_out: str, chosen: str) -> FoldChoice:
    """One fold's selection done the way `RF-21` requires, so a stub can break one thing."""
    training = [name for name in PARTICIPANTS if name != held_out]
    return FoldChoice(
        held_out=held_out,
        chosen=chosen,
        inner_train=frozenset(training[:12]),
        inner_validate=frozenset(training[12:]),
        informed_by=frozenset({held_out}),
    )


def honest(values: dict[str, str] | None = None) -> Selection:
    """A whole selection that `RF-21` permits. The stubs are departures from this one."""
    chosen = values or {name: "1.0" for name in PARTICIPANTS}
    choices = tuple(honest_choice(name, chosen[name]) for name in PARTICIPANTS)
    return Selection(parameter="alpha", result=choices, floor=choices)


def test_the_honest_selection_passes_every_clause() -> None:
    """Without this, four refusals would prove only that the module refuses everything."""
    selection = honest()
    judge(selection)
    judge_the_row({FIELD: selection.row()}, selection, field=FIELD)


# --- clause 1: inside a fold, never across folds ----------------------------------------------


def test_a_selector_that_pools_scores_across_folds_fails() -> None:
    """`CA-12`'s first stub. `C-1`: *any hyperparameter chosen by looking at scores*."""
    pooling = tuple(
        FoldChoice(
            held_out=name,
            chosen="1.0",
            inner_train=frozenset(PARTICIPANTS[:12]) - {name},
            inner_validate=frozenset(PARTICIPANTS[12:]) - {name},
            informed_by=frozenset(PARTICIPANTS),
        )
        for name in PARTICIPANTS
    )
    with pytest.raises(SelectionError, match=CLAUSES[0]):
        judge(Selection(parameter="alpha", result=pooling, floor=pooling))


def test_pooling_is_leakage_even_when_the_inner_split_is_honest() -> None:
    """`RF-21` says so in those words, so the two clauses are checked apart and not together."""
    honest_inner = honest().result[0]
    pooled = FoldChoice(
        held_out=honest_inner.held_out,
        chosen=honest_inner.chosen,
        inner_train=honest_inner.inner_train,
        inner_validate=honest_inner.inner_validate,
        informed_by=frozenset(PARTICIPANTS),
    )
    with pytest.raises(SelectionError, match=CLAUSES[0]):
        judge(Selection(parameter="alpha", result=(pooled,), floor=(pooled,)))


def test_the_floor_is_judged_for_pooling_too() -> None:
    """A floor tuned by pooling is a floor chosen by looking at scores, whoever it belongs to."""
    clean = honest().result
    pooled = tuple(
        FoldChoice(
            held_out=choice.held_out,
            chosen=choice.chosen,
            inner_train=choice.inner_train,
            inner_validate=choice.inner_validate,
            informed_by=frozenset(PARTICIPANTS),
        )
        for choice in clean
    )
    with pytest.raises(SelectionError, match="floor"):
        judge(Selection(parameter="alpha", result=clean, floor=pooled))


# --- clause 2: the inner split is over participants -------------------------------------------


def test_an_inner_split_that_splits_a_participants_epochs_fails() -> None:
    """`CA-12`'s second stub: it reintroduces inside the fold what the outer split prevents."""
    shared = PARTICIPANTS[5]
    broken = FoldChoice(
        held_out=PARTICIPANTS[0],
        chosen="1.0",
        inner_train=frozenset({PARTICIPANTS[1], shared}),
        inner_validate=frozenset({PARTICIPANTS[2], shared}),
        informed_by=frozenset({PARTICIPANTS[0]}),
    )
    with pytest.raises(SelectionError, match=CLAUSES[1]):
        judge(Selection(parameter="alpha", result=(broken,), floor=(broken,)))


def test_an_inner_split_that_sees_the_held_out_participant_fails() -> None:
    peeking = FoldChoice(
        held_out=PARTICIPANTS[0],
        chosen="1.0",
        inner_train=frozenset({PARTICIPANTS[0], PARTICIPANTS[1]}),
        inner_validate=frozenset({PARTICIPANTS[2]}),
        informed_by=frozenset({PARTICIPANTS[0]}),
    )
    with pytest.raises(SelectionError, match="held-out participant"):
        judge(Selection(parameter="alpha", result=(peeking,), floor=(peeking,)))


def test_an_inner_split_with_an_empty_side_fails() -> None:
    """Not a split, so the value was chosen from nothing - which would pass the other clauses."""
    empty = FoldChoice(
        held_out=PARTICIPANTS[0],
        chosen="1.0",
        inner_train=frozenset({PARTICIPANTS[1]}),
        inner_validate=frozenset(),
        informed_by=frozenset({PARTICIPANTS[0]}),
    )
    with pytest.raises(SelectionError, match="empty side"):
        judge(Selection(parameter="alpha", result=(empty,), floor=(empty,)))


# --- clause 3: the floor gets the same selection ----------------------------------------------


def test_a_tuned_result_against_an_untuned_floor_fails() -> None:
    """`CA-12`'s third stub, and `RF-21` calls this *the clause that is not obvious*.

    It exists only because `B` was answered before `E`: `RF-19` ties the floor's machinery to the
    result's *so that the difference between them is the feature set and never the machinery*, and
    a tuned result against an untuned floor makes that sentence false.
    """
    tuned = honest({name: f"{0.1 * position:.1f}" for position, name in enumerate(PARTICIPANTS)})
    untuned = honest().result
    with pytest.raises(SelectionError, match=CLAUSES[2]):
        judge(Selection(parameter="alpha", result=tuned.result, floor=untuned))


def test_a_floor_selected_over_different_folds_fails() -> None:
    selection = honest()
    with pytest.raises(SelectionError, match=CLAUSES[2]):
        judge(
            Selection(
                parameter="alpha",
                result=selection.result,
                floor=selection.floor[:-1],
            )
        )


def test_the_message_says_which_folds_differ() -> None:
    """A message saying *something is wrong* is one the reader has to re-derive."""
    tuned = honest({**{name: "1.0" for name in PARTICIPANTS}, PARTICIPANTS[3]: "9.9"})
    with pytest.raises(SelectionError, match=PARTICIPANTS[3]):
        judge(Selection(parameter="alpha", result=tuned.result, floor=honest().floor))


# --- clause 4: what was selected is reported, per fold ----------------------------------------


def test_a_record_that_reports_a_selected_value_as_a_constant_fails() -> None:
    """`CA-12`'s fourth stub. *Eighteen different values read as eighteen and not as one.*"""
    selection = honest(
        {name: f"{0.1 * position:.1f}" for position, name in enumerate(PARTICIPANTS)}
    )
    with pytest.raises(SelectionError, match=CLAUSES[3]):
        judge_the_row({FIELD: "1.0"}, selection, field=FIELD)


def test_a_record_that_collapses_to_the_commonest_value_fails() -> None:
    """Especially then, since that is the version a reader believes."""
    values = {name: "1.0" for name in PARTICIPANTS}
    values[PARTICIPANTS[0]] = "0.1"
    selection = honest(values)
    with pytest.raises(SelectionError, match=PARTICIPANTS[0]):
        judge_the_row({FIELD: "1.0"}, selection, field=FIELD)


def test_a_record_that_states_no_selection_at_all_fails() -> None:
    selection = honest()
    with pytest.raises(SelectionError, match="states no"):
        judge_the_row({FIELD: "   "}, selection, field=FIELD)


def test_the_row_names_every_fold_and_its_value() -> None:
    selection = honest(
        {name: f"{0.1 * position:.1f}" for position, name in enumerate(PARTICIPANTS)}
    )
    row = selection.row()
    judge_the_row({FIELD: row}, selection, field=FIELD)
    assert row.count("=") == len(PARTICIPANTS) == 18


# --- the rule itself ---------------------------------------------------------------------------


def test_selecting_in_no_fold_at_all_is_not_a_way_round_the_rule() -> None:
    with pytest.raises(SelectionError, match="nowhere is not one of the places"):
        judge(Selection(parameter="alpha", result=(), floor=()))


def test_no_clause_is_a_substring_of_another() -> None:
    """A property the tests above depend on, so it is asserted rather than assumed.

    Each of them matches a refusal by its clause's text. If one clause were contained in another,
    a test for the wrong clause would pass against the right refusal and none of us would know.
    """
    assert len(CLAUSES) == 4
    for clause in CLAUSES:
        assert clause.strip()
        others = [other for other in CLAUSES if other != clause]
        assert not any(clause in other for other in others), clause


def test_nothing_in_this_prd_selects_anything() -> None:
    """`E3`, and `§3` still excludes the execution: answering a question is not running it."""
    from neuroprofile.models import estimator

    assert estimator.CLASSIFIER["alpha"] == 1.0
    assert "alpha" in estimator.CLASSIFIER
    import inspect

    assert inspect.signature(estimator.pipeline).parameters == {}
