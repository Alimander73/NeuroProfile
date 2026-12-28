"""Verification, which ADR-0003 calls a precondition and not a courtesy.

> *"A pipeline refuses to run on a file whose checksum does not match its manifest. A mismatch is
> an error, never a warning."* — `../../../docs/architecture/adr/0003-eeg-data-outside-git.md`,
> point 4.

Story #28 of `PRD-001`, requirement `RF-5`. The command this module provides is the one
`data/manifests/_template.yaml` already names in its `integrity.tool` field:

    uv run python -m neuroprofile.data.checksums data/manifests/DS-003-arithmetic-8-level.yaml

Four decisions worth knowing.

**A missing file and a corrupt file are different outcomes.** They have different causes and
different fixes — an interrupted download against a provider that re-released the data — and a
single "verification failed" hides which one it is. Criterion `CA-2` is exactly that distinction,
and `Outcome` carries four values rather than a boolean.

**The size is checked before the digest.** A file whose length already disagrees with the manifest
cannot match it, so hashing it is work with a known answer. `ADR-0003` records that hashing 202 GB
is slow and asks for the cost to be stated rather than hidden; the cheapest honest saving is not
hashing what is already known to be wrong. The outcome says `size differs`, and the file is
reported as a failure exactly as a digest mismatch would be.

**Nothing is read whole.** Chunked reads at `CHUNK_BYTES`, because the largest candidate in
`ADR-0003`'s own table is 202 GB and a loader that reads a file into memory is a loader that works
only on the small dataset.

**The bytes read are counted, not inferred from `stat`.** `RNF-5` asks this command to report its
own runtime, and a cost report that trusts the metadata of the thing it was verifying is reporting
a number it did not measure.

This module reads files and nothing else: no network, no dataset semantics, no preprocessing.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from neuroprofile.data.manifests import FileEntry, Manifest, ManifestError, load_manifest

__all__ = [
    "CHUNK_BYTES",
    "EXIT_FAILED",
    "EXIT_OK",
    "EXIT_UNUSABLE_MANIFEST",
    "Outcome",
    "Report",
    "Result",
    "VerificationError",
    "check",
    "default_root",
    "digest",
    "main",
    "require_verified",
    "verify",
]

CHUNK_BYTES = 1024 * 1024
"""One MiB a read. Large enough that the loop is not the cost, small enough for any machine."""

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_UNUSABLE_MANIFEST = 2


class Outcome(StrEnum):
    """What verification found. Four values, because four things can be true of one file."""

    OK = "ok"
    MISSING = "missing"
    SIZE_DIFFERS = "size differs"
    DIGEST_DIFFERS = "digest differs"


class VerificationError(RuntimeError):
    """A file did not match its manifest. Carries the report, so the caller can say which."""

    def __init__(self, report: Report) -> None:
        self.report = report
        super().__init__(report.summary())


@dataclass(frozen=True, slots=True)
class Result:
    """One file's verdict, with enough detail to act on without re-running anything."""

    path: str
    outcome: Outcome
    detail: str
    bytes_read: int

    @property
    def ok(self) -> bool:
        return self.outcome is Outcome.OK


@dataclass(frozen=True, slots=True)
class Report:
    """What one verification run found, and what it cost."""

    manifest_id: str
    root: Path
    results: tuple[Result, ...]
    elapsed_s: float
    bytes_read: int

    @property
    def failures(self) -> tuple[Result, ...]:
        return tuple(result for result in self.results if not result.ok)

    @property
    def ok(self) -> bool:
        """True only if every file matched. An empty manifest cannot reach here: the loader
        refuses one (`files: the list is empty, so this manifest verifies nothing`)."""
        return not self.failures

    def summary(self) -> str:
        """One line stating the verdict and the cost, per requirement `RNF-5`."""
        verdict = "every file matches" if self.ok else f"{len(self.failures)} file(s) failed"
        return (
            f"{self.manifest_id}: {verdict} "
            f"({len(self.results)} file(s), {self.bytes_read} byte(s) read "
            f"in {self.elapsed_s:.2f}s under {self.root.as_posix()})"
        )


def digest(path: Path, *, chunk_bytes: int = CHUNK_BYTES) -> tuple[str, int]:
    """The file's `sha256` and the number of bytes actually read, in chunks of `chunk_bytes`."""
    if chunk_bytes <= 0:
        raise ValueError(f"chunk_bytes must be positive; got {chunk_bytes}")
    hasher = hashlib.sha256()
    read = 0
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_bytes):
            hasher.update(chunk)
            read += len(chunk)
    return hasher.hexdigest(), read


