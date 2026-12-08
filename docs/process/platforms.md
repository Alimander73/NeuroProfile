# Platforms

NeuroProfile must work on **Windows and macOS**. Since 2026-12-08 the CI matrix covers both, plus
Linux as the baseline (ADR-0002, point 4 as amended). The development machine is a Mac, so Windows
is the platform that no human exercises day to day, and the CI job on `windows-latest` exists
precisely for that reason ([ADR-0002](../architecture/adr/0002-cross-platform-toolchain.md)).

## Rules

| Concern | Rule |
|---|---|
| Python version | Pinned in `.python-version`, installed by `uv`. Never the system interpreter |
| Dependencies | `pyproject.toml` plus the committed `uv.lock`. Never installed ad hoc |
| Commands | Everything through `uv run`. **No `.sh`, no `.ps1`, no `Makefile`** |
| Automation | A Python module invoked as `uv run python -m neuroprofile.<tool>`, never a shell script |
| Paths | `pathlib` only. Never a separator written by hand, never a drive letter, never `~` expanded manually |
| Filesystem access | Only `src/neuroprofile/data/`. Everything else receives paths |
| OS detection | **No application module asks which operating system it is on.** If one needs to, that is a decision, and it goes in the `data/` layer with a test |
| Line endings | Decided by `.gitattributes` (`* text=auto eol=lf`), not by `core.autocrlf` |
| Temporary files | `tempfile`, never a hard-coded `/tmp` |
| Case sensitivity | Treat the filesystem as case-sensitive. macOS is usually not, so a wrong-case import passes here and fails on Linux CI |
| Encoding | Always pass `encoding="utf-8"` explicitly when opening text. The default differs by platform |
| Long paths | Keep paths under 200 characters. Windows has limits that Unix does not |

## Known differences to watch

- **Line endings.** `core.autocrlf` was unset on the development machine on 2026-12-07. Without
  `.gitattributes`, a Windows checkout would differ byte for byte and every diff would be noise.
- **File locking.** Windows refuses to delete or rename a file that is still open. Code that
  writes a file and immediately replaces it works on macOS and fails there, which is why atomic
  writes belong in one place.
- **Atomic rename.** `os.replace` is atomic on both, `os.rename` is not on Windows when the target
  exists. Use `os.replace` or `Path.replace`.
- **File permissions.** `chmod` is largely a no-op on Windows: an assertion about an exact
  permission bit is an assertion about the operating system. Assert the mode on one platform and
  the absence of an execute bit on all.
- **Multiprocessing.** The default start method differs (`fork` on macOS historically, `spawn` on
  Windows), which matters for parallel preprocessing: anything passed to a worker must be
  picklable.
- **MNE-Python and BLAS threading.** Thread defaults differ across platforms, so a timing
  measurement is only comparable within one platform. State the platform next to any timing.

## Setting up a second machine

```bash
# macOS
brew install uv
# Windows (PowerShell)
winget install --id=astral-sh.uv -e
```

```bash
uv sync --all-groups
uv run pytest
```

If those two commands do not produce an identical test result on both machines, that is a defect
in this document or in the toolchain, and it is reported as one.
