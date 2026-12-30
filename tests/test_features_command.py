"""The command's **success path**, which until 2026-12-30 no test had ever walked.

`PRD-004`'s criteria were ticked by running `neuroprofile features` on the real copy by hand, and
every automated test of it asserted a **refusal**: a checksum that does not match, a recording that
verifies and cannot be read (`#155`). `EXIT_OK` appeared in no test of this command. What was
missing was never the willingness - it was a recording that reads, which `tests/conftest.py` now
builds; issues `#175` and `#176` both ended at its absence on the same day.

So this module walks the chain the command walks — verify, read, filter, epoch, foot, screen,
report, write — on 1 synthetic participant, and asserts the figures that chain produces. Every
number here is derived from the fixture's own declarations and never pasted from a run: 9 epochs
because the fixture declares 2 tutorial cues and 7 main ones, 120 rows per epoch because `REGIONS`
assigns 19 channels to 5 regions and `bands.py` computes 5 bands over each.

**Nothing here is a result.** The signal is a 20 µV sine. A figure computed on it is a figure about
a sine, and the caveats the command writes beside the table say so in the table's own words.
"""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from neuroprofile.data.tsv import parse_table
from neuroprofile.domain.features_command import EXIT_OK, EXIT_UNUSABLE_INPUT
from neuroprofile.domain.features_command import main as features
from neuroprofile.signal.bands import BANDS, REGIONS

COLUMNS = 39
"""What the real run writes, and the figure `CLAUDE.md` carries."""

ROWS_PER_EPOCH = (19 + len(REGIONS.regions)) * len(BANDS.bands)
"""120 = (19 channels + 5 regions) x 5 bands, read from the declarations that decide it.

The 19 is asserted against the fixture's own `channels.tsv` in the shape test rather than trusted
here, so a fixture with a different montage fails loudly instead of quietly changing the arithmetic.
"""


def declared_by(files: dict[str, bytes], suffix: str) -> list[dict[str, str | None]]:
    """One of the fixture's own tables, read with the repository's reader and not re-parsed here.

    **The fixture's declarations are read from the files it wrote, never imported from it.** Story
    `#139` settled that a test module does not import another, and `conftest.py` is a test module;
    deriving the expected figures from the bytes under test is also the stronger assertion, because
    a fixture that changed would change the expectation with it instead of failing somewhere else.
    """
    path = next(name for name in files if name.endswith(suffix))
    return [dict(row.fields) for row in parse_table(files[path].decode("utf-8"), source=path)]


def epochs_declared(files: dict[str, bytes]) -> int:
    """One epoch per outcome row: the rows that carry a `difficulty_range` are the trials."""
    rows = declared_by(files, "_events.tsv")
    return sum(1 for row in rows if row.get("difficulty_range") not in (None, "n/a"))


def bands_declared(files: dict[str, bytes]) -> list[str]:
    rows = declared_by(files, "_events.tsv")
    labelled = {row["difficulty_range"] for row in rows if row.get("difficulty_range") != "n/a"}
    return sorted(band for band in labelled if band is not None)


def dropped_declared(files: dict[str, bytes]) -> int:
    """What the one dropout annotation says was lost. **Rows are not samples** (`PRD-001`)."""
    rows = declared_by(files, "_events.tsv")
    annotations = [row for row in rows if row.get("marker_stream") == "UoHDataOffsetStream"]
    assert len(annotations) == 1, "the fixture is expected to annotate exactly one dropout"
    lost = annotations[0]["dropped_samples"]
    assert lost is not None
    return int(lost)


def first_cue_s(files: dict[str, bytes]) -> float:
    """The earliest cue: a `trial_type` that is a band with `.` and `-` written as `_` (`Q-009`)."""
    rows = declared_by(files, "_events.tsv")
    spellings = {band.replace(".", "_").replace("-", "_") for band in bands_declared(files)}
    onsets = [row["onset"] for row in rows if row.get("trial_type") in spellings]
    return min(float(onset) for onset in onsets if onset is not None)


def written_by(
    manifest: Path, root: Path, output: Path, prog: str | None = None
) -> tuple[Path, Path, Path]:
    """Run the command into `output` and hand back the three files it must have written."""
    assert features([str(manifest), str(root), "--output", str(output)], prog) == EXIT_OK
    return (
        output / "DS-003-features.csv",
        output / "DS-003-features-caveats.csv",
        output / "DS-003-features-digests.yaml",
    )


def rows_of(table: Path) -> list[dict[str, str]]:
    with table.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def first_row_per_trial(table: Path) -> dict[str, dict[str, str]]:
    """One row per epoch: the provenance asserted here belongs to the epoch, not to the row."""
    seen: dict[str, dict[str, str]] = {}
    for row in rows_of(table):
        seen.setdefault(row["trial"], row)
    return seen


# --- the walk, end to end -------------------------------------------------------------------


