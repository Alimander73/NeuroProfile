"""The rejection rule, at its own boundaries and in its own units. Story #118 of PRD-003.

Requirements `RF-6`, `RF-7`, `RF-8` and `RF-14`, criteria `CA-4`, `CA-5`, `CA-7` and `CA-11`.

**Nothing here is measured on `DS-003`.** The suite builds its own epochs (`RNF-5`), and the
figures this file quotes from the real copy - 13 of 1,260, the eighteen footings - are **read from
the logbook and asserted against each other**, never recomputed: `CA-9` is the owner's and is the
first independent reproduction of the 13.

Two shapes of fixture, for two different jobs:

- **An epoch whose samples are a chosen RMS**, constant at a value in volts, so that
  `100.0 µV` and `100.1 µV` are exact rather than nearly. What is under test at the boundary is the
  comparison, not a physical signal, and a constant array is the only way to sit *on* a threshold
  instead of near it. These epochs **declare** `RF-7`'s filter because the rule reads the
  declaration (`Provenance.is_filtered`); no claim is made that a constant was ever filtered.
- **`PRD-002`'s own path**, read through `filter_samples` and `epoch_recording` with MNE really
  applying `DS003_FILTER` to real sinusoids, so that `RF-1` is asserted over what that layer emits
  rather than over a hand-built type.
"""

from __future__ import annotations

import ast
import inspect
from dataclasses import fields
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from neuroprofile.data.brainvision import Samples
from neuroprofile.data.events import BaselineWindow, Dropouts
from neuroprofile.data.recordings import Channel
from neuroprofile.data.trials import Block, Trial, TrialTable, TutorialItems
from neuroprofile.signal.filtering import filter_samples
from neuroprofile.signal.filters import DS003_FILTER
from neuroprofile.signal.normalisation import ADMISSIBLE_MARKER, Footing, footing_of
from neuroprofile.signal.rejection import (
    REJECTION,
    Criterion,
    FootingVerdict,
    Judged,
    RejectionError,
    Screened,
    Survivor,
    judge_epoch,
    judge_reference,
    rms_uv,
    screen,
)
from neuroprofile.signal.windows import (
    DroppedSamples,
    Epoch,
    Epochs,
    Provenance,
    Reference,
    SampleSpan,
    epoch_recording,
)

SOURCE = Path(inspect.getsourcefile(screen) or "").resolve()
WINDOWS_SOURCE = Path(inspect.getsourcefile(epoch_recording) or "").resolve()

RATE_HZ = 250.0
EPOCH_SAMPLES = 1_500
FOOTING_SAMPLES = 15_000
NAMES = ("Pz", "Fz", "Cz")
EVENTS = "sub-001_task-arithmetic_events.tsv"
RECORDING = "sub-001_task-arithmetic_eeg.vhdr"

# Q-007's own two numbers and Q-017's translation of them, written here independently of the
# module so that the assertions compare two statements of them rather than one with itself.
EPOCH_DROPPED_LIMIT = 35
EPOCH_WINDOW = 1_500
REFERENCE_DROPPED_LIMIT = 350
REFERENCE_WINDOW = 15_000
RMS_LIMIT_UV = 100.0

# What the rule costs on DS-003, read from docs/logbook/2026-12/
# 2026-12-13T2144-q-007-asymmetry-measured.md and from Q-007's closure. Not recomputed here: these
# are the numbers CA-9 asks the owner to reproduce against the real copy.
MEASURED_EPOCHS = 1_260
MEASURED_REJECTED = 13
MEASURED_SURVIVORS = 1_247
MEASURED_SPREAD = (3, 2, 2, 2, 2, 2, 0)
MEASURED_PARTICIPANTS = 6

# The eighteen footings as they were measured on 2026-12-23, from
# docs/logbook/2026-12/2026-12-23T0929-q-017-the-eighteen-footings-measured.md and the table under
# Q-017. (participant, samples, dropped, RMS in µV). sub-003's window is 14,999 samples because
# RF-10 truncated it by one sample so that it shares none with a labelled trial.
MEASURED_FOOTINGS: tuple[tuple[str, int, int, float], ...] = (
    ("sub-001", 15_000, 24, 19.25),
    ("sub-003", 14_999, 82, 28.85),
    ("sub-004", 15_000, 158, 48.93),
    ("sub-005", 15_000, 96, 50.57),
    ("sub-006", 15_000, 55, 29.62),
    ("sub-007", 15_000, 49, 30.75),
    ("sub-008", 15_000, 40, 28.84),
    ("sub-009", 15_000, 26, 38.61),
    ("sub-010", 15_000, 58, 39.93),
    ("sub-011", 15_000, 64, 22.33),
    ("sub-012", 15_000, 64, 32.05),
    ("sub-013", 15_000, 132, 40.45),
    ("sub-014", 15_000, 32, 43.40),
    ("sub-015", 15_000, 55, 39.50),
    ("sub-016", 15_000, 55, 38.68),
    ("sub-018", 15_000, 25, 27.08),
    ("sub-019", 15_000, 94, 40.27),
    ("sub-020", 15_000, 98, 31.27),
)
MEASURED_FOOTING_DROPPED_TOTAL = 1_207
MEASURED_FOOTINGS_OVER_THE_RULE = 0
MEASURED_FOOTINGS_OVER_THE_UNIT_ERROR = 14

