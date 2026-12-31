"""The feature: `log10(power / footing)`, against the participant's own rest and nothing else.

Story `#121` of `PRD-003`, requirements `RF-17`, `RF-9` and `RF-10`, criteria `CA-14` and `CA-6`.
**The first number in this repository that anybody may call a feature** - every figure before it is
absolute, and an absolute band power says nothing about load relative to the individual's own
capacity, which is what `Q-002` chose the construct to be.

## The operator, and who decided it

`Q-012` closed on 2026-12-11 deciding **what** the footing is - the protocol's own 60 s fixation,
`[onset(started_tutorial_artihmetic), +60 s)` - and left **what is done with it** open. `PRD-003`
§8 C is where that half closed, on 2026-12-24, with the owner's option **C3**:

> `log10(power / footing)`, for the same band and the same channel or region.

Zero when the epoch matches its own rest, symmetric around it, and **ten times the figure is the
same number in dB**, which is a unit a table may use as long as it says which one it is using
(`CA-14`'s fourth failure, and the reason `Stated` carries its unit rather than a caller remembering
it).

## Why a logarithm of a ratio and not the referent's subtraction

Three reasons, in the order `RF-17` weighs them, and none of them this module's to revisit.

1. **The construct's.** A difference of absolute powers keeps the individual's scale inside the
   number - twice the amplitude, twice the difference - which is the part claim `C-1`, an unseen
   participant, has to survive.
2. **The filter's.** The footing passes through the **same filter and the same grid** (`RF-15`), so
   a ratio **cancels the band's attenuation** where a difference is multiplied by it. That is not an
   assumption here: both sides' `BandAttenuation` is compared and a pair that differs is refused, so
   the sentence is a property of the output and not of a reader's goodwill.
3. **The scale's.** Band power is multiplicative; a logarithm is the scale on which doubling and
   halving sit the same distance from rest.

**Stated with its limit, because the loose version over-claims.** The cancellation is exact **only
where the spectral shape within the band matches on both sides**. Where it does not, what survives
is a gain-weighted ratio - far less attenuation-bound than a difference and **not**
attenuation-free. Demonstrated on a six-bin band in
`docs/logbook/2026-12/2026-12-24T2040-prd-003-question-c-answered.md`: with the same shape the ratio
is invariant at 2.5 and the difference **loses 51 %** of its size, 36.0 against 17.63; with a tilted
shape the ratio is **off by 28 %**, 3.19 against 2.5. `RF-3`'s caveat therefore still travels with
every figure, and it does - a feature carries the `BandAttenuation` its two band powers agreed on.

## Nothing is lost, and no third object is emitted

`RF-11`, amended 2026-12-24, carries the footing as **its value in that band**. So the **pair** -
the epoch's band power and the footing's - travels beside every figure and the referent's
`cur - base` is **reconstructible exactly**, as is a plain ratio. Both band powers are required
fields with no default (`CA-14`'s second failure, by construction), and `Reconstruction` is the one
place the subtraction is spoken, naming itself as the referent's operator rebuilt from the pair.
**A result compared with the published 0.269 has to be computed on that reconstruction**, because
0.269 is a group-holdout balanced accuracy obtained from the referent's own feature; this module
makes the comparison possible and says what it would be a comparison of.

## What is refused rather than guessed

- A **failed** footing: `CA-11`'s third failure, *a figure computed against a failed footing at
  all*. `FootingVerdict.for_normalisation()` hands back `None` and this module refuses, naming
  `RF-10`'s floor as where that participant lands - not out of the set, which `Q-017` discarded.
- A footing from **anywhere but the fixation window**, which is `CA-6`'s second half, and a footing
  whose declaration `validation.normalisation_violations` faults, which is its first. The
  declaration is judged **without touching an array**, the same arrangement `#63` built;
  `footing_of` already refuses labelled trials and this module is the first thing to stand in front
  of that refusal.
- A **zero** footing in any band: the ratio is undefined, and `RF-17` asks for a refusal with its
  reason rather than a `0`, an `inf` or an `"n/a"`. On `RF-2`'s five bands over the 0.5 Hz grid no
  band is empty - `delta` holds six bins - so this is a tripwire and not an expected path. It
  refuses the **whole set**, which is `band_powers`' own habit of 120 figures or none: a legitimate
  `alpha` figure emitted beside a `delta` that could not be computed is the quiet output, and the
  quiet output is what every criterion in this PRD exists to prevent.
- A **grid, a montage or an attenuation** that differs between the two sides. The cancellation
  argument is *same filter, same grid*; where that is not true of the arrays in hand, the number
  would still compute and would mean something else.

## The asymmetry this operator inherits and does not fix

Under `RF-15` the epoch averages **5** Welch segments and the 60 s footing **59** - 58 for
`sub-003`'s truncated window - so **the numerator is far the noisier**, and a logarithm of a ratio
of two noisy estimates is **biased, not merely noisy**. The logarithm does not repair it. Neither
does this module: `SegmentAsymmetry` is read off the two spectra, never typed in, and it travels in
every feature and every declaration, which is what `CA-14`'s fifth failure asks and all it asks.

**It is visible in the sixteenth decimal place of a noiseless sinusoid.** On the same tone at the
same amplitude on both sides - the same quantity twice - the figure comes back as `-7.2e-16` and not
as bit-zero, because the epoch's band power is an average of 5 segments and the footing's of 59.
`tests/test_features.py` asserts zero at rest with a tolerance and says why, rather than hiding the
caveat behind an `== 0.0` that would have passed.

And `Q-012`'s own boundary is untouched: a result under this normalisation is still a result about
**nominal item difficulty**, never about the construct. That is `Q-008`'s subject and waits for a
dataset this project does not have. `RF-13`'s caveat **table** is story `#122`'s; what is carried
here is the operator's own limit, which is a different sentence.
"""

