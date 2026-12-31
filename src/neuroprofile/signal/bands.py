"""The band power: `RF-2`'s five bands, per channel, with the five regions derived by a mean.

Story `#119` of `PRD-003`, requirements `RF-2`, `RF-16` and `RF-1`, criteria `CA-3`, `CA-13` and the
two clauses of `CA-12` that story `#117` could not reach. **The first quantity in this repository
that anybody would call a feature's raw material** - a `Spectrum` in, 95 absolute figures and the
25 that summarise them out.

## Five bands and no others, in one constant

`RF-2`, from `Q-014`'s option D: the bands are the referent's and are named as the referent names
them - `delta` 1-4, `theta` 4-8, `alpha` 8-13, `beta` 13-30, `highbeta` 30-40 Hz, its `BANDS_HZ` at
lines 19-23 of the file read first-hand on 2026-12-23. They live in `BANDS` for the reason `WELCH`,
`DS003_FILTER` and `REJECTION` are constants and not arguments: a band is a decision with a
closure's name on it, and **a band this list does not contain is not computable by this path**.
`BANDS.band("gamma")` is refused with its reason rather than integrated, because computing a band
the referent does not define is a new question and not this one biting harder (`CA-3`).

## `[fmin, fmax)`, trapezoidal, and a zero that is not a `nan`

The integral is the referent's `_band_power`, lines 314-323, whose mask is
`(freqs >= fmin) & (freqs < fmax)` - **half open at the top**. On the 0.5 Hz grid `WELCH` fixes,
the difference is a whole bin at every band's upper edge and the two neighbours would share it: a
closed interval counts 8.0 Hz in `theta` and in `alpha` both. `CA-12` asks that a closed interval
fail a test and `tests/test_bands.py` is where it does.

An interval with no bin yields **zero and not `nan`** (the referent's line 317), which is worth a
test rather than a shrug: a band with no bin becomes a legitimate-looking `0.0`. Two properties of
the trapezoidal rule are named here so that no reader has to rediscover them - a **single** bin also
integrates to zero, since a trapezoid needs two abscissae, and on `RF-2`'s five bands over this grid
neither case arises: the narrowest band, `delta`, holds six bins. The `np.trapz` fallback the
referent carries for NumPy < 2.0 has no counterpart here; `pyproject.toml` declares `numpy>=2.1`.

**`numpy` integrates and `scipy` does not appear.** `SCIPY_ALLOWED` in
`tests/test_layer_boundaries.py` names `spectra.py` alone, a second import of `scipy` is a new
decision under `RF-18`, and `np.trapezoid` needs none of it.

## Per channel, and the region as the mean of powers

`RF-16`, the owner's answer to `PRD-003` §8 B, option B3. The primary object is **per channel** - 19
channels x 5 bands = **95 figures** - and the five regions are **derived from those figures** by a
mean, **25 more**. The derivation is exact rather than approximate, which is the whole reason the
option was cheap: the referent estimates its PSD per channel (line 370) and averages into a region
with `np.nanmean` (line 386), so a region figure derived here **is** its figure. One object and its
summary, never two measurements that can disagree.

**A region is the mean of powers, never the power of a mean.** The channels' samples are not
averaged and then transformed - each channel's spectrum is estimated under `WELCH` and the region
averages the **band powers**. Averaging samples first is a different quantity, and it is the one a
reader would assume had not been taken, which is why `CA-13` asks for the samples-averaged-first
variant to fail **by name**.

`REGIONS` is `ROI_CHANNELS` verbatim, lines 28-35, read through the referent's own alias table
`_normalize_ch_name`, lines 262-276: `T3->T7`, `T4->T8`, `T5->P7`, `T6->P8`. Against `DS-003`'s 19
channels that is 19 of 19 assigned, none left over and none missing - verified on 2026-12-24 with
the command in `docs/logbook/2026-12/2026-12-24T2030-prd-003-question-b-answered.md` and asserted
here over `DS-003`'s own channel list. **A montage the map does not cover completely is refused**
(`CA-13`'s second failure): the map was written for this montage, and a dataset it was not written
for passing through it in silence is the defect that criterion exists to prevent.

## Every figure carries its band's measured attenuation

*Added 2026-12-27 by story `#120`, requirement `RF-3`, which moved a boundary story `#119` drew and
says so.* A `BandPower` has an `attenuation` field with **no default**, so a figure without its
band's caveat cannot be constructed at all - `CA-1` by construction rather than by discipline, which
is the shape `RF-7`'s *declared equals applied* and `#63`'s refusal both took.

**The caveat is not computed here and the table is not read here either.** `attenuation.py` is the
only module that reads `MEASURED_RESPONSE`, this one calls `attenuations_for` once per spectrum, and
the dependency runs one way - which is why `tests/test_bands.py`'s scope assertion that
`MEASURED_RESPONSE` does not appear in this source **still holds and was not deleted**. What that
assertion now means is narrower than when `#119` wrote it: the attenuation is carried here and read
elsewhere.

The filter comes from `spectrum.filter_parameters`, which `estimate_spectrum` reads off the samples'
own provenance (`RF-5`), so **no caller passes an attenuation, a frequency or a filter**. A spectrum
whose samples declare no filter, or a filter `MEASURED_RESPONSE` was not measured on, is **refused
with its reason** instead of being given a figure nobody measured. That refusal is `RF-5`'s own and
not `RF-12`'s wider list, which is still story `#122`'s.

## Where this stops

**At the absolute figure with its caveat.** No footing is applied and nothing is normalised
(`RF-17`, story `#121`), no provenance list and no caveat table is built (`RF-11` and `RF-13`,
story `#122`),
and no epoch is judged - `REJECTION` is story `#118`'s and this module neither reads a threshold nor
writes one. The **relative** features and the three ratios the
referent also emits are out of scope by §2, and the two per-channel features it singles out by name
- the F4-F3 alpha asymmetry and Fz theta - become derivable from the 95 figures below without a
special case, which is not the same as being adopted. **Neither is adopted.**
"""

