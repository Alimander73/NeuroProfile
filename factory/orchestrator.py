"""The orchestrator: the seven steps of one factory run.

`ADR-0004`'s 2026-12-13 amendment, point 4, says what this is and what it is not. It checks the
gates of ``factory/budgets.yaml``, opens a worktree, launches the agent with its limits, keeps the
trace, closes the worktree, opens the pull request if the run succeeded and ``auto_pr`` is on, and
appends one ledger row. Left out, each for its own reason: auto-merge, the trust ladder, the queue,
automated evals and telemetry.

It is **a wrapper around the Claude Code CLI in headless mode**, reimplemented in Python because
`ADR-0002` reserves Node for ``web/``. The reference's TypeScript was read, not ported.

**Why this module has to exist at all.** ``.claude/hooks/guard_paths.py`` returns 0 before parsing
anything when ``FACTORY_AGENT`` is absent from the environment, and nothing else in this repository
sets that variable. Until this module ran, every declared ``write_paths``, every refused command and
every gate of `ADR-0004` was prose. This is the piece that wakes the guard.

Five details are copied from the reference verbatim, because each is operational scar tissue and
none is inferable (same amendment, point 5):

1. ``FACTORY_AGENT`` in the child's environment.
2. **A shell that is not the person's**, because their shell's aliases broke runs upstream.
   Here that is the allowlist ``PASSED_THROUGH``: the child's environment is built rather than
   inherited, so ``SHELL``, ``ZDOTDIR``, ``BASH_ENV`` and ``ENV`` never reach it. Removing
   variables rather than setting a shell path keeps it portable, which ``/bin/sh`` would not.
3. One retry when authentication fails, because an interactive session rotates the token.
4. The worktree cut from ``origin/main`` and **not** ``HEAD``. **Since 2026-12-22 and issue
   `#103` that detail has a check behind it**: this module reads the launching checkout's ``HEAD``
   and the commit the worktree would be cut from, and the tenth gate refuses the run when they
   differ. ``factory/run.py`` imports this module from the checkout it sits in, so without that
   gate a run could be decided by one commit and executed against another - which happened, read as
   allowed, and would have produced a row that looked right and proved nothing.
5. A merge commit, never a squash — which lives in the pull request this opens, not in the merge,
   since nothing here merges (`ADR-0004` point 9: ``auto_merge: false``).

**An agent's work is committed before its worktree goes, since 2026-12-22 and issue `#106`.** The
fire drill wrote a logbook entry that no longer existed when the run ended: the agent wrote it, did
not commit it - correctly, since point 6 refuses it ``git push`` - and `close_workspace` removed the
worktree with the file inside, so step 6 pushed an empty branch and opened nothing. The agent's
definition now tells it to commit its own work and `rescue_work` holds when that instruction is
forgotten, which is the same pair the guard and the definition already form.

**A refusal of the guard's reaches the row, since 2026-12-22 and issue `#101`.** The guard runs
inside the child, so this module never sees a denial happen; what it does is name the file the guard
appends to (``FACTORY_DENIAL_LOG``) and count its lines when the run is over. That file lives beside
the trace and **not** inside the worktree, because `close_workspace` removes the worktree before the
row is built: a log deleted by the run that produced it would make every refused run read zero.

**Nothing runs through a shell.** Every child process is an argument list, so there is no quoting to
get wrong and no place for an interpolated task string to become a command.

**The flags are verified, since 2026-12-14 and issue #87.** They were taken from the reference's
``buildCommand`` and had never been executed; installing Claude Code 2.1.346 on the declared machine
showed that ``--max-turns`` is not a flag of this CLI at all, so every command built before that day
would have been rejected before the agent did anything. They stay collected in ``FLAGS``, and
``test_every_flag_the_orchestrator_emits_is_one_the_cli_knows`` now reads ``claude --help`` and
fails on anything this module names that the CLI does not know. That test skips where the CLI is
absent, which is every CI runner, and runs on the declared machine - the only one that launches
anything (`ADR-0005`).
"""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from secrets import token_hex
from typing import Any

