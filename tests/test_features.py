"""The feature against the participant's own rest: `log10(power / footing)`. Story #121.

Requirements `RF-17`, `RF-9` and `RF-10`; criteria `CA-14` - all five of its failures - and `CA-6`,
whose refusal `PRD-002`'s `CA-5` asserted with nothing behind it to compute and which this file
asserts with something.

**The ratio is known by construction.** The signal is a tone at 10 Hz, on a bin of the 0.5 Hz grid
`WELCH` fixes and inside `alpha`, where `MEASURED_RESPONSE` records `RF-7`'s filter as passing
`1.0000` of the power. A tone of amplitude `a` carries variance `a**2 / 2`, so a footing at `a` and
an epoch at `2a` put a **ratio of exactly 4** in that band whatever the window length - and
`log10(4) = 0.6020599913...` is what the operator must return. Every amplitude here is in **volts**
at EEG scale (`1e-5` V is 10 µV), because `rejection.judge_reference` measures the footing's RMS in
microvolts and a 1 V tone fails `RF-14` at 707,106 µV.

**Zero at rest is asserted with a tolerance and the tolerance has a reason.** Equal amplitudes on
both sides give `-7.2e-16` and not bit-zero, because the epoch's band power is an average of **5**
Welch segments and the footing's of **59**: the two sides are two estimates of the same quantity and
`RF-17`'s asymmetry is visible in the sixteenth decimal place of a noiseless sinusoid. That is the
caveat this operator carries, met in the one place a test could have hidden it behind `== 0.0`.

**What is deliberately not tested here, because the module does not do it**: `RF-12`'s wider refusal
list and `RF-13`'s caveat table, which are story `#122`'s; `Q-007`'s rejection of epochs, which is
`tests/test_rejection.py`'s; and the attenuation figures themselves, which
`tests/test_attenuation.py` writes out independently. What is asserted here about the attenuation is
only that **both sides of the ratio carry the same one**, which is `RF-17`'s cancellation argument.

**`CA-9` is not re-walked here.** The owner met it on 2026-12-27 against the real copy and
`PRD-003` §9 records it; this suite is synthetic by `RNF-5` and `data/raw/` is absent from this
worktree. No feature in this file was computed from a recording.
"""

from __future__ import annotations

import ast
import inspect
import math
from dataclasses import MISSING, replace
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from neuroprofile.data.events import Dropouts
from neuroprofile.signal.attenuation import BandAttenuation, attenuations_for
from neuroprofile.signal.bands import BANDS, BandError, BandPowers, band_powers
from neuroprofile.signal.features import (
    CLAIM,
    OPERATOR,
    Feature,
    FeatureError,
    Features,
    FootingPowers,
    Unit,
    features_of,
    footing_powers_of,
)
from neuroprofile.signal.filters import DS003_FILTER, FilterParameters, Phase
from neuroprofile.signal.normalisation import (
    ADMISSIBLE_MARKER,
    Footing,
    NormalisationError,
    footing_of,
)
from neuroprofile.signal.rejection import FootingVerdict, judge_reference
from neuroprofile.signal.spectra import WELCH, estimate_spectrum
from neuroprofile.signal.windows import (
    DroppedSamples,
    Epoch,
    Epochs,
    Provenance,
    Reference,
    SampleSpan,
)
from neuroprofile.validation import Normalisation, normalisation_violations

SOURCE = Path(inspect.getsourcefile(features_of) or "").resolve()
SIGNAL = SOURCE.parent

RATE_HZ = 250.0
EPOCH_SAMPLES = 1_500
FOOTING_SAMPLES = 15_000
EVENTS = "sub-001_task-arithmetic_events.tsv"
RECORDING = "sub-001_task-arithmetic_eeg.vhdr"

# DS-003's 19 EEG channel names as its own channels.tsv spells and orders them - the tuple story
# #120's CA-9 walk corrected on 2026-12-27, copied from tests/test_bands.py rather than from the
# dataset card, which spells two of them `Fp1` and `Fp2` and was the blind spot that let all 1,260
# epochs be refused on the real copy with the suite green.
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

TONE_HZ = 10.0
"""Inside `alpha`, on a bin of the 0.5 Hz grid, and measured at `1.0000` through `RF-7`'s filter."""

REST_V = 1.0e-5
"""10 µV, which is EEG scale: a footing at this amplitude is 7.07 µV RMS against `RF-14`'s 100."""

# The segment counts RF-15's nperseg expression fixes at 250 Hz, written out here so that the
# assertion compares two statements of a number. Not read from the module: WELCH.segments_in is
# tests/test_spectra.py's subject and this file's job is that the figures reach the feature.
EPOCH_SEGMENTS = 5
FOOTING_SEGMENTS = 59

LOG10_OF_FOUR = 0.6020599913279624
"""`log10(4)`, which is what an epoch at twice the footing's amplitude must give in `alpha`."""


def tone(
    amplitude_v: float, n_samples: int, *, frequency_hz: float = TONE_HZ, rate_hz: float = RATE_HZ
) -> NDArray[np.float64]:
    """The same exact tone on all 19 channels: noiseless, with variance `a**2 / 2`."""
    t = np.arange(n_samples, dtype=np.float64) / rate_hz
    row = amplitude_v * np.sin(2.0 * np.pi * frequency_hz * t)
    return np.asarray(np.vstack([row for _ in DS003_CHANNELS]), dtype=np.float64)