from __future__ import annotations

import enum
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np

from neuroprofile.refusal import InvariantError, RefusalError
from neuroprofile.signal.attenuation import BandAttenuation
from neuroprofile.signal.bands import BandPower, BandPowers, FrequencyBand, Scope, band_powers
from neuroprofile.signal.normalisation import ADMISSIBLE_MARKER, Footing
from neuroprofile.signal.rejection import FootingVerdict
from neuroprofile.signal.spectra import Spectrum, estimate_spectrum
from neuroprofile.validation import normalisation_violations

__all__ = [
    "CLAIM",
    "OPERATOR",
    "Feature",
    "FeatureError",
    "Features",
    "FloorFigure",
    "FloorFigures",
    "FootingPowers",
    "LogRatioOperator",
    "Reconstruction",
    "SegmentAsymmetry",
    "Stated",
    "UndefinedRatioError",
    "Unit",
    "features_of",
    "floor_figures_of",
    "footing_powers_of",
]


CLAIM = "unseen-participant"
"""`validation-protocol.md`'s claim `C-1`, under the key `validation.CLAIMS` holds it by.

`C-1` is the protocol's label and `"unseen-participant"` is the checker's; they are the same claim
and the gap between the two spellings is `validation.py`'s own, not this module's. It is named here
rather than passed in because `RF-9`'s rule is written under `C-1` and `Q-016` - whether it reaches
`C-2` and `C-3` - is **open**: a caller choosing the claim would be answering that question in an
argument.
"""


class FeatureError(ValueError):
    """A feature that would have been a number meaning something other than what it says.

    **Deliberately neither base** (`#182`, option C, 2026-12-30). Three sites still raise it and
    none of the three was clear enough to decide in passing: a footing that failed `RF-14`, which
    is a fact about the recording *and* about a caller that asked anyway; a declaration the
    normalisation checker rejects, which is `#63`'s half and not a file's doing; and two sides
    filtered differently, which is either a dataset with two rates or a pairing mistake. Until
    `#182` decides them this class behaves exactly as it did: nothing catches it, and it ends in a
    traceback.

    `.problems` like `SpectrumError`, `RejectionError`, `MontageError` and `AttenuationError`, and
    for the same reason: every reason at once, so that a caller fixing one does not discover the
    next on the following run.
    """

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems = tuple(problems)
        super().__init__(f"{source}: " + "; ".join(problems))


class UndefinedRatioError(FeatureError, RefusalError):
    """A band power of zero on either side, so `log10(power / footing)` is not a number.

    A **refusal** since `#182`: a flat band is a property of the recording, and `RF-17` asks in so
    many words for a refusal with its reason rather than a `0`, an `inf` or an `"n/a"`. It inherits
    `FeatureError` as well, so every caller and test that names the family still catches it.
    """


class Unit(enum.StrEnum):
    """The two units `RF-17` allows, both of them named wherever a figure is spoken.

    They are the **same figure**: ten times a `log10` ratio is that ratio in dB, because band power
    is a power and the decibel of a power ratio carries a factor of ten. `CA-14`'s fourth failure is
    a table in either unit that does not say which, so there is no path out of this module that
    yields a number without one.
    """

    LOG10_RATIO = "log10(power / footing)"
    DECIBELS = "dB"


@dataclass(frozen=True, slots=True)
class Stated:
    """One figure and the unit it is in, in one object, because `CA-14` fails the figure alone."""

    value: float
    unit: Unit

    def stated(self) -> str:
        return f"{self.value:+.6g} {self.unit}"

    def __str__(self) -> str:
        return self.stated()


