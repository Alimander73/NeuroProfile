"""`RF-6`, `RF-15` and `RF-16` of `PRD-005`: the table is read, and refused when it cannot be
trusted. Story `#200` of epic `#198`.

`CA-9`: everything here runs on the synthetic participant `conftest.py` builds, with no network
and with `data/raw/` absent, and **no test asserts the value of a figure**. A figure computed on a
generated signal is a figure about a generated signal.

Every refusal is **seen to fail**: the table is written properly first, read once to prove the
reader works, and then broken one way at a time. A checker that refuses everything is not a check
either, which is why the first test here is the one where nothing is wrong.
"""

from __future__ import annotations

import csv
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest
import yaml

from neuroprofile.data.checksums import digest
from neuroprofile.data.events import BASELINE, DS003_DIFFICULTY
from neuroprofile.data.feature_table import declared_in, rows_of, verify
from neuroprofile.data.tables import Digest, digests_for
from neuroprofile.domain.features_command import main as features
from neuroprofile.models.labels import LABEL_COLUMN, LabelError, band_of, label_space_of
from neuroprofile.refusal import RefusalError

EXIT_OK = 0

LABEL_SENTENCE = "{band} (difficulty_range, DS-003's own column; Q-002's label)"
"""The shape `provenance.py` composes the label cell in, repeated here **only** to build broken
rows by hand. The tests that read a real table never use it."""


@pytest.fixture
def written(readable_dataset: tuple[Path, Path, int], tmp_path: Path) -> Path:
    """One real table, written by `PRD-004`'s own command, with its caveats and its digests."""
    manifest, root, _ = readable_dataset
    output = tmp_path / "processed"
    output.mkdir()
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_OK
    return output / "DS-003-features.csv"