# sub-005's epoch at position 1, from the same measurement: what a dropped-sample count cannot see.
SUB_005_RMS_UV = 1_390.9
SUB_005_DROPPED = 7


def provenance(
    *,
    participant: str = "sub-001",
    n_channels: int = len(NAMES),
    filtered: bool = True,
) -> Provenance:
    """`PRD-002`'s provenance, declaring `RF-7`'s filter because the rule reads the declaration."""
    return Provenance(
        participant=participant,
        recording=RECORDING,
        dataset="DS-003",
        dataset_version="v1.1.0",
        trials_source=EVENTS,
        sampling_frequency_hz=RATE_HZ,
        channel_names=NAMES[:n_channels],
        channel_units=tuple("V" for _ in NAMES[:n_channels]),
        filter_parameters=DS003_FILTER if filtered else None,
    )


def at_rms(microvolts: float, n_samples: int = EPOCH_SAMPLES) -> NDArray[np.float64]:
    """Samples whose RMS is exactly this many microvolts, so a boundary is a boundary.

    A constant array of `x` volts has an RMS of `x`, which is `x * 1e6` microvolts - the same
    expression `Q-007` was closed on, with no square root of a sum of different numbers in the way.
    """
    return np.full((len(NAMES), n_samples), microvolts * 1e-6, dtype=np.float64)


def epoch_at(
    *,
    dropped: int = 0,
    microvolts: float = 10.0,
    band: str = "3.4-4.1",
    trial: int = 1,
    n_samples: int = EPOCH_SAMPLES,
    is_tutorial: bool = False,
    filtered: bool = True,
    participant: str = "sub-001",
) -> Epoch:
    """One epoch with a chosen dropped count and a chosen RMS, and nothing else chosen."""
    return Epoch(
        trial=trial,
        band=band,
        is_tutorial=is_tutorial,
        block="main",
        span=SampleSpan(
            start=0,
            stop=n_samples,
            sampling_frequency_hz=RATE_HZ,
            requested_start_s=0.0,
            requested_end_s=n_samples / RATE_HZ,
        ),
        data=at_rms(microvolts, n_samples),
        provenance=provenance(participant=participant, filtered=filtered),
        dropped=DroppedSamples(
            samples=dropped,
            annotations=1 if dropped else 0,
            straddling=0,
            lines=(11,) if dropped else (),
            window_samples=n_samples,
        ),
    )


def reference_at(
    *,
    dropped: int = 0,
    microvolts: float = 10.0,
    n_samples: int = FOOTING_SAMPLES,
    participant: str = "sub-001",
    filtered: bool = True,
) -> Reference:
    return Reference(
        marker=ADMISSIBLE_MARKER,
        span=SampleSpan(
            start=0,
            stop=n_samples,
            sampling_frequency_hz=RATE_HZ,
            requested_start_s=0.0,
            requested_end_s=n_samples / RATE_HZ,
        ),
        data=at_rms(microvolts, n_samples),
        provenance=provenance(participant=participant, filtered=filtered),
        dropped=DroppedSamples(
            samples=dropped,
            annotations=1 if dropped else 0,
            straddling=0,
            lines=(11,) if dropped else (),
            window_samples=n_samples,
        ),
    )


def footing_at(
    *,
    dropped: int = 0,
    microvolts: float = 10.0,
    n_samples: int = FOOTING_SAMPLES,
    participant: str = "sub-001",
    filtered: bool = True,
) -> Footing:
    """The footing through `normalisation.py`'s own named path, never built by hand."""
    return footing_of(
        reference_at(
            dropped=dropped,
            microvolts=microvolts,
            n_samples=n_samples,
            participant=participant,
            filtered=filtered,
        )
    )


def epochs_of(*epochs: Epoch, participant: str = "sub-001") -> Epochs:
    """An `Epochs` carrying chosen epochs, with the reference `PRD-002` puts beside them."""
    return Epochs(
        epochs=epochs,
        reference=reference_at(participant=participant),
        provenance=provenance(participant=participant),
        recording_dropouts=Dropouts(source=EVENTS, items=()),
    )


def channels() -> tuple[Channel, ...]:
    return tuple(Channel(name=name, type="EEG", units="µV", extra={}) for name in NAMES)


def cut_and_filtered(total_samples: int = 50_000) -> Epochs:
    """`PRD-002`'s own path with MNE really filtering, so `RF-1` is asserted over its output."""
    t = np.arange(total_samples, dtype=np.float64) / RATE_HZ
    data = np.vstack([30e-6 * np.sin(2.0 * np.pi * 10.0 * t) for _ in NAMES])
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
        data=np.asarray(data, dtype=np.float64),
        channel_names=NAMES,
        channel_units=tuple("V" for _ in NAMES),
        sampling_frequency_hz=RATE_HZ,
    )
    return epoch_recording(
        filter_samples(samples, channels()),
        TrialTable(source=EVENTS, trials=(trial,), tutorial=TutorialItems.INCLUDED, blocks=()),
        BaselineWindow(start_s=10.0, end_s=70.0, marker=ADMISSIBLE_MARKER, source=EVENTS),
        participant="sub-001",
        dataset="DS-003",
        dataset_version="v1.1.0",
        dropouts=Dropouts(source=EVENTS, items=()),
    )


