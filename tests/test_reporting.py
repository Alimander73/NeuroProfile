"""What a reported row becomes on its way to a file, and what it leaves behind.

Story `#140` of `PRD-004`: the half of `RF-4` that decides what a row carries, and the owner's
decision of 2026-12-28 about the one key that carries a path from the machine that ran the command.
Story `#141`: `RF-6` and `CA-4` — what belongs to the table is written **once, beside it**, and the
rows are held to that rather than trusted with it.

The fixtures are this story's own rather than imported from `tests/test_provenance.py`: a test
module importing another does not resolve under `mypy`, and story `#139` already settled that the
right answer to that is not to make the import work.

Nothing here reads a dataset and nothing reaches the network.
"""

from __future__ import annotations

import ast
import csv
import inspect
import textwrap
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from neuroprofile.data.events import Dropouts
from neuroprofile.data.tables import Draft, beside_for, digests_for, write_both
from neuroprofile.domain.reporting import (
    BESIDE_COLUMNS,
    DATASET_SCOPE,
    EPOCH_SCOPE,
    MACHINE_PATHS,
    OF_THE_EPOCH_S_TABLE,
    SAME_ON_EVERY_ROW,
    Beside,
    Reported,
    ReportingError,
    Walk,
    caveat_keys,
    columns_for,
    reported_tables,
    rows_of,
)
from neuroprofile.signal.features import FeatureError, footing_powers_of
from neuroprofile.signal.filters import DS003_FILTER
from neuroprofile.signal.normalisation import ADMISSIBLE_MARKER, Footing, footing_of
from neuroprofile.signal.provenance import (
    ONLY_WITH_A_FOOTING,
    REQUIRED_OF_EVERY_ROW,
    RF_11_FIELDS,
    RF_13_SUBJECTS,
    FeatureTable,
    ProvenanceError,
    feature_table_of,
    floor_table_of,
)
from neuroprofile.signal.rejection import (
    FootingVerdict,
    RejectionReport,
    Survivor,
    judge_epoch,
    judge_reference,
    screen,
)
from neuroprofile.signal.windows import (
    DroppedSamples,
    Epoch,
    Epochs,
    Provenance,
    Reference,
    SampleSpan,
)

RATE_HZ = 250.0
EPOCH_SAMPLES = 1_500
FOOTING_SAMPLES = 15_000
REST_V = 1.0e-5
TONE_HZ = 10.0
EVENTS = "sub-001_task-arithmetic_events.tsv"
RECORDING = "sub-001_task-arithmetic_eeg.vhdr"
TOOL = "neuroprofile features"
DS003_CHANNELS = (
    "Pz", "Fz", "Cz", "T6", "T5", "T4", "T3", "F8", "F7", "O2",
    "O1", "P4", "P3", "C4", "C3", "F4", "F3", "FP2", "FP1",
)  # fmt: skip


def tone(amplitude_v: float, n_samples: int) -> NDArray[np.float64]:
    t = np.arange(n_samples, dtype=np.float64) / RATE_HZ
    row = amplitude_v * np.sin(2.0 * np.pi * TONE_HZ * t)
    return np.asarray(np.vstack([row for _ in DS003_CHANNELS]), dtype=np.float64)


def provenance(trials_source: str = EVENTS, participant: str = "sub-001") -> Provenance:
    return Provenance(
        participant=participant,
        recording=RECORDING,
        dataset="DS-003",
        dataset_version="v1.1.0",
        trials_source=trials_source,
        sampling_frequency_hz=RATE_HZ,
        channel_names=DS003_CHANNELS,
        channel_units=tuple("V" for _ in DS003_CHANNELS),
        filter_parameters=DS003_FILTER,
    )


def span_of(n_samples: int, start: int = 0) -> SampleSpan:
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


def table_of(trials_source: str = EVENTS) -> FeatureTable:
    """One surviving epoch's 120 reported features, through the named path and nothing else."""
    epoch = Epoch(
        trial=7,
        band="3.3-4.2",
        is_tutorial=False,
        block="main",
        span=span_of(EPOCH_SAMPLES, 30_000),
        data=tone(2.0 * REST_V, EPOCH_SAMPLES),
        provenance=provenance(trials_source),
        dropped=no_dropouts(EPOCH_SAMPLES),
    )
    reference = Reference(
        marker=ADMISSIBLE_MARKER,
        span=span_of(FOOTING_SAMPLES),
        data=tone(REST_V, FOOTING_SAMPLES),
        provenance=provenance(trials_source),
        dropped=no_dropouts(FOOTING_SAMPLES),
    )
    epochs = Epochs(
        epochs=(epoch,),
        reference=reference,
        provenance=provenance(trials_source),
        recording_dropouts=Dropouts(source=EVENTS, items=()),
    )
    footing: Footing = footing_of(reference)
    screened = screen(epochs, footing)
    rest = footing_powers_of(FootingVerdict(footing=footing, judgement=judge_reference(footing)))
    return feature_table_of(screened.survivors[0], rest)


# --- RF-4: the row is what it declares, less what belongs to the table --------------------


