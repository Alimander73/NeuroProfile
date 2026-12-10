"""What is registered, and what is honestly not known about it.

Story #32 of PRD-001, requirement `RF-11`, part of criterion `CA-8`.

Every registry here is built in `tmp_path`. Two tests read real repository content, and both are
controls rather than expectations about a dataset: `data/manifests/` must be readable, and
`_template.yaml` must never appear as a registered dataset. Criterion `CA-6` holds - no real
dataset is present for this suite to lean on, and the registry saying `ABSENT` is what that looks
like from here.
"""

from __future__ import annotations

import datetime as dt
import hashlib
from pathlib import Path
from typing import Any

import pytest
import yaml

from neuroprofile.data.registry import (
    Presence,
    Registry,
    RegistryError,
    Verification,
    read_registry,
)

REPO = Path(__file__).resolve().parents[1]


def manifest_document(identifier: str, files: list[tuple[str, bytes]]) -> dict[str, Any]:
    """A manifest whose digests are **computed** from the bytes, never pasted."""
    entries = [
        {
            "path": path,
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
        }
        for path, payload in files
    ]
    return {
        "id": identifier,
        "name": f"a dataset called {identifier}",
        "datasheet": f"docs/science/datasets/{identifier}.md",
        "source": {
            "provider": "OpenNeuro",
            "url": f"https://openneuro.org/datasets/{identifier.lower()}",
            "doi": f"10.0000/fixture.{identifier.lower()}.v1",
            "version": "v1.1.0",
            "retrieved": dt.date(2026, 12, 10),
        },
        "licence": {
            "spdx": "CC0-1.0",
            "terms_url": "https://openneuro.org/",
            "terms_read": dt.date(2026, 12, 8),
            "redistribution_permitted": True,
            "notes": "",
        },
        "selection": {
            "reason": "a fixture",
            "approved_by": "owner",
            "approved": "",
            "participants": ["sub-001"],
            "sessions": [],
        },
        "files": entries,
        "integrity": {
            "hashed": "",
            "tool": "python -m neuroprofile.data.checksums",
            "total_bytes": sum(len(payload) for _, payload in files),
        },
    }


def register(
    repo: Path,
    identifier: str,
    files: list[tuple[str, bytes]],
    *,
    on_disk: bool = False,
    datasheet: bool = True,
    corrupt: bool = False,
    doi: bool = True,
) -> Path:
    """Write a manifest, its datasheet, and optionally the bytes it declares."""
    manifests = repo / "data" / "manifests"
    manifests.mkdir(parents=True, exist_ok=True)
    document = manifest_document(identifier, files)
    if not doi:
        document["source"]["doi"] = ""
    path = manifests / f"{identifier}.yaml"
    path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")

    if datasheet:
        sheet = repo / "docs" / "science" / "datasets" / f"{identifier}.md"
        sheet.parent.mkdir(parents=True, exist_ok=True)
        sheet.write_text(f"# {identifier}\n", encoding="utf-8")

    if on_disk:
        root = repo / "data" / "raw" / identifier
        for relative, payload in files:
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"x" * len(payload) if corrupt else payload)
    return path


