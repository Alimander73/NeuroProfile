"""The band power, over five bands and no others, per channel and per region. Story #119.

Requirements `RF-2`, `RF-16` and `RF-1`; criteria `CA-3`, `CA-13`, and the two clauses of `CA-12`
that story `#117` could not reach, which the owner moved here on 2026-12-27 - *a band power
integrated over a closed interval must fail a test*, and *a grid other than the one `nperseg` fixes
must fail a test, with the bin counts written against it at 250 Hz*.

**The signal under test is sinusoids of known power**, so a band's figure is asserted against the
signal and not against itself. A tone of amplitude `a` has variance `a**2 / 2`, and under `WELCH`'s
`scaling="density"` the integral of the density over the whole spectrum is that variance - so a tone
inside one band puts `a**2 / 2` in that band and nothing anywhere else. A tone **on a bin** of the
0.5 Hz grid confines the Hann window's leakage to its two neighbours, which is why every frequency
here is a multiple of 0.5 Hz.

The tables below - the edges, the bin counts, the region map and the alias table - are written here
independently of the module, so that each assertion compares **two statements** of a number rather
than one statement with itself. They were verified against each other before any of this existed:
the edges and the map are the referent's, read first-hand on 2026-12-23
(`2026-12-23T1012-stage4-read-first-hand.md`, `sha256
57ff65f5dcee6a16f12e944d68422c88c9c3188d1a923faa19902efd2ccf5757`); the bin counts are in that
entry and in `RF-15`; the 19-of-19 coverage is the command in
`2026-12-24T2030-prd-003-question-b-answered.md`; and `DS-003`'s channel names are its own dataset
card, line 64. **Nothing here recomputes them.**

*Amended 2026-12-27 by story `#120`.* **Every figure now carries its band's measured attenuation
at both edges** (`RF-3`, `CA-1`), and the tests for that are below: the caveat is asserted on the
figure and not on a document. The figures themselves are asserted in `tests/test_attenuation.py`,
where the table is written out independently; what is asserted here is that a figure cannot exist
without them. The fixtures therefore **declare `RF-7`'s filter**, and the one that goes through
`PRD-002`'s own path really filters.

**What is still deliberately not tested, because the module still does not do it**: a footing or any
normalisation (`RF-17`, story `#121`), a provenance list or a caveat table (`RF-11` and `RF-13`,
story `#122`), and a rejection threshold - `REJECTION` is story `#118`'s and this module neither
reads one nor writes one.
"""

from __future__ import annotations

import ast
import inspect
from collections.abc import Sequence
from dataclasses import MISSING, replace
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from neuroprofile.data.brainvision import Samples
from neuroprofile.data.events import BaselineWindow, Dropouts
from neuroprofile.data.recordings import Channel
from neuroprofile.data.trials import Block, Trial, TrialTable, TutorialItems
from neuroprofile.refusal import InvariantError
from neuroprofile.signal.attenuation import AttenuationError, BandAttenuation
from neuroprofile.signal.bands import (
    BANDS,
    REGIONS,
    BandError,
    BandPower,
    BandPowers,
    MontageError,
    Scope,
    band_powers,
)
from neuroprofile.signal.filtering import filter_samples
from neuroprofile.signal.filters import DS003_FILTER, FilterParameters, Phase
from neuroprofile.signal.normalisation import ADMISSIBLE_MARKER, footing_of
from neuroprofile.signal.spectra import WELCH, Spectrum, estimate_spectrum
from neuroprofile.signal.windows import (
    DroppedSamples,
    Epoch,
    Epochs,
    Provenance,
    SampleSpan,
    epoch_recording,
)

SOURCE = Path(inspect.getsourcefile(band_powers) or "").resolve()

RATE_HZ = 250.0
EPOCH_SAMPLES = 1_500
EVENTS = "sub-001_task-arithmetic_events.tsv"
RECORDING = "sub-001_task-arithmetic_eeg.vhdr"

# DS-003's 19 EEG channel names, **as its own channels.tsv spells and orders them** - not as its
# dataset card lists them. Corrected 2026-12-27 after the CA-9 walk, and the correction is the whole
# point of the fixture: the card says `Fp1, Fp2`, the data says `FP1, FP2`, and a fixture built from
# the card cannot witness what the code does to the data. Read from the real copy with
#
#   cut -f1 data/raw/DS-003/sub-001/eeg/sub-001_task-arithmetic_channels.tsv
#
# which gives 24 rows - these 19 typed EEG plus D1 (ECG) and D2-D5 (MISC) - identical in all 18
# participants. Four of these are the legacy names the referent's alias table renames.
DS003_CHANNELS = (
    "Pz",
    "Fz",
    "Cz",
    "T6",
    "T5",
    "T4",
    "T3",
    "F8",
    "F7",
    "O2",
    "O1",
    "P4",
    "P3",
    "C4",
    "C3",
    "F4",
    "F3",
    "FP2",
    "FP1",
)
# What the dataset card lists at its line 64, kept so that the discrepancy is asserted rather than
# remembered: same 19 electrodes, different order, and two spelled with a lower-case `p`.
DS003_CHANNELS_AS_THE_CARD_LISTS_THEM = (
    "Fp1",
    "Fp2",
    "F7",
    "F3",
    "Fz",
    "F4",
    "F8",
    "T3",
    "C3",
    "Cz",
    "C4",
    "T4",
    "T5",
    "P3",
    "Pz",
    "P4",
    "T6",
    "O1",
    "O2",
)

