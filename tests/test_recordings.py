"""What was recorded and how, read from a synthetic BIDS tree and never from a datasheet.

Story #30 of PRD-001: requirement `RF-6`, part of `RF-11`, and most of what criterion `CA-8` will
check against the real copy.

Every tree here is built in `tmp_path`. Nothing reads `DS-003` and nothing reaches the network, so
the figures in these tests are the fixtures' own — **19, 250 and the linked-ear reference appear
nowhere in this file as expectations about the real dataset.** That is the point of criterion
`CA-8`: the owner runs the reader against the real copy, and the code and the datasheet are then
either in agreement or one of them is wrong.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from neuroprofile.data.participants import read_participants
from neuroprofile.data.recordings import (
    LayoutError,
    consistency_problems,
    read_recordings,
)

CHANNELS = "name\ttype\tunits\nFp1\tEEG\tmicroV\nCz\tEEG\tmicroV\nECG1\tECG\tmicroV\n"
SIDECAR = {"TaskName": "arithmetic", "SamplingFrequency": 250, "EEGReference": "linked ears"}


def recording(
    root: Path,
    participant: str = "sub-001",
    *,
    session: str | None = None,
    task: str = "arithmetic",
    channels: str | None = CHANNELS,
    sidecar: dict[str, object] | None = None,
    events: bool = True,
    suffix: str = ".vhdr",
) -> Path:
    """Write one recording and its sidecars into a BIDS tree, and return the primary file."""
    folder = root / participant
    if session is not None:
        folder = folder / session
    folder = folder / "eeg"
    folder.mkdir(parents=True, exist_ok=True)
    stem = "_".join(
        [participant] + ([session] if session is not None else []) + [f"task-{task}", "eeg"]
    )
    primary = folder / f"{stem}{suffix}"
    primary.write_bytes(b"not really a recording")
    (folder / f"{stem}.eeg").write_bytes(b"companion")
    (folder / f"{stem}.json").write_text(
        json.dumps(SIDECAR if sidecar is None else sidecar), encoding="utf-8"
    )
    base = stem.removesuffix("_eeg")
    if channels is not None:
        (folder / f"{base}_channels.tsv").write_text(channels, encoding="utf-8")
    if events:
        (folder / f"{base}_events.tsv").write_text(
            "onset\tduration\ttrial_type\n0.0\t6.0\ttask\n", encoding="utf-8"
        )
    return primary


def refused(root: Path) -> tuple[str, ...]:
    with pytest.raises(LayoutError) as raised:
        read_recordings(root)
    return raised.value.problems


def mentioning(problems: tuple[str, ...], needle: str) -> bool:
    return any(needle in problem for problem in problems)


# --- the passing case ----------------------------------------------------------------------


def test_a_recording_is_found_and_is_addressable(tmp_path: Path) -> None:
    """Part of requirement `RF-11`: `root / recording.path` is the file."""
    primary = recording(tmp_path)
    found = read_recordings(tmp_path)
    assert len(found) == 1
    only = found.recordings[0]
    assert (tmp_path / only.path) == primary
    assert (tmp_path / only.sidecar).is_file()
    assert only.events_table is not None and (tmp_path / only.events_table).is_file()
    assert only.task == "arithmetic"


def test_the_sampling_rate_and_reference_come_from_the_sidecar(tmp_path: Path) -> None:
    recording(tmp_path, sidecar={"SamplingFrequency": 512.0, "EEGReference": "Fpz"})
    only = read_recordings(tmp_path).recordings[0]
    assert only.sampling_frequency_hz == 512.0
    assert only.reference == "Fpz"


def test_an_absent_reference_is_none_rather_than_invented(tmp_path: Path) -> None:
    recording(tmp_path, sidecar={"SamplingFrequency": 250})
    assert read_recordings(tmp_path).recordings[0].reference is None


# --- channel names, not a channel count ---------------------------------------------------


def test_the_channel_names_are_returned_and_not_only_their_number(tmp_path: Path) -> None:
    """`DS-003`'s 19-against-24 conflict was resolved by reading the names, not by a count."""
    recording(tmp_path)
    only = read_recordings(tmp_path).recordings[0]
    assert only.channel_names == ("Fp1", "Cz", "ECG1")


def test_ecg_on_the_same_amplifier_is_not_an_eeg_channel(tmp_path: Path) -> None:
    recording(tmp_path)
    only = read_recordings(tmp_path).recordings[0]
    assert [c.name for c in only.eeg_channels] == ["Fp1", "Cz"]
    assert len(only.channels) == 3, "the ECG channel is reported, just not as EEG"


