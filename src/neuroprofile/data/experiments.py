"""`RF-12`, `RF-18` and the third part of `RF-1`: the experiment record.

`docs/architecture/overview.md` says `ops/experiments/` *"is created by the task that runs the
first experiment"*, and this is that task. From here, **a result that is not in that record does
not exist for the purposes of this project** - `definition-of-done.md` carries the sentence as a
box.

**The third part of `RF-1` is discharged here and could not have been discharged in `#199`**,
because the record did not exist. `#199` guarantees the **commit** order; this module guarantees
the **run** order, and they are different properties: the frozen constant can be committed first
and a model still be the first thing ever recorded. The floor's row being row one is what makes
the record say, **without anyone's word for it**, that the floor existed before the result.

This module lives in the data layer because it is the only layer that may touch the filesystem.
"""

from __future__ import annotations

import csv
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from ..refusal import RefusalError

__all__ = [
    "COLUMNS",
    "FLOOR_RUN",
    "LEDGER",
    "MODEL_RUN",
    "RecordError",
    "Run",
    "append",
    "commit_that_added",
    "default_ledger",
    "first_commit_adding",
    "head_commit",
    "repository_root",
    "rows_of",
]

LEDGER = Path("ops") / "experiments" / "runs.csv"
"""One ledger, appended to. The row order **is** the run order, which `RF-1` part 3 reads."""

FLOOR_RUN = "floor"
MODEL_RUN = "model"

COLUMNS: tuple[str, ...] = (
    "kind",
    "dataset",
    "dataset_version",
    "manifest_sha256",
    "claim",
    "split",
    "seed",
    "bootstrap_seed",
    "pipeline_commit",
    "frozen_floor_commit",
    "sklearn_version",
    "columns_used",
    "columns_dropped",
    "participants",
    "balanced_accuracy_median",
    "balanced_accuracy_q1",
    "balanced_accuracy_q3",
    "quartile_method",
    "per_participant",
    "one_epoch",
    "runtime_seconds",
)
"""`RF-12`'s minimum, plus what earlier stories put on this row.

`RF-12` asks for the dataset manifest and version, the split definition, the seed, the pipeline
commit, the metrics and the runtime. `RF-20` adds **which of the 120 columns reached the model**,
`RF-10` the **bootstrap seed**, and `RF-19` the **`scikit-learn` version these values resolved
against** - which matters because 1.10 removed `penalty` and deprecated `C`, so the same written
values mean different calls on different versions.

Written as a constant for the reason `RF_11_FIELDS` is: *a row missing a field fails* has to be a
property of the output and not of a reviewer's attention.
"""

DETERMINISTIC: frozenset[str] = frozenset(COLUMNS) - {"runtime_seconds"}
"""What two runs over one table must agree on, byte for byte (`CA-8`, `RF-18`).

**`runtime_seconds` is excluded and that is not a loophole.** `RF-12` requires the runtime and
`CA-8` requires byte-identical outputs, and a clock makes those two literally incompatible. The
distinction drawn here: *the result* is byte-identical, and *the ledger row* carries one field
that is a fact about the machine rather than about the result. A test asserts every other field
agrees, so the exclusion is one named field and not a waiver.
"""


class RecordError(RefusalError):
    """A run that cannot be recorded, or an ordering the record would not be able to show."""


