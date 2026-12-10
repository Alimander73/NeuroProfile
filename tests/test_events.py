"""What the participant was doing, and what the label may not claim.

Story #31 of PRD-001: requirements `RF-8`, `RF-9`, `RF-10`, criterion `CA-4`.

Every band in this file is called `band-N`. The real Q-value ranges are **not** written here, and
not because they are secret: `DS-003`'s datasheet gives Q1 and Q7 and not the five between them, so
a fixture naming all seven would be five invented numbers dressed as the dataset. What these tests
assert is the **shape** - seven task bands and a baseline - which is what requirement `RF-8` asks
for and all that can be asserted without the file.
"""

from __future__ import annotations

import inspect
from pathlib import Path

import pytest

from neuroprofile.data.events import (
    DROPOUT_STREAM,
    DS003_DIFFICULTY,
    STREAM_COLUMN,
    DifficultyShape,
    Events,
    EventsError,
    LabelKind,
    difficulty_problems,
    read_events,
    require_difficulty_shape,
    trial_counts,
)

BANDS = tuple(f"band-{n}" for n in range(1, 8))


def events_file(
    tmp_path: Path,
    *,
    bands: tuple[str, ...] = BANDS,
    baseline: bool = True,
    per_band: int = 2,
    dropouts: int = 0,
    stream_column: str = STREAM_COLUMN,
    header: str | None = None,
    body: str | None = None,
) -> Path:
    """Write one synthetic `*_events.tsv` and return it."""
    path = tmp_path / "sub-001_task-arithmetic_events.tsv"
    if header is not None or body is not None:
        path.write_text((header or "") + (body or ""), encoding="utf-8")
        return path

    lines = [f"onset\tduration\ttrial_type\tdifficulty_range\t{stream_column}"]
    onset = 0.0
    if baseline:
        for _ in range(per_band):
            lines.append(f"{onset}\t60.0\tbaseline\tbaseline\tUoHTaskStream")
            onset += 60.0
    for band in bands:
        for _ in range(per_band):
            lines.append(f"{onset}\t6.0\ttask\t{band}\tUoHTaskStream")
            onset += 6.0
    for _ in range(dropouts):
        lines.append(f"{onset}\t0.0\tn/a\tn/a\t{DROPOUT_STREAM}")
        onset += 0.1
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def refused(path: Path) -> tuple[str, ...]:
    with pytest.raises(EventsError) as raised:
        read_events(path)
    return raised.value.problems


def mentioning(problems: tuple[str, ...], needle: str) -> bool:
    return any(needle in problem for problem in problems)


# --- the shape: seven bands and a baseline, not eight of anything -------------------------


def test_seven_bands_and_a_baseline_are_accepted(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path))
    assert require_difficulty_shape(found) == BANDS
    assert len(found) == 16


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
    assert "both say eight, and both are wrong" in problem


def test_six_bands_are_refused(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path, bands=BANDS[:6]))
    assert mentioning(tuple(difficulty_problems(found)), "6 task band(s)")


def test_a_missing_baseline_is_refused_and_says_why_it_matters(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path, baseline=False))
    (problem,) = difficulty_problems(found)
    assert "'baseline' is not among" in problem
    assert "eighth level of the dataset's own name is the baseline" in problem


def test_a_dataset_with_no_difficulty_column_is_reported_not_guessed(tmp_path: Path) -> None:
    path = events_file(
        tmp_path,
        header="onset\tduration\ttrial_type\n",
        body="0.0\t6.0\ttask\n",
    )
    (problem,) = difficulty_problems(read_events(path))
    assert "no 'difficulty_range' column" in problem


