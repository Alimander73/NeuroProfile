"""A figure that says where it came from, and a table that says what it may not claim. Story #122.

Requirements `RF-11`, `RF-12` and `RF-13`; criteria `CA-8` and `RNF-7`, with `CA-5`'s, `CA-13`'s and
`CA-14`'s reporting halves asserted over the row rather than over a document.

**Every assertion here is about the output object.** That is issue `#122`'s own sentence and it is
what separates this file from a review: a feature missing a provenance field fails, a table missing
a caveat fails, and a refusal that returns a plausible number instead of raising fails. Nothing is
asserted about `PRD-003`'s text, and nothing here reads the logbook.

***Amended 2026-12-29***, deliberately and in one place: the last test of this file reads the
**module's own prose**, because the sentence explaining `RF_11_FIELDS` miscounted it while every
assertion over the tuple passed. An assertion over an object cannot see a wrong sentence beside a
right object, which is `#154`'s finding one module over. It still asserts nothing about `PRD-003`'s
text and still reads no logbook.

**The fixtures are `tests/test_features.py`'s**, deliberately: the same 10 µV tone at 10 Hz on
`DS-003`'s own 19 recorded channel names, the same `REST_V` scale (`rejection.judge_reference`
measures the footing's RMS in microvolts, so a 1 V tone fails `RF-14` at 707,106 µV), and the same
19-of-19 montage `RF-16`'s map requires. What is new is that the chain starts at `rejection.screen`
rather than at `band_powers`, because this story's shape decision is that a reportable figure is
built from a `Survivor` and not from a `BandPowers`.

**`CA-9` is not re-walked here.** The owner met it on 2026-12-27 against the real copy and the walk
was extended to features the same evening. This suite is synthetic by `RNF-5` and `data/raw/` is
absent from this worktree: no figure in this file was computed from a recording.
"""

from __future__ import annotations

import ast
import inspect
import re
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from neuroprofile.data.events import Dropouts
from neuroprofile.signal.attenuation import AttenuationError
from neuroprofile.signal.bands import BANDS, BandError, band_powers
from neuroprofile.signal.features import (
    OPERATOR,
    Feature,
    FeatureError,
    Features,
    Unit,
    footing_powers_of,
)
from neuroprofile.signal.filters import DS003_FILTER, FilterParameters, Phase
from neuroprofile.signal.normalisation import ADMISSIBLE_MARKER, Footing, footing_of
from neuroprofile.signal.provenance import (
    NOT_EVIDENCE_ABOUT_THE_BRAIN,
    RF_11_FIELDS,
    RF_13_SUBJECTS,
    Caveat,
    Caveats,
    FeatureTable,
    Origin,
    ProvenanceError,
    ReportedFeature,
    Subject,
    checked,
    feature_table_of,
    origin_of,
)
from neuroprofile.signal.rejection import (
    REJECTION,
    FootingVerdict,
    Judged,
    Screened,
    Survivor,
    judge_epoch,
    judge_reference,
    screen,
)
from neuroprofile.signal.spectra import estimate_spectrum
from neuroprofile.signal.windows import (
    DroppedSamples,
    Epoch,
    Epochs,
    Provenance,
    Reference,
    SampleSpan,
)


def figure_of(row: ReportedFeature) -> Feature:
    """The row's `Feature`, asserting it is not one of `RF-10`'s floor.

    The type widened on 2026-12-31 with `#185`: a reported row's figure is a `Feature` **or** a
    `FloorFigure`, and a floor figure carries no ratio and no pair. Every test in this module is
    about the normalised path, so the narrowing is asserted here once rather than assumed at each
    site - and if a fixture ever lands on the floor by accident, this says so instead of an
    attribute error saying nothing.
    """
    assert isinstance(row.feature, Feature), (
        "this row is on RF-10's floor and carries no ratio and no pair (#185, 2026-12-31)"
    )
    return row.feature


def features_of_table(table: FeatureTable) -> Features:
    """The table's `Features`, asserting it is not a floor table. Same reason as `figure_of`."""
    assert isinstance(table.features, Features), "this table is on RF-10's floor (#185)"
    return table.features


SOURCE = Path(inspect.getsourcefile(feature_table_of) or "").resolve()

RATE_HZ = 250.0
EPOCH_SAMPLES = 1_500
FOOTING_SAMPLES = 15_000
EVENTS = "sub-001_task-arithmetic_events.tsv"
RECORDING = "sub-001_task-arithmetic_eeg.vhdr"
DATASET = "DS-003"
DATASET_VERSION = "v1.1.0"
DIFFICULTY_BAND = "3.3-4.2"
TRIAL = 7