from __future__ import annotations

import enum
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from neuroprofile.refusal import InvariantError, RefusalError
from neuroprofile.signal.attenuation import BandAttenuation, attenuations_for
from neuroprofile.signal.spectra import Spectrum

__all__ = [
    "BANDS",
    "REGIONS",
    "BandError",
    "BandPower",
    "BandPowers",
    "BandSet",
    "Coverage",
    "FrequencyBand",
    "MontageCoverageError",
    "MontageError",
    "Region",
    "RegionMap",
    "Scope",
    "band_powers",
]


class BandError(ValueError):
    """A frequency band outside `RF-2`'s five, refused with the reason rather than integrated."""


class MontageError(ValueError):
    """`MontageCoverageError`'s base, and **nothing raises it** (`#182`, option C, 2026-12-31).

    It had two sites - `region()` and `of_channel()` refusing a name this object does not hold - and
    the owner decided on 2026-12-31 that both are **invariants**: measured, nothing outside this
    module hands either accessor a name, `domain/` and `cli.py` call neither, and the one case that
    looked like a recording's doing is refused by `features._comparable` first. They raise
    `InvariantError` at the site now.

    **The class was not reparented, and that was not an oversight.** `MontageCoverageError` inherits
    this one so that no `except MontageError` written before 2026-12-30 changed behaviour (`#183`).
    `InvariantError` is an `AssertionError` and `RefusalError` is a `ValueError`, so making this an
    invariant would have made the coverage refusal **both** *this input cannot be processed* and
    *this code contradicts itself* - in the one class whose job is telling those apart. So the sites
    moved and the class stayed, as the name every older caller still catches.
    """

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source}:\n{listing}")


class MontageCoverageError(MontageError, RefusalError):
    """A montage `REGIONS` does not cover, refused with every channel that makes it so.

    A **refusal** since `#182`: `ROI_CHANNELS` is frozen by `RF-16` and the montage is the
    recording's, so what fails is the recording against a constant of ours — the same reading that
    made the filter's Nyquist check a refusal while its three declaration checks are not. It
    inherits `MontageError` as well, so every caller and test that names the family still catches
    it and nothing about the older name changed.
    """


class Scope(enum.StrEnum):
    """What a figure is a figure *of*, carried in the figure and not inferred from a name.

    `CA-13`'s fourth failure is a per-channel figure emitted without its channel or a region figure
    without its region, so the two are different scopes of one object rather than two tuples a
    caller has to keep apart.
    """

    CHANNEL = "channel"
    REGION = "region"


