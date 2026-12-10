""" "Which bytes produced this number?" becomes an answerable question.

Story `#32` of `PRD-001`, requirement `RF-11`.

`ADR-0003` opens with the sentence this module exists to make enforceable:

> A scientific result is worthless if nobody can tell which bytes produced it.

One place lists what this repository has registered, and for each dataset the identifier, the
version, the manifest, the datasheet, the licence, and what is known about the local copy. A later
PRD's experiment record cites it; the lookup from a result back to a set of checksums starts here.

## What it is not

**Not a cache, not a database, not a second source of truth.** The manifests in `data/manifests/`
are the source of truth and this module derives from them on every call, holding no state. A
registry that can disagree with the manifests is a worse version of having no registry.

It does not download, does not decide, and does not verify unless somebody asks it to.

## Three states, because "not present" and "not verified" are different sentences

| Field | Says |
| --- | --- |
| `presence` | whether the manifest's files are on disk: `ABSENT`, `INCOMPLETE`, `PRESENT` |
| `verification` | `NOT_CHECKED`, `PASSED` or `FAILED` |

`NOT_CHECKED` is the default and it is **not** a failure. Verifying `DS-003` means hashing 1.92 GB,
so listing the registry must never do it silently — `read_registry(verify=True)` is how a caller
asks, and until then the honest answer is that nobody has looked. The two fields are separate
because `PRESENT` and `NOT_CHECKED` is the normal state of a fresh download, and reporting it as one
word would make it either a false reassurance or a false alarm.

Until story `#33` runs, `DS-003` is `ABSENT` — declared and not present — and saying so is the
registry working, not failing.

## A manifest that cannot be read is listed, never skipped

If a manifest is malformed, it appears as an entry carrying its problems. Skipping it would mean a
dataset silently vanishes from the inventory, and the one question this module answers — *what is
registered?* — would return a wrong answer rather than a loud one.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path, PurePosixPath

from neuroprofile.data.checksums import Report, default_root, verify
from neuroprofile.data.manifests import (
    Manifest,
    ManifestError,
    citation_problems,
    datasheet_problems,
    load_manifest,
)

__all__ = [
    "MANIFEST_DIRECTORY",
    "TEMPLATE",
    "Entry",
    "Presence",
    "Registry",
    "RegistryError",
    "Verification",
    "read_registry",
]

MANIFEST_DIRECTORY = PurePosixPath("data/manifests")
TEMPLATE = "_template.yaml"
"""The fixed shape `ADR-0003` point 1 refers to. A shape is not a dataset, and is never listed."""


class Presence(StrEnum):
    """Whether the bytes a manifest declares are on this machine."""

    ABSENT = "absent"
    INCOMPLETE = "incomplete"
    PRESENT = "present"


class Verification(StrEnum):
    """Whether anybody has checked those bytes against the manifest's digests.

    `NOT_CHECKED` is not `FAILED`. It is the state of every dataset nobody has hashed yet, and
    collapsing the two would turn "we have not looked" into "the data is wrong".
    """

    NOT_CHECKED = "not checked"
    PASSED = "passed"
    FAILED = "failed"


class RegistryError(ValueError):
    """The registry itself cannot be read: a missing directory, or an ambiguous identifier."""

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source}:\n{listing}")


@dataclass(frozen=True, slots=True)
class Entry:
    """One registered dataset, derived from one manifest file and the disk beside it."""

    manifest_path: PurePosixPath
    manifest: Manifest | None
    problems: tuple[str, ...]
    presence: Presence
    verification: Verification
    report: Report | None
    root: Path
    files_found: int
    files_declared: int

    @property
    def is_readable(self) -> bool:
        """Whether the manifest parsed. An unreadable entry is still listed."""
        return self.manifest is not None

    @property
    def id(self) -> str:
        """The dataset identifier, or the manifest's filename when it could not be read."""
        return self.manifest.id if self.manifest is not None else self.manifest_path.name

    @property
    def version(self) -> str | None:
        return None if self.manifest is None else self.manifest.source.version

    @property
    def doi(self) -> str | None:
        """The citable version identifier, or `None` where the provider mints none."""
        return None if self.manifest is None else self.manifest.source.doi

    @property
    def datasheet(self) -> PurePosixPath | None:
        return None if self.manifest is None else self.manifest.datasheet

    @property
    def licence(self) -> str | None:
        return None if self.manifest is None else self.manifest.licence.spdx

    @property
    def total_bytes(self) -> int | None:
        return None if self.manifest is None else self.manifest.integrity.total_bytes

    @property
    def approved(self) -> dt.date | None:
        """When the selection was approved, which `ADR-0003` makes a precondition of holding it."""
        return None if self.manifest is None else self.manifest.selection.approved

    def line(self) -> str:
        """One line for a human. Says what is known and does not round it up."""
        if self.manifest is None:
            return f"{self.id}: unreadable manifest, {len(self.problems)} problem(s)"
        found = f"{self.files_found}/{self.files_declared} file(s)"
        cited = self.doi if self.doi is not None else "no DOI"
        return (
            f"{self.id} {self.version} <{cited}> [{self.licence}] "
            f"{self.presence}, {found}, verification {self.verification}"
        )