import yaml
from factory import gates, ledger

Completed = subprocess.CompletedProcess[str]
Runner = Callable[..., Completed]
Which = Callable[[str], str | None]

# The CLI's flag names, in one place, and **verified** against Claude Code 2.1.346 on the declared
# machine on 2026-12-14 (issue #87): `test_every_flag_the_orchestrator_emits_is_one_the_cli_knows`
# reads `claude --help` and fails on anything this mapping names that the CLI does not.
#
# `--max-turns` was here until that reading and **is not a flag of this CLI** - `claude --help |
# grep -i turn` returns six lines and none of them is an option - so every command built before the
# fix would have been rejected before the agent did anything. `max_turns_per_run` stays declared in
# factory/budgets.yaml; what it has no longer is a pre-run enforcer, which that file now says.
FLAGS: dict[str, str] = {
    "agent": "--agent",
    "model": "--model",
    "max_usd": "--max-budget-usd",
    "permission_mode": "--permission-mode",
    "allowed_tools": "--allowed-tools",
    "denied_tools": "--disallowed-tools",
}

# The only environment variables the child inherits. Everything else is dropped, which is how
# "a shell that is not the person's" is implemented here. HOME and its Windows equivalents stay
# because that is where the CLI's own credentials live; nothing in this list is a secret of this
# repository's, and `.secrets/` is never read.
PASSED_THROUGH: tuple[str, ...] = (
    "PATH",
    "HOME",
    # 2026-12-14, issue #93: the factory's first real run failed with
    # `"api_error":"no_credential"` while the CLI was in fact logged in, because HOME alone does
    # not let it read its credential. Measured against Claude Code 2.1.346 - same binary, same
    # flags, same directory, changing only the environment:
    #   env -i PATH=.. HOME=.. TMPDIR=.. LANG=..          -> no_credential, "Not logged in"
    #   env -i PATH=.. HOME=.. TMPDIR=.. LANG=.. USER=..  -> answered, usd 0.0845215
    # The macOS keychain lookup wants the username. A third probe that added LOGNAME as well
    # changed nothing, so LOGNAME is not passed.
    #
    # The Windows counterpart USERNAME is deliberately absent: nothing has measured it, and
    # `ADR-0005` means only the declared machine launches anything - today a Mac - so on Windows
    # this line is unreachable rather than wrong. The day that host changes, this is where to look.
    "USER",
    "USERPROFILE",
    "HOMEDRIVE",
    "HOMEPATH",
    "SYSTEMROOT",
    "WINDIR",
    "COMSPEC",
    "PATHEXT",
    "APPDATA",
    "LOCALAPPDATA",
    "PROGRAMDATA",
    "TEMP",
    "TMP",
    "TMPDIR",
    "LANG",
    "LC_ALL",
)

# A run whose authentication failed is retried once, and only once (reference detail 3).
AUTH_MARKERS: tuple[str, ...] = (
    "authentication",
    "unauthorized",
    "not logged in",
    "invalid api key",
)


class Refused(Exception):
    """The run was not started. Carries the reasons, which are the point of refusing."""

    def __init__(self, reasons: Sequence[str]) -> None:
        super().__init__("; ".join(reasons))
        self.reasons = tuple(reasons)


@dataclass(frozen=True)
class Plan:
    """Everything a run would do, before any of it is done. `--dry-run` prints this and stops."""

    agent: str
    task: str
    run_id: str
    branch: str
    worktree: Path
    command: tuple[str, ...]
    env: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Report:
    """What a run did, and where to read the evidence."""

    plan: Plan
    outcome: str
    row: dict[str, Any]
    ledger_row: Path | None
    pull_request: str
    trace: Path | None
    # What the gates said. On a real run this is always allowed, because a refusal raises; on a
    # dry run it is the answer the operator asked for, which is why it is here and not only in the
    # exception.
    verdict: gates.Verdict = gates.Verdict()