# --- the rule lives in one constant, and in no argument any caller passes -------------------


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("epoch_window_samples", EPOCH_WINDOW),
        ("epoch_max_dropped_samples", EPOCH_DROPPED_LIMIT),
        ("reference_window_samples", REFERENCE_WINDOW),
        ("reference_max_dropped_samples", REFERENCE_DROPPED_LIMIT),
        ("max_rms_uv", RMS_LIMIT_UV),
    ],
    ids=["epoch-window", "epoch-dropped", "reference-window", "reference-dropped", "rms"],
)
def test_both_thresholds_and_both_windows_are_the_ones_q_007_and_q_017_state(
    name: str, expected: float
) -> None:
    """`CA-4`'s last sentence: a threshold read from a configuration fails a test.

    It fails here because there is no configuration to read it from - the five values are in one
    frozen constant, in `DS003_FILTER`'s and `WELCH`'s shape, and this asserts each where it is set.
    """
    assert getattr(REJECTION, name) == expected


def test_no_function_here_takes_a_threshold_as_an_argument() -> None:
    """`RF-5`'s shape one requirement over: nothing for a caller to choose, nothing to get wrong.

    A `thresholds=` parameter, even with a default, is a door through which an epoch could be kept
    under a rule nobody declared - and `Q-007`'s closure is what a reader would be entitled to
    assume had been applied.
    """
    assert list(inspect.signature(judge_epoch).parameters) == ["epoch"]
    assert list(inspect.signature(judge_reference).parameters) == ["window"]
    assert list(inspect.signature(screen).parameters) == ["epochs", "footing"]


def test_the_rule_is_read_from_the_constant_and_not_written_at_the_comparison() -> None:
    """One place means one place: the comparison reads `REJECTION`, so it cannot disagree with it.

    Asserted over this repository's own source, the way `test_layer_boundaries.py` and
    `test_spectra.py` do, because output cannot see the difference between a value that was
    declared and the same value typed again at the place it is used.
    """
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    constant = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "REJECTION" for target in node.targets
        )
    )
    inside_the_constant = {id(node) for node in ast.walk(constant)}
    elsewhere = [
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, int | float)
        and not isinstance(node.value, bool)
        and id(node) not in inside_the_constant
    ]
    repeated = sorted({value for value in elsewhere if value in {35, 350, 1_500, 15_000}})
    assert repeated == [], (
        f"these of the rule's numbers are written a second time outside REJECTION: {repeated}. "
        "Q-007's and Q-017's figures live in one constant with their provenance on them, and two "
        "statements of one number are two numbers waiting to disagree."
    )
    compared = {
        node.comparators[0].value
        for node in ast.walk(tree)
        if isinstance(node, ast.Compare)
        and isinstance(node.comparators[0], ast.Constant)
        and isinstance(node.comparators[0].value, int | float)
    }
    assert not {35, 350, 100, 1_500, 15_000} & compared, (
        "a threshold is compared against a literal in this module. The module's own 100 is the "
        "percentage in a format string; the limit it judges by comes from REJECTION."
    )
    judging = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "_judgement"
    )
    read = {
        node.attr
        for node in ast.walk(judging)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "REJECTION"
    }
    assert {"dropped_limit_for", "rms_limit_uv_for"} <= read, (
        "the comparison does not read REJECTION, so the constant could be decoration"
    )


def test_the_rule_states_the_decision_that_made_it_and_the_provenance_of_each_number() -> None:
    """`RF-8`'s fourth obligation: the two numbers do not come from the same place, and say so."""
    assert "Q-007" in REJECTION.source
    assert "Q-017" in REJECTION.source
    assert "2026-12-22" in REJECTION.source and "2026-12-23" in REJECTION.source
    assert "max_dropped_samples_eeg: 35.0" in REJECTION.provenance_of(Criterion.DROPPED)
    assert "not the referent's" in REJECTION.provenance_of(Criterion.RMS), (
        "the reference pipeline has no voltage criterion at all, and Q-007's closure requires that "
        "provenance wherever the criterion is reported"
    )


# --- CA-4: the epoch rule, at its own two boundaries ----------------------------------------


@pytest.mark.parametrize(
    ("dropped", "rejected"),
    [(34, False), (35, False), (36, True), (37, True)],
    ids=["34-kept", "35-kept", "36-rejected", "37-rejected"],
)
def test_an_epoch_is_rejected_above_thirty_five_dropped_samples_and_not_at_it(
    dropped: int, rejected: bool
) -> None:
    """`CA-4`. *More than* 35, which is 36, and 35 itself is kept."""
    judgement = judge_epoch(epoch_at(dropped=dropped))
    assert judgement.rejected is rejected
    assert judgement.failed_by(Criterion.DROPPED) is rejected
    assert judgement.dropped_limit == EPOCH_DROPPED_LIMIT


