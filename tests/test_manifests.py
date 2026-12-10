"""A manifest that does not say what ADR-0003 requires is refused, and every refusal is exercised.

Story #27 of PRD-001, requirements `RF-1`, `RF-2` and `RF-3`.

Every test here builds its document in memory. Nothing reads a dataset, nothing reaches the
network, and the single test that touches the filesystem writes into `tmp_path` — criterion `CA-6`
is a property of this file, not a mock.

One test reads real repository content: `data/manifests/_template.yaml` must be **refused**. That is
the positive control the rest of the file needs. The template is a shape with `YYYY-MM-DD` and empty
digests in it, so a loader that accepted it would be accepting a manifest that verifies nothing, and
every "is refused" test below would be asserting over a checker that refuses nothing.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

import pytest
import yaml

from neuroprofile.data.manifests import (
    ManifestError,
    citation_problems,
    datasheet_problems,
    load_manifest,
    parse_manifest,
)

REPO = Path(__file__).resolve().parents[1]
TEMPLATE = REPO / "data" / "manifests" / "_template.yaml"

DIGEST_A = "a" * 64
DIGEST_B = "b" * 64


def document() -> dict[str, Any]:
    """A manifest that passes, in the state every manifest in this repository is in today.

    `selection.approved` is empty: ADR-0003 point 5's approval has not been given for any dataset,
    so the valid case is the unapproved one and the approved case is the variant.
    """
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
            "reason": "the released participants, enumerated; sub-002 and sub-017 were excluded "
            "by the providers",
            "approved_by": "owner",
            "approved": "",
            "participants": ["sub-001", "sub-003"],
            "sessions": [],
        },
        "files": [
            {
                "path": "sub-001/eeg/sub-001_task-arithmetic_eeg.vhdr",
                "bytes": 10,
                "sha256": DIGEST_A,
            },
            {
                "path": "sub-003/eeg/sub-003_task-arithmetic_eeg.vhdr",
                "bytes": 32,
                "sha256": DIGEST_B,
            },
        ],
        "integrity": {
            "hashed": "",
            "tool": "python -m neuroprofile.data.checksums",
            "total_bytes": 42,
        },
    }


def parse(doc: dict[str, Any]) -> Any:
    return parse_manifest(yaml.safe_dump(doc, sort_keys=False), source="<test>")


def refused(doc: dict[str, Any]) -> tuple[str, ...]:
    """The problems a refused document produces. Fails the test if it is accepted."""
    with pytest.raises(ManifestError) as raised:
        parse(doc)
    return raised.value.problems


def mentioning(problems: tuple[str, ...], needle: str) -> bool:
    return any(needle in problem for problem in problems)


# --- the control: the template is not a manifest -------------------------------------------


def test_the_template_exists_where_adr_0003_says_it_does() -> None:
    """Guards the control below from passing because the file moved."""
    assert TEMPLATE.is_file(), f"{TEMPLATE} is missing; ADR-0003 point 1 fixes the shape there"


def test_the_template_is_refused_because_it_is_a_shape_and_not_a_manifest() -> None:
    with pytest.raises(ManifestError) as raised:
        load_manifest(TEMPLATE)
    problems = raised.value.problems
    assert mentioning(problems, "id:"), problems
    assert mentioning(problems, "sha256"), problems


# --- the valid case ------------------------------------------------------------------------


def test_a_valid_manifest_loads_with_its_values_parsed() -> None:
    manifest = parse(document())
    assert manifest.id == "DS-003"
    assert manifest.source.version == "v1.1.0"
    assert manifest.source.retrieved == dt.date(2026, 12, 10)
    assert manifest.licence.spdx == "CC0-1.0"
    assert manifest.licence.terms_read == dt.date(2026, 12, 8)
    assert manifest.selection.participants == ("sub-001", "sub-003")
    assert manifest.selection.sessions == ()
    assert [entry.size_bytes for entry in manifest.files] == [10, 32]
    assert manifest.integrity.total_bytes == 42
    assert manifest.datasheet.as_posix().startswith("docs/science/datasets/")


def test_an_unapproved_manifest_loads_and_says_it_is_unapproved() -> None:
    """The state of every manifest in this repository: ADR-0003 point 5 is a separate decision."""
    assert parse(document()).is_approved is False


def test_an_approved_manifest_says_so_with_its_date() -> None:
    doc = document()
    doc["selection"]["approved"] = dt.date(2026, 12, 11)
    manifest = parse(doc)
    assert manifest.is_approved is True
    assert manifest.selection.approved == dt.date(2026, 12, 11)


def test_a_quoted_iso_date_is_accepted_like_an_unquoted_one() -> None:
    doc = document()
    doc["source"]["retrieved"] = "2026-12-10"
    assert parse(doc).source.retrieved == dt.date(2026, 12, 10)


# --- requirement RF-2: the subset is enumerated, never "all" -------------------------------


def test_participants_as_all_is_refused() -> None:
    doc = document()
    doc["selection"]["participants"] = "all"
    assert mentioning(refused(doc), "never 'all'")


def test_participants_as_a_count_is_refused() -> None:
    doc = document()
    doc["selection"]["participants"] = 18
    assert mentioning(refused(doc), "is a count, not a list")


def test_an_empty_participant_list_is_refused() -> None:
    doc = document()
    doc["selection"]["participants"] = []
    assert mentioning(refused(doc), "no subset is declared")


def test_a_repeated_participant_is_refused() -> None:
    doc = document()
    doc["selection"]["participants"] = ["sub-001", "sub-001"]
    assert mentioning(refused(doc), "repeated identifiers")


# --- requirement RF-3: path, size and digest, each of them --------------------------------


def test_an_empty_digest_is_refused() -> None:
    doc = document()
    doc["files"][0]["sha256"] = ""
    assert mentioning(refused(doc), "64 lowercase hex")


def test_an_uppercase_digest_is_refused() -> None:
    """Uppercase hex is the same digest and a different string; one spelling or comparisons rot."""
    doc = document()
    doc["files"][0]["sha256"] = "A" * 64
    assert mentioning(refused(doc), "64 lowercase hex")


def test_a_truncated_digest_is_refused() -> None:
    doc = document()
    doc["files"][0]["sha256"] = "abc123"
    assert mentioning(refused(doc), "64 lowercase hex")


def test_a_negative_size_is_refused() -> None:
    doc = document()
    doc["files"][0]["bytes"] = -1
    assert mentioning(refused(doc), "non-negative integer")


def test_an_empty_file_list_is_refused() -> None:
    doc = document()
    doc["files"] = []
    assert mentioning(refused(doc), "verifies nothing")


def test_an_absolute_file_path_is_refused() -> None:
    doc = document()
    doc["files"][0]["path"] = "/var/data/sub-001.vhdr"
    assert mentioning(refused(doc), "is absolute")


def test_a_windows_absolute_file_path_is_refused() -> None:
    doc = document()
    doc["files"][0]["path"] = "C:/data/sub-001.vhdr"
    assert mentioning(refused(doc), "is absolute")


def test_a_backslash_path_is_refused_because_a_manifest_is_read_on_both_platforms() -> None:
    doc = document()
    doc["files"][0]["path"] = "sub-001\\eeg\\sub-001_eeg.vhdr"
    assert mentioning(refused(doc), "posix")


def test_a_path_that_climbs_out_is_refused() -> None:
    doc = document()
    doc["files"][0]["path"] = "../../etc/passwd"
    assert mentioning(refused(doc), "climbs out")


def test_a_duplicate_file_path_is_refused() -> None:
    doc = document()
    doc["files"][1]["path"] = doc["files"][0]["path"]
    assert mentioning(refused(doc), "listed more than once")


# --- the shape itself ----------------------------------------------------------------------


def test_a_misspelled_top_level_key_is_refused_rather_than_ignored() -> None:
    """`license` for `licence` would otherwise lose the licence in silence."""
    doc = document()
    doc["license"] = doc.pop("licence")
    problems = refused(doc)
    assert mentioning(problems, "unknown top-level key 'license'")
    assert mentioning(problems, "licence: the section is missing")


def test_a_misspelled_key_inside_a_section_is_refused() -> None:
    doc = document()
    doc["source"]["uri"] = doc["source"].pop("url")
    problems = refused(doc)
    assert mentioning(problems, "unknown key source.'uri'")
    assert mentioning(problems, "source.url: required")


def test_an_unknown_key_in_a_file_entry_is_refused() -> None:
    doc = document()
    doc["files"][0]["md5"] = "0" * 32
    assert mentioning(refused(doc), "unknown key 'md5'")


def test_a_malformed_identifier_is_refused() -> None:
    doc = document()
    doc["id"] = "DS-3"
    assert mentioning(refused(doc), "not of the form DS-NNN")


def test_a_missing_licence_date_is_refused() -> None:
    doc = document()
    doc["licence"]["terms_read"] = ""
    assert mentioning(refused(doc), "licence.terms_read: required")


def test_the_template_placeholder_date_is_refused() -> None:
    doc = document()
    doc["licence"]["terms_read"] = "YYYY-MM-DD"
    assert mentioning(refused(doc), "is not an ISO-8601 date")


def test_a_timestamp_where_a_date_belongs_is_refused() -> None:
    doc = document()
    doc["source"]["retrieved"] = dt.datetime(2026, 12, 10, 8, 30)  # noqa: DTZ001 - the point
    assert mentioning(refused(doc), "found a timestamp")


def test_redistribution_absent_is_refused_because_absent_is_not_false() -> None:
    doc = document()
    del doc["licence"]["redistribution_permitted"]
    assert mentioning(refused(doc), "Absent is not false")


def test_a_document_that_is_not_yaml_is_refused() -> None:
    with pytest.raises(ManifestError) as raised:
        parse_manifest("id: [unclosed\n", source="<test>")
    assert mentioning(raised.value.problems, "not valid YAML")


def test_an_empty_document_is_refused() -> None:
    with pytest.raises(ManifestError) as raised:
        parse_manifest("", source="<test>")
    assert mentioning(raised.value.problems, "it is empty")


def test_a_document_that_is_not_a_mapping_is_refused() -> None:
    with pytest.raises(ManifestError) as raised:
        parse_manifest("- one\n- two\n", source="<test>")
    assert mentioning(raised.value.problems, "not a mapping")


# --- the cross-check: one number stated twice has to agree ---------------------------------


def test_total_bytes_must_agree_with_the_file_list() -> None:
    doc = document()
    doc["integrity"]["total_bytes"] = 999
    assert mentioning(refused(doc), "the file list sums to 42")


# --- every problem, not the first ----------------------------------------------------------


def test_every_problem_is_reported_and_not_only_the_first() -> None:
    """A loader that stops at one defect turns a few hundred file entries into a guessing loop."""
    doc = document()
    doc["id"] = "nonsense"
    doc["selection"]["participants"] = "all"
    doc["files"][0]["sha256"] = ""
    problems = refused(doc)
    assert len(problems) >= 3, problems
    assert mentioning(problems, "DS-NNN")
    assert mentioning(problems, "never 'all'")
    assert mentioning(problems, "64 lowercase hex")


def test_the_error_message_names_the_source() -> None:
    doc = document()
    doc["id"] = "nonsense"
    with pytest.raises(ManifestError, match="my-manifest.yaml"):
        parse_manifest(yaml.safe_dump(doc), source="my-manifest.yaml")


# --- the one filesystem touch, and ADR-0003 point 5 ----------------------------------------


def test_load_manifest_reads_a_file_from_disk(tmp_path: Path) -> None:
    path = tmp_path / "DS-003-arithmetic-8-level.yaml"
    path.write_text(yaml.safe_dump(document(), sort_keys=False), encoding="utf-8")
    assert load_manifest(path).id == "DS-003"


def test_a_manifest_naming_a_datasheet_that_does_not_exist_is_reported(tmp_path: Path) -> None:
    """ADR-0003 point 5: a dataset is entered only after its datasheet exists."""
    problems = datasheet_problems(parse(document()), tmp_path)
    assert len(problems) == 1
    assert "does not exist" in problems[0]


def test_a_manifest_naming_a_datasheet_that_exists_reports_nothing(tmp_path: Path) -> None:
    sheet = tmp_path / "docs" / "science" / "datasets" / "DS-003-arithmetic-8-level.md"
    sheet.parent.mkdir(parents=True)
    sheet.write_text("# DS-003\n", encoding="utf-8")
    assert datasheet_problems(parse(document()), tmp_path) == []


def test_the_real_datasheet_is_where_the_manifest_for_ds003_will_name_it() -> None:
    """The path story #33 will write into the real manifest resolves today."""
    assert datasheet_problems(parse(document()), REPO) == []