@dataclass(frozen=True, slots=True)
class LogRatioOperator:
    """`RF-17`'s operator, declared apart from being applied - `WELCH`'s and `REJECTION`'s shape.

    A constant and not an argument, for the reason the other three are: the operator has a closure's
    name on it (§8 C, option C3, 2026-12-24) and a caller choosing a difference or a z-score instead
    is reopening that question rather than passing a parameter. `CA-14`'s first failure is exactly
    that substitution, and there is no keyword here for it to arrive through.
    """

    name: str
    base: float
    decibel_factor: float
    unit: Unit
    source: str

    def applied_to(self, power_v2: float, footing_v2: float) -> float:
        """The operator itself, in the one line where it could be written as something else.

        No guard here: a zero or negative footing is refused **before** this is reached, with its
        reason, which is what `RF-17` asks instead of an `inf` arriving from `math.log10(x / 0)`.
        """
        return math.log10(power_v2 / footing_v2) / math.log10(self.base)

    def in_decibels(self, figure: float) -> float:
        """Ten times the figure. The factor is a field so that a test asserts it is ten."""
        return self.decibel_factor * figure

    def declared(self) -> Mapping[str, str]:
        """The operator in words, for a report that has to say what produced its numbers."""
        return {
            "operator": self.name,
            "expression": "log10(power / footing), same band, same channel or region",
            "base": f"{self.base:g}",
            "unit": str(self.unit),
            "decibels": (
                f"{self.decibel_factor:g} x this figure is the same figure in "
                f"{Unit.DECIBELS}, and a table using it says so"
            ),
            "zero_means": "the epoch matches this participant's own rest in this band",
            "symmetry": "doubling and halving sit the same distance from zero",
            "cancellation": (
                "a ratio cancels the band's attenuation exactly where the spectral shape within "
                "the band matches on both sides, and is a gain-weighted ratio otherwise - far less "
                "attenuation-bound than a difference and not attenuation-free (RF-17). Measured on "
                "a six-bin band in docs/logbook/2026-12/"
                "2026-12-24T2040-prd-003-question-c-answered.md: same shape, the ratio is "
                "invariant at 2.5 and the difference loses 51% of its size, 36.0 against 17.63; "
                "tilted shape, the ratio is off by 28%, 3.19 against 2.5"
            ),
            "label": (
                "a result under this normalisation is a result about nominal item difficulty "
                "(difficulty_range) and never about the construct, which is Q-008's subject and "
                "waits for a dataset carrying a label of that kind (Q-012's own boundary)"
            ),
            "source": self.source,
        }

    def __str__(self) -> str:
        return (
            f"{self.name}: log10(power / footing) per band and per channel or region, zero at "
            f"rest, {self.decibel_factor:g}x the figure in {Unit.DECIBELS}"
        )


OPERATOR = LogRatioOperator(
    name="base-10 logarithmic ratio against the participant's own fixation window",
    base=10.0,
    decibel_factor=10.0,
    unit=Unit.LOG10_RATIO,
    source=(
        "RF-17, the owner's answer to PRD-003 section 8 C on 2026-12-24 with option C3, which is "
        "Q-012's unfinished half: that closure (2026-12-11) decided the footing and left the "
        "operator open. Three reasons in RF-17's own order - the construct's, since Q-002 chose "
        "load relative to the individual's own capacity and a difference of absolute powers keeps "
        "the individual's scale inside the number; the filter's, since both sides pass through the "
        "same filter and grid so a ratio cancels the band's attenuation where a difference is "
        "multiplied by it; and the scale's, since band power is multiplicative. Discarded with "
        "their reasons: the referent's own cur - base (reasons one and two), a plain ratio (2 and "
        "0.5 are not the same distance from 1) and a z-score over the footing's own 59 Welch "
        "segments (folds estimator variance into physiological variability and has no referent "
        "behind it). Recorded in "
        "docs/logbook/2026-12/2026-12-24T2040-prd-003-question-c-answered.md. It does not change "
        "without reopening section 8 C"
    ),
)
"""`RF-17`'s operator, in one place. Not a default: a decision, with the decision's name on it."""


@dataclass(frozen=True, slots=True)
class SegmentAsymmetry:
    """How many Welch segments each side of the ratio averaged, read off the two spectra.

    **Never typed in.** `RF-15`'s `nperseg` binds on the short segment, so at 250 Hz the
    1,500-sample epoch averages 5 and the 15,000-sample footing 59 - 58 for `sub-003`'s truncated
    14,999 - and those figures are properties of the arrays in hand rather than of this file. A
    number this module wrote down would be a number that stops being true on another montage, which
    is the kind of figure `CLAUDE.md` calls invented.
    """

    epoch_segments: int
    footing_segments: int

    @property
    def is_asymmetric(self) -> bool:
        return self.epoch_segments != self.footing_segments

    @property
    def noisier_side(self) -> str:
        """Which side of the ratio is the worse estimated, named rather than left to arithmetic."""
        if self.epoch_segments < self.footing_segments:
            return "the numerator (the epoch)"
        if self.footing_segments < self.epoch_segments:
            return "the denominator (the footing)"
        return "neither; the two averaged the same number of segments"

    def stated(self) -> str:
        """`CA-14`'s fifth failure is a reported figure without this sentence."""
        return (
            f"the two sides are not equally well estimated: the epoch averages "
            f"{self.epoch_segments} Welch segment(s) and the footing "
            f"{self.footing_segments}, so {self.noisier_side} is the noisier, and a logarithm of a "
            f"ratio of two noisy estimates is biased and not merely noisy. RF-17 names this and "
            f"does not fix it; the figure carries it where it is reported"
        )

    def declared(self) -> Mapping[str, str]:
        return {
            "epoch_segments": str(self.epoch_segments),
            "footing_segments": str(self.footing_segments),
            "segment_asymmetry": self.stated(),
        }

    def __str__(self) -> str:
        return f"{self.epoch_segments} segment(s) against {self.footing_segments}"