@pytest.mark.parametrize(
    ("microvolts", "rejected"),
    [(99.9, False), (100.0, False), (100.1, True), (1_390.9, True)],
    ids=["99.9-kept", "100.0-kept", "100.1-rejected", "sub-005-rejected"],
)
def test_an_epoch_is_rejected_above_one_hundred_microvolts_rms_and_not_at_it(
    microvolts: float, rejected: bool
) -> None:
    """`CA-4`, on the other axis. The RMS is exact here, so the boundary is the boundary."""
    judgement = judge_epoch(epoch_at(microvolts=microvolts))
    assert judgement.rejected is rejected
    assert judgement.failed_by(Criterion.RMS) is rejected
    assert judgement.rms_measured_uv == pytest.approx(microvolts)
    assert judgement.rms_limit_uv == RMS_LIMIT_UV


def test_the_rms_is_the_expression_q_007_was_closed_on() -> None:
    """One figure over all the channels together, in microvolts, as that command computed it.

    `PRD-003`'s `RF-6` marks the *over the nineteen together* reading as a reading, pinned to the
    command that produced the 13 rather than chosen between two readings of `Q-007`'s sentence.
    """
    data = np.asarray([[1e-6, -1e-6], [2e-6, -2e-6]], dtype=np.float64)
    expected = float(np.sqrt(np.mean(data.astype(np.float64) ** 2))) * 1e6
    assert rms_uv(data) == expected
    assert rms_uv(data) == pytest.approx(np.sqrt(2.5))


def test_the_two_criteria_are_independent_each_firing_on_an_epoch_the_other_passes() -> None:
    """`CA-4`'s third clause, and `Q-007`'s *two criteria that see different things*.

    The second epoch is `sub-005`'s at position 1 of its recording by its own two numbers:
    1,390.9 µV RMS with a dropped count of **7**, which passes the referent's threshold untouched.
    An electrode settling, and the one thing a dropped-sample count cannot see.
    """
    by_dropped = judge_epoch(epoch_at(dropped=36, microvolts=10.0))
    by_rms = judge_epoch(epoch_at(dropped=SUB_005_DROPPED, microvolts=SUB_005_RMS_UV))
    assert by_dropped.failed == (Criterion.DROPPED,)
    assert by_rms.failed == (Criterion.RMS,)
    assert by_dropped.rejected and by_rms.rejected


def test_a_rejected_epoch_says_why_with_the_provenance_of_the_number_that_rejected_it() -> None:
    reasons = " ".join(judge_epoch(epoch_at(dropped=36)).reasons())
    assert "36 dropped samples of 1500" in reasons
    assert "max_dropped_samples_eeg: 35.0" in reasons
    assert "an epoch" in reasons


# --- CA-11: the divisor, judged in its own unit ---------------------------------------------


def test_the_three_hundred_and_fifty_is_the_thirty_five_rescaled_and_not_a_second_number() -> None:
    """`Q-017`'s translation, asserted as a derivation: 35 of 1,500 **is** 350 of 15,000.

    Both as the same share, which is what *"it does not contradict `Q-007`; it translates it"*
    means arithmetically, and as the rescaling actually performed on the epoch's own figure.
    """
    assert REJECTION.dropped_limit_rescaled_to(REFERENCE_WINDOW) == REFERENCE_DROPPED_LIMIT
    assert REJECTION.reference_max_dropped_samples == REJECTION.dropped_limit_rescaled_to(
        REJECTION.reference_window_samples
    )
    assert REJECTION.epoch_dropped_share == pytest.approx(REJECTION.reference_dropped_share)
    assert REJECTION.epoch_dropped_share == pytest.approx(0.0233, abs=0.0001), "the same 2.3 %"


def test_the_hundred_microvolts_transfers_unchanged_while_the_count_does_not() -> None:
    """The whole of `Q-017` in one assertion: a mean of squares does not grow, a sum does."""
    assert REJECTION.rms_limit_uv_for(Judged.EPOCH) == REJECTION.rms_limit_uv_for(Judged.REFERENCE)
    assert REJECTION.dropped_limit_for(Judged.EPOCH) != REJECTION.dropped_limit_for(
        Judged.REFERENCE
    )
    assert REJECTION.dropped_limit_for(Judged.REFERENCE) == 10 * REJECTION.dropped_limit_for(
        Judged.EPOCH
    ), "ten times the window, ten times the count, the same share"


@pytest.mark.parametrize(
    ("dropped", "failed"),
    [(349, False), (350, False), (351, True)],
    ids=["349-kept", "350-kept", "351-failed"],
)
def test_a_reference_window_is_failed_above_three_hundred_and_fifty_dropped_samples(
    dropped: int, failed: bool
) -> None:
    judgement = judge_reference(footing_at(dropped=dropped))
    assert judgement.rejected is failed
    assert judgement.dropped_limit == REFERENCE_DROPPED_LIMIT
    assert judgement.kind is Judged.REFERENCE


@pytest.mark.parametrize(
    ("microvolts", "failed"),
    [(100.0, False), (100.1, True)],
    ids=["100.0-kept", "100.1-failed"],
)
def test_a_reference_window_is_failed_above_the_same_hundred_microvolts(
    microvolts: float, failed: bool
) -> None:
    assert judge_reference(footing_at(microvolts=microvolts)).rejected is failed