@dataclass(frozen=True, slots=True)
class Run:
    """One row. Everything `RF-12` asks for, and nothing a later reader has to re-derive."""

    kind: str
    dataset: str
    dataset_version: str
    manifest_sha256: str
    claim: str
    split: str
    seed: int
    bootstrap_seed: int
    pipeline_commit: str
    frozen_floor_commit: str
    sklearn_version: str
    columns_used: int
    columns_dropped: int
    runtime_seconds: float
    metrics: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.kind not in {FLOOR_RUN, MODEL_RUN}:
            raise RecordError(
                f"a run of kind {self.kind!r}. The record distinguishes {FLOOR_RUN!r} from "
                f"{MODEL_RUN!r} because RF-1 part 3 orders one before the other."
            )
        for name in ("dataset", "dataset_version", "claim", "split", "pipeline_commit"):
            if not str(getattr(self, name)).strip():
                raise RecordError(
                    f"a run states no {name}. CA-8 requires the row to name the seed, the split, "
                    "the dataset version and the pipeline commit, and a blank is not a name."
                )
        if not self.frozen_floor_commit.strip():
            raise RecordError(
                "a run states no frozen_floor_commit. RF-1 part 3 requires the floor's row to "
                "name the commit of the frozen constant, and a row that cannot name it cannot "
                "show the ordering it exists to show."
            )

    def as_row(self) -> dict[str, str]:
        stated = {
            "kind": self.kind,
            "dataset": self.dataset,
            "dataset_version": self.dataset_version,
            "manifest_sha256": self.manifest_sha256,
            "claim": self.claim,
            "split": self.split,
            "seed": str(self.seed),
            "bootstrap_seed": str(self.bootstrap_seed),
            "pipeline_commit": self.pipeline_commit,
            "frozen_floor_commit": self.frozen_floor_commit,
            "sklearn_version": self.sklearn_version,
            "columns_used": str(self.columns_used),
            "columns_dropped": str(self.columns_dropped),
            "runtime_seconds": f"{self.runtime_seconds:.3f}",
        }
        for key in COLUMNS:
            if key not in stated:
                stated[key] = str(self.metrics.get(key, ""))
        missing = [key for key in COLUMNS if key not in stated]
        if missing:  # pragma: no cover - COLUMNS is covered by the loop above
            raise RecordError(f"the row cannot state {missing}.")
        return {key: stated[key] for key in COLUMNS}


