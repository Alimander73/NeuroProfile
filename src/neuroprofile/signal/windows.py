"""Cutting a window out of a recording, and saying exactly which samples it was.

Story `#60` of `PRD-002`: requirements `RF-5`, `RF-8` in its remaining part, `RF-9`, `RF-10` and
`RNF-6`, with criteria `CA-4` and `CA-7`. The first segment of signal this repository produces.

Two things are cut here and they are **not the same kind of thing**. The epochs are the labelled
windows, `[cue - 6 s, cue)`, one per trial, carrying the band that `Q-002` made the first pipeline's
label. The reference is the baseline, `[marker, +60 s)`, one per participant — and `Q-011` settled
that it is **not a class**. `Reference` therefore has no band, no label and no class **as a matter
of its type**: the field does not exist, so the baseline cannot be appended to a list of labelled
epochs even by accident. `PRD-001`'s `CA-4` refuses `baseline` as a *value* of the label; this is
the same refusal one layer up, enforced by the shape of the data rather than by a check someone
must remember to run.

## The convention, decided here and stated once

A window given in seconds becomes a half-open range of sample indices: sample `i` sits at
`i / rate` seconds, and the window `[a, b)` holds exactly the samples whose instant falls in it, so
`start = ceil(a * rate)` and `stop = ceil(b * rate)`. `#59`'s windows are all 6.0 s and `DS-003`
samples at 250 Hz, so **all 1,260 calc windows come to exactly 1,500 samples** — measured, not
assumed; six seconds is a whole number of sample periods, so no rounding rule changes the count.

The exact rule is the one chosen because it is the rule under which `Q-015` was decided: it is what
makes *"a reference window and a labelled window share no sample"* decidable at all, since two
adjacent half-open windows under this rule can never share an index. A rule that rounded to the
nearest sample would minimise each edge's error and give away that guarantee.

What the referent's own code does is **not** known here. Its configuration declares
`window_mode: calc_fixed` and `fixed_window_s: 6.0`; its slicing was not read. This module therefore
claims agreement with `DS-003`'s published seconds, not with anybody's implementation.

Every span carries both the seconds it was **asked** for and the samples it **became**, because the
difference — up to one sample period, 4 ms here — is exactly the sort of silent drift this
repository exists to make visible.

## What it refuses

A window that would begin before the recording does, or end after it ends, with its reason
(`RF-8`). A reference that a labelled window would cut **in two**, which no participant of `DS-003`
does: shortening it at one end is `RF-10`'s instruction, and quietly dropping a hole out of the
middle is not. And nothing else: no rejection on quality — `Q-007` decided the thresholds on
2026-12-22 and this layer still only counts, which is `#62`'s — no resampling, no filtering. The
rate is reported, never changed.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace

import numpy as np
from numpy.typing import NDArray

from neuroprofile.data.brainvision import Samples
from neuroprofile.data.events import BaselineWindow, Dropouts
from neuroprofile.data.trials import Trial, TrialTable
from neuroprofile.refusal import InvariantError, RefusalError
from neuroprofile.signal.filters import FilteredSamples, FilterParameters

__all__ = [
    "TIMESTAMP_DECIMALS",
    "DroppedSamples",
    "Epoch",
    "Epochs",
    "Provenance",
    "Reference",
    "SampleSpan",
    "Truncation",
    "WindowError",
    "cut",
    "epoch_recording",
    "first_index_at_or_after",
    "span_of",
]

# A BIDS events table writes its onsets with six decimals, so a product of an onset and a rate
# cannot carry more precision than that. Rounding there removes binary noise - 66.0 * 250 coming
# out as 16499.999999999996 - without moving any boundary a dataset could really declare.
TIMESTAMP_DECIMALS = 6


class WindowError(RefusalError):
    """A window cannot be cut from this recording, and the reason is every reason at once."""

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source}:\n{listing}")


def first_index_at_or_after(second: float, rate_hz: float) -> int:
    """The index of the first sample at or after `second`. The convention, in one function."""
    return math.ceil(round(second * rate_hz, TIMESTAMP_DECIMALS))


@dataclass(frozen=True, slots=True)
class SampleSpan:
    """A half-open range of sample indices, beside the seconds it was asked for.

    `requested_*` is what the events table said; `start` and `stop` are what that became, and
    `realised_*` is where those samples actually sit. Keeping all three is the point: a window
    reported in seconds it does not occupy is a measurement nobody can check.
    """

    start: int
    stop: int
    sampling_frequency_hz: float
    requested_start_s: float
    requested_end_s: float

    @property
    def n_samples(self) -> int:
        return self.stop - self.start

    @property
    def realised_start_s(self) -> float:
        return self.start / self.sampling_frequency_hz

    @property
    def realised_end_s(self) -> float:
        return self.stop / self.sampling_frequency_hz

    @property
    def duration_s(self) -> float:
        return self.n_samples / self.sampling_frequency_hz

    @property
    def drift_s(self) -> float:
        """How far the first kept sample sits from the second that was asked for."""
        return self.realised_start_s - self.requested_start_s

    def indices(self) -> range:
        return range(self.start, self.stop)

    def shares(self, other: SampleSpan) -> bool:
        """Whether any one sample index belongs to both. `RF-10` is stated in exactly this."""
        return self.start < other.stop and other.start < self.stop

    def __str__(self) -> str:
        return (
            f"samples [{self.start}, {self.stop}) = "
            f"[{self.realised_start_s:.6f}, {self.realised_end_s:.6f}) s "
            f"for [{self.requested_start_s:.6f}, {self.requested_end_s:.6f}) s"
        )


def span_of(
    start_s: float,
    end_s: float,
    *,
    rate_hz: float,
    n_samples: int,
    source: str,
    what: str,
) -> SampleSpan:
    """Turn a window in seconds into the samples it is. `RF-8`'s remaining refusals live here."""
    problems: list[str] = []
    if end_s <= start_s:
        problems.append(
            f"the {what} window is [{start_s:.6f}, {end_s:.6f}) s, which ends at or before it "
            "starts, so there is no window to cut"
        )
    start = first_index_at_or_after(start_s, rate_hz)
    stop = first_index_at_or_after(end_s, rate_hz)
    if start < 0:
        problems.append(
            f"the {what} window starts at {start_s:.6f} s, which is sample {start} - before the "
            "recording does. RF-8: a window that begins before the recording is refused with its "
            "reason rather than silently shortened, because a shortened window is a different "
            "measurement wearing the same label"
        )
    if stop > n_samples:
        problems.append(
            f"the {what} window ends at {end_s:.6f} s, which is sample {stop}, and this recording "
            f"holds {n_samples} samples ({n_samples / rate_hz:.6f} s). The window reaches past the "
            "end of the recording"
        )
    if problems:
        raise WindowError(source, problems)
    return SampleSpan(
        start=start,
        stop=stop,
        sampling_frequency_hz=rate_hz,
        requested_start_s=start_s,
        requested_end_s=end_s,
    )