def test_a_row_carries_every_provenance_field_rf_11_requires() -> None:
    """`CA-3`'s claim about the mapping, before the file gets a chance to lose one."""
    row = rows_of([table_of()])[0]
    assert [field for field in RF_11_FIELDS if field not in row] == []


def test_the_caveats_are_the_tables_and_not_each_rows() -> None:
    """120 rows sharing one caveats object would be 120 copies of eight sentences in a file."""
    table = table_of()
    keys = caveat_keys(table)
    assert keys, "a table with no caveat keys would make the exclusion meaningless"
    written = rows_of([table], without=keys)
    assert all(key not in written[0] for key in keys)


def test_leaving_the_caveats_out_removes_nothing_rf_11_requires() -> None:
    """The exclusion must not cost a provenance field, or `RF-5` would refuse every row."""
    table = table_of()
    row = rows_of([table], without=caveat_keys(table))[0]
    assert [field for field in RF_11_FIELDS if field not in row] == []


def test_every_row_of_the_table_is_reported() -> None:
    """120 per surviving epoch: 19 channels and 5 regions, over five bands."""
    table = table_of()
    assert len(rows_of([table])) == table.n_rows == 120


# --- the owner's decision of 2026-12-28: no machine path reaches the file ------------------


def test_the_key_that_carries_a_machine_path_is_left_out() -> None:
    """`trials_source` is spelled absolute by `PRD-003`, and a username is not a band power."""
    table = table_of()
    written = rows_of([table], without=caveat_keys(table) | MACHINE_PATHS)
    assert "trials_source" not in written[0]


def test_no_cell_carries_an_absolute_path_whatever_the_key_is_called() -> None:
    """The half that protects: a second key growing a path is caught without editing a list.

    `MACHINE_PATHS` is a list somebody has to maintain. This is a property of the output, so it
    holds for a key nobody has thought of yet.
    """
    absolute = "/Users/someone/Developer/NeuroProfile/data/raw/DS-003/sub-001/eeg/events.tsv"
    table = table_of(trials_source=absolute)
    written = rows_of([table], without=caveat_keys(table) | MACHINE_PATHS)
    offenders = {
        name: value
        for name, value in written[0].items()
        if "/Users/" in str(value) or str(value).startswith("/")
    }
    assert offenders == {}, f"these cells carry an absolute path: {sorted(offenders)}"


def test_leaving_the_machine_path_out_removes_nothing_rf_11_requires() -> None:
    """`trials_source` is not one of the thirteen, which is why it can go."""
    assert "trials_source" not in RF_11_FIELDS


# --- RF-6 and the amendment to RF-4: what belongs to the table is written once -------------


def beside_of(table: FeatureTable) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """The rows as they would be written, and the records that go in the file beside them."""
    gathered = Beside()
    rows = list(gathered.rows_of([table]))
    return rows, gathered.records()


def written_pair(table: FeatureTable, tmp_path: Path) -> tuple[Path, Path]:
    """Both files on disk, through the writer the command uses and not a copy of it."""
    gathered = Beside()
    tmp_path.mkdir(parents=True, exist_ok=True)
    destination = tmp_path / "DS-003-features.csv"
    rows = list(gathered.rows_of([table]))
    # The command's own two calls, not a copy of them: `columns_for` takes the union with the
    # columns only a footing yields, and the writer is told what is required of every row whatever
    # its kind. A helper that passed all thirteen would be testing a command nobody runs.
    columns = columns_for(rows)
    write_both(
        Draft(
            rows=rows,
            columns=columns,
            destination=destination,
            required=REQUIRED_OF_EVERY_ROW,
        ),
        lambda: Draft(
            rows=gathered.records(),
            columns=BESIDE_COLUMNS,
            destination=beside_for(destination),
            required=("scope", "key", "value"),
        ),
        TOOL,
    )
    return destination, beside_for(destination)