# DS-003's 19 EEG channel names as its own channels.tsv spells and orders them, copied from
# tests/test_features.py and tests/test_bands.py rather than from the dataset card - the card spells
# two of them `Fp1` and `Fp2` and was the blind spot that let all 1,260 epochs be refused on the
# real copy with the suite green (story #120's CA-9 walk, 2026-12-27).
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

LOUD_V = 2.0e-4
"""141 µV RMS, which is above `Q-007`'s 100 and is therefore an epoch the rule rejects."""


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
    filter_parameters: FilterParameters | None = DS003_FILTER,
    dataset_version: str = DATASET_VERSION,
) -> Provenance:
    """Declares `RF-7`'s filter, because since `#120` a figure without one cannot be built.

    The tones are **not** actually filtered, for `tests/test_features.py`'s reason: what is under
    test here is the provenance and the refusals, so the signal stays exact.
    """
    return Provenance(
        participant=participant,
        recording=RECORDING,
        dataset=DATASET,
        dataset_version=dataset_version,
        trials_source=EVENTS,
        sampling_frequency_hz=RATE_HZ,
        channel_names=DS003_CHANNELS,
        channel_units=tuple("V" for _ in DS003_CHANNELS),
        filter_parameters=filter_parameters,
    )


def span_of(n_samples: int, *, start: int = 0) -> SampleSpan:
    return SampleSpan(
        start=start,
        stop=start + n_samples,
        sampling_frequency_hz=RATE_HZ,
        requested_start_s=start / RATE_HZ,
        requested_end_s=(start + n_samples) / RATE_HZ,
    )


def no_dropouts(n_samples: int) -> DroppedSamples:
    return DroppedSamples(
        samples=0, annotations=0, straddling=0, lines=(), window_samples=n_samples
    )


def epoch_at(
    amplitude_v: float = REST_V,
    *,
    participant: str = "sub-001",
    trial: int = TRIAL,
    band: str = DIFFICULTY_BAND,
    is_tutorial: bool = False,
    n_samples: int = EPOCH_SAMPLES,
    start: int = 30_000,
    filter_parameters: FilterParameters | None = DS003_FILTER,
    dataset_version: str = DATASET_VERSION,
) -> Epoch:
    """One labelled epoch, by default the 1,500 samples `PRD-002` guarantees."""
    return Epoch(
        trial=trial,
        band=band,
        is_tutorial=is_tutorial,
        block="main",
        span=span_of(n_samples, start=start),
        data=tone(amplitude_v, n_samples),
        provenance=provenance(
            participant=participant,
            filter_parameters=filter_parameters,
            dataset_version=dataset_version,
        ),
        dropped=no_dropouts(n_samples),
    )


def reference_at(amplitude_v: float = REST_V, *, participant: str = "sub-001") -> Reference:
    """The 60 s fixation window `Q-011` fixed and `Q-012` chose, at 250 Hz: 15,000 samples."""
    return Reference(
        marker=ADMISSIBLE_MARKER,
        span=span_of(FOOTING_SAMPLES),
        data=tone(amplitude_v, FOOTING_SAMPLES),
        provenance=provenance(participant=participant),
        dropped=no_dropouts(FOOTING_SAMPLES),
    )


def footing_at(amplitude_v: float = REST_V, *, participant: str = "sub-001") -> Footing:
    """The footing through the **named** path, which is the only one `RF-9` admits."""
    return footing_of(reference_at(amplitude_v, participant=participant))


def epochs_of(*of_them: Epoch, participant: str = "sub-001") -> Epochs:
    return Epochs(
        epochs=of_them,
        reference=reference_at(participant=participant),
        provenance=provenance(participant=participant),
        recording_dropouts=Dropouts(source=EVENTS, items=()),
    )


def screened_of(*of_them: Epoch, participant: str = "sub-001") -> Screened:
    """What `screen` hands over: survivors carrying the report of the set they survived."""
    return screen(epochs_of(*of_them, participant=participant), footing_at(participant=participant))


def table_of(epoch: Epoch | None = None, footing_v: float = REST_V) -> FeatureTable:
    """The whole named chain of this story, from `screen` to a reported figure."""
    screened = screened_of(epoch if epoch is not None else epoch_at(2.0 * REST_V))
    rest = footing_powers_of(
        FootingVerdict(
            footing=footing_at(footing_v), judgement=judge_reference(footing_at(footing_v))
        )
    )
    return feature_table_of(screened.survivors[0], rest)