def provenance(
    *,
    participant: str = "sub-001",
    names: tuple[str, ...] = DS003_CHANNELS,
    rate_hz: float = RATE_HZ,
    filter_parameters: FilterParameters | None = DS003_FILTER,
) -> Provenance:
    """Declares `RF-7`'s filter, because since `#120` a figure without one cannot be built.

    The tones are **not** actually filtered, deliberately and for `tests/test_bands.py`'s reason:
    what is under test here is the operator, so the signal stays exact and a ratio stays assertable
    against `a**2 / 2`. The filter's effect at 10 Hz is measured in `tests/test_filtering.py`, where
    it is the subject, and it is `1.0000`.
    """
    return Provenance(
        participant=participant,
        recording=RECORDING,
        dataset="DS-003",
        dataset_version="v1.1.0",
        trials_source=EVENTS,
        sampling_frequency_hz=rate_hz,
        channel_names=names,
        channel_units=tuple("V" for _ in names),
        filter_parameters=filter_parameters,
    )


def span_of(n_samples: int, rate_hz: float = RATE_HZ) -> SampleSpan:
    return SampleSpan(
        start=0,
        stop=n_samples,
        sampling_frequency_hz=rate_hz,
        requested_start_s=0.0,
        requested_end_s=n_samples / rate_hz,
    )


def no_dropouts(n_samples: int) -> DroppedSamples:
    return DroppedSamples(
        samples=0, annotations=0, straddling=0, lines=(), window_samples=n_samples
    )


def epoch_at(
    amplitude_v: float,
    *,
    participant: str = "sub-001",
    names: tuple[str, ...] = DS003_CHANNELS,
    rate_hz: float = RATE_HZ,
    filter_parameters: FilterParameters | None = DS003_FILTER,
    frequency_hz: float = TONE_HZ,
) -> Epoch:
    """One labelled 1,500-sample epoch carrying a tone of this amplitude."""
    data = tone(amplitude_v, EPOCH_SAMPLES, frequency_hz=frequency_hz, rate_hz=rate_hz)
    return Epoch(
        trial=1,
        band="3.4-4.1",
        is_tutorial=False,
        block="main",
        span=span_of(EPOCH_SAMPLES, rate_hz),
        data=data,
        provenance=provenance(
            participant=participant,
            names=names,
            rate_hz=rate_hz,
            filter_parameters=filter_parameters,
        ),
        dropped=no_dropouts(EPOCH_SAMPLES),
    )


def reference_at(
    amplitude_v: float,
    *,
    marker: str = ADMISSIBLE_MARKER,
    participant: str = "sub-001",
    names: tuple[str, ...] = DS003_CHANNELS,
    rate_hz: float = RATE_HZ,
    filter_parameters: FilterParameters | None = DS003_FILTER,
    n_samples: int = FOOTING_SAMPLES,
) -> Reference:
    """The 60 s fixation window `Q-011` fixed and `Q-012` chose, at 250 Hz: 15,000 samples."""
    return Reference(
        marker=marker,
        span=span_of(n_samples, rate_hz),
        data=tone(amplitude_v, n_samples, rate_hz=rate_hz),
        provenance=provenance(
            participant=participant,
            names=names,
            rate_hz=rate_hz,
            filter_parameters=filter_parameters,
        ),
        dropped=no_dropouts(n_samples),
    )


def footing_at(amplitude_v: float = REST_V, **kwargs: object) -> Footing:
    """The footing through the **named** path, which is the only one `RF-9` admits."""
    return footing_of(reference_at(amplitude_v, **kwargs))  # type: ignore[arg-type]


def verdict_for(footing: Footing) -> FootingVerdict:
    """What `rejection.screen` hands over: the footing and `RF-14`'s judgement of it."""
    return FootingVerdict(footing=footing, judgement=judge_reference(footing))


def rest_at(amplitude_v: float = REST_V, **kwargs: object) -> FootingPowers:
    """One participant's rest as band power, through the only constructor that matters."""
    return footing_powers_of(verdict_for(footing_at(amplitude_v, **kwargs)))


def powers_at(amplitude_v: float, **kwargs: object) -> BandPowers:
    """One epoch's 120 band-power figures."""
    return band_powers(estimate_spectrum(epoch_at(amplitude_v, **kwargs)))  # type: ignore[arg-type]


def features_at(epoch_v: float, footing_v: float = REST_V, **kwargs: object) -> Features:
    """The whole named chain, end to end, on two tones whose ratio is known."""
    return features_of(powers_at(epoch_v, **kwargs), rest_at(footing_v))


# --- RF-17: the operator itself, on a ratio known by construction -------------------------------


def test_the_feature_is_the_base_ten_logarithm_of_the_ratio_of_the_two_band_powers() -> None:
    """`RF-17` and `CA-14`'s first failure, from the positive side: the figure is the logarithm.

    The ratio is 4 by construction - a tone at `2a` over a tone at `a`, variance `a**2 / 2` on both
    sides - so the figure is `log10(4)`. It is asserted twice: against the constant written at the
    top of this file, and against the pair the feature carries, so a wrong pair and a wrong figure
    would have to agree.
    """
    feature = features_at(2.0 * REST_V).of_channel("Fz", "alpha")

    assert feature.log10_ratio == pytest.approx(LOG10_OF_FOUR, abs=1e-12)
    assert feature.log10_ratio == pytest.approx(
        math.log10(feature.epoch_power.power_v2 / feature.footing_power.power_v2), abs=0.0
    )
    assert feature.epoch_power.power_v2 / feature.footing_power.power_v2 == pytest.approx(
        4.0, rel=1e-9
    )
    assert feature.band.name == "alpha"
    assert feature.where == "Fz"


