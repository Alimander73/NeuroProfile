"""Verification is a precondition, and both of its failure paths are run before this merges.

Story #28 of PRD-001: requirement `RF-5`, criteria `CA-1` and `CA-2`.

Every digest in this file is **computed in the fixture**, never pasted. A test that pastes the
digest it expects proves that two copies of the same constant agree, which is not the claim.

The one exception is `EMPTY_SHA256`, and it is the opposite of a shortcut: it is the published
`sha256` of zero bytes, so it is a **known-answer test**. Without it, every other test here would
pass against a module that computed some other digest consistently.

Nothing reads a dataset and nothing reaches the network. Every byte is written into `tmp_path`.
"""

from __future__ import annotations

import datetime as dt
import hashlib
from pathlib import Path
from typing import Any

import pytest
import yaml

from neuroprofile.data.checksums import (
    EXIT_FAILED,
    EXIT_OK,
    EXIT_UNUSABLE_MANIFEST,
    Outcome,
    VerificationError,
    default_root,
    digest,
    main,
    require_verified,
    verify,
)
from neuroprofile.data.manifests import parse_manifest

EMPTY_SHA256 = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"

CONTENT = {
    "sub-001/eeg/sub-001_task-arithmetic_eeg.vhdr": b"Brain Vision Data Exchange Header\n",
    "sub-003/eeg/sub-003_task-arithmetic_eeg.vhdr": b"another header, a different length\n" * 3,
}


def written(root: Path, content: dict[str, bytes] | None = None) -> dict[str, bytes]:
    """Write the fixture dataset under `root` and return what was written."""
    files = CONTENT if content is None else content
    for relative, payload in files.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
    return files