def test_carrying_the_thirty_five_onto_the_fifteen_thousand_sample_window_fails_fourteen() -> None:
    """`CA-11`'s fifth failure: **the unit error, by name, with its price written against it.**

    The eighteen footings as measured on 2026-12-23. Under `RF-14`'s rule **none** fails; under
    `Q-007`'s 35 carried onto a window ten times longer **fourteen** do - which was never a
    statement about the footings, only the mismatch of units made visible. The test can therefore
    tell the error from the rule **by its cost**, which is what that criterion asks for.
    """
    under_the_rule = sum(
        1 for _, _, dropped, _ in MEASURED_FOOTINGS if dropped > REFERENCE_DROPPED_LIMIT
    )
    under_the_unit_error = sum(
        1 for _, _, dropped, _ in MEASURED_FOOTINGS if dropped > EPOCH_DROPPED_LIMIT
    )
    assert under_the_rule == MEASURED_FOOTINGS_OVER_THE_RULE
    assert under_the_unit_error == MEASURED_FOOTINGS_OVER_THE_UNIT_ERROR
    assert REJECTION.dropped_limit_for(Judged.REFERENCE) == REFERENCE_DROPPED_LIMIT, (
        "the reference window's limit is the rescaled 350. At 35 this rule would withdraw "
        "per-participant normalisation from 14 of 18 participants over a mismatch of units, which "
        "is the set Q-017 discarded option B as written for."
    )


@pytest.mark.parametrize(
    ("participant", "samples", "dropped", "microvolts"),
    MEASURED_FOOTINGS,
    ids=[row[0] for row in MEASURED_FOOTINGS],
)
def test_none_of_the_eighteen_measured_footings_fails_the_rule(
    participant: str, samples: int, dropped: int, microvolts: float
) -> None:
    """The cost `Q-017` closed on, applied by this module to the figures as measured.

    The samples are built to those two figures rather than read from `DS-003`: what is asserted is
    that **the rule, as implemented here, reaches the verdict the owner was given** - zero of
    eighteen, with margin on both axes. The 1,207 and the 19.25-50.57 µV are the measurement's and
    are not recomputed; `CA-9` is where the real copy is read again, and it is the owner's.
    """
    judgement = judge_reference(
        footing_at(
            dropped=dropped,
            microvolts=microvolts,
            n_samples=samples,
            participant=participant,
        )
    )
    assert judgement.rejected is False
    assert judgement.dropped_share < 0.011, "every one of the eighteen is below 1.1 % of its length"
    assert judgement.rms_measured_uv < RMS_LIMIT_UV / 2.0 + 1.0, "the loudest sits at about half"


def test_the_eighteen_footings_are_the_table_that_was_measured() -> None:
    """A check on the fixture rather than on the code: these are the figures on record.

    1,207 dropped samples across the eighteen is the aggregate `Q-007` recorded on 2026-12-13 and
    `Q-017`'s own run reproduced per participant; 19.25 to 50.57 µV is that run's RMS range.
    """
    assert len(MEASURED_FOOTINGS) == 18, "DS-003 has 18 participants and no session level"
    assert sum(dropped for _, _, dropped, _ in MEASURED_FOOTINGS) == (
        MEASURED_FOOTING_DROPPED_TOTAL
    )
    rms = sorted(value for _, _, _, value in MEASURED_FOOTINGS)
    assert (rms[0], rms[-1]) == (19.25, 50.57)
    truncated = [row for row in MEASURED_FOOTINGS if row[1] != REFERENCE_WINDOW]
    assert [row[0] for row in truncated] == ["sub-003"], "RF-10 truncated exactly one window"


def test_the_truncated_window_is_judged_by_the_same_absolute_limit_and_not_by_its_own_length() -> (
    None
):
    """`RF-14`'s marked reading: the **absolute 350** the owner wrote, not 349.98 per window.

    A limit rescaled to each window would be a rule the owner did not write, and `sub-003`'s
    14,999 samples are the only place the two readings differ - by one sample, with that footing at
    82 dropped, under a quarter of either.
    """
    judgement = judge_reference(footing_at(dropped=350, n_samples=14_999))
    assert judgement.window_samples == 14_999
    assert judgement.dropped_limit == REFERENCE_DROPPED_LIMIT
    assert judgement.rejected is False
    assert REJECTION.dropped_limit_rescaled_to(14_999) == 350, "the two readings differ by 0 here"


# --- RF-14: a failed footing falls to the floor, named, and is never excluded ----------------


def test_a_failed_footing_falls_back_to_the_floor_and_names_its_participant() -> None:
    """`CA-11`'s second and fourth failures, and `Q-017`'s own words, both halves at once."""
    verdict = FootingVerdict(
        footing=footing_at(dropped=351, participant="sub-004"),
        judgement=judge_reference(footing_at(dropped=351, participant="sub-004")),
    )
    assert verdict.failed is True
    assert verdict.excluded is False, "exclusion was option C and the owner discarded it"
    assert verdict.for_normalisation() is None, "a figure is not computed against a failed footing"
    assert "sub-004" in verdict.named()
    assert "RF-10" in verdict.basis and "no per-participant normalisation" in verdict.basis