def _runner(
    argv: Sequence[str], *, cwd: Path | None = None, env: Mapping[str, str] | None = None
) -> Completed:
    """The default child-process runner. Never a shell: an argument list, always."""
    return subprocess.run(  # noqa: S603 - every argv here is built from declared values
        list(argv),
        cwd=None if cwd is None else str(cwd),
        env=None if env is None else dict(env),
        capture_output=True,
        text=True,
        check=False,
    )


REQUIRED_COMMANDS: tuple[str, ...] = ("git", "gh", "claude")
"""Every command a run executes, in one place so a gate can look for them before one starts.

Read off the modules rather than guessed: `git` for the worktree and the branch, `gh` for the pull
request (`auto_pr`) and for what `factory/work.py` derives, `claude` for the agent itself.

Issue `#229` is why this exists. The first scheduled launch died with
``FileNotFoundError: 'gh'``: **launchd hands a job an empty PATH**, and the factory had never run
from anywhere but a terminal, where `gh` is always there. The `auto_pr` step would have failed the
same way - it had been latent since the orchestrator was written, and only a run nobody launched
by hand could find it.
"""


def tools_missing(*, which: Which = shutil.which) -> tuple[str, ...]:
    """Which of `REQUIRED_COMMANDS` PATH cannot resolve, as an observation for `gates.check`.

    Injectable all the way up through `start` and `status`, and the first version of this was
    not: it looked PATH up here and CI has no `claude`, so every orchestrator test refused on
    three platforms while passing on the developer's machine. That is the **same defect gate 11
    exists to catch**, one layer up - a lookup of the world buried where a caller cannot see it -
    and `gates.py` had already written the rule down: *observations are arguments*.
    """
    return tuple(name for name in REQUIRED_COMMANDS if which(name) is None)


child_runner: Runner = _runner
"""The same child-process runner, under a public name.

`factory/work.py` needs it and reaching for `_runner` across modules would be importing a private
name; duplicating the eight lines would be two runners to keep in step. One name, said out loud.
"""


def load_budgets(root: Path) -> dict[str, Any]:
    """`factory/budgets.yaml`, parsed. `safe_load` only: a budget is data, not code."""
    text = (root / "factory" / "budgets.yaml").read_text(encoding="utf-8")
    parsed = yaml.safe_load(text)
    if not isinstance(parsed, dict):
        raise Refused(("factory/budgets.yaml does not parse as a mapping",))
    return parsed


def read_ledger(root: Path, *, when: datetime | None = None) -> list[dict[str, Any]]:
    """This month's rows. A row that is not JSON refuses the run rather than being skipped: a row
    the budget cannot read is a row the budget does not count, which is `ADR-0005`'s silent
    undercount."""
    path = ledger.ledger_path(root, when)
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError as error:
            raise Refused((f"{path.name} line {number} is not JSON ({error})",)) from error
        if not isinstance(parsed, dict):
            raise Refused((f"{path.name} line {number} is not an object",))
        rows.append(parsed)
    return rows


def runs_in_flight(root: Path, *, runner: Runner = _runner) -> int:
    """How many agent worktrees are open, read from git rather than from a lock file.

    A lock file goes stale when a run is killed; a worktree does not lie about being there. The
    cost is the other direction: a crashed run leaves its worktree and the next run is refused
    until a person removes it. That is the conservative direction for a brake, and `--status`
    shows it.
    """
    listed = runner(["git", "worktree", "list", "--porcelain"], cwd=root)
    if listed.returncode != 0:
        raise Refused(
            (f"git worktree list failed, so concurrency cannot be read: {listed.stderr.strip()}",)
        )
    return sum(
        1 for line in listed.stdout.splitlines() if line.startswith("branch refs/heads/agent/")
    )