@dataclass(frozen=True, slots=True)
class Provenance:
    """Where an epoch came from. `RF-9`, and `CLAUDE.md`'s "nothing is invented" made structural.

    `dataset_version` arrives as **data**, from the manifest that `PRD-001` reads. This layer opens
    no file, so it cannot look the version up; an epoch without it is not reportable, and that is
    why the field has no default.

    `filter_parameters` is `None` when nothing was applied, and `None` means **unfiltered** - not
    "unknown". It is not an argument any caller passes: `epoch_recording` reads it off the signal it
    was handed, so an epoch cannot declare a filter it did not get or omit one it did. *Parameters
    that travel but do not match are worse than none.*

    `channel_units` is one unit per channel, in `channel_names`' order. It was a single string until
    2026-12-13, when `DS-003` turned out to declare five channels with no unit at all.
    """

    participant: str
    recording: str
    dataset: str
    dataset_version: str
    trials_source: str
    sampling_frequency_hz: float
    channel_names: tuple[str, ...]
    channel_units: tuple[str, ...]
    filter_parameters: FilterParameters | None = None

    @property
    def is_filtered(self) -> bool:
        return self.filter_parameters is not None

    def __str__(self) -> str:
        filtering = (
            "unfiltered"
            if self.filter_parameters is None
            else f"filtered: {self.filter_parameters}"
        )
        return (
            f"{self.participant} of {self.dataset} {self.dataset_version}, "
            f"{len(self.channel_names)} channels at {self.sampling_frequency_hz:g} Hz "
            f"in {', '.join(dict.fromkeys(self.channel_units))}, {filtering}"
        )


