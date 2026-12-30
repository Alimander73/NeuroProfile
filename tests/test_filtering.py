"""The filter, measured rather than described.

Story #61 of PRD-002, requirement `RF-7`. The signal is synthetic and its content is known: a
sinusoid of a chosen frequency, so the attenuation at that frequency is **a number this test
computes** from the input and the output, not a number anybody eyeballed.

The method is the one `MEASURED_RESPONSE` declares, and deliberately the same one: a 120 s sinusoid
at 250 Hz, RMS over the middle 80 s so no edge of the recording is inside the measurement window.
"""

from __future__ import annotations

import numpy as np
import pytest

from neuroprofile.data.brainvision import NOT_DECLARED, VOLTS, Samples
from neuroprofile.data.events import BaselineWindow, Dropouts
from neuroprofile.data.recordings import Channel
from neuroprofile.data.trials import Block, Trial, TrialTable, TutorialItems
from neuroprofile.refusal import InvariantError, RefusalError
from neuroprofile.signal.filtering import (
    FilterDeclarationError,
    FilterError,
    filter_samples,
)
from neuroprofile.signal.filters import (
    DS003_FILTER,
    MEASURED_RESPONSE,
    FilteredSamples,
    FilterParameters,
    Phase,
)
from neuroprofile.signal.windows import Epochs, epoch_recording

RATE_HZ = 250.0
SECONDS = 120.0
MIDDLE = slice(int(RATE_HZ * 20), int(RATE_HZ * 100))
EEG_NAMES = ("Pz", "Fz", "Cz")
MISC_NAME = "D1"
SINGLE_PASS = FilterParameters(
    method=DS003_FILTER.method,
    order=DS003_FILTER.order,
    high_pass_hz=DS003_FILTER.high_pass_hz,
    low_pass_hz=DS003_FILTER.low_pass_hz,
    phase=Phase.SINGLE_PASS,
    channel_type=DS003_FILTER.channel_type,
    source="this test, to contrast with the zero-phase declaration",
)


def channels(*, eeg_type: str = "EEG", misc: bool = True) -> tuple[Channel, ...]:
    rows = [Channel(name=name, type=eeg_type, units="µV", extra={}) for name in EEG_NAMES]
    if misc:
        rows.append(Channel(name=MISC_NAME, type="MISC", units=None, extra={}))
    return tuple(rows)


def sinusoid(
    frequency: float,
    *,
    amplitude: float = 50e-6,
    misc: bool = True,
    misc_value: float = -2.25e6,
    units: tuple[str, ...] | None = None,
) -> Samples:
    """Three EEG channels carrying one frequency, and a MISC channel stuck at a rail."""
    n = int(SECONDS * RATE_HZ)
    t = np.arange(n) / RATE_HZ
    wave = amplitude * np.sin(2 * np.pi * frequency * t)
    rows = [wave.copy() for _ in EEG_NAMES]
    names = list(EEG_NAMES)
    declared = [VOLTS] * len(EEG_NAMES)
    if misc:
        rows.append(np.full(n, misc_value))
        names.append(MISC_NAME)
        declared.append(NOT_DECLARED)
    return Samples(
        source="sub-001_task-arithmetic_eeg.vhdr",
        channel_names=tuple(names),
        sampling_frequency_hz=RATE_HZ,
        channel_units=tuple(units) if units is not None else tuple(declared),
        data=np.array(rows, dtype=np.float64),
    )


def power_ratio(before: np.ndarray, after: np.ndarray) -> float:
    """How much power survived, over the steady middle of the recording."""
    rms_before = float(np.sqrt(np.mean(before[MIDDLE] ** 2)))
    rms_after = float(np.sqrt(np.mean(after[MIDDLE] ** 2)))
    return (rms_after / rms_before) ** 2


def phase_degrees(before: np.ndarray, after: np.ndarray, frequency: float) -> float:
    """The phase the filter added at this frequency, to sub-sample resolution."""
    t = (np.arange(len(before)) / RATE_HZ)[MIDDLE]
    reference = np.exp(-2j * np.pi * frequency * t)
    return float(
        np.degrees(np.angle(np.sum(after[MIDDLE] * reference) / np.sum(before[MIDDLE] * reference)))
    )


def filtered_at(
    frequency: float, parameters: FilterParameters = DS003_FILTER
) -> tuple[float, float]:
    """The power that survived and the phase added, at one frequency."""
    samples = sinusoid(frequency)
    out = filter_samples(samples, channels(), parameters)
    return (
        power_ratio(samples.data[0], out.samples.data[0]),
        phase_degrees(samples.data[0], out.samples.data[0], frequency),
    )


