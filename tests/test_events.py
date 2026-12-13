"""What the participant was doing, and what the label may not claim.

Story #31 of PRD-001: requirements `RF-8`, `RF-9`, `RF-10`, criterion `CA-4`.
Story #50: `CA-4` as amended on 2026-12-11, and `CA-9`.

Every band in this file is called `band-N`. The real Q-value ranges are **not** written here, and
not because they are secret: `DS-003`'s datasheet gives Q1 and Q7 and not the five between them, so
a fixture naming all seven would be five invented numbers dressed as the dataset. What these tests
assert is the **shape** - seven task bands, and a baseline that is a window rather than a value -
which is what requirement `RF-8` asks for and all that can be asserted without the file.

**The fixture changed in story #50.** It used to write one row per question with a `baseline` row
beside it, which is not the shape `DS-003` has. It now writes what `Q-009` established: a block
marker, then **two rows per question** - a cue carrying no label, and an outcome carrying it - with
the first cue **66 s** after the baseline marker, because 60 + 6 is the arithmetic that makes the
wrong baseline window look right.
"""

from __future__ import annotations

import inspect
from pathlib import Path

import pytest

from neuroprofile.data.events import (
    BASELINE_MARKER,
    BASELINE_SECONDS,
    DROPOUT_STREAM,
    DROPPED_SAMPLES_FIELD,
    DS003_DIFFICULTY,
    STREAM_COLUMN,
    BaselineWindow,
    DifficultyShape,
    Events,
    EventsError,
    LabelKind,
    baseline_window,
    block_counts,
    cue_form,
    difficulty_problems,
    read_events,
    require_difficulty_shape,
    trial_counts,
)
from neuroprofile.data.events import (
    dropouts as read_dropouts,
)

BANDS = tuple(f"band-{n}" for n in range(1, 8))
HEADER = f"onset\tduration\ttrial_type\tdifficulty_range\tistutorial\t{STREAM_COLUMN}"
TASK_STREAM = "arithmetic-Markers"

FIRST_CUE_S = 66.0
"""Where the first cue lands: 60 s of fixation plus the 6 s the first question is on screen."""


def events_file(
    tmp_path: Path,
    *,
    bands: tuple[str, ...] = BANDS,
    per_band: int = 2,
    tutorial_per_band: int = 1,
    dropouts: int = 0,
    dropped_samples: tuple[str, ...] | None = None,
    stream_column: str = STREAM_COLUMN,
    markers: bool = True,
    baseline_marker: str = BASELINE_MARKER,
    baseline_markers: int = 1,
    baseline_value: bool = False,
    header: str | None = None,
    body: str | None = None,
) -> Path:
    """Write one synthetic `*_events.tsv` in `DS-003`'s real shape and return it."""
    path = tmp_path / "sub-001_task-arithmetic_events.tsv"
    if header is not None or body is not None:
        path.write_text((header or "") + (body or ""), encoding="utf-8")
        return path

    counted = dropped_samples is not None
    tail = "\tn/a" if counted else ""
    first = header or HEADER.replace(STREAM_COLUMN, stream_column)
    lines = [first + ("\t" + DROPPED_SAMPLES_FIELD if counted else "")]

    def marker(name: str, onset: float) -> str:
        return f"{onset}\t0.0\t{name}\tn/a\tn/a\t{TASK_STREAM}{tail}"

    if markers:
        for _ in range(baseline_markers):
            lines.append(marker(baseline_marker, 0.0))
    onset = FIRST_CUE_S
    for band in bands:
        for index in range(per_band):
            tutorial = "true" if index < tutorial_per_band else "false"
            lines.append(f"{onset}\t0.0\t{cue_form(band)}\tn/a\tn/a\t{TASK_STREAM}{tail}")
            lines.append(f"{onset + 2.0}\t6.0\t{band}\t{band}\t{tutorial}\t{TASK_STREAM}{tail}")
            onset += 8.5
    if baseline_value:
        lines.append(f"{onset}\t60.0\tbaseline\tbaseline\tn/a\t{TASK_STREAM}{tail}")
        onset += 60.0
    if markers:
        lines.append(marker("finished_arithmetic", onset))
        onset += 1.0
    written = tuple("1" for _ in range(dropouts)) if dropped_samples is None else dropped_samples
    for count in written:
        duration = (
            0.0 if dropped_samples is None else int(count) / 250.0 if count.isdigit() else 0.0
        )
        suffix = f"\t{count}" if counted else ""
        lines.append(f"{onset}\t{duration}\tdropped_samples\tn/a\tn/a\t{DROPOUT_STREAM}{suffix}")
        onset += 0.1
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def refused(path: Path) -> tuple[str, ...]:
    with pytest.raises(EventsError) as raised:
        read_events(path)
    return raised.value.problems


