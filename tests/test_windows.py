"""Cutting windows out of a recording, asserted sample by sample.

Story #60 of PRD-002: `RF-5`, `RF-8`, `RF-9`, `RF-10`, `RNF-6`, `CA-4` and `CA-7`.

The recording is **synthetic and known**: channel `c`, sample `i` holds `c * 100000 + i`, exactly
representable in float64. So a cut window's contents are asserted **exactly** — the first sample,
the last sample and every one between carry their own index, and a window off by one sample at
either edge comes out as the wrong number rather than as plausible signal. *The window
`[cue - 6 s, cue)` of a 250 Hz recording is 1,500 named samples, not "about six seconds".*
"""

from __future__ import annotations

import dataclasses
from dataclasses import fields

import numpy as np
import pytest

from neuroprofile.data.brainvision import Samples
from neuroprofile.data.events import BaselineWindow, Dropout, Dropouts
from neuroprofile.data.trials import Block, Trial, TrialTable, TutorialItems
from neuroprofile.refusal import InvariantError, RefusalError
from neuroprofile.signal.windows import (
    Epoch,
    Epochs,
    Provenance,
    Reference,
    WindowError,
    cut,
    epoch_recording,
    first_index_at_or_after,
    span_of,
)

RATE_HZ = 250.0
SECONDS = 200.0
TOTAL_SAMPLES = int(SECONDS * RATE_HZ)
NAMES = ("Pz", "Fz", "Cz")
CHANNEL_STRIDE = 100_000
MARKER = "started_tutorial_artihmetic"
EVENTS = "sub-001_task-arithmetic_events.tsv"
BASELINE_START_S = 10.0
BASELINE_SECONDS = 60.0
DATASET = "DS-003"
VERSION = "1.1.0"


def sample(channel: int, index: int) -> float:
    return float(channel * CHANNEL_STRIDE + index)


def recording(*, n_samples: int = TOTAL_SAMPLES, rate_hz: float = RATE_HZ) -> Samples:
    data = np.array(
        [[sample(c, i) for i in range(n_samples)] for c in range(len(NAMES))],
        dtype=np.float64,
    )
    return Samples(
        source="sub-001_task-arithmetic_eeg.vhdr",
        channel_names=NAMES,
        sampling_frequency_hz=rate_hz,
        channel_units=("V",) * len(NAMES),
        data=data,
    )


def trial(
    index: int, cue_onset_s: float, *, band: str = "3.4-4.1", tutorial: bool = False
) -> Trial:
    return Trial(
        index=index,
        band=band,
        field="difficulty_range",
        block=Block.TUTORIAL if tutorial else Block.MAIN,
        is_tutorial=tutorial,
        cue_onset_s=cue_onset_s,
        calc_start_s=cue_onset_s - 6.0,
        calc_end_s=cue_onset_s,
        answer_start_s=cue_onset_s,
        answer_end_s=cue_onset_s + 2.0,
        cue_line=10 + index,
        outcome_line=11 + index,
    )


def spanning(index: int, start_s: float, end_s: float) -> Trial:
    """A trial whose calc window is given directly, for the cases `DS-003` does not contain."""
    return dataclasses.replace(trial(index, end_s), calc_start_s=start_s, calc_end_s=end_s)


def table(*trials: Trial) -> TrialTable:
    return TrialTable(
        source=EVENTS,
        trials=trials,
        tutorial=TutorialItems.INCLUDED,
        blocks=(),
        calc_seconds=6.0,
    )


def baseline(
    start_s: float = BASELINE_START_S, seconds: float = BASELINE_SECONDS
) -> BaselineWindow:
    return BaselineWindow(
        start_s=start_s,
        end_s=start_s + seconds,
        marker=MARKER,
        source=EVENTS,
    )


def dropouts_at(*rows: tuple[float, int], source: str = EVENTS) -> Dropouts:
    """Annotations as `DS-003` writes them: an onset in seconds and a count of samples."""
    return Dropouts(
        source=source,
        items=tuple(
            Dropout(onset_s=onset, duration_s=samples / RATE_HZ, samples=samples, line=100 + index)
            for index, (onset, samples) in enumerate(rows)
        ),
    )


