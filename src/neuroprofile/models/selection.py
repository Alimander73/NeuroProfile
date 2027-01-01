"""`RF-21` and `CA-12` of `PRD-005`: the rule for the PRD that first selects a hyperparameter.

**Nothing in this PRD selects anything.** `Q-005`'s closure sent the question here in its own
words - *whether the selection is a nested cross-validation or something else belongs to the PRD
that first fits a model* - and the owner answered `E3` on 2027-01-01: **the shape is written here
and the execution stays out of scope.** Answering a question and running the thing are two
different things.

So this module **judges a selection that has already happened** rather than performing one. Until
a PRD selects something the only thing it has to judge is a deliberately wrong stub in `tests/`,
and that is the point: *a rule with nothing judging it is the shape `RF-1` exists to refuse.*
This repository found that defect nine times in the nine days to 2026-12-31, always a property
stated without the mechanism that would keep it true.

**Its own risk, which belongs here and not only in the PRD.** A rule written before anything has
been fitted can be a rule decided ahead of the evidence - the defect that kept `Q-014` asleep for
eleven days. The defence is not that the rule is obviously right: it is that **none of the four
clauses is new.** Three restate `C-1` and `RF-19` at the exact place selection would break them,
and the fourth is `RF-12`'s own rule applied to a value that does not exist yet. A later PRD that
finds a clause wrong **amends `RF-21` visibly** rather than writing a fresh rule around it.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from ..refusal import RefusalError

__all__ = [
    "CLAUSES",
    "FoldChoice",
    "Selection",
    "SelectionError",
    "judge",
    "judge_the_row",
]

CLAUSES: tuple[str, ...] = (
    "selection happens inside a fold, never across folds",
    "the inner split is over participants, like the outer one",
    "whatever selection the result gets, RF-1's floor gets the same",
    "what was selected is reported, per fold",
)
"""`RF-21`'s four, in order, so a failure can name which one it is."""


class SelectionError(RefusalError):
    """A selection that `RF-21` forbids, named by the clause it breaks."""


@dataclass(frozen=True, slots=True)
class FoldChoice:
    """What one outer fold chose, and what it looked at to choose it.

    `informed_by` is the part that makes clause 1 checkable. A selection that **pooled** scores
    names more than its own fold there, and pooling is the *hyperparameter chosen by looking at
    scores* `C-1` calls leakage - **whether or not the inner split is honest**, which is why this
    is checked apart from clause 2 rather than folded into it.
    """

    held_out: str
    chosen: str
    inner_train: frozenset[str]
    inner_validate: frozenset[str]
    informed_by: frozenset[str]

    @property
    def inner_participants(self) -> frozenset[str]:
        return self.inner_train | self.inner_validate


@dataclass(frozen=True, slots=True)
class Selection:
    """One parameter's selection over the outer folds, for the result **and for the floor**."""

    parameter: str
    result: tuple[FoldChoice, ...]
    floor: tuple[FoldChoice, ...]

    def row(self) -> str:
        """`RF-12`'s field: the value chosen **in each fold**, never collapsed."""
        return " ".join(f"{choice.held_out}={choice.chosen}" for choice in self.result)


def _clause_one(choices: Iterable[FoldChoice], *, whose: str) -> None:
    for choice in choices:
        outside = choice.informed_by - {choice.held_out}
        if outside:
            raise SelectionError(
                f"{CLAUSES[0]}: the {whose} choice for fold {choice.held_out!r} was informed by "
                f"{sorted(outside)}. Pooling scores across the folds to pick one value for all of "
                "them is the hyperparameter chosen by looking at scores that C-1 names as "
                "leakage, and it is leakage whether or not the inner split is honest."
            )


def _clause_two(choices: Iterable[FoldChoice], *, whose: str) -> None:
    for choice in choices:
        both = choice.inner_train & choice.inner_validate
        if both:
            raise SelectionError(
                f"{CLAUSES[1]}: the {whose} inner split for fold {choice.held_out!r} puts "
                f"{sorted(both)} on both sides. C-1's claim is the unseen participant, and an "
                "inner split that splits a participant's epochs reintroduces inside the fold "
                "exactly what the outer split exists to prevent."
            )
        if choice.held_out in choice.inner_participants:
            raise SelectionError(
                f"{CLAUSES[1]}: the {whose} inner split for fold {choice.held_out!r} includes the "
                "held-out participant. The inner split is a grouped one over the seventeen on the "
                "training side and nothing else."
            )
        if not choice.inner_train or not choice.inner_validate:
            raise SelectionError(
                f"{CLAUSES[1]}: the {whose} inner split for fold {choice.held_out!r} has an empty "
                "side, so it is not a split and chose its value from nothing."
            )


def _clause_three(selection: Selection) -> None:
    chosen = {choice.held_out: choice.chosen for choice in selection.result}
    floored = {choice.held_out: choice.chosen for choice in selection.floor}
    if chosen.keys() != floored.keys():
        raise SelectionError(
            f"{CLAUSES[2]}: the result selected over {sorted(chosen)} and the floor over "
            f"{sorted(floored)}. RF-19 ties the floor's machinery to the result's so that the "
            "difference between them is the feature set and never the machinery."
        )
    differing = sorted(fold for fold in chosen if chosen[fold] != floored[fold])
    if differing:
        raise SelectionError(
            f"{CLAUSES[2]}: {selection.parameter} differs between the result and the floor in "
            f"{differing}. A tuned result against an untuned floor makes RF-19's sentence false "
            "and inflates the result against its own floor."
        )


def judge(selection: Selection) -> None:
    """Hold a selection against `RF-21`'s first three clauses. Clause 4 judges the **row**.

    Raises on the first clause broken, naming it, because a message that says *something is wrong
    with your selection* is a message whoever reads it will have to re-derive.
    """
    if not selection.result:
        raise SelectionError(
            f"{selection.parameter} was selected in no fold at all. RF-21 is a rule about where a "
            "selection may happen, and nowhere is not one of the places."
        )
    _clause_one(selection.result, whose="result")
    _clause_one(selection.floor, whose="floor")
    _clause_two(selection.result, whose="result")
    _clause_two(selection.floor, whose="floor")
    _clause_three(selection)


def judge_the_row(row: Mapping[str, str], selection: Selection, *, field: str) -> None:
    """`RF-21` clause 4: **a selected value is not a constant and the record may not present it as
    one.**

    `RF-12`'s row carries the value chosen in each fold, so eighteen different values read as
    eighteen and not as one. A record that collapses them is refused even when the collapsed value
    is the one most folds chose - especially then, since that is the version a reader believes.
    """
    stated = row.get(field, "")
    if not stated.strip():
        raise SelectionError(
            f"{CLAUSES[3]}: the record states no {field!r}. RF-12's row carries the value chosen "
            "in each fold."
        )
    for choice in selection.result:
        if f"{choice.held_out}={choice.chosen}" not in stated:
            raise SelectionError(
                f"{CLAUSES[3]}: the record does not state what fold {choice.held_out!r} chose. A "
                "selected value is not a constant and the record may not present it as one: "
                f"eighteen different values read as eighteen and not as one. The row says "
                f"{stated!r}."
            )
