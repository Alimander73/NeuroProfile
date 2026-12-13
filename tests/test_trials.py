"""Where one trial is, and the row it is not anchored to.

Story #59 of PRD-002: requirements `RF-2`, `RF-3`, `RF-4` and the table part of `RF-8`; criteria
`CA-1`, `CA-2` and `CA-3`.

The fixture is the one `tests/test_events.py` built for the real table in story #50, with the block
structure `DS-003` actually has written around it: the baseline marker, then the tutorial block,
then `started_arithmetic`, the experiment block and `finished_arithmetic`. `FIRST_CUE_S` is **66.0**
so that the 60 + 6 arithmetic is reproduced here too, and the bands are called `band-N` for the same
reason as there - `DS-003`'s datasheet publishes Q1 and Q7 and not the five between them, so a
fixture naming all seven would be five invented numbers dressed as the dataset.

Every band here is spelled both ways, as the dataset spells it: `band-1` on the outcome row and
`band_1` on the cue row.
"""

from __future__ import annotations

import ast
import inspect
from pathlib import Path

import pytest

from neuroprofile.data.events import (
    BLOCK_MARKERS,
    DROPOUT_STREAM,
    STREAM_COLUMN,
    DifficultyShape,
    EventsError,
    LabelKind,
    cue_form,
    read_events,
)
from neuroprofile.data.trials import (
    CALC_SECONDS,
    CLOSES_BLOCK,
    FINISHED_MAIN,
    FINISHED_TUTORIAL,
    OPENS_BLOCK,
    STARTED_MAIN,
    Block,
    Trial,
    TrialTable,
    TutorialItems,
    trial_problems,
    trial_table,
)

BANDS = tuple(f"band-{n}" for n in range(1, 8))
HEADER = f"onset\tduration\ttrial_type\tdifficulty_range\tistutorial\t{STREAM_COLUMN}"
TASK_STREAM = "arithmetic-Markers"
BASELINE_AT_S = 0.0
FIRST_CUE_S = 66.0
"""Where the first cue lands: 60 s of fixation plus the 6 s the first question is on screen."""
STEP_S = 8.5
"""Cue to next cue. Longer than the 6.0 s window, so no two calc windows overlap in the fixture."""
ANSWER_S = 2.0
"""Cue to outcome: the answer window, which in `DS-003` is the cue row's `response_time`."""

ONE_BAND = DifficultyShape(field="difficulty_range", task_bands=1, source="this test")
TWO_BANDS = DifficultyShape(field="difficulty_range", task_bands=2, source="this test")
"""Declared shapes for the hand-written bodies below.

`DS003_DIFFICULTY` requires seven bands and the file has the last word, so a two-band fixture is
refused by `difficulty_problems` before any pairing happens - which is story #50 working, not a
defect. The shape is a parameter, so a fixture that needs another one declares it.
"""


OPENS_TUTORIAL = next(name for name, block in OPENS_BLOCK.items() if block is Block.TUTORIAL)
"""The tutorial block's opener, taken from the module rather than spelled again here.

It carries the dataset's own typo - `started_tutorial_artihmetic` - and a fixture that re-spelled it
would be testing a file `DS-003` does not contain.
"""


