"""The spectrum, and every parameter it has to name. Story #117 of PRD-003.

Requirements `RF-15`, `RF-18` and `RF-1`, criteria `CA-12` and `CA-15`.

The signal under test is **synthetic sinusoids of known frequency and amplitude**, so the grid, the
bin layout and the level of the density are numbers these tests compute rather than eyeball. The
arithmetic of the grid was verified before any of this existed and is recorded in
`docs/logbook/2026-12/2026-12-24T2023-prd-003-question-a-answered.md`: at 250 Hz with an `nperseg`
of 500 the resolution is 0.5 Hz with 251 bins to Nyquist, a 1,500-sample epoch averages 5 segments
and the 15,000-sample reference window 59 - 58 for `sub-003`'s truncated 14,999.

**Two of these checks read this repository's own source** rather than its output, the way
`test_layer_boundaries.py` does, because that is the only way to assert `CA-12`'s real subject: not
what `welch` returns today, but whether a parameter was *stated* or *inherited*. A call that leaves
one to the library returns exactly the same numbers under `scipy` 1.18.1 and different ones under
some later release, so output alone cannot see the defect this story exists to prevent.

**What is deliberately not tested here, because the module deliberately does not do it**: a band
power, a band name, an attenuation, a rejected epoch, a footing-referenced feature. Those are
stories `#118` to `#122`.
"""

from __future__ import annotations

import ast
import dataclasses
import inspect
import re
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from neuroprofile.data.brainvision import Samples
from neuroprofile.data.events import BaselineWindow, Dropouts
from neuroprofile.data.trials import Block, Trial, TrialTable, TutorialItems
from neuroprofile.signal.filters import DS003_FILTER, FilterParameters
from neuroprofile.signal.normalisation import ADMISSIBLE_MARKER, footing_of
from neuroprofile.signal.spectra import (
    WELCH,
    Spectrum,
    SpectrumError,
    estimate_spectrum,
)
from neuroprofile.signal.windows import (
    DroppedSamples,
    Epoch,
    Epochs,
    Provenance,
    SampleSpan,
    epoch_recording,
)

MODULE = Path(estimate_spectrum.__module__.replace(".", "/"))
SOURCE = Path(inspect.getsourcefile(estimate_spectrum) or "").resolve()

RATE_HZ = 250.0
EPOCH_SAMPLES = 1_500
FOOTING_SAMPLES = 15_000
NAMES = ("Pz", "Fz", "Cz")
EVENTS = "sub-001_task-arithmetic_events.tsv"
RECORDING = "sub-001_task-arithmetic_eeg.vhdr"

# RF-15's values, written here independently of the module so that the assertions below compare
# two statements of them rather than one statement with itself. There are TEN fields here and the
# count is deliberate: see test_the_four_counts_of_rf_15_are_each_right_about_something_different.
EXPECTED = {
    "estimator": "Welch",
    "segment_s": 2.0,
    "minimum_segment_samples": 64,
    "overlap_fraction": 0.5,
    "window": "hann_periodic",
    "nfft_equals_nperseg": True,
    "detrend": "constant",
    "scaling": "density",
    "return_onesided": True,
    "average": "mean",
}
# Every keyword the one call site must pass. `fs` and `axis` are the two of the referent's four
# that are not a value of RF-15; the rest are RF-15's, and `nperseg` is its expression.
EXPECTED_KEYWORDS = frozenset(
    {
        "fs",
        "axis",
        "window",
        "nperseg",
        "noverlap",
        "nfft",
        "detrend",
        "return_onesided",
        "scaling",
        "average",
    }
)


def sinusoids(
    frequencies_hz: tuple[float, ...],
    amplitudes_v: tuple[float, ...],
    n_samples: int,
) -> NDArray[np.float64]:
    """One channel per sinusoid, exact and noiseless: amplitude `a` has variance `a**2 / 2`."""
    t = np.arange(n_samples, dtype=np.float64) / RATE_HZ
    rows = [
        amplitude * np.sin(2.0 * np.pi * frequency * t)
        for frequency, amplitude in zip(frequencies_hz, amplitudes_v, strict=True)
    ]
    return np.asarray(np.vstack(rows), dtype=np.float64)


