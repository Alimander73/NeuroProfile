"""What a per-participant transform may be fitted on, and the refusal of what it may not.

Story `#63` of `PRD-002`, criterion `CA-5`, and the last of epic `#57`. Nothing here computes a
feature or fits anything: this module decides **what a fit is allowed to see**, which is a different
question and the one two documents say they are owed an assertion for.

## The rule, and who decided it

`Q-012` closed on 2026-12-11 choosing the protocol's own 60 s fixation as the footing for a
per-participant transform, and **deferred** - did not reject - a z-score over the participant's own
labelled trials. [`validation-protocol.md`](../../../docs/science/validation-protocol.md) carries
the rule under claim `C-1`:

> A per-participant transform may be fitted on a held-out participant's own data only when the
> segment it is fitted on **carries no condition**. If that segment contains labelled trials, the
> transform has seen the fold's class distribution, and it is forbidden until this protocol says
> otherwise with its own rule.

Both documents then say, in writing, that nothing asserts it. The protocol's own words: *"This rule
is prose and nothing asserts it."* This module and `validation.normalisation_violations` are the two
halves that stop that being true.

## What this is not

**It is not a cage.** Anybody can reach into `Epochs.epochs`, concatenate the arrays and fit
whatever they like; `numpy` does not take instructions from this file. What is enforced here is
narrower and worth stating exactly: the **named** path to a footing yields the admissible one,
asking it for the inadmissible one is refused **with its reason**, and a test fails if either stops
being true. The protocol's defence is the declaration and the assertion, not a sandbox, and claiming
more than that would be the kind of overclaim this repository exists to refuse.

## Why the refusal speaks instead of being a type error

Making the alternative unrepresentable is this layer's habit - `Reference` has no `band` field, and
is not meant to have one. But a `TypeError` says nothing about **why**, and whoever meets this in
six months needs to read that the option is *deferred by `Q-012`*, not forbidden by taste. So the
refusal names the question, the protocol and what would make it admissible.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from neuroprofile.signal.windows import (
    DroppedSamples,
    Epoch,
    Epochs,
    Provenance,
    Reference,
    SampleSpan,
    Truncation,
)
from neuroprofile.validation import Normalisation

__all__ = [
    "ADMISSIBLE_MARKER",
    "Footing",
    "NormalisationError",
    "footing_of",
]

ADMISSIBLE_MARKER = "started_tutorial_artihmetic"
"""The one marker a footing may come from, misspelled as `DS-003` misspells it (`Q-011`)."""


class NormalisationError(AssertionError):
    """A transform was about to be fitted on something that carries a condition.

    An `AssertionError`, like `validation.LeakageError` and for the same reason: this is not a
    recoverable condition that a caller should catch and route around. It is a result that must not
    be reported.
    """

    def __init__(self, problems: Sequence[str]) -> None:
        self.problems = tuple(problems)
        super().__init__("; ".join(problems))


@dataclass(frozen=True, slots=True)
class Footing:
    """The segment a per-participant transform may be fitted on, and its provenance.

    There is no `band`, no `label` and no `condition` field here either, and the only constructor
    that matters is `footing_of`. What reaches a feature extractor is this object, so what a
    transform can be fitted on is a segment that carries no condition - which is `Q-012`'s primary
    option and, until the protocol writes a rule, the only one.
    """

    participant: str
    marker: str
    span: SampleSpan
    data: NDArray[np.float64]
    channel_names: tuple[str, ...]
    channel_units: tuple[str, ...]
    provenance: Provenance
    dropped: DroppedSamples
    truncation: Truncation | None = None

    @property
    def n_channels(self) -> int:
        return int(self.data.shape[0])

    @property
    def n_samples(self) -> int:
        return int(self.data.shape[1])

    @property
    def carries_a_condition(self) -> bool:
        """Always false, and it is a property rather than a comment so that it can be asserted."""
        return False

    def as_declared(self) -> Normalisation:
        """This footing as the protocol's own checker reads it.

        The two halves meet here on purpose. `validation.normalisation_violations` judges a
        declaration and never sees an array; this builds the declaration and never judges. A test
        crosses them, so a mistake would have to be made identically in both to pass - the same
        arrangement `violations` and the splitters have had since `PRD-001`.
        """
        return Normalisation(marker=self.marker, labelled_trials=0, per_participant=True)

    def declared(self) -> dict[str, str]:
        """What was fitted on, in words, for a report that has to state its own footing."""
        return {
            "participant": self.participant,
            "marker": self.marker,
            "window": str(self.span),
            "samples": str(self.n_samples),
            "channels": str(self.n_channels),
            "dropped_samples": str(self.dropped.samples),
            "carries_a_condition": "no",
            "authority": "Q-012 (2026-12-11), validation-protocol.md claim C-1",
        }

    def __str__(self) -> str:
        return (
            f"footing for {self.participant} from {self.marker!r}, "
            f"{self.n_channels} x {self.n_samples} samples, {self.dropped}"
        )


def _what_it_is(source: object) -> str:
    """Name what was handed over, in the caller's terms rather than Python's."""
    if isinstance(source, Epochs):
        return f"an Epochs carrying {len(source.epochs)} labelled trial(s)"
    if isinstance(source, Epoch):
        return f"a labelled trial (trial {source.trial}, band {source.band!r})"
    if isinstance(source, Sequence) and source and all(isinstance(x, Epoch) for x in source):
        trials = [x.trial for x in source if isinstance(x, Epoch)]
        more = "..." if len(trials) > 4 else ""
        return f"{len(trials)} labelled trial(s), trials {trials[:4]}{more}"
    return f"a {type(source).__name__}"


def footing_of(source: Any) -> Footing:
    """The footing a per-participant transform may be fitted on - or a refusal naming why not.

    Hand it an `Epochs` **reference** and it returns the footing. Hand it labelled trials, in any
    shape, and it refuses: that is `Q-012`'s deferred option, and the refusal says so rather than
    leaving somebody to guess.

    `Epochs` itself is refused on purpose, even though it *contains* the reference. Taking the
    reference silently out of a container full of labelled trials is how the convenient path becomes
    the inadmissible one; the caller says `footing_of(epochs.reference)` and means it.
    """
    if isinstance(source, Reference):
        return _footing(source)
    raise NormalisationError(
        [
            f"a per-participant transform may not be fitted on {_what_it_is(source)}",
            "validation-protocol.md, claim C-1: a per-participant transform may be fitted on a "
            "held-out participant's own data only when the segment carries no condition. Labelled "
            "trials carry one, so the transform would have seen the fold's class distribution",
            "Q-012 (2026-12-11) deferred that option rather than rejecting it: it becomes "
            "admissible when validation-protocol.md carries a rule of its own for it, not before",
            f"the admissible footing is the reference window from {ADMISSIBLE_MARKER!r}: "
            "pass epochs.reference",
        ]
    )


def _footing(reference: Reference) -> Footing:
    problems: list[str] = []
    if reference.marker != ADMISSIBLE_MARKER:
        problems.append(
            f"the reference window comes from {reference.marker!r} and not from "
            f"{ADMISSIBLE_MARKER!r}. Q-011 fixed the baseline as the 60 s after that marker, and "
            "Q-012 chose it because no trial, band or label is inside it - a window from anywhere "
            "else has not been shown to carry no condition. The referent's own window, "
            "[first started_arithmetic - 60 s, that onset), reaches 40.25-58.28 s into the "
            "tutorial block in 18 of 18 participants, which is why it is named and refused"
        )
    if reference.n_samples == 0:
        problems.append("the reference window is empty, so a transform fitted on it is not a fit")
    if problems:
        raise NormalisationError(problems)
    return Footing(
        participant=reference.provenance.participant,
        marker=reference.marker,
        span=reference.span,
        data=reference.data,
        channel_names=reference.provenance.channel_names,
        channel_units=reference.provenance.channel_units,
        provenance=reference.provenance,
        dropped=reference.dropped,
        truncation=reference.truncation,
    )
