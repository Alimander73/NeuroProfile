"""What a per-participant transform may be fitted on, and the refusal of what it may not.

Story #63 of PRD-002: criterion `CA-5`, the part of `RF-5` that makes the admissible option
reachable, and `CA-7`. The last story of epic #57.

The rule under test is not this layer's invention. `Q-012` closed on 2026-12-11 choosing the
protocol's 60 s fixation as the footing and **deferring** a z-score over the participant's own
labelled trials; `validation-protocol.md` forbids the deferred shape under claim `C-1` until it
carries a rule of its own, and says of itself that *"this rule is prose and nothing asserts it."*
These tests are what stops that sentence being true.

**What they do not assert**, written down so nobody mistakes them for proof: nothing here prevents
somebody concatenating `epoch.data` by hand and fitting whatever they like. What is asserted is that
the **named** path yields the admissible footing, that asking it for the inadmissible one is refused
with its reason, and that the protocol's own checker agrees with what this layer hands over.
"""

from __future__ import annotations

import warnings

import numpy as np
import pytest

from neuroprofile.data.brainvision import Samples
from neuroprofile.data.events import BaselineWindow, Dropouts
from neuroprofile.data.trials import Block, Trial, TrialTable, TutorialItems
from neuroprofile.signal.normalisation import (
    ADMISSIBLE_MARKER,
    Footing,
    NormalisationError,
    footing_of,
)
from neuroprofile.signal.windows import Epochs, epoch_recording
from neuroprofile.validation import (
    FIXATION_MARKER,
    LeakageError,
    Normalisation,
    assert_admissible,
    normalisation_violations,
)

RATE_HZ = 250.0
TOTAL_SAMPLES = 50_000
NAMES = ("Pz", "Fz", "Cz")
EVENTS = "sub-001_task-arithmetic_events.tsv"
RECORDING = "sub-001_task-arithmetic_eeg.vhdr"


def recording() -> Samples:
    data = np.arange(len(NAMES) * TOTAL_SAMPLES, dtype=np.float64).reshape(
        len(NAMES), TOTAL_SAMPLES
    )
    return Samples(
        source=RECORDING,
        data=data,
        channel_names=NAMES,
        channel_units=tuple("V" for _ in NAMES),
        sampling_frequency_hz=RATE_HZ,
    )


def baseline(marker: str = ADMISSIBLE_MARKER, *, start_s: float = 10.0) -> BaselineWindow:
    return BaselineWindow(
        start_s=start_s,
        end_s=start_s + 60.0,
        marker=marker,
        source=EVENTS,
    )


def trial(index: int, cue_onset_s: float) -> Trial:
    return Trial(
        index=index,
        band="3.4-4.1",
        field="difficulty_range",
        block=Block.MAIN,
        is_tutorial=False,
        cue_onset_s=cue_onset_s,
        calc_start_s=cue_onset_s - 6.0,
        calc_end_s=cue_onset_s,
        answer_start_s=cue_onset_s,
        answer_end_s=cue_onset_s + 2.0,
        cue_line=10 + index,
        outcome_line=11 + index,
    )


def epochs_of(*trials: Trial, marker: str = ADMISSIBLE_MARKER) -> Epochs:
    return epoch_recording(
        recording(),
        TrialTable(
            source=EVENTS,
            trials=trials,
            tutorial=TutorialItems.INCLUDED,
            blocks=(),
        ),
        baseline(marker),
        participant="sub-001",
        dataset="DS-003",
        dataset_version="v1.1.0",
        dropouts=Dropouts(source=EVENTS, items=()),
    )


# --- the admissible footing, which has to actually arrive -----------------------------------


def test_the_reference_window_reaches_the_consumer() -> None:
    """`RF-5`'s other half. If the admissible footing does not arrive, the inadmissible one is the
    only thing that works, and then the refusal below is a sign on a door with no room behind it."""
    cut_out = epochs_of(trial(1, 120.0))
    footing = footing_of(cut_out.reference)
    assert isinstance(footing, Footing)
    assert footing.participant == "sub-001"
    assert footing.marker == ADMISSIBLE_MARKER
    assert footing.n_samples == 15_000
    assert footing.n_channels == 3
    assert footing.channel_names == NAMES


def test_the_footing_carries_the_samples_of_the_reference_and_not_a_copy_of_a_trial() -> None:
    cut_out = epochs_of(trial(1, 120.0))
    footing = footing_of(cut_out.reference)
    np.testing.assert_array_equal(footing.data, cut_out.reference.data)
    assert footing.data[0, 0] == 2500.0, "sample 2500 is the 10.0 s mark at 250 Hz"


def test_the_footing_says_it_carries_no_condition() -> None:
    """A property rather than a comment, so that it can be asserted."""
    footing = footing_of(epochs_of(trial(1, 120.0)).reference)
    assert footing.carries_a_condition is False
    assert footing.declared()["carries_a_condition"] == "no"
    assert "Q-012" in footing.declared()["authority"]


def test_the_footing_states_its_own_provenance() -> None:
    footing = footing_of(epochs_of(trial(1, 120.0)).reference)
    declared = footing.declared()
    assert declared["participant"] == "sub-001"
    assert declared["marker"] == ADMISSIBLE_MARKER
    assert declared["samples"] == "15000"
    assert str(footing).startswith("footing for sub-001 from")


# --- CA-5: the deferred option is refused, with its reason ----------------------------------