def provenance(
    n_channels: int = len(NAMES),
    rate_hz: float = RATE_HZ,
    filter_parameters: FilterParameters | None = None,
) -> Provenance:
    return Provenance(
        participant="sub-001",
        recording=RECORDING,
        dataset="DS-003",
        dataset_version="v1.1.0",
        trials_source=EVENTS,
        sampling_frequency_hz=rate_hz,
        channel_names=NAMES[:n_channels],
        channel_units=tuple("V" for _ in NAMES[:n_channels]),
        filter_parameters=filter_parameters,
    )


def epoch_of(
    data: NDArray[np.float64],
    *,
    rate_hz: float = RATE_HZ,
    filter_parameters: FilterParameters | None = None,
) -> Epoch:
    """An `Epoch` built directly, so that a test can choose its samples exactly."""
    n_samples = int(data.shape[1])
    return Epoch(
        trial=1,
        band="3.4-4.1",
        is_tutorial=False,
        block="main",
        span=SampleSpan(
            start=0,
            stop=n_samples,
            sampling_frequency_hz=rate_hz,
            requested_start_s=0.0,
            # A rate of zero is one of the refusals under test, and it has no duration in seconds.
            requested_end_s=(n_samples / rate_hz if rate_hz > 0.0 else 0.0),
        ),
        data=data,
        provenance=provenance(int(data.shape[0]), rate_hz, filter_parameters),
        dropped=DroppedSamples(
            samples=0, annotations=0, straddling=0, lines=(), window_samples=n_samples
        ),
    )


def cut_recording(total_samples: int = 50_000, *, baseline_start_s: float = 10.0) -> Epochs:
    """`PRD-002`'s own path, so that `RF-1` is asserted over what that layer really emits."""
    data = sinusoids((10.0, 20.0, 30.0), (1.0, 2.0, 0.5), total_samples)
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
    return epoch_recording(
        Samples(
            source=RECORDING,
            data=data,
            channel_names=NAMES,
            channel_units=tuple("V" for _ in NAMES),
            sampling_frequency_hz=RATE_HZ,
        ),
        TrialTable(source=EVENTS, trials=(trial,), tutorial=TutorialItems.INCLUDED, blocks=()),
        BaselineWindow(
            start_s=baseline_start_s,
            end_s=baseline_start_s + 60.0,
            marker=ADMISSIBLE_MARKER,
            source=EVENTS,
        ),
        participant="sub-001",
        dataset="DS-003",
        dataset_version="v1.1.0",
        dropouts=Dropouts(source=EVENTS, items=()),
    )


def welch_keywords() -> set[str]:
    """The keywords the module's own call to `welch` passes, read out of its source."""
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "welch"
    ]
    assert len(calls) == 1, f"expected exactly one call to welch in {MODULE}, found {len(calls)}"
    return {keyword.arg for keyword in calls[0].keywords if keyword.arg is not None}


# --- CA-12: every value, asserted where it is set ------------------------------------------


@pytest.mark.parametrize("name", sorted(EXPECTED), ids=sorted(EXPECTED))
def test_every_one_of_the_ten_fields_is_the_one_rf_15_states(name: str) -> None:
    """`CA-12`. A `scipy` release that moves a default breaks this instead of a figure.

    The seven that the referent inherits are the reason this test exists: its `requirements.txt`
    says `scipy>=1.10` unpinned, and the values were read against 1.18.1 with nothing checking that
    any has been stable since. Here they are a statement, and a statement can be wrong out loud.
    """
    assert getattr(WELCH, name) == EXPECTED[name]


def test_they_live_in_one_constant_and_not_in_an_argument_any_caller_passes() -> None:
    """`RF-15` in `RF-7`'s shape: there is nothing for a caller to choose, so nothing to get wrong.

    `filters.py` made the filter's parameters a declaration; this is the same one layer up. The
    signature is the assertion: a `parameters` argument, even with a default, is a door through
    which a figure could be computed under values nobody declared.
    """
    parameters = inspect.signature(estimate_spectrum).parameters
    assert list(parameters) == ["segment"], (
        "estimate_spectrum takes an argument other than the segment. RF-15 asks that its "
        "values not be an argument any caller passes."
    )


# RF-15's corrected note of 2026-12-27 says three counts are in play and each is right about
# something different. There is a fourth, and the absence of this test is what let a stale
# hand-over note report the difference between two of them as a contradiction in PRD-003 on
# 2026-12-28. Q-014's option D over its option C, applied to a count: checkable over the output.
INHERITED_FROM_SCIPY: frozenset[str] = frozenset(
    {"window", "noverlap", "nfft", "detrend", "return_onesided", "scaling", "average"}
)