def rewrite(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def rows_by_hand(table: Path, rows: Sequence[Mapping[str, str]]) -> None:
    """Replace a table's rows, keeping its header, without touching its digests."""
    with table.open(encoding="utf-8", newline="") as handle:
        columns = csv.DictReader(handle).fieldnames
    assert columns is not None
    with table.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def reseal(table: Path) -> None:
    """Recompute the digests of every file the document names, so the table verifies again.

    Used only to build a table that is **internally consistent and still wrong**. It writes the
    document with `tables`' own `Digest`, so the shape cannot drift from the writer's.
    """
    manifest = digests_for(table)
    document = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    entries = []
    for entry in document["files"]:
        found, read = digest(table.with_name(str(entry["path"])))
        entries.append(Digest(path=str(entry["path"]), bytes=read, sha256=found).declared())
    document["files"] = entries
    document["integrity"]["total_bytes"] = sum(int(str(entry["bytes"])) for entry in entries)
    rewrite(manifest, yaml.safe_dump(document, sort_keys=False, allow_unicode=True))


# --- nothing is wrong ---------------------------------------------------------------------


def test_a_table_its_digests_describe_is_read(written: Path) -> None:
    verified, rows = rows_of(written)
    assert verified.table == written
    assert {entry.path for entry in verified.files} == {
        "DS-003-features.csv",
        "DS-003-features-caveats.csv",
    }
    assert verified.bytes_verified > 0
    first = next(iter(rows))
    assert LABEL_COLUMN in first


def test_the_label_space_of_a_real_table_is_the_declared_bands_at_most(written: Path) -> None:
    """`RF-6` over a table this repository actually wrote."""
    _, rows = rows_of(written)
    space = label_space_of(rows)
    assert 0 < space.classes <= DS003_DIFFICULTY.task_bands
    assert BASELINE not in space.labels
    assert space.rows > 0


# --- RF-15: the digest is checked before anything is read -----------------------------------


def test_one_changed_byte_in_the_table_is_refused(written: Path) -> None:
    text = written.read_text(encoding="utf-8")
    rewrite(written, text.replace("channel", "chanell", 1))
    with pytest.raises(RefusalError, match="is not the file"):
        verify(written)


def test_one_changed_byte_in_the_caveats_is_refused(written: Path) -> None:
    """**Every** file the document names, not only the table.

    The caveats are what `RF-11` has to carry to the result, so verifying the numbers and leaving
    what they may not claim unchecked would check the half that matters less.
    """
    caveats = written.with_name("DS-003-features-caveats.csv")
    rewrite(caveats, caveats.read_text(encoding="utf-8") + "\n")
    with pytest.raises(RefusalError, match="DS-003-features-caveats.csv is not the file"):
        verify(written)


def test_nothing_is_read_when_the_digest_does_not_match(written: Path) -> None:
    """`rows_of` verifies eagerly: a caller cannot consume half a table and then be told."""
    rewrite(written, written.read_text(encoding="utf-8").replace("channel", "chanell", 1))
    with pytest.raises(RefusalError):
        rows_of(written)


def test_a_table_with_no_digests_beside_it_is_refused(written: Path) -> None:
    digests_for(written).unlink()
    with pytest.raises(RefusalError, match="no digests beside the table"):
        verify(written)


def test_a_digests_document_naming_another_table_is_refused(written: Path) -> None:
    manifest = digests_for(written)
    document = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    for entry in document["files"]:
        entry["path"] = entry["path"].replace("DS-003", "DS-999")
    rewrite(manifest, yaml.safe_dump(document, sort_keys=False))
    with pytest.raises(RefusalError, match="does not name DS-003-features.csv"):
        verify(written)


def test_a_file_the_document_names_and_disk_does_not_have_is_refused(written: Path) -> None:
    written.with_name("DS-003-features-caveats.csv").unlink()
    with pytest.raises(RefusalError, match="which is not beside the table"):
        verify(written)


def test_digests_that_are_not_readable_yaml_are_refused(written: Path) -> None:
    rewrite(digests_for(written), "files: [\n  unclosed")
    with pytest.raises(RefusalError, match="not readable YAML"):
        verify(written)


def test_digests_with_no_files_list_are_refused(written: Path) -> None:
    rewrite(digests_for(written), yaml.safe_dump({"integrity": {"tool": "x"}}))
    with pytest.raises(RefusalError, match="has no `files:` list"):
        verify(written)


def test_an_entry_missing_one_of_the_three_keys_is_refused(written: Path) -> None:
    manifest = digests_for(written)
    document = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    del document["files"][0]["sha256"]
    rewrite(manifest, yaml.safe_dump(document, sort_keys=False))
    with pytest.raises(RefusalError, match="does not name a path, a byte count and a sha256"):
        declared_in(manifest)


def test_a_document_listing_no_files_is_refused(written: Path) -> None:
    """An empty manifest verifies everything, which is the same as verifying nothing."""
    rewrite(digests_for(written), yaml.safe_dump({"files": [], "integrity": {"tool": "x"}}))
    with pytest.raises(RefusalError, match="lists no files at all"):
        verify(written)


# --- RF-6: an eighth class is refused, with the reason ---------------------------------------


def test_a_baseline_label_is_refused_by_name(written: Path) -> None:
    """`Q-011`'s trap. This table has to be built by hand: **no events file of the 18 carries
    `baseline` in `difficulty_range`**, which is what `Q-011` measured, so the dataset cannot
    produce one. The pipeline can."""
    with pytest.raises(LabelError, match="Q-011 closed on 2026-12-11 is not a class"):
        band_of(LABEL_SENTENCE.format(band=BASELINE))


def test_an_eighth_class_is_refused_and_named(written: Path) -> None:
    rows = [
        {LABEL_COLUMN: LABEL_SENTENCE.format(band=band)}
        for band in ("0.6-1.5", "1.5-2.4", "2.4-3.3", "3.3-4.2", "4.2-5.1", "5.1-6.0", "6.0-6.9")
    ]
    assert label_space_of(rows).classes == DS003_DIFFICULTY.task_bands
    with pytest.raises(LabelError, match="holds 8 classes and DS-003 declares 7"):
        label_space_of([*rows, {LABEL_COLUMN: LABEL_SENTENCE.format(band="6.9-7.8")}])


def test_an_eighth_class_is_refused_in_a_table_whose_digest_matches(written: Path) -> None:
    """The refusal that matters: a file that is **internally consistent** and still wrong.

    `RF-6` is about what a *pipeline* emits, so the table is rebuilt with a `baseline` label and
    its digests are recomputed to match. Nothing here is corrupt: `RF-15` is satisfied, every byte
    is the byte the document describes, and the table is still not one this pipeline will train
    on. That is why `RF-6` is a separate requirement from `RF-15` and not a consequence of it.
    """
    with written.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows[:4]:
        row[LABEL_COLUMN] = LABEL_SENTENCE.format(band=BASELINE)
    rows_by_hand(written, rows)
    reseal(written)

    verified, streamed = rows_of(written)
    assert verified.files, "the rebuilt table verifies, so the refusal below is not RF-15's"
    with pytest.raises(LabelError, match="is not a class"):
        label_space_of(streamed)


def test_a_label_cell_that_no_longer_names_the_column_is_refused() -> None:
    with pytest.raises(LabelError, match="does not name difficulty_range"):
        band_of("0.6-1.5")


def test_an_empty_label_cell_is_refused() -> None:
    with pytest.raises(LabelError, match="is empty"):
        band_of("   ")


def test_a_table_without_the_label_column_is_refused() -> None:
    with pytest.raises(LabelError, match="has no difficulty_band column"):
        label_space_of([{"band": "theta"}])


def test_a_table_with_no_rows_is_refused() -> None:
    """A label space of nothing is a division by zero wearing a number."""
    with pytest.raises(LabelError, match="has no rows"):
        label_space_of([])


def test_fewer_classes_than_declared_is_not_refused() -> None:
    """One participant's table legitimately holds a subset; the split judges coverage, not this."""
    rows = [{LABEL_COLUMN: LABEL_SENTENCE.format(band=band)} for band in ("0.6-1.5", "1.5-2.4")]
    assert label_space_of(rows).classes == 2
