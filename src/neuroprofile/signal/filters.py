"""What a filter **is**, declared apart from applying one.

Story `#61` of `PRD-002`, requirement `RF-7`. This module holds the declaration - the parameters,
the phase, and what they imply - and `filtering.py` holds the single call that applies it. The
split is deliberate: `windows.py` has to carry a filter's identity in every epoch's provenance, and
it must do that **without importing MNE**. `ADR-0006` names two call sites and this is not one of
them; nothing here touches MNE, scipy or an array.

## Four values do not identify a filter

`Q-013` decided method, order and the two edges on 2026-12-11. `ADR-0006` added, on 2026-12-13,
what the referent's `stage2_preprocess.py` does with them: MNE's `method="iir"` is **zero-phase**,
forward and backward, which **squares the magnitude response**. The same four values applied once or
twice are two different filters, and only one of them is the referent's.

So the phase is part of the declaration, and `effective_order` is what the cascade comes to.
Measured on synthetic sinusoids in steady state on 2026-12-13 (the command is in the logbook entry
for story `#61`), at the 40 Hz edge: **one pass leaves 50.00 % of power and two leave 25.00 %**.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum

from neuroprofile.data.brainvision import Samples

__all__ = [
    "DS003_FILTER",
    "MEASURED_RESPONSE",
    "PASSES",
    "FilteredSamples",
    "FilterParameters",
    "Phase",
]


class Phase(StrEnum):
    """How the filter is run over the signal, which changes what it does."""

    ZERO_PHASE = "zero-phase"
    SINGLE_PASS = "single pass"


PASSES: Mapping[Phase, int] = {Phase.ZERO_PHASE: 2, Phase.SINGLE_PASS: 1}
"""How many times the signal goes through. Zero-phase is forward and then backward."""


@dataclass(frozen=True, slots=True)
class FilterParameters:
    """`RF-7`'s declared parameters, and the phase without which they name no filter."""

    method: str
    order: int
    high_pass_hz: float
    low_pass_hz: float
    phase: Phase
    channel_type: str
    source: str

    @property
    def passes(self) -> int:
        return PASSES[self.phase]

    @property
    def effective_order(self) -> int:
        """What the cascade comes to: an order-3 filter run twice is a 6-pole response."""
        return self.order * self.passes

    @property
    def amplitude_at_edge(self) -> float:
        """The amplitude ratio at either edge, derived and not measured.

        A Butterworth filter is by definition at `1/sqrt(2)` of amplitude - half the power - at its
        cutoff, whatever its order. Run `n` times, that becomes `(1/sqrt(2))**n`. So the phase alone
        decides whether the edge keeps 50 % of the power or 25 %.
        """
        return float((1.0 / math.sqrt(2.0)) ** self.passes)

    @property
    def power_at_edge(self) -> float:
        return float(self.amplitude_at_edge**2)

    def declared(self) -> Mapping[str, str]:
        """The parameters as text, for a report that has to say what was applied."""
        return {
            "method": self.method,
            "order": str(self.order),
            "high_pass_hz": f"{self.high_pass_hz:g}",
            "low_pass_hz": f"{self.low_pass_hz:g}",
            "phase": str(self.phase),
            "passes": str(self.passes),
            "effective_order": str(self.effective_order),
            "channel_type": self.channel_type,
        }

    def __str__(self) -> str:
        return (
            f"{self.method} order {self.order}, "
            f"{self.high_pass_hz:g}-{self.low_pass_hz:g} Hz, {self.phase} "
            f"({self.passes} pass{'es' if self.passes > 1 else ''}, "
            f"effective order {self.effective_order}), on {self.channel_type} channels"
        )


DS003_FILTER = FilterParameters(
    method="IIR Butterworth",
    order=3,
    high_pass_hz=2.0,
    low_pass_hz=40.0,
    phase=Phase.ZERO_PHASE,
    channel_type="EEG",
    source=(
        "Q-013, closed by the owner 2026-12-11: the referent's published values, adopted for "
        "comparability with the only C-1 figure this project has to beat. The phase is ADR-0006's, "
        "from stage2_preprocess.py read 2026-12-13: MNE's method='iir' is zero-phase. The channel "
        "type is the owner's decision of 2026-12-13, option A: DS-003 declares 19 EEG channels and "
        "five that are not EEG (D1 ECG, D2-D5 MISC), and a band-pass over a constant rail returns "
        "a number that means nothing. These are not defaults and do not change without reopening "
        "Q-013"
    ),
)
"""The filter of the first pipeline. Not a default: a decision, with the decision's name on it."""

