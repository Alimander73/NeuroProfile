"""Applying the filter: the second of `ADR-0006`'s two call sites, and the last one.

Story `#61` of `PRD-002`, requirement `RF-7`. `filters.py` says what the filter **is**; this module
is the only place in `signal/` that calls MNE, and it calls the one function that takes an array and
returns an array - `mne.filter.filter_data`. No MNE object is created, so the package's promise that
none crosses into it stays literally true, and `tests/test_layer_boundaries.py` lists this file in
`MNE_ALLOWED` for the same reason it lists the reader.

## Filtering comes before cutting

The continuous recording is filtered and the windows are cut out of the result, not the other way
round: an IIR filter run over a six-second window would carry that window's edges into its own
output, and a zero-phase pass would carry them in from both ends. The referent does the same -
`stage2_preprocess.py` filters the raw recording and `stage3` epochs what comes out.

## Only the channels the filter was declared for

The owner decided this on 2026-12-13, option A, after the measurement that prompted it: `DS-003`
declares **19 EEG channels and five that are not** - `D1` is ECG and `D2`-`D5` are MISC, with no
unit at all - and `D4` is a constant, `D3` and `D5` sit at a rail for most of the recording. A
band-pass over a constant returns zeros, which look exactly like clean signal. So this filters the
channels `channels.tsv` declares as the filter's `channel_type` and **says which rows it left**.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace

import mne  # type: ignore[import-untyped]
import numpy as np
from numpy.typing import NDArray

from neuroprofile.data.brainvision import VOLTS, Samples
from neuroprofile.data.recordings import Channel
from neuroprofile.refusal import InvariantError, RefusalError
from neuroprofile.signal.filters import DS003_FILTER, FilteredSamples, FilterParameters, Phase

__all__ = ["MNE_PHASE", "FilterDeclarationError", "FilterError", "filter_samples"]

MNE_PHASE: Mapping[Phase, str] = {Phase.ZERO_PHASE: "zero", Phase.SINGLE_PASS: "forward"}
"""This declaration's phase, in MNE's own vocabulary. The mapping is the whole translation."""


class FilterError(RefusalError):
    """This signal cannot be filtered as declared, and the reason is every reason at once.

    A `RefusalError` since `#176`, and **only for the problems that are the recording's**: the
    counts that cannot be lined up, the names that disagree row by row, a montage with nothing
    declared `EEG`, a unit that is not volts, a channel holding values that are not finite, and a
    low-pass at or above **this recording's** Nyquist frequency.
    """

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source}:\n{listing}")


class FilterDeclarationError(InvariantError):
    """The declaration contradicts itself, which is this repository's mistake and not a file's.

    `#176`'s six-three split, decided by the owner on 2026-12-30. Three of `_check_parameters`'
    four problems are about `FilterParameters` alone - an order below 1, a high-pass at or above
    its low-pass, a high-pass at or below zero - and `DS003_FILTER` is frozen while
    `reported_tables` passes no parameters, so they can only fail if the repository contradicts
    itself. Reporting that as *unusable input* would send a reader to inspect a file that is fine,
    which is the objection `#155` raised against catching `KeyError` at a command boundary.

    The fourth, the Nyquist check, stays a `FilterError`: it compares a frozen constant against
    **the recording's** sampling rate, so the recording is what makes it fail.
    """

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source}:\n{listing}")


def filter_samples(
    samples: Samples,
    channels: Sequence[Channel],
    parameters: FilterParameters = DS003_FILTER,
) -> FilteredSamples:
    """Filter the channels this declaration is for, and hand back what did it with them.

    `channels` is `channels.tsv` as `PRD-001` read it: the dataset's own statement of what each row
    is. This module reads no file and infers no type from a channel's name.
    """
    problems: list[str] = []
    declared: list[str] = []
    _check_parameters(parameters, samples, problems, declared)
    selected = _selected(samples, channels, parameters, problems)
    if declared:
        raise FilterDeclarationError(str(parameters), declared)
    if problems:
        raise FilterError(samples.source, problems)

    kept = tuple(index for index, _ in selected)
    data: NDArray[np.float64] = np.asarray(samples.data[list(kept)], dtype=np.float64)
    filtered: NDArray[np.float64] = np.asarray(
        mne.filter.filter_data(
            data,
            sfreq=samples.sampling_frequency_hz,
            l_freq=parameters.high_pass_hz,
            h_freq=parameters.low_pass_hz,
            method="iir",
            iir_params={"order": parameters.order, "ftype": "butter", "output": "sos"},
            phase=MNE_PHASE[parameters.phase],
            copy=True,
            verbose="error",
        ),
        dtype=np.float64,
    )
    narrowed = replace(
        samples,
        channel_names=tuple(samples.channel_names[index] for index in kept),
        channel_units=tuple(samples.channel_units[index] for index in kept),
        data=filtered,
    )
    return FilteredSamples(
        samples=narrowed,
        parameters=parameters,
        not_filtered=tuple(
            (channel.name, channel.type)
            for index, channel in enumerate(channels)
            if index not in set(kept)
        ),
    )


def _check_parameters(
    parameters: FilterParameters,
    samples: Samples,
    problems: list[str],
    declared: list[str],
) -> None:
    """Two lists, because the four problems are not all of one kind (`#176`).

    `problems` is what the **recording** makes wrong, `declared` what the **declaration** makes
    wrong. Only the Nyquist check belongs to the first: it is the one that reads the recording.
    """
    nyquist = samples.sampling_frequency_hz / 2.0
    if parameters.order < 1:
        declared.append(
            f"the declared order is {parameters.order}, and an order below 1 is not a filter"
        )
    if parameters.high_pass_hz >= parameters.low_pass_hz:
        declared.append(
            f"the declared band is {parameters.high_pass_hz:g}-{parameters.low_pass_hz:g} Hz, "
            "whose high-pass is at or above its low-pass, so it passes nothing"
        )
    if parameters.low_pass_hz >= nyquist:
        problems.append(
            f"the declared low-pass is {parameters.low_pass_hz:g} Hz and this recording samples at "
            f"{samples.sampling_frequency_hz:g} Hz, whose Nyquist frequency is {nyquist:g} Hz. "
            "A low-pass at or above Nyquist is not a band this signal can carry"
        )
    if parameters.high_pass_hz <= 0.0:
        declared.append(
            f"the declared high-pass is {parameters.high_pass_hz:g} Hz, and a high-pass at or "
            "below zero leaves the DC offset in - which is what RF-7's 2 Hz is there to remove"
        )


def _selected(
    samples: Samples,
    channels: Sequence[Channel],
    parameters: FilterParameters,
    problems: list[str],
) -> tuple[tuple[int, Channel], ...]:
    """The rows this filter is declared for, checked against what the dataset says they are."""
    if len(channels) != samples.n_channels:
        problems.append(
            f"channels.tsv describes {len(channels)} channels and this signal has "
            f"{samples.n_channels}, so the two cannot be lined up row by row"
        )
        return ()
    misnamed = [
        (index + 1, channel.name, samples.channel_names[index])
        for index, channel in enumerate(channels)
        if channel.name != samples.channel_names[index]
    ]
    if misnamed:
        problems.append(
            "channels.tsv and the signal disagree about which row is which channel: "
            + "; ".join(
                f"row {row} is {declared!r} there and {read!r} here"
                for row, declared, read in misnamed
            )
        )
        return ()

    selected = tuple(
        (index, channel)
        for index, channel in enumerate(channels)
        if channel.type == parameters.channel_type
    )
    if not selected:
        problems.append(
            f"no channel is declared as {parameters.channel_type!r} in channels.tsv, which lists "
            f"{sorted({channel.type for channel in channels})}, so this filter has nothing to "
            "filter. It does not fall back to filtering everything"
        )
        return ()
    wrong_unit = [
        (channel.name, samples.channel_units[index])
        for index, channel in selected
        if samples.channel_units[index] != VOLTS
    ]
    if wrong_unit:
        problems.append(
            f"these {parameters.channel_type} channels are not in {VOLTS}: "
            + ", ".join(f"{name} is in {unit!r}" for name, unit in wrong_unit)
            + ". Filtering a row whose unit is unknown produces a number in an unknown unit"
        )
    unfinite = [
        channel.name
        for index, channel in selected
        if not bool(np.isfinite(samples.data[index]).all())
    ]
    if unfinite:
        problems.append(
            f"these channels hold values that are not finite: {unfinite}. A zero-phase filter "
            "spreads one of those over the whole recording, forwards and backwards"
        )
    return selected