def fetch_main(root: Path, *, runner: Runner = _runner) -> bool:
    """Refreshes ``origin/main``, and says whether it worked.

    **This is step 1 and not step 2**, since issue `#103`. It used to live inside `open_workspace`,
    which runs after the gates; but the tenth gate compares the launching checkout with the commit
    the worktree will be cut from, and on 2026-12-22 both the working tree and the unrefreshed
    local ref were at the same old commit. A gate reading a ref nobody fetched would have called
    them equal and allowed the run, which is the lie it exists to stop.

    It returns rather than raises because a failed fetch is **a refusal with a reason**, not an
    exception: the caller passes `None` for the commit it could not read and the gate says so.
    """
    return runner(["git", "fetch", "origin", "main"], cwd=root).returncode == 0


def read_commit(root: Path, revision: str, *, runner: Runner = _runner) -> str | None:
    """What `revision` resolves to, or `None` when it cannot be read at all."""
    read = runner(["git", "rev-parse", revision], cwd=root)
    if read.returncode != 0:
        return None
    return read.stdout.strip() or None


def new_run_id(*, now: datetime | None = None) -> str:
    """Sortable, unique, and the suffix of the branch `ADR-0001` names: `agent/<agent>/<run_id>`."""
    moment = now or datetime.now(UTC)
    return f"{moment:%Y%m%dT%H%M%S}-{token_hex(2)}"


def build_command(budgets: Mapping[str, Any], agent: str, task: str) -> tuple[str, ...]:
    """`claude -p <task> --agent … --setting-sources project --strict-mcp-config`.

    `--setting-sources project` and `--strict-mcp-config` are not decoration: they are what keeps a
    run reading this repository's declared configuration and not whatever the launching user happens
    to have in their own.
    """
    settings = budgets["global"]
    entry = budgets["agents"][agent]
    model = entry.get("model") or settings.get("default_model")
    permission_mode = entry.get("permission_mode")
    if not permission_mode:
        raise Refused(
            (
                f"{agent} declares no permission_mode, and the CLI's default"
                " is not this file's to assume",
            )
        )
    argv: list[str] = ["claude", "-p", task, FLAGS["agent"], agent]
    argv += [FLAGS["model"], str(model)]
    argv += [FLAGS["max_usd"], str(entry["max_usd_per_run"])]
    argv += [FLAGS["permission_mode"], str(permission_mode)]
    # Both options are variadic - `--allowed-tools <tools...>` - so each tool is its own argument.
    # Comma-joined they become one tool named "Read,Grep,Glob,Bash,Write", which grants nothing.
    # Safe because every list below is followed by another option, so the variadic stops there.
    allowed = entry.get("allowed_tools") or []
    if allowed:
        argv += [FLAGS["allowed_tools"], *(str(tool) for tool in allowed)]
    denied = entry.get("denied_tools") or []
    if denied:
        argv += [FLAGS["denied_tools"], *(str(tool) for tool in denied)]
    argv += ["--setting-sources", "project", "--strict-mcp-config", "--output-format", "json"]
    return tuple(argv)


def uncommitted(worktree: Path, *, runner: Runner = _runner) -> bool:
    """Whether the run's worktree still holds work nobody saved.

    **It fails closed**, like everything else here that cannot read what it needs: a `git status`
    that does not answer is treated as work to save. An empty commit costs a line in the log; the
    other direction cost `#105` a recovery from a transcript the repository does not version.
    """
    listed = runner(["git", "status", "--porcelain"], cwd=worktree)
    if listed.returncode != 0:
        return True
    return bool(listed.stdout.strip())