def survivor_of(epoch: Epoch, *, judgement_of: Epoch | None = None) -> Survivor:
    """A `Survivor` assembled **by hand**, which is the thing `RF-12`'s refusals have to meet.

    `screen` cannot build a survivor whose judgement rejected it or whose judgement is another
    window's; a caller can, and `numpy` takes no instructions from this file. A refusal no input can
    reach would be worse than no refusal, so every one asserted below is reached this way.
    """
    judged = judgement_of if judgement_of is not None else epoch
    report = screened_of(epoch_at(REST_V)).report
    return Survivor(epoch=epoch, screening=report, judgement=judge_epoch(judged))


def rest_of(amplitude_v: float = REST_V, *, participant: str = "sub-001") -> object:
    footing = footing_at(amplitude_v, participant=participant)
    return footing_powers_of(FootingVerdict(footing=footing, judgement=judge_reference(footing)))


# --- RF-11: every feature says where it came from -----------------------------------------------


def test_every_reported_feature_states_every_field_rf_11_requires() -> None:
    """`RF-11` over the output: all 120 rows, every field, and none of them blank.

    Checked over **every** row rather than the first, because the epoch-side half of the provenance
    is one object shared by all of them while the attenuation pair and the footing's **value** are
    per figure - and those two are exactly what `RF-3` and `RF-11`'s 2026-12-24 amendment exist to
    keep.
    """
    table = table_of()

    assert table.n_rows == 120
    assert len(table.per_channel) == 95
    assert len(table.per_region) == 25
    for row in table.rows:
        assert row.missing() == (), f"{row.band} of {row.where} cannot state {row.missing()}"
        stated = row.declared()
        for field in RF_11_FIELDS:
            assert str(stated[field]).strip(), f"{field} is blank on {row.band} of {row.where}"


def test_the_provenance_is_the_epochs_own_and_not_something_a_caller_chose() -> None:
    """The five fields `#121`'s note said were missing, each read back as the epoch's own value."""
    epoch = epoch_at(2.0 * REST_V, trial=42, band="5.1-6.0", is_tutorial=True, start=12_500)
    row = table_of(epoch).of_channel("Fz", "alpha")
    stated = row.declared()

    assert stated["participant"] == "sub-001"
    assert stated["trial"] == "42"
    assert stated["difficulty_band"].startswith("5.1-6.0")
    assert "difficulty_range" in stated["difficulty_band"]
    assert stated["is_tutorial"] == "yes"
    # RF-11 asks for the window bounds in samples, which is the unit that is exact: 12,500 to 14,000
    # is PRD-002's 1,500-sample window, and the seconds beside it are derived and not the promise.
    assert stated["window_bounds_samples"] == "[12500, 14000) = 1500 samples"
    assert stated["dataset_version"] == DATASET_VERSION
    assert stated["dataset"] == DATASET


def test_a_reported_feature_states_the_filter_with_its_phase() -> None:
    """`RF-11`'s *with their phase*, as a key of its own so that one promise is one assertion."""
    stated = table_of().of_channel("Fz", "alpha").declared()

    assert stated["filter_phase"] == str(Phase.ZERO_PHASE)
    assert stated["filter"] == str(DS003_FILTER)
    assert "zero-phase" in stated["filter"]
    assert "2-40 Hz" in stated["filter"]


def test_a_reported_feature_states_the_footing_as_a_value_and_not_only_as_a_window() -> None:
    """`RF-11` as amended 2026-12-24, and `CA-14`'s second failure, on the row.

    *Without the value the referent's subtraction cannot be reconstructed from a logarithmic ratio.*
    So the test is not that the basis names the fixation window - it is that the **number** is there
    and is the footing's band power in **that** band, which is what a reconstruction needs.
    """
    table = table_of()
    row = table.of_channel("Fz", "alpha")
    stated = row.declared()

    assert "footing_power_v2" in RF_11_FIELDS
    assert "the 60 s fixation window" in stated["normalisation_basis"]
    assert float(stated["footing_power_v2"]) == pytest.approx(
        figure_of(row).footing_power.power_v2, rel=1e-12
    )
    assert float(stated["epoch_power_v2"]) == pytest.approx(
        row.feature.epoch_power.power_v2, rel=1e-12
    )
    # The pair is what makes the referent's cur - base exact, and it is exact on every row.
    for other in table.rows:
        rebuilt = figure_of(other).reconstruction()
        assert rebuilt.difference_v2 == (
            figure_of(other).epoch_power.power_v2 - figure_of(other).footing_power.power_v2
        )


def test_the_footing_value_is_the_footings_own_band_and_not_another() -> None:
    """One band's divisor is that band's, which is `RF-17`'s *same band* read off the row."""
    table = table_of()
    for band in BANDS.names:
        row = table.of_channel("Fz", band)
        assert figure_of(row).footing_power.band.name == band
        assert figure_of(row).epoch_power.band.name == band