@dataclass(frozen=True, slots=True)
class Reconstruction:
    """The referent's own operators, rebuilt from the pair, each saying that it is a rebuild.

    This is `RF-17`'s *nothing is lost* made into an object instead of a promise. The subtraction is
    not the feature and is not emitted as one - it is derived here, on request, from the two band
    powers the feature already carries, so there is no third figure anybody can report by accident.
    """

    difference_v2: float
    ratio: float
    epoch_power_v2: float
    footing_power_v2: float

    def stated(self) -> str:
        return (
            f"the referent's cur - base is {self.difference_v2:.9g} V**2, reconstructed exactly "
            f"from the pair ({self.epoch_power_v2:.9g} - {self.footing_power_v2:.9g}) and not a "
            f"feature of this pipeline; the plain ratio is {self.ratio:.9g}. A result compared "
            f"with the published 0.269 - a group-holdout balanced accuracy obtained from the "
            f"referent's own feature - has to be computed on this reconstruction, and a table "
            f"making that comparison says so"
        )

    def declared(self) -> Mapping[str, str]:
        return {
            "reconstructed_difference_v2": f"{self.difference_v2:.9g}",
            "reconstructed_ratio": f"{self.ratio:.9g}",
            "reconstruction": self.stated(),
        }

    def __str__(self) -> str:
        return self.stated()


@dataclass(frozen=True, slots=True)
class Feature:
    """One feature: the figure, **both** band powers, the footing it is over and what it may not
    claim.

    `epoch_power` and `footing_power` have **no defaults** - `CA-14`'s second failure is a figure
    whose provenance carries one of the two, and a field with a default would put that failure back
    in one line. The same trick as `BandPower.attenuation` in `#120` and for the same reason: the
    caveat travels with the feature instead of depending on somebody writing it down.

    There is deliberately **no** `decibels` field and no method returning a bare decibel number.
    `in_unit` hands back a `Stated`, which carries its unit; `log10_ratio` is a bare float and says
    its own unit in its name. That is `CA-14`'s fourth failure made hard to reach rather than
    forbidden in prose.
    """

    epoch_power: BandPower
    footing_power: BandPower
    log10_ratio: float
    segments: SegmentAsymmetry
    basis: str
    operator: LogRatioOperator
    source: str

    @property
    def band(self) -> FrequencyBand:
        return self.epoch_power.band

    @property
    def scope(self) -> Scope:
        return self.epoch_power.scope

    @property
    def where(self) -> str:
        return self.epoch_power.where

    @property
    def attenuation(self) -> BandAttenuation:
        """`RF-3`'s pair, which both sides agreed on - `features_of` refuses a pair that differs."""
        return self.epoch_power.attenuation

    def in_unit(self, unit: Unit) -> Stated:
        """The figure in either of `RF-17`'s two units, carrying the unit it is in."""
        if unit is Unit.DECIBELS:
            return Stated(value=self.operator.in_decibels(self.log10_ratio), unit=unit)
        return Stated(value=self.log10_ratio, unit=unit)

    def reconstruction(self) -> Reconstruction:
        """The referent's `cur - base` and the plain ratio, from the pair this feature carries."""
        return Reconstruction(
            difference_v2=self.epoch_power.power_v2 - self.footing_power.power_v2,
            ratio=self.epoch_power.power_v2 / self.footing_power.power_v2,
            epoch_power_v2=self.epoch_power.power_v2,
            footing_power_v2=self.footing_power.power_v2,
        )

    def declared(self) -> Mapping[str, str]:
        """What this feature is, in words, for `#122`'s provenance to inherit rather than invent.

        The epoch's own `BandPower.declared()` is merged whole, so the band, its edges, its bin
        count, its attenuation at both edges and the estimator arrive in `#120`'s and `#119`'s own
        spelling. What is added here is the operator, the **pair**, the footing this figure is over
        and the asymmetry the operator does not fix.
        """
        stated = dict(self.epoch_power.declared())
        stated.update(self.operator.declared())
        stated.update(self.segments.declared())
        stated.update(
            {
                # CA-14's second failure: both band powers, always, and named as the pair they are.
                "epoch_power_v2": f"{self.epoch_power.power_v2:.9g}",
                "footing_power_v2": f"{self.footing_power.power_v2:.9g}",
                "pair_unit": "V**2",
                "feature": f"{self.log10_ratio:+.9g}",
                "feature_unit": str(self.operator.unit),
                "feature_in_decibels": self.in_unit(Unit.DECIBELS).stated(),
                "normalisation_basis": self.basis,
                "source": self.source,
            }
        )
        stated.update(self.reconstruction().declared())
        return stated

    def __str__(self) -> str:
        return (
            f"{self.band.name} of {self.scope} {self.where}: "
            f"{self.in_unit(Unit.LOG10_RATIO)} ({self.in_unit(Unit.DECIBELS)}), "
            f"{self.epoch_power.power_v2:.6g} V**2 over a footing of "
            f"{self.footing_power.power_v2:.6g} V**2, {self.segments}"
        )