# --- RF-7: what the output declares is what was applied --------------------------------------


@pytest.mark.parametrize("frequency", sorted(MEASURED_RESPONSE))
def test_the_response_is_the_one_the_declaration_records(frequency: float) -> None:
    """`MEASURED_RESPONSE` is a measurement with a method, and this is that method. If MNE's
    filter design ever changes under us, this test is what notices."""
    zero_declared, single_declared = MEASURED_RESPONSE[frequency]
    zero_measured, _ = filtered_at(frequency)
    single_measured, _ = filtered_at(frequency, SINGLE_PASS)
    assert zero_measured == pytest.approx(zero_declared, abs=0.002)
    assert single_measured == pytest.approx(single_declared, abs=0.002)


@pytest.mark.parametrize("edge", [2.0, 40.0], ids=["high-pass", "low-pass"])
def test_at_either_edge_the_declared_phase_decides_how_much_is_left(edge: float) -> None:
    """The hardest assertion of this story, and the reason the phase is declared at all.

    A Butterworth filter keeps half the power at its cutoff **per pass**. So a zero-phase
    application keeps a quarter, and declaring it as a single pass would be off by a factor of two
    in power at both edges of the band - 3 dB, silently.
    """
    power, _ = filtered_at(edge)
    assert power == pytest.approx(DS003_FILTER.power_at_edge, abs=0.002)
    assert power == pytest.approx(0.25, abs=0.002)
    assert power != pytest.approx(SINGLE_PASS.power_at_edge, abs=0.05)
    assert DS003_FILTER.power_at_edge == pytest.approx(SINGLE_PASS.power_at_edge**2, abs=1e-12)


def test_a_zero_phase_application_adds_no_phase_and_a_single_pass_does() -> None:
    """Zero-phase is a claim about phase, so it is tested as one and not inferred from magnitude."""
    for frequency in (4.0, 10.0, 20.0):
        _, zero = filtered_at(frequency)
        _, single = filtered_at(frequency, SINGLE_PASS)
        assert zero == pytest.approx(0.0, abs=1e-6), f"{frequency} Hz moved under zero-phase"
        assert abs(single) > 1.0, f"{frequency} Hz did not move under a single pass"


def test_the_passband_is_left_alone() -> None:
    power, _ = filtered_at(10.0)
    assert power == pytest.approx(1.0, abs=0.001)


def test_the_parameters_travel_with_the_output() -> None:
    out = filter_samples(sinusoid(10.0), channels())
    assert out.parameters is DS003_FILTER
    assert out.parameters.declared() == {
        "method": "IIR Butterworth",
        "order": "3",
        "high_pass_hz": "2",
        "low_pass_hz": "40",
        "phase": "zero-phase",
        "passes": "2",
        "effective_order": "6",
        "channel_type": "EEG",
    }


def test_the_decided_values_are_the_ones_q_013_closed() -> None:
    """`Q-013`, 2026-12-11, and `ADR-0006`'s phase. Not defaults: a decision with a name."""
    assert DS003_FILTER.method == "IIR Butterworth"
    assert DS003_FILTER.order == 3
    assert (DS003_FILTER.high_pass_hz, DS003_FILTER.low_pass_hz) == (2.0, 40.0)
    assert DS003_FILTER.phase is Phase.ZERO_PHASE
    assert DS003_FILTER.passes == 2
    assert DS003_FILTER.effective_order == 6
    assert "Q-013" in DS003_FILTER.source
    assert "ADR-0006" in DS003_FILTER.source


# --- option A: only the channels the filter is declared for ------------------------------------


def test_only_the_declared_channel_type_is_filtered_and_the_rest_are_named() -> None:
    """The owner's decision of 2026-12-13. A band-pass over `D4`, constant at a rail in every
    participant, returns zeros that look exactly like clean signal."""
    samples = sinusoid(10.0)
    out = filter_samples(samples, channels())
    assert out.samples.channel_names == EEG_NAMES
    assert out.n_channels == 3
    assert out.not_filtered == ((MISC_NAME, "MISC"),)
    assert MISC_NAME not in out.samples.channel_names
    assert f"{MISC_NAME} (MISC)" in str(out)


def test_the_rail_is_left_untouched_rather_than_turned_into_zeros() -> None:
    """What filtering a constant would have produced, stated so nobody has to guess."""
    samples = sinusoid(10.0)
    out = filter_samples(samples, channels())
    assert samples.data[3][0] == -2.25e6, "the fixture's rail changed"
    assert out.samples.n_channels == 3


def test_the_filtered_channels_keep_their_unit_and_lose_the_undeclared_one() -> None:
    out = filter_samples(sinusoid(10.0), channels())
    assert out.samples.channel_units == (VOLTS, VOLTS, VOLTS)
    assert out.samples.one_unit() == VOLTS