# --- source.doi, added 2026-12-10 when RF-1's DatasetDOI had no field to live in ------------


def test_a_doi_is_read_and_stored_bare() -> None:
    assert parse(document()).source.doi == "10.0000/fixture.ds-003.v1"


@pytest.mark.parametrize(
    "written",
    [
        "10.18112/openneuro.ds007262.v1.1.0",
        "doi:10.18112/openneuro.ds007262.v1.1.0",
        "https://doi.org/10.18112/openneuro.ds007262.v1.1.0",
        "http://dx.doi.org/10.18112/openneuro.ds007262.v1.1.0",
        "  10.18112/openneuro.ds007262.v1.1.0  ",
    ],
)
def test_a_doi_is_accepted_as_a_provider_writes_it(written: str) -> None:
    """Parsing a declared format, not coercing a value: the four forms all name one identifier.

    This is not in tension with the repository's rule against coercion. Nothing is guessed and
    nothing unparseable is repaired - an input that is not a DOI in any of these forms is refused
    below, not rewritten into one.
    """
    doc = document()
    doc["source"]["doi"] = written
    assert parse(doc).source.doi == "10.18112/openneuro.ds007262.v1.1.0"


def test_an_empty_doi_means_the_provider_mints_none() -> None:
    doc = document()
    doc["source"]["doi"] = ""
    assert parse(doc).source.doi is None