# RF-2's five bands, as the referent's BANDS_HZ states them (its lines 19-23).
EXPECTED_EDGES = {
    "delta": (1.0, 4.0),
    "theta": (4.0, 8.0),
    "alpha": (8.0, 13.0),
    "beta": (13.0, 30.0),
    "highbeta": (30.0, 40.0),
}
# The bin count per band on the grid WELCH's nperseg fixes: 0.5 Hz at 250 Hz, 251 bins to Nyquist.
# CA-12's fourth clause is this table, and the test that carries it is below.
EXPECTED_BINS = {"delta": 6, "theta": 8, "alpha": 10, "beta": 34, "highbeta": 20}
# What the same five bands hold on a 1 Hz grid, which is the grid a 1 s segment would fix. Written
# out so that the clause reads as the comparison it is rather than as an inequality.
BINS_ON_A_ONE_HZ_GRID = {"delta": 3, "theta": 4, "alpha": 5, "beta": 17, "highbeta": 10}

# ROI_CHANNELS verbatim, the referent's lines 28-35, in its own order.
EXPECTED_REGIONS = {
    "frontal": ("Fp1", "Fp2", "F3", "F4", "F7", "F8", "Fz"),
    "central": ("C3", "C4", "Cz"),
    "parietal": ("P3", "P4", "Pz"),
    "temporal": ("T7", "T8", "P7", "P8"),
    "occipital": ("O1", "O2"),
}
# _normalize_ch_name's four legacy renames, its lines 262-276.
EXPECTED_ALIASES = {"T3": "T7", "T4": "T8", "T5": "P7", "T6": "P8"}

TONE_HZ = 10.0
"""Inside `alpha` and on a bin of the 0.5 Hz grid, so the leakage stays inside the band."""


def tones(
    spec: Sequence[tuple[float, float, float]], n_samples: int = EPOCH_SAMPLES
) -> NDArray[np.float64]:
    """One channel per `(frequency, amplitude, phase)`: exact, noiseless, variance `a**2 / 2`."""
    t = np.arange(n_samples, dtype=np.float64) / RATE_HZ
    rows = [
        amplitude * np.sin(2.0 * np.pi * frequency * t + phase)
        for frequency, amplitude, phase in spec
    ]
    return np.asarray(np.vstack(rows), dtype=np.float64)


def provenance(
    names: tuple[str, ...] = DS003_CHANNELS,
    filter_parameters: FilterParameters | None = DS003_FILTER,
) -> Provenance:
    """Declares `RF-7`'s filter, because since `#120` a figure without one cannot be built.

    **The tones below are not actually filtered**, and that is deliberate: what is under test in
    this file is the band integral, so the signal is left exact and a band's figure stays assertable
    against `a**2 / 2`. The filter's own effect on these frequencies is measured in
    `tests/test_filtering.py`, where it is the thing under test - 10 Hz comes through at 1.0000 -
    and the attenuation a figure carries is read from that measurement rather than from the signal.
    `filter_parameters=None` is the unfiltered case, which `RF-5` refuses and a test below asserts.
    """
    return Provenance(
        participant="sub-001",
        recording=RECORDING,
        dataset="DS-003",
        dataset_version="v1.1.0",
        trials_source=EVENTS,
        sampling_frequency_hz=RATE_HZ,
        channel_names=names,
        channel_units=tuple("V" for _ in names),
        filter_parameters=filter_parameters,
    )


def epoch_of(
    data: NDArray[np.float64],
    names: tuple[str, ...] = DS003_CHANNELS,
    filter_parameters: FilterParameters | None = DS003_FILTER,
) -> Epoch:
    """An `Epoch` built directly, so that a test chooses its channels and its samples exactly."""
    n_samples = int(data.shape[1])
    return Epoch(
        trial=1,
        band="3.4-4.1",
        is_tutorial=False,
        block="main",
        span=SampleSpan(
            start=0,
            stop=n_samples,
            sampling_frequency_hz=RATE_HZ,
            requested_start_s=0.0,
            requested_end_s=n_samples / RATE_HZ,
        ),
        data=data,
        provenance=provenance(names, filter_parameters),
        dropped=DroppedSamples(
            samples=0, annotations=0, straddling=0, lines=(), window_samples=n_samples
        ),
    )


def montage(
    frequency_hz: float = TONE_HZ,
    *,
    amplitudes: tuple[float, ...] | None = None,
    phases: tuple[float, ...] | None = None,
    names: tuple[str, ...] = DS003_CHANNELS,
    filter_parameters: FilterParameters | None = DS003_FILTER,
) -> BandPowers:
    """The 19-channel montage under one tone, with an amplitude and a phase per channel."""
    chosen = amplitudes or tuple(1.0 + index for index in range(len(names)))
    turned = phases or tuple(0.0 for _ in names)
    data = tones(
        tuple(zip((frequency_hz,) * len(names), chosen, turned, strict=True)),
    )
    return band_powers(estimate_spectrum(epoch_of(data, names, filter_parameters)))