def test_a_recording_with_no_channel_of_the_declared_type_is_refused() -> None:
    with pytest.raises(FilterError, match="has nothing to .*filter") as raised:
        filter_samples(sinusoid(10.0, misc=False), channels(eeg_type="MISC", misc=False))
    assert any("does not fall back" in problem for problem in raised.value.problems)


def test_a_channel_table_that_does_not_line_up_is_refused() -> None:
    with pytest.raises(FilterError, match="cannot be lined up row by row"):
        filter_samples(sinusoid(10.0), channels(misc=False))


def test_a_channel_table_naming_other_channels_is_refused() -> None:
    renamed = (Channel(name="Oz", type="EEG", units="µV", extra={}),) + channels()[1:]
    with pytest.raises(FilterError, match="disagree about which row is which channel"):
        filter_samples(sinusoid(10.0), renamed)


def test_an_eeg_channel_that_is_not_in_volts_is_refused() -> None:
    """Filtering a row whose unit is unknown produces a number in an unknown unit."""
    samples = sinusoid(10.0, units=(VOLTS, NOT_DECLARED, VOLTS, NOT_DECLARED))
    with pytest.raises(FilterError, match=r"Fz is in 'n/a'"):
        filter_samples(samples, channels())


def test_values_that_are_not_finite_are_refused() -> None:
    samples = sinusoid(10.0)
    samples.data[1, 5_000] = np.nan
    with pytest.raises(FilterError, match="not finite") as raised:
        filter_samples(samples, channels())
    assert any("forwards and backwards" in problem for problem in raised.value.problems)


# --- parameters that cannot be applied ---------------------------------------------------------
#
# `#176`'s six-three split, decided 2026-12-30: three of the four problems below are about the
# declaration alone and one is about the recording, so they are no longer the same kind of failure.
# The Nyquist one stays a `FilterError` - a refusal, which the command reports and exits 2 on -
# because it compares a frozen constant against **this recording's** sampling rate. The other three
# can only fail if the repository contradicts itself, so they are `FilterDeclarationError`, an
# invariant, which nothing catches and which ends in a traceback where the person who can fix it
# is reading the stack.


def test_a_low_pass_at_or_above_nyquist_is_refused_as_the_recordings_problem() -> None:
    """The one of the four that reads the recording, and therefore the one that is a refusal."""
    parameters = FilterParameters(
        method="IIR Butterworth",
        order=3,
        high_pass_hz=2.0,
        low_pass_hz=125.0,
        phase=Phase.ZERO_PHASE,
        channel_type="EEG",
        source="this test",
    )
    with pytest.raises(FilterError, match="Nyquist frequency is 125 Hz") as raised:
        filter_samples(sinusoid(10.0), channels(), parameters)
    assert isinstance(raised.value, RefusalError), (
        "a low-pass above this recording's Nyquist is a fact about the recording, so the command "
        "must be able to refuse it with a sentence rather than a traceback"
    )


def test_a_band_that_passes_nothing_is_the_declarations_own_contradiction() -> None:
    parameters = FilterParameters(
        method="IIR Butterworth",
        order=3,
        high_pass_hz=40.0,
        low_pass_hz=2.0,
        phase=Phase.ZERO_PHASE,
        channel_type="EEG",
        source="this test",
    )
    with pytest.raises(FilterDeclarationError, match="passes nothing") as raised:
        filter_samples(sinusoid(10.0), channels(), parameters)
    assert not isinstance(raised.value, RefusalError), (
        "a band that passes nothing is a declaration contradicting itself; reporting it as "
        "unusable input would send a reader to inspect a file that is fine (#176)"
    )


def test_an_order_below_one_is_the_declarations_own_contradiction() -> None:
    parameters = FilterParameters(
        method="IIR Butterworth",
        order=0,
        high_pass_hz=2.0,
        low_pass_hz=40.0,
        phase=Phase.ZERO_PHASE,
        channel_type="EEG",
        source="this test",
    )
    with pytest.raises(FilterDeclarationError, match="order below 1 is not a filter") as raised:
        filter_samples(sinusoid(10.0), channels(), parameters)
    assert isinstance(raised.value, InvariantError)


def test_a_high_pass_at_zero_is_the_declarations_own_contradiction() -> None:
    """`RF-7`'s 2 Hz is what removes the DC offset a DC-coupled recording carries."""
    parameters = FilterParameters(
        method="IIR Butterworth",
        order=3,
        high_pass_hz=0.0,
        low_pass_hz=40.0,
        phase=Phase.ZERO_PHASE,
        channel_type="EEG",
        source="this test",
    )
    with pytest.raises(FilterDeclarationError, match="leaves the DC offset in") as raised:
        filter_samples(sinusoid(10.0), channels(), parameters)
    assert isinstance(raised.value, InvariantError)