def events_file(
    tmp_path: Path,
    *,
    bands: tuple[str, ...] = BANDS,
    per_band: int = 1,
    tutorial_per_band: int = 1,
    first_cue_s: float = FIRST_CUE_S,
    open_tutorial: bool = True,
    close_tutorial: bool = True,
    open_main: bool = True,
    close_main: bool = True,
    trailing_main: bool = False,
    second_main_block: int = 0,
    tutorial_flag: str | None = None,
    drop_outcome: int | None = None,
    drop_cue: int | None = None,
    dropouts: int = 0,
    header: str | None = None,
    body: str | None = None,
) -> Path:
    """Write one synthetic `*_events.tsv` in `DS-003`'s block structure and return it."""
    path = tmp_path / "sub-001_task-arithmetic_events.tsv"
    if body is not None:
        path.write_text((header or HEADER + "\n") + body, encoding="utf-8")
        return path

    lines = [header or HEADER]
    clock = [first_cue_s]
    written = [0]

    def marker(name: str, onset: float) -> None:
        lines.append(f"{onset}\t0.0\t{name}\tn/a\tn/a\t{TASK_STREAM}")

    def question(band: str, is_tutorial: bool) -> None:
        onset = clock[0]
        written[0] += 1
        flag = tutorial_flag if tutorial_flag is not None else str(is_tutorial).lower()
        if written[0] != drop_cue:
            lines.append(f"{onset}\t0.0\t{cue_form(band)}\tn/a\tn/a\t{TASK_STREAM}")
        if written[0] != drop_outcome:
            lines.append(f"{onset + ANSWER_S}\t6.0\t{band}\t{band}\t{flag}\t{TASK_STREAM}")
        clock[0] = onset + STEP_S

    if open_tutorial:
        marker(OPENS_TUTORIAL, BASELINE_AT_S)
    for band in bands:
        for _ in range(tutorial_per_band):
            question(band, is_tutorial=True)
    if close_tutorial:
        marker(FINISHED_TUTORIAL, clock[0] - STEP_S + ANSWER_S + 1.0)
    if open_main:
        marker(STARTED_MAIN, clock[0])
        clock[0] += 1.0
    for band in bands:
        for _ in range(per_band):
            question(band, is_tutorial=False)
    if close_main:
        marker(FINISHED_MAIN, clock[0])
        clock[0] += 1.0
    if second_main_block:
        marker(STARTED_MAIN, clock[0])
        clock[0] += 1.0
        for band in bands[:second_main_block]:
            question(band, is_tutorial=False)
        marker(FINISHED_MAIN, clock[0])
        clock[0] += 1.0
    if trailing_main:
        marker(STARTED_MAIN, clock[0])
        clock[0] += 1.0
    for _ in range(dropouts):
        lines.append(f"{clock[0]}\t0.0\tn/a\tn/a\tn/a\t{DROPOUT_STREAM}")
        clock[0] += 0.1
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def table(tmp_path: Path, **written: object) -> TrialTable:
    path = events_file(tmp_path, **written)  # type: ignore[arg-type]
    return trial_table(read_events(path), tutorial=TutorialItems.INCLUDED)


def problems(tmp_path: Path, **written: object) -> tuple[str, ...]:
    path = events_file(tmp_path, **written)  # type: ignore[arg-type]
    return tuple(trial_problems(read_events(path)))


def mentioning(found: tuple[str, ...], needle: str) -> bool:
    return any(needle in problem for problem in found)


# --- CA-1: the window is before the cue, and never on the row that carries the label -------


def test_the_calc_window_is_the_six_seconds_before_the_cue(tmp_path: Path) -> None:
    """Requirement `RF-3`, and the rule `Q-009` closed on."""
    found = table(tmp_path)
    first = found.trials[0]
    assert first.cue_onset_s == FIRST_CUE_S
    assert first.calc_start_s == FIRST_CUE_S - 6.0
    assert first.calc_end_s == FIRST_CUE_S
    assert first.calc_duration_s == 6.0
    assert all(trial.calc_duration_s == CALC_SECONDS for trial in found.trials)


def test_no_window_is_anchored_on_the_row_that_carries_the_label(tmp_path: Path) -> None:
    """Criterion `CA-1`. The obligation `Q-009` created on 2026-12-10, in code at last.

    The labelled row is the **answer**, `response_time` after the cue. A six-second window from it
    begins at the moment the answer was given and covers the period *after* the arithmetic - and
    nothing about it looks wrong, which is what makes it the expensive mistake this dataset offers.
    """
    path = events_file(tmp_path)
    events = read_events(path)
    found = trial_table(events, tutorial=TutorialItems.INCLUDED)
    labelled = [row.onset_s for row in events.labelled()]
    assert len(labelled) == len(found.trials)
    for trial, answer_onset in zip(found.trials, labelled, strict=True):
        assert trial.calc_start_s != answer_onset, "a window anchored on the labelled row"
        assert trial.calc_start_s != answer_onset - CALC_SECONDS
        assert trial.calc_end_s <= answer_onset - ANSWER_S
        assert trial.calc_end_s < trial.answer_end_s