def test_a_feature_is_zero_when_the_epoch_matches_its_own_rest_and_why_it_is_not_bit_zero() -> None:
    """Zero at rest - and the residual is `RF-17`'s asymmetry showing itself.

    Equal amplitudes on both sides are the **same quantity** and the figure is zero to twelve
    decimal places. It is not bit-zero, and the reason is the thing this operator does not fix: the
    epoch's band power averages 5 Welch segments and the footing's 59, so they are two estimates of
    that quantity and not one number twice. Asserting `== 0.0` here would have hidden the caveat in
    the one place a test can.
    """
    feature = features_at(REST_V).of_channel("Fz", "alpha")

    assert feature.log10_ratio == pytest.approx(0.0, abs=1e-12)
    assert feature.log10_ratio != 0.0
    assert abs(feature.log10_ratio) < 1e-14
    assert feature.segments.epoch_segments == EPOCH_SEGMENTS
    assert feature.segments.footing_segments == FOOTING_SEGMENTS


def test_doubling_and_halving_sit_the_same_distance_from_rest_and_a_plain_ratio_does_not() -> None:
    """`RF-17`'s third reason, measured: the logarithm is symmetric and the ratio is not.

    This is why a plain ratio was discarded in §8 C: 2 and 0.5 are not the same distance from 1.
    Both figures are written out so that the comparison reads as the comparison it is.
    """
    louder = features_at(2.0 * REST_V).of_channel("Fz", "alpha").log10_ratio
    quieter = features_at(0.5 * REST_V).of_channel("Fz", "alpha").log10_ratio

    assert louder == pytest.approx(+LOG10_OF_FOUR, abs=1e-12)
    assert quieter == pytest.approx(-LOG10_OF_FOUR, abs=1e-12)
    assert louder == pytest.approx(-quieter, abs=1e-12)

    # The plain ratio, computed here and not by the module: 4 is 3 away from rest and 0.25 is 0.75
    # the other way, which is the asymmetry the logarithm removes.
    assert abs(4.0 - 1.0) == pytest.approx(3.0)
    assert abs(0.25 - 1.0) == pytest.approx(0.75)
    assert abs(4.0 - 1.0) != pytest.approx(abs(0.25 - 1.0))


def test_ten_times_the_figure_is_the_same_figure_in_decibels() -> None:
    """`RF-17`'s unit sentence, and the factor of ten that makes it true of a **power** ratio."""
    feature = features_at(2.0 * REST_V).of_channel("Fz", "alpha")

    assert OPERATOR.decibel_factor == 10.0
    assert OPERATOR.base == 10.0
    assert feature.in_unit(Unit.DECIBELS).value == pytest.approx(
        10.0 * feature.log10_ratio, abs=0.0
    )
    assert feature.in_unit(Unit.DECIBELS).value == pytest.approx(10.0 * LOG10_OF_FOUR, abs=1e-11)
    assert feature.in_unit(Unit.LOG10_RATIO).value == feature.log10_ratio


def test_the_operator_is_a_constant_and_not_an_argument_any_caller_passes() -> None:
    """`WELCH`'s, `REJECTION`'s and `BANDS`' arrangement: a decision with its closure's name on it.

    `CA-14`'s first failure is a difference, a plain ratio or a z-score **instead of** the
    logarithm, and the cheapest way to keep that from arriving is to have no keyword for it.
    """
    assert tuple(inspect.signature(features_of).parameters) == ("powers", "footing")
    assert tuple(inspect.signature(footing_powers_of).parameters) == ("verdict",)
    assert "section 8 C" in OPERATOR.source
    assert "option C3" in OPERATOR.source
    assert OPERATOR.unit is Unit.LOG10_RATIO

    features = features_at(2.0 * REST_V)
    assert features.operator is OPERATOR
    assert all(feature.operator is OPERATOR for feature in features.per_channel)


# --- CA-14's first failure: not a difference, not a plain ratio, not a z-score -------------------


def test_the_feature_is_none_of_the_three_operators_section_eight_c_discarded() -> None:
    """`CA-14`'s first failure, with all four numbers written out side by side.

    The three alternatives are computed **here**, from the pair the feature carries, because what
    the criterion asks is that the feature not *be* one of them. The mutation seen to fail before
    merge was the first of these substituted into the module; its output is in the logbook entry.
    """
    feature = features_at(2.0 * REST_V).of_channel("Fz", "alpha")
    epoch_v2 = feature.epoch_power.power_v2
    footing_v2 = feature.footing_power.power_v2

    difference = epoch_v2 - footing_v2
    plain_ratio = epoch_v2 / footing_v2
    # The z-score §8 C discarded: over the footing's own Welch segments, which touches no label and
    # is therefore *not* the z-score Q-012 deferred. Standing in for it here with the pair's own
    # spread, which is enough to show the feature is not it.
    spread = float(np.std([epoch_v2, footing_v2]))
    z_score = (epoch_v2 - footing_v2) / spread

    assert feature.log10_ratio == pytest.approx(LOG10_OF_FOUR, abs=1e-12)
    assert feature.log10_ratio != pytest.approx(difference, abs=1e-9)
    assert feature.log10_ratio != pytest.approx(plain_ratio, abs=1e-9)
    assert feature.log10_ratio != pytest.approx(z_score, abs=1e-9)
    # And the three are not each other either, so the assertion above is not vacuous.
    assert {round(difference, 12), round(plain_ratio, 12), round(z_score, 12)} != {
        round(feature.log10_ratio, 12)
    }


def test_no_field_of_a_feature_holds_a_difference_a_ratio_or_a_z_score() -> None:
    """The same criterion by construction: there is no second figure to report by accident.

    `#120` asserted the absence of a scalar summarising `BandAttenuation`'s pair over the dataclass
    fields; this is the same assertion for the same reason. The subtraction exists, but only through
    `reconstruction()`, which names itself as a rebuild of the referent's operator.
    """
    fields = set(Feature.__dataclass_fields__)
    assert fields == {
        "epoch_power",
        "footing_power",
        "log10_ratio",
        "segments",
        "basis",
        "operator",
        "source",
    }
    for forbidden in ("difference", "ratio", "z_score", "zscore", "delta", "decibels", "db"):
        assert not any(forbidden == name for name in fields)