def test_a_footing_that_passes_is_the_divisor_and_says_which_window_it_is() -> None:
    verdict = FootingVerdict(
        footing=footing_at(dropped=24), judgement=judge_reference(footing_at(dropped=24))
    )
    assert verdict.failed is False
    assert verdict.for_normalisation() is not None
    assert ADMISSIBLE_MARKER in verdict.basis
    assert "Q-012" in verdict.basis


def test_the_screening_names_every_participants_basis_whether_it_failed_or_not() -> None:
    """`CA-11`'s fourth failure: a table that does not name **per participant** which footing."""
    passed = screen(epochs_of(epoch_at()), footing_at(dropped=24))
    dropped_to_the_floor = screen(epochs_of(epoch_at()), footing_at(dropped=400))
    assert "the per-participant footing" in passed.report.declared()["footing"]
    assert "RF-10's floor" in dropped_to_the_floor.report.declared()["footing"]
    assert dropped_to_the_floor.report.declared()["footing"].startswith("sub-001:")
    assert len(dropped_to_the_floor.survivors) == 1, (
        "a failed footing drops the participant to the floor and keeps every epoch it had: "
        "Q-017 refused exclusion, so nothing about the epochs changes"
    )


# --- CA-5: the proportion per difficulty band, which cannot be lost --------------------------


def two_bands() -> Epochs:
    """Two difficulty bands, one of which loses an epoch and one of which loses none."""
    return epochs_of(
        epoch_at(trial=1, band="3.4-4.1", dropped=36),
        epoch_at(trial=2, band="3.4-4.1"),
        epoch_at(trial=3, band="4.2-5.1"),
        epoch_at(trial=4, band="4.2-5.1"),
    )


def test_the_proportion_is_reported_per_difficulty_band_and_not_only_as_a_total() -> None:
    """`CA-5`'s first failure. An aggregated figure cannot show an asymmetry, which is the point."""
    report = screen(two_bands(), footing_at()).report
    per_band = report.proportion_per_band()
    assert sorted(per_band) == ["3.4-4.1", "4.2-5.1"]
    assert per_band["3.4-4.1"] == pytest.approx(0.5)
    assert per_band["4.2-5.1"] == 0.0
    assert report.proportion == pytest.approx(0.25)
    assert per_band["3.4-4.1"] != report.proportion != per_band["4.2-5.1"], (
        "the per-band figures are not the total wearing a band's name"
    )


def test_zero_is_reported_as_zero_and_not_as_an_absent_row() -> None:
    """`RF-8`'s second obligation. *An absent caveat and a caveat of zero read the same.*"""
    report = screen(two_bands(), footing_at()).report
    clean = next(count for count in report.per_band if count.band == "4.2-5.1")
    assert clean.rejected == 0
    assert clean.proportion == 0.0
    assert "0 of 2 rejected (0.00%)" in str(clean)
    nothing_rejected = screen(epochs_of(epoch_at()), footing_at()).report
    assert nothing_rejected.proportion_per_band() == {"3.4-4.1": 0.0}


def test_each_criterion_is_counted_separately_per_band_and_in_total() -> None:
    """`RF-8`'s fourth obligation: a change to either criterion is visible, not netted off."""
    cut = epochs_of(
        epoch_at(trial=1, dropped=36),
        epoch_at(trial=2, microvolts=SUB_005_RMS_UV, dropped=SUB_005_DROPPED),
        epoch_at(trial=3),
    )
    report = screen(cut, footing_at()).report
    assert (report.by_dropped, report.by_rms, report.rejected) == (1, 1, 2)
    only_band = report.per_band[0]
    assert (only_band.by_dropped, only_band.by_rms) == (1, 1)
    assert "1 by dropped samples and 1 by RMS" in str(only_band)


def test_the_trial_set_the_proportion_is_over_is_named_seventy_or_sixty_three() -> None:
    """`RF-8`'s third obligation and `CA-5`'s last clause: over 63 it is another number."""
    with_tutorial = screen(
        epochs_of(epoch_at(trial=1, is_tutorial=True), epoch_at(trial=2)), footing_at()
    ).report
    without = screen(epochs_of(epoch_at(trial=2)), footing_at()).report
    assert "tutorial items included" in with_tutorial.trial_set
    assert "tutorial items excluded" in without.trial_set
    assert "70 trials per participant" in with_tutorial.trial_set
    assert "63 without" in with_tutorial.trial_set
    assert with_tutorial.considered == 2, "the denominator is counted and never assumed"


def test_the_count_travels_with_every_surviving_epoch_and_cannot_be_left_behind() -> None:
    """`RF-8`'s *travels with*, made structural: there is no survivor without its report.

    This is the design decision of this story, and it is asserted rather than described: `screen`
    hands back `Survivor` objects, each carrying the whole `RejectionReport`, so a later layer
    cannot hold a surviving epoch without also holding the proportion it owes its reader.
    """
    screened = screen(two_bands(), footing_at())
    assert len(screened.survivors) == 3
    assert all(isinstance(survivor, Survivor) for survivor in screened.survivors)
    for survivor in screened.survivors:
        assert survivor.screening is screened.report
        assert survivor.screening.rejected == 1
        assert survivor.screening.proportion_per_band()[survivor.band] is not None