@dataclass(frozen=True, slots=True)
class FrequencyBand:
    """One of `RF-2`'s five, with the half-open mask that is the only way it is ever applied."""

    name: str
    low_hz: float
    high_hz: float

    @property
    def edges_hz(self) -> tuple[float, float]:
        """Both edges, because `RF-3`'s attenuation is stated at both and `#120` will need them."""
        return (self.low_hz, self.high_hz)

    def mask(self, frequencies_hz: NDArray[np.float64]) -> NDArray[np.bool_]:
        """`(freqs >= fmin) & (freqs < fmax)`, the referent's line 315 and nothing else.

        **Half open at the top on purpose.** The bin at `fmax` belongs to the next band, and a
        closed interval would put 8.0 Hz in `theta` and in `alpha` at once - a whole bin of the ten
        `alpha` has, double-counted, with nothing in the output to show for it.
        """
        return np.asarray(
            (frequencies_hz >= self.low_hz) & (frequencies_hz < self.high_hz), dtype=np.bool_
        )

    def bins_in(self, frequencies_hz: NDArray[np.float64]) -> int:
        """How many bins of this grid fall in the band - a property of the grid, not of the band."""
        return int(np.count_nonzero(self.mask(frequencies_hz)))

    def __str__(self) -> str:
        return f"{self.name} {self.low_hz:g}-{self.high_hz:g} Hz"


@dataclass(frozen=True, slots=True)
class BandSet:
    """`RF-2`'s five bands in one place, in `WELCH`'s and `REJECTION`'s shape."""

    bands: tuple[FrequencyBand, ...]
    source: str

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(band.name for band in self.bands)

    def __len__(self) -> int:
        return len(self.bands)

    def band(self, name: str) -> FrequencyBand:
        """One band by name, or `CA-3`'s refusal with the five that do exist named in it."""
        for band in self.bands:
            if band.name == name:
                return band
        raise BandError(
            f"{name!r} is not one of RF-2's five frequency bands "
            f"({', '.join(self.names)}): Q-014's option D decided which of the referent's bands "
            "may be computed on a 2-40 Hz signal, and computing a band the referent does not "
            "define is a new question rather than this one biting harder. It is refused here "
            "instead of being integrated, so that nothing downstream has to notice"
        )

    def bins_in(self, frequencies_hz: NDArray[np.float64]) -> Mapping[str, int]:
        """The bin count per band on a given grid: 6, 8, 10, 34, 20 on the one `WELCH` fixes."""
        return {band.name: band.bins_in(frequencies_hz) for band in self.bands}

    def declared(self) -> Mapping[str, str]:
        """The five bands as text, for a report that has to say what it integrated over."""
        stated = {band.name: f"[{band.low_hz:g}, {band.high_hz:g}) Hz" for band in self.bands}
        stated["integration"] = "trapezoidal over the half-open interval, numpy.trapezoid"
        stated["source"] = self.source
        return stated

    def __str__(self) -> str:
        return ", ".join(str(band) for band in self.bands)


BANDS = BandSet(
    bands=(
        FrequencyBand(name="delta", low_hz=1.0, high_hz=4.0),
        FrequencyBand(name="theta", low_hz=4.0, high_hz=8.0),
        FrequencyBand(name="alpha", low_hz=8.0, high_hz=13.0),
        FrequencyBand(name="beta", low_hz=13.0, high_hz=30.0),
        FrequencyBand(name="highbeta", low_hz=30.0, high_hz=40.0),
    ),
    source=(
        "RF-2, from Q-014 closed by the owner 2026-12-22 with option D: all five of the referent's "
        "bands are computed, delta and highbeta included, and every band-power figure carries the "
        "measured attenuation of its own band - which is story #120 and not this one. The edges "
        "are the referent's BANDS_HZ, lines 19-23 of analysis_pipeline/stage4_extract_features.py, "
        "45,073 B, sha256 "
        "57ff65f5dcee6a16f12e944d68422c88c9c3188d1a923faa19902efd2ccf5757, read first-hand on "
        "2026-12-23 and recorded in "
        "docs/logbook/2026-12/2026-12-23T1012-stage4-read-first-hand.md. Q-014 permits no claim "
        "about delta: on a 2-40 Hz signal it is a measurement of 2-4 Hz wearing a 1-4 Hz label, "
        "and highbeta's upper half is present and attenuated. These five do not change without "
        "reopening Q-014"
    ),
)
"""`RF-2`'s five bands, in one place. Not a configuration: a decision, with the closure's name."""