def manifest_for(files: dict[str, bytes]) -> Any:
    """A manifest describing exactly those bytes, with digests computed here and not pasted."""
    document = {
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
    return parse_manifest(yaml.safe_dump(document, sort_keys=False), source="<test>")


@pytest.fixture
def dataset(tmp_path: Path) -> tuple[Path, Any, Path]:
    """A verifiable copy: the root it lives under, its manifest, and the manifest on disk."""
    root = tmp_path / "raw"
    files = written(root)
    manifest = manifest_for(files)
    path = tmp_path / "DS-003-arithmetic-8-level.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "id": manifest.id,
                "name": manifest.name,
                "datasheet": manifest.datasheet.as_posix(),
                "source": {
                    "provider": manifest.source.provider,
                    "url": manifest.source.url,
                    "doi": manifest.source.doi or "",
                    "version": manifest.source.version,
                    "retrieved": manifest.source.retrieved,
                },
                "licence": {
                    "spdx": manifest.licence.spdx,
                    "terms_url": manifest.licence.terms_url,
                    "terms_read": manifest.licence.terms_read,
                    "redistribution_permitted": manifest.licence.redistribution_permitted,
                    "notes": manifest.licence.notes,
                },
                "selection": {
                    "reason": manifest.selection.reason,
                    "approved_by": manifest.selection.approved_by,
                    "approved": "",
                    "participants": list(manifest.selection.participants),
                    "sessions": [],
                },
                "files": [
                    {
                        "path": entry.path.as_posix(),
                        "bytes": entry.size_bytes,
                        "sha256": entry.sha256,
                    }
                    for entry in manifest.files
                ],
                "integrity": {
                    "hashed": manifest.integrity.hashed,
                    "tool": manifest.integrity.tool,
                    "total_bytes": manifest.integrity.total_bytes,
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return root, manifest, path


# --- the known-answer control --------------------------------------------------------------


def test_the_digest_of_zero_bytes_is_the_published_one(tmp_path: Path) -> None:
    """Without this, every test below could pass against another digest, computed steadily."""
    empty = tmp_path / "empty"
    empty.touch()
    assert digest(empty) == (EMPTY_SHA256, 0)


def test_a_file_larger_than_the_chunk_is_hashed_whole(tmp_path: Path) -> None:
    """Chunked reading must not change the answer; 202 GB is the reason it is chunked."""
    payload = bytes(range(256)) * 400
    target = tmp_path / "big"
    target.write_bytes(payload)
    expected = hashlib.sha256(payload).hexdigest()
    assert digest(target, chunk_bytes=7) == (expected, len(payload))
    assert digest(target, chunk_bytes=len(payload) * 2) == (expected, len(payload))


def test_a_non_positive_chunk_is_refused(tmp_path: Path) -> None:
    target = tmp_path / "x"
    target.write_bytes(b"x")
    with pytest.raises(ValueError, match="must be positive"):
        digest(target, chunk_bytes=0)


# --- the passing case ----------------------------------------------------------------------


def test_an_untouched_copy_verifies(dataset: tuple[Path, Any, Path]) -> None:
    root, manifest, _ = dataset
    report = verify(manifest, root)
    assert report.ok
    assert [result.outcome for result in report.results] == [Outcome.OK, Outcome.OK]
    assert report.failures == ()


def test_the_report_states_what_it_cost(dataset: tuple[Path, Any, Path]) -> None:
    """Requirement `RNF-5`: the cost is stated, and the bytes are counted rather than taken
    from the metadata of the thing being verified."""
    root, manifest, _ = dataset
    report = verify(manifest, root)
    assert report.bytes_read == sum(len(payload) for payload in CONTENT.values())
    assert report.elapsed_s >= 0.0
    assert "byte(s) read" in report.summary()
    assert "every file matches" in report.summary()


def test_require_verified_returns_the_report_when_everything_matches(
    dataset: tuple[Path, Any, Path],
) -> None:
    root, manifest, _ = dataset
    assert require_verified(manifest, root).ok


# --- criterion CA-1: one byte altered -------------------------------------------------------


def test_one_byte_altered_fails_and_names_the_file(dataset: tuple[Path, Any, Path]) -> None:
    """Criterion `CA-1`. The length is kept identical so the digest is what catches it."""
    root, manifest, _ = dataset
    relative = next(iter(CONTENT))
    original = CONTENT[relative]
    altered = bytes([original[0] ^ 0x01]) + original[1:]
    assert len(altered) == len(original)
    (root / relative).write_bytes(altered)

    report = verify(manifest, root)
    assert not report.ok
    failures = report.failures
    assert len(failures) == 1
    assert failures[0].path == relative
    assert failures[0].outcome is Outcome.DIGEST_DIFFERS
    assert "expected" in failures[0].detail and "computed" in failures[0].detail


def test_require_verified_raises_on_a_corrupt_file(dataset: tuple[Path, Any, Path]) -> None:
    root, manifest, _ = dataset
    relative = next(iter(CONTENT))
    (root / relative).write_bytes(bytes(len(CONTENT[relative])))
    with pytest.raises(VerificationError) as raised:
        require_verified(manifest, root)
    assert raised.value.report.failures[0].outcome is Outcome.DIGEST_DIFFERS


# --- criterion CA-2: missing is not the same problem as corrupt ----------------------------


def test_a_missing_file_fails_distinguishably(dataset: tuple[Path, Any, Path]) -> None:
    """Criterion `CA-2`. An interrupted download and a re-released dataset need different fixes."""
    root, manifest, _ = dataset
    relative = next(iter(CONTENT))
    (root / relative).unlink()

    failures = verify(manifest, root).failures
    assert len(failures) == 1
    assert failures[0].outcome is Outcome.MISSING
    assert "does not exist" in failures[0].detail
    assert failures[0].bytes_read == 0


def test_absence_and_corruption_are_reported_as_different_outcomes(
    dataset: tuple[Path, Any, Path],
) -> None:
    """Criterion `CA-2` as the claim it actually is: the same file, two faults, two verdicts.

    Written as one test over two scenarios rather than as an inequality inside one of them,
    because `outcome is not Outcome.DIGEST_DIFFERS` after asserting `is Outcome.MISSING` is a
    statement a type checker can prove without running anything, which makes it no test at all.
    """
    root, manifest, _ = dataset
    relative = next(iter(CONTENT))
    payload = CONTENT[relative]
    target = root / relative

    target.unlink()
    absent = verify(manifest, root).failures[0].outcome

    target.write_bytes(bytes(len(payload)))
    corrupt = verify(manifest, root).failures[0].outcome

    assert absent != corrupt, "a missing file and a corrupt one report the same thing"
    assert (absent, corrupt) == (Outcome.MISSING, Outcome.DIGEST_DIFFERS)


def test_a_root_that_does_not_exist_reports_every_file_missing(
    dataset: tuple[Path, Any, Path],
) -> None:
    _, manifest, _ = dataset
    report = verify(manifest, Path("nowhere-at-all"))
    assert {result.outcome for result in report.results} == {Outcome.MISSING}


def test_a_directory_where_a_file_belongs_is_missing_not_crashing(
    dataset: tuple[Path, Any, Path],
) -> None:
    """`is_file()` and not `exists()`: a directory of the right name is not the file."""
    root, manifest, _ = dataset
    relative = next(iter(CONTENT))
    (root / relative).unlink()
    (root / relative).mkdir()
    assert verify(manifest, root).failures[0].outcome is Outcome.MISSING


# --- the size check, which is a third outcome and a saving -------------------------------


def test_a_file_of_the_wrong_length_fails_without_being_hashed(
    dataset: tuple[Path, Any, Path],
) -> None:
    """The cheapest honest saving: a file that cannot match is not read."""
    root, manifest, _ = dataset
    relative = next(iter(CONTENT))
    (root / relative).write_bytes(CONTENT[relative] + b"extra")

    failures = verify(manifest, root).failures
    assert failures[0].outcome is Outcome.SIZE_DIFFERS
    assert failures[0].bytes_read == 0, "a file of the wrong size was hashed anyway"
    assert "the manifest says" in failures[0].detail


def test_a_truncated_file_is_a_size_failure_and_not_a_silent_pass(
    dataset: tuple[Path, Any, Path],
) -> None:
    root, manifest, _ = dataset
    relative = next(iter(CONTENT))
    (root / relative).write_bytes(CONTENT[relative][:-1])
    assert verify(manifest, root).failures[0].outcome is Outcome.SIZE_DIFFERS


def test_every_failing_file_is_reported_not_only_the_first(
    dataset: tuple[Path, Any, Path],
) -> None:
    root, manifest, _ = dataset
    first, second = CONTENT
    (root / first).unlink()
    (root / second).write_bytes(bytes(len(CONTENT[second])))
    outcomes = {result.outcome for result in verify(manifest, root).failures}
    assert outcomes == {Outcome.MISSING, Outcome.DIGEST_DIFFERS}


# --- the command, and its exit codes -------------------------------------------------------


def test_the_command_exits_zero_and_prints_a_line_per_file(
    dataset: tuple[Path, Any, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    root, _, path = dataset
    assert main([str(path), "--root", str(root)]) == EXIT_OK
    out = capsys.readouterr().out
    for relative in CONTENT:
        assert relative in out


def test_the_command_exits_non_zero_and_names_the_file_on_stderr(
    dataset: tuple[Path, Any, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    """Criterion `CA-1`'s other half: the exit code, which is what stops a pipeline."""
    root, _, path = dataset
    relative = next(iter(CONTENT))
    (root / relative).write_bytes(bytes(len(CONTENT[relative])))
    assert main([str(path), "--root", str(root)]) == EXIT_FAILED
    assert relative in capsys.readouterr().err


def test_the_command_refuses_an_unusable_manifest_with_its_own_exit_code(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Nothing to verify is not the same as having verified something and failed."""
    path = tmp_path / "broken.yaml"
    path.write_text("id: nonsense\n", encoding="utf-8")
    assert main([str(path)]) == EXIT_UNUSABLE_MANIFEST
    assert "not a usable manifest" in capsys.readouterr().err


def test_the_command_refuses_a_manifest_that_is_not_there(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([str(tmp_path / "absent.yaml")]) == EXIT_UNUSABLE_MANIFEST
    assert capsys.readouterr().err


def test_the_default_root_is_one_directory_per_dataset_identifier() -> None:
    """A flat data/raw/ would collide the moment two datasets both have a `sub-001`."""
    assert default_root("DS-003") == Path("data") / "raw" / "DS-003"
    assert default_root("DS-003") != default_root("DS-001")