def eeg_channels() -> tuple[Channel, ...]:
    """`DS-003`'s 19 EEG rows, for the one fixture that runs the real filter over them."""
    return tuple(Channel(name=name, type="EEG", units="µV", extra={}) for name in DS003_CHANNELS)


def cut_recording(total_samples: int = 50_000) -> Epochs:
    """`PRD-002`'s own path with all 19 channels, so `RF-1` holds over what it really emits.

    **MNE really filters here**, unlike the hand-built epochs above: `epoch_recording` reads the
    parameters off the `FilteredSamples` it is handed, so this is the path on which *declared equals
    applied* is a property of the code and not of a fixture. The tone is at 10 Hz, which
    `MEASURED_RESPONSE` records as `1.0000` through the filter, so the figures stay comparable.
    """
    data = tones(
        tuple((TONE_HZ, 1.0 + index, 0.0) for index in range(len(DS003_CHANNELS))),
        total_samples,
    )
    trial = Trial(
        index=1,
        band="3.4-4.1",
        field="difficulty_range",
        block=Block.MAIN,
        is_tutorial=False,
        cue_onset_s=120.0,
        calc_start_s=114.0,
        calc_end_s=120.0,
        answer_start_s=120.0,
        answer_end_s=122.0,
        cue_line=11,
        outcome_line=12,
    )
    samples = Samples(
        source=RECORDING,
        data=data,
        channel_names=DS003_CHANNELS,
        channel_units=tuple("V" for _ in DS003_CHANNELS),
        sampling_frequency_hz=RATE_HZ,
    )
    return epoch_recording(
        filter_samples(samples, eeg_channels()),
        TrialTable(source=EVENTS, trials=(trial,), tutorial=TutorialItems.INCLUDED, blocks=()),
        BaselineWindow(start_s=10.0, end_s=70.0, marker=ADMISSIBLE_MARKER, source=EVENTS),
        participant="sub-001",
        dataset="DS-003",
        dataset_version="v1.1.0",
        dropouts=Dropouts(source=EVENTS, items=()),
    )


def spectrum_on(frequencies_hz: Sequence[float], density: Sequence[Sequence[float]]) -> Spectrum:
    """A `Spectrum` built by hand, for the grids no 250 Hz recording produces."""
    grid = np.asarray(frequencies_hz, dtype=np.float64)
    return Spectrum(
        frequencies_hz=grid,
        density=np.asarray(density, dtype=np.float64),
        channel_names=DS003_CHANNELS,
        sampling_frequency_hz=RATE_HZ,
        n_samples=EPOCH_SAMPLES,
        nperseg=500,
        noverlap=250,
        nfft=500,
        n_segments=5,
        parameters=WELCH,
        filter_parameters=DS003_FILTER,
        source="a grid built by a test",
    )


def closed_interval_power(spectrum: Spectrum, band: str, channel: str) -> float:
    """The same integral over `[fmin, fmax]` - the mistake `CA-12` asks to be caught.

    Written here and not in the module on purpose: what the criterion asks for is that the closed
    interval **fail**, so the comparison needs both figures and only one of them is the product.
    """
    edges = BANDS.band(band)
    frequencies = spectrum.frequencies_hz
    mask = (frequencies >= edges.low_hz) & (frequencies <= edges.high_hz)
    row = spectrum.channel_names.index(channel)
    return float(np.trapezoid(spectrum.density[row, mask], frequencies[mask]))


# --- RF-2 and CA-3: five bands, their edges, and no sixth ------------------------------------


def test_the_five_bands_and_their_edges_are_the_referents() -> None:
    """`CA-3`'s second half: the test fails if a band's edges drift from the referent's."""
    assert BANDS.names == tuple(EXPECTED_EDGES)
    assert len(BANDS) == 5
    assert {band.name: band.edges_hz for band in BANDS.bands} == EXPECTED_EDGES


@pytest.mark.parametrize("name", ["gamma", "mu", "lowbeta", "Delta", "delta ", ""])
def test_a_band_outside_the_five_is_refused_with_its_reason(name: str) -> None:
    """`CA-3`: not computable by the named path, and the refusal says why rather than how."""
    with pytest.raises(BandError) as raised:
        BANDS.band(name)
    assert "Q-014" in str(raised.value)
    assert "delta, theta, alpha, beta, highbeta" in str(raised.value)


def test_a_sixth_band_is_refused_at_every_door_into_the_figures() -> None:
    """A caller who never touches `BANDS` must meet the same refusal, or `CA-3` has a side door."""
    computed = montage()
    with pytest.raises(BandError):
        computed.of_channel("Fz", "gamma")
    with pytest.raises(BandError):
        computed.of_region("frontal", "gamma")
    assert {figure.band.name for figure in computed.per_channel} == set(EXPECTED_EDGES)
    assert {figure.band.name for figure in computed.per_region} == set(EXPECTED_EDGES)


# --- CA-12's two clauses: the half-open interval and the grid ---------------------------------


