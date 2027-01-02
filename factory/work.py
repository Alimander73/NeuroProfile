"""What the factory does tonight, **derived from the repository and not from a list**.

`ADR-0004` point 11 gives the schedule to the operator; this module gives it something to run.
Owner's decision of 2027-01-02, issue `#227`: *a rule, not a queue.*

**Why a rule.** A queue is a list somebody fills, which is the owner back in the loop writing at
18:00 what he used to type at 21:00. The one agent that exists verifies pull requests against
`docs/process/definition-of-done.md`, so its work is **already written down** - every open pull
request it has not reported on. A list holds what was true when it was written; a query holds what
is true tonight.

**Why this is not the general mechanism.** `ADR-0004` point 12 refuses a catalogue of agents with
no tasks, *"because a role with no task is a role nobody has had to specify"*. The same reasoning
refuses a queue today: there is one kind of work. An agent with no deriver here is **refused with a
message saying `--task` is required for it**, and that refusal is where a queue arrives when a
second kind of work does.

**Why the heading and not the author.** The factory runs `gh` under the owner's own credentials, so
every comment it leaves is authored by the owner - verified on `#90`, whose factory report reads
`author=Alimander73`. The author therefore cannot mark a report. The **derived task names the
heading** the agent must open its comment with, and this module looks for that heading, so the
marker belongs to the mechanism rather than to the agent's discretion.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

from factory.orchestrator import Runner

__all__ = [
    "DERIVERS",
    "NOTHING_TO_DO",
    "heading_for",
    "open_pull_requests",
    "reported_on",
    "task_for",
    "tonights_task",
]

NOTHING_TO_DO = ""
"""What a deriver returns when the repository asks for nothing.

An empty task is **not** a refusal and `run.py` exits `0` on it: a scheduler that reads `1` on
every quiet night learns nothing from the one night a gate really refuses.
"""

HEADING = "## QA report: #{number} against the definition of done"
"""The first line the agent's comment must carry, named in the task and looked for here.

Copied from what the 2026-12-15 run wrote of its own accord on `#90`, so the marker is the shape
the agent already produced rather than one invented for this module to find.
"""


def heading_for(number: int) -> str:
    """The marker for one pull request."""
    return HEADING.format(number=number)


def task_for(number: int) -> str:
    """The sentence the agent is launched with.

    It is this module's and not the operator's, which is the whole point of the issue: the operator
    schedules, and what runs is derived. The wording follows the 2026-12-15 task that finished in
    eleven turns, with the heading added so that tonight's run can tell tomorrow's it is done.
    """
    return (
        f"Verify pull request #{number} against docs/process/definition-of-done.md and the "
        "criteria it cites, and report what you find as a comment on that pull request. Begin the "
        f"comment with this heading exactly: {heading_for(number)}. Never approve, merge or close "
        "it."
    )


def _json(runner: Runner, argv: Sequence[str], root: Path) -> object:
    """Run `gh` and parse its JSON, treating any failure as *nothing to go on*.

    A deriver that guessed on a failed call would invent work. `ADR-0004`'s direction here is the
    same as `gates.py`'s: **stop rather than guess**, which for a deriver means deriving nothing and
    letting the night pass.
    """
    try:
        finished = runner(list(argv), cwd=root)
    except OSError:
        # The command is not there at all - PATH could not resolve it, so the child never
        # started. `gates.check`'s eleventh gate refuses a run for this before the deriver is
        # reached, and this is the second line of that defence: a tool that disappears between
        # the gate and the call stops the night rather than ending it in a traceback.
        return None
    if finished.returncode != 0:
        return None
    try:
        return json.loads(finished.stdout or "null")
    except json.JSONDecodeError:
        return None


def open_pull_requests(root: Path, *, runner: Runner) -> tuple[int, ...]:
    """Every open pull request, **oldest first**, drafts left out.

    Oldest first because a report that arrives late is worth less than one that arrives at all, and
    the per-day ceiling means some nights will not reach the end of the list. Drafts are left out
    because a draft is an author saying the work is not ready to be read.
    """
    listed = _json(
        runner,
        ["gh", "pr", "list", "--state", "open", "--limit", "50", "--json", "number,isDraft"],
        root,
    )
    if not isinstance(listed, list):
        return ()
    numbers = [
        int(one["number"])
        for one in listed
        if isinstance(one, dict) and not one.get("isDraft", False) and "number" in one
    ]
    return tuple(sorted(numbers))


def reported_on(root: Path, number: int, *, runner: Runner) -> bool:
    """Whether a report for this pull request is already on it.

    Unreadable comments count as **reported**, so a `gh` that fails makes the night quiet rather
    than making it duplicate a report that may be there. The conservative direction for a brake is
    the one that does less.
    """
    seen = _json(runner, ["gh", "pr", "view", str(number), "--json", "comments"], root)
    if not isinstance(seen, dict):
        return True
    comments = seen.get("comments")
    if not isinstance(comments, list):
        return True
    marker = heading_for(number)
    return any(
        isinstance(one, dict) and str(one.get("body", "")).lstrip().startswith(marker)
        for one in comments
    )


def _pull_requests_to_review(root: Path, *, runner: Runner) -> str:
    """The reviewer's rule: the oldest open pull request carrying no report."""
    for number in open_pull_requests(root, runner=runner):
        if not reported_on(root, number, runner=runner):
            return task_for(number)
    return NOTHING_TO_DO


DERIVERS: Mapping[str, Callable[..., str]] = {
    "qa-validation-engineer": _pull_requests_to_review,
}
"""Which agents have work that can be derived, and how.

One entry, deliberately. `docs/process/agents.md` lists six further roles as `planned`, and none of
their work is derivable from the repository's state - *"write story #230"* is not a query over
anything. They arrive with `--task`, or with the queue this map's absence of them argues for.
"""


class NoDeriver(Exception):
    """An agent whose work is not derivable, named rather than silently given nothing."""


def tonights_task(root: Path, agent: str, *, runner: Runner) -> str:
    """What `agent` should do tonight, or `NOTHING_TO_DO`.

    Raises `NoDeriver` for an agent with no rule, because deriving nothing and having no rule are
    opposite facts: the first means the repository is quiet and the second means nobody has said
    what this agent's nights are for.
    """
    deriver = DERIVERS.get(agent)
    if deriver is None:
        raise NoDeriver(
            f"{agent} has no rule for deriving its own work, so --task is required for it. "
            f"Only {sorted(DERIVERS)} can be launched with --derive (ADR-0004 point 12: the "
            "general queue waits for a second kind of work)."
        )
    return deriver(root, runner=runner)
