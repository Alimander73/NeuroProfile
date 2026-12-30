"""Nothing is read before it is verified, and a mismatch is an error.

Story `#143` of `PRD-004`: requirement `RF-10` and the half of `CA-6` that is about refusing —
through this module, where the gate is, and through the command, which is where *nothing was
written* can be asked for.

> *"A pipeline refuses to run on a file whose checksum does not match its manifest. A mismatch is
> an error, never a warning."* — `ADR-0003`, point 4.

Two things are asserted here that a weaker test would not distinguish. That the open **fails**, and
that **nothing was read** — a module that verified afterwards, or that logged a warning and carried
on, would pass a test that only looked at the exception.

Every digest in the fixture is computed from the bytes it describes and never pasted, which is
`tests/test_checksums.py`'s own rule: a pasted digest proves that two copies of a constant agree.
The manifest is written here rather than imported from that module, because a test module importing
another does not resolve under `mypy` and story `#139` settled that the answer is not to make the
import work.

Nothing here reads the real dataset and nothing reaches the network. Every byte is in `tmp_path`.

Issue `#155`, closed 2026-12-30, is tested here too and for the same reason: it is the other half
of what verification does **not** say. A file can match its digest and still be unreadable, and the
fixture this module already had — a `.vhdr` of one line, an `.eeg` of 32 arbitrary bytes, both
matching their manifest — turned out to be exactly that case.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import inspect
import json
from pathlib import Path

import pytest
import yaml

from neuroprofile.data import dataset as dataset_module
from neuroprofile.data.dataset import DatasetError, open_dataset
from neuroprofile.domain import features_command
from neuroprofile.domain.features_command import EXIT_UNUSABLE_INPUT
from neuroprofile.domain.features_command import main as features

SIDECAR = {"TaskName": "arithmetic", "SamplingFrequency": 250, "EEGReference": "linked ears"}
CHANNELS = "name\ttype\tunits\nFp1\tEEG\tmicroV\nCz\tEEG\tmicroV\n"
EVENTS = "onset\tduration\ttrial_type\n0.0\t6.0\ttask\n"


def recordings_of(participant: str) -> dict[str, bytes]:
    """One participant's files, in `DS-003`'s own layout. The bytes need not be a recording.

    `RF-10` is checked **before** anything is parsed, so a test of the refusal needs files that
    exist and match, not files that read.
    """
    stem = f"{participant}/eeg/{participant}_task-arithmetic"
    return {
        f"{stem}_eeg.vhdr": b"Brain Vision Data Exchange Header File Version 1.0\n",
        f"{stem}_eeg.eeg": bytes(range(32)),
        f"{stem}_eeg.json": json.dumps(SIDECAR).encode("utf-8"),
        f"{stem}_channels.tsv": CHANNELS.encode("utf-8"),
        f"{stem}_events.tsv": EVENTS.encode("utf-8"),
    }


def written(root: Path, files: dict[str, bytes]) -> dict[str, bytes]:
    for relative, payload in files.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
    return files


def manifest_document(files: dict[str, bytes]) -> dict[str, object]:
    """A manifest describing exactly those bytes, with every digest computed here."""
    return {
        "id": "DS-003",
        "name": "Cognitive Workload 8-level arithmetic",
        "datasheet": "docs/science/datasets/DS-003-arithmetic-8-level.md",
        "source": {
            "provider": "OpenNeuro",
            "url": "https://openneuro.org/datasets/ds007262",
            "doi": "10.0000/fixture.ds-003.v1",
            "version": "v1.1.0",
            "retrieved": dt.date(2026, 12, 10),
        },
        "licence": {
            "spdx": "CC0-1.0",
            "terms_url": "https://openneuro.org/datasets/ds007262",
            "terms_read": dt.date(2026, 12, 8),
            "redistribution_permitted": True,
            "notes": "",
        },
        "selection": {
            "reason": "the fixture subset",
            "approved_by": "owner",
            "approved": "",
            "participants": ["sub-001", "sub-003"],
            "sessions": [],
        },
        "files": [
            {
                "path": relative,
                "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
            }
            for relative, payload in files.items()
        ],
        "integrity": {
            "hashed": dt.date(2026, 12, 10),
            "tool": "python -m neuroprofile.data.checksums",
            "total_bytes": sum(len(payload) for payload in files.values()),
        },
    }


@pytest.fixture
def copy_on_disk(tmp_path: Path) -> tuple[Path, Path, dict[str, bytes]]:
    """A dataset that verifies: the manifest's path, the root, and the bytes under it.

    `sub-003` is written **before** `sub-001`, so a reported order that is the directory's own
    rather than a stated one would show here.
    """
    root = tmp_path / "raw"
    files = {**recordings_of("sub-003"), **recordings_of("sub-001")}
    written(root, files)
    manifest = tmp_path / "DS-003-arithmetic-8-level.yaml"
    manifest.write_text(yaml.safe_dump(manifest_document(files), sort_keys=False), encoding="utf-8")
    return manifest, root, files


# --- RF-10: verified first, read second ----------------------------------------------------


def test_a_dataset_whose_files_match_their_manifest_opens(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]],
) -> None:
    manifest, root, files = copy_on_disk
    opened = open_dataset(str(manifest), str(root))
    assert opened.participants == ("sub-001", "sub-003")
    assert opened.verified == sum(len(payload) for payload in files.values())


def test_the_participants_are_reported_in_a_stated_order(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]],
) -> None:
    """`RF-13`: the walk's order is sorted and stated, not the order the directory was built in."""
    manifest, root, _ = copy_on_disk
    opened = open_dataset(str(manifest), str(root))
    assert list(opened.participants) == sorted(opened.participants)