def test_the_four_counts_of_rf_15_are_each_right_about_something_different() -> None:
    """`CA-12`'s eight and `#117`'s nine are not a contradiction, and this says so in numbers.

    **Seven** are what the referent inherits from `scipy`, which is why `RF-15` writes them down at
    all - its `requirements.txt` says `scipy>=1.10` unpinned. **Eight** are the `scipy` parameters
    this constant fixes, `CA-12`'s count, the seven plus `nperseg`, which the referent computes
    rather than inherits. **Nine** are the keys `declared()` hands a report, the eight plus the
    estimator's name. **Ten** are the fields the constant carries to express them, the nine plus
    one, because `nperseg` takes two - a segment in seconds and a floor in samples - and resolves
    to one parameter.

    None of the four is the wrong number for what it counts, and no figure changes under any of
    them. `RF-15` records all four in prose; this records them where a reader cannot misquote them.
    """
    declared = dict(WELCH.declared())
    fields = {f.name for f in dataclasses.fields(WELCH)} - {"source"}
    scipy_parameters = set(declared) - {"estimator"}

    assert len(declared) == 9, f"declared() hands a report {len(declared)} keys, not 9: {declared}"
    assert len(scipy_parameters) == 8, (
        f"RF-15 fixes {len(scipy_parameters)} scipy parameters, not 8"
    )
    assert len(fields) == 10, f"the constant carries {len(fields)} fields beside its source, not 10"
    assert len(EXPECTED) == len(fields), "EXPECTED and the constant disagree on what RF-15 holds"

    assert INHERITED_FROM_SCIPY.issubset(scipy_parameters), (
        "the seven the referent inherits are not a subset of the eight this constant fixes"
    )
    assert scipy_parameters - INHERITED_FROM_SCIPY == {"nperseg"}, (
        "the one parameter the referent computes rather than inherits is nperseg, and only that one"
    )
    assert "estimator" in fields and "estimator" in declared, (
        "the ninth key and the tenth field are the estimator's name; RF-15 requires it be stated"
    )


def test_the_declaration_names_every_parameter_including_the_expression() -> None:
    declared = WELCH.declared()
    assert declared["estimator"] == "Welch"
    assert declared["nperseg"] == "min(n_samples, max(int(round(sfreq * 2)), 64))"
    assert declared["noverlap"] == "nperseg // 2"
    assert declared["window"] == "hann_periodic"
    assert declared["nfft"] == "nperseg"
    assert declared["detrend"] == "constant"
    assert declared["scaling"] == "density"
    assert declared["return_onesided"] == "True"
    assert declared["average"] == "mean"


def test_the_declaration_names_the_decision_that_made_it() -> None:
    """A value without its reason is a default with a longer name."""
    assert "RF-15" in WELCH.source
    assert "2026-12-24" in WELCH.source, "the owner's answer to section 8 A carries its date"
    assert "57ff65f5" in WELCH.source, "and the checksum of the file the parameters were read from"
    assert "scipy>=1.10" in WELCH.source, "and why seven of them are written rather than inherited"


def test_the_call_passes_every_parameter_and_leaves_none_to_the_library() -> None:
    """`CA-12`'s second failure and `CA-15`'s third, which output cannot see.

    A call that passes only the referent's four arguments returns **the same numbers** under
    `scipy` 1.18.1 and different ones under a release that moves a default. So the check is over
    the call itself: every keyword of `EXPECTED_KEYWORDS` is passed, by name, at the one call site.
    """
    passed = welch_keywords()
    missing = sorted(EXPECTED_KEYWORDS - passed)
    assert missing == [], (
        f"the call to welch leaves these to the library: {missing}. RF-15 states all of them, "
        "because inherited a dependency upgrade moves a published number and nothing fails."
    )


def test_the_call_passes_the_declared_values_and_not_literals_of_its_own() -> None:
    """One place means one place: the call reads `WELCH`, so the constant cannot be decoration."""
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    call = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "welch"
    )
    from_the_constant = {
        keyword.arg
        for keyword in call.keywords
        if isinstance(keyword.value, ast.Attribute)
        and isinstance(keyword.value.value, ast.Name)
        and keyword.value.value.id == "WELCH"
    }
    assert {"window", "detrend", "scaling", "return_onesided", "average"} <= from_the_constant, (
        "these keywords are literals at the call site rather than readings of WELCH, so the "
        "constant and the call could disagree and both look right"
    )


