"""The attenuation, measured at both edges of every band and carried by every figure. Story #120.

Requirements `RF-3`, `RF-4` and `RF-5`; criteria `CA-1` and `CA-2`.

**The table below is written here independently of the module**, as `tests/test_bands.py`'s edges
and bin counts are, so that every assertion compares **two statements** of a number rather than one
statement with itself. The figures are the measurement, and the measurement is not repeated here:
`tests/test_filtering.py` already parametrizes over every key of `MEASURED_RESPONSE` and asserts it
against a fresh sinusoid through the real filter, which is how the three frequencies story `#120`
added - **8, 13 and 30 Hz** - are checked. What this file asserts is the other half: that the
figures a band-power figure carries are **those** figures, at **both** of its edges, for every band
including the clean one, and that no path produces a figure any other way.

**`CA-2` is asserted from both sides.** A test asserts what the figures are, and another asserts
over `attenuation.py`'s own source that the derived quantities a nominal computation would use -
`FilterParameters.power_at_edge`, `amplitude_at_edge`, `effective_order` - are not read there. The
first catches a wrong number; the second catches the route that produced the wrong number twice.
"""

from __future__ import annotations

import ast
import inspect
import math
from dataclasses import replace
from pathlib import Path

import pytest

from neuroprofile.signal.attenuation import (
    AttenuationError,
    BandAttenuation,
    Edge,
    EdgeAttenuation,
    attenuation_of,
    attenuations_for,
    measured_at,
)
from neuroprofile.signal.bands import BANDS, FrequencyBand
from neuroprofile.signal.filters import (
    DS003_FILTER,
    MEASURED_RESPONSE,
    FilterParameters,
    Phase,
)

SOURCE = Path(inspect.getsourcefile(attenuation_of) or "").resolve()

SINGLE_PASS = FilterParameters(
    method=DS003_FILTER.method,
    order=DS003_FILTER.order,
    high_pass_hz=DS003_FILTER.high_pass_hz,
    low_pass_hz=DS003_FILTER.low_pass_hz,
    phase=Phase.SINGLE_PASS,
    channel_type=DS003_FILTER.channel_type,
    source="this test, to read the table's other column",
)

# The power that survives at each frequency under the zero-phase application RF-7 applies, written
# out here as the measurement reports it. 1, 2, 4, 10, 20, 40 and 50 Hz were measured 2026-12-13 by
# story #61; 8, 13 and 30 Hz on 2026-12-27 by story #120 with the same command, which is in that
# story's logbook entry. Four decimal places is the table's own precision, so a 1.0000 says no loss
# at four decimal places and not no loss at all.
SURVIVING_ZERO_PHASE = {
    1.0: 0.0002,
    2.0: 0.2500,
    4.0: 0.9879,
    8.0: 1.0000,
    10.0: 1.0000,
    13.0: 1.0000,
    20.0: 0.9933,
    30.0: 0.8172,
    40.0: 0.2500,
    50.0: 0.0203,
}
# The three story #120 measured, and the raw figures the rounding above came from.
MEASURED_BY_THIS_STORY = {8.0: 1.000000, 13.0: 0.999973, 30.0: 0.817196}

# RF-3's pair per band: (lower edge, upper edge) as a fraction of power surviving. Derived here from
# the table above and RF-2's edges on purpose - the point of the test is that the module derives the
# same pair from the same two places, and not that somebody typed ten numbers twice.
EXPECTED_PAIRS = {
    "delta": (0.0002, 0.9879),
    "theta": (0.9879, 1.0000),
    "alpha": (1.0000, 1.0000),
    "beta": (1.0000, 0.8172),
    "highbeta": (0.8172, 0.2500),
}
# The one band clean at both of its edges, which is the band that proves a zero is written out.
CLEAN = "alpha"

# What Q-013 recorded and #61 refuted: the analytic response of a lone third-order stage. CA-2's
# test is written against these two figures by name.
NOMINAL_AT_1_HZ = 0.015
NOMINAL_AT_50_HZ = 0.208


def pair_of(band: str) -> BandAttenuation:
    return attenuation_of(BANDS.band(band), DS003_FILTER, "a test")