MEASURED_RESPONSE: Mapping[float, tuple[float, float]] = {
    1.0: (0.0002, 0.0125),
    2.0: (0.2500, 0.5000),
    4.0: (0.9879, 0.9939),
    8.0: (1.0000, 1.0000),
    10.0: (1.0000, 1.0000),
    13.0: (1.0000, 1.0000),
    20.0: (0.9933, 0.9967),
    30.0: (0.8172, 0.9040),
    40.0: (0.2500, 0.5000),
    50.0: (0.0203, 0.1425),
}
"""Power that survives at each frequency: `(zero-phase, single pass)`, as a fraction of the input.

Measured 2026-12-13 on this filter, not computed from a formula: a 120 s sinusoid at 250 Hz, RMS
over the middle 80 s so that no edge is in the window, `mne.filter.filter_data` with
`iir_params={"order": 3, "ftype": "butter", "output": "sos"}` and `phase` of `"zero"` and
`"forward"`. The command is quoted in full in the logbook entry for story `#61`.

**Every figure is rounded to four decimal places**, which is the table's own precision and is why
a `1.0000` means *no loss at four decimal places* rather than *nothing at all*.
`tests/test_filtering.py` asserts each key against a fresh measurement to `abs=0.002`, so the
rounding is inside the assertion and not beside it.

*Extended 2026-12-27 by story `#120`, requirement `RF-4`, by measurement and not by interpolation.*
**8, 13 and 30 Hz** were the three frequencies this table did not hold, and they are six of the ten
band edges `RF-3` asks about: `theta` needs 8, `alpha` 8 and 13, `beta` 13 and 30, `highbeta` 30.
They were measured with the method above, through `tests/test_filtering.py`'s own `filtered_at`, and
the command and its output are in the logbook entry for that story. The ten frequencies now cover
every edge of `RF-2`'s five bands, so **no figure has to be read off the curve between two measured
points** - which is the failure `RF-3` exists to prevent.

**One of the three is not what the three clean bands were taken to be.** `theta`'s 8 Hz and
`alpha`'s 8 and 13 Hz come back at `1.0000`, as expected. **30 Hz does not: 81.72 % survives
zero-phase**, so `beta`'s upper edge loses 18.28 % of the power and `highbeta`'s lower edge is
already inside the rolloff. What that obliges a table to say is not decided here - this module
measures and `attenuation.py` carries the measurement.

**These replace two figures `Q-013` recorded.** `Q-013` said 50 Hz mains survives at 20.8 % and 1 Hz
at 1.5 % on a single pass, which is the analytic response of a lone third-order stage -
`1/(1+(50/40)**6) = 0.2078`. The filter MNE builds for two edges at once has steeper skirts, so the
real attenuation is **greater**: 14.25 % at 50 Hz and 1.25 % at 1 Hz, and 2.03 % and 0.02 %
zero-phase. The decision is untouched; the consequences recorded under it were a stage's, not this
filter's.
"""


@dataclass(frozen=True, slots=True)
class FilteredSamples:
    """Samples that have been filtered, carrying **which** filter did it.

    `RF-7` asks that the parameters travel with the output, and this is how declared cannot drift
    from applied: the only thing that builds one of these is `filtering.filter_samples`, and
    `epoch_recording` reads the parameters off the signal it is given rather than from an argument a
    caller could forget. *Parameters that travel but do not match are worse than none.*

    `samples` holds only the channels the filter was declared for, so it is narrower than what was
    read; `not_filtered` says which rows were left behind and what the dataset calls them.
    """

    samples: Samples
    parameters: FilterParameters
    not_filtered: tuple[tuple[str, str], ...]

    @property
    def n_channels(self) -> int:
        return self.samples.n_channels

    @property
    def n_samples(self) -> int:
        return self.samples.n_samples

    def __str__(self) -> str:
        left = ", ".join(f"{name} ({kind})" for name, kind in self.not_filtered) or "nothing"
        return f"{self.samples} filtered: {self.parameters}; not filtered: {left}"
