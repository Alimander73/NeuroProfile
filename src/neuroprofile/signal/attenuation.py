"""What a band-power figure may not claim, measured at both of its band's edges.

Story `#120` of `PRD-003`, requirements `RF-3`, `RF-4` and `RF-5`, criteria `CA-1` and `CA-2`. The
module is small on purpose: it does one lookup, refuses two things, and is **the only place in this
package that reads `MEASURED_RESPONSE`**.

## Why a lookup and not an expression

`Q-014` closed on 2026-12-22 with option **D** over option **C** for one reason: C's caveat is prose
beside a table and depends on somebody remembering to write it, and **D's travels with the figure**.
This is where it travels, and the figure it carries is a **measurement**.

Computing it instead would be the cheaper code and the wrong number, and the repository can price
that mistake because it has made it twice. `Q-013` recorded that 1.5 % of the power survives at 1 Hz
and 20.8 % at 50 Hz; both are the analytic response of a lone third-order stage,
`1/(1+(50/40)**6) = 0.2078`, and the filter MNE builds for two edges at once has steeper
skirts. Under the **zero-phase** application `RF-7` actually applies, the measurement is
**0.02 %** and **2.03 %**.
So `FilterParameters.amplitude_at_edge` and `power_at_edge` - which are derived, say so, and are
right about what they are about - are **not read here**, and `tests/test_attenuation.py` asserts
over this source that they are not (`CA-2`).

## Both edges, and a zero written as a zero

`RF-3` asks for the attenuation **at both edges of the band**, because one figure hides which end is
missing: `delta` is 0.02 % surviving at 1 Hz and 98.79 % at 4 Hz, and a band reported as
*attenuated* without saying where tells a reader nothing they can act on. So a
`BandAttenuation` holds two `EdgeAttenuation`s and has no single summary figure to mistake for the
pair.

**A clean band carries its figures too.** `alpha` is `1.0000` at 8 Hz and at 13 Hz, and it still
reports 0.00 % at both, because an absent caveat and a caveat of zero are indistinguishable to a
reader - the same rule `validation-protocol.md` writes for rejection proportions. There is no
`None`, no omission and no empty string anywhere in this module's output.

## Not an argument any caller passes

`RF-5`. The parameters come from the samples: `filtering.filter_samples` is the only thing that
builds a `FilteredSamples`, `epoch_recording` reads the parameters off the signal it is handed, and
story `#120` carried them through `Spectrum` so that `bands.band_powers` has them without asking.
A caller supplies no frequency, no filter and no figure, and therefore cannot supply a flattering
one.

Two things are refused with their reason rather than guessed:

- **A frequency `MEASURED_RESPONSE` does not hold.** Interpolating between two measured points is
  exactly the failure `RF-4` names, so 7 Hz is refused and not averaged out of 4 and 10 Hz.
- **A filter the table was not measured on.** The ten figures belong to one filter - IIR Butterworth
  order 3, 2-40 Hz - in either phase, because both columns were measured. Another order or another
  pair of edges has a different response and nobody has measured it, so a figure for it does not
  exist and is not invented.

## Where this stops

**At the measurement.** It says how much power survived at a frequency; it says nothing about what a
result means. `RF-13`'s sentences - *no result on `delta` or `highbeta` is evidence about the brain
on this signal* - are story `#122`'s caveat table and are not written here, and the list of things
`RF-12` refuses more widely is that story's too. The dependency runs one way: `bands.py` carries
what this module returns, and this module imports nothing from `bands.py`.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from neuroprofile.signal.filters import (
    DS003_FILTER,
    MEASURED_RESPONSE,
    FilterParameters,
    Phase,
)

__all__ = [
    "MEASURED_FOR",
    "AttenuationError",
    "Band",
    "BandAttenuation",
    "Edge",
    "EdgeAttenuation",
    "attenuation_of",
    "attenuations_for",
    "measured_at",
]


class AttenuationError(ValueError):
    """No measured figure exists for what was asked, and one is not computed instead.

    Carries `.problems`, like `SpectrumError`, `RejectionError` and `MontageError`, so that every
    reason is given at once rather than one per attempt.
    """

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source}:\n{listing}")


class Edge(StrEnum):
    """Which end of the band a figure is for, carried in the figure and not inferred from order."""

    LOWER = "lower"
    UPPER = "upper"


class Band(Protocol):
    """What this module needs of a frequency band, and nothing more.

    A structural type rather than an import, so that the dependency runs one way: `bands.py` holds
    `RF-2`'s five bands and their edges - the one place the interval is written - and calls into
    here, while nothing here knows that module exists. `FrequencyBand` satisfies this as it stands.
    """

    @property
    def name(self) -> str: ...

    @property
    def edges_hz(self) -> tuple[float, float]: ...


MEASURED_FOR: Mapping[str, str] = {
    "method": DS003_FILTER.method,
    "order": str(DS003_FILTER.order),
    "high_pass_hz": f"{DS003_FILTER.high_pass_hz:g}",
    "low_pass_hz": f"{DS003_FILTER.low_pass_hz:g}",
    "phases": ", ".join(str(phase) for phase in Phase),
    "frequencies_hz": ", ".join(f"{frequency:g}" for frequency in sorted(MEASURED_RESPONSE)),
    "method_of_measurement": (
        "a 120 s sinusoid at 250 Hz, RMS over the middle 80 s so that no edge of the recording is "
        "in the window, measured 2026-12-13 by story #61 and extended at 8, 13 and 30 Hz on "
        "2026-12-27 by story #120; never computed from the nominal parameters, because that "
        "arithmetic was wrong twice"
    ),
}
"""Which filter the ten figures belong to, so a refusal can say what it was measured on instead."""

_COLUMN: Mapping[Phase, int] = {Phase.ZERO_PHASE: 0, Phase.SINGLE_PASS: 1}
"""`MEASURED_RESPONSE` holds `(zero-phase, single pass)`, and this is that order written down."""


@dataclass(frozen=True, slots=True)
class EdgeAttenuation:
    """How much power survived at one edge of one band, measured under one phase.

    `power_surviving` is the fraction of the input power that came through - the table's own
    quantity, so that nothing is converted on the way in. Everything else here is derived from it
    and says so.
    """

    edge: Edge
    frequency_hz: float
    power_surviving: float
    phase: Phase

    @property
    def power_attenuated(self) -> float:
        """What the filter took, which is the figure `RF-3` calls the attenuation."""
        return 1.0 - self.power_surviving

    @property
    def decibels(self) -> float:
        """The same figure in dB, which is the unit the -6 dB edge of `highbeta` is named in."""
        if self.power_surviving <= 0.0:  # pragma: no cover - no measured figure is zero
            return -math.inf
        return 10.0 * math.log10(self.power_surviving)

    @property
    def is_clean(self) -> bool:
        """No loss **at the table's four decimal places**, which is not the same as none at all."""
        return self.power_attenuated <= 0.0

    def stated(self) -> str:
        """One edge in words, with the zero written out when there is one."""
        return (
            f"{self.power_attenuated:.2%} attenuated at {self.frequency_hz:g} Hz "
            f"({self.power_surviving:.2%} of the power surviving, {self.decibels:.2f} dB, "
            f"measured under {self.phase})"
        )

    def declared(self) -> Mapping[str, str]:
        """The figure as text, for a report that has to say where it came from."""
        return {
            "edge": str(self.edge),
            "frequency_hz": f"{self.frequency_hz:g}",
            "power_surviving": f"{self.power_surviving:.4f}",
            "power_attenuated": f"{self.power_attenuated:.4f}",
            "decibels": f"{self.decibels:.2f}",
            "phase": str(self.phase),
            "measured": "yes, never computed from the nominal parameters",
        }

    def __str__(self) -> str:
        return self.stated()