@dataclass(frozen=True, slots=True)
class FootingPowers:
    """The divisor: one participant's rest, as band power, with the verdict that admitted it.

    The only constructor that matters is `footing_powers_of`, which is where every refusal of
    `RF-9`, `CA-6` and `CA-11` lives. `features_of` takes one of these and therefore cannot be
    handed a divisor from anywhere else - the same arrangement `normalisation.footing_of` has, and
    for the same reason: what is defended is the **named** path, not an array nobody can reach.
    """

    verdict: FootingVerdict
    powers: BandPowers

    @property
    def footing(self) -> Footing:
        return self.verdict.footing

    @property
    def participant(self) -> str:
        return self.verdict.participant

    @property
    def spectrum(self) -> Spectrum:
        return self.powers.spectrum

    @property
    def basis(self) -> str:
        """`RF-10`'s requirement, per participant: which of `Q-012`'s two footings this is over."""
        return self.verdict.named()

    def declared(self) -> Mapping[str, str]:
        stated = dict(self.footing.declared())
        stated.update(
            {
                "normalisation_basis": self.basis,
                "footing_segments": str(self.spectrum.n_segments),
                "footing_figures": str(self.powers.n_figures),
            }
        )
        return stated

    def __str__(self) -> str:
        return (
            f"footing of {self.participant}: {self.powers.n_figures} band-power figures from "
            f"{self.spectrum.n_segments} averaged segment(s), {self.basis}"
        )


def footing_powers_of(verdict: FootingVerdict) -> FootingPowers:
    """One participant's rest as band power - or a refusal naming which rule stopped it.

    Hand it the `FootingVerdict` that `rejection.screen` returned and it estimates the footing's
    spectrum and integrates its bands **itself**: no caller passes a divisor, exactly as no caller
    passes `WELCH`'s parameters, a band edge or an attenuation. That is what makes `features_of`'s
    *same filter, same grid* argument a property of the code rather than of a convention.

    Three refusals, each one a criterion's own:

    - **`CA-11`**, a figure computed against a **failed** footing at all. The verdict hands back
      `None` and this is where that `None` becomes a refusal naming `RF-10`'s floor.
    - **`CA-6`'s second half**, a footing from anywhere but the fixation window. `footing_of`
      already refuses to build one, so this is the second lock on the same door - a `Footing`
      constructed by hand does not get past it.
    - **`CA-6`'s first half**, judged by `validation.normalisation_violations` on the footing's own
      declaration, which never touches an array. That is `#63`'s two halves meeting again: the
      footing builds the declaration and the checker judges it, and a mistake would have to be made
      identically in both.
    """
    source = f"the footing of {verdict.participant}"
    footing = verdict.for_normalisation()
    if footing is None:
        raise FeatureError(
            source,
            [
                f"this participant's reference window fails RF-14, so there is no divisor: "
                f"{verdict.judgement.reasons()[0] if verdict.judgement.reasons() else 'failed'}",
                "CA-11's third failure is a figure computed against a failed footing at all, so "
                "nothing is computed here",
                f"where it lands instead is RF-10's floor, named per participant: "
                f"{verdict.named()}",
                "the participant is not excluded - Q-017 discarded exclusion (option C) on "
                "2026-12-23 for Q-007's own stated reason",
            ],
        )

    problems: list[str] = []
    if footing.marker != ADMISSIBLE_MARKER:
        problems.append(
            f"the footing comes from {footing.marker!r} and not from {ADMISSIBLE_MARKER!r}, so a "
            f"feature divided by it would be normalised against something other than the fixation "
            f"window. RF-9 allows that window and nothing else (Q-012, 2026-12-11), and CA-6 asks "
            f"that anything else fail a test"
        )
    if footing.carries_a_condition:  # pragma: no cover - the field is a constant false
        problems.append(
            "the footing carries a condition, so a transform fitted on it has seen the fold's "
            "class distribution (validation-protocol.md, claim C-1)"
        )
    # The declaration half, judged without an array: #63's own arrangement, and CA-6's first half.
    problems.extend(normalisation_violations(footing.as_declared(), claim=CLAIM))
    if problems:
        raise FeatureError(source, problems)

    return FootingPowers(verdict=verdict, powers=band_powers(estimate_spectrum(footing)))