def mentioning(problems: tuple[str, ...], needle: str) -> bool:
    return any(needle in problem for problem in problems)


# --- the shape: seven bands, and not eight of anything -----------------------------------


def test_seven_bands_are_accepted_in_the_real_two_row_shape(tmp_path: Path) -> None:
    """The file this module refused for a whole day. Story `#50`."""
    found = read_events(events_file(tmp_path))
    assert require_difficulty_shape(found) == BANDS
    assert len(found.labelled()) == 14, "two questions per band, each labelled once"
    assert len(found.unlabelled()) == 16, "fourteen cues and two block markers"
    assert len(found) == 30, "every row that is not a dropout annotation is read"


def test_eight_task_bands_are_refused_loudly(tmp_path: Path) -> None:
    """Criterion `CA-4`. The dataset is called 8-level and the project specification repeats it;
    both are wrong, and a reader that accepts eight silently reports an eight-class result."""
    path = events_file(tmp_path, bands=(*BANDS, "band-8"))
    found = read_events(path)
    problems = difficulty_problems(found)
    assert mentioning(tuple(problems), "8 task band(s)")
    assert mentioning(tuple(problems), "7 were declared")
    with pytest.raises(EventsError, match="8 task band"):
        require_difficulty_shape(found)


def test_the_declared_source_travels_with_the_complaint(tmp_path: Path) -> None:
    """A mismatch that does not say who declared the seven cannot be adjudicated by a reader."""
    found = read_events(events_file(tmp_path, bands=BANDS[:6]))
    (problem,) = difficulty_problems(found)
    assert "Bioengineering" in problem
    assert "the eighth is the baseline window, not a band" in problem


def test_six_bands_are_refused(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path, bands=BANDS[:6]))
    assert mentioning(tuple(difficulty_problems(found)), "6 task band(s)")


def test_a_baseline_among_the_values_is_refused_as_an_unknown_shape(tmp_path: Path) -> None:
    """The inverse of the test this replaces. Criterion `CA-4` as amended 2026-12-11.

    Until story `#50` this module **required** `baseline` among the values and refused all 18
    participants for its absence. `Q-011` established that the baseline is a window; a release
    carrying it as a value is a shape no reader here has seen, so it is refused rather than guessed.
    """
    found = read_events(events_file(tmp_path, baseline_value=True))
    problems = difficulty_problems(found)
    assert mentioning(tuple(problems), "'baseline' is a value of difficulty_range")
    assert mentioning(tuple(problems), "Q-011")
    assert mentioning(tuple(problems), "60 s from 'started_tutorial_artihmetic'")
    with pytest.raises(EventsError, match="shape no reader here has seen"):
        require_difficulty_shape(found)


def test_a_dataset_with_no_difficulty_column_is_reported_not_guessed(tmp_path: Path) -> None:
    path = events_file(
        tmp_path,
        header="onset\tduration\ttrial_type\n",
        body="0.0\t6.0\ttask\n",
    )
    (problem,) = difficulty_problems(read_events(path))
    assert "no 'difficulty_range' column" in problem