def epochs_of(
    *trials: Trial,
    window: BaselineWindow | None = None,
    samples: Samples | None = None,
    dropped: Dropouts | None = None,
) -> Epochs:
    return epoch_recording(
        samples if samples is not None else recording(),
        table(*trials),
        window if window is not None else baseline(),
        participant="sub-001",
        dataset=DATASET,
        dataset_version=VERSION,
        dropouts=dropped if dropped is not None else dropouts_at(),
    )


# --- the window is exactly the samples the convention names --------------------------------


def test_a_six_second_window_is_one_thousand_five_hundred_named_samples() -> None:
    """The count, and then every value in it. `76.0 - 6.0 = 70.0 s` is sample 17,500."""
    cut_out = epochs_of(trial(0, 76.0))
    assert len(cut_out) == 1
    epoch = cut_out.epochs[0]
    assert epoch.span.start == 17_500
    assert epoch.span.stop == 19_000
    assert epoch.n_samples == 1500
    expected = np.array(
        [[sample(c, i) for i in range(17_500, 19_000)] for c in range(len(NAMES))],
        dtype=np.float64,
    )
    np.testing.assert_array_equal(epoch.data, expected)


def test_the_window_is_half_open_at_the_cue() -> None:
    """The cue's own sample belongs to the answer, not to the calculation. `[cue - 6 s, cue)`."""
    epoch = epochs_of(trial(0, 76.0)).epochs[0]
    assert epoch.data[0, 0] == sample(0, 17_500)
    assert epoch.data[0, -1] == sample(0, 18_999)
    assert sample(0, 19_000) not in epoch.data[0], "the cue's own sample was included"


def test_a_window_that_does_not_fall_on_a_sample_takes_the_first_one_after_it() -> None:
    """`sub-003`'s case: 69.995 s is sample 17,498.75, so the window starts at 17,499."""
    epoch = epochs_of(trial(0, 75.995)).epochs[0]
    assert epoch.span.start == 17_499
    assert epoch.span.n_samples == 1500
    assert epoch.data[0, 0] == sample(0, 17_499)
    assert epoch.span.requested_start_s == pytest.approx(69.995)
    assert epoch.span.realised_start_s == pytest.approx(69.996)
    assert epoch.span.drift_s == pytest.approx(0.001)


def test_the_count_is_the_same_wherever_the_cue_falls() -> None:
    """Measured on all 1,260 real trials and reproduced here: six seconds is a whole number of
    sample periods at 250 Hz, so the count never varies."""
    offsets = (76.0, 76.001, 76.002, 76.0039, 76.004, 99.999_9)
    counts = {
        epoch.span.n_samples
        for epoch in epochs_of(*(trial(i, onset) for i, onset in enumerate(offsets))).epochs
    }
    assert counts == {1500}


def test_the_floating_point_product_does_not_move_a_boundary() -> None:
    """`66.0 * 250` is `16499.999999999996` in binary. The convention rounds before it ceilings."""
    assert first_index_at_or_after(66.0, 250.0) == 16_500
    assert first_index_at_or_after(0.0, 250.0) == 0
    assert first_index_at_or_after(69.996, 250.0) == 17_499
    assert first_index_at_or_after(69.9951, 250.0) == 17_499


def test_two_adjacent_windows_never_share_a_sample() -> None:
    """Why the exact rule was chosen over rounding: this is what makes `RF-10` decidable."""
    first, second = epochs_of(trial(0, 76.0), trial(1, 82.0)).epochs
    assert first.span.stop == second.span.start
    assert not first.span.shares(second.span)
    assert set(first.span.indices()).isdisjoint(second.span.indices())


# --- the baseline: 60 s, a reference, and never a class -------------------------------------