@dataclass(frozen=True, slots=True)
class DroppedSamples:
    """How much of a window the dataset itself marked as lost. `RF-6`: counted, never acted on.

    `samples` is what fell **inside this window**, not what the recording lost - the distinction the
    whole requirement rests on. An annotation that begins before the window and ends inside it
    counts for the part that is inside, and `straddling` says how many did that: a count that
    silently rounded a boundary annotation in or out would be the quietest way to be wrong here.

    Nothing in this type is a threshold and nothing reads it as one. `Q-007` - what makes a
    recording unusable - closed on 2026-12-22 above 35 dropped samples per epoch, and this layer
    still reports instead of rejecting: `CA-6` is unchanged, and the count below is the input that
    criterion is read from one layer later.
    """

    samples: int
    annotations: int
    straddling: int
    lines: tuple[int, ...]
    window_samples: int

    @property
    def fraction(self) -> float:
        """What share of the window the dataset marked as lost, between 0.0 and 1.0."""
        return self.samples / self.window_samples if self.window_samples else 0.0

    @property
    def any(self) -> bool:
        return self.samples > 0

    def __str__(self) -> str:
        if not self.samples:
            return f"no dropped samples in {self.window_samples}"
        return (
            f"{self.samples} of {self.window_samples} samples dropped "
            f"({100 * self.fraction:.2f}%), from {self.annotations} annotation"
            f"{'s' if self.annotations != 1 else ''}"
            f"{f', {self.straddling} straddling an edge' if self.straddling else ''}"
        )


@dataclass(frozen=True, slots=True)
class Epoch:
    """One labelled window of signal, and everything needed to say what it is."""

    trial: int
    band: str
    is_tutorial: bool
    block: str
    span: SampleSpan
    data: NDArray[np.float64]
    provenance: Provenance
    dropped: DroppedSamples

    @property
    def n_channels(self) -> int:
        return int(self.data.shape[0])

    @property
    def n_samples(self) -> int:
        return int(self.data.shape[1])

    def __str__(self) -> str:
        return (
            f"trial {self.trial} of {self.provenance.participant}, band {self.band}, "
            f"{self.n_channels} x {self.n_samples} at {self.span}; {self.dropped}"
        )


@dataclass(frozen=True, slots=True)
class Truncation:
    """A reference window that was shortened, saying so. `RF-10`'s second half.

    *A window that was shortened and does not say so is the silent difference this repository
    exists to refuse.*
    """

    samples: int
    against: tuple[int, ...]
    was: int

    def __str__(self) -> str:
        trials = ", ".join(str(trial) for trial in self.against)
        return (
            f"truncated by {self.samples} of {self.was} samples to share none with trial {trials}"
        )


@dataclass(frozen=True, slots=True)
class Reference:
    """The baseline window: a reference, and by construction never a class.

    There is no `band`, no `label` and no `condition` field, and there is not meant to be one.
    `Q-011` decided the baseline is not a class, and the cheapest way to keep a decision is to make
    the alternative unrepresentable.
    """

    marker: str
    span: SampleSpan
    data: NDArray[np.float64]
    provenance: Provenance
    dropped: DroppedSamples
    truncation: Truncation | None = None

    @property
    def n_samples(self) -> int:
        return int(self.data.shape[1])

    @property
    def was_truncated(self) -> bool:
        return self.truncation is not None

    def __str__(self) -> str:
        tail = "" if self.truncation is None else f", {self.truncation}"
        return f"reference from {self.marker!r} at {self.span}{tail}"


@dataclass(frozen=True, slots=True)
class Epochs:
    """Everything cut out of one recording: the labelled windows, and the reference beside them."""

    epochs: tuple[Epoch, ...]
    reference: Reference
    provenance: Provenance
    recording_dropouts: Dropouts

    def __len__(self) -> int:
        return len(self.epochs)

    def dropped_samples(self) -> int:
        """Dropped samples inside the labelled windows - **not** the recording's total."""
        return sum(epoch.dropped.samples for epoch in self.epochs)

    def epochs_with_dropouts(self) -> int:
        return sum(1 for epoch in self.epochs if epoch.dropped.any)

    def worst_dropout(self) -> int:
        return max((epoch.dropped.samples for epoch in self.epochs), default=0)

    def bands(self) -> tuple[str, ...]:
        return tuple(sorted({epoch.band for epoch in self.epochs}))

    def counts(self) -> dict[str, int]:
        counted: dict[str, int] = {}
        for epoch in self.epochs:
            counted[epoch.band] = counted.get(epoch.band, 0) + 1
        return counted

    def shares_with_reference(self) -> tuple[int, ...]:
        """The trials whose samples the reference also holds. `RF-10` says this must be empty."""
        return tuple(epoch.trial for epoch in self.epochs if epoch.span.shares(self.reference.span))


