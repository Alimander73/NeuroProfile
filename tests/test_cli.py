"""The entry point exists, and nothing already written down stopped working.

Story `#139` of `PRD-004`: requirements `RF-1`, `RF-2`, `RF-12`, criterion `CA-1`.

Three of these run a real **subprocess**. That is deliberate and it is the whole point of `CA-1`:
an entry point is a line in `pyproject.toml` that a packaging step turns into a program, and
importing `neuroprofile.cli` proves nothing about whether the installed command exists. A test that
only imports would pass while `uv run neuroprofile` did not work.

The executable is found beside the interpreter running the tests rather than through `uv`, which
would nest one environment inside another; `shutil.which` resolves the `.exe` that Windows adds,
which `RNF-1` requires and a hard-coded name would get wrong.

`RF-12` is **not** re-asserted here. `tests/test_layer_boundaries.py` runs
`test_no_module_reaches_the_network` over every module of the package, `cli.py` among them, and
`NETWORK_ALLOWED` naming the acquisition command alone is its own test there. Repeating either would
be a second copy of one claim. What this file adds is the step past the requirement: the lazy
imports, so that one command never loads another's module at all.

Nothing here reads a dataset and nothing reaches the network.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

import pytest

from neuroprofile import cli

REPO = Path(__file__).resolve().parents[1]


def installed() -> str:
    """The entry point as the packaging step installed it, or a skip saying it is absent."""
    found = shutil.which(cli.NAME, path=str(Path(sys.executable).parent))
    if found is None:  # pragma: no cover - only when the package is not installed
        pytest.skip(f"{cli.NAME} is not installed beside {sys.executable}; run `uv sync`")
    return found


def run(arguments: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """The installed entry point, as a person would type it."""
    return subprocess.run(
        [installed(), *arguments],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )


def run_module(arguments: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """The documented `python -m` form, as the manifest template and the logbook quote it."""
    return subprocess.run(
        [sys.executable, "-m", *arguments],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )


# --- RF-1: there is a command named `neuroprofile` ----------------------------------------


def test_the_entry_point_exists_and_names_what_it_can_do() -> None:
    """`CA-1`, first half. Run as a subprocess because that is the claim being made."""
    finished = run(["--help"])
    assert finished.returncode == cli.EXIT_OK, finished.stderr
    for name in cli.COMMANDS:
        assert name in finished.stdout, (
            f"`{cli.NAME} --help` does not mention {name!r}:\n{finished.stdout}"
        )


def test_the_entry_point_is_declared_where_packaging_reads_it() -> None:
    """`RF-1`, and the half the subprocess test cannot cover.

    `installed()` skips when the command is absent, which is right for a fresh checkout and wrong
    as the only check: deleting the `[project.scripts]` line would turn every test above into a
    skip rather than a failure. This one reads the declaration itself and cannot be skipped.
    """
    import tomllib

    declared = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    scripts = declared.get("project", {}).get("scripts", {})
    assert scripts.get(cli.NAME) == "neuroprofile.cli:main", (
        f"pyproject.toml must declare {cli.NAME} as an entry point; it holds {scripts}"
    )


def test_no_arguments_prints_the_same_usage_as_help() -> None:
    """A bare `neuroprofile` is a question, not an error, and gets the same answer."""
    assert cli.main([]) == cli.EXIT_OK
    assert cli.main(["--help"]) == cli.EXIT_OK
    assert cli.main(["-h"]) == cli.EXIT_OK


def test_the_usage_lists_exactly_the_commands_that_exist() -> None:
    """Not *at least*: exactly. A command missing from the usage is unreachable in practice."""
    listed = {
        line.strip().split()[0]
        for line in cli.usage().splitlines()
        if line.startswith("  ") and line.strip()
    }
    assert listed == set(cli.COMMANDS), (
        f"the usage lists {sorted(listed)} and COMMANDS holds {sorted(cli.COMMANDS)}"
    )


def test_every_command_carries_one_line_of_what_it_does() -> None:
    """A name with no summary is a name nobody can choose between."""
    for name, (summary, _) in cli.COMMANDS.items():
        assert summary.strip(), f"{name} has no summary"
        assert "\n" not in summary, f"{name}'s summary is more than one line"


def test_an_unknown_command_is_a_usage_error_and_says_so() -> None:
    """`2`, which is what `argparse` returns for a usage error, so the two agree."""
    assert cli.main(["spectrogram"]) == cli.EXIT_UNKNOWN_COMMAND


def test_the_unknown_command_is_named_back_to_the_reader(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Being told *which* word was not understood is the difference from a bare usage dump."""
    cli.main(["spectrogram"])
    assert "spectrogram" in capsys.readouterr().err