def test_the_attenuation_arrives_in_story_120s_own_spelling_and_is_not_respelled() -> None:
    """`RF-3`'s pair, inherited whole. `#121`'s note asked for exactly this and it is cheap to keep.

    The keys are `BandAttenuation`'s, so a reader of a row and a reader of a band power read the
    same words; and this module writes no key of its own that would be a second answer to the same
    question.
    """
    row = table_of().of_channel("Fz", "delta")
    stated = row.declared()

    assert stated["attenuation_lower_edge"] == row.attenuation.lower.stated()
    assert stated["attenuation_upper_edge"] == row.attenuation.upper.stated()
    assert "zero-phase" in stated["attenuation_lower_edge"]
    assert str(DS003_FILTER) == stated["attenuation_measured_under"]

    # The keys are named in RF_11_FIELDS - that is where the requirement's list is written - and
    # nowhere else: this module states none of them itself, so there is no second answer to the
    # same question. Asserted over Origin.declared(), which is this story's own half.
    inherited = ("attenuation_lower_edge", "attenuation_upper_edge", "normalisation_basis")
    assert set(inherited) <= set(RF_11_FIELDS)
    assert set(inherited) & set(row.origin.declared()) == set()
    assert set(inherited) <= set(row.feature.declared())


def test_a_channel_row_names_its_channel_and_a_region_row_names_its_region() -> None:
    """`CA-13`'s fourth failure, read off the row rather than off the figure."""
    table = table_of()
    channel = table.of_channel("Fz", "theta").declared()
    region = table.of_region("frontal", "theta").declared()

    assert channel["channel"] == "Fz"
    assert channel["scope"] == "channel"
    assert region["region"] == "frontal"
    assert region["scope"] == "region"
    # The recorded spelling, not the map's: DS-003 writes FP1/FP2 and ROI_CHANNELS writes Fp1/Fp2.
    assert region["channels_averaged"] == "FP1, FP2, F3, F4, F7, F8, Fz"


def test_the_rejection_criteria_in_force_travel_on_every_row() -> None:
    """`RF-11`'s last clause, which is the rule the epoch was judged by and not a copy of it."""
    table = table_of()
    stated = table.rows[0].declared()

    assert stated["rejection_criteria"] == str(REJECTION)
    assert "35 dropped samples of 1500" in stated["rejection_criteria"]
    assert "100 uV RMS" in stated["rejection_criteria"]
    assert table.origin.rule is REJECTION


def test_origin_of_reads_the_survivor_and_takes_nothing_from_a_caller() -> None:
    """`origin_of` is public and is the reading written once; its fields are the epoch's own."""
    epoch = epoch_at(trial=3, band="0.6-1.5")
    origin = origin_of(screened_of(epoch).survivors[0])

    assert isinstance(origin, Origin)
    assert (origin.participant, origin.trial, origin.difficulty_band) == ("sub-001", 3, "0.6-1.5")
    assert origin.window.start == 30_000
    assert origin.window.n_samples == EPOCH_SAMPLES
    assert origin.filter_parameters == DS003_FILTER
    assert "trial 3 of sub-001" in str(origin)


# --- RF-12: it refuses, with the reason, rather than guessing ------------------------------------


def test_samples_whose_declared_filter_is_not_rf_7s_are_refused() -> None:
    """`RF-12`'s first refusal, and the one `#120`'s is narrower than.

    `RF-5`'s own check refuses `None` and a filter `MEASURED_RESPONSE` was not measured on. **The
    same edges applied single pass are measured** - both columns of that table exist - so they pass
    it and are not `RF-7`'s filter. This is the mutation issue `#122` names first: a figure whose
    declared phase is `single pass` while a zero-phase filter produced it.
    """
    single_pass = replace(DS003_FILTER, phase=Phase.SINGLE_PASS)
    epoch = epoch_at(filter_parameters=single_pass)

    with pytest.raises(ProvenanceError) as raised:
        origin_of(survivor_of(epoch))
    assert "single pass" in str(raised.value)
    assert "RF-7" in str(raised.value)
    assert "0.02%" in str(raised.value)


def test_samples_with_a_wholly_different_filter_or_none_at_all_are_refused() -> None:
    """The same refusal from the two sides `#120` already covered, now in `RF-12`'s own terms.

    The unfiltered epoch's verdict is taken from a healthy epoch of the same trial, because
    `judge_epoch` refuses an unfiltered segment itself (`RF-6`: the RMS is computed on the filtered
    signal). So the only way to offer this one is the hand-assembled survivor - which is exactly the
    input `RF-12`'s refusals have to meet, and the reason they are not branches no caller can reach.
    """
    with pytest.raises(ProvenanceError) as none_declared:
        origin_of(survivor_of(epoch_at(filter_parameters=None), judgement_of=epoch_at()))
    assert "declare no filter at all" in str(none_declared.value)

    other = replace(DS003_FILTER, high_pass_hz=1.0, low_pass_hz=35.0)
    with pytest.raises(ProvenanceError) as wrong:
        origin_of(survivor_of(epoch_at(filter_parameters=other)))
    assert "1-35 Hz" in str(wrong.value)