@dataclass(frozen=True, slots=True)
class BandAttenuation:
    """`RF-3`'s caveat for one band: both edges, measured, and no single figure to mistake for it.

    There is deliberately **no** `attenuation` field summarising the two. A band reported as
    *attenuated* with one number hides which end of it is missing, and `delta` - 0.02 % surviving at
    1 Hz and 98.79 % at 4 Hz - is the case that makes the difference obvious.
    """

    band: str
    lower: EdgeAttenuation
    upper: EdgeAttenuation
    parameters: FilterParameters
    source: str

    @property
    def edges(self) -> tuple[EdgeAttenuation, EdgeAttenuation]:
        return (self.lower, self.upper)

    @property
    def is_clean(self) -> bool:
        """Both edges clean. A clean band still carries its figures; this only names the case."""
        return self.lower.is_clean and self.upper.is_clean

    @property
    def worst(self) -> EdgeAttenuation:
        """The edge that lost more, for a report that has one line and two edges to fit in it."""
        return max(self.edges, key=lambda edge: edge.power_attenuated)

    def declared(self) -> Mapping[str, str]:
        """Both edges, always, in a shape `#122` can inherit rather than spell a second way."""
        return {
            "band": self.band,
            "attenuation_lower_edge": self.lower.stated(),
            "attenuation_upper_edge": self.upper.stated(),
            "attenuation_measured_under": str(self.parameters),
            "attenuation_source": self.source,
        }

    def __str__(self) -> str:
        return (
            f"{self.band}: {self.lower.power_attenuated:.2%} attenuated at "
            f"{self.lower.frequency_hz:g} Hz and {self.upper.power_attenuated:.2%} at "
            f"{self.upper.frequency_hz:g} Hz"
        )