def records_in(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_nothing_declared_is_lost_between_the_two_files() -> None:
    """The amendment moves keys; it must not drop one. The one exception is the owner's."""
    table = table_of()
    rows, records = beside_of(table)
    declared = set(table.rows[0].declared())
    written = set(rows[0]) | {record["key"] for record in records}
    assert declared - written == set(MACHINE_PATHS), (
        f"these declared keys reach neither file: {sorted(declared - written - MACHINE_PATHS)}"
    )
    assert written - declared == set()


def test_a_provenance_field_is_never_written_once(tmp_path: Path) -> None:
    """`RF-4` asks for a column for each of the thirteen, and four of them are constant."""
    assert set(RF_11_FIELDS) & SAME_ON_EVERY_ROW == set()
    table, _ = written_pair(table_of(), tmp_path)
    with table.open(encoding="utf-8") as handle:
        header = handle.readline().strip().split(",")
    assert [field for field in RF_11_FIELDS if field not in header] == []


def test_what_is_written_once_is_no_longer_a_column(tmp_path: Path) -> None:
    """The 664 MB the owner decided to settle here: 2,565 characters on each of 149,640 rows."""
    table, _ = written_pair(table_of(), tmp_path)
    with table.open(encoding="utf-8") as handle:
        header = set(handle.readline().strip().split(","))
    assert header & SAME_ON_EVERY_ROW == set()
    assert header & caveat_keys(table_of()) == set()


def test_every_key_written_once_is_stated_by_every_row() -> None:
    """A value written once has to be true of every row, which `aggregation` is not."""
    table = table_of()
    for row in table.rows:
        declared = row.declared()
        absent = sorted(key for key in SAME_ON_EVERY_ROW if key not in declared)
        assert absent == [], f"{row.band} of {row.where} does not state {absent}"


def test_a_key_the_rows_disagree_about_is_refused() -> None:
    """`band` differs between the 120 rows, so writing it once would be writing one of five."""
    with pytest.raises(ReportingError) as refused:
        list(Beside(shared=frozenset({"band"})).rows_of([table_of()]))
    assert "band" in str(refused.value)


def test_a_key_a_row_does_not_state_is_refused() -> None:
    """`aggregation` is stated by region rows alone, and this is why it is not in the list."""
    with pytest.raises(ReportingError) as refused:
        list(Beside(shared=frozenset({"aggregation"})).rows_of([table_of()]))
    assert "aggregation" in str(refused.value)


def test_the_caveats_are_recorded_once_for_the_epoch_and_not_once_per_row() -> None:
    """Eight sentences, not eight times 120. That is the whole of `RF-6`'s saving."""
    _, records = beside_of(table_of())
    epoch = [
        record
        for record in records
        if record["scope"] == EPOCH_SCOPE and record["key"] not in OF_THE_EPOCH_S_TABLE
    ]
    assert len(epoch) == 8


def test_a_caveat_is_recorded_with_the_epoch_whose_rows_it_covers() -> None:
    """The join is the table's own two columns, so the command invents no identifier."""
    table = table_of()
    _, records = beside_of(table)
    epoch = [record for record in records if record["scope"] == EPOCH_SCOPE]
    assert {record["participant"] for record in epoch} == {table.origin.participant}
    assert {record["trial"] for record in epoch} == {str(table.origin.trial)}


def test_a_dataset_record_names_no_epoch() -> None:
    """A key true of every row that named one epoch would be the claim this file avoids."""
    _, records = beside_of(table_of())
    shared = [record for record in records if record["scope"] == DATASET_SCOPE]
    assert shared, "nothing was written once, so the amendment bought nothing"
    assert all(record["participant"] == "" and record["trial"] == "" for record in shared)


def test_the_order_of_the_records_is_stated_and_not_incidental() -> None:
    """`RF-13`. What is true of the whole table first, then each epoch in the order reported."""
    _, records = beside_of(table_of())
    scopes = [record["scope"] for record in records]
    assert scopes == (
        [DATASET_SCOPE] * len(SAME_ON_EVERY_ROW) + [EPOCH_SCOPE] * (len(OF_THE_EPOCH_S_TABLE) + 8)
    ), "the table's own keys and then its caveats, after everything true of the whole dataset"


# --- CA-4: the file carries all eight sentences, named and counted -------------------------


def test_the_file_beside_the_table_names_every_subject_rf_13_requires(tmp_path: Path) -> None:
    """`CA-4`, the naming half. Read off the written file, not off the objects behind it."""
    table = table_of()
    _, caveats = written_pair(table, tmp_path)
    written = {record["key"]: record["value"] for record in records_in(caveats)}
    for subject in RF_13_SUBJECTS:
        assert f"caveat {subject}" in written, (
            f"the file beside the table says nothing about {subject}"
        )
        assert written[f"caveat {subject}"] == table.caveats.of(subject).stated()


def test_the_file_beside_the_table_carries_eight_caveats(tmp_path: Path) -> None:
    """`CA-4`, the counting half, and it is **not** the same test as the one above.

    Story `#122` found why: a check that asks the caveats how many they are survives a list of
    requirements that shrinks along with the caveat. The literal eight is the anchor — if
    `RF_13_SUBJECTS` loses one, the test above still passes over the shortened list and this one
    fails.
    """
    _, caveats = written_pair(table_of(), tmp_path)
    sentences = [record for record in records_in(caveats) if record["key"].startswith("caveat ")]
    assert len(sentences) == 8


def test_a_caveat_in_the_file_is_the_sentence_and_not_only_its_name(tmp_path: Path) -> None:
    """A file of eight labels would pass a completeness check and tell a reader nothing."""
    _, caveats = written_pair(table_of(), tmp_path)
    written = {record["key"]: record["value"] for record in records_in(caveats)}
    assert "difficulty_range" in written["caveat label"]
    assert "never experienced load" in written["caveat label"]
    assert "Q-002" in written["caveat label"], "a sentence whose source nobody can name"


# --- RF-13: the same inputs, the same bytes ------------------------------------------------


def test_two_runs_over_the_same_epoch_give_byte_identical_files(tmp_path: Path) -> None:
    """`CA-5` over a real reported table rather than over made-up rows.

    The two tables are built **separately**, by two calls of the same path, so this also asks the
    pipeline behind them for the same figures twice: a spectrum, a band power, a normalisation and
    120 declarations. Only the bytes are compared, which is the only comparison that can fail for
    the right reason.
    """
    first = written_pair(table_of(), tmp_path / "first")
    second = written_pair(table_of(), tmp_path / "second")
    for one, other in zip(first, second, strict=True):
        assert one.read_bytes() == other.read_bytes(), f"{one.name} differs between two runs"
    for one in first:
        assert one.stat().st_size > 0


def test_the_digests_of_two_runs_agree(tmp_path: Path) -> None:
    """`CA-5`: *digests included*. The file that says what was written says the same thing twice."""
    first = digests_for(written_pair(table_of(), tmp_path / "first")[0])
    second = digests_for(written_pair(table_of(), tmp_path / "second")[0])
    assert first.read_text(encoding="utf-8") == second.read_text(encoding="utf-8")


def test_the_records_beside_the_table_are_gathered_in_the_same_order_twice() -> None:
    """A set iterated somewhere in here would pass the file comparison only by luck."""
    assert beside_of(table_of())[1] == beside_of(table_of())[1]


# --- RF-11: a rejected epoch does not reach the table --------------------------------------


LOUD_V = 3.0e-4
"""An amplitude whose RMS is over `Q-007`'s 100 µV limit, so the epoch is rejected by the rule
rather than by a flag this test sets."""


def epoch_at(
    trial: int,
    amplitude_v: float,
    start: int,
    band: str = "3.3-4.2",
    participant: str = "sub-001",
) -> Epoch:
    return Epoch(
        trial=trial,
        band=band,
        is_tutorial=False,
        block="main",
        span=span_of(EPOCH_SAMPLES, start),
        data=tone(amplitude_v, EPOCH_SAMPLES),
        provenance=provenance(participant=participant),
        dropped=no_dropouts(EPOCH_SAMPLES),
    )


def screened_of(*epochs: Epoch, participant: str = "sub-001", reference_v: float = REST_V) -> Any:
    """`screen` over a fabricated recording, with the reference's amplitude in the caller's hands.

    `reference_v` is what `#185` needed and no fixture had: a reference window loud enough to fail
    `RF-14`, so that `RF-10`'s floor is reachable from a test at all. `LOUD_V` is 300 uV, whose RMS
    is over the 100 uV limit `Q-017` carried unchanged to this window.
    """
    reference = Reference(
        marker=ADMISSIBLE_MARKER,
        span=span_of(FOOTING_SAMPLES),
        data=tone(reference_v, FOOTING_SAMPLES),
        provenance=provenance(participant=participant),
        dropped=no_dropouts(FOOTING_SAMPLES),
    )
    return screen(
        Epochs(
            epochs=epochs,
            reference=reference,
            provenance=provenance(participant=participant),
            recording_dropouts=Dropouts(source=EVENTS, items=()),
        ),
        footing_of(reference),
    )


def reported_of(
    *epochs: Epoch, participant: str = "sub-001"
) -> tuple[tuple[FeatureTable, ...], RejectionReport]:
    """The two calls `reported_tables` makes once the data layer has handed it its arrays.

    `screen` first and `feature_table_of` over **`screened.survivors`** second, in that order,
    which is the order that makes a rejected epoch unreachable rather than merely unwelcome.
    """
    reference = Reference(
        marker=ADMISSIBLE_MARKER,
        span=span_of(FOOTING_SAMPLES),
        data=tone(REST_V, FOOTING_SAMPLES),
        provenance=provenance(participant=participant),
        dropped=no_dropouts(FOOTING_SAMPLES),
    )
    screened = screen(
        Epochs(
            epochs=epochs,
            reference=reference,
            provenance=provenance(participant=participant),
            recording_dropouts=Dropouts(source=EVENTS, items=()),
        ),
        footing_of(reference),
    )
    rest = footing_powers_of(screened.footing)
    return tuple(feature_table_of(s, rest) for s in screened.survivors), screened.report


def test_a_rejected_epoch_contributes_no_row() -> None:
    """`CA-6`'s second half. The epoch is rejected by `Q-007`'s RMS limit, not by a flag."""
    tables, report = reported_of(epoch_at(7, 2.0 * REST_V, 30_000), epoch_at(8, LOUD_V, 31_500))
    assert report.rejected == 1, "the fixture did not reject anything, so it proves nothing"
    trials = {row["trial"] for row in rows_of(tables)}
    assert trials == {"7"}


def test_the_rows_and_the_count_of_rejections_agree() -> None:
    """The agreement is the test, not the constant: both numbers come from the same run."""
    tables, report = reported_of(epoch_at(7, 2.0 * REST_V, 30_000), epoch_at(8, LOUD_V, 31_500))
    assert len(tables) == report.kept == report.considered - report.rejected
    assert len(rows_of(tables)) == report.kept * 120


def test_the_rejection_travels_per_band_with_the_rows_that_survived() -> None:
    """`Q-007`'s rule: the proportion rejected is reported per difficulty band, never only total."""
    tables, report = reported_of(epoch_at(7, 2.0 * REST_V, 30_000), epoch_at(8, LOUD_V, 31_500))
    (count,) = report.per_band
    assert (count.band, count.considered, count.rejected, count.by_rms) == ("3.3-4.2", 2, 1, 1)
    assert rows_of(tables)[0]["rejection_criteria"] == str(report.rule)


def test_offering_a_rejected_epoch_to_the_reporting_path_is_refused_with_its_reason() -> None:
    """`CA-6`'s first half at this layer: not *absent from the table*, **refused**.

    `screen` cannot build this survivor — it keeps the ones its judgement did not reject — so it is
    assembled by hand, which is the only way to reach the refusal at all. A refusal no input can
    reach would be worse than no refusal.
    """
    loud = epoch_at(8, LOUD_V, 31_500)
    reference = Reference(
        marker=ADMISSIBLE_MARKER,
        span=span_of(FOOTING_SAMPLES),
        data=tone(REST_V, FOOTING_SAMPLES),
        provenance=provenance(),
        dropped=no_dropouts(FOOTING_SAMPLES),
    )
    footing = footing_of(reference)
    screened = screen(
        Epochs(
            epochs=(loud,),
            reference=reference,
            provenance=provenance(),
            recording_dropouts=Dropouts(source=EVENTS, items=()),
        ),
        footing,
    )
    judgement = judge_epoch(loud)
    assert judgement.rejected, "the fixture is not rejected, so the refusal is not being reached"
    rejected = Survivor(epoch=loud, screening=screened.report, judgement=judgement)
    with pytest.raises(ProvenanceError) as refused:
        feature_table_of(rejected, footing_powers_of(screened.footing))
    assert "rejected" in str(refused.value)
    assert "rms" in str(refused.value).lower(), "the refusal does not say what it was rejected for"


# --- RF-8: the walk the owner has been running by hand ------------------------------------


MENTAL_STATES = ("workload", "effort", "attention", "fatigue", "engagement", "felt")
"""Words the report may not use about a figure. `RNF-6`: the caveats say what the label is and the
command adds no sentence of its own beyond them."""


def walked(*participants: str, loud: bool = True) -> tuple[Walk, int]:
    """A walk over one or more participants, and the rows it would have written.

    Each participant contributes three epochs in two difficulty bands, one of them over `Q-007`'s
    RMS limit, so there is something to reject and something that is not rejected to count beside
    it.
    """
    walk = Walk(dataset="DS-003", version="v1.1.0", files_verified=209, bytes_verified=900_160_531)
    rows = 0
    for participant in participants:
        tables, report = reported_of(
            epoch_at(7, 2.0 * REST_V, 30_000, participant=participant),
            epoch_at(8, LOUD_V if loud else 2.0 * REST_V, 31_500, participant=participant),
            epoch_at(9, 2.0 * REST_V, 33_000, band="5.5-6.4", participant=participant),
            participant=participant,
        )
        walk.saw(Reported(participant=participant, tables=tables, screening=report))
        rows += len(rows_of(tables))
    return walk, rows


def test_the_report_counts_the_rows_that_were_written_over_the_epochs_that_survived() -> None:
    """The agreement is the test and not the constant: both figures come from the same run."""
    walk, rows = walked("sub-001")
    assert rows == walk.kept * 120
    assert f"{rows:,} rows written over {walk.kept:,} surviving epochs" in walk.lines(
        rows=rows, caveats=8 * walk.kept
    )


def test_the_total_is_the_sum_of_the_bands_and_not_a_second_count() -> None:
    """A report counting the same thing twice is a report that can disagree with itself."""
    walk, _ = walked("sub-001", "sub-003")
    assert walk.considered == sum(count.considered for count in walk.per_band)
    assert walk.rejected == sum(count.rejected for count in walk.per_band)
    assert walk.rejected == walk.by_dropped + walk.by_rms


def test_the_proportion_is_reported_per_band_and_not_only_as_a_total() -> None:
    """`Q-007`'s rule in as many words, and the line is the band's own `__str__`."""
    walk, rows = walked("sub-001")
    said = walk.lines(rows=rows, caveats=8 * walk.kept)
    for count in walk.per_band:
        assert f"  {count}" in said
    assert {count.band for count in walk.per_band} == {"3.3-4.2", "5.5-6.4"}


def test_a_band_that_lost_nothing_is_reported_with_a_zero() -> None:
    """Zero is a proportion, not an absence: a band missing from the report is unexplained."""
    walk, rows = walked("sub-001")
    quiet = next(count for count in walk.per_band if count.band == "5.5-6.4")
    assert (quiet.rejected, quiet.considered) == (0, 1)
    assert "band 5.5-6.4: 0 of 1 rejected (0.00%)" in "\n".join(
        walk.lines(rows=rows, caveats=8 * walk.kept)
    )


def test_two_participants_are_added_up_rather_than_reported_one_after_another() -> None:
    """Eighteen participants have eighteen counts of each band, and `Q-007` asks for one."""
    one, _ = walked("sub-001")
    two, _ = walked("sub-001", "sub-003")
    assert two.considered == 2 * one.considered
    assert [count.band for count in two.per_band] == [count.band for count in one.per_band]
    assert two.rejected == 2 * one.rejected


def test_the_report_names_both_of_q_007s_thresholds_with_their_limits() -> None:
    """`RF-8`: *by which of `Q-007`'s two thresholds*, and the limits are read off the rule.

    The two paragraphs of provenance behind them are **not** printed: they are 400 characters
    each, they are in the caveats beside the table already, and a report nobody finishes reading
    is a report. What the terminal gets is the count, the limit and where to find the rest.
    """
    walk, rows = walked("sub-001")
    said = "\n".join(walk.lines(rows=rows, caveats=8 * walk.kept))
    limits = walk.reports[0].rule.declared()
    assert f"{walk.by_dropped:,} by dropped samples ({limits['epoch_dropped_limit']})" in said
    assert f"{walk.by_rms:,} by RMS ({limits['rms_limit_uv']})" in said
    assert "35" in said and "100" in said, "the thresholds themselves are not in the report"


def test_the_report_says_the_verification_happened_before_anything_was_read() -> None:
    """`RF-10`'s evidence, where the owner reads it: `CA-7` is him running this and looking."""
    walk, rows = walked("sub-001")
    said = "\n".join(walk.lines(rows=rows, caveats=8 * walk.kept))
    assert "209 file(s) and 900,160,531 byte(s) verified" in said
    assert "before anything was read" in said


def test_the_report_points_at_what_the_figures_may_not_claim() -> None:
    """`RNF-6`: it points at the caveats rather than summarising them in words of its own."""
    walk, rows = walked("sub-001")
    said = "\n".join(walk.lines(rows=rows, caveats=8 * walk.kept))
    assert f"{8 * walk.kept:,} records beside them" in said
    assert "may not claim" in said


def test_the_report_says_nothing_about_a_mental_state() -> None:
    """`RNF-6`, as a property of the output: no word of this report is about what anybody felt."""
    walk, rows = walked("sub-001")
    said = "\n".join(walk.lines(rows=rows, caveats=8 * walk.kept)).lower()
    offenders = [word for word in MENTAL_STATES if word in said]
    assert offenders == [], f"the report uses {offenders}, which belongs to no figure it carries"


def test_the_bands_are_in_a_stated_order() -> None:
    """`RF-13`: two runs print the same lines, which a dictionary's insertion order would not."""
    walk, _ = walked("sub-001")
    assert [count.band for count in walk.per_band] == sorted(count.band for count in walk.per_band)


def test_the_report_says_what_the_writer_wrote_and_not_what_it_expected() -> None:
    """The mutation this is here for: `rows` computed as `kept × 120` instead of taken.

    The two agree on every healthy run, which is exactly why the agreement test above cannot see
    the difference. Here the writer is made to disagree, and the report must say the writer's
    number: a report that recomputes what it is reporting cannot report a disagreement.
    """
    walk, _ = walked("sub-001")
    said = "\n".join(walk.lines(rows=7, caveats=3))
    assert "7 rows written" in said
    assert "3 records beside them" in said


# --- RF-10's floor, reachable at last: #185, decided by the owner on 2026-12-31 -------------------


def floor_screened() -> Any:
    """One surviving epoch of a participant whose reference window fails `RF-14`."""
    screened = screened_of(epoch_at(7, 2.0 * REST_V, 30_000), reference_v=LOUD_V)
    assert screened.footing.failed, "the fixture's reference passes RF-14, so it proves nothing"
    assert not screened.footing.excluded, "Q-017 discarded exclusion; the fixture must not do it"
    assert screened.survivors, "no epoch survived, so there is nothing to put on the floor"
    return screened


def test_the_floor_produces_rows_and_no_figure() -> None:
    """`#185`, option C. The participant is **in** the table and one derived column is absent.

    Until 2026-12-31 this path raised `FeatureError` out of `footing_powers_of` and nothing caught
    it, so one participant's failed footing ended the whole run - worse than the exclusion `Q-017`
    discarded, because the other seventeen got nothing either. `Q-017` decided the floor on
    2026-12-23 and three places in `src/` said it was handled; it was handled in none.
    """
    screened = floor_screened()
    table = floor_table_of(screened.survivors[0], screened.footing)

    assert table.n_rows == 120, "the floor is not a smaller table: every figure is still reported"
    row = table.rows[0].declared()

    for absent in ("feature", "feature_unit", "feature_in_decibels", "footing_power_v2"):
        assert absent not in row, (
            f"{absent!r} is on a floor row. RF-17's operator is a ratio and the floor has no "
            f"divisor, so it is absent - not 0, not inf, not 'n/a' (RF-10 as amended 2026-12-31)"
        )
    assert row["epoch_power_v2"], (
        "the epoch's own band power survives the floor; only the ratio and the pair go"
    )
    assert "RF-10's floor" in row["normalisation_basis"]
    assert "fails RF-14" in row["normalisation_basis"]


def test_a_floor_row_states_every_other_provenance_field() -> None:
    """The floor costs a divisor and not a provenance (`RF-11`, amended 2026-12-31).

    Without this the cheap way to satisfy the test above would be a row that states nothing at all,
    which is the exclusion `Q-017` discarded wearing a table's clothes.
    """
    screened = floor_screened()
    table = floor_table_of(screened.survivors[0], screened.footing)
    stated = table.rows[0].declared()
    for field in RF_11_FIELDS:
        if field == "footing_power_v2":
            continue
        assert str(stated.get(field, "")).strip(), f"a floor row cannot state {field!r}"


def test_the_floor_path_refuses_a_footing_that_passed() -> None:
    """Positive control of a different kind: the two paths cannot be taken for each other.

    `footing_powers_of` already refuses a failed verdict. This is the same lock on the other door,
    so that a passing participant cannot be quietly dropped to the floor by a caller's mistake.
    """
    screened = screened_of(epoch_at(7, 2.0 * REST_V, 30_000))
    assert not screened.footing.failed
    with pytest.raises(FeatureError) as raised:
        floor_table_of(screened.survivors[0], screened.footing)
    assert "RF-14" in str(raised.value)


def test_the_walk_does_not_reach_the_footing_without_asking_whether_it_failed() -> None:
    """Read from the source, because the behaviour above can be true of a function nobody calls.

    This is the defect `#185` found, asserted where it lived: `reported_tables` called
    `footing_powers_of` with no branch and no `try`, so the refusal `CA-11` is right to raise
    escaped into the command. The same `ast` reading `#117` used for `WELCH`'s parameters.
    """
    source = inspect.getsource(reported_tables)
    tree = ast.parse(textwrap.dedent(source))
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in {"footing_powers_of", "floor_table_of", "feature_table_of"}
    ]
    assert {call.func.id for call in calls if isinstance(call.func, ast.Name)} >= {
        "floor_table_of"
    }, (
        "reported_tables never builds a floor table, so a participant whose footing fails RF-14 "
        "still ends the run (Q-017, 2026-12-23; #185, 2026-12-31)"
    )
    branches = [node for node in ast.walk(tree) if isinstance(node, ast.If)]
    assert branches, "reported_tables has no branch at all, so the floor cannot be one of its paths"