def test_an_epoch_whose_length_is_not_the_guaranteed_fifteen_hundred_is_refused() -> None:
    """`RF-12`'s second refusal, with the number read from `REJECTION` and never retyped."""
    short = epoch_at(n_samples=1_000)

    with pytest.raises(ProvenanceError) as raised:
        origin_of(survivor_of(short))
    assert "1000 samples" in str(raised.value)
    assert str(REJECTION.epoch_window_samples) in str(raised.value)
    assert "Q-017" in str(raised.value)


def test_a_rejected_epoch_offered_to_the_feature_path_is_refused_with_its_reason() -> None:
    """`RF-12`'s refusal that no earlier story could ask, and `RF-7` made into a refusal.

    A `BandPowers` does not know whether the epoch behind it survived `Q-007`; a `Survivor` carries
    the verdict. `screen` never builds this object - the loud epoch is not among its survivors - so
    it is assembled by hand, which is the only way a caller could offer one.
    """
    loud = epoch_at(LOUD_V)
    assert judge_epoch(loud).rejected
    assert screened_of(loud).survivors == ()

    with pytest.raises(ProvenanceError) as raised:
        feature_table_of(survivor_of(loud), rest_of())  # type: ignore[arg-type]
    assert "rejected" in str(raised.value)
    assert "RF-7" in str(raised.value)
    assert "141.4 uV RMS" in str(raised.value)
    assert "is above 100 uV" in str(raised.value)


def test_a_verdict_belonging_to_another_window_is_refused() -> None:
    """*Not rejected* must be a statement about **this** epoch, or it is no statement at all."""
    epoch = epoch_at(trial=7)
    other = epoch_at(trial=8)

    with pytest.raises(ProvenanceError) as raised:
        origin_of(survivor_of(epoch, judgement_of=other))
    assert "trial 7" in str(raised.value)
    assert str(Judged.EPOCH) in str(raised.value)


def test_a_frequency_band_outside_rf_2_is_refused_at_the_lookup_and_underneath() -> None:
    """`RF-12`'s third refusal, in `RF-12`'s terms where a report is read - and `#119`'s underneath.

    Two locks on the same door, like `CA-6`'s: the table answers a reader in a sentence about what
    is computable here, and `BANDS.band` still raises `BandError` with `Q-014`'s name in it.
    """
    table = table_of()

    for outside in ("gamma", "mu", "DELTA"):
        with pytest.raises(ProvenanceError) as raised:
            table.of_channel("Fz", outside)
        assert "RF-2's five bands" in str(raised.value)
        assert "Q-014" in str(raised.value)
        with pytest.raises(ProvenanceError):
            table.of_region("frontal", outside)

    with pytest.raises(BandError):
        BANDS.band("gamma")


def test_an_epoch_that_cannot_name_its_dataset_version_is_refused() -> None:
    """`RF-11`'s own refusal, in the same place: this layer opens no file and cannot look it up."""
    for blank in ("", "   "):
        with pytest.raises(ProvenanceError) as raised:
            origin_of(survivor_of(epoch_at(dataset_version=blank)))
        assert "no dataset version" in str(raised.value)
        assert "RNF-1" in str(raised.value)


def test_every_reason_arrives_at_once_rather_than_one_per_run() -> None:
    """`.problems` like every refusal before it, so that a caller fixing one sees the rest."""
    broken = epoch_at(n_samples=900, filter_parameters=None, dataset_version="")

    with pytest.raises(ProvenanceError) as raised:
        origin_of(survivor_of(broken, judgement_of=epoch_at()))
    assert len(raised.value.problems) == 3
    assert {"900 samples" in p for p in raised.value.problems} == {True, False}