def test_a_file_that_does_not_match_its_manifest_stops_the_dataset_being_opened(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]],
) -> None:
    """One byte, and `ADR-0003` point 4 has to bite. The refusal names the file and the outcome."""
    manifest, root, _ = copy_on_disk
    target = root / "sub-001/eeg/sub-001_task-arithmetic_eeg.eeg"
    target.write_bytes(bytes(range(32)).replace(b"\x05", b"\x06"))
    with pytest.raises(DatasetError) as refused:
        open_dataset(str(manifest), str(root))
    assert "sub-001/eeg/sub-001_task-arithmetic_eeg.eeg" in str(refused.value)
    assert "digest differs" in str(refused.value)
    assert "never a warning" in str(refused.value)


def test_nothing_is_read_when_a_checksum_does_not_match(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The claim a test of the exception alone does not make: the reader is **not reached**.

    A module that verified after reading, or that warned and carried on, would raise the same
    `DatasetError` and fail here.
    """
    manifest, root, _ = copy_on_disk
    (root / "sub-003/eeg/sub-003_task-arithmetic_channels.tsv").write_bytes(b"not the bytes")

    def unreachable(_: Path) -> None:
        raise AssertionError("read_recordings was reached despite a checksum that did not match")

    monkeypatch.setattr(dataset_module, "read_recordings", unreachable)
    with pytest.raises(DatasetError):
        open_dataset(str(manifest), str(root))


def test_a_file_the_manifest_names_and_the_disk_does_not_have_is_refused(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]],
) -> None:
    """Missing and corrupt are different outcomes with different fixes (`PRD-001`'s `CA-2`)."""
    manifest, root, _ = copy_on_disk
    (root / "sub-001/eeg/sub-001_task-arithmetic_events.tsv").unlink()
    with pytest.raises(DatasetError) as refused:
        open_dataset(str(manifest), str(root))
    assert "missing" in str(refused.value)


def test_a_file_of_the_right_digest_and_the_wrong_length_is_refused(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]],
) -> None:
    """The size is checked before the digest, so this is the outcome a truncated download gets."""
    manifest, root, _ = copy_on_disk
    (root / "sub-001/eeg/sub-001_task-arithmetic_eeg.eeg").write_bytes(bytes(range(16)))
    with pytest.raises(DatasetError) as refused:
        open_dataset(str(manifest), str(root))
    assert "size differs" in str(refused.value)


def test_there_is_no_way_to_ask_this_module_to_skip_the_check() -> None:
    """A pipeline that can be asked to trust its input is one that will be (`ADR-0003` point 4).

    Asserted over the signature rather than in prose: a `verify=False` added later fails here.
    """
    parameters = inspect.signature(open_dataset).parameters
    assert list(parameters) == ["manifest", "root"]