@dataclass(frozen=True, slots=True)
class Features:
    """One epoch's 120 features, the two sides they came from, and the footing they are over."""

    per_channel: tuple[Feature, ...]
    per_region: tuple[Feature, ...]
    powers: BandPowers
    footing: FootingPowers
    segments: SegmentAsymmetry
    operator: LogRatioOperator
    source: str

    @property
    def n_features(self) -> int:
        return len(self.per_channel) + len(self.per_region)

    @property
    def basis(self) -> str:
        """`RF-10`'s per-participant sentence, which a table naming no footing is missing."""
        return self.footing.basis

    def of_channel(self, channel: str, band: str) -> Feature:
        """One channel's feature in one band. The band is checked by `BANDS`, so `CA-3` holds."""
        wanted = self.powers.of_channel(channel, band)
        for feature in self.per_channel:
            if feature.epoch_power is wanted:
                return feature
        raise InvariantError(  # pragma: no cover - unreachable while every figure yields a feature
            f"{self.source}: a band power exists for which no feature was built"
        )

    def of_region(self, region: str, band: str) -> Feature:
        """One region's feature in one band, over the same region of the same participant's rest."""
        wanted = self.powers.of_region(region, band)
        for feature in self.per_region:
            if feature.epoch_power is wanted:
                return feature
        raise InvariantError(  # pragma: no cover - unreachable while every figure yields a feature
            f"{self.source}: a band power exists for which no feature was built"
        )

    def declared(self) -> Mapping[str, str]:
        """What produced these features, for a report that has to state more than a number."""
        stated = dict(self.powers.declared())
        stated.update(self.operator.declared())
        stated.update(self.segments.declared())
        stated.update(
            {
                "per_channel_features": str(len(self.per_channel)),
                "per_region_features": str(len(self.per_region)),
                "normalisation_basis": self.basis,
                "footing": str(self.footing),
                "pair": (
                    "every feature carries both band powers in V**2, so the referent's cur - base "
                    "is reconstructible exactly (RF-11, amended 2026-12-24 with RF-17)"
                ),
                "source": self.source,
            }
        )
        return stated

    def __str__(self) -> str:
        return (
            f"{self.n_features} features of {self.source}: {len(self.per_channel)} per channel and "
            f"{len(self.per_region)} per region, {self.segments}, over {self.basis}"
        )


def features_of(powers: BandPowers, footing: FootingPowers) -> Features:
    """`RF-17`'s operator over one epoch's 120 band-power figures, against one participant's rest.

    A caller passes no operator, no base, no unit and no divisor it chose: the epoch's figures
    come from `band_powers` and the footing's from `footing_powers_of`, built from the verdict.
    What this function does is the division, the logarithm, and the refusals that stop a number
    meaning something other than what it says.
    """
    source = f"{powers.source} over {footing.participant}'s own rest"
    _comparable(powers, footing, source)

    segments = SegmentAsymmetry(
        epoch_segments=powers.spectrum.n_segments,
        footing_segments=footing.spectrum.n_segments,
    )
    per_channel = tuple(
        _feature(
            figure,
            footing.powers.of_channel(figure.where, figure.band.name),
            footing,
            segments,
            source,
        )
        for figure in powers.per_channel
    )
    per_region = tuple(
        _feature(
            figure,
            footing.powers.of_region(figure.where, figure.band.name),
            footing,
            segments,
            source,
        )
        for figure in powers.per_region
    )
    return Features(
        per_channel=per_channel,
        per_region=per_region,
        powers=powers,
        footing=footing,
        segments=segments,
        operator=OPERATOR,
        source=source,
    )


@dataclass(frozen=True, slots=True)
class FloorFigure:
    """One band power on `RF-10`'s floor: the epoch's own figure, with **no** ratio over it.

    Not a `Feature` and deliberately not convertible into one. `RF-17`'s operator is a ratio and
    the floor has no divisor, so there is nothing here to divide: a type that could carry a
    `log10_ratio` of `0.0` on the floor is exactly the type that would let a reader average it
    beside a real one. The absence is in the type, which is what makes it hard to lose.

    What it does carry is `RF-11`'s whole list less the one field that needs a footing, and
    `basis` - the sentence `Footing.basis` writes about why there is no divisor. Decided by the
    owner on 2026-12-31, closing `#185`, option C.
    """

    epoch_power: BandPower
    basis: str
    source: str

    @property
    def band(self) -> FrequencyBand:
        return self.epoch_power.band

    @property
    def scope(self) -> Scope:
        return self.epoch_power.scope

    @property
    def where(self) -> str:
        return self.epoch_power.where

    @property
    def attenuation(self) -> BandAttenuation:
        """`RF-3`'s pair, which the floor does not change: one side is still filtered."""
        return self.epoch_power.attenuation

    def declared(self) -> Mapping[str, str]:
        """The epoch's own declaration, and the sentence that stands where the ratio is not.

        No `feature`, no `feature_unit`, no `feature_in_decibels`, no `footing_power_v2` and no
        reconstruction: `RF-10` as amended 2026-12-31 says those are **absent**, and absent is not
        a `0`, an `inf` or an `"n/a"` string. `normalisation_basis` carries the reason in their
        place, which is the field whose job has always been to say which footing a figure is over.
        """
        stated = dict(self.epoch_power.declared())
        stated.update(
            {
                # The same key and the same spelling a normalised row uses, so a reader comparing
                # two rows is comparing the same field and not two names for one number. `BandPower`
                # spells it `power_v2`; the pair's half keeps the pair's name.
                "epoch_power_v2": f"{self.epoch_power.power_v2:.9g}",
                "pair_unit": "V**2",
                "normalisation_basis": self.basis,
                "source": self.source,
            }
        )
        # `unit` is the unit of **the figure this row reports**, and on the floor there is none, so
        # it goes the way the figure went: absent. Found by `#189` on 2026-12-31, when a mixed file
        # refused because a normalised row states it as `log10(power / footing)` and this one had
        # inherited `BandPower`'s `V**2` - one key, two meanings, which is the collision `#185`'s
        # option B was rejected for. What the band power is in is `pair_unit`, which says so of both
        # halves and is true on either kind of row.
        stated.pop("unit", None)
        return stated

    def __str__(self) -> str:
        return (
            f"{self.epoch_power.power_v2:.6g} V**2 of {self.where} in {self.band.name}, "
            f"no figure: {self.basis}"
        )