@dataclass(frozen=True, slots=True)
class Region:
    """One of the referent's five regions of interest, with its channels in its own order."""

    name: str
    channels: tuple[str, ...]

    @property
    def n_channels(self) -> int:
        return len(self.channels)

    def __str__(self) -> str:
        return f"{self.name} ({', '.join(self.channels)})"


@dataclass(frozen=True, slots=True)
class Coverage:
    """What `REGIONS` does to one montage, counted rather than assumed.

    `CA-13`'s second failure is *a montage in which the map does not assign 19 of 19 channels*. The
    count of 19 belongs to `DS-003` and lives in the test; what lives here is the property the
    count is of - **every recorded channel assigned, and every declared channel present**.
    """

    channel_names: tuple[str, ...]
    assigned: Mapping[str, tuple[str, ...]]
    unassigned: tuple[str, ...]
    declared_but_absent: tuple[str, ...]

    @property
    def n_channels(self) -> int:
        return len(self.channel_names)

    @property
    def n_assigned(self) -> int:
        return sum(len(channels) for channels in self.assigned.values())

    @property
    def complete(self) -> bool:
        return not self.unassigned and not self.declared_but_absent

    def __str__(self) -> str:
        return (
            f"{self.n_assigned} of {self.n_channels} assigned, "
            f"{len(self.unassigned) or 'none'} left over and "
            f"{len(self.declared_but_absent) or 'none'} missing"
        )


@dataclass(frozen=True, slots=True)
class RegionMap:
    """`ROI_CHANNELS` verbatim, with the alias table it is read through. Never re-derived."""

    regions: tuple[Region, ...]
    aliases: Mapping[str, str]
    source: str

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(region.name for region in self.regions)

    def region(self, name: str) -> Region:
        for region in self.regions:
            if region.name == name:
                return region
        raise InvariantError(
            f"region {name!r}: the referent defines five regions ({', '.join(self.names)}) and "
            "this is not one of them. The map is ROI_CHANNELS verbatim and a sixth region is a "
            "claim about where the signal is, which RF-16 does not make - and no recording can "
            "ask for one, because nothing outside this module hands this accessor a name "
            "(#182, option C, 2026-12-31)"
        )

    def normalised(self, channel: str) -> str:
        """The referent's own name for a channel: the alias table and its case fixes.

        `T3`, `T4`, `T5` and `T6` are `DS-003`'s names for four electrodes the map calls `T7`,
        `T8`, `P7` and `P8`. A channel neither the table nor the map mentions is returned
        unchanged, which is how the rest of `DS-003`'s 19 reach their region and how a channel the
        map was not written for still reaches `CA-13`'s refusal.

        **The comparison ignores case, which is a defect fixed on 2026-12-27 and not a liberty.**
        `RF-16` says the map is read through the referent's own `_normalize_ch_name`, and the
        first-hand reading of that function records it as *the legacy names* **plus case fixes**
        (`docs/logbook/2026-12/2026-12-23T1012-stage4-read-first-hand.md`, lines 262-276 of the
        referent). Story `#119` implemented the four renames and not the case fixes, and no test
        could see the gap because the fixture took its channel names from `DS-003`'s **card**,
        which spells them `Fp1` and `Fp2`. **The dataset's own `channels.tsv` spells them `FP1` and
        `FP2`**, identically in all 18 participants, so on the real copy `REGIONS` left two
        channels unassigned and `band_powers` refused **every one of the 1,260 epochs**. That is
        what `CA-9` exists to catch, and it caught it.

        **What is claimed here, at its own size**: this produces the referent's spelling for every
        name in its map whatever the case, which is the behaviour the reading records. The
        referent's **expression** was not re-read — its source is not in this repository — so
        unlike the four renames, which are quoted, this is the documented effect and not the
        characters that produce it. A montage differing by more than case is still refused.
        """
        folded = channel.casefold()
        for legacy, current in self.aliases.items():
            if legacy.casefold() == folded:
                return current
        for region in self.regions:
            for name in region.channels:
                if name.casefold() == folded:
                    return name
        return channel

    def region_of(self, channel: str) -> str | None:
        """Which region a recorded channel belongs to, or `None` where the map leaves it out.

        `Oz` is the case this returns `None` for and the reason the return type says so: it is in
        the referent's alias table, in no region, and not in `DS-003`.
        """
        mapped = self.normalised(channel)
        for region in self.regions:
            if mapped in region.channels:
                return region.name
        return None

    def coverage(self, channel_names: Sequence[str]) -> Coverage:
        """Apply the map to a montage and count both directions, as 2026-12-24's command did."""
        recorded = tuple(channel_names)
        mapped = {self.normalised(name): name for name in recorded}
        assigned = {
            region.name: tuple(mapped[name] for name in region.channels if name in mapped)
            for region in self.regions
        }
        return Coverage(
            channel_names=recorded,
            assigned=assigned,
            unassigned=tuple(name for name in recorded if self.region_of(name) is None),
            declared_but_absent=tuple(
                name for region in self.regions for name in region.channels if name not in mapped
            ),
        )

    def declared(self) -> Mapping[str, str]:
        """The map as text, for a report that has to say which channels a region averaged."""
        stated = {region.name: ", ".join(region.channels) for region in self.regions}
        stated["aliases"] = ", ".join(f"{old}->{new}" for old, new in self.aliases.items())
        stated["case"] = "the referent's own spelling, matched without regard to case"
        stated["aggregation"] = "the mean of its channels' band powers, never the power of a mean"
        stated["source"] = self.source
        return stated

    def __str__(self) -> str:
        return "; ".join(str(region) for region in self.regions)