def test_the_bin_counts_are_a_property_of_the_grid_nperseg_fixes() -> None:
    """`CA-12`'s fourth clause, at 250 Hz: 6, 8, 10, 34, 20 - and what another grid would give.

    The counts are asserted against the grid `estimate_spectrum` really produces, so a change to
    `nperseg`, to the sampling frequency or to `nfft` fails here. The 1 Hz row is written out
    because an inequality on its own would pass against any other grid at all.
    """
    spectrum = montage().spectrum
    assert spectrum.resolution_hz == 0.5
    assert spectrum.n_bins == 251
    assert dict(BANDS.bins_in(spectrum.frequencies_hz)) == EXPECTED_BINS

    one_hz = np.arange(0.0, 126.0, 1.0, dtype=np.float64)
    assert dict(BANDS.bins_in(one_hz)) == BINS_ON_A_ONE_HZ_GRID
    assert dict(BANDS.bins_in(one_hz)) != EXPECTED_BINS


def test_every_figure_carries_the_bin_count_of_its_own_band() -> None:
    computed = montage()
    for figure in (*computed.per_channel, *computed.per_region):
        assert figure.bins == EXPECTED_BINS[figure.band.name]


def test_the_interval_is_half_open_so_no_bin_belongs_to_two_bands() -> None:
    """`CA-12`'s third clause, over the masks: `[fmin, fmax)` and never `[fmin, fmax]`.

    The edges 4.0, 8.0, 13.0 and 30.0 Hz are each a bin of this grid and each belongs to the band
    **above** it, so the five bands partition the bins they cover. Under a closed interval every
    one of those four bins would belong to two bands at once, which is what the next test costs out.
    """
    frequencies = montage().spectrum.frequencies_hz
    masks = [band.mask(frequencies) for band in BANDS.bands]
    assert np.max(np.sum(masks, axis=0)) == 1

    for edge in (4.0, 8.0, 13.0, 30.0):
        owners = [band.name for band in BANDS.bands if band.mask(np.array([edge]))[0]]
        assert owners == [band.name for band in BANDS.bands if band.low_hz == edge]
    assert not any(band.mask(np.array([40.0]))[0] for band in BANDS.bands)


def test_a_closed_interval_would_count_an_edge_bin_twice() -> None:
    """`CA-12`'s third clause, over the figures, with the numbers the comparison turns on.

    A tone of amplitude 1.0 **exactly on 8.0 Hz** puts 0.5 V**2 in the signal. Half open, `alpha`
    takes the 8.0 Hz bin and `theta` keeps only the Hann window's leakage at 7.5 Hz: 0.25 and 1/24.
    Closed, `theta` takes the 8.0 Hz bin as well and reports **0.25 - six times its own figure**
    for a band the tone is not in, while `alpha` reports the same 0.25 it already did. The bin is
    then in two bands at once, which is the defect, and the five closed figures sum to 0.5 against
    the half-open 0.2917.

    **Neither sum is the signal's 0.5 V**2 by construction**, and that is not what is under test: a
    trapezoidal integral over a sub-range drops half of the ramp to the bin outside it, which both
    intervals do and the referent does too. What the closed interval adds is the double count.
    """
    computed = montage(frequency_hz=8.0, amplitudes=tuple(1.0 for _ in DS003_CHANNELS))
    spectrum = computed.spectrum

    theta = computed.of_channel("Fz", "theta").power_v2
    alpha = computed.of_channel("Fz", "alpha").power_v2
    assert alpha == pytest.approx(0.25, rel=1e-9)
    assert theta == pytest.approx(1.0 / 24.0, rel=1e-9)

    closed_theta = closed_interval_power(spectrum, "theta", "Fz")
    assert closed_theta == pytest.approx(0.25, rel=1e-9)
    assert closed_theta == pytest.approx(theta * 6.0, rel=1e-9)

    half_open_total = sum(computed.of_channel("Fz", band).power_v2 for band in EXPECTED_EDGES)
    closed_total = sum(closed_interval_power(spectrum, band, "Fz") for band in EXPECTED_EDGES)
    assert half_open_total == pytest.approx(1.0 / 24.0 + 0.25, rel=1e-6)
    assert closed_total == pytest.approx(0.5, rel=1e-6)
    assert closed_total > half_open_total


# --- the integral itself: known power in, known power out --------------------------------------


def test_a_tone_puts_its_own_variance_in_its_own_band() -> None:
    """The figure is asserted against the signal: amplitude `a` carries `a**2 / 2`, in V**2."""
    computed = montage()
    for index, channel in enumerate(DS003_CHANNELS):
        amplitude = 1.0 + index
        assert computed.of_channel(channel, "alpha").power_v2 == pytest.approx(
            amplitude**2 / 2.0, rel=1e-9
        )
        for quiet in ("delta", "theta", "beta", "highbeta"):
            assert computed.of_channel(channel, quiet).power_v2 < 1e-20


def test_an_interval_with_no_bin_is_zero_and_not_nan() -> None:
    """The referent's line 317, which is a tripwire: a band with no bin looks like a real `0.0`.

    No grid a 250 Hz recording produces reaches it - `delta`, the narrowest band, holds six bins -
    so the grid is built by hand. A **single** bin integrates to zero too, because a trapezoid
    needs two abscissae, and that case is here for the same reason.
    """
    empty = band_powers(spectrum_on([0.0, 50.0, 100.0], [[1.0, 1.0, 1.0] for _ in DS003_CHANNELS]))
    for figure in (*empty.per_channel, *empty.per_region):
        assert figure.power_v2 == 0.0
        assert not np.isnan(figure.power_v2)
    assert empty.of_channel("Fz", "theta").bins == 0

    single = band_powers(spectrum_on([0.0, 5.0, 50.0], [[1.0, 2.0, 1.0] for _ in DS003_CHANNELS]))
    assert single.of_channel("Fz", "theta").bins == 1
    assert single.of_channel("Fz", "theta").power_v2 == 0.0