def test_a_file_mixing_the_floor_with_a_footing_is_written_and_not_refused() -> None:
    """The opposite of what this module asserted yesterday, and the whole of `#189`.

    `#188` asserted that a mixed file **refuses**, because `SAME_ON_EVERY_ROW` held ten keys a floor
    row cannot state and `Beside` will not write once a value untrue of some rows. That refusal was
    correct under `RF-4` as it then stood, and `#189` put the question it raised: with one failing
    footing out of eighteen, nothing at all is written - `Q-017` discarded excluding one participant
    and that excludes every one of them.

    The owner decided on 2026-12-31 that the operator's ten are **one record per epoch** and not one
    per dataset. So the mixed file is written, and this test is the one that changed its mind.
    """
    normalised, _ = reported_of(epoch_at(7, 2.0 * REST_V, 30_000))
    screened = floor_screened()
    on_the_floor = (floor_table_of(screened.survivors[0], screened.footing),)

    beside = Beside()
    rows = list(beside.rows_of((*normalised, *on_the_floor)))

    assert len(rows) == 120 * (len(normalised) + 1)
    records = beside.records()
    assert records, "a mixed file writes no record, so nothing says what its rows may not claim"


def test_the_operator_s_keys_are_recorded_for_the_epoch_and_not_for_the_dataset() -> None:
    """`RF-4` as amended 2026-12-31. Ten keys, once per epoch, and none of them dataset-scope."""
    _, records = beside_of(table_of())
    scoped = {record["key"]: record["scope"] for record in records}
    for key in OF_THE_EPOCH_S_TABLE:
        assert scoped[key] == EPOCH_SCOPE, (
            f"{key} is still written once for the dataset, and a dataset with a floor participant "
            f"has rows that cannot state it (#189, 2026-12-31)"
        )
    assert len(OF_THE_EPOCH_S_TABLE) == 11


