"""Splits that license a claim, and the check that refuses the ones that do not.

`../../docs/science/validation-protocol.md` is the policy; this module is the part of it that
executes. The design follows one idea: **a split is not a technical detail, it is the sentence you
are allowed to write.** So a split is always made *for a named claim*, and the checker is told which
claim it is certifying rather than guessing.

Two functions do the work and they are deliberately independent:

- `violations` reads a split and reports what is wrong with it for a given claim. It never makes a
  split, so it cannot share a bug with the splitters.
- `leave_one_group_out` and `grouped_k_fold` make splits. The tests cross them: every fold a
  splitter produces is handed to the checker, and a split contaminated by hand must be refused.

Degenerate input raises instead of returning something plausible. A fold count of one, a single
group, an empty dataset: each of those silently produces a number that looks like a result, which is
the failure this module exists to prevent.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Hashable, Iterable, Iterator, Sequence
from dataclasses import dataclass

__all__ = [
    "CLAIMS",
    "Epoch",
    "Fold",
    "LeakageError",
    "assert_clean",
    "grouped_k_fold",
    "groups_of",
    "leave_one_group_out",
    "violations",
]


class LeakageError(AssertionError):
    """A split places the same unit on both sides of the claim it is supposed to license."""


@dataclass(frozen=True, slots=True)
class Epoch:
    """One segment of signal, carrying only what a split decision needs.

    Nothing here is EEG. Keeping the split layer ignorant of the signal is what lets the leakage
    rules be tested without a single recording on disk, which is the only reason they can be
    asserted at bootstrap (ADR-0003: no data in the repository).
    """

    participant: str
    session: str
    device: str
    offset_s: float = 0.0


# What each claim forbids on both sides of a split. The key *is* the claim: for an unseen-session
# claim the participant may legitimately appear in training, so the unit is the session within the
# participant, not the participant.
CLAIMS: dict[str, Callable[[Epoch], Hashable]] = {
    "unseen-participant": lambda epoch: epoch.participant,
    "unseen-session": lambda epoch: (epoch.participant, epoch.session),
    "unseen-device": lambda epoch: epoch.device,
}


@dataclass(frozen=True, slots=True)
class Fold:
    """One train/test division, labelled with the claim it was built for and what it held out."""

    claim: str
    held_out: Hashable
    train: tuple[Epoch, ...]
    test: tuple[Epoch, ...]


def _key(claim: str) -> Callable[[Epoch], Hashable]:
    try:
        return CLAIMS[claim]
    except KeyError:
        raise ValueError(
            f"unknown claim {claim!r}; the protocol defines {sorted(CLAIMS)}"
        ) from None


def groups_of(epochs: Iterable[Epoch], *, claim: str) -> dict[Hashable, list[Epoch]]:
    """The epochs of each unit the claim treats as indivisible, in first-seen order."""
    key = _key(claim)
    grouped: dict[Hashable, list[Epoch]] = {}
    for epoch in epochs:
        grouped.setdefault(key(epoch), []).append(epoch)
    return grouped


def violations(train: Iterable[Epoch], test: Iterable[Epoch], *, claim: str) -> list[str]:
    """What is wrong with this split for this claim. Empty means the claim is licensed.

    Checks the claim it was given and nothing else. An unseen-session split is *expected* to share
    participants, and reporting that as a problem would push people towards the stricter split for
    the wrong reason — which teaches them that the checker is noise.
    """
    key = _key(claim)
    train = list(train)
    test = list(test)
    problems: list[str] = []
    if not train:
        problems.append("the training side is empty")
    if not test:
        problems.append("the test side is empty")
    shared = sorted(
        {key(e) for e in train} & {key(e) for e in test},
        key=repr,
    )
    problems.extend(
        f"{unit!r} appears on both sides, so this split does not license {claim!r}"
        for unit in shared
    )
    return problems


def assert_clean(train: Iterable[Epoch], test: Iterable[Epoch], *, claim: str) -> None:
    """Raise `LeakageError` unless the split licenses the claim. The gate, for pipelines."""
    problems = violations(train, test, claim=claim)
    if problems:
        raise LeakageError("; ".join(problems))


def leave_one_group_out(epochs: Sequence[Epoch], *, claim: str) -> Iterator[Fold]:
    """One fold per unit, that unit held out.

    The protocol asks for this below about twenty units, where a single split is a lottery: with
    fifteen participants, which five land in the test set moves the score more than the model does.
    """
    grouped = groups_of(epochs, claim=claim)
    if len(grouped) < 2:
        raise ValueError(
            f"{claim!r} needs at least two units to split on; found {len(grouped)}. "
            "A claim about unseen units cannot be made from one unit."
        )
    for held_out, held in grouped.items():
        train = tuple(e for unit, group in grouped.items() if unit != held_out for e in group)
        yield Fold(claim=claim, held_out=held_out, train=train, test=tuple(held))


def grouped_k_fold(epochs: Sequence[Epoch], *, claim: str, folds: int, seed: int) -> Iterator[Fold]:
    """`folds` folds, whole units only, shuffled deterministically by `seed`.

    `seed` is required rather than defaulted: an unrecorded shuffle makes a reported number
    impossible to reproduce, and the ledger row has nowhere to put a seed nobody passed.
    """
    if folds < 2:
        raise ValueError(f"{folds} folds is not a split; at least two are needed")
    grouped = groups_of(epochs, claim=claim)
    units = list(grouped)
    if len(units) < folds:
        raise ValueError(
            f"{claim!r} has {len(units)} units, which cannot fill {folds} folds. "
            "Fewer folds, or a claim with more units."
        )
    random.Random(seed).shuffle(units)
    for fold in range(folds):
        test_units = set(units[fold::folds])
        held_out = tuple(sorted(test_units, key=repr))
        yield Fold(
            claim=claim,
            held_out=held_out,
            train=tuple(e for unit in units if unit not in test_units for e in grouped[unit]),
            test=tuple(e for unit in units if unit in test_units for e in grouped[unit]),
        )
