"""`neuroprofile baseline`: the command `PRD-005` has been presupposing since `RF-16` was written.

Story `#225` of epic `#198`, and the one its slice missed. Nine stories built a verified reader, a
splitter, an estimator, a metric, three floors, a record, the caveats and a selection rule, and
**none of them had an entry point**: `models/` was an island that nothing outside it imported. The
epic's own first sentence says it closes when a person *"types one command and reads the first
result this project has ever produced"*, and that command did not exist.

It is **not** new scope. `PRD-005` §3 lists eight exclusions *so that nobody builds it by
inference*, and the command is not among them - the requirements presuppose it. `RF-17` says *"the
command does not reach the network"*, `RF-16` wants a refusal with exit `2`, and `CA-11` is the
owner running it. The slice cited each requirement once and put the three that speak of the
command inside stories that built modules.

**One invocation, two recorded runs, in that order.** `RF-1` part 3 wants the floor's row to be
the record's first, and `experiments.append` refuses the inverse. Doing both here rather than in
two commands is what the epic asks for; the order stays a **mechanism** because `append` still
refuses it and `test_the_ledger_opens_with_the_floor` asserts it over a clean ledger.

**Nothing here reaches the network** (`RF-17`): no module imported below is in `NETWORK_ALLOWED`,
and `test_layer_boundaries` holds that for the package. **Nothing here selects a hyperparameter**
(`RF-5`, `RF-21`): the estimator's values are `RF-19`'s, frozen.
"""

from __future__ import annotations

import argparse
import time
from collections.abc import Mapping, Sequence
from pathlib import Path

from ..data.baseline_output import (
    CAVEATS,
    SCORES,
    SUMMARY,
    write_caveats,
    write_scores,
    write_summary,
)
from ..data.experiments import (
    FLOOR_RUN,
    LEDGER,
    MODEL_RUN,
    Run,
    append,
    first_commit_adding,
    head_commit,
)
from ..data.feature_table import Verified, read_beside, rows_of
from ..models.claims import inherited_from
from ..models.estimator import design_of
from ..models.estimator import version as sklearn_version
from ..models.floors import Result, chance_and_majority, frozen_feature_floor, published_floor
from ..models.folds import split_of
from ..models.labels import label_space_of
from ..models.scoring import normalisation_of, score_folds
from ..refusal import RefusalError

__all__ = ["EXIT_OK", "EXIT_UNUSABLE_INPUT", "BaselineError", "main", "run"]


class BaselineError(RefusalError):
    """What this command refuses about its own inputs, as opposed to what its modules refuse.

    Every rule that belongs to a module is raised by that module - the digest by `feature_table`,
    `C-1` by `folds`, the eighth class by `labels`, the three floors by `floors`. This class is
    only for what no module owns: the caveats file beside the table, and what the row must state
    about the table itself.
    """


EXIT_OK = 0
"""The command did what was asked and wrote a result."""

EXIT_UNUSABLE_INPUT = 2
"""`RF-16`: it refuses, **with the reason**, rather than producing a plausible number.

The convention is `refusal.py`'s and `features_command` already honours it. Until this module
existed this pipeline had no process to exit from, so half of `RF-16` had been prose since `#200`.
"""

SEED = 20270101
BOOTSTRAP_SEED = 20270102
"""Stated here and recorded in the row, because `RF-18` wants the seed in the record and `CA-8`
wants two runs to agree. Two seeds and not one: the scores are deterministic without any draw, and
the bootstrap is the only thing that draws."""