# --- RF-4: the table covers every edge, by measurement and not by interpolation ----------------


def test_every_edge_of_every_band_is_a_measured_frequency() -> None:
    """`RF-4`'s own arithmetic: ten edges, five bands, and nothing left to read off a curve.

    Counted in bands rather than in frequencies, which is the count that sizes the work: before
    this story `theta` needed 8, `alpha` 8 and 13, `beta` 13 and 30, `highbeta` 30 - six of the ten
    edges and four of the five bands, with only `delta` able to state both of its own.
    """
    edges = {edge for band in BANDS.bands for edge in band.edges_hz}
    assert len(edges) == 6
    assert edges <= set(MEASURED_RESPONSE), (
        f"RF-4: no measurement at {sorted(edges - set(MEASURED_RESPONSE))} Hz"
    )
    assert {8.0, 13.0, 30.0} <= set(MEASURED_RESPONSE)
    assert len(MEASURED_RESPONSE) == 10


def test_the_table_is_the_measurement_story_120_took() -> None:
    """The three new rows, against what the command printed, with the rounding said out loud."""
    for frequency, raw in MEASURED_BY_THIS_STORY.items():
        declared, _ = MEASURED_RESPONSE[frequency]
        assert declared == pytest.approx(raw, abs=5e-5)
        assert declared == round(raw, 4)
    assert {
        frequency: figures[0] for frequency, figures in MEASURED_RESPONSE.items()
    } == SURVIVING_ZERO_PHASE


@pytest.mark.parametrize("frequency", [3.0, 7.0, 7.5, 12.0, 35.0, 45.0])
def test_a_frequency_between_two_measured_points_is_refused_and_not_interpolated(
    frequency: float,
) -> None:
    """*Reading a figure off the curve between two measured points is the failure `RF-3` exists to
    prevent, arrived at from inside.*

    7 Hz is the case the issue names: it sits between the measured 4 and 10 Hz, a linear reading
    would give 0.9899, and that number would be indistinguishable from a measurement everywhere
    downstream. So it is refused.
    """
    with pytest.raises(AttenuationError) as raised:
        measured_at(frequency, DS003_FILTER, "a test")
    assert "RF-4" in str(raised.value)
    assert "between two measured points" in str(raised.value)
    assert "1, 2, 4, 8, 10, 13, 20, 30, 40, 50" in str(raised.value)


def test_the_figure_is_the_table_and_not_a_reading_of_the_curve() -> None:
    """What interpolation would have said at 7 Hz, beside what the module says instead.

    The comparison is written out because a refusal on its own proves only that something raised:
    this says what the refused number would have been and that no measured figure equals it.
    """
    interpolated = MEASURED_RESPONSE[4.0][0] + (
        MEASURED_RESPONSE[10.0][0] - MEASURED_RESPONSE[4.0][0]
    ) * ((7.0 - 4.0) / (10.0 - 4.0))
    assert interpolated == pytest.approx(0.99395, abs=1e-5)
    assert interpolated not in SURVIVING_ZERO_PHASE.values()
    with pytest.raises(AttenuationError):
        measured_at(7.0, DS003_FILTER, "a test")


# --- RF-3: both edges, measured, with the zero written out ------------------------------------


def test_every_band_states_both_of_its_edges() -> None:
    """`RF-3`: *a single figure hides which end of the band is missing*, so there are two."""
    for name, (low, high) in EXPECTED_PAIRS.items():
        band = BANDS.band(name)
        pair = pair_of(name)
        assert pair.band == name
        assert pair.lower.edge is Edge.LOWER
        assert pair.upper.edge is Edge.UPPER
        assert pair.lower.frequency_hz == band.low_hz
        assert pair.upper.frequency_hz == band.high_hz
        assert pair.lower.power_surviving == low
        assert pair.upper.power_surviving == high
        assert pair.edges == (pair.lower, pair.upper)