def test_the_same_spectrum_gives_bit_identical_figures() -> None:
    """`RNF-6`: deterministic, and nothing in this path has a random component to seed."""
    spectrum = montage().spectrum
    first = band_powers(spectrum)
    second = band_powers(spectrum)
    assert [figure.power_v2 for figure in first.per_channel] == [
        figure.power_v2 for figure in second.per_channel
    ]
    assert [figure.power_v2 for figure in first.per_region] == [
        figure.power_v2 for figure in second.per_region
    ]


# --- RF-16 and CA-13: per channel, and the region as the mean of powers ------------------------


def test_there_are_ninety_five_figures_and_twenty_five_derived_from_them() -> None:
    """`RF-16`'s count, which is 19 x 5 and 5 x 5 and is asserted as such."""
    computed = montage()
    assert len(computed.per_channel) == len(DS003_CHANNELS) * len(BANDS) == 95
    assert len(computed.per_region) == len(EXPECTED_REGIONS) * len(BANDS) == 25
    assert computed.n_figures == 120

    assert {(figure.where, figure.band.name) for figure in computed.per_channel} == {
        (channel, band) for channel in DS003_CHANNELS for band in EXPECTED_EDGES
    }
    assert {(figure.where, figure.band.name) for figure in computed.per_region} == {
        (region, band) for region in EXPECTED_REGIONS for band in EXPECTED_EDGES
    }


def test_a_region_is_the_mean_of_its_channels_band_powers() -> None:
    """`CA-13`'s third failure, from the side that must hold: mean of powers, exactly."""
    computed = montage()
    for region, channels in EXPECTED_REGIONS.items():
        recorded = [
            channel for channel in DS003_CHANNELS if REGIONS.normalised(channel) in channels
        ]
        for band in EXPECTED_EDGES:
            powers = [computed.of_channel(channel, band).power_v2 for channel in recorded]
            figure = computed.of_region(region, band)
            assert figure.power_v2 == pytest.approx(float(np.mean(powers)), rel=1e-12)
            assert figure.n_channels_averaged == len(channels)


def test_a_region_is_not_the_power_of_a_mean_of_samples() -> None:
    """`CA-13`'s third failure **by name**: the samples-averaged-first variant, and its cost.

    `O1` and `O2` carry the same 10 Hz tone in antiphase. The mean of their band powers is
    0.5 V**2, which is what each of them holds. Averaging their **samples** first cancels the tone
    exactly and leaves 0, so the two quantities are not near each other and never were: the variant
    a reader would assume had not been taken reports a silent occipital in a signal that is all
    tone.
    """
    occipital = {"O1": 0.0, "O2": np.pi}
    computed = montage(
        amplitudes=tuple(1.0 for _ in DS003_CHANNELS),
        phases=tuple(occipital.get(channel, 0.0) for channel in DS003_CHANNELS),
    )
    mean_of_powers = computed.of_region("occipital", "alpha").power_v2
    assert mean_of_powers == pytest.approx(0.5, rel=1e-9)
    assert computed.of_channel("O1", "alpha").power_v2 == pytest.approx(0.5, rel=1e-9)
    assert computed.of_channel("O2", "alpha").power_v2 == pytest.approx(0.5, rel=1e-9)

    averaged_samples = np.mean(
        tones(
            (
                (TONE_HZ, 1.0, occipital["O1"]),
                (TONE_HZ, 1.0, occipital["O2"]),
            )
        ),
        axis=0,
        keepdims=True,
    )
    power_of_the_mean = estimate_spectrum(epoch_of(averaged_samples, ("O1",)))
    mask = BANDS.band("alpha").mask(power_of_the_mean.frequencies_hz)
    power_of_a_mean = float(
        np.trapezoid(power_of_the_mean.density[0, mask], power_of_the_mean.frequencies_hz[mask])
    )
    assert power_of_a_mean < 1e-20
    assert mean_of_powers != pytest.approx(power_of_a_mean, abs=0.4)


def test_the_map_is_the_referents_read_through_its_own_alias_table() -> None:
    """`CA-13`'s first failure: a map that is not `ROI_CHANNELS` through `_normalize_ch_name`."""
    assert REGIONS.names == tuple(EXPECTED_REGIONS)
    assert {region.name: region.channels for region in REGIONS.regions} == EXPECTED_REGIONS
    assert dict(REGIONS.aliases) == EXPECTED_ALIASES

    for legacy, current in EXPECTED_ALIASES.items():
        assert REGIONS.normalised(legacy) == current
    assert REGIONS.normalised("Fz") == "Fz"
    assert REGIONS.region_of("T3") == "temporal"
    assert REGIONS.region_of("T5") == "temporal"
    assert REGIONS.region_of("Fp1") == "frontal"