@dataclass(frozen=True, slots=True)
class Registry:
    """What this repository has registered, derived and not stored."""

    repo_root: Path
    entries: tuple[Entry, ...]

    def __len__(self) -> int:
        return len(self.entries)

    def __iter__(self) -> Iterator[Entry]:
        return iter(self.entries)

    @property
    def identifiers(self) -> tuple[str, ...]:
        return tuple(entry.id for entry in self.entries)

    @property
    def readable(self) -> tuple[Entry, ...]:
        return tuple(entry for entry in self.entries if entry.is_readable)

    @property
    def unreadable(self) -> tuple[Entry, ...]:
        return tuple(entry for entry in self.entries if not entry.is_readable)

    @property
    def present(self) -> tuple[Entry, ...]:
        return tuple(entry for entry in self.entries if entry.presence is Presence.PRESENT)

    def __getitem__(self, identifier: str) -> Entry:
        for entry in self.entries:
            if entry.id == identifier:
                return entry
        raise KeyError(f"{identifier} is not registered; registered: {list(self.identifiers)}")

    def summary(self) -> str:
        if not self.entries:
            return f"nothing is registered under {MANIFEST_DIRECTORY.as_posix()}"
        return "\n".join(entry.line() for entry in self.entries)


def read_registry(
    repo_root: Path, *, verify_digests: bool = False, roots: dict[str, Path] | None = None
) -> Registry:
    """What is registered in this checkout. Derived from `data/manifests/` on every call.

    `verify_digests` hashes every present file of every registered dataset, which for `DS-003`
    alone is 1.92 GB. It is off by default and the reason is in this module's docstring: listing
    what is registered must never cost that, and `NOT_CHECKED` is an honest answer.

    `roots` overrides where a dataset's bytes are looked for, keyed by identifier. Without it the
    layout `#28` settled applies: `data/raw/<DS-NNN>`.
    """
    directory = repo_root / MANIFEST_DIRECTORY
    if not directory.is_dir():
        raise RegistryError(
            directory.as_posix(),
            [
                "the manifest directory does not exist. The registry derives from it and holds "
                "no state of its own, so there is nothing else to read"
            ],
        )

    entries = [
        _entry(path, repo_root, verify_digests=verify_digests, roots=roots or {})
        for path in sorted(directory.iterdir())
        if _is_manifest(path)
    ]

    seen: dict[str, PurePosixPath] = {}
    clashes: list[str] = []
    for entry in entries:
        if not entry.is_readable:
            continue
        first = seen.get(entry.id)
        if first is not None:
            clashes.append(
                f"{entry.id} is declared by both {first.as_posix()} and "
                f"{entry.manifest_path.as_posix()}. A lookup from a result back to its bytes "
                "cannot be ambiguous"
            )
        else:
            seen[entry.id] = entry.manifest_path
    if clashes:
        raise RegistryError(directory.as_posix(), clashes)

    return Registry(repo_root=repo_root, entries=tuple(entries))


def _is_manifest(path: Path) -> bool:
    return path.is_file() and path.suffix in {".yaml", ".yml"} and path.name != TEMPLATE


def _entry(path: Path, repo_root: Path, *, verify_digests: bool, roots: dict[str, Path]) -> Entry:
    relative = PurePosixPath(path.relative_to(repo_root).as_posix())
    try:
        manifest = load_manifest(path)
    except ManifestError as error:
        return Entry(
            manifest_path=relative,
            manifest=None,
            problems=error.problems,
            presence=Presence.ABSENT,
            verification=Verification.NOT_CHECKED,
            report=None,
            root=repo_root,
            files_found=0,
            files_declared=0,
        )

    root = roots.get(manifest.id) or (repo_root / default_root(manifest.id))
    found = sum(1 for entry in manifest.files if (root / entry.path).is_file())
    declared = len(manifest.files)
    if found == 0:
        presence = Presence.ABSENT
    elif found < declared:
        presence = Presence.INCOMPLETE
    else:
        presence = Presence.PRESENT

    report: Report | None = None
    verification = Verification.NOT_CHECKED
    if verify_digests and presence is Presence.PRESENT:
        report = verify(manifest, root)
        verification = Verification.PASSED if report.ok else Verification.FAILED

    return Entry(
        manifest_path=relative,
        manifest=manifest,
        problems=tuple(datasheet_problems(manifest, repo_root) + citation_problems(manifest)),
        presence=presence,
        verification=verification,
        report=report,
        root=root,
        files_found=found,
        files_declared=declared,
    )