def test_the_channel_type_is_the_files_and_not_inferred_from_the_name(tmp_path: Path) -> None:
    """A channel called Cz typed as MISC is MISC. The file decides, not our arithmetic."""
    recording(tmp_path, channels="name\ttype\nFp1\tEEG\nCz\tMISC\n")
    only = read_recordings(tmp_path).recordings[0]
    assert [c.name for c in only.eeg_channels] == ["Fp1"]


def test_units_are_reported_and_an_n_a_becomes_none(tmp_path: Path) -> None:
    recording(tmp_path, channels="name\ttype\tunits\nFp1\tEEG\tmicroV\nCz\tEEG\tn/a\n")
    channels = read_recordings(tmp_path).recordings[0].channels
    assert channels[0].units == "microV"
    assert channels[1].units is None


def test_a_column_this_reader_does_not_name_is_kept(tmp_path: Path) -> None:
    recording(tmp_path, channels="name\ttype\tstatus\nFp1\tEEG\tgood\n")
    assert read_recordings(tmp_path).recordings[0].channels[0].extra == {"status": "good"}


def test_a_recording_without_a_channels_table_is_read_with_no_channels(tmp_path: Path) -> None:
    """BIDS recommends `channels.tsv`; it does not require it. Absent is not a reason to refuse."""
    recording(tmp_path, channels=None)
    assert read_recordings(tmp_path).recordings[0].channels == ()


# --- sessions, including the dataset that has no session level ----------------------------


def test_a_dataset_with_no_session_directory_reports_one_session_of_none(tmp_path: Path) -> None:
    """`DS-003`'s shape. The session is not flattened away: no claim `C-2` is available, and a
    consumer can only check that if the structure is visible."""
    recording(tmp_path, "sub-001")
    found = read_recordings(tmp_path)
    assert found.has_session_level is False
    assert found.sessions_of("sub-001") == (None,)


def test_a_dataset_with_session_directories_reports_their_labels(tmp_path: Path) -> None:
    recording(tmp_path, "sub-001", session="ses-01")
    recording(tmp_path, "sub-001", session="ses-02")
    found = read_recordings(tmp_path)
    assert found.has_session_level is True
    assert found.sessions_of("sub-001") == ("ses-01", "ses-02")
    assert len(found) == 2


def test_a_dataset_with_the_session_level_on_only_part_of_it_is_refused(tmp_path: Path) -> None:
    recording(tmp_path, "sub-001", session="ses-01")
    recording(tmp_path, "sub-002")
    assert mentioning(refused(tmp_path), "only part of it")


def test_asking_for_the_sessions_of_somebody_absent_raises(tmp_path: Path) -> None:
    recording(tmp_path, "sub-001")
    with pytest.raises(KeyError, match="sub-999"):
        read_recordings(tmp_path).sessions_of("sub-999")


def test_participants_and_tasks_are_reported_from_what_is_on_disk(tmp_path: Path) -> None:
    recording(tmp_path, "sub-003")
    recording(tmp_path, "sub-001")
    found = read_recordings(tmp_path)
    assert found.participants == ("sub-001", "sub-003")
    assert found.tasks == ("arithmetic",)
    assert len(found.of("sub-001")) == 1


# --- what it refuses ----------------------------------------------------------------------


def test_a_missing_sampling_rate_is_refused_and_not_defaulted(tmp_path: Path) -> None:
    recording(tmp_path, sidecar={"TaskName": "arithmetic"})
    problems = refused(tmp_path)
    assert mentioning(problems, "SamplingFrequency is absent")
    assert mentioning(problems, "no default sampling")


def test_a_sampling_rate_that_is_not_a_number_is_refused(tmp_path: Path) -> None:
    recording(tmp_path, sidecar={"SamplingFrequency": "250"})
    assert mentioning(refused(tmp_path), "not a number")


def test_a_sampling_rate_of_zero_is_refused(tmp_path: Path) -> None:
    recording(tmp_path, sidecar={"SamplingFrequency": 0})
    assert mentioning(refused(tmp_path), "not a rate")


def test_a_recording_in_the_wrong_participants_directory_is_refused(tmp_path: Path) -> None:
    """The one error that makes every number afterwards wrong about the wrong person."""
    primary = recording(tmp_path, "sub-001")
    moved = tmp_path / "sub-002" / "eeg"
    moved.mkdir(parents=True)
    for sibling in primary.parent.iterdir():
        sibling.rename(moved / sibling.name)
    primary.parent.rmdir()
    (tmp_path / "sub-001").rmdir()
    problems = refused(tmp_path)
    assert mentioning(problems, "wrong participant's directory")


def test_a_recording_with_no_task_entity_is_refused(tmp_path: Path) -> None:
    folder = tmp_path / "sub-001" / "eeg"
    folder.mkdir(parents=True)
    (folder / "sub-001_eeg.vhdr").write_bytes(b"x")
    (folder / "sub-001_eeg.json").write_text(json.dumps(SIDECAR), encoding="utf-8")
    assert mentioning(refused(tmp_path), "requires a task- entity")