def test_ds003_is_covered_nineteen_of_nineteen() -> None:
    """`CA-13`'s second failure from the side that holds: 2026-12-24's command, as a test."""
    coverage = REGIONS.coverage(DS003_CHANNELS)
    assert coverage.complete
    assert coverage.n_assigned == len(DS003_CHANNELS) == 19
    assert {region: len(channels) for region, channels in coverage.assigned.items()} == {
        "frontal": 7,
        "central": 3,
        "parietal": 3,
        "temporal": 4,
        "occipital": 2,
    }
    assert coverage.unassigned == ()
    assert coverage.declared_but_absent == ()
    assert str(coverage) == "19 of 19 assigned, none left over and none missing"


def test_the_map_reaches_the_names_the_dataset_actually_records() -> None:
    """The defect the `CA-9` walk found on 2026-12-27, as the test that would have caught it.

    `RF-16` reads the map through the referent's own `_normalize_ch_name`, which the first-hand
    reading records as the four legacy renames **plus case fixes**. Story `#119` implemented the
    renames alone, and its fixture took the channel names from `DS-003`'s **card** - which spells
    them `Fp1` and `Fp2` - so nothing could see the gap. The dataset's `channels.tsv` spells them
    **`FP1` and `FP2`**, so on the real copy two channels reached no region and `band_powers`
    refused **all 1,260 epochs**.

    Both spellings are asserted here, and so is the card's own order, because the two lists differ
    in more than case and a reader meeting one of them should not have to wonder about the other.
    """
    assert REGIONS.normalised("FP1") == "Fp1"
    assert REGIONS.normalised("FP2") == "Fp2"
    assert REGIONS.region_of("FP1") == "frontal"
    assert REGIONS.region_of("FP2") == "frontal"
    assert REGIONS.coverage(DS003_CHANNELS).complete

    assert set(DS003_CHANNELS_AS_THE_CARD_LISTS_THEM) != set(DS003_CHANNELS)
    assert {name.casefold() for name in DS003_CHANNELS_AS_THE_CARD_LISTS_THEM} == {
        name.casefold() for name in DS003_CHANNELS
    }
    assert REGIONS.coverage(DS003_CHANNELS_AS_THE_CARD_LISTS_THEM).complete

    # The case fix is not a licence to accept anything: a name the map does not hold is still
    # refused, whatever its case, which is CA-13's second failure and is what keeps this narrow.
    assert REGIONS.region_of("oz") is None
    assert REGIONS.normalised("Oz") == "Oz"
    assert REGIONS.declared()["case"] == (
        "the referent's own spelling, matched without regard to case"
    )


def test_every_figure_of_the_real_montage_names_the_referents_spelling() -> None:
    """A `FP1` figure says `Fp1` where the referent would, and keeps `FP1` as what was recorded."""
    computed = montage()
    figure = computed.of_channel("FP1", "alpha")
    assert figure.where == "FP1"
    assert figure.mapped == "Fp1"
    assert figure.declared()["channel_as_the_referent_names_it"] == "Fp1"
    assert "FP1" in computed.of_region("frontal", "alpha").channels


def test_a_channel_in_no_region_is_refused_and_oz_is_the_instance() -> None:
    """`CA-13`'s second failure: `Oz` is in the alias table, in no region, and not in `DS-003`."""
    assert REGIONS.region_of("Oz") is None
    with_oz = tuple("Oz" if name == "O2" else name for name in DS003_CHANNELS)
    coverage = REGIONS.coverage(with_oz)
    assert coverage.unassigned == ("Oz",)
    assert coverage.declared_but_absent == ("O2",)
    assert not coverage.complete

    with pytest.raises(MontageError) as raised:
        montage(names=with_oz)
    reasons = "; ".join(raised.value.problems)
    assert "Oz belong to no region" in reasons
    assert "declares O2" in reasons


def test_a_montage_the_map_was_not_written_for_is_refused() -> None:
    """A three-channel montage is not a cheap fixture here: it is a dataset the map does not fit."""
    with pytest.raises(MontageError) as raised:
        montage(names=("Pz", "Fz", "Cz"))
    assert "does not record them" in "; ".join(raised.value.problems)


def test_a_channel_that_was_not_recorded_gets_no_figure() -> None:
    """An `InvariantError` since `#182`'s option C, 2026-12-31: no recording can ask for this.

    It was a `MontageError`, neither base, while whether a name that does not exist could be a
    statement about a *file* was open. Measured: the names this accessor is handed come from the
    spectrum's own coverage, and the one case that looked like a recording's doing is refused by
    `features._comparable` first. What the figure says is unchanged; what changed is who it is for.
    """
    with pytest.raises(InvariantError) as raised:
        montage().of_channel("Oz", "alpha")
    assert "no 'Oz'" in str(raised.value)


def test_a_sixth_region_is_refused() -> None:
    """Also an invariant since `#182`'s option C: `REGIONS` is `ROI_CHANNELS` verbatim (`RF-16`)."""
    with pytest.raises(InvariantError) as raised:
        REGIONS.region("midline")
    assert "five regions" in str(raised.value)


# --- CA-13's fourth failure: every figure names what it is of ----------------------------------


def test_every_per_channel_figure_names_its_channel() -> None:
    computed = montage()
    for figure in computed.per_channel:
        assert figure.scope is Scope.CHANNEL
        assert figure.where in DS003_CHANNELS
        declared = figure.declared()
        assert declared["channel"] == figure.where
        assert declared["channel_as_the_referent_names_it"] == REGIONS.normalised(figure.where)
        assert declared["unit"] == "V**2"
        assert declared["band"] == figure.band.name
    assert computed.of_channel("T3", "alpha").declared()["channel_as_the_referent_names_it"] == "T7"


