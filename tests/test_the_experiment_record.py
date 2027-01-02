"""`RF-12`, `RF-18`, `CA-8` and the **third part of `RF-1`** of `PRD-005`.

Story `#205` of epic `#198`. `ops/experiments/` is created by the task that runs the first
experiment, and this is that task.

The ordering tested here is **not** the one `#199` tested. That story read git and guaranteed the
**commit** order; this one guarantees the **run** order. They are different properties, and the
gap between them is the whole reason this story exists: the frozen constant can be committed
first and a model still be the first thing ever recorded.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import pytest

from neuroprofile.data.experiments import (
    COLUMNS,
    DETERMINISTIC,
    FLOOR_RUN,
    LEDGER,
    MODEL_RUN,
    RecordError,
    Run,
    agree,
    append,
    head_commit,
    header_of,
    rows_of,
)

REPOSITORY = Path(__file__).resolve().parent.parent


def a_run(kind: str, **changed: object) -> Run:
    """One row with everything `RF-12` asks for, so a test changes only what it is about."""
    stated: dict[str, object] = {
        "kind": kind,
        "dataset": "DS-003",
        "dataset_version": "1.1.0",
        "manifest_sha256": "0" * 64,
        "claim": "unseen-participant",
        "split": "leave-one-participant-out, 18 folds",
        "seed": 20270101,
        "bootstrap_seed": 20270102,
        "pipeline_commit": "a" * 40,
        "frozen_floor_commit": "b" * 40,
        "sklearn_version": "1.10.0",
        "columns_used": 95,
        "columns_dropped": 25,
        "runtime_seconds": 12.5,
        "metrics": {"participants": "18", "balanced_accuracy_median": "0.200000"},
    }
    stated.update(changed)
    return Run(**stated)  # type: ignore[arg-type]


# --- RF-1 part 3: the run order, which #199 could not test --------------------------------


def test_a_model_run_cannot_be_the_first_row(tmp_path: Path) -> None:
    """The refusal `RF-1` part 3 exists for, and the one `#199` could not make."""
    ledger = tmp_path / LEDGER
    with pytest.raises(RecordError, match="would be the first row"):
        append(a_run(MODEL_RUN), ledger=ledger)
    assert not ledger.exists(), "a refused run left a record behind"


def test_the_floor_row_is_first_and_then_the_model_is_allowed(tmp_path: Path) -> None:
    ledger = tmp_path / LEDGER
    append(a_run(FLOOR_RUN), ledger=ledger)
    append(a_run(MODEL_RUN), ledger=ledger)
    recorded = rows_of(ledger)
    assert [row["kind"] for row in recorded] == [FLOOR_RUN, MODEL_RUN]


def test_the_floor_of_another_dataset_does_not_license_this_one(tmp_path: Path) -> None:
    """The ordering is per dataset and per claim, or one floor would license every result."""
    ledger = tmp_path / LEDGER
    append(a_run(FLOOR_RUN), ledger=ledger)
    with pytest.raises(RecordError, match="would be the first row"):
        append(a_run(MODEL_RUN, dataset="DS-004"), ledger=ledger)


def test_the_floor_of_another_claim_does_not_license_this_one(tmp_path: Path) -> None:
    ledger = tmp_path / LEDGER
    append(a_run(FLOOR_RUN), ledger=ledger)
    with pytest.raises(RecordError, match="would be the first row"):
        append(a_run(MODEL_RUN, claim="unseen-session"), ledger=ledger)


def test_the_floor_row_names_the_commit_of_the_frozen_constant(tmp_path: Path) -> None:
    """`RF-1` part 3: a row that cannot name it cannot show the ordering it exists to show."""
    ledger = tmp_path / LEDGER
    append(a_run(FLOOR_RUN), ledger=ledger)
    assert rows_of(ledger)[0]["frozen_floor_commit"] == "b" * 40


def test_a_run_without_the_frozen_commit_is_refused() -> None:
    with pytest.raises(RecordError, match="no frozen_floor_commit"):
        a_run(FLOOR_RUN, frozen_floor_commit="   ")


def test_this_is_the_run_order_and_not_the_commit_order(tmp_path: Path) -> None:
    """The gap `#199` leaves open, stated as a test rather than as a paragraph.

    Both rows name a real floor commit, so the **commit** order is satisfied in either. What
    distinguishes them is which was **run** first, and only the record can say that.
    """
    ledger = tmp_path / LEDGER
    with pytest.raises(RecordError, match="commit order"):
        append(a_run(MODEL_RUN, frozen_floor_commit="b" * 40), ledger=ledger)


# --- RF-12: what the row carries --------------------------------------------------------------


def test_the_row_carries_every_column_rf_12_asks_for(tmp_path: Path) -> None:
    ledger = tmp_path / LEDGER
    append(a_run(FLOOR_RUN), ledger=ledger)
    recorded = rows_of(ledger)[0]
    assert tuple(recorded) == COLUMNS
    for required in ("dataset_version", "manifest_sha256", "split", "seed", "pipeline_commit"):
        assert recorded[required].strip(), required


def test_ca_8_names_its_four(tmp_path: Path) -> None:
    """`CA-8`: the row names the seed, the split, the dataset version and the pipeline commit."""
    ledger = tmp_path / LEDGER
    append(a_run(FLOOR_RUN), ledger=ledger)
    recorded = rows_of(ledger)[0]
    assert recorded["seed"] == "20270101"
    assert recorded["split"] == "leave-one-participant-out, 18 folds"
    assert recorded["dataset_version"] == "1.1.0"
    assert recorded["pipeline_commit"] == "a" * 40


def test_the_row_carries_what_the_earlier_stories_put_on_it(tmp_path: Path) -> None:
    """`RF-20`'s columns, `RF-10`'s bootstrap seed, and `RF-19`'s `scikit-learn` version."""
    ledger = tmp_path / LEDGER
    append(a_run(FLOOR_RUN), ledger=ledger)
    recorded = rows_of(ledger)[0]
    assert recorded["columns_used"] == "95"
    assert recorded["columns_dropped"] == "25"
    assert recorded["bootstrap_seed"] == "20270102"
    assert recorded["sklearn_version"] == "1.10.0", (
        "1.10 removed penalty and deprecated C, so the same written values mean different calls "
        "on different versions"
    )