def test_a_floor_table_records_no_operator_key() -> None:
    """There is no operator on the floor, so the record is **absent** and not a sentence saying so.

    The same rule as the row's own columns under `#185`'s option C: what does not exist is not
    written as `0`, as `inf`, as `"n/a"` or as a value explaining its own absence. What carries the
    reason is `normalisation_basis`, which every floor row states, and the caveats, which say it in
    `RF-13`'s terms.
    """
    screened = floor_screened()
    _, records = beside_of(floor_table_of(screened.survivors[0], screened.footing))
    written = {record["key"] for record in records}
    assert written & OF_THE_EPOCH_S_TABLE == set(), (
        "a floor table records an operator key, so the file beside it claims an operator this "
        "participant has none of"
    )


def test_what_is_written_once_for_the_dataset_is_what_a_floor_row_can_also_state() -> None:
    """The positive control, and the reason the split can be checked rather than believed.

    Measured against the floor row's own declaration, not against a second list: if a key ever
    returns to the dataset-scope set that a floor row cannot state, this fails with its name. That
    is what `#189` cost - the old set held ten such keys and nothing said so until a mixed file
    refused, which no test exercised and no run could reach.
    """
    normalised, _ = reported_of(epoch_at(7, 2.0 * REST_V, 30_000))
    screened = floor_screened()
    against = normalised[0].rows[0].declared()
    floor_row = floor_table_of(screened.survivors[0], screened.footing).rows[0].declared()

    # Presence is not enough, and that is this test's own history: `unit` was stated by both kinds
    # and meant `log10(power / footing)` on one and `V**2` on the other, so a check for the key
    # alone passed while a mixed file refused.
    disagree = sorted(
        key
        for key in SAME_ON_EVERY_ROW
        if key not in floor_row or floor_row[key] != against.get(key)
    )
    assert disagree == [], (
        f"{', '.join(disagree)} is written once for the dataset and a floor row does not state it, "
        f"or states it differently, so a dataset with a floor participant would be refused again "
        f"(RF-4, amended 2026-12-31)"
    )
    assert len(SAME_ON_EVERY_ROW) == 9