def test_every_per_region_figure_names_its_region_and_the_channels_it_averaged() -> None:
    computed = montage()
    for figure in computed.per_region:
        assert figure.scope is Scope.REGION
        assert figure.is_region
        declared = figure.declared()
        assert declared["region"] == figure.where
        assert declared["channels_averaged"] == ", ".join(figure.channels)
        assert declared["aggregation"] == "the mean of these channels' band powers"
    temporal = computed.of_region("temporal", "theta")
    assert temporal.declared()["channels_averaged"] == "T3, T4, T5, T6"


def test_the_figures_say_what_integrated_them_and_over_which_interval() -> None:
    computed = montage()
    declared = computed.declared()
    assert declared["estimator"] == "Welch"
    assert declared["resolution_hz"] == "0.5"
    assert declared["per_channel_figures"] == "95"
    assert declared["per_region_figures"] == "25"
    assert declared["coverage"] == "19 of 19 assigned, none left over and none missing"
    assert declared["unit"] == "V**2"

    figure = computed.of_channel("Fz", "alpha").declared()
    assert figure["edges_hz"] == "[8, 13)"
    assert figure["integration"] == "trapezoidal over the half-open interval, numpy.trapezoid"
    assert BANDS.declared()["alpha"] == "[8, 13) Hz"
    assert "never the power of a mean" in REGIONS.declared()["aggregation"]


def test_the_constants_name_the_decisions_they_came_from() -> None:
    """A constant that cannot say whose decision it is is a configuration (`RF-5`'s shape)."""
    assert "Q-014" in BANDS.source
    assert "option D" in BANDS.source
    assert "RF-16" in REGIONS.source
    assert "option B3" in REGIONS.source
    assert "57ff65f5dcee6a16f12e944d68422c88c9c3188d1a923faa19902efd2ccf5757" in BANDS.source


# --- RF-1: from what PRD-002 emits, through its types ------------------------------------------


def test_the_figures_come_from_what_prd_002_emits() -> None:
    """`RF-1`: an `Epoch`, a `Reference` and a `Footing` in, and no path built on the way."""
    cut = cut_recording()
    from_epoch = band_powers(estimate_spectrum(cut.epochs[0]))
    assert from_epoch.spectrum.n_samples == EPOCH_SAMPLES
    assert len(from_epoch.per_channel) == 95
    assert "trial 1 of sub-001" in str(from_epoch)

    from_footing = band_powers(estimate_spectrum(footing_of(cut.reference)))
    assert from_footing.coverage.complete
    assert from_footing.of_channel("Fz", "alpha").power_v2 == pytest.approx(
        from_epoch.of_channel("Fz", "alpha").power_v2, rel=1e-6
    )


# --- the scope boundary, asserted rather than promised -----------------------------------------


def test_this_module_reads_no_response_table_no_footing_and_no_threshold() -> None:
    """*The figure is carried here and the table is read elsewhere.*

    **Renamed and re-reasoned 2026-12-27 by story `#120`, deliberately and not quietly**, which is
    what `#117` asked of whoever moved one of these boundaries. Story `#119` wrote this assertion to
    say *this module carries no attenuation*; `RF-3` is now discharged and every figure carries one,
    so what the same assertion means has narrowed: `MEASURED_RESPONSE` is read in `attenuation.py`
    and **nowhere else**, this module calls `attenuations_for` and carries the result, and the
    dependency runs one way. **Not one name was dropped from the list below.**

    `RF-17`'s footing is still `#121`, `RF-11`'s provenance list is still `#122`, and `REJECTION` is
    still `#118`'s - which also means none of the rule's numbers is written a second time here,
    since the rule is not read here at all. A story that quietly does the next story's work is a
    scope change made in code, which `CLAUDE.md` reserves to the owner.
    """
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    names = {
        node.id if isinstance(node, ast.Name) else node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Name | ast.Attribute)
    }
    forbidden = {
        "MEASURED_RESPONSE",
        "REJECTION",
        "judge_epoch",
        "judge_reference",
        "screen",
        "footing_of",
        "log10",
        "welch",
    }
    assert names & forbidden == set(), (
        f"this module reaches into another story: {names & forbidden}"
    )

    imported = {
        alias.name.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    } | {
        (node.module or "").split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
    }
    assert "scipy" not in imported, "the integral is numpy's; scipy is called from spectra.py alone"
    assert "numpy" in imported


# --- RF-3 and CA-1: every figure carries its band's attenuation, at both edges -----------------


def test_every_one_of_the_hundred_and_twenty_figures_carries_its_own_bands_attenuation() -> None:
    """`CA-1`, over the whole output: 95 per-channel figures and 25 per-region ones, no exception.

    The figures are the ones `tests/test_attenuation.py` writes out against the measurement; what
    is asserted here is that each figure's pair is **its own band's**, at that band's own two
    edges, and that a clean band is in the set rather than left out of it.
    """
    computed = montage()
    assert len(computed.per_channel) + len(computed.per_region) == 120
    for figure in (*computed.per_channel, *computed.per_region):
        pair = figure.attenuation
        assert pair.band == figure.band.name
        assert (pair.lower.frequency_hz, pair.upper.frequency_hz) == figure.band.edges_hz
        assert pair.parameters is DS003_FILTER
    assert {name: pair.band for name, pair in computed.attenuations.items()} == {
        name: name for name in EXPECTED_EDGES
    }
    assert computed.of_channel("Fz", "alpha").attenuation.is_clean
    assert not computed.of_channel("Fz", "delta").attenuation.is_clean