@pytest.mark.parametrize(
    "blank", ["dataset", "dataset_version", "claim", "split", "pipeline_commit"]
)
def test_a_run_missing_any_of_ca_8s_names_is_refused(blank: str) -> None:
    with pytest.raises(RecordError, match=f"no {blank}"):
        a_run(FLOOR_RUN, **{blank: "  "})


def test_a_run_of_an_unknown_kind_is_refused() -> None:
    with pytest.raises(RecordError, match="orders one before the other"):
        a_run("experiment")


# --- RF-18 and CA-8: two runs agree -----------------------------------------------------------


def test_two_runs_over_the_same_table_agree_on_everything_but_the_clock(tmp_path: Path) -> None:
    """`CA-8`. The runtime is the one field that cannot be byte-identical, and it is named."""
    first, second = tmp_path / "one.csv", tmp_path / "two.csv"
    append(a_run(FLOOR_RUN), ledger=first)
    append(a_run(FLOOR_RUN, runtime_seconds=99.125), ledger=second)
    assert agree(rows_of(first), rows_of(second))
    assert first.read_bytes() != second.read_bytes(), (
        "if the bytes matched, the runtime would not be in the row and RF-12 requires it"
    )


def test_the_exclusion_is_one_named_field_and_not_a_waiver() -> None:
    assert set(COLUMNS) - DETERMINISTIC == {"runtime_seconds"}


def test_a_changed_figure_makes_two_runs_disagree(tmp_path: Path) -> None:
    """If `agree` tolerated this, it would say nothing."""
    first, second = tmp_path / "one.csv", tmp_path / "two.csv"
    append(a_run(FLOOR_RUN), ledger=first)
    append(
        a_run(FLOOR_RUN, metrics={"participants": "18", "balanced_accuracy_median": "0.300000"}),
        ledger=second,
    )
    assert not agree(rows_of(first), rows_of(second))


def test_two_ledgers_of_different_lengths_do_not_agree(tmp_path: Path) -> None:
    first, second = tmp_path / "one.csv", tmp_path / "two.csv"
    append(a_run(FLOOR_RUN), ledger=first)
    append(a_run(FLOOR_RUN), ledger=second)
    append(a_run(MODEL_RUN), ledger=second)
    assert not agree(rows_of(first), rows_of(second))


def test_the_line_ending_is_the_repositorys_and_not_the_platforms(tmp_path: Path) -> None:
    """`ADR-0002` point 2: the bytes are decided by the repository, not by each machine."""
    ledger = tmp_path / LEDGER
    append(a_run(FLOOR_RUN), ledger=ledger)
    assert b"\r\n" not in ledger.read_bytes(), (
        "csv defaults to \\r\\n, so two platforms would write different bytes and CA-8 could not "
        "hold across them"
    )


# --- the record itself -------------------------------------------------------------------------


def test_the_directory_is_created_by_the_first_run(tmp_path: Path) -> None:
    """`architecture/overview.md`: *created by the task that runs the first experiment*."""
    ledger = tmp_path / LEDGER
    assert not ledger.parent.exists()
    append(a_run(FLOOR_RUN), ledger=ledger)
    assert ledger.parent.is_dir()
    assert ledger.name == "runs.csv"