# --- CA-12: the grid the segment fixes ------------------------------------------------------


def test_the_segment_is_the_referents_own_expression_at_250_hz() -> None:
    assert WELCH.nperseg_for(EPOCH_SAMPLES, RATE_HZ) == 500, "2.0 s at 250 Hz"
    assert WELCH.nperseg_for(FOOTING_SAMPLES, RATE_HZ) == 500, "the min never binds the 60 s window"


def test_the_expressions_floor_and_cap_both_bind_where_they_should() -> None:
    """`max(..., 64)` and `min(n_samples, ...)` are not decoration: each has a case."""
    assert WELCH.nperseg_for(10_000, 10.0) == 64, (
        "a rate of 10 Hz wants 20 samples; the floor is 64"
    )
    assert WELCH.nperseg_for(300, RATE_HZ) == 300, "a segment shorter than 2 s caps at its length"


def test_the_grid_at_250_hz_is_half_a_hertz_with_251_bins_to_nyquist() -> None:
    """The arithmetic verified on 2026-12-24, now asserted over the estimator's own output."""
    spectrum = estimate_spectrum(epoch_of(sinusoids((10.0,), (1.0,), EPOCH_SAMPLES)))
    assert spectrum.nperseg == 500
    assert spectrum.nfft == 500
    assert spectrum.noverlap == 250, "50 % of 500, which is what scipy would have defaulted to"
    assert spectrum.resolution_hz == 0.5
    assert spectrum.n_bins == 251
    assert spectrum.frequencies_hz[0] == 0.0
    assert spectrum.frequencies_hz[-1] == 125.0 == spectrum.nyquist_hz
    np.testing.assert_allclose(np.diff(spectrum.frequencies_hz), 0.5)


@pytest.mark.parametrize(
    ("n_samples", "segments"),
    [(EPOCH_SAMPLES, 5), (FOOTING_SAMPLES, 59), (14_999, 58)],
    ids=["epoch-1500", "footing-15000", "sub-003-truncated-14999"],
)
def test_the_segments_averaged_are_five_for_an_epoch_and_fifty_nine_for_a_footing(
    n_samples: int, segments: int
) -> None:
    """The asymmetry `RF-17` inherits, counted here rather than assumed.

    `sub-003`'s footing is 14,999 samples because `RF-10` truncated it so that it shares no sample
    with a labelled window, and one sample fewer is one segment fewer.
    """
    assert WELCH.segments_in(n_samples, 500) == segments
    spectrum = estimate_spectrum(epoch_of(sinusoids((10.0,), (1.0,), n_samples)))
    assert spectrum.n_segments == segments


def test_the_two_grids_coincide_exactly_which_is_what_makes_a_later_ratio_defined() -> None:
    """The same `nperseg` serves both, so the bins are the same bins and not merely similar."""
    epoch = estimate_spectrum(epoch_of(sinusoids((10.0,), (1.0,), EPOCH_SAMPLES)))
    footing = estimate_spectrum(epoch_of(sinusoids((10.0,), (1.0,), FOOTING_SAMPLES)))
    np.testing.assert_array_equal(epoch.frequencies_hz, footing.frequencies_hz)
    assert epoch.n_segments == 5
    assert footing.n_segments == 59, "the same grid, and not the same variance"


# --- the synthetic signal: known sinusoids, known level -------------------------------------


def test_each_known_sinusoid_peaks_in_its_own_bin() -> None:
    data = sinusoids((10.0, 20.0, 30.0), (1.0, 2.0, 0.5), EPOCH_SAMPLES)
    spectrum = estimate_spectrum(epoch_of(data))
    peaks = spectrum.frequencies_hz[np.argmax(spectrum.density, axis=1)]
    np.testing.assert_array_equal(peaks, np.array([10.0, 20.0, 30.0]))