REGIONS = RegionMap(
    regions=(
        Region(name="frontal", channels=("Fp1", "Fp2", "F3", "F4", "F7", "F8", "Fz")),
        Region(name="central", channels=("C3", "C4", "Cz")),
        Region(name="parietal", channels=("P3", "P4", "Pz")),
        Region(name="temporal", channels=("T7", "T8", "P7", "P8")),
        Region(name="occipital", channels=("O1", "O2")),
    ),
    aliases={"T3": "T7", "T4": "T8", "T5": "P7", "T6": "P8"},
    source=(
        "RF-16, the owner's answer to PRD-003 section 8 B on 2026-12-24 with option B3, and its "
        "two conditions. The map is the referent's ROI_CHANNELS verbatim, lines 28-35 of "
        "analysis_pipeline/stage4_extract_features.py, sha256 "
        "57ff65f5dcee6a16f12e944d68422c88c9c3188d1a923faa19902efd2ccf5757, read through its own "
        "_normalize_ch_name, lines 262-276, which renames the four legacy electrodes above. "
        "Against DS-003's 19 channels it assigns 19 of 19, none left over and none missing, "
        "verified with the command in "
        "docs/logbook/2026-12/2026-12-24T2030-prd-003-question-b-answered.md and not taken on the "
        "reading's word. The map was written for this montage: Oz is in the alias table, in no "
        "region, and not in DS-003. It does not change without reopening section 8 B"
    ),
)
"""The referent's five regions, verbatim. A region is a summary of the 95 figures, not a premise."""


@dataclass(frozen=True, slots=True)
class BandPower:
    """One absolute band power, in V**2, naming what it is of, what integrated it, and what it
    may not claim.

    `CA-13`'s fourth failure is a figure without its channel or its region, so neither is optional
    and neither is reconstructed from a dictionary key: both travel in the figure. **`attenuation`
    is the same kind of field and was added for the same kind of reason** (`CA-1`, story `#120`): it
    has no default, so there is no way to build one of these without the measured attenuation of its
    own band at **both** edges, and `Q-014`'s option D stops depending on anybody remembering.
    """

    band: FrequencyBand
    attenuation: BandAttenuation
    scope: Scope
    where: str
    mapped: str
    channels: tuple[str, ...]
    power_v2: float
    bins: int
    estimator: str
    source: str

    @property
    def is_region(self) -> bool:
        return self.scope is Scope.REGION

    @property
    def n_channels_averaged(self) -> int:
        """1 for a channel figure, and the region's own count for a region figure."""
        return len(self.channels)

    def declared(self) -> Mapping[str, str]:
        """What this figure is, in words, for `#122`'s provenance to inherit rather than invent."""
        stated = {
            "band": self.band.name,
            "edges_hz": f"[{self.band.low_hz:g}, {self.band.high_hz:g})",
            "bins": str(self.bins),
            "scope": str(self.scope),
            str(self.scope): self.where,
            "power_v2": f"{self.power_v2:.9g}",
            "unit": "V**2",
            "integration": "trapezoidal over the half-open interval, numpy.trapezoid",
            "estimator": self.estimator,
            "source": self.source,
            # RF-3, both edges and never one figure, and a zero written out rather than omitted:
            # an absent caveat and a caveat of zero are indistinguishable to a reader. The keys are
            # BandAttenuation's own, so #122 inherits them instead of inventing a second spelling.
            **self.attenuation.declared(),
        }
        if self.scope is Scope.CHANNEL:
            stated["channel_as_the_referent_names_it"] = self.mapped
        else:
            stated["channels_averaged"] = ", ".join(self.channels)
            stated["aggregation"] = "the mean of these channels' band powers"
        return stated

    def __str__(self) -> str:
        return (
            f"{self.band.name} of {self.scope} {self.where}: {self.power_v2:.6g} V**2 over "
            f"{self.bins} bins of [{self.band.low_hz:g}, {self.band.high_hz:g}) Hz, "
            f"{self.attenuation.lower.power_attenuated:.2%} attenuated at "
            f"{self.band.low_hz:g} Hz and "
            f"{self.attenuation.upper.power_attenuated:.2%} at {self.band.high_hz:g} Hz"
        )