# --- CA-14's second failure: the pair travels, and neither half has a default --------------------


def test_every_feature_carries_both_band_powers_and_neither_has_a_default() -> None:
    """`CA-14`'s second failure, by construction: a feature cannot be built with one of the two.

    Without the pair the referent's subtraction is not reconstructible and the comparison with the
    published 0.269 is gone, which is why `RF-11` was amended on 2026-12-24 to carry the footing's
    **value** and not only which window it came from.
    """
    for name in ("epoch_power", "footing_power"):
        field = Feature.__dataclass_fields__[name]
        assert field.default is MISSING
        assert field.default_factory is MISSING

    features = features_at(2.0 * REST_V)
    assert features.n_features == 120
    for feature in (*features.per_channel, *features.per_region):
        assert feature.epoch_power.power_v2 > 0.0
        assert feature.footing_power.power_v2 > 0.0
        stated = feature.declared()
        assert stated["epoch_power_v2"] == f"{feature.epoch_power.power_v2:.9g}"
        assert stated["footing_power_v2"] == f"{feature.footing_power.power_v2:.9g}"
        assert stated["pair_unit"] == "V**2"

    with pytest.raises(TypeError, match="footing_power"):
        Feature(  # type: ignore[call-arg]
            epoch_power=features.per_channel[0].epoch_power,
            log10_ratio=0.0,
            segments=features.segments,
            basis="a test",
            operator=OPERATOR,
            source="a test",
        )


def test_the_pair_reconstructs_the_referents_subtraction_exactly() -> None:
    """`RF-17`'s *nothing is lost*, and the sentence a table comparing with 0.269 has to carry."""
    feature = features_at(2.0 * REST_V).of_channel("Fz", "alpha")
    rebuilt = feature.reconstruction()

    assert rebuilt.difference_v2 == (feature.epoch_power.power_v2 - feature.footing_power.power_v2)
    assert rebuilt.ratio == feature.epoch_power.power_v2 / feature.footing_power.power_v2
    assert rebuilt.epoch_power_v2 == feature.epoch_power.power_v2
    assert rebuilt.footing_power_v2 == feature.footing_power.power_v2
    assert "0.269" in rebuilt.stated()
    assert "not a feature of this pipeline" in rebuilt.stated()
    assert "reconstructed exactly" in feature.declared()["reconstruction"]


# --- CA-14's third failure: a zero footing is refused, not written as 0, inf or "n/a" ------------


def test_a_zero_footing_yields_no_feature_at_all() -> None:
    """`CA-14`'s third failure and `RF-17`'s own refusal, on the degenerate footing.

    A footing of all zeros passes `RF-14` - its RMS is 0 µV and nothing is dropped - and integrates
    to **exactly** zero in every band, which is the only way to reach this on `RF-2`'s five bands
    over the 0.5 Hz grid: `delta`, the narrowest, holds six bins, so no band is ever empty. Nothing
    is emitted, not 120 figures with one of them spoiled: the refusal is before the set exists.
    """
    rest = rest_at(0.0)
    assert rest.powers.of_channel("Fz", "alpha").power_v2 == 0.0

    with pytest.raises(FeatureError) as raised:
        features_of(powers_at(REST_V), rest)

    message = str(raised.value)
    assert "is zero" in message
    assert "refused with its reason" in message
    assert "120 features or none" in message
    assert "inf" in message and '"n/a"' in message
    assert "0.5 Hz grid" in message


def test_the_refusal_of_a_zero_footing_is_not_a_figure_wearing_a_placeholder() -> None:
    """The point of the refusal: no `0`, no `inf` and no string reaches a caller.

    Asserted as the absence of a return value rather than as the content of one, because what
    `RF-17` forbids is a plausible-looking figure and the only way to not have one is to not have
    one.
    """
    rest = rest_at(0.0)
    with pytest.raises(FeatureError):
        features_of(powers_at(REST_V), rest)

    # And the arithmetic the refusal stands in front of, so that what it prevents is visible.
    with pytest.raises(ZeroDivisionError):
        OPERATOR.applied_to(1.0e-10, 0.0)


def test_a_zero_epoch_is_refused_the_same_way_and_the_decision_is_this_storys() -> None:
    """The mirror of `RF-17`'s zero, on the numerator's side.

    The requirement names the **divisor**'s zero, because that is the one that makes the ratio
    undefined by division. `log10(0 / x)` is undefined too, and the alternative to refusing it was
    a bare `math domain error` with no reason attached - so it is refused with one. **A decision
    this story took for itself**, named in its pull request, and it widens nothing: an epoch of all
    zeros produced no reportable figure before either.
    """
    with pytest.raises(FeatureError) as raised:
        features_of(powers_at(0.0), rest_at())
    assert "the epoch's band power" in str(raised.value)
    assert "numerator's side" in str(raised.value)
    assert "-inf" in str(raised.value)

    # The arithmetic the refusal stands in front of, so that what it prevents is visible.
    with pytest.raises(ValueError, match="math domain error"):
        OPERATOR.applied_to(0.0, 1.0e-10)


# --- CA-14's fourth failure: a figure in dB says it is in dB ------------------------------------


