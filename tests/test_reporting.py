"""What a reported row becomes on its way to a file, and what it leaves behind.

Story `#140` of `PRD-004`: the half of `RF-4` that decides what a row carries, and the owner's
decision of 2026-12-28 about the one key that carries a path from the machine that ran the command.

The fixtures are this story's own rather than imported from `tests/test_provenance.py`: a test
module importing another does not resolve under `mypy`, and story `#139` already settled that the
right answer to that is not to make the import work.

Nothing here reads a dataset and nothing reaches the network.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from neuroprofile.data.events import Dropouts
from neuroprofile.domain.reporting import MACHINE_PATHS, caveat_keys, rows_of
from neuroprofile.signal.features import footing_powers_of
from neuroprofile.signal.filters import DS003_FILTER
from neuroprofile.signal.normalisation import ADMISSIBLE_MARKER, Footing, footing_of
from neuroprofile.signal.provenance import RF_11_FIELDS, FeatureTable, feature_table_of
from neuroprofile.signal.rejection import FootingVerdict, judge_reference, screen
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
DS003_CHANNELS = (
    "Pz", "Fz", "Cz", "T6", "T5", "T4", "T3", "F8", "F7", "O2",
    "O1", "P4", "P3", "C4", "C3", "F4", "F3", "FP2", "FP1",
)  # fmt: skip


def tone(amplitude_v: float, n_samples: int) -> NDArray[np.float64]:
    t = np.arange(n_samples, dtype=np.float64) / RATE_HZ
    row = amplitude_v * np.sin(2.0 * np.pi * TONE_HZ * t)
    return np.asarray(np.vstack([row for _ in DS003_CHANNELS]), dtype=np.float64)


def provenance(trials_source: str = EVENTS) -> Provenance:
    return Provenance(
        participant="sub-001",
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
