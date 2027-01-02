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
``--agent <name> --derive``
    A run whose task is **derived from the repository**, which is what a scheduled night uses
    (`#227`). With nothing to derive it prints so and exits ``0``: a quiet night is not a refusal.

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

from factory import orchestrator, work

ROOT = Path(__file__).resolve().parents[1]


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m factory.run",
        description="Launch one supervised factory run (ADR-0004, ADR-0005).",
    )
    parser.add_argument("--agent", help="the key in factory/budgets.yaml to run under")
    parser.add_argument("--task", default="", help="what the agent is asked to do")
    parser.add_argument(
        "--derive",
        action="store_true",
        help="derive the task from the repository instead of being given one (issue #227)",
    )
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

    if options.derive and options.task:
        print(
            "--derive and --task contradict each other: one says the repository decides what runs "
            "and the other says the operator does. Give exactly one.",
            file=sys.stderr,
        )
        return 1

    if options.derive:
        # The gates are asked BEFORE the repository is, which issue #229 turned from a tidiness
        # into a rule: the first scheduled launch called `gh` before any gate had run, found no
        # `gh` on launchd's empty PATH, and died with a traceback where a refusal belonged. A
        # night outside the window now also costs no API call at all.
        verdict, _ = orchestrator.status(root=options.root, agent=options.agent, now=now)
        if not verdict.allowed:
            print("refused, and this is why:", file=sys.stderr)
            for reason in verdict.reasons:
                print(f"  - {reason}", file=sys.stderr)
            return 1
        try:
            options.task = work.tonights_task(
                options.root, options.agent, runner=orchestrator.child_runner
            )
        except work.NoDeriver as unknown:
            print(f"refused, and this is why:\n  - {unknown}", file=sys.stderr)
            return 1
        if options.task == work.NOTHING_TO_DO:
            # Exit 0 on purpose. ADR-0004 point 11 hands the schedule to launchd and Task
            # Scheduler, and both keep a log a person reads: a quiet night that looks like a
            # refusal teaches that reader to ignore the one night a gate really refuses.
            print(f"nothing to derive for {options.agent}: the repository is asking for nothing")
            return 0
        print(f"derived: {options.task}")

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
