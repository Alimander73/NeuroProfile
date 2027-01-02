"""The command named `neuroprofile`, and the one place that knows what it can do.

Story `#139` of `PRD-004`: requirements `RF-1`, `RF-2` and `RF-12`.

## Why this delegates instead of rebuilding

Each command already owns its arguments. `acquire` knows that `draft` needs an approval date and
`fetch` does not; `checksums` knows its own defaults. Declaring those again here would mean two
descriptions of one command, and the day they disagree the help is wrong while every test passes.

So this module knows **three things about each command and no more**: its name, one line of what it
does, and how to call it. Everything after the command's name goes to that command untouched.

## Why the split is by hand and not `argparse`'s subparsers

`argparse` can carry subcommands, and the obvious shape — a subparser per command with
`nargs=argparse.REMAINDER` — was tried first and rejected for a reason worth recording: the wrapper
subparser answers `--help` itself. `neuroprofile checksums --help` would print the wrapper's empty
usage instead of the command's real one, which is the single most useful thing a person can ask of a
command they have not used before.

Splitting on the first word is four lines, has no such corner, and makes `--help` at each level
belong to whoever can actually answer it.

## `RF-2`: a documented invocation is a contract

`data/manifests/_template.yaml`'s `integrity.tool` field names
`python -m neuroprofile.data.checksums`, and logbook entries quote it. This module adds a way in and
takes none away: both forms reach the same `main`, and each reports the name it was called by, so a
usage line never names an invocation the reader did not type.

## `RF-12`: the network boundary, and why the imports are inside the functions

`tests/test_layer_boundaries.py` names `data/acquire.py` alone in `NETWORK_ALLOWED`, and this module
is not added to it. The import of each command sits **inside** the function that runs it, so
`neuroprofile checksums` never loads the module that may reach the network at all. That is more than
`RNF-6` asks for — loading a module opens no connection — and it is checkable, which a promise is
not.
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Sequence

EXIT_OK = 0
"""Nothing went wrong. A command's own exit code is returned unchanged."""

EXIT_UNKNOWN_COMMAND = 2
"""The first word was not a command. `argparse` uses `2` for a usage error and so does this."""

NAME = "neuroprofile"
"""The entry point's name, as `pyproject.toml` declares it."""


def _run_acquire(argv: Sequence[str], prog: str) -> int:
    """`ADR-0003` point 5's command. Imported here so that no other subcommand loads it."""
    from .data.acquire import main

    return main(argv, prog=prog)


def _run_checksums(argv: Sequence[str], prog: str) -> int:
    """`ADR-0003` point 4's command, named by the manifest template's `integrity.tool` field."""
    from .data.checksums import main

    return main(argv, prog=prog)


def _run_features(argv: Sequence[str], prog: str) -> int:
    """`PRD-004`'s own command, added by story `#140`: the one that writes a table down."""
    from .domain.features_command import main

    return main(argv, prog=prog)


def _run_baseline(argv: Sequence[str], prog: str) -> int:
    """`PRD-005`'s own command, added by story `#225`: the one that produces a first number.

    It arrived last, and after the nine stories that built what it calls. Epic `#198` said it
    closes when a person *types one command*, and for a day the nine pieces had no entry point.
    """
    from .domain.baseline_command import main

    return main(argv, prog=prog)


Command = Callable[[Sequence[str], str], int]

COMMANDS: dict[str, tuple[str, Command]] = {
    "acquire": (
        "download an approved dataset, or draft the manifest describing one",
        _run_acquire,
    ),
    "checksums": (
        "verify that a manifest's files are the files it describes",
        _run_checksums,
    ),
    "features": (
        "write every reported feature of a dataset, with where each came from",
        _run_features,
    ),
    "baseline": (
        "score a written table against its three floors, and record the run",
        _run_baseline,
    ),
}
"""Every command this entry point can run, with one line of what it does.

`features` joined this mapping in story `#140` and `baseline` in story `#225`. A command absent
from here is not reachable through
`neuroprofile`, which is why the test that `--help` lists exactly these names is a test and not a
comment.
"""


def usage() -> str:
    """What `neuroprofile` with no arguments prints, in `argparse`'s own shape."""
    width = max(len(name) for name in COMMANDS)
    lines = [
        f"usage: {NAME} <command> [arguments]",
        "",
        "Analyse EEG recordings to study cognitive workload. Research and education only:",
        "not a diagnostic device.",
        "",
        "commands:",
    ]
    lines += [f"  {name:<{width}}  {summary}" for name, (summary, _) in sorted(COMMANDS.items())]
    lines += [
        "",
        f"Run `{NAME} <command> --help` for a command's own arguments.",
    ]
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """`neuroprofile <command> …`, delegating everything after the command's name."""
    arguments = list(sys.argv[1:] if argv is None else argv)

    if not arguments or arguments[0] in {"-h", "--help"}:
        print(usage())
        return EXIT_OK

    name, rest = arguments[0], arguments[1:]
    entry = COMMANDS.get(name)
    if entry is None:
        print(f"{NAME}: unknown command {name!r}", file=sys.stderr)
        print(usage(), file=sys.stderr)
        return EXIT_UNKNOWN_COMMAND

    _, run = entry
    return run(rest, f"{NAME} {name}")


if __name__ == "__main__":  # pragma: no cover - exercised through main() in the tests
    raise SystemExit(main())