def test_the_density_integrates_to_the_signals_variance_which_is_what_density_means() -> None:
    """`scaling="density"` asserted as the identity it is, over the **whole** spectrum.

    This is not a band power and names no band: `RF-2`'s five bands are story `#118`'s and appear
    nowhere in this suite. What is checked here is the unit - the integral of a V²/Hz density over
    the whole frequency axis is the signal's variance in V², and a sinusoid of amplitude `a` has
    variance `a**2 / 2`. Under `scaling="spectrum"` the same integral is wrong by the window's
    equivalent noise bandwidth, which is exactly why the scaling is one of RF-15's values.
    """
    data = sinusoids((10.0, 20.0, 30.0), (1.0, 2.0, 0.5), EPOCH_SAMPLES)
    spectrum = estimate_spectrum(epoch_of(data))
    integrated = np.trapezoid(spectrum.density, spectrum.frequencies_hz, axis=1)
    np.testing.assert_allclose(integrated, np.array([0.5, 2.0, 0.125]), rtol=1e-6)


def test_the_estimate_is_bit_identical_from_the_same_samples() -> None:
    """`RNF-6`. Welch has no random component, and this is how that stays true."""
    data = sinusoids((10.0, 20.0), (1.0, 2.0), EPOCH_SAMPLES)
    first = estimate_spectrum(epoch_of(data))
    second = estimate_spectrum(epoch_of(data.copy()))
    np.testing.assert_array_equal(first.density, second.density)
    np.testing.assert_array_equal(first.frequencies_hz, second.frequencies_hz)


def test_a_rate_other_than_250_hz_moves_the_grid_with_it() -> None:
    """The grid is not a constant of this repository; it is `sfreq / nfft` and says so."""
    spectrum = estimate_spectrum(
        epoch_of(sinusoids((10.0,), (1.0,), 3_000), rate_hz=500.0),
    )
    assert spectrum.nperseg == 1_000, "2.0 s at 500 Hz"
    assert spectrum.resolution_hz == 0.5
    assert spectrum.n_bins == 501
    assert spectrum.nyquist_hz == 250.0


# --- RF-1: PRD-002's own types, and nothing else --------------------------------------------


def test_an_epoch_cut_by_prd_002_estimates_through_its_own_type() -> None:
    cut = cut_recording()
    spectrum = estimate_spectrum(cut.epochs[0])
    assert isinstance(spectrum, Spectrum)
    assert spectrum.n_samples == EPOCH_SAMPLES, "PRD-002's 6 s window at 250 Hz"
    assert spectrum.n_channels == len(NAMES)
    assert spectrum.channel_names == NAMES
    assert spectrum.n_segments == 5
    assert "trial 1 of sub-001" in spectrum.source


def test_the_reference_and_the_footing_estimate_too_and_say_which_they_are() -> None:
    """All three of `PRD-002`'s segments, because a feature layer consumes all three."""
    cut = cut_recording()
    reference = estimate_spectrum(cut.reference)
    footing = estimate_spectrum(footing_of(cut.reference))
    assert reference.n_samples == FOOTING_SAMPLES
    assert reference.n_segments == 59
    assert "reference of sub-001" in reference.source
    assert "footing of sub-001" in footing.source
    np.testing.assert_array_equal(reference.density, footing.density)


def test_the_spectrum_states_what_estimated_it() -> None:
    declared = estimate_spectrum(cut_recording().epochs[0]).declared()
    assert declared["estimator"] == "Welch"
    assert declared["nperseg_samples"] == "500"
    assert declared["noverlap_samples"] == "250"
    assert declared["segments_averaged"] == "5"
    assert declared["resolution_hz"] == "0.5"
    assert declared["bins"] == "251"
    assert declared["unit"] == "V**2/Hz"
    assert declared["source"].startswith("trial 1 of sub-001")


# --- what is not a signal, refused with its reason -------------------------------------------


def test_a_segment_with_no_sample_is_refused() -> None:
    with pytest.raises(SpectrumError) as raised:
        estimate_spectrum(epoch_of(np.zeros((3, 0), dtype=np.float64)))
    assert "no sample" in "; ".join(raised.value.problems)


def test_a_rate_at_or_below_zero_is_refused() -> None:
    with pytest.raises(SpectrumError) as raised:
        estimate_spectrum(epoch_of(sinusoids((10.0,), (1.0,), 600), rate_hz=0.0))
    assert "at or below zero" in "; ".join(raised.value.problems)


# --- the scope boundary, asserted rather than promised ---------------------------------------