def test_the_reference_is_sixty_seconds_from_the_marker() -> None:
    """`CA-4`. The plausible wrong answer is to stretch it to the first trial, which is 66 s.

    The **requested** bound is asserted first, and deliberately: stretching the window to 66 s and
    then letting `RF-10` truncate it back off the first trial restores the 15,000 samples exactly,
    so a test that only counted samples would pass. Seen, on 2026-12-13, by breaking it.
    """
    reference = epochs_of(trial(0, 76.0)).reference
    assert reference.span.requested_start_s == pytest.approx(BASELINE_START_S)
    assert reference.span.requested_end_s == pytest.approx(BASELINE_START_S + 60.0)
    assert reference.truncation is None, (
        "a 60 s reference before the first trial needs no truncation"
    )
    assert reference.marker == MARKER
    assert reference.span.start == 2_500
    assert reference.span.stop == 17_500
    assert reference.n_samples == 15_000
    assert reference.span.duration_s == pytest.approx(60.0)
    assert reference.n_samples != 16_500, "the reference was stretched to the first trial"
    np.testing.assert_array_equal(
        reference.data[0], np.array([sample(0, i) for i in range(2_500, 17_500)])
    )


def test_the_reference_has_no_band_no_label_and_no_class() -> None:
    """`Q-011` made the baseline a reference. This keeps the decision by making the alternative
    unrepresentable: the field does not exist, so nothing can set it."""
    named = {field.name for field in fields(Reference)}
    forbidden = {"band", "label", "class", "condition", "difficulty_range", "is_baseline"}
    assert named.isdisjoint(forbidden), f"a Reference can carry a class: {named & forbidden}"
    assert "band" in {field.name for field in fields(Epoch)}, "an Epoch must carry its band"


def test_the_reference_is_not_among_the_labelled_epochs() -> None:
    cut_out = epochs_of(trial(0, 76.0), trial(1, 82.0))
    assert len(cut_out.epochs) == 2
    assert all(isinstance(epoch, Epoch) for epoch in cut_out.epochs)
    assert not any(isinstance(epoch, Reference) for epoch in cut_out.epochs)
    assert MARKER not in cut_out.bands()
    assert "baseline" not in cut_out.bands()


# --- RF-10: a reference and a labelled window share no sample -------------------------------


def test_a_reference_that_reaches_into_a_trial_is_truncated_and_says_so() -> None:
    """`sub-003`'s case, by one sample of 15,000. Option E, closed 2026-12-13."""
    cut_out = epochs_of(trial(0, 75.995))
    reference = cut_out.reference
    assert reference.was_truncated
    assert reference.truncation is not None
    assert reference.truncation.samples == 1
    assert reference.truncation.against == (0,)
    assert reference.truncation.was == 15_000
    assert reference.span.stop == 17_499
    assert reference.n_samples == 14_999
    assert cut_out.shares_with_reference() == ()
    assert "truncated by 1 of 15000 samples" in str(reference)


def test_a_reference_that_reaches_nothing_is_not_shortened() -> None:
    """`sub-008`'s case in samples: the windows meet in seconds and share no sample."""
    cut_out = epochs_of(trial(0, 76.0))
    assert cut_out.reference.truncation is None
    assert not cut_out.reference.was_truncated
    assert cut_out.reference.n_samples == 15_000
    assert cut_out.shares_with_reference() == ()


def test_a_trial_inside_the_reference_is_refused_rather_than_patched() -> None:
    """A hole in the middle is not a window. `RF-10` shortens an end; nothing in `DS-003` does
    this, and if a dataset ever does it needs a human, not a quiet fix."""
    with pytest.raises(WindowError, match="cut in two by the calc window of trial 7") as raised:
        epochs_of(spanning(7, 24.0, 30.0))
    assert any("a window with a hole in the middle" in p for p in raised.value.problems)


def test_a_reference_covered_entirely_by_a_trial_is_refused() -> None:
    with pytest.raises(WindowError, match="would leave nothing"):
        epochs_of(spanning(3, 8.0, 72.0))


# --- RF-8's remaining refusals ---------------------------------------------------------------