def measured_at(frequency_hz: float, parameters: FilterParameters, source: str) -> float:
    """The measured power that survives at one frequency, or a refusal naming what is missing.

    `RF-4`: the table is read and never interpolated. A frequency it does not hold has no figure,
    and the only way to get one is to measure it with story `#61`'s command and add it there.
    """
    _measurable(parameters, source)
    figures = MEASURED_RESPONSE.get(frequency_hz)
    if figures is None:
        raise AttenuationError(
            source,
            (
                f"MEASURED_RESPONSE holds no measurement at {frequency_hz:g} Hz, and RF-4 forbids "
                "reading a figure off the curve between two measured points or off the analytic "
                f"response: it holds {MEASURED_FOR['frequencies_hz']} Hz. The way to a figure here "
                "is story #61's own measurement - a 120 s sinusoid at 250 Hz, RMS over the middle "
                "80 s - added to that table in the change that first needs it, which is what "
                "story #120 did for 8, 13 and 30 Hz",
            ),
        )
    return figures[_COLUMN[parameters.phase]]


def attenuation_of(band: Band, parameters: FilterParameters, source: str) -> BandAttenuation:
    """`RF-3`'s pair for one band under one filter: both edges, measured, neither optional."""
    low_hz, high_hz = band.edges_hz
    return BandAttenuation(
        band=band.name,
        lower=EdgeAttenuation(
            edge=Edge.LOWER,
            frequency_hz=low_hz,
            power_surviving=measured_at(low_hz, parameters, source),
            phase=parameters.phase,
        ),
        upper=EdgeAttenuation(
            edge=Edge.UPPER,
            frequency_hz=high_hz,
            power_surviving=measured_at(high_hz, parameters, source),
            phase=parameters.phase,
        ),
        parameters=parameters,
        source=(
            "RF-3, from Q-014 closed by the owner 2026-12-22 with option D: every band-power "
            "figure carries the measured attenuation of its own band at both of its edges, read "
            "from MEASURED_RESPONSE in signal/filters.py and never computed from the nominal "
            f"parameters. {MEASURED_FOR['method_of_measurement']}"
        ),
    )


def attenuations_for(
    bands: Sequence[Band], parameters: FilterParameters | None, source: str
) -> Mapping[str, BandAttenuation]:
    """Every band's pair at once, from the filter the samples carry - or the refusal when there is
    no such filter.

    `RF-5` in one function: the caller passes the bands it is about to integrate and the parameters
    that travelled with its samples, and gets back one `BandAttenuation` per band or nothing at all.
    There is no path that returns figures for some bands and not others, because a table missing one
    caveat is the thing `Q-014`'s option D was chosen over option C to prevent.
    """
    if parameters is None:
        raise AttenuationError(
            source,
            (
                "these samples declare no filter, so there is no measured response to carry and "
                "RF-3's caveat cannot be stated. None means unfiltered and not unknown "
                "(windows.Provenance), and an unfiltered signal has no measurement in "
                "MEASURED_RESPONSE: assuming that everything survives would be a figure computed "
                "rather than measured, which is what RF-3 exists to prevent. A feature is computed "
                "from samples that went through filtering.filter_samples, which is the only thing "
                "that builds a FilteredSamples and the reason declared cannot drift from applied "
                "(RF-7)",
            ),
        )
    return {band.name: attenuation_of(band, parameters, source) for band in bands}


def _measurable(parameters: FilterParameters, source: str) -> None:
    """`RF-5`'s other half: a filter the table was not measured on gets no figure from it.

    The ten frequencies were measured on one filter in two phases. Another order or another pair of
    edges is a different response, and reading this table for it would be the same error as reading
    the analytic curve - a plausible number with nothing behind it.
    """
    wanted = (
        DS003_FILTER.method,
        DS003_FILTER.order,
        DS003_FILTER.high_pass_hz,
        DS003_FILTER.low_pass_hz,
    )
    given = (
        parameters.method,
        parameters.order,
        parameters.high_pass_hz,
        parameters.low_pass_hz,
    )
    if given != wanted:
        raise AttenuationError(
            source,
            (
                f"MEASURED_RESPONSE was measured on {DS003_FILTER}, and these samples declare "
                f"{parameters}. Both phases are measured and either is readable, but another "
                "order or another pair of edges is a different response that nobody has "
                "measured, so no figure for it exists here. RF-5 asks that a feature from samples "
                "filtered another way carry that filter's measured response or be refused, and "
                "this is the refusal",
            ),
        )