def test_the_answer_window_runs_from_the_cue_to_the_confirmed_answer(tmp_path: Path) -> None:
    """`[cue.onset, outcome.onset)`, which equals the cue row's `response_time`."""
    trial = table(tmp_path).trials[0]
    assert trial.answer_start_s == trial.cue_onset_s
    assert trial.answer_end_s == trial.cue_onset_s + ANSWER_S
    assert trial.answer_duration_s == ANSWER_S


def test_the_two_windows_never_overlap(tmp_path: Path) -> None:
    """Half-open, `[start, end)`: the calc window ends exactly where the answer window begins."""
    for trial in table(tmp_path, per_band=3).trials:
        assert trial.calc_end_s == trial.answer_start_s
        assert trial.calc_start_s < trial.calc_end_s <= trial.answer_end_s


def test_a_window_that_would_begin_before_the_recording_is_refused(tmp_path: Path) -> None:
    """Part of `RF-8`, decidable from the table alone because BIDS measures onset from zero.

    Story #60 still has to check a window against the samples that exist; this is the part that
    needs no sample. Measured on the real copy, the earliest cue of all 18 participants is at
    78.296655 s, so no `DS-003` trial comes near it.
    """
    found = problems(tmp_path, first_cue_s=3.0)
    assert mentioning(found, "before the recording starts")
    assert mentioning(found, "The window is not shortened and the trial is not dropped")


# --- CA-2: an unpaired row is named, never dropped ----------------------------------------


def test_a_cue_with_no_paired_outcome_is_refused_and_named(tmp_path: Path) -> None:
    """Criterion `CA-2`. A silently dropped trial changes the denominator of every later number."""
    found = problems(tmp_path, per_band=2, drop_outcome=9)
    assert mentioning(found, "has no paired outcome")
    assert mentioning(found, "changes the denominator")
    with pytest.raises(EventsError, match="has no paired outcome"):
        table(tmp_path, per_band=2, drop_outcome=9)


def test_an_unpaired_cue_is_not_quietly_left_out_of_the_table(tmp_path: Path) -> None:
    """The failure this story was made to refuse: 69 trials reported as if nothing happened."""
    assert len(table(tmp_path, per_band=9).trials) == 70
    with pytest.raises(EventsError):
        table(tmp_path, per_band=9, drop_outcome=70)


def test_an_outcome_with_no_cue_is_refused(tmp_path: Path) -> None:
    """The other half of the pairing, and the worse half: the label would be attributed to a
    window that is not in this table at all."""
    found = problems(tmp_path, per_band=2, drop_cue=4)
    assert mentioning(found, "has no cue waiting for it")
    assert mentioning(found, "the label belongs to a window that is not in this table")


def test_the_pairing_is_first_in_first_out_per_band_and_not_by_adjacency(tmp_path: Path) -> None:
    """Requirement `RF-2`, as `Q-009` recorded it and as the authors' `build_trial_table.py` does.

    Measured on all 18 participants of `DS-003`, FIFO-per-band and adjacency agree exactly - the
    rows strictly alternate, 1,260 pairs, zero band mismatches. This fixture interleaves two bands
    so that they disagree: an implementation pairing each cue with the next labelled row would give
    `band-1`'s cue the label of `band-2`.
    """
    path = events_file(
        tmp_path,
        body=(
            f"0.0\t0.0\t{OPENS_TUTORIAL}\tn/a\tn/a\t{TASK_STREAM}\n"
            f"10.0\t0.0\tband_1\tn/a\tn/a\t{TASK_STREAM}\n"
            f"11.0\t0.0\tband_2\tn/a\tn/a\t{TASK_STREAM}\n"
            f"12.0\t6.0\tband-2\tband-2\ttrue\t{TASK_STREAM}\n"
            f"13.0\t6.0\tband-1\tband-1\ttrue\t{TASK_STREAM}\n"
            f"14.0\t0.0\t{FINISHED_TUTORIAL}\tn/a\tn/a\t{TASK_STREAM}\n"
        ),
    )
    found = trial_table(read_events(path), tutorial=TutorialItems.INCLUDED, shape=TWO_BANDS)
    by_cue = {trial.cue_onset_s: trial.band for trial in found.trials}
    assert by_cue == {10.0: "band-1", 11.0: "band-2"}
    assert [trial.answer_end_s for trial in found.trials] == [13.0, 12.0]