@dataclass(frozen=True, slots=True)
class BandPowers:
    """The 95 figures and the 25 that summarise them, from one spectrum, with its coverage."""

    per_channel: tuple[BandPower, ...]
    per_region: tuple[BandPower, ...]
    coverage: Coverage
    spectrum: Spectrum
    source: str

    @property
    def n_figures(self) -> int:
        return len(self.per_channel) + len(self.per_region)

    @property
    def attenuations(self) -> Mapping[str, BandAttenuation]:
        """`RF-3`'s five pairs, in `BANDS`' order, read back off the figures that carry them.

        Not a second field holding the same thing: a mapping derived from the figures cannot
        disagree with them, which is the whole reason `#119` derived a region from the 95 rather
        than computing it twice.
        """
        return {figure.band.name: figure.attenuation for figure in self.per_channel}

    def of_channel(self, channel: str, band: str) -> BandPower:
        """One channel's figure in one band. The band is checked first, so `CA-3` holds here too."""
        wanted = BANDS.band(band)
        for figure in self.per_channel:
            if figure.where == channel and figure.band == wanted:
                return figure
        raise InvariantError(
            f"channel {channel!r} of {self.source}: this spectrum holds "
            f"{', '.join(self.coverage.channel_names)} and no {channel!r}, and a figure is not "
            "invented for a channel that was not recorded. The names this accessor is handed come "
            "from the spectrum's own coverage; the one case that looked like a recording's doing - "
            "the epoch's channel looked up in the footing's powers - is refused by "
            "features._comparable before the lookup (#182, option C, 2026-12-31)"
        )

    def of_region(self, region: str, band: str) -> BandPower:
        """One region's figure in one band, the mean of the channels named in it."""
        wanted = BANDS.band(band)
        name = REGIONS.region(region).name
        for figure in self.per_region:
            if figure.where == name and figure.band == wanted:
                return figure
        raise InvariantError(  # pragma: no cover - unreachable while the coverage check holds
            f"region {region!r} of {self.source}: the montage was covered and the region was not "
            "derived, which cannot both be true"
        )

    def declared(self) -> Mapping[str, str]:
        """What produced these figures, for a report that has to state more than a number."""
        stated = dict(self.spectrum.declared())
        stated.update(
            {
                "bands": str(BANDS),
                "regions": str(REGIONS),
                "per_channel_figures": str(len(self.per_channel)),
                "per_region_figures": str(len(self.per_region)),
                "coverage": str(self.coverage),
                "unit": "V**2",
                "attenuation": "; ".join(str(pair) for pair in self.attenuations.values()),
                "source": self.source,
            }
        )
        return stated

    def __str__(self) -> str:
        return (
            f"band power of {self.source}: {len(self.per_channel)} per-channel and "
            f"{len(self.per_region)} per-region figures, {self.coverage}"
        )