def test_there_is_no_single_figure_for_a_band() -> None:
    """A band's caveat is a pair and has no scalar to be mistaken for it (the third mutation).

    `worst` exists for a one-line report and names the edge it came from, so it is not that scalar:
    reading it still says which end of the band the figure belongs to.
    """
    fields = {field.name for field in BandAttenuation.__dataclass_fields__.values()}
    assert "lower" in fields
    assert "upper" in fields
    assert "attenuation" not in fields
    assert "power_surviving" not in fields

    highbeta = pair_of("highbeta")
    assert highbeta.worst.frequency_hz == 40.0
    assert highbeta.worst.edge is Edge.UPPER
    assert highbeta.worst is highbeta.upper


def test_delta_is_a_measurement_of_two_to_four_hz_wearing_a_one_to_four_hz_label() -> None:
    """`Q-014`'s sentence, as the two numbers under it and not as an opinion about the band."""
    delta = pair_of("delta")
    assert delta.lower.power_attenuated == pytest.approx(0.9998, abs=1e-9)
    assert delta.lower.power_surviving == 0.0002
    assert delta.upper.power_surviving == 0.9879
    assert delta.lower.stated().startswith("99.98% attenuated at 1 Hz")
    assert "1.21% attenuated at 4 Hz" in delta.upper.stated()
    assert not delta.is_clean


def test_highbeta_ends_on_a_minus_six_decibel_edge() -> None:
    """`-6 dB` and not `-3 dB`, which is the correction `#61` made to `Q-013`'s own consequence."""
    highbeta = pair_of("highbeta")
    assert highbeta.upper.power_surviving == 0.25
    assert highbeta.upper.decibels == pytest.approx(-6.02, abs=0.01)
    assert highbeta.lower.decibels == pytest.approx(-0.88, abs=0.01)
    assert highbeta.upper.decibels == pytest.approx(
        10.0 * math.log10(DS003_FILTER.power_at_edge), abs=1e-9
    )


def test_a_clean_band_carries_its_zero_rather_than_omitting_it() -> None:
    """*An absent caveat and a caveat of zero are indistinguishable to a reader* (fourth mutation).

    `alpha` is the band clean at both edges - `1.0000` at 8 Hz and at 13 Hz - and it reports two
    figures like every other band. There is no `None`, no empty string and no missing key.
    """
    alpha = pair_of(CLEAN)
    assert alpha.is_clean
    assert alpha.lower.is_clean and alpha.upper.is_clean
    assert alpha.lower.power_attenuated == 0.0
    assert alpha.upper.power_attenuated == 0.0

    declared = alpha.declared()
    assert declared["attenuation_lower_edge"].startswith("0.00% attenuated at 8 Hz")
    assert declared["attenuation_upper_edge"].startswith("0.00% attenuated at 13 Hz")
    assert "0.00%" in str(alpha)
    for value in declared.values():
        assert value != ""

    edges = alpha.lower.declared()
    assert edges["power_attenuated"] == "0.0000"
    assert edges["power_surviving"] == "1.0000"
    assert edges["decibels"] == "0.00"


def test_a_clean_band_and_an_attenuated_one_are_told_apart_by_the_figure_and_not_its_absence() -> (
    None
):
    """The two cases side by side, which is what makes the zero worth writing."""
    assert pair_of(CLEAN).is_clean
    assert not pair_of("beta").is_clean
    assert set(pair_of(CLEAN).declared()) == set(pair_of("beta").declared())
    assert pair_of("beta").upper.power_attenuated == pytest.approx(0.1828, abs=1e-9)


def test_the_bands_that_are_clean_at_both_edges_are_named_by_measurement() -> None:
    """Which bands are clean is read off the table, not inherited from a sentence about it.

    `validation-protocol.md` recorded on 2026-12-22 that *`theta`, `alpha` and `beta` are clean*,
    on the seven frequencies that were measured then. With 8, 13 and 30 Hz measured, **`alpha`
    alone** is clean at both edges: `theta`'s lower edge is `delta`'s upper, 1.21 % attenuated, and
    `beta`'s upper edge is 18.28 %. What a table must therefore say about `beta` is the owner's and
    is not decided here; this test records the measurement.
    """
    clean = {name for name in BANDS.names if pair_of(name).is_clean}
    assert clean == {"alpha"}


# --- CA-2: never the nominal parameters, by the number and by the route -----------------------


