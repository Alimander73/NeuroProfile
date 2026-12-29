"""The spectrum of one segment, with every parameter that produced it named here.

Story `#117` of `PRD-003`, requirements `RF-15`, `RF-18` and `RF-1`, criteria `CA-12` and `CA-15`.
The first number this repository computes from a sample.

## Nine values in one place, because the seven that were inherited are the risk

The referent's `stage4_extract_features.py` calls `scipy.signal.welch` once, at its line 370, and
**passes four arguments** - the data, `fs`, `nperseg` and `axis`. The other seven are `scipy`'s
defaults, its own `requirements.txt` says `scipy>=1.10` unpinned, and the values those seven resolve
to were read against **this repository's `scipy` 1.18.1** with no verification that any of them has
been stable since 1.10. Inherited, a dependency upgrade moves a published number and nothing fails.
Written, a test fails instead. That is the owner's answer to `PRD-003` §8 A, and the precedent is
`RF-7`: `filters.py` made the filter's parameters a declaration rather than an argument any caller
passes, and `WELCH` below is the same shape one layer up.

Four counts are in play around `RF-15` and each is right about a different thing. `RF-15`'s own
note reconciles them and `tests/test_spectra.py` asserts all four over the objects below, where no
number can be misquoted. That is not where the miscount lived: for two days after `PRD-003`
corrected its note to seven, this prose still put the inherited count at **8** - four times: three
in this docstring, and once inside `WELCH.source`, two sentences after that same string says
seven. No assertion over an object could see it (`#154`, 2026-12-29), so one reads this text
instead, and the rule it keeps is blunt on purpose: **the English word for 8 appears nowhere in
this file**. A sentence that needs that word belongs in `RF-15` or in that test, beside the other
three counts.

So `estimate_spectrum` takes **no parameter argument at all**. There is nothing for a caller to
choose and therefore nothing to get wrong, and `tests/test_spectra.py` asserts over this source that
the call below passes every one of the nine rather than leaving one to the library.

## `scipy` at one call site, which is not a third MNE one

`RF-18`, the owner's answer to §8 D: `scipy` computes the PSD, declared in `pyproject.toml` by this
story (`ADR-0002` point 6, the shape issue `#78` found in `tzdata`), and called from this module and
nowhere else - asserted the way `MNE_ALLOWED` asserts MNE's two call sites. **`ADR-0006` is not
amended and `MNE_ALLOWED` has not grown**: the referent computes no spectrum through MNE, so the
argument that decided that ADR - match the application and not only the parameters - points here at
`scipy`. `welch` takes a numpy array and returns numpy arrays, so nothing of its own crosses into
this package to be contained in the first place.

## Where this stops

**At the array.** No band is named here, no band power is integrated, no attenuation is carried,
no epoch is rejected and no footing is touched: those are stories `#118` to `#122` of this epic and
each has requirements of its own. A PSD is not a feature.

What it refuses is only what is not a signal - a segment with no samples, no channels, or a sampling
frequency that is not positive. **`Q-007`'s rejection rule is deliberately not applied here**: an
epoch above 35 dropped samples or 100 µV RMS is story `#122`'s business, and a spectrum estimated
from a bad epoch is a number this module computes and that story's layer refuses to report.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

# The one import of scipy in this package, and `tests/test_layer_boundaries.py` asserts that it is
# the only one. The ignore is the same shape `filtering.py` carries for MNE: scipy ships no type
# information, `mypy` is strict with no per-file exceptions, and an inline ignore at the call site
# is narrower than a stub package or a configuration exception would be. What the ignore hides is
# `welch`'s signature alone; what it returns is immediately `np.asarray`-ed into this module's own
# types, so nothing untyped travels.
from scipy.signal import welch  # type: ignore[import-untyped]

from neuroprofile.signal.filters import FilterParameters
from neuroprofile.signal.normalisation import Footing
from neuroprofile.signal.windows import Epoch, Reference

__all__ = [
    "WELCH",
    "Spectrum",
    "SpectrumError",
    "WelchParameters",
    "estimate_spectrum",
]


class SpectrumError(ValueError):
    """This segment is not a signal a spectrum can be estimated from, with every reason at once."""

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source}:\n{listing}")


@dataclass(frozen=True, slots=True)
class WelchParameters:
    """`RF-15`'s estimator and every parameter it uses, declared apart from estimating anything.

    `nperseg` is not a value here but the referent's own **expression**, because the segment length
    depends on the array it is given: `min(n_samples, max(int(round(sfreq * 2.0)), 64))`. The three
    constants that expression is made of - the 2.0 s, the floor of 64 samples, and the cap at the
    segment's own length - are fields, so a test can assert each of them where it is set.
    """

    estimator: str
    segment_s: float
    minimum_segment_samples: int
    overlap_fraction: float
    window: str
    nfft_equals_nperseg: bool
    detrend: str
    scaling: str
    return_onesided: bool
    average: str
    source: str

    def nperseg_for(self, n_samples: int, sampling_frequency_hz: float) -> int:
        """The referent's line 369, as it is written there and not as it was summarised.

        `min` only binds the short segment: at 250 Hz this is 500 samples for the 1,500-sample
        epoch and 500 again for the 60 s reference window, which is what makes the two frequency
        grids coincide exactly.
        """
        wanted = max(
            int(round(sampling_frequency_hz * self.segment_s)), self.minimum_segment_samples
        )
        return min(n_samples, wanted)

    def noverlap_for(self, nperseg: int) -> int:
        """What `scipy` would have defaulted to, computed here instead: `nperseg // 2`."""
        return int(nperseg * self.overlap_fraction)

    def nfft_for(self, nperseg: int) -> int:
        """No zero padding: the transform is the segment's own length.

        There is no second branch because no second value was decided. A padded transform would
        interpolate the grid without adding information, and it is a new decision with its own
        reason rather than a parameter this one leaves open.
        """
        if not self.nfft_equals_nperseg:
            raise NotImplementedError(
                "RF-15 declares nfft = nperseg; no padded alternative has been decided"
            )
        return nperseg

    def segments_in(self, n_samples: int, nperseg: int) -> int:
        """How many segments are averaged, which is **not** the same for an epoch and a footing.

        5 for the 1,500-sample epoch and 59 for the 15,000-sample reference window at 250 Hz - 58
        for `sub-003`'s truncated 14,999. The two estimates share a grid and not a variance, and
        `RF-17`'s operator inherits that asymmetry; naming it is all this module does about it.
        """
        step = self.noverlap_for(nperseg)
        if nperseg > n_samples or step <= 0:
            return 1
        return 1 + (n_samples - nperseg) // step

    def resolution_hz(self, nfft: int, sampling_frequency_hz: float) -> float:
        """The grid the segment fixes: 0.5 Hz at 250 Hz with an `nfft` of 500."""
        return sampling_frequency_hz / nfft

    def declared(self) -> Mapping[str, str]:
        """The nine values as text, for a report that has to say what estimated its numbers."""
        return {
            "estimator": self.estimator,
            "nperseg": (
                f"min(n_samples, max(int(round(sfreq * {self.segment_s:g})), "
                f"{self.minimum_segment_samples}))"
            ),
            "noverlap": f"nperseg // {int(1.0 / self.overlap_fraction)}",
            "window": self.window,
            "nfft": "nperseg",
            "detrend": self.detrend,
            "scaling": self.scaling,
            "return_onesided": str(self.return_onesided),
            "average": self.average,
        }

    def __str__(self) -> str:
        return (
            f"{self.estimator}, {self.segment_s:g} s segments "
            f"(at least {self.minimum_segment_samples} samples) overlapping "
            f"{self.overlap_fraction:.0%}, {self.window} window, nfft = nperseg, "
            f"detrend {self.detrend}, {self.scaling} scaling, "
            f"{'one-sided' if self.return_onesided else 'two-sided'}, "
            f"segments averaged by the {self.average}"
        )


WELCH = WelchParameters(
    estimator="Welch",
    segment_s=2.0,
    minimum_segment_samples=64,
    overlap_fraction=0.5,
    window="hann_periodic",
    nfft_equals_nperseg=True,
    detrend="constant",
    scaling="density",
    return_onesided=True,
    average="mean",
    source=(
        "RF-15, the owner's answer to PRD-003 section 8 A on 2026-12-24: option A1 with the "
        "parameters stated. The estimator and the segment expression are the referent's own, read "
        "first-hand on 2026-12-23 from analysis_pipeline/stage4_extract_features.py, 45,073 B, "
        "sha256 57ff65f5dcee6a16f12e944d68422c88c9c3188d1a923faa19902efd2ccf5757, lines 369-370, "
        "recorded in docs/logbook/2026-12/2026-12-23T1012-stage4-read-first-hand.md. The other "
        "seven are what scipy 1.18.1 defaults to and what that file therefore ran with - written "
        "here rather than inherited, because its requirements.txt says scipy>=1.10 unpinned and no "
        "one of the seven was verified stable since 1.10. These are the referent's parameters as "
        "they resolve with scipy 1.18.1, which is a narrower claim than the referent's parameters, "
        "and they do not change without reopening section 8 A"
    ),
)
"""`RF-15`'s nine values, in one place. Not defaults: a decision, with the decision's name on it."""


@dataclass(frozen=True, slots=True)
class Spectrum:
    """One segment's power spectral density, carrying what estimated it.

    `density` is `(channels, bins)` in `channel_names`' order, in V²/Hz where the samples were in
    V - which is what `scaling="density"` means, and is why the scaling is one of the nine values
    rather than a default. `frequencies_hz` is the grid both sides of a later ratio have to share.

    `filter_parameters` was added 2026-12-27 by story `#120` for `RF-5`: the attenuation a
    band-power figure carries is the measured response of **the filter that produced its samples**,
    so that filter has to reach the layer that builds the figure without any caller passing it. It
    is read off `segment.provenance` here and nowhere else. `None` means **unfiltered** and not
    unknown, as it does in `windows.Provenance`; this module draws no consequence from either,
    because a spectrum is not a feature.
    """

    frequencies_hz: NDArray[np.float64]
    density: NDArray[np.float64]
    channel_names: tuple[str, ...]
    sampling_frequency_hz: float
    n_samples: int
    nperseg: int
    noverlap: int
    nfft: int
    n_segments: int
    parameters: WelchParameters
    filter_parameters: FilterParameters | None
    source: str

    @property
    def n_channels(self) -> int:
        return int(self.density.shape[0])

    @property
    def n_bins(self) -> int:
        return int(self.frequencies_hz.shape[0])

    @property
    def resolution_hz(self) -> float:
        return self.parameters.resolution_hz(self.nfft, self.sampling_frequency_hz)

    @property
    def nyquist_hz(self) -> float:
        return self.sampling_frequency_hz / 2.0

    def declared(self) -> Mapping[str, str]:
        """What produced these numbers, in words, for a report that has to state its estimator."""
        stated = dict(self.parameters.declared())
        stated.update(
            {
                "nperseg_samples": str(self.nperseg),
                "noverlap_samples": str(self.noverlap),
                "nfft_samples": str(self.nfft),
                "segments_averaged": str(self.n_segments),
                "resolution_hz": f"{self.resolution_hz:g}",
                "bins": str(self.n_bins),
                "sampling_frequency_hz": f"{self.sampling_frequency_hz:g}",
                "filter": (
                    "unfiltered" if self.filter_parameters is None else str(self.filter_parameters)
                ),
                "unit": "V**2/Hz",
                "source": self.source,
            }
        )
        return stated

    def __str__(self) -> str:
        return (
            f"spectrum of {self.source}: {self.n_channels} x {self.n_bins} bins at "
            f"{self.resolution_hz:g} Hz to {self.nyquist_hz:g} Hz, "
            f"{self.n_segments} segment(s) of {self.nperseg} samples averaged"
        )


def estimate_spectrum(segment: Epoch | Reference | Footing) -> Spectrum:
    """The Welch PSD of one of `PRD-002`'s segments, under `WELCH` and under nothing else.

    `RF-1`: an `Epoch`, a `Reference` or a `Footing` in, an array out. No path is built, no file is
    opened and no network is reached. There is **no parameters argument**, because `RF-15` asks that
    the nine values not be an argument any caller passes.
    """
    data = np.asarray(segment.data, dtype=np.float64)
    source = _what_it_is(segment)
    sampling_frequency_hz = segment.provenance.sampling_frequency_hz
    _check(data, sampling_frequency_hz, source)

    n_samples = int(data.shape[1])
    nperseg = WELCH.nperseg_for(n_samples, sampling_frequency_hz)
    noverlap = WELCH.noverlap_for(nperseg)
    nfft = WELCH.nfft_for(nperseg)

    # RF-15's nine, every one of them passed. The referent passes four of these and inherits the
    # rest; tests/test_spectra.py reads this call and fails if a keyword leaves this list.
    frequencies, density = welch(
        data,
        fs=sampling_frequency_hz,
        window=WELCH.window,
        nperseg=nperseg,
        noverlap=noverlap,
        nfft=nfft,
        detrend=WELCH.detrend,
        return_onesided=WELCH.return_onesided,
        scaling=WELCH.scaling,
        axis=1,
        average=WELCH.average,
    )
    return Spectrum(
        frequencies_hz=np.asarray(frequencies, dtype=np.float64),
        density=np.asarray(density, dtype=np.float64),
        channel_names=tuple(segment.provenance.channel_names),
        sampling_frequency_hz=sampling_frequency_hz,
        n_samples=n_samples,
        nperseg=nperseg,
        noverlap=noverlap,
        nfft=nfft,
        n_segments=WELCH.segments_in(n_samples, nperseg),
        parameters=WELCH,
        # RF-5, added 2026-12-27 by story #120: the filter the samples already carry, read off the
        # provenance and not from an argument. `None` means unfiltered and not unknown, which is
        # windows.Provenance's own distinction; what a figure without a filter costs is decided one
        # layer up, where the attenuation is carried.
        filter_parameters=segment.provenance.filter_parameters,
        source=source,
    )


def _what_it_is(segment: Epoch | Reference | Footing) -> str:
    """Name what was handed over in the caller's terms, so a report can say what it estimated."""
    participant = segment.provenance.participant
    if isinstance(segment, Epoch):
        return f"trial {segment.trial} of {participant}, band {segment.band}"
    if isinstance(segment, Reference):
        return f"reference of {participant} from {segment.marker!r}"
    return f"footing of {participant} from {segment.marker!r}"


def _check(data: NDArray[np.float64], sampling_frequency_hz: float, source: str) -> None:
    """What is not a signal, refused with every reason at once. Nothing here judges quality."""
    problems: list[str] = []
    if data.ndim != 2:
        problems.append(
            f"the samples are {data.ndim}-dimensional and a segment is (channels, samples), so "
            "there is no axis to estimate a spectrum along"
        )
    else:
        if data.shape[0] < 1:
            problems.append("the segment holds no channel, so there is nothing to estimate")
        if data.shape[1] < 1:
            problems.append("the segment holds no sample, so there is nothing to estimate")
    if sampling_frequency_hz <= 0.0:
        problems.append(
            f"the sampling frequency is {sampling_frequency_hz:g} Hz, and a frequency axis cannot "
            "be built from a rate at or below zero"
        )
    if problems:
        raise SpectrumError(source, problems)