# --- CA-3: 70 and 63 are both reachable, and neither is silent -----------------------------


def test_both_footings_are_reachable_and_neither_is_the_default(tmp_path: Path) -> None:
    """Criterion `CA-3` and requirement `RF-4`. `Q-010`'s three numbers on a fixture."""
    events = read_events(events_file(tmp_path, per_band=9, tutorial_per_band=1))
    included = trial_table(events, tutorial=TutorialItems.INCLUDED)
    excluded = trial_table(events, tutorial=TutorialItems.EXCLUDED)
    assert included.counts() == {"trials": 70, "tutorial": 7, "main": 63}
    assert excluded.counts() == {"trials": 63, "tutorial": 0, "main": 63}
    assert len(included) == 70
    assert len(excluded) == 63


def test_the_footing_has_no_default_and_cannot_be_passed_by_position(tmp_path: Path) -> None:
    """Requirement `RF-4`, asserted on the signature rather than only in prose.

    The same shape as `Events.labels`'s `kind`: keyword-only, no default. A caller that wants 63
    says so at the call site, where the reader of a later number can see which footing it stands on.
    """
    parameter = inspect.signature(trial_table).parameters["tutorial"]
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
    assert parameter.default is inspect.Parameter.empty
    with pytest.raises(TypeError):
        trial_table(read_events(events_file(tmp_path)))  # type: ignore[call-arg]


def test_the_table_says_which_footing_it_was_built_on(tmp_path: Path) -> None:
    """A count that travels without its footing is a number nobody can check later."""
    events = read_events(events_file(tmp_path, per_band=9))
    assert trial_table(events, tutorial=TutorialItems.EXCLUDED).tutorial is TutorialItems.EXCLUDED
    assert trial_table(events, tutorial=TutorialItems.INCLUDED).tutorial is TutorialItems.INCLUDED


def test_excluding_the_tutorial_items_does_not_renumber_the_rest(tmp_path: Path) -> None:
    """The index is the trial's place in the recording, not its place in a filtered list.

    If it were renumbered, trial 1 of the 63-footing and trial 1 of the 70-footing would be two
    different questions carrying the same name, and a provenance field that means two things is
    worse than none (`RF-9`).
    """
    events = read_events(events_file(tmp_path, per_band=9))
    excluded = trial_table(events, tutorial=TutorialItems.EXCLUDED)
    assert excluded.trials[0].index == 8, "trials 1 to 7 are the tutorial block's"
    assert [trial.index for trial in excluded.trials] == sorted(
        trial.index for trial in excluded.trials
    )
    assert not {1, 2, 3, 4, 5, 6, 7} & {trial.index for trial in excluded.trials}


def test_the_tutorial_items_sit_in_the_tutorial_block(tmp_path: Path) -> None:
    """Measured on all 18: the seven `istutorial = true` items are all inside that block."""
    found = table(tmp_path, per_band=9)
    tutorial = [trial for trial in found.trials if trial.is_tutorial]
    assert len(tutorial) == 7
    assert {trial.block for trial in tutorial} == {Block.TUTORIAL}
    assert {trial.block for trial in found.trials if not trial.is_tutorial} == {Block.MAIN}


def test_a_tutorial_flag_that_disagrees_with_its_block_is_refused(tmp_path: Path) -> None:
    """One fact declared in two places is asserted to agree, or the index rots (`CLAUDE.md`)."""
    found = problems(tmp_path, tutorial_flag="true")
    assert mentioning(found, "sits in the main block")
    assert mentioning(found, "when one fact is declared twice the two are asserted to agree")


def test_a_tutorial_spelling_this_reader_does_not_know_is_refused(tmp_path: Path) -> None:
    found = problems(tmp_path, tutorial_flag="TRUE")
    assert mentioning(found, "istutorial is 'TRUE'")
    assert mentioning(found, "Q-010's footing is counted from this column")


