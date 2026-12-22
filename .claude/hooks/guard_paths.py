"""PreToolUse guard: refuses what ADR-0004 says an agent may not do.

Reads the hook payload as JSON on stdin. Denies with exit code 2 and the reason on stderr,
which is what Claude Code feeds back to the agent that tried.

Four properties this file exists for, in order of importance:

1. **It fails closed.** Any error inside the guard denies the action. A guard that allows
   whatever it failed to understand is decoration (ADR-0004, "What to watch").
2. **It is inert outside a factory run.** With no ``FACTORY_AGENT`` in the environment it exits 0
   before parsing anything at all, so interactive work is untouched and a defect in the parsing
   below cannot block a human.
3. **When it cannot be sure, it refuses.** Case-insensitive prefix matching, resolved symlinks and
   no tilde expansion all err towards denial.
4. **Every refusal states its reason.** A denial an agent cannot act on just gets retried.
5. **Every refusal leaves a record the run outlives.** Added 2026-12-22, issue ``#101``, citing
   ADR-0004's "What to watch": a guard with no proof that it refuses is decoration, and until that
   day nothing outside ``ops/traces/`` - which ``.gitignore`` excludes on purpose - could say that
   this file had ever refused anything. ``deny`` appends one line to ``FACTORY_DENIAL_LOG`` and
   ``factory/orchestrator.py`` counts those lines into the run's ledger row. **The record is
   subordinate to the refusal**: it is written after the reason has already reached the agent, it
   never raises, and a log that cannot be opened leaves the door shut all the same.

What it does **not** cover, written down so that nobody mistakes silence for safety: shell
redirection (``> path``, ``tee path``) is not parsed, so a write performed by the shell is checked
only against the banned-command patterns, not against the protected list. The interpreter escapes
that make that trivial are banned instead.

Environment, set by the orchestrator from ``factory/budgets.yaml``:

``FACTORY_AGENT``
    The agent's name. Absent means this is not a factory run.
``FACTORY_REPO``
    The repository root. Falls back to the payload's ``cwd``.
``FACTORY_WRITE_PATHS``
    JSON array of repository-relative prefixes the agent may write. Absent or empty denies
    every write: an agent with no declared paths has no paths.
``FACTORY_NETWORK``
    ``"true"`` if the budget grants this agent the network. Anything else denies it.
``FACTORY_RUN_ID``
    The run this refusal belongs to, so a line in the log can be tied to a row in ``ops/runs/``.
``FACTORY_DENIAL_LOG``
    Where to append one JSON object per refusal. Absent means nothing is recorded, which is what
    every call outside a factory run does anyway; it is never a licence to allow.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NoReturn

# Refused to every agent, whatever its write paths say (ADR-0004, point 5).
PROTECTED: tuple[tuple[str, str], ...] = (
    (".github/", "an agent does not rewrite the CI that judges its own pull request"),
    ("factory/", "an agent does not rewrite the rules that constrain it"),
    (".claude/", "an agent does not rewrite its own definition"),
    (".git/", "git's own storage is not an agent's to edit"),
    (".secrets/", "secrets are never read and never written"),
    ("ops/runs/", "an agent does not rewrite the record of what it did"),
    ("docs/architecture/adr/", "an accepted decision is not an agent's to change"),
    ("docs/science/", "the open questions and the validation protocol are the owner's"),
    ("tests/", "the splits and the leakage tests are the validation protocol as code"),
)

# Refused commands (ADR-0004, point 6). The reason travels with the pattern because a denial
# without a reason is just a retry.
BANNED: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bgit\s+push\b"), "git push belongs to the orchestrator"),
    (re.compile(r"\bgit\s+(?:checkout|switch)\s+main\b"), "main is not worked on directly"),
    (
        re.compile(r"\brm\s+(?:-[a-zA-Z]*r|--recursive)"),
        "recursive deletion is not permitted",
    ),
    (re.compile(r"\bsudo\b"), "sudo is not permitted"),
    (re.compile(r"\.secrets\b"), "access to secrets is not permitted"),
    (re.compile(r"\bcurl\b[^|]*\|\s*(?:ba)?sh\b"), "download-and-execute is not permitted"),
    (
        re.compile(
            r"(?:^|[;&|(\n]\s*)(?:python[0-9.]*|uv\s+run\s+python)\s+(?:-[a-zA-Z]*\s+)*-c\b"
        ),
        "inline code bypasses every check in this guard; put it in a file",
    ),
    (
        re.compile(
            r"(?:^|[;&|(\n]\s*)(?:uv\s+add|uv\s+pip\s+install|pip[0-9]*\s+install"
            r"|python[0-9.]*\s+-m\s+pip\s+install)\b(?:\s+-{1,2}[\w-]+)*\s+(?!-)[^\s;&|)]"
        ),
        "declare the dependency in pyproject.toml and use `uv sync` with no arguments",
    ),
    (
        re.compile(r"(?:^|[;&|(\n]\s*)(?:uvx\b|pipx\s+run\b)"),
        "running a package that is not declared in pyproject.toml is not permitted",
    ),
    (
        re.compile(r"\bgh\s+pr\s+(?:merge|review|close|ready)\b"),
        "reviewing is reporting: whether a pull request enters is a person's decision",
    ),
)

# Only consulted when the budget withholds the network.
#
# `gh` is named whole, and not by subcommand, decided by the owner on 2026-12-14 (issue #89). Until
# then it was absent, so `network: false` withheld nothing from an agent that reached GitHub through
# `gh api` - the gap found on 2026-12-13 while the first agent was declared, recorded then rather
# than exploited. Every `gh` subcommand that does anything talks to api.github.com, `gh pr view`
# included, so the whole command is what the budget decides; a list of the subcommands that transfer
# data is a list the next subcommand escapes. An agent that needs `gh` declares `network: true`,
# which is what the QA & Validation Engineer does, and that declaration is the whole point.
#
# Like `curl`, the name is anchored to command position, so `FOO=1 gh api` and `xargs gh api` are
# not matched: this guard does not parse the shell, and the limit is the same one its docstring
# states above. Matching a bare `gh` anywhere would refuse `uv run pytest -k gh`, and a guard that
# refuses the test suite is a brick.
NETWORK = re.compile(
    r"(?:^|[;&|(\n]\s*)(?:curl|wget|nc|ncat|telnet|ssh|scp|sftp|rsync|gh)\b"
    r"|\bgit\s+(?:clone|fetch|pull|ls-remote)\b"
)

WRITE_TOOLS = frozenset({"Write", "Edit", "MultiEdit", "NotebookEdit"})


WRITE_TOOLS = frozenset({"Write", "Edit", "MultiEdit", "NotebookEdit"})

# What the call being judged was, for the record a denial leaves. Filled in `main` once the payload
# has parsed, so a denial raised *before* that - the fail-closed ones - records an empty tool and
# detail rather than a wrong one. Module state because `deny` is called from nine places and a
# reason is all any of them has to say.
CONTEXT: dict[str, str] = {}

# A command is quoted in the record, not stored whole: the trace already holds the console output,
# and this file exists to be counted and read, not to grow.
DETAIL_LIMIT = 200


def record_denial(reason: str) -> None:
    """Append one line to this run's denial log. Never raises, and never decides anything.

    By the time this runs the refusal has already been written to stderr and the caller is one
    statement from exiting 2, which is the order the fifth property above depends on. Everything
    here is bookkeeping, so every failure in it is swallowed: a guard that crashed because it could
    not write its own record would refuse the action for the wrong reason, and a guard that let the
    action through would be no guard at all.
    """
    destination = os.environ.get("FACTORY_DENIAL_LOG")
    if not destination:
        return
    try:
        line = json.dumps(
            {
                "at": f"{datetime.now(UTC):%Y-%m-%dT%H:%M:%SZ}",
                "agent": os.environ.get("FACTORY_AGENT", ""),
                "run_id": os.environ.get("FACTORY_RUN_ID", ""),
                "tool": CONTEXT.get("tool", ""),
                "detail": CONTEXT.get("detail", "")[:DETAIL_LIMIT],
                "reason": reason,
            },
            ensure_ascii=False,
            sort_keys=True,
        )
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        # newline="\n" so the orchestrator reads this file identically on Windows and macOS
        # (ADR-0002, point 2), like the ledger it feeds.
        with path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
    except Exception:  # noqa: BLE001, S110 - the refusal is the mechanism; this is only its record
        return


def deny(reason: str) -> NoReturn:
    """Refuse the call. Exit code 2 is what Claude Code reads as "blocked".

    The return type is `NoReturn` deliberately: it states in the signature that no caller ever
    continues past a denial, which is the guard's central property. A type checker then proves it
    rather than a reader assuming it.
    """
    agent = os.environ.get("FACTORY_AGENT", "an agent")
    sys.stderr.write(f"{agent} was refused by ADR-0004: {reason}\n")
    record_denial(reason)
    raise SystemExit(2)


def target_of(tool: str, payload: dict[str, Any]) -> str | None:
    """The path a write-shaped tool call would touch, or None if it names none."""
    tool_input = payload.get("tool_input") or {}
    for key in ("file_path", "notebook_path", "path"):
        value = tool_input.get(key)
        if isinstance(value, str) and value:
            return value
    # A write tool that names no path is a shape this guard does not understand.
    deny(f"{tool} named no path, and an unreadable call is refused rather than allowed")
    return None  # pragma: no cover - deny() has already raised


def relative_within(repo: Path, target: str) -> str:
    """The target as a repository-relative posix path, or a denial if it escapes the repository.

    Tildes are refused rather than expanded: an agent that writes to the home directory has left
    the repository, which is the thing being checked.
    """
    if target.startswith("~"):
        deny(f"{target} is outside the repository")
    resolved = Path(target)
    if not resolved.is_absolute():
        resolved = repo / resolved
    # resolve() follows symlinks, so a link pointing into a protected directory is caught here
    # rather than slipping past the prefix check below.
    resolved = resolved.resolve()
    if not resolved.is_relative_to(repo):
        deny(f"{target} is outside the repository")
    return resolved.relative_to(repo).as_posix()


def check_write(repo: Path, allowed: list[str], tool: str, payload: dict[str, Any]) -> None:
    target = target_of(tool, payload)
    relative = relative_within(repo, str(target))
    # Compared without case, because macOS and Windows filesystems are usually case-insensitive:
    # a case-sensitive check would let `Docs/Science/` through on the very machines this project
    # has to run on. Denying more is the safe direction for a guard.
    folded = relative.casefold()
    for prefix, reason in PROTECTED:
        if folded.startswith(prefix.casefold()):
            deny(f"{relative} is a protected path - {reason}")
    if not allowed:
        deny("no write paths are declared for this agent, so no path is writable")
    if not any(folded.startswith(prefix.casefold()) for prefix in allowed):
        deny(f"this agent may write only in {allowed}; it tried {relative}")


def check_bash(payload: dict[str, Any]) -> None:
    command = (payload.get("tool_input") or {}).get("command")
    if not isinstance(command, str):
        deny("a Bash call with no command string is refused rather than allowed")
    for pattern, reason in BANNED:
        if pattern.search(command):
            deny(reason)
    if os.environ.get("FACTORY_NETWORK", "").casefold() != "true" and NETWORK.search(command):
        deny("this agent's budget does not grant it the network")


def main() -> None:
    # Property 2: before anything can go wrong, establish whether this is a factory run at all.
    if not os.environ.get("FACTORY_AGENT"):
        return

    try:
        payload = json.loads(sys.stdin.read() or "{}")
        if not isinstance(payload, dict):
            raise TypeError(f"the hook payload is {type(payload).__name__}, not an object")
        tool = payload.get("tool_name") or ""
        repo = Path(os.environ.get("FACTORY_REPO") or payload.get("cwd") or ".").resolve()
        tool_input = payload.get("tool_input") or {}
        CONTEXT["tool"] = str(tool)
        CONTEXT["detail"] = str(
            tool_input.get("file_path")
            or tool_input.get("notebook_path")
            or tool_input.get("path")
            or tool_input.get("command")
            or ""
        )
        allowed: list[str] = json.loads(os.environ.get("FACTORY_WRITE_PATHS") or "[]")
        if not isinstance(allowed, list) or any(not isinstance(p, str) for p in allowed):
            raise TypeError("FACTORY_WRITE_PATHS is not a list of strings")
    except SystemExit:
        raise
    except Exception as error:  # noqa: BLE001 - property 1: the guard denies what it cannot read
        deny(f"the guard could not evaluate this call ({error}), so it refused it")

    if tool in WRITE_TOOLS:
        check_write(repo, allowed, tool, payload)
    elif tool == "Bash":
        check_bash(payload)
    # Any other tool is outside this guard's remit; the allowed_tools list in budgets.yaml is
    # what decides whether the agent could call it at all.


if __name__ == "__main__":
    main()