def test_a_window_that_begins_before_the_recording_is_refused() -> None:
    """Visible in the table without opening a byte of signal, and refused with its reason."""
    with pytest.raises(WindowError, match="before the recording does") as raised:
        epochs_of(trial(0, 4.0))
    assert any("a shortened window is a different measurement" in p for p in raised.value.problems)


def test_a_window_that_reaches_past_the_end_of_the_recording_is_refused() -> None:
    with pytest.raises(WindowError, match="reaches past the end of the recording"):
        epochs_of(trial(0, 206.0))


def test_a_window_that_ends_before_it_starts_is_refused() -> None:
    with pytest.raises(WindowError, match="ends at or before it starts"):
        span_of(76.0, 70.0, rate_hz=RATE_HZ, n_samples=TOTAL_SAMPLES, source="x", what="calc")


def test_an_empty_trial_table_is_refused() -> None:
    with pytest.raises(WindowError, match="the trial table is empty"):
        epochs_of()


# --- RF-9: provenance, or it is not reportable -----------------------------------------------


def test_every_epoch_says_where_it_came_from() -> None:
    epoch = epochs_of(trial(0, 76.0, band="5.1-6.0", tutorial=True)).epochs[0]
    assert epoch.provenance.participant == "sub-001"
    assert epoch.provenance.dataset == DATASET
    assert epoch.provenance.dataset_version == VERSION
    assert epoch.provenance.channel_names == NAMES
    assert epoch.provenance.channel_units == ("V", "V", "V")
    assert epoch.provenance.sampling_frequency_hz == RATE_HZ
    assert epoch.provenance.trials_source.endswith("events.tsv")
    assert epoch.provenance.recording.endswith(".vhdr")
    assert epoch.trial == 0
    assert epoch.band == "5.1-6.0"
    assert epoch.is_tutorial is True
    assert epoch.block == "tutorial"


def test_the_dataset_version_has_no_default_so_it_cannot_be_omitted() -> None:
    """`RF-9`: an epoch that cannot say which version of the dataset it came from is not
    reportable. The field has no default, so forgetting it is a `TypeError` and not a blank."""
    version = next(field for field in fields(Provenance) if field.name == "dataset_version")
    assert version.default is dataclasses.MISSING
    assert version.default_factory is dataclasses.MISSING
    with pytest.raises(TypeError, match="dataset_version"):
        Provenance(  # type: ignore[call-arg]
            participant="sub-001",
            recording="r.vhdr",
            dataset=DATASET,
            trials_source="e.tsv",
            sampling_frequency_hz=RATE_HZ,
            channel_names=NAMES,
            channel_units=("V", "V", "V"),
        )


def test_an_unfiltered_epoch_says_unfiltered_and_not_unknown() -> None:
    """Story `#61` fills these in. Until then `None` is a true statement, not a gap."""
    cut_out = epochs_of(trial(0, 76.0))
    assert cut_out.provenance.filter_parameters is None
    assert cut_out.provenance.is_filtered is False
    assert "unfiltered" in str(cut_out.provenance)


def test_the_reference_carries_the_same_provenance_as_the_epochs() -> None:
    cut_out = epochs_of(trial(0, 76.0))
    assert cut_out.reference.provenance == cut_out.provenance == cut_out.epochs[0].provenance


# --- RNF-6: deterministic, and never a view into the recording ---------------------------------


def test_the_same_recording_and_parameters_give_bit_identical_epochs() -> None:
    first = epochs_of(trial(0, 76.0), trial(1, 82.0))
    second = epochs_of(trial(0, 76.0), trial(1, 82.0))
    for left, right in zip(first.epochs, second.epochs, strict=True):
        assert left.data.tobytes() == right.data.tobytes()
    assert first.reference.data.tobytes() == second.reference.data.tobytes()


def test_an_epoch_is_a_copy_and_not_a_window_onto_the_recording() -> None:
    """A view into a mutable array is not a reproducible measurement."""
    samples = recording()
    cut_out = epoch_recording(
        samples,
        table(trial(0, 76.0)),
        baseline(),
        participant="sub-001",
        dataset=DATASET,
        dataset_version=VERSION,
        dropouts=dropouts_at(),
    )
    before = cut_out.epochs[0].data[0, 0]
    samples.data[0, 17_500] = -1.0
    assert cut_out.epochs[0].data[0, 0] == before