def test_a_table_where_nothing_is_labelled_is_refused(tmp_path: Path) -> None:
    path = events_file(
        tmp_path,
        header="onset\tduration\ttrial_type\tdifficulty_range\n",
        body="0.0\t0.0\tstarted_arithmetic\tn/a\n6.0\t0.0\tband_1\tn/a\n",
    )
    (problem,) = difficulty_problems(read_events(path))
    assert "no row carries a difficulty_range" in problem
    assert "every one is n/a" in problem


# --- the unlabelled rows are accounted for, not tolerated ---------------------------------


def test_an_unlabelled_row_that_is_neither_a_cue_nor_a_marker_is_named(tmp_path: Path) -> None:
    """The check that replaces "an absent difficulty is not a band".

    Being unlabelled is the structure in `DS-003`. Being unlabelled **and unexplained** is how a
    reader would quietly accept a file it does not understand, which is exactly what happened for a
    day.
    """
    path = events_file(tmp_path)
    extra = path.read_text(encoding="utf-8")
    extra += f"9999.0\t0.0\tsomething_else\tn/a\tn/a\t{TASK_STREAM}\n"
    path.write_text(extra, encoding="utf-8")
    (problem,) = difficulty_problems(read_events(path))
    assert "1 row(s) carry no difficulty_range" in problem
    assert "'something_else' x1" in problem
    assert "Q-009" in problem


def test_the_complaint_shows_how_a_cue_is_spelled(tmp_path: Path) -> None:
    """A message naming the rule costs nothing and saves the next reader the derivation."""
    path = events_file(tmp_path)
    extra = path.read_text(encoding="utf-8")
    extra += f"9999.0\t0.0\tband_1_wrong\tn/a\tn/a\t{TASK_STREAM}\n"
    path.write_text(extra, encoding="utf-8")
    (problem,) = difficulty_problems(read_events(path))
    assert "'band-1' would be 'band_1'" in problem


def test_a_cue_spelling_is_derived_from_the_band_and_not_matched_by_a_pattern() -> None:
    """Story `#50`. The conversion package wrote `0.6-1.5` as `0_6_1_5`; deriving the spelling
    rather than guessing a pattern means a release that spells cues differently is refused."""
    assert cue_form("0.6-1.5") == "0_6_1_5"
    assert cue_form("6.0-6.9") == "6_0_6_9"
    assert cue_form("band-1") == "band_1"


def test_a_cue_of_a_band_that_is_not_in_the_file_is_not_accounted_for(tmp_path: Path) -> None:
    """The cues expected are the cues of the bands **this file** carries, not of any band."""
    path = events_file(tmp_path, bands=BANDS[:7])
    extra = path.read_text(encoding="utf-8")
    extra += f"9999.0\t0.0\tband_9\tn/a\tn/a\t{TASK_STREAM}\n"
    path.write_text(extra, encoding="utf-8")
    assert mentioning(tuple(difficulty_problems(read_events(path))), "'band_9' x1")


def test_the_four_block_markers_are_accounted_for(tmp_path: Path) -> None:
    path = events_file(tmp_path, markers=False)
    extra = path.read_text(encoding="utf-8")
    for name in sorted(DS003_DIFFICULTY.block_markers):
        extra += f"9000.0\t0.0\t{name}\tn/a\tn/a\t{TASK_STREAM}\n"
    path.write_text(extra, encoding="utf-8")
    assert difficulty_problems(read_events(path)) == []


def test_the_declared_shape_is_a_parameter_and_not_a_constant(tmp_path: Path) -> None:
    """Another dataset declares another shape. The seven is `DS-003`'s, not the module's."""
    found = read_events(events_file(tmp_path, bands=("a", "b", "c")))
    shape = DifficultyShape(field="difficulty_range", task_bands=3, source="this test")
    assert require_difficulty_shape(found, shape) == ("a", "b", "c")
    assert difficulty_problems(found, DS003_DIFFICULTY) != []


# --- the baseline is a window, derived from its marker: criterion CA-9 --------------------


def test_the_baseline_window_comes_from_the_marker(tmp_path: Path) -> None:
    """Criterion `CA-9`."""
    found = read_events(events_file(tmp_path))
    window = baseline_window(found)
    assert isinstance(window, BaselineWindow)
    assert window.start_s == 0.0
    assert window.end_s == BASELINE_SECONDS
    assert window.duration_s == 60.0
    assert window.marker == BASELINE_MARKER