def test_an_absent_ledger_reads_as_no_rows(tmp_path: Path) -> None:
    assert rows_of(tmp_path / "nothing.csv") == ()


def test_the_header_is_written_once(tmp_path: Path) -> None:
    ledger = tmp_path / LEDGER
    append(a_run(FLOOR_RUN), ledger=ledger)
    append(a_run(MODEL_RUN), ledger=ledger)
    assert ledger.read_text(encoding="utf-8").count("kind,dataset,") == 1


def test_the_commit_is_read_from_git_and_not_passed_in() -> None:
    """`RF-12`: a run that cannot name its commit cannot be recorded."""
    commit = head_commit(REPOSITORY)
    assert len(commit) == 40
    assert all(character in "0123456789abcdef" for character in commit)


def test_a_place_that_is_not_a_repository_cannot_name_a_commit(tmp_path: Path) -> None:
    with pytest.raises(RecordError, match="cannot name its commit"):
        head_commit(tmp_path)


def test_the_ledger_path_is_the_one_the_architecture_names() -> None:
    assert LEDGER.parts[:2] == ("ops", "experiments")


def test_the_metrics_reach_the_row_without_being_re_derived(tmp_path: Path) -> None:
    ledger = tmp_path / LEDGER
    figures: Mapping[str, str] = {
        "participants": "18",
        "balanced_accuracy_median": "0.200000",
        "balanced_accuracy_q1": "0.150000",
        "balanced_accuracy_q3": "0.260000",
        "quartile_method": "linear",
        "per_participant": "sub-001=0.2",
    }
    append(a_run(FLOOR_RUN, metrics=figures), ledger=ledger)
    recorded = rows_of(ledger)[0]
    for key, value in figures.items():
        assert recorded[key] == value


# --- the unit RF-10's margin is reported in, and the heading that must match -------------------


def test_the_row_carries_the_unit_the_margin_is_reported_in() -> None:
    """`RF-12` as extended 2027-01-02. Without `one_epoch` the sentence `RF-10` requires cannot be
    rebuilt from the record: floor 2's figure is recoverable by pairing a run's two rows, the
    floor's being the first, but the unit is not - the row carries `participants` and not how many
    epochs were held out."""
    assert "one_epoch" in COLUMNS
    row = a_run(MODEL_RUN, metrics={"one_epoch": "0.014286"}).as_row()
    assert row["one_epoch"] == "0.014286"


def test_a_run_that_did_not_record_the_unit_leaves_it_blank() -> None:
    """Not filled in from what is known now: the record states what it observed."""
    assert a_run(FLOOR_RUN).as_row()["one_epoch"] == ""


def test_appending_under_a_foreign_heading_is_refused(tmp_path: Path) -> None:
    """The defect adding `one_epoch` exposed, and the reason it is a refusal.

    `append` wrote the header only for a file that did not exist, so a new column would have put
    one more value than the heading names **and said nothing** - every later reading shifted by
    one. The ledger already had ten rows when this was found.
    """
    ledger = tmp_path / "runs.csv"
    short = [name for name in COLUMNS if name != "one_epoch"]
    ledger.write_text(",".join(short) + "\n", encoding="utf-8")
    with pytest.raises(RecordError, match="shift every later reading"):
        append(a_run(FLOOR_RUN), ledger=ledger)


def test_the_refusal_names_what_is_absent_and_what_is_unknown(tmp_path: Path) -> None:
    """A reader at the refusal has the file and the message, and needs no third thing."""
    ledger = tmp_path / "runs.csv"
    ledger.write_text(",".join([*COLUMNS, "a_column_from_nowhere"]) + "\n", encoding="utf-8")
    with pytest.raises(RecordError) as refused:
        append(a_run(FLOOR_RUN), ledger=ledger)
    assert "a_column_from_nowhere" in str(refused.value)


def test_a_record_this_version_wrote_is_accepted(tmp_path: Path) -> None:
    """The negative control: without it the refusal above could be unconditional."""
    ledger = tmp_path / "runs.csv"
    append(a_run(FLOOR_RUN), ledger=ledger)
    assert header_of(ledger) == COLUMNS
    append(a_run(MODEL_RUN), ledger=ledger)
    assert len(rows_of(ledger)) == 2


def test_the_record_this_repository_keeps_is_readable_by_this_version() -> None:
    """The ten rows of 2027-01-02 were migrated in the change that added the column. If this ever
    fails, a run appended to a record this version cannot read."""
    kept = REPOSITORY / LEDGER
    if not kept.exists():  # pragma: no cover - true only before the first run
        pytest.skip("no run has been recorded in this checkout")
    assert header_of(kept) == COLUMNS
    for row in rows_of(kept):
        assert set(row) == set(COLUMNS)