def rescue_work(plan: Plan, *, runner: Runner = _runner) -> bool:
    """Step 5½: commit what the agent left behind, and say whether it had to.

    `#106`. The agent's definition now tells it to commit its own work, so this is the mechanism
    behind that instruction and not a replacement for it: when the agent did its part there is
    nothing here to do, and the message a person reads is the one whoever did the work wrote.

    The message of a rescue says it is a rescue, in `CLAUDE.md`'s format for an autonomous agent
    run - ``<agent>: subject`` - a rule that until this function had no reader at all.
    """
    if not uncommitted(plan.worktree, runner=runner):
        return False
    if runner(["git", "add", "-A"], cwd=plan.worktree).returncode != 0:
        return False
    message = (
        f"{plan.agent}: work of run {plan.run_id} rescued by the orchestrator\n\n"
        f"The agent left this uncommitted and the worktree was about to be removed, which "
        f"would have taken it with it (issue #106). Task: {plan.task}"
    )
    return runner(["git", "commit", "-m", message], cwd=plan.worktree).returncode == 0


def commits_on_branch(root: Path, plan: Plan, *, runner: Runner = _runner) -> int:
    """How many commits the run's branch carries beyond the commit it was cut from.

    Counted against ``origin/main`` and not against the launching checkout's ``HEAD``, which is a
    different commit by construction the moment anything has been merged (`#103`). Unreadable
    counts as zero: this number is a claim about work, and claiming work nobody can count would be
    the wrong direction for a record.
    """
    counted = runner(["git", "rev-list", "--count", f"origin/main..{plan.branch}"], cwd=root)
    if counted.returncode != 0:
        return 0
    try:
        return int(counted.stdout.strip())
    except ValueError:
        return 0


def denial_log_path(root: Path, run_id: str) -> Path:
    """Where the guard appends its refusals, and where this module reads them from.

    Under ``ops/traces/`` and in the **main checkout**, for two reasons that pull the same way:
    `close_workspace` removes the worktree before the row is built, so a log inside it would be
    deleted by the run that produced it; and ``ops/runs/`` is the guard's protected path, which
    stays exactly the ledger.
    """
    return root / "ops" / "traces" / f"{run_id}.denials.jsonl"