# --- CA-6 through the command: nothing is read, and nothing is written ---------------------


def test_the_command_writes_nothing_when_a_checksum_does_not_match(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> None:
    """`CA-6`'s first half, end to end: the exit code of unusable input, and an empty directory.

    The refusal happens before a single sample is read, so `--output` is never created at all —
    which is a stronger statement than *the table is absent*.
    """
    manifest, root, _ = copy_on_disk
    (root / "sub-001/eeg/sub-001_task-arithmetic_eeg.vhdr").write_bytes(b"something else\n")
    output = tmp_path / "written"
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_UNUSABLE_INPUT
    assert not output.exists(), "the command made its output directory before verifying"


def test_the_command_says_which_file_and_why(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A refusal a reader cannot act on is a refusal that gets worked around."""
    manifest, root, _ = copy_on_disk
    (root / "sub-003/eeg/sub-003_task-arithmetic_eeg.json").unlink()
    features([str(manifest), str(root), "--output", str(tmp_path / "written")])
    said = capsys.readouterr().out
    assert "sub-003/eeg/sub-003_task-arithmetic_eeg.json" in said
    assert "missing" in said


# --- #155: a recording that verifies and still cannot be read -----------------------------


def test_a_recording_that_verifies_and_cannot_be_read_is_refused_not_raised(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> None:
    """Issue `#155`, closed 2026-12-30: byte-perfect and internally inconsistent is a real case.

    The fixture **is** the case and needs no sabotage: every file matches its manifest, and the
    `.vhdr` is one version line declaring no channels while the `.eeg` is 32 arbitrary bytes.
    `ADR-0003`'s verification answers *are these the bytes we were given?* and nothing more, so this
    is precisely the inconsistency the checksum cannot see.

    Before the fix this call ended in a `SamplesError` traceback instead of a sentence.
    """
    manifest, root, _ = copy_on_disk
    output = tmp_path / "written"
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_UNUSABLE_INPUT
    assert not output.exists(), "the command made its output directory before reading the samples"


def test_the_refusal_names_the_recording_and_what_is_wrong_with_it(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The same shape as a checksum refusal: which file, what about it.

    Asserted on the header and not on the participant, because `sub-001` names a directory the
    reader would have to be told apart from the file it actually could not parse.
    """
    manifest, root, _ = copy_on_disk
    features([str(manifest), str(root), "--output", str(tmp_path / "written")])
    said = capsys.readouterr().out
    assert "sub-001/eeg/sub-001_task-arithmetic_eeg.vhdr" in said
    assert "the header declares no NumberOfChannels" in said
    assert "Traceback" not in said


def test_an_unreadable_recording_is_not_reported_as_an_unreportable_run(
    copy_on_disk: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> None:
    """`2` and not `1`: the two exit codes answer different questions, and a reader acts on them.

    `EXIT_NOT_REPORTABLE` says *this run could not state what it was asked to state*, which is a
    fault of the run. This is unusable input, which is a fault of the file and is fixed elsewhere.
    """
    manifest, root, _ = copy_on_disk
    exit_code = features([str(manifest), str(root), "--output", str(tmp_path / "written")])
    assert exit_code != features_command.EXIT_NOT_REPORTABLE


def test_both_places_that_read_samples_refuse_rather_than_raise() -> None:
    """The reason `#155` is not closed by one `except`, pinned where a later edit would undo it.

    Samples are read lazily, so a recording reaches the reader at **two** moments: the first
    participant at `next(walking)`, and every later one as `write_both` pulls the rows. Catching
    only the first leaves a dataset whose first recording happens to read ending in the same
    traceback at its fifth.

    Asserted over the source because the behavioural test cannot be written here: the second
    moment needs a dataset whose first recording **reads and reports**, and no fixture in this
    repository builds a readable `DS-003` recording — every test of the pipeline above the reader
    builds its `FeatureTable` objects directly. Reported rather than faked: a test that patched the
    walk would assert the mock and not the command.
    """
    source = inspect.getsource(features_command.main)
    assert source.count("except SamplesError") == 2, (
        "one of the two places samples are read no longer refuses; a verified recording that "
        "cannot be read is back to ending in a traceback (#155)"
    )
