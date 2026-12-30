"""The rule of `#176`, asserted rather than written down: which failures are refusals.

Decided by the owner on 2026-12-30. `RefusalError` means *this input cannot be processed*;
`InvariantError` means *this code contradicts itself*. The command catches the first and reports it
with a sentence and exit `2`; the second ends in a traceback on purpose, where the person who can
fix it is reading the stack.

This module exists because **the rule is only as good as the day nobody quietly breaks it**. Making
a guard into a refusal is a one-word edit — a base class — and it would turn a programming mistake
into a report about a file that is fine. Both lists below are therefore asserted, the second as
firmly as the first: a family that must **not** be a refusal is checked for not being one.

The measurement these lists come from is in `#176`'s comments: counting the families the walk can
raise said ten, reading their raise sites one by one said three whole ones and two halves. The five
invariant-only families are not a backlog. They are guards that are working.
"""

from __future__ import annotations

import pytest

from neuroprofile.data.brainvision import SamplesError
from neuroprofile.data.dataset import DatasetError
from neuroprofile.data.events import EventsError
from neuroprofile.refusal import InvariantError, RefusalError
from neuroprofile.signal.attenuation import AttenuationError
from neuroprofile.signal.bands import BandError, MontageCoverageError, MontageError
from neuroprofile.signal.features import FeatureError, UndefinedRatioError
from neuroprofile.signal.filtering import FilterDeclarationError, FilterError
from neuroprofile.signal.provenance import ProvenanceError
from neuroprofile.signal.rejection import RejectionError
from neuroprofile.signal.spectra import SpectrumError
from neuroprofile.signal.windows import WindowError

REFUSALS: tuple[type[Exception], ...] = (
    DatasetError,
    SamplesError,
    EventsError,
    FilterError,
    WindowError,
    MontageCoverageError,
    UndefinedRatioError,
)
"""Every raise site of these is a statement about the input: a manifest that does not match its
bytes, a header its binary contradicts, an events table that contradicts its declared shape, a
recording the declared filter cannot be applied to, a window that does not fit the samples, a
montage `RF-16`'s frozen map was not written for, a band power of zero on either side of
`RF-17`'s ratio. The last two joined on 2026-12-30 (`#182`, option C) and both are **reachable
from a dataset**: `tests/test_features_command.py` drives the command into each."""

NOT_REFUSALS: tuple[type[Exception], ...] = (
    RejectionError,
    SpectrumError,
    AttenuationError,
    BandError,
    ProvenanceError,
    FilterDeclarationError,
)
"""Guards. A segment that is not two-dimensional, a band that is not one of `RF-2`'s five, an epoch
whose length `PRD-002` guarantees, a declaration contradicting itself: **no file can arrange any of
them**, and the command tracebacking on them is correct rather than a gap."""


@pytest.mark.parametrize("family", REFUSALS, ids=lambda f: f.__name__)
def test_a_refusal_is_catchable_as_one(family: type[Exception]) -> None:
    """One `except RefusalError` reaches it, which is what lets the command stop keeping a list."""
    assert issubclass(family, RefusalError)


@pytest.mark.parametrize("family", NOT_REFUSALS, ids=lambda f: f.__name__)
def test_a_guard_is_not_catchable_as_a_refusal(family: type[Exception]) -> None:
    """The half of the rule a one-word edit could undo without any test noticing."""
    assert not issubclass(family, RefusalError), (
        f"{family.__name__} became a RefusalError. The command would report this repository's own "
        "mistake as unusable input, and send whoever reads it to inspect a file that is fine"
    )


def test_a_refusal_stays_a_value_error_so_no_existing_caller_changed_behaviour() -> None:
    """Why the base is a `ValueError`: every family that inherits it already was one."""
    assert issubclass(RefusalError, ValueError)


def test_an_invariant_is_not_a_value_error_and_follows_the_precedent() -> None:
    """`NormalisationError` and `LeakageError` were `AssertionError`s before this module existed.

    The distinction was already in the repository, stated in two classes' base and nowhere a reader
    would meet it as a rule. `InvariantError` is that statement given a name.
    """
    assert issubclass(InvariantError, AssertionError)
    assert not issubclass(InvariantError, ValueError)


def test_the_two_bases_cannot_be_caught_by_one_clause() -> None:
    """The whole arrangement rests on this: no `except` reaches both by accident."""
    assert not issubclass(RefusalError, InvariantError)
    assert not issubclass(InvariantError, RefusalError)


# --- #182: undecided means unchanged -----------------------------------------------------

UNDECIDED: tuple[type[Exception], ...] = (MontageError, FeatureError)
"""`#182` decided the two sites a dataset can reach and **left four alone**, in these two families.

A name `region()` or `of_channel()` does not hold; a footing that failed `RF-14` with a caller that
asked anyway; a declaration the normalisation checker rejects; two sides filtered differently. Each
is a fact about the recording read one way and about this code read the other, and `#176` closed on
the rule that a split is never decided in passing.
"""


@pytest.mark.parametrize("family", UNDECIDED, ids=lambda f: f.__name__)
def test_an_undecided_family_still_behaves_exactly_as_it_did(family: type[Exception]) -> None:
    """Undecided has to mean *unchanged*, or the decision was taken by whoever edited last.

    Neither base, so nothing catches these and they end in a traceback, which is what they did
    before `refusal.py` existed. The day `#182`'s four sites are decided, this test is the one to
    delete — deliberately, by somebody reading it.
    """
    assert not issubclass(family, RefusalError), (
        f"{family.__name__} became a RefusalError, which #182 explicitly did not decide"
    )
    assert not issubclass(family, InvariantError)


def test_the_two_decided_families_are_still_their_old_family_too() -> None:
    """Why the two new classes have two bases: no caller or test that names the family changed.

    `#182`'s option C was *decide the two reachable sites and disturb nothing else*. Inheriting the
    old family is how that was kept literal — every `except MontageError` and every
    `pytest.raises(FeatureError)` written before 2026-12-30 still catches what it used to.
    """
    assert issubclass(MontageCoverageError, MontageError)
    assert issubclass(UndefinedRatioError, FeatureError)