def child_env(
    budgets: Mapping[str, Any],
    agent: str,
    worktree: Path,
    *,
    run_id: str,
    denial_log: Path,
    parent: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """The child's whole environment, built rather than inherited.

    ``FACTORY_REPO`` is the **worktree** and not the main checkout, because the guard resolves every
    path against it: an agent working in its worktree must have that worktree as its repository, or
    every legitimate write would look like an escape.

    ``FACTORY_DENIAL_LOG`` is the opposite: an absolute path **outside** the worktree, because the
    worktree is removed at the end of the run and the record has to outlive it (issue ``#101``).
    """
    source = os.environ if parent is None else parent
    entry = budgets["agents"][agent]
    env = {key: source[key] for key in PASSED_THROUGH if key in source}
    env["FACTORY_AGENT"] = agent
    env["FACTORY_REPO"] = str(worktree)
    env["FACTORY_WRITE_PATHS"] = json.dumps(list(entry.get("write_paths") or []))
    env["FACTORY_NETWORK"] = "true" if entry.get("network") is True else "false"
    env["FACTORY_RUN_ID"] = run_id
    env["FACTORY_DENIAL_LOG"] = str(denial_log)
    return env


def plan_run(
    root: Path,
    budgets: Mapping[str, Any],
    agent: str,
    task: str,
    *,
    run_id: str,
    parent_env: Mapping[str, str] | None = None,
) -> Plan:
    branch = f"agent/{agent}/{run_id}"
    worktree = root / ".worktrees" / run_id
    return Plan(
        agent=agent,
        task=task,
        run_id=run_id,
        branch=branch,
        worktree=worktree,
        command=build_command(budgets, agent, task),
        env=child_env(
            budgets,
            agent,
            worktree,
            run_id=run_id,
            denial_log=denial_log_path(root, run_id),
            parent=parent_env,
        ),
    )


def open_workspace(root: Path, plan: Plan, *, runner: Runner = _runner) -> None:
    """One run, one worktree, one branch (`ADR-0004` point 7), cut from `origin/main` and not
    `HEAD` (reference detail 4): a run must not inherit whatever the launching checkout happens to
    have half-finished.

    The `git fetch` that used to open this function moved to `fetch_main`, in front of the gates,
    with issue `#103`. Nothing here re-fetches: `start` has already refreshed the ref, and the gate
    has already refused the run if it could not.
    """
    added = runner(
        ["git", "worktree", "add", "-b", plan.branch, str(plan.worktree), "origin/main"],
        cwd=root,
    )
    if added.returncode != 0:
        raise Refused((f"git worktree add failed: {added.stderr.strip()}",))


def close_workspace(root: Path, plan: Plan, *, runner: Runner = _runner) -> None:
    """Removes the worktree and leaves the branch. The branch is the work; the worktree was only
    the place it happened."""
    runner(["git", "worktree", "remove", "--force", str(plan.worktree)], cwd=root)


def execute(plan: Plan, *, runner: Runner = _runner) -> Completed:
    """Launch the agent, retrying once and only once when authentication failed."""
    first = runner(plan.command, cwd=plan.worktree, env=plan.env)
    if first.returncode != 0 and _looks_like_auth(first):
        return runner(plan.command, cwd=plan.worktree, env=plan.env)
    return first


def _looks_like_auth(result: Completed) -> bool:
    text = f"{result.stdout}\n{result.stderr}".casefold()
    return any(marker in text for marker in AUTH_MARKERS)


def metrics(result: Completed, budgets: Mapping[str, Any], agent: str) -> tuple[float, int, bool]:
    """`(usd, turns, reported)` from the CLI's JSON.

    When the CLI reports nothing usable, the cost recorded is the agent's ``max_usd_per_run`` — the
    ceiling the CLI itself was given — and ``reported`` is False. **An upper bound is written rather
    than a zero**, because a budget that undercounts is the failure `ADR-0005` is about and a budget
    that overcounts only refuses too early. The flag travels into the row so that nobody later
    quotes the bound as a measurement.
    """
    entry = budgets["agents"][agent]
    try:
        payload = json.loads(result.stdout)
    except (json.JSONDecodeError, TypeError):
        return float(entry["max_usd_per_run"]), 0, False
    if not isinstance(payload, dict):
        return float(entry["max_usd_per_run"]), 0, False
    usd = payload.get("total_cost_usd")
    turns = payload.get("num_turns")
    if not isinstance(usd, int | float) or isinstance(usd, bool):
        return float(entry["max_usd_per_run"]), 0, False
    return float(usd), int(turns) if isinstance(turns, int) else 0, True


def denials_recorded(path: Path) -> list[dict[str, Any]]:
    """Every refusal the guard wrote for this run, in the order it wrote them.

    A line that is not JSON is **kept and counted** rather than skipped, carrying the fact that it
    could not be read as its reason. The direction is deliberate: under-reporting refusals is the
    failure this field exists to make impossible, and a line nobody can parse is still a line the
    guard only writes when it has refused something.
    """
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError:
            parsed = None
        if not isinstance(parsed, dict):
            parsed = {"reason": f"line {number} of the denial log is not json, and is kept as such"}
        rows.append(parsed)
    return rows


def cli_denials(result: Completed) -> int | None:
    """How many denials the CLI itself reported, or ``None`` when it reported nothing usable.

    Kept beside the guard's own count rather than instead of it (the owner's decision of
    2026-12-22). Whether a ``PreToolUse`` hook exiting 2 is counted in this field has never been
    measured and cannot be read from the installed binary, so the two figures in one row are what
    measures it. ``None`` and ``0`` are kept apart on purpose: a CLI that said nothing recorded as
    a CLI that said zero would make that comparison say the opposite of the truth.
    """
    try:
        payload = json.loads(result.stdout)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(payload, dict):
        return None
    denials = payload.get("permission_denials")
    return len(denials) if isinstance(denials, list) else None


def classify(result: Completed, *, reported: bool) -> str:
    """One of `factory.ledger.OUTCOMES`. `cut_by_budget` and `cut_by_turns` are the CLI's to
    report; until a real run shows how it reports them, a non-zero exit is `failed` and nothing
    here guesses which ceiling it hit."""
    if result.returncode == 0:
        return "finished"
    if not reported and _looks_like_auth(result):
        return "failed"
    return "failed"


def open_pull_request(plan: Plan, *, root: Path, runner: Runner = _runner) -> str:
    """`auto_pr: true` (ADR-0004 point 9): an agent may open a pull request, and nothing merges."""
    pushed = runner(["git", "push", "-u", "origin", plan.branch], cwd=root)
    if pushed.returncode != 0:
        return ""
    created = runner(
        [
            "gh",
            "pr",
            "create",
            "--base",
            "main",
            "--head",
            plan.branch,
            "--title",
            f"{plan.agent}: {plan.task}",
            "--body",
            f"Opened by a factory run. Agent `{plan.agent}`, run `{plan.run_id}`, "
            f"task `{plan.task}`. Its ledger row is in `ops/runs/`.",
        ],
        cwd=root,
    )
    return created.stdout.strip() if created.returncode == 0 else ""


def start(
    *,
    root: Path,
    agent: str,
    task: str,
    now: datetime | None = None,
    host: str | None = None,
    runner: Runner = _runner,
    which: Which = shutil.which,
    parent_env: Mapping[str, str] | None = None,
    dry_run: bool = False,
) -> Report:
    """The seven steps. Raises `Refused` before step 2 if any gate refuses.

    A refused run writes **no ledger row**: the ledger records runs, and a run that never started
    is not one. The refusal goes to the operator, with its reasons.
    """
    moment = now or datetime.now(UTC)
    machine = host or platform.node()
    budgets = load_budgets(root)

    # Step 1: the gates. The remote ref is refreshed first and read second, because the tenth gate
    # compares this checkout with the commit `open_workspace` is about to cut the worktree from
    # (issue #103). A fetch that failed passes None rather than the stale ref: the ref that was not
    # refreshed is indistinguishable from a correct one, which is the state the incident happened
    # in. `--dry-run` goes through here too, and rehearses the same comparison a run would make.
    refreshed = fetch_main(root, runner=runner)
    verdict = gates.check(
        budgets=budgets,
        agent=agent,
        now=moment,
        host=machine,
        rows=read_ledger(root, when=moment),
        stopped=(root / str(budgets["global"].get("stop_file", "factory/STOP"))).exists(),
        runs_in_flight=runs_in_flight(root, runner=runner),
        launching_commit=read_commit(root, "HEAD", runner=runner),
        run_commit=read_commit(root, "origin/main", runner=runner) if refreshed else None,
        missing_tools=tools_missing(which=which),
    )
    # `--dry-run` launches nothing, so for it a refusal is an answer and not a stop: ADR-0005
    # point 4 keeps the machine that is not the declared one able to ask. The plan is built and the
    # verdict travels with it.
    plan = plan_run(
        root, budgets, agent, task, run_id=new_run_id(now=moment), parent_env=parent_env
    )
    if dry_run:
        return Report(
            plan=plan,
            outcome="stopped",
            row={},
            ledger_row=None,
            pull_request="",
            trace=None,
            verdict=verdict,
        )
    if not verdict.allowed:
        raise Refused(verdict.reasons)

    # Steps 2 to 5.
    started = datetime.now(UTC)
    open_workspace(root, plan, runner=runner)
    try:
        result = execute(plan, runner=runner)
        trace = keep_trace(root, plan, result)
    finally:
        # Step 5½, and it is inside the `finally` on purpose (issue #106): a worktree removed
        # before what it holds is saved takes the work with it, and that is true of a launch that
        # raised as much as of one that returned. The drill of 2026-12-22 lost its logbook entry
        # exactly here.
        rescue_work(plan, runner=runner)
        close_workspace(root, plan, runner=runner)
    finished = datetime.now(UTC)

    usd, turns, reported = metrics(result, budgets, agent)
    outcome = classify(result, reported=reported)
    refusals = denials_recorded(denial_log_path(root, plan.run_id))
    # Counted after the worktree is gone, which is harmless: the branch is the work, the worktree
    # was only the place it happened.
    commits = commits_on_branch(root, plan, runner=runner)

    # Step 6: the pull request, if the run succeeded and the budget allows it.
    pull_request = ""
    if outcome == "finished" and budgets["global"].get("auto_pr") is True:
        pull_request = open_pull_request(plan, root=root, runner=runner)

    # Step 7: exactly one ledger row, with the machine it ran on (ADR-0005 point 3).
    row: dict[str, Any] = {
        "run_id": plan.run_id,
        "agent": agent,
        "task": task,
        "branch": plan.branch,
        "started": f"{started:%Y-%m-%dT%H:%M:%SZ}",
        "finished": f"{finished:%Y-%m-%dT%H:%M:%SZ}",
        "outcome": outcome,
        "turns": turns,
        "usd": usd,
        "host": machine,
        "metrics_reported": reported,
        "pull_request": pull_request,
        # ADR-0004, "What to watch", and issue #101. The guard's own count is the repository's;
        # the CLI's figure sits beside it, unmixed, so the two can be compared.
        "denials": len(refusals),
        "denial_reasons": [str(refusal.get("reason", "")) for refusal in refusals],
        "cli_permission_denials": cli_denials(result),
        # Issue #106. Zero is a claim - the run produced nothing - and absence is not, which is why
        # this is required rather than written only when there is work to report.
        "commits": commits,
    }
    return Report(
        plan=plan,
        outcome=outcome,
        row=row,
        ledger_row=ledger.append(row, root=root, when=moment),
        pull_request=pull_request,
        trace=trace,
    )


def keep_trace(root: Path, plan: Plan, result: Completed) -> Path:
    """Step 4. The trace is what a person reads when a row says `failed`.

    It is written under `ops/traces/`, beside the ledger and outside `ops/runs/`, so that the
    protected path stays exactly the ledger.
    """
    path = root / "ops" / "traces" / f"{plan.run_id}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    body = (
        f"run_id: {plan.run_id}\nagent: {plan.agent}\ntask: {plan.task}\n"
        f"branch: {plan.branch}\ncommand: {' '.join(plan.command)}\n"
        f"exit: {result.returncode}\n\n--- stdout ---\n{result.stdout}\n"
        f"--- stderr ---\n{result.stderr}\n"
    )
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(body)
    return path