def template(repo: Path) -> Path:
    """Copy the repository's real template into the fixture, where it must be ignored."""
    manifests = repo / "data" / "manifests"
    manifests.mkdir(parents=True, exist_ok=True)
    path = manifests / "_template.yaml"
    path.write_text(
        (REPO / "data" / "manifests" / "_template.yaml").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    return path


# --- the story's own fixture ---------------------------------------------------------------


@pytest.fixture
def two_datasets(tmp_path: Path) -> Registry:
    """One dataset whose files are on disk and one whose files are not, plus the template."""
    register(tmp_path, "DS-001", [("a.vhdr", b"first"), ("b.vhdr", b"second")], on_disk=True)
    register(tmp_path, "DS-003", [("c.vhdr", b"third")], on_disk=False)
    template(tmp_path)
    return read_registry(tmp_path)


def test_both_datasets_are_listed(two_datasets: Registry) -> None:
    assert two_datasets.identifiers == ("DS-001", "DS-003")
    assert len(two_datasets) == 2


def test_the_template_is_not_a_dataset(two_datasets: Registry) -> None:
    """A fixed shape with `YYYY-MM-DD` and empty digests in it was never acquired from anywhere."""
    assert "_template.yaml" not in two_datasets.identifiers
    assert all("_template" not in path.manifest_path.name for path in two_datasets)


def test_presence_differs_between_the_two(two_datasets: Registry) -> None:
    assert two_datasets["DS-001"].presence is Presence.PRESENT
    assert two_datasets["DS-003"].presence is Presence.ABSENT


def test_neither_is_verified_until_somebody_asks(two_datasets: Registry) -> None:
    """Verifying `DS-003` means hashing 1.92 GB. Listing the registry must never do it silently."""
    assert two_datasets["DS-001"].verification is Verification.NOT_CHECKED
    assert two_datasets["DS-001"].report is None


def test_nobody_looked_and_the_data_is_wrong_are_reported_differently(tmp_path: Path) -> None:
    """The distinction the whole field exists for, exercised rather than asserted on the enum.

    Comparing the two members directly is provable without running anything - mypy says so, and
    it said the same thing in story #28. What is worth asserting is that two different situations
    produce two different verdicts.
    """
    register(tmp_path, "DS-001", [("a.vhdr", b"first")], on_disk=False)
    register(tmp_path, "DS-002", [("b.vhdr", b"second")], on_disk=True, corrupt=True)
    found = read_registry(tmp_path, verify_digests=True)
    nobody_looked = found["DS-001"].verification
    data_is_wrong = found["DS-002"].verification
    assert nobody_looked is not data_is_wrong
    assert nobody_looked is Verification.NOT_CHECKED
    assert data_is_wrong is Verification.FAILED


def test_verification_states_differ_once_asked(tmp_path: Path) -> None:
    register(tmp_path, "DS-001", [("a.vhdr", b"first")], on_disk=True)
    register(tmp_path, "DS-002", [("b.vhdr", b"second")], on_disk=True, corrupt=True)
    register(tmp_path, "DS-003", [("c.vhdr", b"third")], on_disk=False)
    found = read_registry(tmp_path, verify_digests=True)
    assert found["DS-001"].verification is Verification.PASSED
    assert found["DS-002"].verification is Verification.FAILED
    assert found["DS-003"].verification is Verification.NOT_CHECKED, (
        "absent is not failed: there was nothing to hash"
    )


def test_a_failed_verification_carries_the_report_that_failed(tmp_path: Path) -> None:
    register(tmp_path, "DS-002", [("b.vhdr", b"second")], on_disk=True, corrupt=True)
    entry = read_registry(tmp_path, verify_digests=True)["DS-002"]
    assert entry.report is not None
    assert entry.report.ok is False
    assert len(entry.report.failures) == 1


# --- what an entry answers ------------------------------------------------------------------


def test_an_entry_answers_which_bytes_produced_this_number(tmp_path: Path) -> None:
    """Requirement `RF-11`, item by item."""
    register(tmp_path, "DS-003", [("c.vhdr", b"third")], on_disk=True)
    entry = read_registry(tmp_path)["DS-003"]
    assert entry.id == "DS-003"
    assert entry.version == "v1.1.0"
    assert entry.manifest_path.as_posix() == "data/manifests/DS-003.yaml"
    assert entry.datasheet is not None and entry.datasheet.name == "DS-003.md"
    assert entry.licence == "CC0-1.0"
    assert entry.total_bytes == 5
    assert entry.manifest is not None and len(entry.manifest.files) == 1


def test_an_unapproved_selection_reports_no_approval_date(tmp_path: Path) -> None:
    """`ADR-0003` point 5's approval has been given for no dataset, and the registry says so."""
    register(tmp_path, "DS-003", [("c.vhdr", b"third")])
    assert read_registry(tmp_path)["DS-003"].approved is None


def test_an_incomplete_copy_is_neither_absent_nor_present(tmp_path: Path) -> None:
    repo = tmp_path
    register(repo, "DS-001", [("a.vhdr", b"first"), ("b.vhdr", b"second")], on_disk=True)
    (repo / "data" / "raw" / "DS-001" / "b.vhdr").unlink()
    entry = read_registry(repo)["DS-001"]
    assert entry.presence is Presence.INCOMPLETE
    assert (entry.files_found, entry.files_declared) == (1, 2)


def test_an_incomplete_copy_is_not_verified_even_when_asked(tmp_path: Path) -> None:
    """Hashing what is there would produce a report that passes on a dataset that is not whole."""
    register(tmp_path, "DS-001", [("a.vhdr", b"first"), ("b.vhdr", b"x")], on_disk=True)
    (tmp_path / "data" / "raw" / "DS-001" / "b.vhdr").unlink()
    entry = read_registry(tmp_path, verify_digests=True)["DS-001"]
    assert entry.verification is Verification.NOT_CHECKED
    assert entry.presence is Presence.INCOMPLETE


def test_a_missing_datasheet_is_reported_on_the_entry(tmp_path: Path) -> None:
    """`ADR-0003` point 5: a dataset is entered only after its datasheet exists."""
    register(tmp_path, "DS-003", [("c.vhdr", b"third")], datasheet=False)
    entry = read_registry(tmp_path)["DS-003"]
    assert entry.is_readable
    assert any("datasheet" in problem for problem in entry.problems)


def test_the_doi_is_what_makes_the_version_citable(tmp_path: Path) -> None:
    """Requirement `RF-1`'s DatasetDOI, which the manifest shape carried no field for until
    2026-12-10. `source.version` says `v1.1.0`; only the DOI says it citably."""
    register(tmp_path, "DS-003", [("c.vhdr", b"third")])
    entry = read_registry(tmp_path)["DS-003"]
    assert entry.doi == "10.0000/fixture.ds-003.v1"
    assert entry.problems == ()


def test_a_dataset_with_no_doi_is_registered_and_reported(tmp_path: Path) -> None:
    """Reported, not refused: a provider that mints no DOI is not a reason to refuse a dataset."""
    register(tmp_path, "DS-003", [("c.vhdr", b"third")], doi=False)
    entry = read_registry(tmp_path)["DS-003"]
    assert entry.is_readable
    assert entry.doi is None
    assert any("declares no DOI" in problem for problem in entry.problems)
    assert "no DOI" in entry.line()


def test_the_line_says_what_is_known_without_rounding_it_up(tmp_path: Path) -> None:
    register(tmp_path, "DS-003", [("c.vhdr", b"third")])
    line = read_registry(tmp_path)["DS-003"].line()
    assert "DS-003 v1.1.0 <10.0000/fixture.ds-003.v1> [CC0-1.0]" in line
    assert "absent" in line
    assert "0/1 file(s)" in line
    assert "verification not checked" in line


# --- an unreadable manifest is listed, never skipped -----------------------------------------


def test_a_manifest_that_cannot_be_read_is_still_listed(tmp_path: Path) -> None:
    """Skipping it would make "what is registered?" answer wrongly instead of loudly."""
    manifests = tmp_path / "data" / "manifests"
    manifests.mkdir(parents=True)
    (manifests / "DS-009.yaml").write_text("id: not a dataset id\n", encoding="utf-8")
    found = read_registry(tmp_path)
    assert len(found) == 1
    entry = found["DS-009.yaml"]
    assert entry.is_readable is False
    assert entry.manifest is None
    assert entry.problems != ()
    assert found.unreadable == (entry,)
    assert found.readable == ()


def test_an_unreadable_manifest_says_so_on_its_line(tmp_path: Path) -> None:
    manifests = tmp_path / "data" / "manifests"
    manifests.mkdir(parents=True)
    (manifests / "DS-009.yaml").write_text("{}\n", encoding="utf-8")
    assert "unreadable manifest" in read_registry(tmp_path)["DS-009.yaml"].line()


def test_one_unreadable_manifest_does_not_hide_the_others(tmp_path: Path) -> None:
    register(tmp_path, "DS-003", [("c.vhdr", b"third")])
    (tmp_path / "data" / "manifests" / "DS-009.yaml").write_text("{}\n", encoding="utf-8")
    found = read_registry(tmp_path)
    assert len(found) == 2
    assert len(found.readable) == 1 and len(found.unreadable) == 1


# --- what the registry refuses ----------------------------------------------------------------


def test_two_manifests_declaring_the_same_dataset_are_refused(tmp_path: Path) -> None:
    register(tmp_path, "DS-003", [("c.vhdr", b"third")])
    duplicate = tmp_path / "data" / "manifests" / "DS-003-copy.yaml"
    duplicate.write_text(
        (tmp_path / "data" / "manifests" / "DS-003.yaml").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    with pytest.raises(RegistryError, match="cannot be ambiguous"):
        read_registry(tmp_path)


def test_a_missing_manifest_directory_is_refused(tmp_path: Path) -> None:
    """The registry holds no state of its own, so without the directory there is nothing to read."""
    with pytest.raises(RegistryError, match="holds no state of its own"):
        read_registry(tmp_path)


def test_an_empty_directory_registers_nothing_and_says_so(tmp_path: Path) -> None:
    (tmp_path / "data" / "manifests").mkdir(parents=True)
    found = read_registry(tmp_path)
    assert len(found) == 0
    assert "nothing is registered" in found.summary()


def test_asking_for_a_dataset_that_is_not_registered_lists_what_is(tmp_path: Path) -> None:
    register(tmp_path, "DS-003", [("c.vhdr", b"third")])
    with pytest.raises(KeyError, match=r"DS-001 is not registered.*DS-003"):
        read_registry(tmp_path)["DS-001"]


def test_a_file_that_is_not_a_manifest_is_ignored(tmp_path: Path) -> None:
    register(tmp_path, "DS-003", [("c.vhdr", b"third")])
    (tmp_path / "data" / "manifests" / "README.md").write_text("notes\n", encoding="utf-8")
    assert read_registry(tmp_path).identifiers == ("DS-003",)


# --- the registry derives, and holds nothing ---------------------------------------------------


def test_the_registry_follows_the_manifests_with_no_cache_to_go_stale(tmp_path: Path) -> None:
    """A registry that can disagree with the manifests is a worse version of having no registry."""
    register(tmp_path, "DS-003", [("c.vhdr", b"third")])
    assert read_registry(tmp_path).identifiers == ("DS-003",)
    (tmp_path / "data" / "manifests" / "DS-003.yaml").unlink()
    assert read_registry(tmp_path).identifiers == ()


def test_the_bytes_are_looked_for_where_story_28_settled(tmp_path: Path) -> None:
    """`data/raw/<DS-NNN>`: the identifiers are never reused, provider accessions can change."""
    register(tmp_path, "DS-003", [("c.vhdr", b"third")], on_disk=True)
    entry = read_registry(tmp_path)["DS-003"]
    assert entry.root == tmp_path / "data" / "raw" / "DS-003"


def test_a_root_can_be_pointed_elsewhere(tmp_path: Path) -> None:
    register(tmp_path, "DS-003", [("c.vhdr", b"third")])
    elsewhere = tmp_path / "scratch"
    (elsewhere).mkdir()
    (elsewhere / "c.vhdr").write_bytes(b"third")
    found = read_registry(tmp_path, roots={"DS-003": elsewhere}, verify_digests=True)
    assert found["DS-003"].presence is Presence.PRESENT
    assert found["DS-003"].verification is Verification.PASSED


# --- against the real repository, as controls --------------------------------------------------


def test_this_repository_has_a_readable_registry() -> None:
    read_registry(REPO)


def test_this_repository_never_registers_the_template() -> None:
    """Holds after story #33 adds a real manifest, which is why it is phrased this way."""
    identifiers = read_registry(REPO).identifiers
    assert "_template.yaml" not in identifiers
    assert all(not name.startswith("_") for name in identifiers)


def test_listing_this_repository_never_hashes_what_is_on_disk() -> None:
    """The property that replaced "nothing is present", and the one that actually matters.

    Until 2026-12-10 this asserted `read_registry(REPO).present == ()` — true only while nothing
    had been downloaded, and wrong the moment story `#33` succeeded. The dataset is allowed to be
    here; what must never happen is that *listing* it quietly hashes 379 MiB.

    So this asserts `NOT_CHECKED` for every entry, whatever its presence, which is now a claim
    with real data behind it rather than a vacuous one over an empty directory.
    """
    found = read_registry(REPO)
    assert all(entry.verification is Verification.NOT_CHECKED for entry in found)
    assert all(entry.report is None for entry in found)