def run(table: Path, *, output: Path, ledger: Path, repository: Path) -> Result:
    """The pipeline, end to end, on a table that is verified before a row is read.

    Every refusal below belongs to the module that owns the rule - the digest to
    `feature_table`, `C-1` to `folds`, the eighth class to `labels`, the three floors to `floors` -
    and this function re-states none of them. A command that re-judged what its modules judge would
    be a second answer waiting to disagree with the first.
    """
    verified, streaming = rows_of(table)
    rows = [dict(row) for row in streaming]
    print(verified)

    space = label_space_of(rows)
    split = split_of(rows)
    design = design_of(rows)
    normalisation = normalisation_of(rows)
    print(split)
    print(design)
    print(space)

    commit = head_commit(repository)
    floor_commit = _commit_that_froze_the_floor(repository)

    # RF-1 part 3: the floor runs and is recorded FIRST. append() refuses the inverse, so the
    # order is a mechanism and not the order these statements happen to be written in.
    started = time.monotonic()
    second = frozen_feature_floor(design, split, normalisation)
    append(
        Run(
            kind=FLOOR_RUN,
            dataset=verified.table.name,
            dataset_version=_version_of(rows),
            manifest_sha256=_manifest_digest(verified),
            claim=split.claim,
            split=str(split),
            seed=SEED,
            bootstrap_seed=BOOTSTRAP_SEED,
            pipeline_commit=commit,
            frozen_floor_commit=floor_commit,
            sklearn_version=sklearn_version(),
            columns_used=1,
            columns_dropped=len(design.columns) - 1,
            runtime_seconds=time.monotonic() - started,
            metrics={"balanced_accuracy_median": f"{second.figure:.6f}"},
        ),
        ledger=ledger,
    )

    started = time.monotonic()
    scores = score_folds(design, split, normalisation)
    chance, majority = chance_and_majority(design.y)
    result = Result(scores=scores, floors=(chance, majority, second, published_floor()))
    inherited = inherited_from(read_beside(table), labels=space.labels)

    append(
        Run(
            kind=MODEL_RUN,
            dataset=verified.table.name,
            dataset_version=_version_of(rows),
            manifest_sha256=_manifest_digest(verified),
            claim=split.claim,
            split=str(split),
            seed=SEED,
            bootstrap_seed=BOOTSTRAP_SEED,
            pipeline_commit=commit,
            frozen_floor_commit=floor_commit,
            sklearn_version=sklearn_version(),
            columns_used=len(design.columns),
            columns_dropped=len(design.dropped),
            runtime_seconds=time.monotonic() - started,
            metrics=dict(result.declared()),
        ),
        ledger=ledger,
    )

    write_scores(output, [score.declared() for score in scores.participants])
    write_caveats(output, inherited.declared())
    write_summary(output, result.declared())
    return result


def main(argv: Sequence[str] | None = None, prog: str | None = None) -> int:
    """`neuroprofile baseline <table>`.

    Every refusal arrives as a `RefusalError` from the module that owns the rule, and leaves here
    as exit `2` with the reason printed. **No branch returns a number after a refusal.**
    """
    parser = argparse.ArgumentParser(
        prog=prog or "python -m neuroprofile.domain.baseline_command",
        description="Score PRD-004's table against its three floors, and record the run.",
    )
    parser.add_argument("table", help="path to data/processed/DS-003-features.csv")
    parser.add_argument("--output", default=None, help="where to write; defaults beside the table")
    parser.add_argument("--ledger", default=None, help="the experiment record; defaults to ops/")
    arguments = parser.parse_args(argv)

    table = Path(arguments.table)
    repository = Path(__file__).resolve().parents[3]
    output = Path(arguments.output) if arguments.output else table.parent
    ledger = Path(arguments.ledger) if arguments.ledger else repository / LEDGER

    try:
        result = run(table, output=output, ledger=ledger, repository=repository)
    except RefusalError as refused:
        print(f"{parser.prog}: {refused}")
        return EXIT_UNUSABLE_INPUT

    print(result)
    print(f"wrote {SCORES}, {CAVEATS} and {SUMMARY} to {output}")
    return EXIT_OK


def _version_of(rows: Sequence[Mapping[str, str]]) -> str:
    """The dataset version the table states, refusing a table that states more than one."""
    stated = {row.get("dataset_version", "") for row in rows}
    stated.discard("")
    if len(stated) != 1:
        raise BaselineError(
            f"the table states {sorted(stated) or 'no'} dataset version(s). CA-8 needs the row to "
            "name one, and a run over two versions is two runs wearing one row."
        )
    return stated.pop()


def _manifest_digest(verified: Verified) -> str:
    """The table's own `sha256`, which is what `RF-15` verified before a row was read."""
    for entry in verified.files:
        if entry.path.endswith(verified.table.name):
            return entry.sha256
    raise BaselineError(
        f"{verified.table.name} is not among the {len(verified.files)} file(s) its manifest "
        "names, so the row could not state the digest that was checked."
    )


def _commit_that_froze_the_floor(repository: Path) -> str:
    """`RF-1` part 3: the row names the commit of the frozen constant, read from git.

    Read here rather than accepted as a parameter, for the reason `experiments.head_commit` gives:
    a commit passed in is a commit that can be wrong without anything noticing.
    """
    from ..models import floor

    return first_commit_adding(repository, Path(floor.__file__).resolve().relative_to(repository))