# --- RNF-6 -------------------------------------------------------------------------------------


def test_filtering_twice_gives_the_same_bytes() -> None:
    first = filter_samples(sinusoid(10.0), channels())
    second = filter_samples(sinusoid(10.0), channels())
    assert first.samples.data.tobytes() == second.samples.data.tobytes()


def test_the_input_is_not_modified() -> None:
    samples = sinusoid(10.0)
    before = samples.data.copy()
    filter_samples(samples, channels())
    np.testing.assert_array_equal(samples.data, before)


def test_the_offset_a_dc_coupled_recording_carries_is_removed() -> None:
    """Measured on `sub-001` on 2026-12-13: +0.66 V of offset, and 14.6-55.8 µV RMS after."""
    samples = sinusoid(10.0, amplitude=50e-6)
    samples.data[:3] += 0.66
    out = filter_samples(samples, channels())
    assert abs(float(out.samples.data[0][MIDDLE].mean())) < 1e-9
    rms = float(np.sqrt(np.mean(out.samples.data[0][MIDDLE] ** 2)))
    assert 30e-6 < rms < 40e-6, "a 50 uV sinusoid should come through at about 35 uV RMS"


def test_what_comes_out_is_a_filtered_samples_and_not_an_mne_object() -> None:
    out = filter_samples(sinusoid(10.0), channels())
    assert isinstance(out, FilteredSamples)
    assert type(out.samples.data) is np.ndarray
    assert "mne" not in type(out.samples.data).__module__


# --- end to end: an epoch cannot declare a filter it did not get -------------------------------


def _table() -> TrialTable:
    cue = 76.0
    return TrialTable(
        source="sub-001_task-arithmetic_events.tsv",
        trials=(
            Trial(
                index=1,
                band="3.4-4.1",
                field="difficulty_range",
                block=Block.MAIN,
                is_tutorial=False,
                cue_onset_s=cue,
                calc_start_s=cue - 6.0,
                calc_end_s=cue,
                answer_start_s=cue,
                answer_end_s=cue + 2.0,
                cue_line=11,
                outcome_line=12,
            ),
        ),
        tutorial=TutorialItems.INCLUDED,
        blocks=(),
        calc_seconds=6.0,
    )


def _baseline() -> BaselineWindow:
    return BaselineWindow(
        start_s=10.0,
        end_s=70.0,
        marker="started_tutorial_artihmetic",
        source="sub-001_task-arithmetic_events.tsv",
    )


def _cut(signal: Samples | FilteredSamples) -> Epochs:
    return epoch_recording(
        signal,
        _table(),
        _baseline(),
        participant="sub-001",
        dataset="DS-003",
        dataset_version="v1.1.0",
        dropouts=Dropouts(source="sub-001_task-arithmetic_events.tsv", items=()),
    )


def test_an_epoch_cut_from_filtered_samples_declares_that_filter() -> None:
    """`RF-7` end to end. The parameters are not an argument anybody passes: they ride on the
    signal, so declared cannot drift from applied."""
    cut = _cut(filter_samples(sinusoid(10.0), channels()))
    assert cut.provenance.filter_parameters is DS003_FILTER
    assert cut.provenance.is_filtered is True
    assert cut.provenance.channel_names == EEG_NAMES
    assert cut.epochs[0].n_channels == 3
    assert "zero-phase" in str(cut.provenance)
    assert "IIR Butterworth order 3, 2-40 Hz" in str(cut.provenance)


def test_an_epoch_cut_from_what_the_reader_produced_declares_itself_unfiltered() -> None:
    cut = _cut(sinusoid(10.0))
    assert cut.provenance.filter_parameters is None
    assert cut.provenance.is_filtered is False
    assert "unfiltered" in str(cut.provenance)
    assert cut.provenance.channel_names == (*EEG_NAMES, MISC_NAME)


def test_the_epoch_holds_the_filtered_samples_and_not_the_raw_ones() -> None:
    """The window is cut out of the filtered recording, so the DC offset is gone from the epoch."""
    samples = sinusoid(10.0)
    samples.data[:3] += 0.66
    raw_epoch = _cut(samples).epochs[0]
    filtered_epoch = _cut(filter_samples(samples, channels())).epochs[0]
    assert abs(float(raw_epoch.data[0].mean()) - 0.66) < 1e-6
    assert abs(float(filtered_epoch.data[0].mean())) < 1e-6