def test_cutting_takes_an_array_and_gives_an_array() -> None:
    """`RNF-1`: this layer's core is arrays in, arrays out."""
    span = span_of(70.0, 76.0, rate_hz=RATE_HZ, n_samples=TOTAL_SAMPLES, source="x", what="calc")
    block = cut(recording().data, span)
    assert isinstance(block, np.ndarray)
    assert block.shape == (3, 1500)
    assert block[2, 0] == sample(2, 17_500)


# --- what the output says about itself ---------------------------------------------------------


def test_the_counts_are_per_band_and_the_tutorial_flag_survives_the_cut() -> None:
    cut_out = epochs_of(
        trial(0, 76.0, band="2.4-3.3", tutorial=True),
        trial(1, 82.0, band="2.4-3.3"),
        trial(2, 88.0, band="5.1-6.0"),
    )
    assert cut_out.counts() == {"2.4-3.3": 2, "5.1-6.0": 1}
    assert cut_out.bands() == ("2.4-3.3", "5.1-6.0")
    assert [epoch.is_tutorial for epoch in cut_out.epochs] == [True, False, False]


def test_a_span_prints_both_the_seconds_asked_for_and_the_samples_it_became() -> None:
    printed = str(epochs_of(trial(0, 75.995)).epochs[0].span)
    assert "samples [17499, 18999)" in printed
    assert "[69.996000, 75.996000) s" in printed
    assert "for [69.995000, 75.995000) s" in printed


# --- RF-6 and CA-6: counted inside the window, and nothing is ever dropped ----------------------


def test_an_annotation_inside_the_window_is_counted_in_samples() -> None:
    """A three-sample dropout at 71 s is three samples of the window `[70, 76)`, not one row."""
    cut_out = epochs_of(trial(0, 76.0), dropped=dropouts_at((71.0, 3)))
    dropped = cut_out.epochs[0].dropped
    assert dropped.samples == 3
    assert dropped.annotations == 1
    assert dropped.straddling == 0
    assert dropped.window_samples == 1500
    assert dropped.fraction == pytest.approx(3 / 1500)
    assert dropped.any is True
    assert "3 of 1500 samples dropped (0.20%), from 1 annotation" in str(dropped)


def test_an_annotation_outside_the_window_is_not_counted() -> None:
    cut_out = epochs_of(trial(0, 76.0), dropped=dropouts_at((20.0, 25), (120.0, 25)))
    assert cut_out.epochs[0].dropped.samples == 0
    assert cut_out.epochs[0].dropped.any is False
    assert str(cut_out.epochs[0].dropped) == "no dropped samples in 1500"


@pytest.mark.parametrize(
    ("onset", "samples", "expected"),
    [
        (69.996, 1, 0),
        (69.992, 2, 0),
        (69.996, 2, 1),
        (75.996, 1, 1),
        (76.0, 1, 0),
        (75.992, 3, 2),
    ],
    ids=["ends-at-the-edge", "ends-before", "straddles-in", "last-sample", "first-after", "tail"],
)
def test_an_annotation_at_an_edge_counts_only_what_is_inside(
    onset: float, samples: int, expected: int
) -> None:
    """The boundary question the requirement rests on. The window is `[17500, 19000)` in samples.

    An annotation that **ends** exactly where the window begins contributes nothing, because the
    sample it ends on is the window's first and its own range is half-open too. One that begins
    inside contributes the part that is inside - neither rounded in nor rounded out.
    """
    cut_out = epochs_of(trial(0, 76.0), dropped=dropouts_at((onset, samples)))
    assert cut_out.epochs[0].dropped.samples == expected


def test_a_straddling_annotation_is_counted_and_named_as_one() -> None:
    cut_out = epochs_of(trial(0, 76.0), dropped=dropouts_at((69.996, 4)))
    dropped = cut_out.epochs[0].dropped
    assert dropped.samples == 3
    assert dropped.straddling == 1
    assert "1 straddling an edge" in str(dropped)