def test_the_two_refusals_this_story_did_not_duplicate_are_still_in_force() -> None:
    """`RF-12`'s other two live where they were built, and the reportable path does not route round.

    *A footing that carries a condition* is `features.footing_powers_of`'s and fires here unchanged.
    *An attenuation figure for a frequency not in `MEASURED_RESPONSE`* is `measured_at`'s and
    **cannot** fire on this path, which is a consequence worth asserting rather than hiding: a
    filter that is not `RF-7`'s is refused by `RF-12`'s first refusal before a figure exists, and
    every edge of `RF-7`'s own filter is measured. So the stricter refusal comes first, and the one
    it covers is still reached through `band_powers`, which is its own story's path.
    """
    quiet = footing_at(0.0)
    with pytest.raises(FeatureError) as zero_footing:
        feature_table_of(
            screened_of(epoch_at(REST_V)).survivors[0],
            footing_powers_of(FootingVerdict(footing=quiet, judgement=judge_reference(quiet))),
        )
    assert "is zero" in str(zero_footing.value)
    assert "RF-17" in str(zero_footing.value)

    unmeasured = replace(DS003_FILTER, high_pass_hz=3.0, low_pass_hz=37.0)
    with pytest.raises(ProvenanceError) as first:
        origin_of(survivor_of(epoch_at(REST_V, filter_parameters=unmeasured)))
    assert "3-37 Hz" in str(first.value)

    with pytest.raises(AttenuationError) as not_measured:
        band_powers(estimate_spectrum(epoch_at(REST_V, filter_parameters=unmeasured)))
    assert "MEASURED_RESPONSE" in str(not_measured.value)


# --- RF-13: every table carries what it may not claim --------------------------------------------


def test_every_table_carries_every_caveat_rf_13_requires() -> None:
    """`RF-13` over the output: the sentences travel with the figures, and absence is detectable."""
    table = table_of()

    assert table.caveats.missing() == ()
    assert set(table.caveats.subjects) == set(RF_13_SUBJECTS)
    for row in table.rows:
        stated = row.declared()
        for subject in RF_13_SUBJECTS:
            assert str(stated[f"caveat {subject}"]).strip()


def test_a_table_built_without_one_of_its_caveats_is_refused() -> None:
    """*A caveat present in the logbook and absent from the table* fails, and this is where.

    `checked` is the function `feature_table_of` returns through, and it is public so that a table
    assembled any other way meets the same two requirements. Here one caveat is removed from a table
    that was complete, which is the shape of the mutation: nothing else changes, every figure is
    still right, and the table is still refused.
    """
    table = table_of()
    thinner = Caveats(items=tuple(c for c in table.caveats.items if c.subject is not Subject.BANDS))

    assert thinner.missing() == (Subject.BANDS,)
    with pytest.raises(ProvenanceError) as asked:
        thinner.of(Subject.BANDS)
    assert "no caveat about bands" in str(asked.value)

    uncaveated = FeatureTable(
        rows=tuple(
            ReportedFeature(feature=row.feature, origin=row.origin, caveats=thinner)
            for row in table.rows
        ),
        features=table.features,
        origin=table.origin,
        caveats=thinner,
        source=table.source,
    )
    with pytest.raises(ProvenanceError) as refused:
        checked(uncaveated)
    assert "no caveat about bands" in str(refused.value)
    assert "RF-13" in str(refused.value)

    # And the complete one passes the same gate, so the refusal is not simply always raised.
    assert checked(table) is table


def test_a_row_that_cannot_state_a_provenance_field_is_refused() -> None:
    """*A feature missing a provenance field fails*, over the row and not over a document.

    The row is built from a provenance whose dataset version is blank. `origin_of` refuses that
    epoch outright, so an `Origin` is edited instead - which is the only way the state is reachable
    and is why `checked` looks at every row rather than trusting the constructor.
    """
    table = table_of()
    without = replace(table.origin, dataset_version="")
    row = ReportedFeature(feature=table.rows[0].feature, origin=without, caveats=table.caveats)

    assert row.missing() == ("dataset_version",)
    with pytest.raises(ProvenanceError) as refused:
        checked(replace(table, rows=(row,)))
    assert "cannot state dataset_version, which RF-11 requires" in str(refused.value)
    assert "1 of this table's 1 figures" in str(refused.value)


def test_the_label_caveat_says_nominal_item_difficulty_and_names_this_epochs_band() -> None:
    """`RF-13`'s first bullet, `Q-002`'s own: the label is `difficulty_range` and never the load."""
    table = table_of(epoch_at(2.0 * REST_V, band="6.0-6.9"))
    caveat = table.caveats.of(Subject.LABEL)

    assert "difficulty_range" in caveat.sentence
    assert "never experienced load" in caveat.sentence
    assert "6.0-6.9" in caveat.sentence
    assert "Q-002" in caveat.decided_by