def test_no_field_of_the_result_hands_back_a_bare_collection_of_surviving_epochs() -> None:
    """The other half: the convenient path is where a proportion gets dropped on the floor.

    A `Screened` with an `epochs` tuple beside its report would satisfy every assertion above and
    lose the count the first time somebody reached for the shorter name. So the check is over the
    type: no field of `Screened` holds an `Epoch`, and the only route to one is through a
    `Survivor`, which carries the report with it.
    """
    screened = screen(two_bands(), footing_at())
    for field in fields(Screened):
        value = getattr(screened, field.name)
        assert not isinstance(value, Epoch), f"Screened.{field.name} is a bare epoch"
        if isinstance(value, tuple):
            assert not any(isinstance(item, Epoch) for item in value), (
                f"Screened.{field.name} is a bare collection of epochs, so the proportion can be "
                "left behind by anybody who reaches for it"
            )
    assert all(isinstance(getattr(screened.survivors[0], f.name), object) for f in fields(Survivor))
    assert {f.name for f in fields(Survivor)} == {"epoch", "screening", "judgement"}


def test_the_declaration_carries_everything_a_report_owes_its_reader() -> None:
    declared = screen(two_bands(), footing_at()).report.declared()
    assert declared["considered"] == "4"
    assert declared["rejected"] == "1"
    assert declared["kept"] == "3"
    assert declared["proportion"] == "25.00%"
    assert "band 3.4-4.1" in declared and "band 4.2-5.1" in declared
    assert "max_dropped_samples_eeg: 35.0" in declared["by_dropped_samples"]
    assert "not the referent's" in declared["by_rms"]
    assert "quality certificate" in declared["what_it_may_not_claim"], (
        "zero over a threshold is not a quality certificate, and that sentence travels with the "
        "figures rather than with the documentation"
    )


# --- RF-7: before anything is computed, and not as a filter on an output ---------------------


def test_this_module_computes_no_spectrum_and_imports_nothing_that_does() -> None:
    """`RF-7`: *rejection happens before anything is computed.*

    A rejection applied to the output would be a filter over features - the same 13 epochs gone
    from a table, and a spectrum estimated from samples the rule had already condemned. Asserted
    over the source, because the two arrangements are indistinguishable from the final table.
    """
    source = SOURCE.read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module is not None
    } | {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    }
    assert "neuroprofile.signal.spectra" not in imported
    assert not any("scipy" in name for name in imported)
    names = {
        node.id if isinstance(node, ast.Name) else node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Name | ast.Attribute)
    }
    assert not {"estimate_spectrum", "welch", "density", "Spectrum"} & names


def test_the_spectrum_does_not_import_the_rejection_either_which_is_the_same_boundary() -> None:
    """If `spectra.py` reached for this module, the rejection would have become a filter there."""
    tree = ast.parse(Path(WINDOWS_SOURCE.parent / "spectra.py").read_text(encoding="utf-8"))
    imported = {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module is not None
    }
    assert "neuroprofile.signal.rejection" not in imported


def test_the_survivors_are_the_set_a_feature_is_computed_on_and_the_denominator_is_stated() -> None:
    """`RF-7`'s consequence: one row per **surviving** epoch, and the denominator said out loud."""
    screened = screen(two_bands(), footing_at())
    assert len(screened) == screened.report.kept == 3
    assert screened.report.considered == 4
    assert [judgement.what for judgement in screened.rejected] == [
        "trial 1 of sub-001, band 3.4-4.1"
    ]
    assert all(not survivor.judgement.rejected for survivor in screened.survivors)


# --- CA-7: PRD-002 still rejects nothing -----------------------------------------------------


def test_the_rejection_did_not_migrate_into_the_epoching_layer() -> None:
    """`CA-7`. `PRD-002` is `done` with `CA-6` intact, and its per-window counts are the input here.

    So `signal/windows.py` must still name no threshold and import nothing from this module. A
    rejection retrofitted there would be a change to a `done` PRD, which is the owner's.
    """
    source = WINDOWS_SOURCE.read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module is not None
    }
    assert "neuroprofile.signal.rejection" not in imported
    numbers = {
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, int | float)
    }
    assert not {35, 350} & numbers, (
        "signal/windows.py carries one of this rule's thresholds. PRD-002 rejects nothing and its "
        "RF-6 counts without discarding; the criterion belongs to the layer that computes a number."
    )
    compared = {
        node.comparators[0].value
        for node in ast.walk(tree)
        if isinstance(node, ast.Compare)
        and isinstance(node.comparators[0], ast.Constant)
        and isinstance(node.comparators[0].value, int | float)
    }
    assert not {35, 350, 100} & compared, (
        "signal/windows.py compares something against one of this rule's thresholds. Its 100 is a "
        "percentage in a format string and nothing else, and its CA-6 is what that keeps."
    )
    assert "reject" not in {
        node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
    }


def test_the_epoching_layer_still_emits_every_trial_it_was_given() -> None:
    """The same criterion from the other side: nothing is missing from what `PRD-002` hands over."""
    cut = cut_and_filtered()
    assert len(cut.epochs) == 1
    assert cut.epochs[0].dropped.samples == 0
    screened = screen(cut, footing_of(cut.reference))
    assert screened.report.considered == len(cut.epochs)


# --- RF-1: PRD-002's own types, filtered by RF-7's own filter --------------------------------