def test_a_missing_doi_key_is_refused() -> None:
    """The key is required even when the value is empty, so that nobody forgets to look."""
    doc = document()
    del doc["source"]["doi"]
    with pytest.raises(ManifestError, match="source.doi: required"):
        parse(doc)


@pytest.mark.parametrize(
    "written",
    ["10.18112", "openneuro.ds007262", "11.1234/x", "10.12/x", "https://openneuro.org/ds007262"],
)
def test_something_that_is_not_a_doi_is_refused(written: str) -> None:
    """An identifier that does not resolve is worse than none: it reads as a citable version."""
    doc = document()
    doc["source"]["doi"] = written
    with pytest.raises(ManifestError, match="is not a DOI"):
        parse(doc)


def test_a_doi_that_is_not_a_string_is_refused() -> None:
    doc = document()
    doc["source"]["doi"] = 10.18112
    with pytest.raises(ManifestError, match="expected a string"):
        parse(doc)


def test_a_manifest_with_a_doi_has_nothing_to_report_about_citation() -> None:
    assert citation_problems(parse(document())) == []


def test_a_manifest_without_a_doi_reports_what_can_be_cited_instead() -> None:
    doc = document()
    doc["source"]["doi"] = ""
    (problem,) = citation_problems(parse(doc))
    assert "DS-003 declares no DOI" in problem
    assert "https://openneuro.org/datasets/ds007262" in problem
    assert "'v1.1.0'" in problem


def test_the_template_still_carries_the_doi_key() -> None:
    """The template is the shape ADR-0003 point 1 fixes. A field the loader requires and the
    template omits would make the two disagree the moment anyone copied it."""
    assert "doi:" in TEMPLATE.read_text(encoding="utf-8")