def test_an_n_a_difficulty_is_neither_a_band_nor_the_baseline(tmp_path: Path) -> None:
    path = events_file(
        tmp_path,
        header="onset\tduration\tdifficulty_range\n",
        body="0.0\t6.0\tband-1\n6.0\t6.0\tn/a\n",
    )
    (problem,) = difficulty_problems(read_events(path))
    assert "it is not the baseline either" in problem
    assert "n/a on 1 of 2 trial(s)" in problem, "the count is what tells a reader it is structural"
    assert "['band-1']" in problem, "and the values that are present say what shape it really has"
    assert "Q-009" in problem


def test_the_declared_shape_is_a_parameter_and_not_a_constant(tmp_path: Path) -> None:
    """Another dataset declares another shape. The seven is `DS-003`'s, not the module's."""
    found = read_events(events_file(tmp_path, bands=("a", "b", "c")))
    shape = DifficultyShape(
        field="difficulty_range", baseline="baseline", task_bands=3, source="this test"
    )
    assert require_difficulty_shape(found, shape) == ("a", "b", "c")
    assert difficulty_problems(found, DS003_DIFFICULTY) != []


# --- the label travels with its type, or it does not travel ------------------------------


def test_a_label_cannot_be_obtained_without_naming_its_kind() -> None:
    """Requirement `RF-9`, asserted on the signature and not only in prose.

    `kind` is keyword-only and has no default, so no caller gets a label by accident and no
    caller gets one whose type was inferred from a column name.
    """
    kind = inspect.signature(Events.labels).parameters["kind"]
    assert kind.kind is inspect.Parameter.KEYWORD_ONLY
    assert kind.default is inspect.Parameter.empty


def test_a_difficulty_label_says_it_is_not_a_measurement(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path))
    labels = found.labels("difficulty_range", kind=LabelKind.NOMINAL_ITEM_DIFFICULTY)
    assert len(labels) == 16
    first = labels[0]
    assert first.field == "difficulty_range"
    assert "before any participant saw it" in first.may_not_claim
    assert "Never a measurement of experienced cognitive load" in first.may_not_claim


def test_the_difficulty_label_disclaims_the_construct_q_002_names(tmp_path: Path) -> None:
    """The two-level answer `Q-002` gave: the construct is one thing, this label is another."""
    found = read_events(events_file(tmp_path))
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
    found = read_events(events_file(tmp_path))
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
    found = read_events(events_file(tmp_path, per_band=1))
    assert found.values_of("difficulty_range") == ("baseline", *BANDS)
    assert found.values_of("trial_type")[0] == "baseline"


def test_asking_for_a_column_that_is_not_there_raises(tmp_path: Path) -> None:
    found = read_events(events_file(tmp_path))
    with pytest.raises(KeyError, match="rsme"):
        found.values_of("rsme")


# --- the dropouts are exposed, not dropped ------------------------------------------------


def test_dropout_annotations_are_kept_beside_the_trials(tmp_path: Path) -> None:
    """Requirement `RF-10`. Annotated is better than silent only if somebody can read it."""
    found = read_events(events_file(tmp_path, per_band=1, dropouts=3))
    assert len(found.annotations) == 3
    assert len(found) == 8, "a dropout annotation is not a trial"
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

    `DROPOUT_STREAM` was not read from the real file. If dropouts are not marked the way this
    module guesses, they stay trials - and then their difficulty value is not one of the seven
    bands, so the check refuses the file instead of counting a gap as a trial.
    """
    path = events_file(tmp_path, per_band=1, dropouts=2, stream_column="annotation_source")
    found = read_events(path)
    assert found.annotations == (), "the hypothesis did not match, as this fixture intends"
    problems = difficulty_problems(found)
    assert mentioning(tuple(problems), "is n/a on 2 of 10 trial(s)")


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
    extra = path.read_text(encoding="utf-8") + "999.0\t6.0\ttask\tband-1\tUoHTaskStream\n"
    path.write_text(extra, encoding="utf-8")
    found = read_events(path)
    counts = trial_counts(found)
    assert counts["band-1"] == 2
    assert counts["band-7"] == 1
    assert require_difficulty_shape(found) == BANDS, "an uneven count is not a shape problem"