def test_the_figures_are_not_the_analytic_response_of_a_lone_third_order_stage() -> None:
    """`CA-2`, written against the two figures that were wrong: 1.5 % at 1 Hz, 20.8 % at 50 Hz."""
    at_1_hz = measured_at(1.0, DS003_FILTER, "a test")
    at_50_hz = measured_at(50.0, DS003_FILTER, "a test")
    assert at_1_hz == 0.0002
    assert at_50_hz == 0.0203
    assert at_1_hz != pytest.approx(NOMINAL_AT_1_HZ, abs=1e-4)
    assert at_50_hz != pytest.approx(NOMINAL_AT_50_HZ, abs=1e-4)
    assert at_50_hz != pytest.approx(1.0 / (1.0 + (50.0 / 40.0) ** 6), abs=1e-3)

    single = measured_at(1.0, SINGLE_PASS, "a test")
    assert single == 0.0125
    assert single != pytest.approx(NOMINAL_AT_1_HZ, abs=1e-4)


def test_an_edge_figure_is_not_the_nominal_half_power_point() -> None:
    """A band edge **on** the filter's own corner is where a nominal figure is most plausible.

    `highbeta`'s upper edge is 40 Hz, exactly the filter's low-pass corner, so the nominal 25 % and
    the measured 25.00 % agree there and that edge proves nothing. The edges that separate the two
    are the ones the nominal response gets wrong: at 30 Hz a Butterworth's own formula gives
    94.6 % against the measured 81.72 %, and at 1 Hz 1.25 % on one pass against 0.02 % on two.
    """
    nominal_at_30_hz = 1.0 / (1.0 + (2.0 / 30.0) ** 6) ** 2
    assert nominal_at_30_hz == pytest.approx(0.99999, abs=1e-4)
    assert measured_at(30.0, DS003_FILTER, "a test") == 0.8172
    assert measured_at(30.0, DS003_FILTER, "a test") != pytest.approx(nominal_at_30_hz, abs=0.1)
    assert measured_at(1.0, DS003_FILTER, "a test") != pytest.approx(
        DS003_FILTER.power_at_edge, abs=0.2
    )


def test_this_module_never_reads_a_derived_response(file_source: str = "") -> None:
    """`CA-2` from the route rather than from the number.

    `FilterParameters.power_at_edge` and `amplitude_at_edge` are correct about what they are about -
    a Butterworth keeps half the power per pass at its own cutoff - and they are **the shape of the
    mistake this criterion exists for**: they are a response computed from the nominal parameters,
    and a figure read from them at any frequency but the two corners is wrong. So the assertion is
    that they are not read here, which no amount of reading the output would show.
    """
    tree = ast.parse(file_source or SOURCE.read_text(encoding="utf-8"))
    names = {
        node.id if isinstance(node, ast.Name) else node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Name | ast.Attribute)
    }
    forbidden = {
        "power_at_edge",
        "amplitude_at_edge",
        "effective_order",
        "butter",
        "sosfreqz",
        "freqz",
        "filter_data",
        "interp",
    }
    assert names & forbidden == set(), f"a derived or re-measured response: {names & forbidden}"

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
    assert {"scipy", "mne", "numpy"} & imported == set(), (
        "this module reads a table; it does not design a filter or estimate a spectrum"
    )
    assert names & {"delta", "theta", "alpha", "beta", "highbeta"} == set(), (
        "the five bands are bands.py's; this module takes whichever band it is handed"
    )


def test_the_nominal_check_would_notice_a_computed_figure() -> None:
    """The test above, run against a module that does compute one, so it is known to fail."""
    computed = (
        "from neuroprofile.signal.filters import DS003_FILTER\n"
        "def measured_at(frequency_hz, parameters, source):\n"
        "    return parameters.power_at_edge\n"
    )
    with pytest.raises(AssertionError, match="derived or re-measured"):
        test_this_module_never_reads_a_derived_response(computed)


# --- RF-5: not an argument any caller passes --------------------------------------------------


def test_samples_that_declare_no_filter_get_no_figure() -> None:
    """`RF-5`: *a caller cannot supply a flattering number, and a feature cannot exist without one.*

    `None` means unfiltered and not unknown, and an unfiltered signal has no row in
    `MEASURED_RESPONSE`. Assuming that everything survived would be a figure computed rather than
    measured, which is the thing `RF-3` exists to prevent.
    """
    with pytest.raises(AttenuationError) as raised:
        attenuations_for(BANDS.bands, None, "a test")
    assert "declare no filter" in str(raised.value)
    assert "unfiltered and not unknown" in str(raised.value)
    assert "RF-7" in str(raised.value)