def test_a_recording_that_reads_is_walked_all_the_way_to_three_files(
    readable_dataset: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> None:
    """`RF-6`'s *all three or none*, on the side where all three is the answer."""
    manifest, root, _ = readable_dataset
    table, caveats, digests = written_by(manifest, root, tmp_path / "written")
    assert table.exists() and caveats.exists() and digests.exists()


def test_the_table_has_the_shape_the_real_run_has(
    readable_dataset: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> None:
    """39 columns and 120 rows an epoch — the same shape as the 149,640 over 1,247 survivors.

    The point of asserting the shape on a synthetic recording is that the shape is the contract:
    a change that silently dropped the region rows would still write a table, and would still write
    one on `DS-003`, where nobody counts 149,640 by hand.
    """
    manifest, root, files = readable_dataset
    table, _, _ = written_by(manifest, root, tmp_path / "written")
    rows = rows_of(table)
    epochs = epochs_declared(files)
    assert len(declared_by(files, "_channels.tsv")) == 19, "REGIONS assigns 19 of 19"
    assert len(rows[0]) == COLUMNS
    assert len(rows) == epochs * ROWS_PER_EPOCH == 1080
    assert {row["trial"] for row in rows} == {str(index) for index in range(1, epochs + 1)}


def test_the_run_reports_the_walk_it_actually_made(
    readable_dataset: tuple[Path, Path, dict[str, bytes]],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """`RF-8`: the figures printed are the ones the table was written from.

    Including the band that lost nothing, which `Q-007` requires and a total cannot replace: here
    **every** band lost nothing, so a reporter that printed only the bands with rejections would
    print nothing at all and look correct.
    """
    manifest, root, files = readable_dataset
    written_by(manifest, root, tmp_path / "written")
    said = capsys.readouterr().out
    epochs = epochs_declared(files)
    assert f"{epochs} epochs considered, 0 rejected (0.00%), {epochs} kept" in said
    for band in bands_declared(files):
        assert f"band {band}: 0 of " in said
    assert f"{epochs * ROWS_PER_EPOCH:,} rows written over {epochs} surviving epochs" in said


def test_the_epochs_are_the_six_seconds_before_each_cue_and_not_after_it(
    readable_dataset: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> None:
    """`CA-1` and `Q-009`, now asserted through the command and not only in `trials.py`.

    The first cue is declared at 70 s, so its calc window is `[64, 70)` — which is also `[16000,
    17500)` at 250 Hz. A pipeline anchored on the labelled row would report `[72, 78)` here, with
    the label present, the duration right and the seconds wrong.
    """
    manifest, root, files = readable_dataset
    table, _, _ = written_by(manifest, root, tmp_path / "written")
    first = first_row_per_trial(table)["1"]
    cue = first_cue_s(files)
    assert f"[{cue - 6.0:.6f}, {cue:.6f}) s" in first["window_realised_s"]
    assert first["window_bounds_samples"].startswith("[16000, 17500) = 1500 samples")


def test_a_dropout_inside_a_window_is_counted_in_that_window_and_in_no_other(
    readable_dataset: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> None:
    """`RF-6`, which is the requirement a default of *no dropouts* would have hidden.

    The fixture annotates 5 lost samples at 96 s. The first main cue is at 100 s, so that second
    belongs to trial 3's window `[94, 100)` and to nobody else's. Asserting the zero on trial 1
    matters as much as the five on trial 3: a count attached to every epoch would satisfy the
    first half of this test.
    """
    manifest, root, files = readable_dataset
    table, _, _ = written_by(manifest, root, tmp_path / "written")
    verdicts = {
        trial: row["rejection_verdict"] for trial, row in first_row_per_trial(table).items()
    }
    lost = dropped_declared(files)
    assert f"{lost} dropped of 1500" in verdicts["3"]
    assert "0 dropped of 1500" in verdicts["1"]
    counted = [trial for trial, verdict in verdicts.items() if f"{lost} dropped" in verdict]
    assert counted == ["3"]


def test_two_runs_over_the_same_bytes_write_the_same_bytes(
    readable_dataset: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> None:
    """`RF-13` through the command, which is where the two runs a reader compares come from.

    `tests/test_reporting.py` asserts this of the writer, given the same `FeatureTable` objects.
    This asserts it of the **walk**: read, filter, epoch and screen twice over the same files and
    the rows that come out are identical, which a dict ordering or a set iteration would break
    without ever touching the writer.
    """
    manifest, root, _ = readable_dataset
    one_table, one_caveats, _ = written_by(manifest, root, tmp_path / "first")
    two_table, two_caveats, _ = written_by(manifest, root, tmp_path / "second")
    assert one_table.read_bytes() == two_table.read_bytes()
    assert one_caveats.read_bytes() == two_caveats.read_bytes()


# --- #174's second refusal, reached while the rows are already streaming --------------------


def test_a_later_participant_that_cannot_be_read_is_refused_and_not_raised(
    first_reads_second_does_not: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> None:
    """The half of `#155` that `#174` could only pin over the source until this fixture existed.

    `sub-001` reads and reports, so the command gets past `next(walking)` with a first table in
    hand and starts writing. `sub-002` is reached **inside** `write_both`, as the rows are pulled
    through the generator, and it verifies and cannot be read. Unusable input, so `2`.
    """
    manifest, root, _ = first_reads_second_does_not
    output = tmp_path / "written"
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_UNUSABLE_INPUT


def test_the_later_refusal_leaves_the_output_directory_empty(
    first_reads_second_does_not: tuple[Path, Path, dict[str, bytes]], tmp_path: Path
) -> None:
    """*Nothing was written* is a promise, and this is the shape of it at this moment.

    Unlike the first participant's refusal, which never creates the directory at all, this one has
    already written rows: `_stream` makes the directory and fills a `.partial`. What `write_both`
    guarantees is that **no destination is touched** — every partial is unlinked on the way out —
    so the directory is here and holds none of the three files.
    """
    manifest, root, _ = first_reads_second_does_not
    output = tmp_path / "written"
    features([str(manifest), str(root), "--output", str(output)])
    assert output.is_dir(), "the rows had started streaming, so the directory exists"
    assert sorted(path.name for path in output.iterdir()) == [], (
        "a partial file or a destination survived a refusal; RF-6 is all three or none"
    )


def test_the_later_refusal_names_the_recording_and_says_nothing_was_written(
    first_reads_second_does_not: tuple[Path, Path, dict[str, bytes]],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A refusal a reader cannot act on gets worked around, and this one has two things to say.

    Which file — `sub-002`'s header and not `sub-001`'s, the one that read perfectly — and that
    the run wrote nothing, which is the question a reader who sees a directory asks first.
    """
    manifest, root, _ = first_reads_second_does_not
    features([str(manifest), str(root), "--output", str(tmp_path / "written")])
    said = capsys.readouterr().out
    assert "nothing was written" in said
    assert "sub-002/eeg/sub-002_task-arithmetic_eeg.vhdr" in said
    assert "Traceback" not in said


# --- #176: a door the rule opened, with no clause of its own ------------------------------


def test_an_events_table_that_contradicts_its_declared_shape_is_refused_not_raised(
    events_declare_six_bands: tuple[Path, Path, dict[str, bytes]],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """`#176`, decided 2026-12-30: `EventsError` is a `RefusalError`, and **no clause was added**.

    This recording verifies and reads perfectly. What is wrong is one table's contents — six task
    bands where `DS003_DIFFICULTY` declares seven — which `events.py` has always refused and which
    the command had no catch for: before the rule, this dataset ended in a traceback.

    It is caught now by the same `except RefusalError` that `#155` put there for unreadable
    samples. That is the whole argument for a base over a list of names: this door closed without
    anybody editing the command.
    """
    manifest, root, _ = events_declare_six_bands
    output = tmp_path / "written"
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_UNUSABLE_INPUT
    said = capsys.readouterr().out
    assert "task band(s) and 7 were declared" in said
    assert "sub-001" in said
    assert "Traceback" not in said
    assert not output.exists(), (
        "the refusal is on the first participant, before anything is written"
    )


# --- #182: the two sites a dataset can actually reach -------------------------------------


def test_a_montage_the_frozen_map_was_not_written_for_is_refused(
    a_montage_the_map_was_not_written_for: tuple[Path, Path, dict[str, bytes]],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """`#182`, option C, decided 2026-12-30: `MontageCoverageError` is a refusal.

    `RF-16`'s `ROI_CHANNELS` is frozen and the montage is the recording's, so what fails here is a
    recording against a constant of ours — the same reading that made the filter's Nyquist check a
    refusal. Before this it was a traceback, and the recording that produces it is not exotic: one
    electrode labelled `Oz` instead of `O2`.
    """
    manifest, root, _ = a_montage_the_map_was_not_written_for
    output = tmp_path / "written"
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_UNUSABLE_INPUT
    said = capsys.readouterr().out
    assert "Oz belong to no region" in said
    assert "the map declares O2 and this montage does not record them" in said
    assert "Traceback" not in said
    assert not output.exists()


def test_a_dead_electrode_is_refused_rather_than_divided_by(
    a_dead_electrode: tuple[Path, Path, dict[str, bytes]],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The other half of `#182`'s option C: a band power of zero is the recording's doing.

    `RF-17` asks in so many words for a refusal with its reason rather than a `0`, an `inf` or an
    `"n/a"`, and a flat channel is what a disconnected electrode writes to disk. Both sides of the
    ratio are zero here, so the message carries both reasons at once.
    """
    manifest, root, _ = a_dead_electrode
    output = tmp_path / "written"
    assert features([str(manifest), str(root), "--output", str(output)]) == EXIT_UNUSABLE_INPUT
    said = capsys.readouterr().out
    assert "the footing's band power in delta of channel O2 is zero" in said
    assert "the epoch's band power in delta of channel O2 is zero" in said
    assert "Traceback" not in said
    assert not output.exists()