@dataclass(frozen=True, slots=True)
class FloorFigures:
    """One epoch's 120 band powers on the floor, and the verdict that put them there."""

    per_channel: tuple[FloorFigure, ...]
    per_region: tuple[FloorFigure, ...]
    powers: BandPowers
    verdict: FootingVerdict
    source: str

    @property
    def n_features(self) -> int:
        return len(self.per_channel) + len(self.per_region)

    @property
    def basis(self) -> str:
        """`RF-10`'s per-participant sentence, which on the floor is the whole of the answer."""
        return self.verdict.named()

    def of_channel(self, channel: str, band: str) -> FloorFigure:
        wanted = self.powers.of_channel(channel, band)
        for figure in self.per_channel:
            if figure.epoch_power is wanted:
                return figure
        raise InvariantError(  # pragma: no cover - unreachable while every power yields a figure
            f"{self.source}: a band power exists for which no floor figure was built"
        )

    def of_region(self, region: str, band: str) -> FloorFigure:
        wanted = self.powers.of_region(region, band)
        for figure in self.per_region:
            if figure.epoch_power is wanted:
                return figure
        raise InvariantError(  # pragma: no cover - unreachable while every power yields a figure
            f"{self.source}: a band power exists for which no floor figure was built"
        )

    def declared(self) -> Mapping[str, str]:
        stated = dict(self.powers.declared())
        stated.update(
            {
                "per_channel_features": str(len(self.per_channel)),
                "per_region_features": str(len(self.per_region)),
                "normalisation_basis": self.basis,
                "footing": (
                    "none: this participant is on RF-10's floor and there is no divisor to carry"
                ),
                "pair": (
                    "one of the two band powers only (epoch_power_v2), so the referent's "
                    "cur - base is NOT reconstructible for these rows - the floor costs the pair "
                    "as well as the ratio (RF-10, amended 2026-12-31 closing #185)"
                ),
                "source": self.source,
            }
        )
        return stated

    def __str__(self) -> str:
        return (
            f"{self.n_features} figures of {self.source} on RF-10's floor: "
            f"{len(self.per_channel)} per channel and {len(self.per_region)} per region, "
            f"no ratio, over {self.basis}"
        )


def floor_figures_of(powers: BandPowers, verdict: FootingVerdict) -> FloorFigures:
    """`RF-10`'s floor over one epoch's 120 band-power figures: every figure, and no ratio.

    The sibling of `features_of`, and the lock on the other door. `footing_powers_of` refuses a
    **failed** verdict, so a figure can never be divided by a footing that fails `RF-14`; this
    refuses a verdict that **passed**, so a participant with a perfectly good footing cannot be
    quietly dropped to the floor by a caller that took the wrong branch. Neither path can be taken
    for the other, which is `CA-11`'s rule read in both directions.
    """
    source = f"{powers.source} on RF-10's floor"
    if not verdict.failed:
        raise FeatureError(
            source,
            [
                f"this participant's reference window passes RF-14, so there is a divisor and "
                f"the floor does not apply: {verdict.named()}",
                "RF-10's floor is where a participant lands when its footing fails, and not a "
                "shape a caller may choose for one whose footing stands (Q-017, 2026-12-23)",
            ],
        )

    basis = verdict.named()
    return FloorFigures(
        per_channel=tuple(
            FloorFigure(epoch_power=figure, basis=basis, source=source)
            for figure in powers.per_channel
        ),
        per_region=tuple(
            FloorFigure(epoch_power=figure, basis=basis, source=source)
            for figure in powers.per_region
        ),
        powers=powers,
        verdict=verdict,
        source=source,
    )


def _feature(
    epoch_power: BandPower,
    footing_power: BandPower,
    footing: FootingPowers,
    segments: SegmentAsymmetry,
    source: str,
) -> Feature:
    """One figure's division, with the refusals that have to happen per figure and not per set."""
    _divisible(epoch_power, footing_power, source)
    return Feature(
        epoch_power=epoch_power,
        footing_power=footing_power,
        log10_ratio=OPERATOR.applied_to(epoch_power.power_v2, footing_power.power_v2),
        segments=segments,
        basis=footing.basis,
        operator=OPERATOR,
        source=source,
    )