def head_commit(repository: Path) -> str:
    """The commit a run is recorded against. Read from `git`, not passed in and trusted."""
    try:
        finished = subprocess.run(  # noqa: S603 - fixed argv, no shell
            ["git", "-C", str(repository), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as unavailable:  # pragma: no cover - git is present wherever this runs
        raise RecordError(f"git could not be run to read the commit: {unavailable}") from None
    if finished.returncode != 0:
        raise RecordError(
            f"git could not read HEAD in {repository}: {finished.stderr.strip()}. A run that "
            "cannot name its commit cannot be recorded, because RF-12 requires it."
        )
    return finished.stdout.strip()


def repository_root() -> Path:
    """Where this checkout is, derived from the package's own location.

    Here rather than in the command because `domain/` may not so much as import `pathlib`
    (`test_no_module_outside_the_data_layer_touches_the_filesystem`), which story `#225` learnt by
    being refused. A root passed in as an argument is a root that can name another checkout, whose
    `HEAD` would then go into a row describing this one.
    """
    return Path(__file__).resolve().parents[3]


def default_ledger() -> Path:
    """The experiment record this checkout keeps, when the caller named none.

    `repository_root() / LEDGER` is path algebra, which `domain/` may not do either, so the
    default is assembled here and handed over whole.
    """
    return repository_root() / LEDGER


def commit_that_added(module_file: str) -> str:
    """The commit that first added a module, named by its own `__file__`.

    `RF-1` part 3 wants the commit of the **frozen constant** in the row, and a caller outside the
    data layer cannot turn a `__file__` into a repository-relative path without touching
    `pathlib`. So it hands over the string and this resolves it.
    """
    root = repository_root()
    return first_commit_adding(root, Path(module_file).resolve().relative_to(root))


def first_commit_adding(repository: Path, path: Path) -> str:
    """The commit that first added `path`, which `RF-1` part 3 makes the floor's row state.

    A sibling of `head_commit` and here for its reason: a commit passed in by a caller is a commit
    that can be wrong without anything noticing. `--diff-filter=A` with the oldest line taken is
    the addition; `#199` asserts the ordering this figure exists to make checkable.
    """
    try:
        finished = subprocess.run(  # noqa: S603 - fixed argv, no shell
            [
                "git",
                "-C",
                str(repository),
                "log",
                "--diff-filter=A",
                "--format=%H",
                "--",
                str(path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as unavailable:  # pragma: no cover - git is present wherever this runs
        raise RecordError(f"git could not be run to read the commit: {unavailable}") from None
    if finished.returncode != 0:
        raise RecordError(
            f"git could not read the history of {path} in {repository}: {finished.stderr.strip()}."
        )
    commits = [line for line in finished.stdout.split("\n") if line.strip()]
    if not commits:
        raise RecordError(
            f"git records no commit adding {path}. RF-1 part 3 requires the floor's row to name "
            "the commit of the frozen constant, and an uncommitted constant has none - which is "
            "the ordering CA-3 refuses, reached from the record's side."
        )
    return commits[-1].strip()


def rows_of(ledger: Path) -> tuple[dict[str, str], ...]:
    """Every row recorded so far, **in the order they were run**."""
    if not ledger.exists():
        return ()
    with ledger.open(encoding="utf-8", newline="") as handle:
        return tuple(dict(row) for row in csv.DictReader(handle))


def append(run: Run, *, ledger: str | Path) -> Path:
    """Append one row, refusing the orderings the record exists to make visible.

    **`RF-1` part 3**: for a given dataset and claim, the **floor's row is the first**. A model row
    that would sort before it is refused - not warned about, refused - because the whole value of
    the record is that nobody has to take anyone's word for the order.
    """
    ledger = Path(ledger)
    existing = rows_of(ledger)
    same = [
        row
        for row in existing
        if row.get("dataset") == run.dataset and row.get("claim") == run.claim
    ]
    if run.kind == MODEL_RUN and not any(row.get("kind") == FLOOR_RUN for row in same):
        raise RecordError(
            f"a {MODEL_RUN} run for {run.dataset} under {run.claim} would be the first row "
            "recorded, and RF-1 part 3 requires the floor's row to be first. #199 guarantees the "
            "commit order; this is the run order, and they are different properties: the "
            "constant can be committed first and a model still be the first thing ever recorded. "
            f"Run the {FLOOR_RUN} first."
        )
    if run.kind == FLOOR_RUN and same:
        first = same[0]
        if first.get("kind") != FLOOR_RUN:
            raise RecordError(  # pragma: no cover - unreachable while the check above holds
                f"the first row for {run.dataset} under {run.claim} is a {first.get('kind')!r}."
            )
    ledger.parent.mkdir(parents=True, exist_ok=True)
    fresh = not ledger.exists()
    if not fresh:
        _refuse_a_foreign_header(ledger)
    with ledger.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        if fresh:
            writer.writeheader()
        writer.writerow(run.as_row())
    return ledger


def header_of(ledger: Path) -> tuple[str, ...]:
    """The column names the file on disk actually carries, which is not always `COLUMNS`."""
    if not ledger.exists():
        return ()
    with ledger.open(encoding="utf-8", newline="") as handle:
        return tuple(next(csv.reader(handle), []))


def _refuse_a_foreign_header(ledger: Path) -> None:
    """A row is never appended under a heading that is not this record's own.

    `append` wrote the header only for a file that did not exist, so `COLUMNS` gaining a column
    would have written one more value than the heading names and **said nothing about it** - every
    later reading shifted by one, and a record whose readings are shifted is worse than no record.
    Found on 2027-01-02 while adding `one_epoch`, with ten rows already written.

    The refusal rather than a rewrite: migrating a record is a deliberate act with a reason, and
    the reason belongs in a commit message and not in a library silently reshaping a file a person
    may be reading at the time.
    """
    found = header_of(ledger)
    if found == COLUMNS:
        return
    extra = [name for name in found if name not in COLUMNS]
    absent = [name for name in COLUMNS if name not in found]
    raise RecordError(
        f"{ledger} has {len(found)} column(s) and this version of the record has "
        f"{len(COLUMNS)}. Appending would put {len(COLUMNS)} values under {len(found)} headings "
        f"and shift every later reading. Absent: {absent or 'none'}. Unknown here: "
        f"{extra or 'none'}. Migrate the file deliberately - a run that was not recorded with a "
        "column is left blank in it rather than filled in from what is known now."
    )


def agree(first: Sequence[Mapping[str, str]], second: Sequence[Mapping[str, str]]) -> bool:
    """Whether two runs agree on everything but the clock (`CA-8`, `RF-18`)."""
    if len(first) != len(second):
        return False
    return all(
        {key: row[key] for key in DETERMINISTIC} == {key: other[key] for key in DETERMINISTIC}
        for row, other in zip(first, second, strict=True)
    )