def test_a_transform_fitted_on_the_labelled_trials_is_refused() -> None:
    """`CA-5`, asked for in the forbidden form: hand the trials themselves to the fit."""
    cut_out = epochs_of(trial(1, 120.0), trial(2, 140.0))
    with pytest.raises(NormalisationError) as raised:
        footing_of(list(cut_out.epochs))
    joined = "; ".join(raised.value.problems)
    assert "2 labelled trial(s)" in joined
    assert "Q-012" in joined, "the refusal names the decision that deferred this"
    assert "validation-protocol.md, claim C-1" in joined
    assert "fold's class distribution" in joined
    assert "pass epochs.reference" in joined, "and it names the admissible path"


def test_a_single_labelled_trial_is_refused_and_named() -> None:
    cut_out = epochs_of(trial(7, 120.0))
    with pytest.raises(NormalisationError, match="trial 7, band '3.4-4.1'"):
        footing_of(cut_out.epochs[0])


def test_the_whole_epochs_container_is_refused_even_though_it_holds_the_reference() -> None:
    """Taking the reference silently out of a container full of labelled trials is how the
    convenient path becomes the inadmissible one. The caller says `epochs.reference` and means
    it."""
    cut_out = epochs_of(trial(1, 120.0), trial(2, 140.0))
    with pytest.raises(NormalisationError, match="an Epochs carrying 2 labelled trial"):
        footing_of(cut_out)


def test_an_arbitrary_array_is_refused_rather_than_fitted() -> None:
    """The laziest inadmissible path: hand over the samples and let the fit sort it out."""
    with pytest.raises(NormalisationError, match="may not be fitted on a ndarray"):
        footing_of(np.zeros((3, 1500)))


def test_the_refusal_is_a_refusal_and_not_a_warning() -> None:
    """`CA-5` says *fails*, and the issue says *"not that it warns, not that it logs"*.

    So this asserts both halves: the call raises, and it emits **no warning** on the way - because a
    pipeline that warns and then returns a transform has still fitted it.
    """
    cut_out = epochs_of(trial(1, 120.0))
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        with pytest.raises(NormalisationError):
            footing_of(cut_out.epochs[0])
    assert caught == [], "a warning instead of a refusal is how a rule becomes a log line"
    assert issubclass(NormalisationError, AssertionError), "it is not a recoverable condition"


def test_a_reference_from_the_wrong_marker_is_refused() -> None:
    """`CA-4`'s neighbour, from the normalisation side: the window has to be *that* window.

    The referent's own window is the concrete temptation, and the refusal names what was measured
    about it rather than asserting that it is wrong.
    """
    cut_out = epochs_of(trial(1, 120.0), marker="started_arithmetic")
    with pytest.raises(NormalisationError) as raised:
        footing_of(cut_out.reference)
    joined = "; ".join(raised.value.problems)
    assert "'started_arithmetic'" in joined
    assert ADMISSIBLE_MARKER in joined
    assert "40.25-58.28 s into the tutorial block in 18 of 18" in joined


# --- the protocol's own checker, and the crossing of the two halves --------------------------


def test_the_protocol_allows_the_footing_this_layer_hands_over() -> None:
    """The crossing. One half builds the declaration and never judges; the other judges and never
    sees an array. A mistake would have to be made identically in both to pass."""
    footing = footing_of(epochs_of(trial(1, 120.0)).reference)
    declared = footing.as_declared()
    assert declared == Normalisation(marker=FIXATION_MARKER, labelled_trials=0)
    assert normalisation_violations(declared, claim="unseen-participant") == []
    assert_admissible(declared, claim="unseen-participant")


@pytest.mark.parametrize("claim", ["unseen-participant", "unseen-session", "unseen-device"])
def test_a_footing_with_labelled_trials_is_refused_for_every_claim(claim: str) -> None:
    """**`Q-016`, and the behaviour it holds in place.** The protocol writes the rule under `C-1`
    and says nothing about `C-2` or `C-3`. The leak has the same shape under all three, so the same
    rule is applied - the strict direction. On 2026-12-13 the owner chose option D: that
    reading gets a
    question number rather than a confirmation, so this test asserts a **provisional** position and
    says so. Measured the same day: `DS-003` has no session level, so nothing runs under `C-2` yet.
    """
    leaky = Normalisation(marker=FIXATION_MARKER, labelled_trials=63)
    problems = normalisation_violations(leaky, claim=claim)
    assert len(problems) == 1
    assert "63 labelled trial(s)" in problems[0]
    assert claim in problems[0]
    with pytest.raises(LeakageError, match="fold's class distribution"):
        assert_admissible(leaky, claim=claim)


def test_the_checker_refuses_a_claim_the_protocol_does_not_define() -> None:
    with pytest.raises(ValueError, match="unknown claim"):
        normalisation_violations(Normalisation(FIXATION_MARKER, 0), claim="unseen-weather")


def test_a_footing_from_the_wrong_marker_is_refused_by_the_checker_too() -> None:
    declared = Normalisation(marker="started_arithmetic", labelled_trials=0)
    problems = normalisation_violations(declared, claim="unseen-participant")
    assert len(problems) == 1
    assert "carries no condition" in problems[0]


def test_both_faults_at_once_are_both_reported() -> None:
    """A checker that stops at the first problem makes the second one somebody's next surprise."""
    declared = Normalisation(marker="started_arithmetic", labelled_trials=70)
    assert len(normalisation_violations(declared, claim="unseen-participant")) == 2


def test_a_transform_that_is_not_per_participant_is_not_judged_by_the_marker_rule() -> None:
    """The rule amended into `C-1` is about the per-participant shape. A transform fitted on the
    training side is governed by `C-1`'s original rule and by `violations`, not by this one -
    and a checker that refuses everything is the one people switch off."""
    declared = Normalisation(marker="n/a", labelled_trials=0, per_participant=False)
    assert normalisation_violations(declared, claim="unseen-participant") == []