def test_a_figure_without_its_attenuation_cannot_be_constructed_at_all() -> None:
    """`CA-1` by construction: the field has no default, so there is nothing to forget.

    `Q-014`'s option D beat option C because the caveat *travels with the feature* instead of
    depending on somebody writing it down. A field with a default would put that dependence back in
    one line, so the absence of the default is what this test is about.
    """
    field = BandPower.__dataclass_fields__["attenuation"]
    assert field.default is MISSING
    assert field.default_factory is MISSING

    figure = montage().of_channel("Fz", "delta")
    assert isinstance(figure.attenuation, BandAttenuation)
    with pytest.raises(TypeError, match="attenuation"):
        BandPower(  # type: ignore[call-arg]
            band=BANDS.band("delta"),
            scope=Scope.CHANNEL,
            where="Fz",
            mapped="Fz",
            channels=("Fz",),
            power_v2=1.0,
            bins=6,
            estimator="Welch",
            source="a test",
        )


def test_the_figure_states_both_edges_and_writes_a_clean_bands_zero_out() -> None:
    """Both edges in the figure's own words, and `alpha`'s two zeros among them."""
    computed = montage()
    delta = computed.of_channel("Fz", "delta").declared()
    assert delta["attenuation_lower_edge"].startswith("99.98% attenuated at 1 Hz")
    assert delta["attenuation_upper_edge"].startswith("1.21% attenuated at 4 Hz")
    assert "zero-phase" in delta["attenuation_measured_under"]
    assert "Q-014" in delta["attenuation_source"]

    alpha = computed.of_channel("Fz", "alpha").declared()
    assert alpha["attenuation_lower_edge"].startswith("0.00% attenuated at 8 Hz")
    assert alpha["attenuation_upper_edge"].startswith("0.00% attenuated at 13 Hz")
    assert set(alpha) == set(delta)

    spoken = str(computed.of_channel("Fz", "highbeta"))
    assert "18.28% attenuated at 30 Hz" in spoken
    assert "75.00% at 40 Hz" in spoken

    assert computed.declared()["attenuation"].startswith(
        "delta: 99.98% attenuated at 1 Hz and 1.21% at 4 Hz"
    )
    assert (
        "alpha: 0.00% attenuated at 8 Hz and 0.00% at 13 Hz" in computed.declared()["attenuation"]
    )


# --- RF-5: the filter arrives with the samples, and no caller passes one -----------------------


def test_the_filter_reaches_the_figure_through_the_samples_and_not_an_argument() -> None:
    """`RF-5`: `band_powers` takes one argument, and it is a spectrum.

    The parameters come off `Provenance`, which `epoch_recording` fills from the `FilteredSamples`
    it was handed - so the chain from *what was applied* to *what the figure says* has no step a
    caller chooses. `cut_recording` is the fixture where MNE really filters, which is why the
    assertion is made over its output and not only over a hand-built epoch.
    """
    assert tuple(inspect.signature(band_powers).parameters) == ("spectrum",)
    cut = cut_recording()
    spectrum = estimate_spectrum(cut.epochs[0])
    assert spectrum.filter_parameters == DS003_FILTER
    assert spectrum.declared()["filter"] == str(DS003_FILTER)
    assert band_powers(spectrum).of_channel("Fz", "alpha").attenuation.parameters == DS003_FILTER


def test_a_spectrum_whose_samples_declare_no_filter_yields_no_figure_at_all() -> None:
    """The first mutation seen to fail: a figure with no attenuation.

    The refusal is `RF-5`'s own - there is no measured response for an unfiltered signal and
    inventing one is what `RF-3` prevents - and **not** `RF-12`'s wider refusal list, which is still
    story `#122`'s. It happens before a single figure exists, so there is no partial output to
    inspect: 120 figures or none.
    """
    with pytest.raises(AttenuationError) as raised:
        montage(filter_parameters=None)
    assert "declare no filter" in str(raised.value)
    assert "unfiltered and not unknown" in str(raised.value)


def test_a_figure_from_a_filter_nobody_measured_is_refused() -> None:
    """A caller cannot reach a flattering number by declaring a filter of its own."""
    with pytest.raises(AttenuationError) as raised:
        montage(filter_parameters=replace(DS003_FILTER, low_pass_hz=45.0, source="not measured"))
    assert "nobody has measured" in str(raised.value)


def test_a_single_pass_figure_carries_the_single_pass_column() -> None:
    """The caveat follows the filter that produced the samples, phase included."""
    single = replace(DS003_FILTER, phase=Phase.SINGLE_PASS, source="one pass, for the contrast")
    computed = montage(filter_parameters=single)
    highbeta = computed.of_channel("Fz", "highbeta").attenuation
    assert highbeta.upper.power_surviving == 0.50
    assert highbeta.upper.phase is Phase.SINGLE_PASS
    assert montage().of_channel("Fz", "highbeta").attenuation.upper.power_surviving == 0.25
