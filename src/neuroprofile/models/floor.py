"""`RF-1`'s frozen floor feature: one band-power figure, named before any score existed.

`Q-004`'s floor 2 is *a single band-power feature, **named and frozen before any score is read**,
fitted and evaluated under the same `C-1` split as the result it is a floor for.* The binding half
is the ordering, and the reason it binds is that it cannot be checked afterwards: **a floor of 0.18
looks exactly the same whether it was named in advance or picked from four candidates after the
model scored 0.24.**

So the declaration is a **constant and not an argument**. There is deliberately no function here
taking a band, a scope or a channel: `RF-1` part 1 says *not an argument any caller passes*, and a
floor feature that can be passed in is a floor feature that can be chosen at run time, after a
score. `PRD-003`'s `RF-5` and `RF-15` gave the attenuation and the spectrum parameters the same
shape, for the same reason.

**The value was decided on 2027-01-01 by the owner**, answering `PRD-005` §8 `D` with option `D1`,
on the day it was asked and **before any module in this repository could fit a model or had ever
computed a score**. That is the condition `Q-004` attaches to this floor and the only one in this
repository that cannot be satisfied retrospectively.

What this module does **not** do: it computes nothing, fits nothing and reads nothing. It declares,
and it refuses a declaration `Q-014` or `RF-20` would not allow.
"""

from __future__ import annotations

from dataclasses import dataclass

from neuroprofile.refusal import InvariantError
from neuroprofile.signal.bands import BANDS, REGIONS, FrequencyBand, Scope

__all__ = ["FLOOR", "FloorFeature"]

#: Bands `Q-014` permits no claim about, so a floor may not be one of them.
#:
#: `Q-014`'s option D computes all five of the referent's bands and carries each one's **measured**
#: attenuation, and `delta` and `highbeta` are the two whose figures are in part a measurement of
#: the filter: `delta` retains 0.02 % at 1 Hz and `highbeta` ends on a -6 dB edge, 25.00 % at
#: 40 Hz, both measured by story `#61` on 2026-12-27. A floor on either is a figure about the
#: filter offered as a figure about the brain, which is the one thing a floor may not be, since
#: every result in this project is read against it.
BANDS_WITHOUT_A_CLAIM: frozenset[str] = frozenset({"delta", "highbeta"})


@dataclass(frozen=True, slots=True)
class FloorFeature:
    """The one band-power figure floor 2 is computed from, with the decision that named it.

    `scope` is `Scope.CHANNEL` and not a default: `RF-20` put the model's feature set at
    `PRD-003`'s 95 per-channel figures, so a region floor would make the floor and the result
    figures of different kinds over different objects. `source` carries the decision rather than
    the implementer's summary of it, in the shape `BANDS` and `WELCH` already use.
    """

    band: str
    scope: Scope
    site: str
    source: str

    def __post_init__(self) -> None:
        """Refuse a declaration the layers below would not emit, at import and not at first use.

        Each of these is reachable by editing one word of the constant below, which is exactly the
        edit a later reader makes when they want a different floor and have a score in front of
        them. `InvariantError` and not `RefusalError`: no input caused this, a commit did.
        """
        if self.band in BANDS_WITHOUT_A_CLAIM:
            raise InvariantError(
                f"the floor feature is {self.band!r}, which Q-014 permits no claim about: its "
                "figures are in part a measurement of the filter (delta retains 0.02 % at 1 Hz, "
                "highbeta ends on a -6 dB edge at 25.00 %, measured 2026-12-27). A floor on "
                "either is a figure about the filter read as a figure about the brain, and every "
                "result in this project is read against the floor."
            )
        if self.band not in BANDS.names:
            raise InvariantError(
                f"the floor feature is {self.band!r}, which is not one of RF-2's five frequency "
                f"bands ({', '.join(BANDS.names)}). The floor has to be one of the figures "
                "PRD-003 already emits: a new band here is a second extraction path."
            )
        if self.scope is not Scope.CHANNEL:
            raise InvariantError(
                f"the floor feature's scope is {self.scope!r}. RF-20 put the model's feature set "
                "at PRD-003's 95 per-channel figures, so a region floor would make the floor and "
                "the result figures of different kinds over different objects."
            )
        if self.site not in _CHANNELS:
            raise InvariantError(
                f"the floor feature's channel is {self.site!r}, which REGIONS does not cover. The "
                "floor has to be one of the 95 per-channel figures PRD-003 emits; the channels it "
                f"covers are {', '.join(sorted(_CHANNELS))}."
            )

    @property
    def frequency_band(self) -> FrequencyBand:
        """The band's own edges, resolved against `BANDS` rather than restated here."""
        return BANDS.band(self.band)

    def declared(self) -> dict[str, str]:
        """The floor as text, for the row `RF-12` writes and the file `RF-7` carries."""
        return {
            "floor_feature_band": self.band,
            "floor_feature_scope": str(self.scope),
            "floor_feature_site": self.site,
            "floor_feature_band_edges": (
                f"[{self.frequency_band.low_hz:g}, {self.frequency_band.high_hz:g}) Hz"
            ),
            "floor_feature_source": self.source,
        }

    def __str__(self) -> str:
        return f"{self.band} at {self.site} ({self.scope})"


#: Every channel `REGIONS` covers, which is the set the 95 per-channel figures are emitted over.
_CHANNELS: frozenset[str] = frozenset(
    channel for region in REGIONS.regions for channel in region.channels
)

#: `RF-1`'s floor feature, frozen. **Not an argument any caller passes.**
FLOOR = FloorFeature(
    band="theta",
    scope=Scope.CHANNEL,
    site="Fz",
    source=(
        "RF-1 of PRD-005, from §8 D answered by the owner on 2027-01-01 with option D1: theta at "
        "Fz, as PRD-003's RF-17 log10(power / footing) against that participant's own 60 s "
        "fixation window. One of the 95 per-channel figures PRD-003's RF-16 already emits, so no "
        "extraction path is added. Answered on the day it was asked, before any model module "
        "existed and before anything in this repository had computed a score - the condition "
        "Q-004 attaches to floor 2. Two alternatives were live and are recorded in PRD-005 §8 D: "
        "alpha at Pz, the only band measured clean at both edges, and theta over the frontal "
        "region, the object the referent actually publishes. D1 was taken because the referent "
        "named Fz theta by name before any score of ours existed, so the choice is inherited from "
        "outside rather than made blind here; alpha at Pz lost because nothing outside this "
        "repository points at it, and the frontal region lost because it averages Fz with Fp1 and "
        "Fp2, the two channels a blink reaches first, which PRD-002 §3 leaves unrepaired."
    ),
)
