"""Where a baseline run's files are written, because `domain/` may not write them.

`docs/architecture/overview.md` gives the data layer the filesystem and gives the others nothing,
and `test_no_module_outside_the_data_layer_touches_the_filesystem` holds it. Story `#225` found
that boundary the way boundaries are meant to be found: the command was written with its own
`open()` calls and the guard refused it.

So the command decides **what** a result says and this module decides **where it lands and in what
bytes** - including the newline, which is not a detail: `csv` writes `\\r\\n` by default, so the two
platforms would produce different bytes and `CA-8`'s *two runs produce byte-identical outputs*
could not hold between them (`ADR-0002` point 2, reaching a file written at run time rather than
one git checks out).
"""

from __future__ import annotations

import csv
import json
from collections.abc import Mapping, Sequence
from pathlib import Path

__all__ = ["CAVEATS", "SCORES", "SUMMARY", "write_caveats", "write_scores", "write_summary"]

SCORES = "DS-003-baseline-scores.csv"
CAVEATS = "DS-003-baseline-caveats.csv"
SUMMARY = "DS-003-baseline-result.json"

SCORE_COLUMNS: tuple[str, ...] = (
    "participant",
    "balanced_accuracy",
    "classes_present",
    "epochs_held_out",
    "normalisation",
)
CAVEAT_COLUMNS: tuple[str, ...] = ("scope", "key", "value")


def _rows(path: Path, rows: Sequence[Mapping[str, str]], columns: Sequence[str]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(row))
    return path


def write_scores(output: Path, rows: Sequence[Mapping[str, str]]) -> Path:
    """`RF-10`: the per-participant scores, **not summarised away**."""
    return _rows(output / SCORES, rows, SCORE_COLUMNS)


def write_caveats(output: Path, rows: Sequence[Mapping[str, str]]) -> Path:
    """`RF-11` and `RF-13`: what the features carried, and what the result may not claim."""
    return _rows(output / CAVEATS, rows, CAVEAT_COLUMNS)


def write_summary(output: Path, stated: Mapping[str, str]) -> Path:
    """The result's own fields. Sorted and indented so two runs differ in no byte."""
    output.mkdir(parents=True, exist_ok=True)
    target = output / SUMMARY
    target.write_text(json.dumps(dict(stated), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target