def test_the_window_does_not_stretch_to_the_first_trial(tmp_path: Path) -> None:
    """Criterion `CA-9`, and the whole reason it exists.

    The first cue lands **66 s** after the marker, because the first question spends 6 s on screen
    before it. A window stretched to the first trial is wrong by exactly those six seconds in every
    one of the 18 participants, and nothing about it looks wrong.
    """
    found = read_events(events_file(tmp_path))
    cues = {cue_form(band) for band in BANDS}
    first_cue = min(row.onset_s for row in found.unlabelled() if row.fields["trial_type"] in cues)
    assert first_cue == FIRST_CUE_S, "the fixture reproduces the 60 + 6 arithmetic"
    window = baseline_window(found)
    assert window.end_s == 60.0
    assert window.end_s != first_cue
    assert window.duration_s == 60.0, "not 66, which is what reaching for the trial would give"


def test_the_window_says_where_its_sixty_seconds_came_from(tmp_path: Path) -> None:
    """A duration with no provenance is a constant somebody will later tune."""
    window = baseline_window(read_events(events_file(tmp_path)))
    assert "singleShot(60000, DoRoutine)" in window.source
    assert "mainExperiment.py" in window.source
    assert "Q-011" in window.source


def test_a_recording_with_no_baseline_marker_is_refused(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path, markers=False))
    with pytest.raises(EventsError, match="has no baseline window"):
        baseline_window(found)


def test_a_duplicated_baseline_marker_is_refused_rather_than_chosen(tmp_path: Path) -> None:
    """`DS-003` is known to carry duplicate block markers: `sub-006` and `sub-008` each have a
    second `started_arithmetic`. Taking either one of two would move the whole window."""
    found = read_events(events_file(tmp_path, baseline_markers=2))
    with pytest.raises(EventsError, match="Refusing rather than choosing one"):
        baseline_window(found)


def test_a_table_with_no_trial_type_cannot_have_a_baseline_window(tmp_path: Path) -> None:
    path = events_file(
        tmp_path,
        header="onset\tduration\tdifficulty_range\n",
        body="0.0\t6.0\tband-1\n",
    )
    with pytest.raises(EventsError, match="cannot be found"):
        baseline_window(read_events(path))


def test_the_marker_keeps_the_dataset_typo() -> None:
    """*artihmetic*. Correcting it here would make the reader look for a row that does not exist."""
    assert BASELINE_MARKER == "started_tutorial_artihmetic"
    assert BASELINE_MARKER in DS003_DIFFICULTY.block_markers


# --- Q-010's footing is countable ---------------------------------------------------------


def test_the_tutorial_and_experiment_counts_are_reported(tmp_path: Path) -> None:
    """`Q-010` chose 70 as the primary footing and 63 reported beside it. Neither number means
    anything unless it can be counted."""
    found = read_events(events_file(tmp_path, per_band=10, tutorial_per_band=1))
    counts = block_counts(found)
    assert counts == {"labelled": 70, "tutorial": 7, "main": 63}


def test_the_counts_are_refused_when_the_tutorial_column_is_absent(tmp_path: Path) -> None:
    path = events_file(
        tmp_path,
        header="onset\tduration\ttrial_type\tdifficulty_range\n",
        body="0.0\t6.0\tband-1\tband-1\n",
    )
    with pytest.raises(EventsError, match="Q-010's footing cannot be reported"):
        block_counts(read_events(path))


# --- the label travels with its type, or it does not travel ------------------------------


def test_a_label_cannot_be_obtained_without_naming_its_kind() -> None:
    """Requirement `RF-9`, asserted on the signature and not only in prose.

    `kind` is keyword-only and has no default, so no caller gets a label by accident and no
    caller gets one whose type was inferred from a column name.
    """
    kind = inspect.signature(Events.labels).parameters["kind"]
    assert kind.kind is inspect.Parameter.KEYWORD_ONLY
    assert kind.default is inspect.Parameter.empty