def test_a_recording_with_no_sidecar_is_refused(tmp_path: Path) -> None:
    primary = recording(tmp_path)
    primary.with_suffix(".json").unlink()
    problems = refused(tmp_path)
    assert mentioning(problems, "BIDS requires it")


def test_a_sidecar_that_is_not_json_is_refused(tmp_path: Path) -> None:
    primary = recording(tmp_path)
    primary.with_suffix(".json").write_text("{not json", encoding="utf-8")
    assert mentioning(refused(tmp_path), "not valid JSON")


def test_a_sidecar_that_is_not_an_object_is_refused(tmp_path: Path) -> None:
    primary = recording(tmp_path)
    primary.with_suffix(".json").write_text("[1, 2]", encoding="utf-8")
    assert mentioning(refused(tmp_path), "not an object")


def test_a_channels_table_without_the_required_columns_is_refused(tmp_path: Path) -> None:
    recording(tmp_path, channels="label\tkind\nFp1\tEEG\n")
    assert mentioning(refused(tmp_path), "BIDS requires the column(s)")


def test_a_repeated_channel_name_is_refused(tmp_path: Path) -> None:
    recording(tmp_path, channels="name\ttype\nFp1\tEEG\nFp1\tEEG\n")
    assert mentioning(refused(tmp_path), "appears twice")


def test_a_ragged_channels_table_is_refused_through_the_shared_reader(tmp_path: Path) -> None:
    recording(tmp_path, channels="name\ttype\tunits\nFp1\tEEG\n")
    assert mentioning(refused(tmp_path), "field(s) against")


def test_a_root_with_no_recordings_is_refused(tmp_path: Path) -> None:
    (tmp_path / "sub-001" / "eeg").mkdir(parents=True)
    assert mentioning(refused(tmp_path), "no eeg recording was found")


def test_a_root_that_does_not_exist_is_refused(tmp_path: Path) -> None:
    assert mentioning(refused(tmp_path / "absent"), "does not exist")


def test_a_companion_file_is_not_mistaken_for_a_recording(tmp_path: Path) -> None:
    """BrainVision is three files; `.vhdr` names the recording and `.eeg`/`.vmrk` do not."""
    recording(tmp_path)
    assert len(read_recordings(tmp_path)) == 1


def test_a_directory_that_is_not_a_participant_is_ignored(tmp_path: Path) -> None:
    recording(tmp_path)
    (tmp_path / "sourcedata").mkdir()
    (tmp_path / "derivatives").mkdir()
    assert read_recordings(tmp_path).participants == ("sub-001",)


# --- where stories #29 and #30 meet -------------------------------------------------------


def participants_table(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "participants.tsv"
    path.write_text("participant_id\tanalysis_included\n" + body, encoding="utf-8")
    return path


def test_an_excluded_participant_with_no_data_is_not_a_problem(tmp_path: Path) -> None:
    """`DS-003`'s own shape: two rows the providers rejected, with no directories on disk."""
    recording(tmp_path, "sub-001")
    table = participants_table(tmp_path, "sub-001\ttrue\nsub-002\tfalse\n")
    assert consistency_problems(read_participants(table), read_recordings(tmp_path)) == []


def test_a_released_participant_with_no_data_is_reported(tmp_path: Path) -> None:
    recording(tmp_path, "sub-001")
    table = participants_table(tmp_path, "sub-001\ttrue\nsub-003\ttrue\n")
    problems = consistency_problems(read_participants(table), read_recordings(tmp_path))
    assert len(problems) == 1
    assert "sub-003" in problems[0] and "no recording on disk" in problems[0]


def test_data_belonging_to_nobody_in_the_table_is_reported(tmp_path: Path) -> None:
    recording(tmp_path, "sub-001")
    recording(tmp_path, "sub-009")
    table = participants_table(tmp_path, "sub-001\ttrue\n")
    problems = consistency_problems(read_participants(table), read_recordings(tmp_path))
    assert "sub-009" in problems[0] and "no row" in problems[0]


def test_an_excluded_participant_whose_data_is_still_present_is_reported(tmp_path: Path) -> None:
    """Not an error to read, and not something to use: the distinction is the whole report."""
    recording(tmp_path, "sub-001")
    recording(tmp_path, "sub-002")
    table = participants_table(tmp_path, "sub-001\ttrue\nsub-002\tfalse\n")
    problems = consistency_problems(read_participants(table), read_recordings(tmp_path))
    assert "sub-002" in problems[0]
    assert "must not be used" in problems[0]
