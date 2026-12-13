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

**Added 2026-12-13 by story `#63`**: a split is not the only thing that can leak. A per-participant
transform fitted on that participant's **labelled trials** has seen the fold's class distribution
without a single epoch crossing over, which is the shape `C-1`'s 2026-12-11 amendment forbids until
the protocol carries a rule of its own. `normalisation_violations` judges a **declaration** of what
a transform was fitted on - no array, no EEG, so `CA-7` still holds - and `signal/normalisation.py`
is the other half, the one that holds the samples and refuses to hand over the wrong ones. Whether
that rule reaches `C-2` and `C-3`, where the participant may legitimately appear on both sides, is
**open as `Q-016`**; the strict reading applied here is provisional and nothing can run under those
claims today.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Hashable, Iterable, Iterator, Sequence
from dataclasses import dataclass

__all__ = [
    "CLAIMS",
    "FIXATION_MARKER",
    "Epoch",
    "Fold",
    "LeakageError",
    "Normalisation",
    "assert_clean",
    "assert_admissible",
    "grouped_k_fold",
    "groups_of",
    "leave_one_group_out",
    "normalisation_violations",
    "violations",
]

FIXATION_MARKER = "started_tutorial_artihmetic"
"""The marker `Q-011` fixed the baseline on, misspelled as `DS-003` misspells it."""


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


@dataclass(frozen=True, slots=True)
class Normalisation:
    """What a per-participant transform was fitted on, declared so that it can be judged.

    Nothing here is an array either. A declaration is what a report has to carry anyway - *this is
    what my scaler saw* - and judging the declaration is what lets the rule be asserted with no
    recording on disk, which is the same reason `Epoch` above carries no signal.

    `labelled_trials` is the count of labelled trials inside the segment the transform was fitted
    on. Zero is the admissible answer; anything above zero is the deferred option, whatever it is
    called.
    """

    marker: str
    labelled_trials: int
    per_participant: bool = True


def normalisation_violations(normalisation: Normalisation, *, claim: str) -> list[str]:
    """What is wrong with this footing for this claim. Empty means the protocol allows it.

    The rule, from `validation-protocol.md` under claim `C-1`, amended 2026-12-11 on the owner's
    decision closing `Q-012`: a per-participant transform may be fitted on a held-out participant's
    own data **only when the segment it is fitted on carries no condition**.

    *Provisional for two of the three claims, and that is `Q-016`.* The protocol writes this rule
    under `C-1`. It does not say what it means for `C-2` or `C-3`, where the participant may
    legitimately appear on both sides. The leak has the same shape under all three - a transform
    that has seen labelled trials has seen their labels - so the same rule is applied to each, which
    is the strict direction. That extension began as this module's reading; on 2026-12-13 the owner
    chose to **give it a question number rather than confirm it**, so the behaviour here is
    unchanged and settled only when a dataset supporting `C-2` is on disk. Measured the same day:
    `DS-003` has no session level in any of its 18 participants, so nothing can run under `C-2`
    today and this position costs nothing while it waits.
    """
    _key(claim)
    problems: list[str] = []
    if normalisation.labelled_trials > 0:
        problems.append(
            f"the transform was fitted on a segment containing "
            f"{normalisation.labelled_trials} labelled trial(s), so it has seen the fold's class "
            f"distribution and does not license {claim!r}. validation-protocol.md, claim C-1: "
            "admissible only when the segment carries no condition. Q-012 deferred this option on "
            "2026-12-11 and it becomes available when this protocol carries a rule for it"
        )
    if normalisation.per_participant and normalisation.marker != FIXATION_MARKER:
        problems.append(
            f"the transform was fitted on a segment from {normalisation.marker!r} and not from "
            f"{FIXATION_MARKER!r}, the only segment Q-012 established carries no condition"
        )
    return problems


def assert_admissible(normalisation: Normalisation, *, claim: str) -> None:
    """Raise `LeakageError` unless the protocol allows this footing. The gate, for pipelines."""
    problems = normalisation_violations(normalisation, claim=claim)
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