def band_powers(spectrum: Spectrum) -> BandPowers:
    """`RF-16`'s two objects from one `Spectrum`: 95 figures per channel and 25 derived by a mean,
    each carrying the measured attenuation of its own band.

    The named path, and the only one: a caller passes no band, no edge, no region, no aggregation
    and - since `#120` - **no attenuation and no filter** (`RF-5`). What it passes is a spectrum
    estimated under `WELCH`, which is why the grid the bin counts are a property of cannot be chosen
    here either, and which is how the filter that produced the samples arrives without being asked
    for.
    """
    source = spectrum.source
    coverage = REGIONS.coverage(spectrum.channel_names)
    _covered(coverage, source)
    # RF-5: the attenuation is derived from the filter the samples already carry, which reached
    # here through the spectrum's provenance and not through an argument. A spectrum with no filter
    # or with one MEASURED_RESPONSE was not measured on is refused here, before a single figure
    # exists - there is no path that emits 95 numbers and then looks for their caveat.
    attenuations = attenuations_for(BANDS.bands, spectrum.filter_parameters, source)

    density = np.asarray(spectrum.density, dtype=np.float64)
    frequencies_hz = np.asarray(spectrum.frequencies_hz, dtype=np.float64)
    estimator = spectrum.parameters.estimator

    per_channel: list[BandPower] = []
    per_region: list[BandPower] = []
    for band in BANDS.bands:
        bins = band.bins_in(frequencies_hz)
        integrated = _integral(density, frequencies_hz, band)
        powers = dict(zip(spectrum.channel_names, integrated.tolist(), strict=True))
        per_channel.extend(
            BandPower(
                band=band,
                attenuation=attenuations[band.name],
                scope=Scope.CHANNEL,
                where=channel,
                mapped=REGIONS.normalised(channel),
                channels=(channel,),
                power_v2=power,
                bins=bins,
                estimator=estimator,
                source=source,
            )
            for channel, power in powers.items()
        )
        per_region.extend(
            BandPower(
                band=band,
                attenuation=attenuations[band.name],
                scope=Scope.REGION,
                where=region,
                mapped=region,
                channels=channels,
                # RF-16's second condition, in the one line where it could be broken: the mean of
                # the channels' band powers. The samples are not averaged and then transformed -
                # by this point there are no samples left to average, which is the structural half
                # of CA-13's third failure.
                power_v2=float(np.mean([powers[channel] for channel in channels])),
                bins=bins,
                estimator=estimator,
                source=source,
            )
            for region, channels in coverage.assigned.items()
        )
    return BandPowers(
        per_channel=tuple(per_channel),
        per_region=tuple(per_region),
        coverage=coverage,
        spectrum=spectrum,
        source=source,
    )


def _integral(
    density: NDArray[np.float64], frequencies_hz: NDArray[np.float64], band: FrequencyBand
) -> NDArray[np.float64]:
    """The referent's `_band_power`, lines 314-323, less the NumPy < 2.0 branch.

    One figure per channel, in V**2, from a density in V**2/Hz: the trapezoidal integral over the
    half-open mask, and **zeros rather than `nan`** where the mask is empty. The empty case is
    unreachable on `RF-2`'s five bands over this grid - `delta`, the narrowest, holds six bins -
    which is why it is a tripwire and why a test builds the grid that fires it.
    """
    mask = band.mask(frequencies_hz)
    if not np.any(mask):
        return np.zeros(density.shape[0], dtype=np.float64)
    integrated = np.trapezoid(density[:, mask], frequencies_hz[mask], axis=1)
    return np.asarray(integrated, dtype=np.float64)


def _covered(coverage: Coverage, source: str) -> None:
    """`CA-13`'s second failure: a montage the map does not cover is refused, not summarised.

    Both directions, because they are different faults. A recorded channel in no region means the
    map was written for another montage - `Oz` is the instance, present in the referent's alias
    table and in none of its five regions. A declared channel that was not recorded means a region
    would be the mean of fewer electrodes than its name claims, which is a quieter error and the
    worse of the two: the figure still looks like a figure.
    """
    problems: list[str] = []
    if coverage.unassigned:
        problems.append(
            f"{', '.join(coverage.unassigned)} belong to no region of RF-16's map, which is the "
            "referent's ROI_CHANNELS and was written for DS-003's 19-channel montage; a dataset "
            "it was not written for does not pass through it in silence (CA-13)"
        )
    if coverage.declared_but_absent:
        problems.append(
            f"the map declares {', '.join(coverage.declared_but_absent)} and this montage does "
            "not record them, so a region would be the mean of fewer channels than its name says"
        )
    if problems:
        raise MontageCoverageError(f"the montage of {source}", problems)
