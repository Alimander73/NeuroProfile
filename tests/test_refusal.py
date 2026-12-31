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

import inspect
import textwrap

import numpy as np
import pytest

from neuroprofile.data.brainvision import SamplesError
from neuroprofile.data.dataset import DatasetError
from neuroprofile.data.events import EventsError
from neuroprofile.domain.reporting import reported_tables
from neuroprofile.refusal import InvariantError, RefusalError
from neuroprofile.signal import bands
from neuroprofile.signal.attenuation import AttenuationError
from neuroprofile.signal.bands import (
    REGIONS,
    BandError,
    MontageCoverageError,
    MontageError,
    band_powers,
)
from neuroprofile.signal.features import FeatureError, UndefinedRatioError, _comparable
from neuroprofile.signal.filtering import FilterDeclarationError, FilterError
from neuroprofile.signal.filters import DS003_FILTER
from neuroprofile.signal.normalisation import Footing, _footing
from neuroprofile.signal.provenance import ProvenanceError
from neuroprofile.signal.rejection import RejectionError
from neuroprofile.signal.spectra import WELCH, Spectrum, SpectrumError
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

UNDECIDED: tuple[type[Exception], ...] = (FeatureError,)
"""What `#182` still leaves neither base, after the owner split the two families on 2026-12-31.

**`MontageError` left this list** with option C: its two raise sites — a sixth region, a channel the
spectrum does not hold — are unreachable *by the shape of the accessors themselves*, so they became
`InvariantError` at the site. The class stays a plain `ValueError` with **no raise site at all**,
because reparenting it would have made `MontageCoverageError` both a refusal and an invariant.

**`FeatureError` stays**, and the reason is the distinction the owner decided on: its sites are
unreachable because **something else checks first** — `_comparable`, `_footing`, a literal, a branch
one layer up — and a check can be deleted by somebody who does not know it is load-bearing. The
guards are pinned by name below; until a site is unreachable by its own shape rather than by a
guard, *undecided* keeps meaning *unchanged*.
"""


GUARDED: tuple[tuple[str, object, str], ...] = (
    (
        "features.py - a footing that failed RF-14 reaching footing_powers_of",
        reported_tables,
        "screened.footing.failed",
    ),
    (
        "features.py - the marker half of the declaration the checker judges",
        _footing,
        "reference.marker != ADMISSIBLE_MARKER",
    ),
    (
        "features.py - the labelled-trials half of that declaration",
        Footing.as_declared,
        "labelled_trials=0",
    ),
    (
        "features.py - two sides carrying two montages",
        _comparable,
        "channel_names != footing.spectrum.channel_names",
    ),
)
"""Each `FeatureError` site, and the guard elsewhere that is the only reason it cannot be reached.

Decided by the owner on 2026-12-31 (`#182`, option C). Every guard here is already tested on its own
- the montage at `test_features.py`, the marker at `test_normalisation.py`, the declaration at
`test_features.py` - and **the link was what was missing**: nothing recorded that those guards are
what keeps a `FeatureError` site unreachable, so deleting one would turn a traceback into a wrong
number with no test naming it.

Read structurally, the way `#117` read `WELCH` and `#188` read `reported_tables`, because the
property is about a function's text and not about a value it returns.
"""


@pytest.mark.parametrize("site,guarded_by,needle", GUARDED, ids=lambda item: str(item)[:40])
def test_a_feature_error_site_is_pinned_to_the_guard_that_makes_it_unreachable(
    site: str, guarded_by: object, needle: str
) -> None:
    """Delete the guard and this names the site that becomes reachable, instead of nothing."""
    source = textwrap.dedent(inspect.getsource(guarded_by))  # type: ignore[arg-type]
    assert needle in source, (
        f"{needle!r} is gone from {getattr(guarded_by, '__qualname__', guarded_by)}, so {site} is "
        f"reachable again - and #182 left FeatureError neither base on the strength of that guard "
        f"(option C, 2026-12-31)"
    )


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


# --- #182, option C: the montage accessors are invariants ---------------------------------------


def test_a_region_that_does_not_exist_is_an_invariant_and_not_a_refusal() -> None:
    """`REGIONS` is `ROI_CHANNELS` verbatim and frozen by `RF-16`, so a sixth region is not a file.

    Nothing in `src/` hands `region()` a name from anywhere but `BandPowers.of_region`, and
    `domain/` and `cli.py` call neither accessor. A name that is not one of the five can only be
    this code asking for something it has no business asking for.
    """
    with pytest.raises(InvariantError) as raised:
        REGIONS.region("occipital-ish")
    assert "occipital-ish" in str(raised.value)
    assert not isinstance(raised.value, RefusalError)


def test_a_channel_the_spectrum_does_not_hold_is_an_invariant_and_not_a_refusal() -> None:
    """The names these accessors are handed come from the spectrum's **own coverage**.

    The one case that looked like a recording's doing - the epoch's channel looked up in the
    footing's powers - is refused by `_comparable` before the lookup, which `GUARDED` pins.
    """
    # Every channel `REGIONS` names, read off the map rather than listed again here: a second copy
    # of the montage in a test about classification is a second thing to keep in step.
    covered = tuple(sorted({channel for region in REGIONS.regions for channel in region.channels}))
    powers = band_powers(
        Spectrum(
            frequencies_hz=np.asarray([0.0, 5.0, 50.0], dtype=np.float64),
            density=np.asarray([[1.0, 2.0, 1.0] for _ in covered], dtype=np.float64),
            channel_names=covered,
            sampling_frequency_hz=250.0,
            n_samples=1_500,
            nperseg=500,
            noverlap=250,
            nfft=500,
            n_segments=5,
            parameters=WELCH,
            filter_parameters=DS003_FILTER,
            source="a spectrum built by hand, for #182's second accessor",
        )
    )
    with pytest.raises(InvariantError) as raised:
        powers.of_channel("Oz", "alpha")
    assert "Oz" in str(raised.value)
    assert not isinstance(raised.value, RefusalError)


def test_montage_error_has_no_raise_site_left() -> None:
    """The class stays as `MontageCoverageError`'s base and raises nothing itself.

    Reparenting it was the obvious reading of option C and would have made the coverage refusal both
    *this input cannot be processed* and *this code contradicts itself*, in the one class whose job
    is telling those apart. So the two **sites** changed and the class did not, and this asserts the
    class is now only a base - a `raise MontageError` creeping back would be a site nobody decided.
    """
    source = inspect.getsource(bands)
    assert "raise MontageError(" not in source, (
        "bands.py raises MontageError again, and #182 decided on 2026-12-31 that its sites are "
        "invariants; a new site is a classification taken by whoever edited last"
    )