@pytest.mark.parametrize(
    "other",
    [
        replace(DS003_FILTER, order=5, source="a filter nobody measured"),
        replace(DS003_FILTER, high_pass_hz=0.5, source="a filter nobody measured"),
        replace(DS003_FILTER, low_pass_hz=45.0, source="a filter nobody measured"),
        replace(DS003_FILTER, method="FIR", source="a filter nobody measured"),
    ],
    ids=["order", "high-pass", "low-pass", "method"],
)
def test_a_filter_the_table_was_not_measured_on_gets_no_figure(other: FilterParameters) -> None:
    """`RF-5`'s other half: *either carries that filter's measured response or is refused.*

    The ten figures belong to one filter. Another order or another pair of edges is a different
    response, and reading this table for it is the same error as reading the analytic curve.
    """
    with pytest.raises(AttenuationError) as raised:
        attenuations_for(BANDS.bands, other, "a test")
    assert "RF-5" in str(raised.value)
    assert "nobody has measured" in str(raised.value)


def test_either_phase_is_readable_because_both_columns_were_measured() -> None:
    """The phase is not a reason to refuse: it is which of the two measured columns to read."""
    zero = pair_of("highbeta")
    single = attenuation_of(BANDS.band("highbeta"), SINGLE_PASS, "a test")
    assert zero.upper.power_surviving == 0.25
    assert single.upper.power_surviving == 0.50
    assert zero.upper.phase is Phase.ZERO_PHASE
    assert single.upper.phase is Phase.SINGLE_PASS
    assert zero.upper.power_surviving == pytest.approx(single.upper.power_surviving**2, abs=1e-12)


def test_the_five_pairs_come_back_together_or_not_at_all() -> None:
    """*A table missing one caveat is what option D was chosen over option C to prevent.*"""
    pairs = attenuations_for(BANDS.bands, DS003_FILTER, "a test")
    assert tuple(pairs) == BANDS.names
    assert len(pairs) == 5
    for name, pair in pairs.items():
        assert pair.band == name
        assert pair.parameters is DS003_FILTER


def test_the_figure_says_which_decision_it_came_from_and_that_it_was_measured() -> None:
    """A figure that cannot say whose decision it is is a configuration (`RF-5`'s shape)."""
    pair = pair_of("delta")
    assert "Q-014" in pair.source
    assert "option D" in pair.source
    assert "never computed from the nominal" in pair.source
    assert "2026-12-13" in pair.source
    declared = pair.declared()
    assert "zero-phase" in declared["attenuation_measured_under"]
    assert declared["attenuation_lower_edge"].endswith("measured under zero-phase)")
    assert pair.lower.declared()["measured"].startswith("yes")


# --- an edge object on its own, for the properties the figures lean on -------------------------


def test_an_edge_derives_its_own_arithmetic_and_nothing_else() -> None:
    edge = EdgeAttenuation(
        edge=Edge.LOWER, frequency_hz=1.0, power_surviving=0.0002, phase=Phase.ZERO_PHASE
    )
    assert edge.power_attenuated == pytest.approx(0.9998, abs=1e-12)
    assert edge.decibels == pytest.approx(10.0 * math.log10(0.0002), abs=1e-12)
    assert not edge.is_clean
    assert str(edge) == edge.stated()


def test_a_band_is_whichever_band_it_is_handed() -> None:
    """`FrequencyBand` satisfies the `Band` protocol structurally, which is why there is no import.

    The protocol is a shape decision this story made for itself and declares in the code: it keeps
    the dependency running one way, `bands.py` into `attenuation.py`, so that `RF-2`'s edges stay
    written in exactly one place.
    """
    pair = attenuation_of(FrequencyBand(name="delta", low_hz=1.0, high_hz=4.0), DS003_FILTER, "x")
    assert pair.lower.power_surviving == 0.0002
    assert pair.upper.power_surviving == 0.9879