def test_labels_stay_strict_and_the_caller_narrows_the_table(tmp_path: Path) -> None:
    """Story `#50`. Asking for the label of every row of the real table is the wrong question,
    and the answer to a wrong question must not be a relaxed check."""
    found = read_events(events_file(tmp_path))
    with pytest.raises(EventsError, match="An absent label is not a class"):
        found.labels("difficulty_range", kind=LabelKind.NOMINAL_ITEM_DIFFICULTY)
    narrowed = found.only_labelled()
    assert len(narrowed.labels("difficulty_range", kind=LabelKind.NOMINAL_ITEM_DIFFICULTY)) == 14
    assert "rows carrying difficulty_range" in narrowed.source


def test_a_difficulty_label_says_it_is_not_a_measurement(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path)).only_labelled()
    labels = found.labels("difficulty_range", kind=LabelKind.NOMINAL_ITEM_DIFFICULTY)
    assert len(labels) == 14
    first = labels[0]
    assert first.field == "difficulty_range"
    assert "before any participant saw it" in first.may_not_claim
    assert "Never a measurement of experienced cognitive load" in first.may_not_claim


def test_the_difficulty_label_disclaims_the_construct_q_002_names(tmp_path: Path) -> None:
    """The two-level answer `Q-002` gave: the construct is one thing, this label is another."""
    found = read_events(events_file(tmp_path)).only_labelled()
    claim = found.labels("difficulty_range", kind=LabelKind.NOMINAL_ITEM_DIFFICULTY)[0]
    assert "Q-002" in claim.may_not_claim
    assert "relative to the individual's own capacity" in claim.may_not_claim
    assert "no datasheet in this repository documents a label" in claim.may_not_claim


def test_a_condition_label_disclaims_something_different(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path))
    condition = found.labels("trial_type", kind=LabelKind.CONDITION)[0]
    assert "not what they experienced" in condition.may_not_claim
    assert "experienced cognitive load" not in condition.may_not_claim


def test_a_label_prints_with_its_field_and_its_kind(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path)).only_labelled()
    label = found.labels("difficulty_range", kind=LabelKind.NOMINAL_ITEM_DIFFICULTY)[-1]
    assert str(label) == "difficulty_range=band-7 (nominal item difficulty)"


def test_an_absent_label_is_not_a_class(tmp_path: Path) -> None:
    path = events_file(
        tmp_path,
        header="onset\tduration\tdifficulty_range\n",
        body="0.0\t6.0\tband-1\n6.0\t6.0\tn/a\n",
    )
    found = read_events(path)
    with pytest.raises(EventsError, match="An absent label is not a class"):
        found.labels("difficulty_range", kind=LabelKind.NOMINAL_ITEM_DIFFICULTY)


def test_raw_values_are_available_without_a_kind(tmp_path: Path) -> None:
    """Requirement `RF-8`: the fields are exposed as the dataset gives them. No type attached,
    and no claim attached either - which is why this is not the way to get a label."""
    found = read_events(events_file(tmp_path, per_band=1)).only_labelled()
    assert found.values_of("difficulty_range") == BANDS
    assert found.values_of("trial_type") == BANDS


def test_the_unlabelled_rows_keep_every_field_they_had(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path, per_band=1))
    cue = next(row for row in found.unlabelled() if row.fields["trial_type"] == cue_form(BANDS[0]))
    assert cue.value_of("difficulty_range") is None
    assert cue.value_of(STREAM_COLUMN) == TASK_STREAM
    assert cue.onset_s == FIRST_CUE_S


def test_asking_for_a_column_that_is_not_there_raises(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path))
    with pytest.raises(KeyError, match="rsme"):
        found.values_of("rsme")
    with pytest.raises(KeyError, match="rsme"):
        found.labelled("rsme")
    with pytest.raises(KeyError, match="rsme"):
        found.unlabelled("rsme")


# --- the dropouts are exposed, not dropped ------------------------------------------------