def test_a_figure_in_decibels_cannot_be_spoken_without_its_unit() -> None:
    """`CA-14`'s fourth failure. There is no bare decibel accessor to drop the unit from.

    `log10_ratio` is a bare float and names its own unit; the decibel figure comes out of `in_unit`
    inside a `Stated`, which carries the unit, and `declared()` spells both. A table that is in dB
    and does not say so would have to go out of its way.
    """
    feature = features_at(2.0 * REST_V).of_channel("Fz", "alpha")

    in_db = feature.in_unit(Unit.DECIBELS)
    assert in_db.unit is Unit.DECIBELS
    assert str(in_db).endswith("dB")
    assert "dB" in in_db.stated()

    in_log = feature.in_unit(Unit.LOG10_RATIO)
    assert in_log.unit is Unit.LOG10_RATIO
    assert "log10(power / footing)" in in_log.stated()

    stated = feature.declared()
    assert stated["feature_unit"] == "log10(power / footing)"
    assert stated["feature_in_decibels"].endswith("dB")
    assert "dB" in stated["decibels"]
    assert "dB" in str(feature)
    assert "log10(power / footing)" in str(feature)

    assert not hasattr(feature, "decibels")
    assert not any(name in {"decibels", "db"} for name in Feature.__dataclass_fields__)


def test_both_units_name_themselves_and_are_the_same_figure() -> None:
    """Two units and no third, each one a word a table can print."""
    assert sorted(unit.value for unit in Unit) == ["dB", "log10(power / footing)"]
    feature = features_at(2.0 * REST_V).of_region("frontal", "alpha")
    assert feature.in_unit(Unit.DECIBELS).value == pytest.approx(
        OPERATOR.in_decibels(feature.in_unit(Unit.LOG10_RATIO).value), abs=0.0
    )


# --- CA-14's fifth failure: the 5-against-59 caveat travels with the figure ----------------------


def test_the_segment_asymmetry_is_five_against_fifty_nine_and_is_read_off_the_two_spectra() -> None:
    """`CA-14`'s fifth failure. The two counts are properties of the arrays, never typed in.

    5 and 59 are what `RF-15`'s `nperseg` expression gives at 250 Hz for 1,500 and 15,000 samples -
    `min` binds on the short segment, so both sides land on 500 samples and the same 0.5 Hz grid,
    and what differs is how many of those segments were averaged.
    """
    features = features_at(2.0 * REST_V)

    assert features.segments.epoch_segments == EPOCH_SEGMENTS
    assert features.segments.footing_segments == FOOTING_SEGMENTS
    assert features.segments.is_asymmetric
    assert features.segments.noisier_side == "the numerator (the epoch)"

    assert WELCH.segments_in(EPOCH_SAMPLES, 500) == EPOCH_SEGMENTS
    assert WELCH.segments_in(FOOTING_SAMPLES, 500) == FOOTING_SEGMENTS

    for feature in (*features.per_channel, *features.per_region):
        assert feature.segments is features.segments
        stated = feature.declared()
        assert stated["epoch_segments"] == "5"
        assert stated["footing_segments"] == "59"
        assert "biased and not merely noisy" in stated["segment_asymmetry"]
    assert "5 segment(s) against 59" in str(features)


def test_sub_003s_truncated_footing_carries_fifty_eight_and_not_the_written_down_fifty_nine() -> (
    None
):
    """The counts are measured, which is why the truncated window reads differently.

    `RF-10` of `PRD-002` truncates `sub-003`'s reference where it would share a sample with a
    labelled trial, leaving 14,999 - and the asymmetry it carries is 5 against **58**. A module that
    had written 59 down would report the wrong caveat for that participant and nothing would fail.
    """
    rest = rest_at(n_samples=14_999)
    features = features_of(powers_at(REST_V), rest)

    assert features.segments.footing_segments == 58
    assert features.segments.epoch_segments == EPOCH_SEGMENTS
    assert "5 segment(s) against 58" in str(features)


def test_no_segment_count_is_written_into_the_module() -> None:
    """The counts above are measured; a literal 5 or 59 in the module would be the invented kind."""
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    literals = {
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, int | float)
    }
    assert 59 not in literals
    assert 58 not in literals
    assert 1_500 not in literals
    assert 15_000 not in literals


# --- RF-9 and CA-6: the footing is the fixation window and nothing else -------------------------


def test_a_footing_over_labelled_trials_is_refused_before_a_feature_exists() -> None:
    """`CA-6`'s first half, on the named path: `footing_of` refuses and nothing downstream runs.

    Story `#63` built this refusal with nothing behind it to compute; this is the first thing to
    stand in front of it. The refusal names `Q-012` so that whoever meets it reads that the option
    is **deferred** rather than disliked.
    """
    epoch = epoch_at(REST_V)
    epochs = Epochs(
        epochs=(epoch,),
        reference=reference_at(REST_V),
        provenance=epoch.provenance,
        recording_dropouts=Dropouts(source=EVENTS, items=()),
    )

    for inadmissible in (epoch, epochs, (epoch,)):
        with pytest.raises(NormalisationError) as raised:
            footing_of(inadmissible)
        assert "may not be fitted on" in str(raised.value)
        assert "Q-012" in str(raised.value)


def test_a_footing_whose_declaration_names_labelled_trials_is_refused_by_the_checker() -> None:
    """`CA-6`'s first half again, from the declaration side, which never touches an array.

    The two halves `#63` built cross here: `Footing.as_declared()` builds the declaration and
    `validation.normalisation_violations` judges it. The mutation is a footing that declares four
    labelled trials - seen to fail before merge - and the point is that `footing_powers_of` asks the
    checker rather than trusting the type.
    """
    assert normalisation_violations(footing_at().as_declared(), claim=CLAIM) == []

    faulted = normalisation_violations(
        Normalisation(marker=ADMISSIBLE_MARKER, labelled_trials=4), claim=CLAIM
    )
    assert faulted
    assert "labelled trial(s)" in faulted[0]

    class FootingDeclaringLabelledTrials(Footing):
        """A footing that lies about what it was fitted on, which the type cannot stop."""

        __slots__ = ()

        def as_declared(self) -> Normalisation:
            return Normalisation(marker=self.marker, labelled_trials=4, per_participant=True)

    honest = footing_at()
    lying = FootingDeclaringLabelledTrials(
        participant=honest.participant,
        marker=honest.marker,
        span=honest.span,
        data=honest.data,
        channel_names=honest.channel_names,
        channel_units=honest.channel_units,
        provenance=honest.provenance,
        dropped=honest.dropped,
    )
    with pytest.raises(FeatureError) as raised:
        footing_powers_of(verdict_for(lying))
    assert "labelled trial(s)" in str(raised.value)
    assert "class distribution" in str(raised.value)