def status(
    *,
    root: Path,
    agent: str,
    now: datetime | None = None,
    host: str | None = None,
    runner: Runner = _runner,
    which: Which = shutil.which,
) -> tuple[gates.Verdict, list[dict[str, Any]]]:
    """What the gates would say, and this month's rows. Launches nothing (`ADR-0005` point 4:
    the gate is on launching, not on the command, so the other machine may always ask).

    **It reaches no network**, which is the one way it differs from `start` since issue `#103`: it
    compares the commits this checkout already knows rather than fetching first, because the
    machine that is not the declared one may have no network and point 4 keeps it able to ask. So a
    `--status` that says *allowed* is an answer about the world as this checkout sees it, and the
    refresh belongs to the two invocations that rehearse or perform a `git worktree add`.
    """
    moment = now or datetime.now(UTC)
    budgets = load_budgets(root)
    rows = read_ledger(root, when=moment)
    verdict = gates.check(
        budgets=budgets,
        agent=agent,
        now=moment,
        host=host or platform.node(),
        rows=rows,
        stopped=(root / str(budgets["global"].get("stop_file", "factory/STOP"))).exists(),
        runs_in_flight=runs_in_flight(root, runner=runner),
        launching_commit=read_commit(root, "HEAD", runner=runner),
        run_commit=read_commit(root, "origin/main", runner=runner),
        missing_tools=tools_missing(which=which),
    )
    return verdict, rows