def test_the_spectrum_carries_the_filter_its_samples_declared_and_judges_nothing_by_it() -> None:
    """`RF-5`'s first leg, added 2026-12-27 by story `#120`: the filter comes **with** the samples.

    The attenuation a band-power figure carries is the measured response of the filter that produced
    it, so that filter has to reach the layer which builds the figure without any caller passing it.
    It is read off `segment.provenance` and nowhere else - `estimate_spectrum` still takes one
    argument - and **nothing here draws a consequence from it**: a spectrum is not a feature, so an
    unfiltered one is estimated and carries `None`, which means unfiltered and not unknown. What
    that costs is decided one layer up, where `bands.band_powers` refuses it.
    """
    assert tuple(inspect.signature(estimate_spectrum).parameters) == ("segment",)

    filtered = estimate_spectrum(
        epoch_of(sinusoids((10.0,), (1.0,), 1_500)[:1], filter_parameters=DS003_FILTER)
    )
    assert filtered.filter_parameters == DS003_FILTER
    assert filtered.declared()["filter"] == str(DS003_FILTER)
    assert "zero-phase" in filtered.declared()["filter"]

    unfiltered = estimate_spectrum(epoch_of(sinusoids((10.0,), (1.0,), 1_500)[:1]))
    assert unfiltered.filter_parameters is None
    assert unfiltered.declared()["filter"] == "unfiltered"
    assert unfiltered.density.shape == filtered.density.shape


def test_this_module_names_no_frequency_band_and_integrates_no_band_power() -> None:
    """*A PSD is not a feature, and this story stops at the array.*

    `RF-2`'s five band names belong to story `#118` and the integral to `#119`. A story that
    quietly does the next story's work is a scope change made in code, which `CLAUDE.md` reserves
    to the owner - so the boundary is a test and not a sentence in a pull request.
    """
    source = SOURCE.read_text(encoding="utf-8")
    tree = ast.parse(source)
    names = {
        node.id if isinstance(node, ast.Name) else node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Name | ast.Attribute)
    } | {
        target.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name)
    }
    bands = {"delta", "theta", "alpha", "beta", "highbeta"}
    assert names & bands == set(), f"this module names a frequency band: {sorted(names & bands)}"
    assert not {"trapezoid", "trapz"} & names, "this module integrates a band power"
    assert "MEASURED_RESPONSE" not in names, "the attenuation is story #120's, carried with a band"


# --- #154: the prose, because that is where the miscount lived ----------------------------


COUNT_WORDS = {7: "seven", 8: "eight", 9: "nine", 10: "ten"}
"""The English words for the four counts, so that a test can look for one of them in prose."""


def test_the_prose_of_this_module_counts_the_same_as_its_code() -> None:
    """`#154`. The four counts above are asserted over objects, and objects were never wrong.

    The miscount lived in **prose** for two days: `PRD-003` corrected `RF-15`'s note from 8 to 7
    inherited on 2026-12-27, and `spectra.py` went on saying 8 four times - three in its docstring
    and once inside `WELCH.source`, two sentences after that same string says seven. Every
    assertion in this file passed throughout, because none of them reads the file.

    So this one does, and its rule is blunt on purpose: the module says **seven** where it names
    what the referent inherits, and the word for 8 appears nowhere in it. The count is not typed
    here either - it comes from `INHERITED_FROM_SCIPY`, which the test above ties to the signature.
    """
    source = SOURCE.read_text(encoding="utf-8")
    inherited = COUNT_WORDS[len(INHERITED_FROM_SCIPY)]

    assert f"the {inherited} that were inherited" in source, (
        f"the module's own heading no longer says {inherited} are inherited"
    )
    assert f"The other {inherited} are `scipy`'s" in source, (
        f"the module no longer says the other {inherited} are scipy's defaults"
    )
    assert f"one of the {inherited} was verified stable" in source, (
        "WELCH.source no longer says how many of them were not verified stable since 1.10"
    )

    word_for_eight = re.compile(rf"\b{COUNT_WORDS[8]}\b", flags=re.IGNORECASE)
    offenders = [
        number for number, line in enumerate(source.splitlines(), 1) if word_for_eight.search(line)
    ]
    assert offenders == [], (
        f"spectra.py uses the word for 8 at line(s) {offenders}. CA-12's 8 is a real count and it "
        "belongs in RF-15 or beside the other three in "
        "test_the_four_counts_of_rf_15_are_each_right_about_something_different, where it cannot "
        "be read as the number the referent inherits"
    )