def test_a_footing_from_any_other_window_is_refused() -> None:
    """`CA-6`'s second half: a feature normalised against anything but the fixation window fails.

    The window refused here is the **referent's own** - `[first started_arithmetic - 60 s, that
    onset)` - which `Q-012` ruled out on a measurement: it reaches 40.25-58.28 s into the tutorial
    block in 18 of 18 participants, so a feature against it is a delta against task and not against
    rest. `footing_of` refuses to build it; this asserts that one built by hand gets no further.
    """
    with pytest.raises(NormalisationError) as refused:
        footing_at(marker="started_arithmetic")
    assert "started_arithmetic" in str(refused.value)

    by_hand = replace(footing_at(), marker="started_arithmetic")
    with pytest.raises(FeatureError) as raised:
        footing_powers_of(verdict_for(by_hand))
    assert "not from 'started_tutorial_artihmetic'" in str(raised.value)
    assert "RF-9" in str(raised.value)
    assert "CA-6" in str(raised.value)

    # **Two locks on the same door, and the second one is not this module's.** The declaration
    # checker faults the marker as well, so removing the check above still refuses - seen by
    # mutation before merge and recorded in the logbook entry. What the check above adds is this
    # layer's own words, RF-9 and CA-6 by name; what the checker adds is that the refusal survives
    # somebody deleting them.
    faulted = normalisation_violations(by_hand.as_declared(), claim=CLAIM)
    assert faulted
    assert "started_arithmetic" in faulted[0]
    assert "carries no condition" in faulted[0]


def test_the_claim_the_rule_is_judged_under_is_not_an_argument() -> None:
    """`Q-016` is open, so which claim the rule reaches is not a caller's choice.

    `C-1` is the protocol's label and `"unseen-participant"` is the checker's key for the same
    claim. The strict reading - the same rule under `C-2` and `C-3` - is `validation.py`'s and is
    provisional there; this module does not widen or narrow it in an argument.
    """
    assert CLAIM == "unseen-participant"
    assert "claim" not in inspect.signature(footing_powers_of).parameters
    assert "claim" not in inspect.signature(features_of).parameters


# --- CA-11 and RF-10: a failed footing yields nothing, and the floor is named --------------------


def test_a_failed_footing_yields_no_feature_at_all_and_names_rf_tens_floor() -> None:
    """`CA-11`'s third failure: a figure computed against a failed footing at all.

    The footing here is 707,106 µV RMS - a 1 V tone - which `RF-14` fails on its voltage criterion.
    The refusal names where the participant lands instead, which is `RF-10`'s floor **by name and
    per participant**, and says that it is not excluded: `Q-017` discarded exclusion on
    2026-12-23.
    """
    loud = footing_at(1.0)
    verdict = verdict_for(loud)
    assert verdict.failed
    assert verdict.for_normalisation() is None
    assert not verdict.excluded

    with pytest.raises(FeatureError) as raised:
        footing_powers_of(verdict)

    message = str(raised.value)
    assert "fails RF-14" in message
    assert "RF-10's floor" in message
    assert "not excluded" in message
    assert "CA-11's third failure" in message


def test_the_basis_travels_with_every_feature_and_names_the_participant() -> None:
    """`RF-10`'s second requirement: which of `Q-012`'s two footings a figure is over, per
    participant."""
    features = features_at(2.0 * REST_V)

    assert features.basis.startswith("sub-001: ")
    assert "60 s fixation window" in features.basis
    assert "Q-012" in features.basis
    for feature in (*features.per_channel, *features.per_region):
        assert feature.basis == features.basis
        assert feature.declared()["normalisation_basis"] == features.basis


# --- RF-17's cancellation argument: same filter, same grid, same montage, same participant -------


def test_both_sides_of_the_ratio_carry_the_same_attenuation() -> None:
    """The cancellation argument, asserted rather than assumed.

    `RF-17` says a ratio cancels the band's attenuation because the footing passes through the same
    filter and the same grid. Both sides' `BandAttenuation` is therefore the **same** pair, which is
    what story `#120` asked `#121` to say out loud instead of leaving a reader to assume.
    """
    features = features_at(2.0 * REST_V)
    for feature in (*features.per_channel, *features.per_region):
        assert feature.epoch_power.attenuation == feature.footing_power.attenuation
        assert feature.attenuation is feature.epoch_power.attenuation
        assert isinstance(feature.attenuation, BandAttenuation)
        assert feature.attenuation.parameters is DS003_FILTER
    assert features.of_channel("Fz", "alpha").attenuation.is_clean
    assert not features.of_channel("Fz", "delta").attenuation.is_clean

    stated = features.of_channel("Fz", "delta").declared()
    assert stated["attenuation_lower_edge"].startswith("99.98% attenuated at 1 Hz")
    assert stated["attenuation_upper_edge"].startswith("1.21% attenuated at 4 Hz")