# --- RF-8: the blocks, and the duplicate marker that moves one ----------------------------


def test_the_four_declared_markers_are_exactly_the_openers_and_the_closers() -> None:
    """`events.py` declares four block markers; this module says what each of them does to a
    block. A fifth marker in one list and not the other is a block nobody delimits."""
    assert set(OPENS_BLOCK) | set(CLOSES_BLOCK) == set(BLOCK_MARKERS)
    assert not set(OPENS_BLOCK) & set(CLOSES_BLOCK)


def test_the_trailing_started_arithmetic_opens_an_empty_block_and_moves_no_trial(
    tmp_path: Path,
) -> None:
    """The real shape of `sub-006` and `sub-008`, measured 2026-12-13.

    Their second `started_arithmetic` sits **after** `finished_arithmetic` with no cue following it,
    so it opens a block that contains nothing. The duplicate is reported as an empty span; it is
    not chosen between, and no trial changes block because of it.
    """
    found = table(tmp_path, per_band=9, trailing_main=True)
    assert found.counts() == {"trials": 70, "tutorial": 7, "main": 63}
    openers = [span for span in found.blocks if span.kind is Block.MAIN]
    assert [span.trials for span in openers] == [63, 0]
    (empty,) = found.empty_blocks()
    assert empty.opened_by == STARTED_MAIN
    assert empty.closed_at_s is None
    assert "0 trial(s)" in str(empty)


def test_a_block_is_not_chosen_by_position(tmp_path: Path) -> None:
    """Two experiment blocks, each bracketing its own trials.

    This is the test that fails if the implementation picks one `started_arithmetic` of several -
    the first or the last - and hangs every trial off it. The counts per span are the only place
    the difference shows.
    """
    found = table(tmp_path, per_band=1, second_main_block=3)
    spans = [span for span in found.blocks if span.kind is Block.MAIN]
    assert [span.trials for span in spans] == [7, 3]
    assert [span.trials for span in found.blocks] == [7, 7, 3]
    assert len(found) == 17


def test_a_block_that_never_closes_is_refused(tmp_path: Path) -> None:
    """A missing block marker, which is the part of `RF-8` about the table."""
    found = problems(tmp_path, close_tutorial=False)
    assert mentioning(found, "is still open")
    assert mentioning(found, "A block that never closes means a missing block marker")


def test_a_closing_marker_with_nothing_open_is_refused(tmp_path: Path) -> None:
    found = problems(tmp_path, open_main=False)
    assert mentioning(found, "closes a main block that was never opened")


def test_a_closing_marker_of_the_wrong_block_is_refused(tmp_path: Path) -> None:
    path = events_file(
        tmp_path,
        body=(
            f"0.0\t0.0\t{OPENS_TUTORIAL}\tn/a\tn/a\t{TASK_STREAM}\n"
            f"66.0\t0.0\tband_1\tn/a\tn/a\t{TASK_STREAM}\n"
            f"68.0\t6.0\tband-1\tband-1\ttrue\t{TASK_STREAM}\n"
            f"70.0\t0.0\t{FINISHED_MAIN}\tn/a\tn/a\t{TASK_STREAM}\n"
        ),
    )
    found = tuple(trial_problems(read_events(path), ONE_BAND))
    assert mentioning(found, "One of the two markers is missing")


def test_a_trial_outside_every_block_is_refused(tmp_path: Path) -> None:
    found = problems(tmp_path, open_tutorial=False)
    assert mentioning(found, "is outside every block")
    assert mentioning(found, "whether it is a tutorial item or an experiment one")


def test_a_block_span_says_when_it_opened_and_closed(tmp_path: Path) -> None:
    found = table(tmp_path, per_band=1)
    tutorial = found.blocks[0]
    assert tutorial.kind is Block.TUTORIAL
    assert tutorial.opened_at_s == BASELINE_AT_S
    assert tutorial.closed_at_s is not None
    assert tutorial.trials == 7
    assert not tutorial.is_empty
    assert "tutorial block" in str(tutorial)