def cut(data: NDArray[np.float64], span: SampleSpan) -> NDArray[np.float64]:
    """Arrays in, arrays out: the `(channels, samples)` block this span names.

    The result is a **copy**, so an epoch never aliases the recording it came from: `RNF-6` asks for
    bit-identical output from the same input, and a view into a mutable array is not that.
    """
    block: NDArray[np.float64] = np.array(data[:, span.start : span.stop], dtype=np.float64)
    return block


def epoch_recording(
    signal: Samples | FilteredSamples,
    table: TrialTable,
    baseline: BaselineWindow,
    *,
    participant: str,
    dataset: str,
    dataset_version: str,
    dropouts: Dropouts,
) -> Epochs:
    """Cut every trial's calc window, and the reference beside them. The whole story in one call.

    `signal` is either what the reader produced or what the filter produced, and **that is where the
    provenance's filter comes from**. There is no parameter to pass and therefore none to get wrong:
    filtered samples arrive carrying the filter that made them, `RF-7`'s *declared equals applied*
    holds by construction, and raw samples declare themselves unfiltered because they are.

    `dropouts` has no default on purpose. `RF-6` counts what the dataset marked as lost inside every
    window, and a default of "none" would make the honest-looking way to report zero be to say
    nothing - so the annotations are required, and they are refused unless they come from the same
    events table as the trials.
    """
    samples, filter_parameters = _signal_and_filter(signal)
    if dropouts.source != table.source:
        # An `InvariantError` and not a `WindowError` since `#176`: both objects were read by the
        # layer above and handed in together, so two sources that disagree is this code pairing
        # them wrongly. No file can arrange it, and reporting it as unusable input would send a
        # reader to inspect two files that are each fine.
        raise InvariantError(
            f"{samples.source}: the dropout annotations were read from {dropouts.source!r} and "
            f"the trials from {table.source!r}. RF-6 counts what the dataset marked as lost "
            "inside each window, and another recording's annotations are a count of somebody "
            "else's losses"
        )
    rate = samples.sampling_frequency_hz
    provenance = Provenance(
        participant=participant,
        recording=samples.source,
        dataset=dataset,
        dataset_version=dataset_version,
        trials_source=table.source,
        sampling_frequency_hz=rate,
        channel_names=samples.channel_names,
        channel_units=samples.channel_units,
        filter_parameters=filter_parameters,
    )
    ordered = _ordered(table.trials, samples.source)
    epochs = tuple(_epoch(trial, samples, provenance, dropouts) for trial in ordered)
    if len(epochs) != len(ordered):
        # The same reasoning as the pairing above: a count that does not match is a rejection
        # somebody added to this layer, which is a change to the code and never a property of a
        # recording. It stays a tripwire that ends in a traceback (`#176`).
        raise InvariantError(
            f"{samples.source}: this layer was handed {len(ordered)} trials and emitted "
            f"{len(epochs)} epochs. CA-6: nothing here drops an epoch, for any reason. A count "
            "that does not match is a rejection somebody added. Q-007 closed on 2026-12-22 and "
            "this does not change: the threshold it adopted is applied one layer later, never here"
        )
    reference = _reference(baseline, samples, provenance, epochs, dropouts)
    return Epochs(
        epochs=epochs,
        reference=reference,
        provenance=provenance,
        recording_dropouts=dropouts,
    )


def _signal_and_filter(
    signal: Samples | FilteredSamples,
) -> tuple[Samples, FilterParameters | None]:
    """Unwrap what was handed in, and take the filter from the signal rather than from a caller."""
    if isinstance(signal, FilteredSamples):
        return signal.samples, signal.parameters
    return signal, None


def _ordered(trials: Sequence[Trial], source: str) -> tuple[Trial, ...]:
    """Trials in the order the file wrote them. Determinism starts before the first cut."""
    if not trials:
        raise WindowError(source, ["the trial table is empty, so there is nothing to cut"])
    return tuple(sorted(trials, key=lambda trial: (trial.cue_onset_s, trial.index)))