def test_a_footing_filtered_differently_is_refused() -> None:
    """A ratio of two differently filtered band powers is a number with no stated meaning.

    The filter is the **whole** of the attenuation check, and that is deliberate rather than an
    omission: `attenuations_for` derives `RF-3`'s pair from the filter and from nothing else, so a
    second comparison of the two `BandAttenuation`s would be a branch no input can reach. The
    implication is asserted here instead, on the two filters that make it visible - the same
    parameters under the other phase, where `highbeta`'s upper edge passes 50 % instead of 25 %.
    """
    single = replace(DS003_FILTER, phase=Phase.SINGLE_PASS, source="one pass, for the contrast")

    zero_phase = attenuations_for(BANDS.bands, DS003_FILTER, "a test")
    one_pass = attenuations_for(BANDS.bands, single, "a test")
    assert zero_phase["highbeta"] != one_pass["highbeta"]
    assert zero_phase["highbeta"].upper.power_surviving == 0.25
    assert one_pass["highbeta"].upper.power_surviving == 0.50

    with pytest.raises(FeatureError) as raised:
        features_of(powers_at(REST_V), rest_at(filter_parameters=single))
    assert "different filters" in str(raised.value)
    assert "the whole of the attenuation check" in str(raised.value)


def test_a_footing_on_another_grid_is_refused() -> None:
    """*The same grid* stops being a sentence in a requirement here.

    The footing is sampled at 500 Hz, which gives the same 0.5 Hz resolution and **twice** the
    bins - so the two sides' bands hold different numbers of bins and the ratio is a ratio of two
    different quantities.
    """
    with pytest.raises(FeatureError) as raised:
        features_of(powers_at(REST_V), rest_at(rate_hz=500.0))
    assert "different frequency grids" in str(raised.value)


def test_an_epoch_over_somebody_elses_rest_is_refused() -> None:
    """`RF-9` is per participant, and this is the second lock on `rejection.screen`'s door."""
    with pytest.raises(FeatureError) as raised:
        features_of(powers_at(REST_V), rest_at(participant="sub-002"))
    assert "somebody else's rest" in str(raised.value)
    assert "per participant" in str(raised.value)


def test_a_footing_on_another_montage_is_refused() -> None:
    """A per-channel figure divided by another electrode's rest, refused before it exists.

    The map covers both montages 19 of 19 - the second is `DS-003`'s own names through the
    referent's alias table - so `band_powers` builds both and the mismatch has to be caught here.
    """
    renamed = tuple("T7" if name == "T3" else name for name in DS003_CHANNELS)
    with pytest.raises(FeatureError) as raised:
        features_of(powers_at(REST_V), rest_at(names=renamed))
    assert "the same montage" in str(raised.value)


# --- RF-16's two scopes, carried through unchanged -----------------------------------------------


def test_one_hundred_and_twenty_features_per_epoch_and_the_lookups_check_the_band_first() -> None:
    """95 per channel and 25 per region, the same two objects `#119` emits, each now a ratio."""
    features = features_at(2.0 * REST_V)

    assert len(features.per_channel) == 95
    assert len(features.per_region) == 25
    assert features.n_features == 120
    assert {feature.band.name for feature in features.per_channel} == set(BANDS.names)
    assert {feature.where for feature in features.per_region} == {
        "frontal",
        "central",
        "parietal",
        "temporal",
        "occipital",
    }

    with pytest.raises(BandError):
        features.of_channel("Fz", "gamma")
    with pytest.raises(BandError):
        features.of_region("frontal", "gamma")


def test_a_region_feature_is_the_ratio_of_the_two_region_powers() -> None:
    """`RF-16` is unchanged by this story: the region is still the mean of its channels' powers.

    What is asserted here is only that the operator is applied to the two **region** figures and
    not to a mean of the channels' ratios, which is a different quantity: the logarithm does not
    commute with a mean.
    """
    features = features_at(2.0 * REST_V)
    region = features.of_region("frontal", "alpha")

    assert region.epoch_power.power_v2 == features.powers.of_region("frontal", "alpha").power_v2
    assert region.footing_power.power_v2 == (
        features.footing.powers.of_region("frontal", "alpha").power_v2
    )
    assert region.log10_ratio == pytest.approx(
        math.log10(region.epoch_power.power_v2 / region.footing_power.power_v2), abs=0.0
    )
    # The **recorded** spelling, which is the CA-9 walk's own finding: the map writes `Fp1` and
    # `Fp2`, DS-003's channels.tsv writes `FP1` and `FP2`, and `RegionMap.normalised` matches
    # without regard to case since commit 8b9e93b. A region figure names the electrodes it really
    # averaged, not the ones the map declares.
    assert region.declared()["channels_averaged"] == "FP1, FP2, F3, F4, F7, F8, Fz"


# --- The declaration #122 inherits ---------------------------------------------------------------


def test_the_declaration_carries_the_operator_the_pair_the_basis_and_the_caveat() -> None:
    """What `#122` inherits instead of spelling a second way, asserted key by key.

    Every key here already exists in `#119`'s or `#120`'s spelling or is added by this story; a
    provenance list that invents a second name for one of them is the failure this is against.
    """
    stated = features_at(2.0 * REST_V).of_channel("Fz", "alpha").declared()

    for key in (
        "band",
        "edges_hz",
        "bins",
        "scope",
        "power_v2",
        "attenuation_lower_edge",
        "attenuation_upper_edge",
        "operator",
        "expression",
        "base",
        "unit",
        "decibels",
        "zero_means",
        "cancellation",
        "label",
        "epoch_power_v2",
        "footing_power_v2",
        "feature",
        "feature_unit",
        "feature_in_decibels",
        "normalisation_basis",
        "epoch_segments",
        "footing_segments",
        "segment_asymmetry",
        "reconstructed_difference_v2",
        "reconstruction",
    ):
        assert key in stated, key
        assert stated[key] != ""

    assert "gain-weighted ratio" in stated["cancellation"]
    assert "51%" in stated["cancellation"]
    assert "28%" in stated["cancellation"]
    assert "nominal item difficulty" in stated["label"]
    assert "Q-008" in stated["label"]