# --- #190: the floor is writable, and the header does not depend on who sorts first -------------


def test_a_floor_table_is_written_and_not_refused_by_the_writer(tmp_path: Path) -> None:
    """The eighth property stated without the mechanism that keeps it true, one day old.

    `#185` amended `RF-11` on 2026-12-31: the footing's value is required **where there is a
    footing**. `ReportedFeature.missing()` honours it. `data/tables.py` is the thing that actually
    refuses, it is handed `required` as a list of names, and it cannot know what a floor is - it is
    the layer that does not know what a feature is. So the floor was reachable in `reported_tables`
    and the file still could not be written:

        TableError: required but not a column: footing_power_v2

    What fixes it is not telling the writer about floors. It is handing it what is required of
    **every row whatever its kind**, and leaving the footing-dependent half to `checked()`, one
    layer up, which both table builders return through and which does know.
    """
    screened = floor_screened()
    table = floor_table_of(screened.survivors[0], screened.footing)
    destination, beside = written_pair(table, tmp_path)

    rows = records_in(destination)
    assert len(rows) == 120
    assert beside.exists()


def test_required_of_every_row_is_the_thirteen_less_the_one_that_needs_a_footing() -> None:
    """Derived from the two constants, so it cannot drift from either (`RF-11`, amended)."""
    assert set(RF_11_FIELDS) - set(REQUIRED_OF_EVERY_ROW) == {"footing_power_v2"}
    assert [field for field in RF_11_FIELDS if field in set(REQUIRED_OF_EVERY_ROW)] == list(
        REQUIRED_OF_EVERY_ROW
    ), "the order is RF-11's own, because RF-4 writes the columns in the order they are declared"