def _dropped_in(span: SampleSpan, dropouts: Dropouts) -> DroppedSamples:
    """`RF-6`, in samples: what of this window the dataset marked as lost.

    An annotation occupies the samples its own seconds cover, under the same half-open rule as every
    other window here, and what counts is the **intersection** with this one. So an annotation that
    ends exactly where the window begins contributes nothing, and one that begins inside contributes
    the part that is inside - neither rounded in nor rounded out.
    """
    rate = span.sampling_frequency_hz
    inside = 0
    touching: list[int] = []
    straddling = 0
    for dropout in dropouts.items:
        start = first_index_at_or_after(dropout.onset_s, rate)
        stop = first_index_at_or_after(dropout.end_s, rate)
        overlap = min(stop, span.stop) - max(start, span.start)
        if overlap <= 0:
            continue
        inside += overlap
        touching.append(dropout.line)
        if overlap < stop - start:
            straddling += 1
    return DroppedSamples(
        samples=inside,
        annotations=len(touching),
        straddling=straddling,
        lines=tuple(sorted(touching)),
        window_samples=span.n_samples,
    )


def _epoch(trial: Trial, samples: Samples, provenance: Provenance, dropouts: Dropouts) -> Epoch:
    span = span_of(
        trial.calc_start_s,
        trial.calc_end_s,
        rate_hz=samples.sampling_frequency_hz,
        n_samples=samples.n_samples,
        source=samples.source,
        what=f"calc window of trial {trial.index}",
    )
    return Epoch(
        trial=trial.index,
        band=trial.band,
        is_tutorial=trial.is_tutorial,
        block=str(trial.block),
        span=span,
        data=cut(samples.data, span),
        provenance=provenance,
        dropped=_dropped_in(span, dropouts),
    )


def _reference(
    baseline: BaselineWindow,
    samples: Samples,
    provenance: Provenance,
    epochs: Sequence[Epoch],
    dropouts: Dropouts,
) -> Reference:
    span = span_of(
        baseline.start_s,
        baseline.end_s,
        rate_hz=samples.sampling_frequency_hz,
        n_samples=samples.n_samples,
        source=samples.source,
        what="reference",
    )
    kept, truncation = _keep_clear(span, epochs, samples.source)
    return Reference(
        marker=baseline.marker,
        span=kept,
        data=cut(samples.data, kept),
        provenance=provenance,
        dropped=_dropped_in(kept, dropouts),
        truncation=truncation,
    )


def _keep_clear(
    span: SampleSpan, epochs: Sequence[Epoch], source: str
) -> tuple[SampleSpan, Truncation | None]:
    """`RF-10`: keep every sample of the reference that no labelled window holds.

    Shortening an end is the instruction. A labelled window strictly **inside** the reference would
    leave a hole, and a reference with a hole in it is not a window - that is refused, not patched.
    No participant of `DS-003` does it: the overlap there is one sample at the reference's tail.
    """
    touching = [epoch for epoch in epochs if epoch.span.shares(span)]
    if not touching:
        return span, None

    inside = [
        epoch for epoch in touching if epoch.span.start > span.start and epoch.span.stop < span.stop
    ]
    if inside:
        raise WindowError(
            source,
            [
                f"the reference window {span} is cut in two by the calc window of trial "
                f"{inside[0].trial} ({inside[0].span}). RF-10 shortens a reference at an end; a "
                "window with a hole in the middle is not a window, and nothing in DS-003 does this"
            ],
        )

    start, stop = span.start, span.stop
    for epoch in touching:
        if epoch.span.start <= span.start:
            start = max(start, epoch.span.stop)
        if epoch.span.stop >= span.stop:
            stop = min(stop, epoch.span.start)
    if stop <= start:
        raise WindowError(
            source,
            [
                f"the reference window {span} is covered entirely by labelled windows "
                f"({', '.join(str(epoch.trial) for epoch in touching)}), so keeping only the "
                "samples no labelled window holds would leave nothing. RF-10 cannot be honoured "
                "here and the recording needs a human"
            ],
        )
    kept = replace(span, start=start, stop=stop)
    return kept, Truncation(
        samples=span.n_samples - kept.n_samples,
        against=tuple(sorted(epoch.trial for epoch in touching)),
        was=span.n_samples,
    )