def test_the_set_declares_its_counts_its_footing_and_its_asymmetry() -> None:
    """A table built from `Features.declared()` cannot be missing what `CA-14` asks of it."""
    stated = features_at(2.0 * REST_V).declared()

    assert stated["per_channel_features"] == "95"
    assert stated["per_region_features"] == "25"
    assert stated["estimator"] == "Welch"
    assert "reconstructible exactly" in stated["pair"]
    assert "the 60 s fixation window" in stated["normalisation_basis"]
    assert "biased and not merely noisy" in stated["segment_asymmetry"]


# --- Scope: the operator lives here and in no other module ---------------------------------------


def test_this_module_reaches_into_no_other_storys_work() -> None:
    """*The operator is here and the rest is where it already was.*

    `tests/test_bands.py` asserts that `log10` does not appear in `bands.py` - on purpose, written
    by `#119` and kept by `#120` - and **this story did not move or weaken that assertion**: the
    operator went into a module of its own instead, which is what `#117` asked of whoever needed
    one of those names. The same courtesy to the stories after this one: `REJECTION`'s thresholds,
    `MEASURED_RESPONSE`'s table and `welch` itself are read where they already are.
    """
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    names = {
        node.id if isinstance(node, ast.Name) else node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Name | ast.Attribute)
    }
    forbidden = {"MEASURED_RESPONSE", "REJECTION", "judge_epoch", "screen", "welch", "trapezoid"}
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
    assert "scipy" not in imported, "the spectrum is estimated in spectra.py and called from there"
    assert "mne" not in imported


MAY_CALL_THE_OPERATOR: frozenset[str] = frozenset({"provenance.py"})
"""Which other module of the package may **call** the operator's functions. Amended 2026-12-27.

This assertion was written by story `#121` as *no other module names `OPERATOR`, `features_of` or
`footing_powers_of` at all*, and story `#122` amended it **deliberately** rather than deleting it,
which is what that story's own hand-over note asked of whoever needed one of those names.

What was worth keeping is that the operator is **computed** in one place, so that there is one place
to read to know what a feature is. What was not worth keeping is that the function is never called:
`provenance.py` is `RF-11`'s and `RF-13`'s module and a reportable figure is a feature with its
provenance, so it has to build one. The two halves are now asserted apart - the construction and the
application below, which stay in `features.py` alone, and the call, which is allowed here by name
and nowhere else.
"""


def test_the_operator_is_computed_in_exactly_one_module_of_the_package() -> None:
    """One place computes a feature, so there is one place to read to know what one is.

    `attenuation.py` also calls `math.log10` - for the decibels of a measured edge - so the thing
    asserted is not the absence of a logarithm elsewhere but that the operator is **constructed and
    applied** in this module alone: no other builds a `LogRatioOperator` and no other calls
    `applied_to`, which is the one line where `log10(power / footing)` happens.
    """
    elsewhere = sorted(
        path.name
        for path in SIGNAL.glob("*.py")
        if path != SOURCE
        and any(
            token in path.read_text(encoding="utf-8")
            for token in ("LogRatioOperator(", ".applied_to(", "in_decibels(")
        )
    )
    assert elsewhere == [], f"the operator is applied in {elsewhere}"


def test_only_the_named_module_calls_the_operators_functions() -> None:
    """The half of `#121`'s assertion that `#122` amended, kept as an assertion and not a comment.

    A module naming `OPERATOR`, `features_of` or `footing_powers_of` is a module that reaches the
    feature; the set of them is written out above, so adding one is an edit to a named constant with
    a reason beside it rather than a line quietly appearing somewhere.
    """
    elsewhere = frozenset(
        path.name
        for path in SIGNAL.glob("*.py")
        if path != SOURCE
        and any(
            token in path.read_text(encoding="utf-8")
            for token in ("OPERATOR", "features_of", "footing_powers_of")
        )
    )
    assert elsewhere == MAY_CALL_THE_OPERATOR, (
        f"the operator is reached from {sorted(elsewhere)} and "
        f"{sorted(MAY_CALL_THE_OPERATOR)} is what is declared"
    )


def test_bands_py_still_forbids_the_operator_it_forbade_before_this_story() -> None:
    """The assertion `#119` wrote and `#120` kept is still there, and still passes.

    Read from `tests/test_bands.py`'s own source rather than re-implemented, so that this cannot
    pass while that one has been quietly edited. `log10` is on that list because the operator is a
    different story's, and this story is that story: it put the operator somewhere else.
    """
    forbidding = Path(__file__).with_name("test_bands.py").read_text(encoding="utf-8")
    assert '"log10",' in forbidding
    assert '"footing_of",' in forbidding
    assert "test_this_module_reads_no_response_table_no_footing_and_no_threshold" in forbidding


def test_the_signature_of_the_chain_lets_no_caller_choose_a_divisor() -> None:
    """`FootingPowers` has one constructor that matters, which is where the refusals live."""
    assert tuple(FootingPowers.__dataclass_fields__) == ("verdict", "powers")
    rest = rest_at()
    assert rest.participant == "sub-001"
    assert rest.footing.marker == ADMISSIBLE_MARKER
    assert rest.spectrum.n_segments == FOOTING_SEGMENTS
    assert rest.powers.n_figures == 120
    assert "the 60 s fixation window" in str(rest)
    assert rest.declared()["carries_a_condition"] == "no"


def test_the_error_carries_every_reason_at_once() -> None:
    """`.problems`, like the four refusals before it: one run, every reason."""
    with pytest.raises(FeatureError) as raised:
        features_of(powers_at(REST_V), rest_at(participant="sub-002", rate_hz=500.0))
    assert len(raised.value.problems) >= 2
    assert isinstance(raised.value.problems, tuple)
    assert isinstance(raised.value.source, str)