def test_dropout_annotations_are_kept_beside_the_trials(tmp_path: Path) -> None:
    """Requirement `RF-10`. Annotated is better than silent only if somebody can read it."""
    found = read_events(events_file(tmp_path, per_band=1, dropouts=3))
    assert len(found.annotations) == 3
    assert len(found.labelled()) == 7, "a dropout annotation is not a trial"
    assert require_difficulty_shape(found) == BANDS


def test_a_dropout_annotation_keeps_every_field_it_had(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path, per_band=1, dropouts=1))
    annotation = found.annotations[0]
    assert annotation.fields[STREAM_COLUMN] == DROPOUT_STREAM
    assert annotation.value_of("difficulty_range") is None
    assert annotation.onset_s > 0


def test_a_file_that_is_all_dropouts_is_refused(tmp_path: Path) -> None:
    path = events_file(
        tmp_path,
        header=f"onset\tduration\t{STREAM_COLUMN}\n",
        body=f"0.0\t0.0\t{DROPOUT_STREAM}\n",
    )
    assert mentioning(refused(path), "there was nothing to drop")


def test_if_the_dropout_hypothesis_is_wrong_the_shape_check_fails_loudly(
    tmp_path: Path,
) -> None:
    """The chosen direction of the error.

    `DROPOUT_STREAM` was not read from the real file when this module was written. If dropouts are
    not marked the way it guesses, they stay trials - and then they are unlabelled rows that are
    neither a cue nor a block marker, so the check names them instead of counting a gap as a trial.

    *Updated 2026-12-13 by story `#62`*: the fixture now writes `trial_type = dropped_samples`, as
    `DS-003` really does, so the value the check names is that one rather than `n/a`. The hypothesis
    still fails loudly, which is the whole point of the test.
    """
    path = events_file(tmp_path, per_band=1, dropouts=2, stream_column="annotation_source")
    found = read_events(path)
    assert found.annotations == (), "the hypothesis did not match, as this fixture intends"
    problems = difficulty_problems(found)
    assert mentioning(tuple(problems), "2 row(s) carry no difficulty_range")
    assert mentioning(tuple(problems), "'dropped_samples' x2")


# --- what it refuses ----------------------------------------------------------------------


def test_an_events_table_without_onset_or_duration_is_refused(tmp_path: Path) -> None:
    path = events_file(tmp_path, header="onset\tdifficulty_range\n", body="0.0\tband-1\n")
    assert mentioning(refused(path), "BIDS requires the column(s) ['duration']")


def test_an_onset_that_is_not_a_number_is_refused(tmp_path: Path) -> None:
    path = events_file(tmp_path, header="onset\tduration\n", body="start\t6.0\n")
    assert mentioning(refused(path), "not a number of seconds")


def test_a_negative_onset_is_refused(tmp_path: Path) -> None:
    path = events_file(tmp_path, header="onset\tduration\n", body="-1.0\t6.0\n")
    assert mentioning(refused(path), "before the recording began")


def test_a_negative_duration_is_refused(tmp_path: Path) -> None:
    path = events_file(tmp_path, header="onset\tduration\n", body="0.0\t-6.0\n")
    assert mentioning(refused(path), "cannot last less than 0")


def test_an_n_a_onset_is_refused(tmp_path: Path) -> None:
    path = events_file(tmp_path, header="onset\tduration\n", body="n/a\t6.0\n")
    assert mentioning(refused(path), "has no place")


def test_every_bad_row_is_reported_and_not_only_the_first(tmp_path: Path) -> None:
    path = events_file(tmp_path, header="onset\tduration\n", body="x\t6.0\n0.0\ty\n-1.0\t6.0\n")
    assert len(refused(path)) == 3


def test_a_ragged_events_table_is_refused_through_the_shared_reader(tmp_path: Path) -> None:
    path = events_file(tmp_path, header="onset\tduration\ttrial_type\n", body="0.0\t6.0\n")
    assert mentioning(refused(path), "field(s) against")