def check(entry: FileEntry, root: Path, *, chunk_bytes: int = CHUNK_BYTES) -> Result:
    """Verify one manifest entry against the copy under `root`."""
    relative = entry.path.as_posix()
    target = root / entry.path
    if not target.is_file():
        return Result(
            path=relative,
            outcome=Outcome.MISSING,
            detail=f"{target.as_posix()} does not exist",
            bytes_read=0,
        )
    size = target.stat().st_size
    if size != entry.size_bytes:
        # Not hashed on purpose: a file of the wrong length cannot match, so hashing it is work
        # with a known answer, and the manifest's own number is what it contradicts.
        return Result(
            path=relative,
            outcome=Outcome.SIZE_DIFFERS,
            detail=f"the manifest says {entry.size_bytes} byte(s), the file has {size}",
            bytes_read=0,
        )
    found, read = digest(target, chunk_bytes=chunk_bytes)
    if found != entry.sha256:
        return Result(
            path=relative,
            outcome=Outcome.DIGEST_DIFFERS,
            detail=f"expected {entry.sha256}, computed {found}",
            bytes_read=read,
        )
    return Result(path=relative, outcome=Outcome.OK, detail=found, bytes_read=read)


def verify(manifest: Manifest, root: Path, *, chunk_bytes: int = CHUNK_BYTES) -> Report:
    """Verify every file the manifest names. Reports; does not raise."""
    started = time.perf_counter()
    results = tuple(check(entry, root, chunk_bytes=chunk_bytes) for entry in manifest.files)
    return Report(
        manifest_id=manifest.id,
        root=root,
        results=results,
        elapsed_s=time.perf_counter() - started,
        bytes_read=sum(result.bytes_read for result in results),
    )


def require_verified(manifest: Manifest, root: Path, *, chunk_bytes: int = CHUNK_BYTES) -> Report:
    """The gate for pipelines: raises `VerificationError` unless every file matches.

    Requirement `RF-5` says no pipeline function accepts a file that has not passed. This is the
    function it passes through, and it raises rather than returning a flag precisely so that
    ignoring the answer takes an explicit `try`.
    """
    report = verify(manifest, root, chunk_bytes=chunk_bytes)
    if not report.ok:
        raise VerificationError(report)
    return report


def default_root(manifest_id: str) -> Path:
    """Where this dataset's bytes live: `data/raw/<DS-NNN>`, relative to the current directory.

    `ADR-0003` point 2 keeps the bytes under `data/raw/`; it does not say how two datasets share
    that directory. One directory per dataset identifier, because the identifiers are the one
    naming in this project that is *"never reused and never renumbered"*, while a provider
    accession is the provider's to change. A flat `data/raw/` would collide the moment two datasets
    both have a `sub-001`.
    """
    return Path("data") / "raw" / manifest_id


def main(argv: Sequence[str] | None = None, prog: str | None = None) -> int:
    """Verify a manifest's files. `0` all match, `1` some failed, `2` the manifest is unusable.

    `prog` is what the usage line calls this command. It defaults to the documented `python -m`
    form that `data/manifests/_template.yaml`'s `integrity.tool` field names, which `RF-2` of
    `PRD-004` keeps working unchanged; `neuroprofile checksums` passes its own name instead.
    """
    parser = argparse.ArgumentParser(
        prog=prog or "python -m neuroprofile.data.checksums",
        description="Verify that the files a dataset manifest names are the files it describes.",
    )
    parser.add_argument("manifest", type=Path, help="path to data/manifests/DS-NNN-slug.yaml")
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="where the dataset's files are; defaults to data/raw/<DS-NNN>",
    )
    parser.add_argument(
        "--chunk-bytes",
        type=int,
        default=CHUNK_BYTES,
        help=f"read size in bytes (default {CHUNK_BYTES})",
    )
    arguments = parser.parse_args(argv)

    try:
        manifest = load_manifest(arguments.manifest)
    except ManifestError as error:
        # The manifest is the thing being trusted, so an unusable one is its own exit code: there
        # is nothing to verify, which is not the same as having verified something and failed.
        print(error, file=sys.stderr)
        return EXIT_UNUSABLE_MANIFEST
    except OSError as error:
        print(f"{arguments.manifest}: {error.strerror}", file=sys.stderr)
        return EXIT_UNUSABLE_MANIFEST

    root = arguments.root if arguments.root is not None else default_root(manifest.id)
    report = verify(manifest, root, chunk_bytes=arguments.chunk_bytes)
    for result in report.results:
        print(f"{result.outcome:>13}  {result.path}")
    for failure in report.failures:
        print(f"{failure.path}: {failure.outcome} - {failure.detail}", file=sys.stderr)
    print(report.summary(), file=sys.stderr if not report.ok else sys.stdout)
    return EXIT_OK if report.ok else EXIT_FAILED


if __name__ == "__main__":  # pragma: no cover - exercised through main() in the tests
    raise SystemExit(main())