def test_an_epoch_cut_and_filtered_by_the_layers_below_is_judged_through_their_types() -> None:
    """`RF-1`: `Epochs`, `Epoch`, `Reference` and `Footing` in; no path built and no file opened."""
    cut = cut_and_filtered()
    screened = screen(cut, footing_of(cut.reference))
    assert len(screened.survivors) == 1
    judgement = screened.survivors[0].judgement
    assert judgement.window_samples == EPOCH_SAMPLES, "PRD-002's 6 s window at 250 Hz"
    assert judgement.n_channels == len(NAMES)
    assert judgement.rms_measured_uv == pytest.approx(21.2, abs=1.0), (
        "30 µV amplitude at 10 Hz, inside RF-7's 2-40 Hz band, is about 21 µV RMS"
    )
    assert screened.footing.judgement.window_samples == FOOTING_SAMPLES
    assert screened.footing.failed is False


def test_the_reference_and_the_footing_are_judged_as_the_same_window() -> None:
    """`RF-14` reaches the window whether it arrives as `PRD-002`'s type or as `Q-012`'s."""
    cut = cut_and_filtered()
    as_reference = judge_reference(cut.reference)
    as_footing = judge_reference(footing_of(cut.reference))
    assert as_reference.rms_measured_uv == as_footing.rms_measured_uv
    assert as_reference.dropped_limit == as_footing.dropped_limit == REFERENCE_DROPPED_LIMIT
    assert "reference window of sub-001" in as_reference.what
    assert "footing of sub-001" in as_footing.what


def test_a_judgement_is_bit_identical_from_the_same_samples() -> None:
    """`RNF-6`. Nothing here is random, and this is how that stays true."""
    epoch = epoch_at(dropped=12, microvolts=42.5)
    assert judge_epoch(epoch).rms_measured_uv == judge_epoch(epoch).rms_measured_uv


# --- what the rule has no reading for, refused with its reason -------------------------------


def test_an_unfiltered_epoch_is_refused_rather_than_judged() -> None:
    """`RF-6`: the RMS is computed on the filtered signal, or the 13 would not reproduce."""
    with pytest.raises(RejectionError) as raised:
        judge_epoch(epoch_at(filtered=False))
    assert "declares no filter" in "; ".join(raised.value.problems)
    assert "2-40 Hz" in "; ".join(raised.value.problems)


def test_an_empty_segment_is_refused_because_it_has_no_mean_of_squares() -> None:
    epoch = epoch_at()
    empty = Epoch(
        trial=epoch.trial,
        band=epoch.band,
        is_tutorial=False,
        block=epoch.block,
        span=epoch.span,
        data=np.zeros((len(NAMES), 0), dtype=np.float64),
        provenance=epoch.provenance,
        dropped=epoch.dropped,
    )
    with pytest.raises(RejectionError) as raised:
        judge_epoch(empty)
    assert "no sample" in "; ".join(raised.value.problems)


def test_screening_one_participants_epochs_against_anothers_footing_is_refused() -> None:
    """A footing judges its own participant's divisor, and a figure names whose it is."""
    with pytest.raises(RejectionError) as raised:
        screen(epochs_of(epoch_at()), footing_at(participant="sub-004"))
    assert "sub-004" in str(raised.value)
    assert "footing_of(epochs.reference)" in "; ".join(raised.value.problems)


# --- the figures on record, checked against each other and not recomputed ---------------------


def test_the_thirteen_of_one_thousand_two_hundred_and_sixty_is_internally_consistent() -> None:
    """`CA-9` is the owner's; this asserts only that the figures on record agree with each other.

    13 of 1,260 is 1.03 %, the spread 3, 2, 2, 2, 2, 2, 0 over the seven difficulty bands sums to
    the 13, and 1,247 survive. Measured 2026-12-13 and recorded in `Q-007`'s closure, in
    `validation-protocol.md` and in `PRD-003` §2 - three places, one set of numbers.
    """
    assert sum(MEASURED_SPREAD) == MEASURED_REJECTED
    assert len(MEASURED_SPREAD) == 7, "DS-003's seven difficulty bands, 180 trials each"
    assert MEASURED_EPOCHS - MEASURED_REJECTED == MEASURED_SURVIVORS
    assert round(100 * MEASURED_REJECTED / MEASURED_EPOCHS, 2) == 1.03
    assert len(MEASURED_FOOTINGS) > MEASURED_PARTICIPANTS, (
        "the rejection is per epoch and no participant is rejected by it"
    )


# --- the scope boundary, asserted rather than promised ----------------------------------------


def test_this_module_names_no_frequency_band_and_computes_no_band_power() -> None:
    """A rejection is not a feature, and this story stops before the first number about a band.

    `RF-2`'s five frequency bands are story `#119`'s, the attenuation `#120`'s, the footing
    operator `#121`'s and the caveat table `#122`'s. A story that quietly does the next story's
    work is a scope change made in code, which `CLAUDE.md` reserves to the owner.
    """
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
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
    assert names & {"delta", "theta", "alpha", "beta", "highbeta"} == set()
    assert not {"trapezoid", "trapz", "log10"} & names
    assert "MEASURED_RESPONSE" not in names, "the attenuation is story #120's"