def test_every_floor_row_states_everything_required_of_every_row() -> None:
    """The positive control. If `REQUIRED_OF_EVERY_ROW` ever grows a footing-dependent field back,
    this names it instead of a run ending on a `TableError` nobody could have predicted."""
    screened = floor_screened()
    table = floor_table_of(screened.survivors[0], screened.footing)
    for row in table.rows:
        declared = row.declared()
        absent = [
            field for field in REQUIRED_OF_EVERY_ROW if not str(declared.get(field, "")).strip()
        ]
        assert absent == [], (
            f"a floor row cannot state {', '.join(absent)}, which is required of every row, so no "
            f"dataset with a floor participant could be written (#190, 2026-12-31)"
        )


def test_only_with_a_footing_is_measured_against_both_shapes() -> None:
    """The eight names, read off the two real declarations rather than trusted.

    A declared list of all 65 keys was considered and rejected - it would be a second source of
    truth for an order the code already fixes, and `#189` had just taken one such list out. Eight
    names the test measures is the smaller surface; this is the measurement.
    """
    normalised, _ = reported_of(epoch_at(7, 2.0 * REST_V, 30_000))
    screened = floor_screened()
    floor = floor_table_of(screened.survivors[0], screened.footing)

    def columns_of(table: FeatureTable) -> list[str]:
        left_out = caveat_keys(table) | SAME_ON_EVERY_ROW | OF_THE_EPOCH_S_TABLE | MACHINE_PATHS
        return [key for key in table.rows[0].declared() if key not in left_out]

    with_footing, on_the_floor = columns_of(normalised[0]), columns_of(floor)
    assert set(with_footing) - set(on_the_floor) == set(ONLY_WITH_A_FOOTING)
    assert set(on_the_floor) - set(with_footing) == set(), (
        "a floor row carries a column a normalised row has not, so the union is not the normalised "
        "shape and the header cannot be built from it"
    )


def test_the_header_admits_the_footing_s_columns_whichever_participant_comes_first() -> None:
    """Which participant sorts first stops deciding whether the command writes at all.

    `Recordings.participants` sorts, so the first participant is alphabetical and nothing about the
    science. Before this, `sub-001` on the floor meant a `TableError` for all eighteen and
    `sub-018` on the floor meant a file - the same dataset, the same figures, two outcomes decided
    by a name.
    """
    normalised, _ = reported_of(epoch_at(7, 2.0 * REST_V, 30_000))
    screened = floor_screened()
    floor = floor_table_of(screened.survivors[0], screened.footing)

    for first, second, ordering in (
        (floor, normalised[0], "the floor first"),
        (normalised[0], floor, "the footing first"),
    ):
        gathered = Beside()
        head = list(gathered.rows_of([first]))
        columns = columns_for(head)
        unexpected = sorted(
            {key for row in gathered.rows_of([second]) for key in row} - set(columns)
        )
        assert unexpected == [], (
            f"with {ordering}, the header has no column for {', '.join(unexpected)}, so the writer "
            f"refuses every row of the other kind (#190, 2026-12-31)"
        )
