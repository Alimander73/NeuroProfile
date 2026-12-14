"""The factory's command: ``uv run python -m factory.run``.

`ADR-0004` point 11: the orchestrator is a plain command, so **scheduling is the operator's and not
the repository's**. `ADR-0002` point 1: it is a Python module and not a script, so the same words
work on Windows and macOS and there is no `.sh` and no `.ps1` to keep in step.

Three invocations, and two of them launch nothing, which `ADR-0005` point 4 requires of the machine
that is not the declared one — *"the gate is on launching, not on the command"*:

``--status``
    What the gates would say right now, and this month's ledger rows.
``--dry-run``
    The whole plan — branch, worktree, argument list, the names of the environment variables the
    child would get — and then it stops.
``--agent <name> --task <text>``
    A run.

Exit codes, because a scheduler reads those and not prose: ``0`` the command did what was asked,
``1`` a gate refused and said why, ``2`` the run started and failed.

**Values are never printed.** ``--dry-run`` prints the *names* of the child's environment variables
and not their contents: the task is the operator's, but `HOME` and `PATH` are not this command's to
echo into a log that a scheduler keeps.
"""

from __future__ import annotations

import argparse
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path

from factory import orchestrator

ROOT = Path(__file__).resolve().parents[1]


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m factory.run",
        description="Launch one supervised factory run (ADR-0004, ADR-0005).",
    )
    parser.add_argument("--agent", help="the key in factory/budgets.yaml to run under")
    parser.add_argument("--task", default="", help="what the agent is asked to do")
    parser.add_argument(
        "--status",
        action="store_true",
        help="print the gates' verdict and this month's rows; launch nothing",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the plan and the command that would run; launch nothing",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="the repository to run in; defaults to the one holding this file",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    options = _parser().parse_args(argv)
    now = datetime.now(UTC)

    if not options.agent:
        print("--agent is required: a run is always a declared agent's run", file=sys.stderr)
        return 1

    if options.status:
        verdict, rows = orchestrator.status(root=options.root, agent=options.agent, now=now)
        print(f"machine: {platform.node()}")
        print(f"agent:   {options.agent}")
        print(f"gates:   {verdict}")
        print(f"rows this month: {len(rows)}")
        for row in rows:
            print(
                f"  {row.get('started', '?')}  {row.get('agent', '?')}"
                f"  {row.get('outcome', '?')}  {row.get('usd', '?')} USD"
                f"  on {row.get('host', '?')}"
            )
        return 0

    if not options.task:
        print(
            "--task is required for a run: an agent is never launched at nothing",
            file=sys.stderr,
        )
        return 1

    try:
        report = orchestrator.start(
            root=options.root,
            agent=options.agent,
            task=options.task,
            now=now,
            dry_run=options.dry_run,
        )
    except orchestrator.Refused as refusal:
        print("refused, and this is why:", file=sys.stderr)
        for reason in refusal.reasons:
            print(f"  - {reason}", file=sys.stderr)
        return 1

    if options.dry_run:
        print(f"agent:    {report.plan.agent}")
        print(f"task:     {report.plan.task}")
        print(f"run_id:   {report.plan.run_id}")
        print(f"branch:   {report.plan.branch}")
        print(f"worktree: {report.plan.worktree}")
        print(f"command:  {' '.join(report.plan.command)}")
        print(f"env:      {', '.join(sorted(report.plan.env))}")
        print(f"gates:    {report.verdict}")
        print("nothing was launched: this was --dry-run")
        return 0 if report.verdict.allowed else 1

    print(f"outcome:  {report.outcome}")
    print(f"ledger:   {report.ledger_row}")
    if report.trace is not None:
        print(f"trace:    {report.trace}")
    if report.pull_request:
        print(f"pull request: {report.pull_request}")
    return 0 if report.outcome == "finished" else 2


if __name__ == "__main__":
    raise SystemExit(main())
