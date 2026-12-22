"""The run ledger: ``ops/runs/YYYY-MM.jsonl``, append-only, one line per run.

ADR-0004, point 8. This module is the only thing that writes it, and the guard refuses
``ops/runs/`` to every agent, so a run cannot edit its own record.

ADR-0005, point 3 requires one field more than point 8 did: ``host``, the machine the run ran on.
One machine launches the factory and the orchestrator refuses to start anywhere else, but that gate
is only as strong as the orchestrator being the only launcher — the same limitation ADR-0004 records
about the guard — so a violation has to be visible **after** the fact as well as refused before it.
A row that cannot say where it ran cannot answer that question.

`ADR-0004`'s "What to watch" requires the eleventh, added 2026-12-22 by issue ``#101``: ``denials``,
how many tool calls the guard refused during the run. The reason is the one that brought ``host`` in
as the tenth. *A guard with no proof that it refuses is decoration*, and before that field no row
could say whether this run had been refused anything at all - the refusal lived in the hook's stderr
and, at best, in ``ops/traces/``, which ``.gitignore`` excludes on purpose. **Zero is a claim and
absence is not**, so the field is required rather than written only when it is non-zero: otherwise a
quiet run and an unmeasured one would look the same, which is this project's recurring defect in a
new place.

Why it refuses an incomplete row instead of writing what it has: the ledger exists so that no
metric is reported without the run that produced it (``CLAUDE.md``, "nothing is invented"). A row
missing its cost or its outcome is exactly the row somebody would later quote as evidence.

One file per month for the same reason the logbook has one file per entry: two runs must never
contend for the same path.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REQUIRED: tuple[str, ...] = (
    "run_id",  # unique, and the name of the branch's suffix: agent/<agent>/<run_id>
    "agent",  # the key in factory/budgets.yaml this run was launched under
    "task",  # the issue, PRD or question it was given
    "branch",  # where its work landed, or "" if it produced none
    "started",  # ISO-8601, UTC
    "finished",  # ISO-8601, UTC
    "outcome",  # one of OUTCOMES
    "turns",  # how many turns it took
    "usd",  # cost, or USD-equivalent while billing.mode is "subscription"
    "host",  # platform.node() of the machine it ran on (ADR-0005, points 1 and 3)
    "denials",  # how many tool calls the guard refused (ADR-0004, "What to watch"; issue #101)
    "commits",  # how many commits the run's branch carries, so a run that produced nothing and a
    # run whose work was thrown away cannot read the same (issue #106)
)

OUTCOMES: frozenset[str] = frozenset(
    {
        "finished",  # did the task and stopped
        "failed",  # errored out
        "cut_by_budget",  # hit max_usd_per_run
        "cut_by_turns",  # hit max_turns_per_run
        "rate_limited",  # paused until the next window
        "stopped",  # factory/STOP appeared, or a human intervened
    }
)


def ledger_path(root: Path, when: datetime | None = None) -> Path:
    """The file this run's row belongs in. Created on demand, never truncated."""
    when = when or datetime.now(UTC)
    return root / "ops" / "runs" / f"{when:%Y-%m}.jsonl"


def append(row: dict[str, Any], *, root: Path, when: datetime | None = None) -> Path:
    """Append one complete row. Raises rather than writing a partial record.

    Returns the file written to, so a caller can cite it.
    """
    missing = [key for key in REQUIRED if key not in row]
    if missing:
        raise ValueError(f"a ledger row needs {missing}; an incomplete row is not written")
    if row["outcome"] not in OUTCOMES:
        raise ValueError(f"unknown outcome {row['outcome']!r}; expected one of {sorted(OUTCOMES)}")

    path = ledger_path(root, when)
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(row, ensure_ascii=False, sort_keys=True)
    # newline="\n" so the ledger reads identically on Windows and macOS (ADR-0002, point 2).
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    return path