def test_a_zero_duration_event_is_read(tmp_path: Path) -> None:
    """A marker has no duration, and BIDS spells that 0. It is not an error."""
    path = events_file(tmp_path, header="onset\tduration\n", body="0.0\t0\n")
    assert read_events(path).trials[0].duration_s == 0.0


# --- counted for a human, not asserted ----------------------------------------------------


def test_the_trial_counts_are_reported_without_a_verdict(tmp_path: Path) -> None:
    """`DS-003` says ten questions per band. A count below ten can be a truncated file **or** a
    legitimate consequence of the dropouts `RF-10` exposes, and only a human can tell which."""
    path = events_file(tmp_path, bands=BANDS, per_band=1)
    extra = path.read_text(encoding="utf-8")
    extra += f"999.0\t0.0\t{cue_form('band-1')}\tn/a\tn/a\t{TASK_STREAM}\n"
    extra += f"1001.0\t6.0\tband-1\tband-1\tfalse\t{TASK_STREAM}\n"
    path.write_text(extra, encoding="utf-8")
    found = read_events(path)
    counts = trial_counts(found.only_labelled())
    assert counts["band-1"] == 2
    assert counts["band-7"] == 1
    assert require_difficulty_shape(found) == BANDS, "an uneven count is not a shape problem"


# --- the dropout annotations, read as counts rather than as rows ---------------------------


def test_the_annotations_are_read_as_counts_and_not_as_rows(tmp_path: Path) -> None:
    """Story `#62`'s first finding: **rows are not samples**. `DS-003` carries 9,032 annotation
    rows covering 18,543 samples, and earlier counts in this repository reported the first number
    as if it were the second."""
    path = events_file(tmp_path, per_band=1, dropped_samples=("1", "3", "12"))
    found = read_dropouts(read_events(path))
    assert len(found) == 3
    assert found.samples == 16
    assert [dropout.samples for dropout in found.items] == [1, 3, 12]
    assert found.source.endswith(path.name)
    assert "3 annotations covering 16 samples" in str(found)


def test_an_annotation_declares_its_own_duration_twice_and_they_agree(tmp_path: Path) -> None:
    """`duration` in seconds and `dropped_samples` as a count say the same thing at 250 Hz: one
    sample is 4 ms. Measured on all 18 participants on 2026-12-13: every row agrees with itself."""
    path = events_file(tmp_path, per_band=1, dropped_samples=("1", "3"))
    found = read_dropouts(read_events(path))
    assert [dropout.duration_s for dropout in found.items] == [0.004, 0.012]
    assert all(dropout.declares_its_own_duration(250.0) for dropout in found.items)
    assert found.disagreeing(250.0) == ()
    assert found.disagreeing(500.0) == found.items, "at another rate the two no longer agree"


def test_an_annotation_whose_size_cannot_be_read_is_not_counted_as_zero(tmp_path: Path) -> None:
    path = events_file(tmp_path, per_band=1, dropped_samples=("1", "n/a"))
    with pytest.raises(EventsError, match="is not a count of samples") as raised:
        read_dropouts(read_events(path))
    assert mentioning(raised.value.problems, "is not counted as zero")


def test_a_table_with_no_count_column_is_refused_rather_than_assumed(tmp_path: Path) -> None:
    """The fixture's default header has no `dropped_samples` column, as an older table might not."""
    path = events_file(tmp_path, per_band=1, dropouts=2)
    with pytest.raises(EventsError, match="how much was lost is not recorded"):
        read_dropouts(read_events(path))


def test_a_table_with_no_dropouts_at_all_counts_zero(tmp_path: Path) -> None:
    """Zero annotations is a true answer; it is *no* annotations that is not allowed to pass."""
    found = read_dropouts(read_events(events_file(tmp_path, per_band=1)))
    assert len(found) == 0
    assert found.samples == 0


def test_an_annotation_names_the_line_it_came_from(tmp_path: Path) -> None:
    path = events_file(tmp_path, per_band=1, dropped_samples=("5",))
    found = read_dropouts(read_events(path))
    assert found.items[0].line > 1, "line 1 is the header"
    assert str(found.items[0]).endswith(f"(line {found.items[0].line})")