def _divisible(epoch_power: BandPower, footing_power: BandPower, source: str) -> None:
    """The zero `RF-17` names, and its mirror on the other side of the ratio.

    **Only what an input can reach is checked here**, which is why this function is short. The
    *same band, same channel or region* in `RF-17`'s sentence is kept by `of_channel` and
    `of_region`, which look the band up through `BANDS` and the electrode up in the footing's own
    montage - and `_comparable` has already refused a montage that is not the epoch's, so a pair
    from two different places is not representable rather than refused. A **negative** band power
    is not representable either: a power is a square and a trapezoidal integral of a non-negative
    density is non-negative. A branch for either would be an assertion no input can fail, which is
    a worse thing than no assertion.

    The two sides' `BandAttenuation` is not compared for the same reason: `attenuations_for`
    derives `RF-3`'s pair from the filter and from nothing else, so `_comparable`'s filter check
    **is** that comparison. The equality is asserted in `tests/test_features.py` over all 120
    features, which is where story `#120` asked it be said out loud.
    """
    problems: list[str] = []
    where = f"{epoch_power.band.name} of {epoch_power.scope} {epoch_power.where}"
    if footing_power.power_v2 == 0.0:
        problems.append(
            f"the footing's band power in {where} is zero, so log10(power / footing) is "
            "undefined and the feature is refused with its reason rather than emitted as a 0, an "
            "inf or an \"n/a\" string (RF-17, CA-14's third failure). On RF-2's five bands over "
            "the 0.5 Hz grid no band is empty - delta holds six bins - so this is a tripwire and "
            "not an expected path, and nothing of this epoch is emitted: 120 features or none"
        )
    if epoch_power.power_v2 == 0.0:
        # RF-17 names the divisor's zero. The numerator's is the same undefined figure on the other
        # side - log10(0) is not a number a table can carry either - and it is refused the same way
        # rather than left to raise a bare domain error. A decision this story took for itself,
        # named in its pull request, and it widens nothing: it adds a refusal where the alternative
        # was a crash with no reason.
        problems.append(
            f"the epoch's band power in {where} is zero, so log10(power / footing) is undefined "
            "on the numerator's side. RF-17 names the footing's zero; this is the same figure and "
            "is refused the same way rather than reported as a -inf"
        )
    if problems:
        raise UndefinedRatioError(source, problems)


def _comparable(powers: BandPowers, footing: FootingPowers, source: str) -> None:
    """The two sides share a participant, a montage and a grid, or nothing is computed.

    The grid is what `RF-15`'s `nperseg` expression guarantees - `min` binds on the short segment,
    so the 1,500-sample epoch and the 15,000-sample footing both land on 500 samples and 0.5 Hz -
    and asserting it here is how *the same grid* stops being a sentence in a requirement.

    **The participant check is on the sentence each spectrum carries**, because `Spectrum` holds a
    `source` and not a `Provenance`. The structural refusal is `rejection.screen`'s, which will not
    screen a recording's epochs against another participant's footing; this catches the case where
    somebody assembled the two sides by hand and is not a second implementation of that rule.
    """
    problems: list[str] = []
    if footing.participant not in powers.spectrum.source:
        problems.append(
            f"the epoch's spectrum says it is {powers.spectrum.source!r} and the footing is "
            f"{footing.participant}'s, so this feature would be an epoch over somebody else's "
            "rest. RF-9 is per participant, and rejection.screen refuses the same mismatch one "
            "layer up"
        )
    if powers.spectrum.channel_names != footing.spectrum.channel_names:
        problems.append(
            "the two sides do not carry the same montage, so a per-channel figure would be "
            "divided by another electrode's rest"
        )
    if not np.array_equal(powers.spectrum.frequencies_hz, footing.spectrum.frequencies_hz):
        problems.append(
            f"the two sides are on different frequency grids - {powers.spectrum.resolution_hz:g} "
            f"Hz over {powers.spectrum.n_bins} bins against "
            f"{footing.spectrum.resolution_hz:g} Hz over {footing.spectrum.n_bins} - and RF-17's "
            "cancellation argument is that the footing passes through the same filter and the "
            "same grid (RF-15). A ratio across two grids is a ratio of two different quantities"
        )
    if powers.spectrum.filter_parameters != footing.spectrum.filter_parameters:
        problems.append(
            f"the two sides declare different filters - "
            f"{powers.spectrum.declared()['filter']} against "
            f"{footing.spectrum.declared()['filter']} - so the band's attenuation does not cancel "
            "and what the ratio means is not what RF-17 says it means. This is also the whole of "
            "the attenuation check: attenuations_for derives RF-3's pair from the filter and from "
            "nothing else, so two sides that agree here carry the same BandAttenuation and two "
            "that do not, do not"
        )
    if problems:
        raise FeatureError(source, problems)