def test_the_count_is_the_window_s_and_not_the_recording_s() -> None:
    """The mistake this test exists for: reporting the recording's total on every epoch."""
    annotations = dropouts_at((20.0, 100), (71.0, 3), (120.0, 200))
    cut_out = epochs_of(trial(0, 76.0), dropped=annotations)
    assert cut_out.recording_dropouts.samples == 303
    assert cut_out.epochs[0].dropped.samples == 3
    assert cut_out.dropped_samples() == 3
    assert len(cut_out.recording_dropouts) == 3


def test_the_lines_of_the_annotations_counted_are_named() -> None:
    """A number without the rows it came from is not checkable."""
    cut_out = epochs_of(trial(0, 76.0), dropped=dropouts_at((71.0, 3), (73.0, 1)))
    assert cut_out.epochs[0].dropped.lines == (100, 101)


def test_the_reference_counts_its_own_dropped_samples_too() -> None:
    """`RF-6` says every window emitted, and the reference is one."""
    cut_out = epochs_of(trial(0, 76.0), dropped=dropouts_at((30.0, 12)))
    assert cut_out.reference.dropped.samples == 12
    assert cut_out.reference.dropped.window_samples == 15_000
    assert cut_out.epochs[0].dropped.samples == 0


def test_a_window_that_is_entirely_dropped_is_still_emitted() -> None:
    """`CA-6`. The point of the requirement, in its most extreme form: 100% lost, still an epoch."""
    cut_out = epochs_of(trial(0, 76.0), dropped=dropouts_at((70.0, 1500)))
    assert len(cut_out) == 1
    assert cut_out.epochs[0].dropped.samples == 1500
    assert cut_out.epochs[0].dropped.fraction == 1.0
    assert cut_out.epochs[0].data.shape == (3, 1500)


def test_a_participant_that_looks_unusable_keeps_every_epoch() -> None:
    """`sub-008`'s shape, built on purpose: many annotations, many samples, nothing rejected.

    The temptation is concrete and was refused once already — `sub-008` is an outlier on two axes
    at once and `data_quality_overall` says `pass` for all 18. Inheriting somebody else's
    thresholds is the mistake `PRD-001` declined to make. `Q-007` closed on 2026-12-22 and rejects
    **epochs** and no participant, so this test's subject is unchanged.
    """
    trials = tuple(trial(index, 76.0 + 8.0 * index) for index in range(12))
    noisy = dropouts_at(*((70.5 + 8.0 * index, 120) for index in range(12)))
    cut_out = epochs_of(*trials, dropped=noisy)
    assert len(cut_out) == 12
    assert cut_out.epochs_with_dropouts() == 12
    assert cut_out.worst_dropout() == 120
    assert cut_out.dropped_samples() == 1440
    assert all(epoch.data.shape == (3, 1500) for epoch in cut_out.epochs)


def test_every_trial_in_the_table_becomes_an_epoch() -> None:
    """`CA-6` as a tripwire: if anybody ever adds a filter here, the count stops matching."""
    trials = tuple(trial(index, 76.0 + 8.0 * index) for index in range(5))
    assert len(epochs_of(*trials)) == len(trials) == 5


def test_annotations_from_another_recording_are_an_invariant_and_not_a_refusal() -> None:
    """A count of somebody else's losses is worse than no count — and it is **our** mistake.

    `#176`, decided 2026-12-30: both objects are read by the layer above and handed in together, so
    two sources that disagree is this code pairing them wrongly. No file can arrange it, which is
    why it is not a `RefusalError`: the command does not report it as unusable input, it ends in a
    traceback where the person who can fix it is reading the stack.
    """
    with pytest.raises(InvariantError, match="somebody else's losses") as raised:
        epochs_of(trial(0, 76.0), dropped=dropouts_at((71.0, 3), source="sub-009_events.tsv"))
    assert not isinstance(raised.value, RefusalError)