# --- what the table carries, and what it refuses to claim ----------------------------------


def test_a_trial_label_cannot_be_obtained_without_naming_its_kind(tmp_path: Path) -> None:
    """The same rule as `Events.labels`: `kind` is keyword-only and has no default."""
    parameter = inspect.signature(Trial.label).parameters["kind"]
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
    assert parameter.default is inspect.Parameter.empty


def test_a_trial_label_disclaims_what_it_is_not(tmp_path: Path) -> None:
    label = table(tmp_path).trials[0].label(kind=LabelKind.NOMINAL_ITEM_DIFFICULTY)
    assert label.field == "difficulty_range"
    assert label.value == "band-1"
    assert "before any participant saw it" in label.may_not_claim
    assert "relative to the individual's own capacity" in label.may_not_claim


def test_every_trial_label_travels_with_the_table(tmp_path: Path) -> None:
    found = table(tmp_path, per_band=9)
    labels = found.labels(kind=LabelKind.NOMINAL_ITEM_DIFFICULTY)
    assert len(labels) == 70
    assert {label.value for label in labels} == set(BANDS)
    assert found.bands() == BANDS


def test_a_trial_prints_its_window_and_its_footing(tmp_path: Path) -> None:
    trial = table(tmp_path).trials[0]
    assert str(trial) == "trial 1 (band-1, tutorial, tutorial): calc [60.000000, 66.000000) s"


def test_the_trial_keeps_the_lines_it_came_from(tmp_path: Path) -> None:
    """Provenance `RF-9` completes in #60; the two line numbers are what this story can give."""
    trial = table(tmp_path).trials[0]
    assert trial.cue_line == 3
    assert trial.outcome_line == 4
    assert trial.field == "difficulty_range"


def test_dropout_annotations_are_not_trials(tmp_path: Path) -> None:
    """They are separated by `read_events` and nothing here re-reads them as rows of the table."""
    found = table(tmp_path, per_band=9, dropouts=5)
    assert found.counts() == {"trials": 70, "tutorial": 7, "main": 63}


# --- what it refuses before pairing anything ----------------------------------------------


def test_a_table_that_is_not_the_shape_it_derives_from_is_refused(tmp_path: Path) -> None:
    """Story #50's strictness is reused rather than restated: an events table that does not have
    `DS-003`'s shape cannot yield a trial table, and the reason travels."""
    found = problems(tmp_path, bands=(*BANDS, "band-8"))
    assert mentioning(found, "does not have the shape a trial table is derived from")
    assert mentioning(found, "8 task band(s)")


def test_the_missing_columns_are_named(tmp_path: Path) -> None:
    path = events_file(
        tmp_path,
        header="onset\tduration\ttrial_type\n",
        body="0.0\t0.0\tstarted_arithmetic\n",
    )
    (problem,) = trial_problems(read_events(path))
    assert "['difficulty_range', 'istutorial']" in problem
    assert "Q-009's rule is written in terms of them" in problem


def test_every_problem_is_reported_and_not_only_the_first(tmp_path: Path) -> None:
    """A refusal that names one defect per run turns one fix into five rounds."""
    found = problems(tmp_path, per_band=2, drop_outcome=3, drop_cue=11)
    assert len(found) >= 2
    assert mentioning(found, "has no paired outcome")
    assert mentioning(found, "has no cue waiting for it")


# --- the module reads nothing ---------------------------------------------------------------


def test_the_trial_table_opens_no_file() -> None:
    """It lives in `data/`, which is the layer permitted to touch disk, and it still touches none.

    The trial table is derived from an `Events` that was already read; a module that could also go
    and find one would be a second place where a path is built. Static, like
    `tests/test_layer_boundaries.py`: it reads the source and runs nothing.
    """
    source = Path(__file__).resolve().parents[1] / "src" / "neuroprofile" / "data" / "trials.py"
    tree = ast.parse(source.read_text(encoding="utf-8"))
    imported = {
        node.module.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module
    } | {
        alias.name.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    }
    assert not imported & {"pathlib", "os", "csv", "io", "shutil", "glob"}
    assert "open" not in {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