# --- RF-2: a documented invocation is a contract ------------------------------------------


def test_the_documented_python_m_form_still_works() -> None:
    """`CA-1`, second half, and the requirement that is easiest to break without noticing.

    `data/manifests/_template.yaml`'s `integrity.tool` field names this invocation and logbook
    entries quote it. Run as a subprocess because that is how a reader of either will run it.
    """
    finished = run_module(["neuroprofile.data.checksums", "--help"])
    assert finished.returncode == cli.EXIT_OK, finished.stderr
    assert "python -m neuroprofile.data.checksums" in finished.stdout, (
        "the documented form no longer names itself:\n" + finished.stdout
    )


def test_each_form_reports_the_name_it_was_called_by(capsys: pytest.CaptureFixture[str]) -> None:
    """A usage line that names an invocation the reader did not type is a small lie."""
    from neuroprofile.data import checksums

    with pytest.raises(SystemExit):
        checksums.main(["--help"])
    assert "python -m neuroprofile.data.checksums" in capsys.readouterr().out

    with pytest.raises(SystemExit):
        checksums.main(["--help"], prog=f"{cli.NAME} checksums")
    assert f"{cli.NAME} checksums" in capsys.readouterr().out


def test_the_default_prog_is_the_documented_one() -> None:
    """`RF-2` as a property of the signature: calling `main` as before changes nothing."""
    import inspect

    from neuroprofile.data import acquire, checksums

    for module in (acquire, checksums):
        parameters = inspect.signature(module.main).parameters
        assert parameters["prog"].default is None, (
            f"{module.__name__}.main's prog must default to None, so the documented form is kept"
        )


# --- RF-12: the network boundary, and more than it asks for -------------------------------


def test_running_one_command_does_not_load_the_module_that_may_reach_the_network(
    tmp_path: Path,
) -> None:
    """More than `RNF-6` asks: loading a module opens no connection, but this is checkable.

    `neuroprofile checksums` has no business importing the acquisition command, and the lazy
    imports in `cli.py` are what make that true rather than incidental. The probe is a real file
    rather than a `-c` string so that it stays readable: `--help` leaves argparse through
    `SystemExit`, which the probe has to survive in order to report what it found.
    """
    probe = tmp_path / "probe.py"
    probe.write_text(
        "import sys\n"
        "from neuroprofile import cli\n"
        "try:\n"
        "    cli.main(['checksums', '--help'])\n"
        "except SystemExit:\n"
        "    pass\n"
        "loaded = 'neuroprofile.data.acquire' in sys.modules\n"
        "print('LOADED' if loaded else 'ABSENT')\n",
        encoding="utf-8",
    )
    finished = subprocess.run(
        [sys.executable, probe.name],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert "ABSENT" in finished.stdout, (
        "running `checksums` loaded the acquisition module:\n" + finished.stdout + finished.stderr
    )


# --- the exit code belongs to the command, not to the wrapper ------------------------------


def test_a_command_s_exit_code_is_returned_unchanged(monkeypatch: pytest.MonkeyPatch) -> None:
    """Swallowing a non-zero exit code would make every failure look like a success."""
    seen: dict[str, object] = {}

    def fake(argv: Sequence[str], prog: str) -> int:
        seen["argv"] = list(argv)
        seen["prog"] = prog
        return 7

    monkeypatch.setitem(cli.COMMANDS, "checksums", ("verify", fake))
    assert cli.main(["checksums", "m.yaml", "--root", "x"]) == 7
    assert seen["argv"] == ["m.yaml", "--root", "x"], (
        "the command's arguments were not passed whole"
    )
    assert seen["prog"] == f"{cli.NAME} checksums"