def test_the_band_caveat_names_delta_and_highbeta_and_not_beta() -> None:
    """`RF-13`'s list is the owner's, and option A of 2026-12-27 is why `beta` is not in it.

    The figures inside the sentence are **derived** from the bands' own measured pairs, not typed:
    `delta` loses 99.98 % at 1 Hz and `highbeta` 75.00 % at 40 Hz, and both are read off
    `MEASURED_RESPONSE` through `attenuation.py`. What is a constant is the **list**, because
    deriving it from `is_clean` would name `beta` (18.28 % at 30 Hz) and `theta`, which is the
    question the owner answered.
    """
    table = table_of()
    caveat = table.caveats.of(Subject.BANDS)

    assert NOT_EVIDENCE_ABOUT_THE_BRAIN == ("delta", "highbeta")
    assert "no result on delta or highbeta is evidence about the brain" in caveat.sentence
    assert "; beta loses" not in caveat.sentence
    assert "so beta loses" not in caveat.sentence

    attenuations = table.features.powers.attenuations
    for band in NOT_EVIDENCE_ABOUT_THE_BRAIN:
        pair = attenuations[band]
        assert f"{pair.lower.power_attenuated:.2%}" in caveat.sentence
        assert f"{pair.upper.power_attenuated:.2%}" in caveat.sentence
    # beta is not named, and it is not uncaveated either: its own figure carries its own pair.
    beta = table.of_channel("Fz", "beta").declared()
    assert "18.28% attenuated at 30 Hz" in beta["attenuation_upper_edge"]


def test_the_normalisation_caveat_quotes_the_operators_own_sentence() -> None:
    """`RF-13`'s third bullet. `#121` put that sentence on the operator; this quotes it."""
    caveat = table_of().caveats.of(Subject.NORMALISATION)

    assert OPERATOR.declared()["label"] in caveat.sentence
    assert "the 60 s fixation window" in caveat.sentence
    assert "Q-012" in caveat.decided_by


def test_the_rejection_caveat_carries_the_proportion_per_difficulty_band() -> None:
    """`RF-13`'s fourth bullet and `CA-5`: per band, zero as zero, each criterion with its own."""
    kept = epoch_at(REST_V, trial=1, band="0.6-1.5")
    loud = epoch_at(LOUD_V, trial=2, band="1.5-2.4")
    screened = screened_of(kept, loud)
    table = feature_table_of(screened.survivors[0], rest_of())  # type: ignore[arg-type]
    caveat = table.caveats.of(Subject.REJECTION)

    assert "0.6-1.5 0 of 1 (0.00%)" in caveat.sentence
    assert "1.5-2.4 1 of 1 (100.00%)" in caveat.sentence
    assert "0 by dropped samples and 1 by RMS" in caveat.sentence
    assert "not the referent's" in caveat.sentence
    assert "not a quality certificate" in caveat.sentence
    assert "Q-007" in caveat.decided_by


def test_the_estimator_caveat_is_read_off_the_two_spectra_and_not_written_down() -> None:
    """`CA-14`'s fifth failure. `#121` measured why: a literal 59 is wrong for `sub-003`."""
    caveat = table_of().caveats.of(Subject.ESTIMATOR)

    assert "the epoch averages 5 Welch segment(s) and the footing 59" in caveat.sentence
    assert "biased and not merely noisy" in caveat.sentence
    assert caveat.sentence == features_of_table(table_of()).segments.stated()


def test_no_segment_count_and_no_window_length_is_written_into_this_module() -> None:
    """`#121`'s own test, kept here: the caveat's numbers are measured, never typed.

    A literal `59` would have been the wrong caveat on `sub-003`, whose reference window `PRD-002`'s
    `RF-10` truncates to 14,999 samples and which averages **58** - 8,220 of the real copy's 149,640
    features, measured on 2026-12-27.
    """
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    literals = {
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, int | float)
    }

    assert 58 not in literals
    assert 59 not in literals
    assert 1_500 not in literals
    assert 15_000 not in literals
    assert 120 not in literals


def test_the_unit_caveat_names_the_unit_the_table_is_in() -> None:
    """`CA-14`'s fourth failure: a table in either unit that does not say which."""
    table = table_of()
    caveat = table.caveats.of(Subject.UNIT)

    assert table.unit is Unit.LOG10_RATIO
    assert str(Unit.LOG10_RATIO) in caveat.sentence
    assert str(Unit.DECIBELS) in caveat.sentence
    assert table.declared()["table_unit"] == str(Unit.LOG10_RATIO)


def test_the_pair_and_not_a_result_caveats_are_there_and_say_what_they_say() -> None:
    """The two that bound a reader rather than a figure: the 0.269 comparison, and `Q-004`."""
    caveats = table_of().caveats

    assert "0.269" in caveats.of(Subject.PAIR).sentence
    assert "reconstructible exactly" in caveats.of(Subject.PAIR).sentence
    not_a_result = caveats.of(Subject.NOT_A_RESULT).sentence
    assert "no split, no model, no metric and no interval" in not_a_result
    assert "Q-004" in not_a_result and "Q-005" in not_a_result
    assert "is not a test" in not_a_result


def test_a_caveat_names_the_decision_that_put_it_there() -> None:
    """A sentence whose source nobody can name is the defect a number without its command is."""
    for caveat in table_of().caveats.items:
        assert isinstance(caveat, Caveat)
        assert caveat.decided_by.strip()
        assert str(caveat.subject) in str(table_of().caveats)


# --- RNF-6, CA-8 and the boundaries --------------------------------------------------------------


def test_two_independent_runs_of_the_whole_chain_give_identical_declarations() -> None:
    """`RNF-6`: bit-identical features, asserted across **two runs** and never against one.

    *A determinism check that passes only because it compares a run with itself* is the fourth
    mutation issue `#122` names, and it is the reason the two tables are built separately here and
    asserted to be different objects before their contents are compared.
    """
    first = table_of()
    second = table_of()

    assert first is not second
    assert first.features is not second.features
    assert first.rows[0] is not second.rows[0]
    assert len(first.rows) == len(second.rows)
    for left, right in zip(first.rows, second.rows, strict=True):
        assert left.declared() == right.declared()
        assert figure_of(left).log10_ratio == figure_of(right).log10_ratio
    assert first.declared() == second.declared()


def test_this_module_reaches_into_no_other_storys_work_and_imports_no_estimator() -> None:
    """The courtesy `#117` asked of whoever came next, kept by `#119`, `#120`, `#121` and this one.

    `MEASURED_RESPONSE` is read in `attenuation.py`, the thresholds live in `REJECTION`, `welch` is
    called in `spectra.py` and the integral is `bands.py`'s. This module reads the **objects** those
    modules produce and none of their internals.
    """
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    names = {
        node.id if isinstance(node, ast.Name) else node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Name | ast.Attribute)
    }
    forbidden = {
        "MEASURED_RESPONSE",
        "judge_epoch",
        "judge_reference",
        "footing_of",
        "welch",
        "trapezoid",
    }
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
    assert "numpy" not in imported, "nothing here touches an array; it reads objects"


def test_the_table_states_what_built_it_without_copying_a_number() -> None:
    """A table's own declaration inherits the layer's rather than restating it."""
    table = table_of()
    stated = table.declared()

    assert stated["rows"] == "120"
    assert stated["provenance_fields"] == ", ".join(RF_11_FIELDS)
    assert stated["participant"] == "sub-001"
    assert stated["per_channel_features"] == "95"
    assert stated["per_region_features"] == "25"
    assert "120 reported features of trial" in str(table)


# --- The prose, because an assertion over the tuple cannot see a wrong sentence beside it --------


COUNT_WORDS = {9: "nine", 11: "eleven", 12: "Twelve", 13: "thirteen"}
"""The English words for the counts in play around `RF_11_FIELDS`, so prose can be searched."""


def test_the_prose_of_this_module_counts_the_same_as_its_tuple() -> None:
    """2026-12-29. The tuple was right and the sentence explaining it was not.

    `RF_11_FIELDS`' docstring said **11** of the thirteen keys were `RF-11`'s ten and then named
    `dataset_version` separately, as if the manifest's field came from outside the requirement. It
    is the tenth item of it, so the 11 keys rendered **nine** items, not ten. Nothing failed: every
    assertion in this file reads the tuple or a row built from it, and both were always right.

    So this one reads the file instead, and its rule is the blunt one `#154` settled on: the module
    says *twelve of the thirteen*, with both words taken from `len(RF_11_FIELDS)` rather than typed
    here, and the English word for 11 appears nowhere in it. A sentence that needs that word is a
    sentence about the old miscount, and it belongs in the logbook entry that records it.
    """
    source = SOURCE.read_text(encoding="utf-8")
    rf_11s_own = COUNT_WORDS[len(RF_11_FIELDS) - 1]
    all_of_them = COUNT_WORDS[len(RF_11_FIELDS)]

    assert f"{rf_11s_own} of the {all_of_them}" in source, (
        f"the module no longer says {rf_11s_own} of the {all_of_them} keys are RF-11's ten; a "
        "provenance field was added or removed without the sentence above the tuple following it"
    )

    word_for_eleven = re.compile(rf"\b{COUNT_WORDS[11]}\b", flags=re.IGNORECASE)
    offenders = [
        number for number, line in enumerate(source.splitlines(), 1) if word_for_eleven.search(line)
    ]
    assert offenders == [], (
        f"provenance.py uses the word for 11 at line(s) {offenders}. Eleven of these keys render "
        "nine of RF-11's ten items, which is the miscount corrected on 2026-12-29; if 11 is now a "
        "real count of something here, it belongs in RF-11 itself rather than beside the tuple"
    )
