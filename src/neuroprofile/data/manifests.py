"""The declaration of a dataset, and the refusal of one that does not say what ADR-0003 requires.

EEG data never enters Git. What is versioned is a manifest per dataset, and
`../../../docs/architecture/adr/0003-eeg-data-outside-git.md` lists what it has to record: the
dataset's identity and version, where it came from, its licence and the date that licence was read,
the subset selected and who approved it, and for every file its path, its size and its `sha256`.
`data/manifests/_template.yaml` fixes the shape.

This module is the half of that ADR that executes, and it has one job: **a manifest that does not
say those things is refused at load time, not halfway through a pipeline run.**

Three decisions worth knowing before reading the code:

- **Every problem is reported, never the first.** A loader that stops at one defect turns fixing a
  manifest into a guessing loop, and the manifest for `DS-003` will have a few hundred file entries.
- **An unknown key is a defect.** `license` instead of `licence`, `sha_256` instead of `sha256`:
  a loader that ignores what it does not recognise loses a licence silently and verifies nothing
  while appearing to. ADR-0004's stance on write paths is the same one — whatever is not declared
  is denied.
- **`safe_load`, never `full_load`.** A manifest is data. The loader must not be a way to execute
  something by committing a YAML file.

Validation runs before construction rather than during it, so a `Manifest` cannot exist in a state
its rules forbid. The cost is that the checks and the field access are written twice; the test that
loads a valid manifest exercises the second, and the ten that reject one exercise the first, so a
drift between them fails the suite rather than passing silently.

This module reads no dataset and reaches no network. It reads one YAML file and answers questions
about it.
"""

from __future__ import annotations

import datetime as dt
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Final

import yaml

__all__ = [
    "FileEntry",
    "Integrity",
    "Licence",
    "Manifest",
    "ManifestError",
    "Selection",
    "Source",
    "citation_problems",
    "datasheet_problems",
    "load_manifest",
    "parse_manifest",
]

DATASET_ID: Final = re.compile(r"^DS-\d{3}$")
SHA256: Final = re.compile(r"^[0-9a-f]{64}$")
DOI: Final = re.compile(r"^10\.\d{4,9}/\S+$")
DOI_PREFIXES: Final = (
    "https://doi.org/",
    "http://doi.org/",
    "https://dx.doi.org/",
    "http://dx.doi.org/",
    "doi:",
)

# The shape of `_template.yaml`. A key outside this map, at any level, is a defect.
SECTIONS: Final[dict[str, frozenset[str]]] = {
    "source": frozenset({"provider", "url", "doi", "version", "retrieved"}),
    "licence": frozenset({"spdx", "terms_url", "terms_read", "redistribution_permitted", "notes"}),
    "selection": frozenset({"reason", "approved_by", "approved", "participants", "sessions"}),
    "integrity": frozenset({"hashed", "tool", "total_bytes"}),
}
TOP_LEVEL: Final = frozenset({"id", "name", "datasheet", "files", *SECTIONS})
FILE_KEYS: Final = frozenset({"path", "bytes", "sha256"})


class ManifestError(ValueError):
    """A manifest does not say what ADR-0003 requires it to say.

    Carries every problem found, in `problems`, so that a manifest is fixed in one pass.
    """

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source} is not a usable manifest:\n{listing}")


@dataclass(frozen=True, slots=True)
class FileEntry:
    """One file actually used, with the size and digest that identify it."""

    path: PurePosixPath
    size_bytes: int
    sha256: str


@dataclass(frozen=True, slots=True)
class Source:
    """Where the bytes come from, and the exact version they were taken at."""

    provider: str
    url: str
    doi: str | None
    version: str
    retrieved: dt.date


@dataclass(frozen=True, slots=True)
class Licence:
    """The terms, and the date somebody read them. Both, or the record proves nothing."""

    spdx: str
    terms_url: str
    terms_read: dt.date
    redistribution_permitted: bool
    notes: str


@dataclass(frozen=True, slots=True)
class Selection:
    """The subset, which ADR-0003 point 3 calls a scientific decision and not an accident.

    `approved` is `None` until the owner approves the download (ADR-0003 point 5). That is the
    state of every manifest in this repository today, and it is what requirement `RF-4`'s
    acquisition command refuses to run without.
    """

    reason: str
    approved_by: str
    approved: dt.date | None
    participants: tuple[str, ...]
    sessions: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Integrity:
    """When the digests were computed, with what, over how many bytes."""

    hashed: dt.date | None
    tool: str
    total_bytes: int


@dataclass(frozen=True, slots=True)
class Manifest:
    """A validated declaration of one dataset. It cannot exist in a state ADR-0003 forbids."""

    id: str
    name: str
    datasheet: PurePosixPath
    source: Source
    licence: Licence
    selection: Selection
    files: tuple[FileEntry, ...]
    integrity: Integrity

    @property
    def is_approved(self) -> bool:
        """Whether the owner has approved downloading this subset (ADR-0003 point 5)."""
        return self.selection.approved is not None


def load_manifest(path: Path) -> Manifest:
    """The manifest at `path`, validated. Raises `ManifestError` listing every problem."""
    return parse_manifest(path.read_text(encoding="utf-8"), source=path.as_posix())


def datasheet_problems(manifest: Manifest, repo_root: Path) -> list[str]:
    """Whether the datasheet this manifest names exists, which ADR-0003 point 5 requires.

    Separate from `parse_manifest` on purpose: that function judges the document, this one judges
    the repository around it. A manifest is not wrong because it was read out of its checkout.
    """
    if (repo_root / manifest.datasheet).is_file():
        return []
    return [
        f"the datasheet {manifest.datasheet} does not exist under {repo_root.as_posix()}; "
        "ADR-0003 point 5: a dataset is entered only after its datasheet exists"
    ]


def citation_problems(manifest: Manifest) -> list[str]:
    """Whether this dataset's version can be cited, which is what RF-1's DatasetDOI is for.

    Reported, never raised, and separate from `parse_manifest` for the same reason
    `datasheet_problems` is: a dataset whose provider mints no DOI is still a valid manifest and
    still ingestible. What is not acceptable is that nobody notices the version can be named only
    by a URL that may change.
    """
    if manifest.source.doi is not None:
        return []
    return [
        f"{manifest.id} declares no DOI, so its version can be cited only as "
        f"{manifest.source.url} at version {manifest.source.version!r}. ADR-0003 lists a "
        "withdrawn or re-released dataset as a risk it does not settle, and names a provider "
        "snapshot identifier as the mitigation it leaves open"
    ]


def parse_manifest(text: str, *, source: str) -> Manifest:
    """Validate a manifest document and build it. Raises `ManifestError` with every problem."""
    problems: list[str] = []
    document = _document(text, problems)
    if problems:
        raise ManifestError(source, problems)

    _unknown_keys(document, problems)
    identifier = _identifier(document, problems)
    name = _text(document, "name", problems)
    datasheet = _datasheet(document, problems)
    source_block = _source(document, problems)
    licence = _licence(document, problems)
    selection = _selection(document, problems)
    files = _files(document, problems)
    integrity = _integrity(document, problems)
    if files is not None and integrity is not None:
        _total_bytes_agrees(files, integrity, problems)

    if problems:
        raise ManifestError(source, problems)
    return Manifest(
        id=_certain(identifier),
        name=_certain(name),
        datasheet=_certain(datasheet),
        source=_certain(source_block),
        licence=_certain(licence),
        selection=_certain(selection),
        files=_certain(files),
        integrity=_certain(integrity),
    )


# --- the pieces, each of which records a problem instead of raising ------------------------


def _certain[T](value: T | None) -> T:
    """The value a builder produced when it recorded no problem.

    Every builder below returns `None` only after appending to `problems`, and `parse_manifest`
    raises before reaching here if `problems` is non-empty. This function states that invariant
    where a type checker can hold the rest of the module to it.
    """
    if value is None:  # pragma: no cover - a builder returning None always records a problem
        raise AssertionError("a manifest field was neither built nor reported as a problem")
    return value


def _document(text: str, problems: list[str]) -> dict[str, Any]:
    try:
        loaded = yaml.safe_load(text)
    except yaml.YAMLError as error:
        problems.append(f"it is not valid YAML ({error.__class__.__name__})")
        return {}
    if loaded is None:
        problems.append("it is empty")
        return {}
    if not isinstance(loaded, dict):
        problems.append(f"the document is a {type(loaded).__name__}, not a mapping")
        return {}
    return loaded


def _unknown_keys(document: dict[str, Any], problems: list[str]) -> None:
    """An unrecognised key is a defect, not noise. `license` loses a licence silently."""
    for key in sorted(set(document) - TOP_LEVEL):
        problems.append(f"unknown top-level key {key!r}; the shape is {sorted(TOP_LEVEL)}")
    for section, allowed in SECTIONS.items():
        block = document.get(section)
        if isinstance(block, dict):
            for key in sorted(set(block) - allowed):
                problems.append(f"unknown key {section}.{key!r}; allowed: {sorted(allowed)}")


def _section(document: dict[str, Any], name: str, problems: list[str]) -> dict[str, Any] | None:
    block = document.get(name)
    if block is None:
        problems.append(f"{name}: the section is missing")
        return None
    if not isinstance(block, dict):
        problems.append(f"{name}: expected a mapping, found {type(block).__name__}")
        return None
    return block


def _text(block: dict[str, Any], key: str, problems: list[str], *, where: str = "") -> str | None:
    label = f"{where}.{key}" if where else key
    value = block.get(key)
    if value is None or (isinstance(value, str) and not value.strip()):
        problems.append(f"{label}: required, and it is empty")
        return None
    if not isinstance(value, str):
        problems.append(f"{label}: expected a string, found {type(value).__name__}")
        return None
    return value


def _date(
    block: dict[str, Any], key: str, problems: list[str], *, where: str, optional: bool = False
) -> dt.date | None:
    """A date, accepting YAML's own date and a quoted ISO-8601 string, and nothing else.

    Both are accepted because `2026-12-08` and `"2026-12-08"` differ only by a quote that nobody
    would consider meaningful, and refusing one of them would be a trap rather than a check. The
    template's `YYYY-MM-DD` placeholder is neither, which is why the template is not a manifest.
    """
    label = f"{where}.{key}"
    value = block.get(key)
    if value is None or value == "":
        if not optional:
            problems.append(f"{label}: required, and it is empty")
        return None
    if isinstance(value, dt.datetime):
        problems.append(f"{label}: expected a date, found a timestamp ({value!r})")
        return None
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            problems.append(f"{label}: {value!r} is not an ISO-8601 date (YYYY-MM-DD)")
            return None
    problems.append(f"{label}: expected a date, found {type(value).__name__}")
    return None


def _identifier(document: dict[str, Any], problems: list[str]) -> str | None:
    value = _text(document, "id", problems)
    if value is None:
        return None
    if not DATASET_ID.match(value):
        problems.append(f"id: {value!r} is not of the form DS-NNN")
        return None
    return value


def _relative_posix(value: str, label: str, problems: list[str]) -> PurePosixPath | None:
    """A repository-relative posix path, or a problem. No absolutes, no `..`, no backslashes."""
    if value.startswith(("/", "~")) or (len(value) > 1 and value[1] == ":"):
        problems.append(f"{label}: {value!r} is absolute; manifest paths are relative")
        return None
    if "\\" in value:
        problems.append(
            f"{label}: {value!r} uses backslashes; a manifest is read on both platforms, "
            "so its paths are posix"
        )
        return None
    path = PurePosixPath(value)
    if ".." in path.parts:
        problems.append(f"{label}: {value!r} climbs out of the tree it describes")
        return None
    return path


def _datasheet(document: dict[str, Any], problems: list[str]) -> PurePosixPath | None:
    value = _text(document, "datasheet", problems)
    if value is None:
        return None
    return _relative_posix(value, "datasheet", problems)


def _source(document: dict[str, Any], problems: list[str]) -> Source | None:
    block = _section(document, "source", problems)
    if block is None:
        return None
    provider = _text(block, "provider", problems, where="source")
    url = _text(block, "url", problems, where="source")
    doi = _doi(block, problems)
    version = _text(block, "version", problems, where="source")
    retrieved = _date(block, "retrieved", problems, where="source")
    if None in (provider, url, version) or retrieved is None:
        return None
    return Source(
        provider=_certain(provider),
        url=_certain(url),
        doi=doi,
        version=_certain(version),
        retrieved=retrieved,
    )


def _doi(block: dict[str, Any], problems: list[str]) -> str | None:
    """`source.doi`: the key is required, an empty value means the provider mints none.

    Accepted as a provider writes it - bare, `doi:`-prefixed, or as a `doi.org` URL - and stored
    bare, which is the form a citation carries. That is parsing a declared format, not coercing a
    value: nothing is guessed, and nothing unparseable is repaired.
    """
    if "doi" not in block:
        problems.append(
            "source.doi: required. ADR-0003 point 1 fixes the shape and RF-1 names a DatasetDOI; "
            'leave it "" when the provider mints none'
        )
        return None
    value = block["doi"]
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    if not isinstance(value, str):
        problems.append(f"source.doi: expected a string, found {type(value).__name__}")
        return None

    bare = value.strip()
    lowered = bare.lower()
    for prefix in DOI_PREFIXES:
        if lowered.startswith(prefix):
            bare = bare[len(prefix) :]
            break
    if not DOI.match(bare):
        problems.append(
            f"source.doi: {value!r} is not a DOI. A DOI names 10.<registrant>/<suffix>, and an "
            "identifier that does not resolve is worse than none: it reads as a citable version "
            'and is not one. Leave it "" if the provider mints none'
        )
        return None
    return bare


def _licence(document: dict[str, Any], problems: list[str]) -> Licence | None:
    block = _section(document, "licence", problems)
    if block is None:
        return None
    spdx = _text(block, "spdx", problems, where="licence")
    terms_url = _text(block, "terms_url", problems, where="licence")
    terms_read = _date(block, "terms_read", problems, where="licence")
    redistribution = block.get("redistribution_permitted")
    if not isinstance(redistribution, bool):
        problems.append(
            "licence.redistribution_permitted: required, and it is true or false. "
            "Absent is not false: it means nobody checked."
        )
        redistribution = None
    notes = block.get("notes", "")
    if not isinstance(notes, str):
        problems.append(f"licence.notes: expected a string, found {type(notes).__name__}")
        notes = None
    if None in (spdx, terms_url, notes) or terms_read is None or redistribution is None:
        return None
    return Licence(
        spdx=_certain(spdx),
        terms_url=_certain(terms_url),
        terms_read=terms_read,
        redistribution_permitted=redistribution,
        notes=_certain(notes),
    )


def _identifier_list(
    block: dict[str, Any], key: str, problems: list[str], *, where: str
) -> tuple[str, ...] | None:
    """An explicit list of identifiers. `"all"` is the thing ADR-0003 point 3 refuses.

    A count is refused for the same reason as `"all"`: eighteen participants is not a statement
    about *which* eighteen, and `DS-003` keeps two provider-excluded identifiers in its own
    `participants.tsv`, so "all" and "18" are both answers that silently include them.
    """
    label = f"{where}.{key}"
    value = block.get(key)
    if isinstance(value, str):
        problems.append(
            f"{label}: {value!r} is not a list. ADR-0003 point 3 requires the subset enumerated, "
            "never 'all'."
        )
        return None
    if isinstance(value, int) and not isinstance(value, bool):
        problems.append(f"{label}: {value} is a count, not a list of identifiers")
        return None
    if not isinstance(value, list):
        problems.append(f"{label}: expected a list, found {type(value).__name__}")
        return None
    if not value:
        problems.append(f"{label}: the list is empty, so no subset is declared")
        return None
    entries: list[str] = []
    for index, entry in enumerate(value):
        if not isinstance(entry, str) or not entry.strip():
            problems.append(f"{label}[{index}]: {entry!r} is not an identifier")
            continue
        entries.append(entry)
    duplicates = sorted({e for e in entries if entries.count(e) > 1})
    if duplicates:
        problems.append(f"{label}: repeated identifiers {duplicates}")
        return None
    if len(entries) != len(value):
        return None
    return tuple(entries)


def _selection(document: dict[str, Any], problems: list[str]) -> Selection | None:
    block = _section(document, "selection", problems)
    if block is None:
        return None
    reason = _text(block, "reason", problems, where="selection")
    approved_by = _text(block, "approved_by", problems, where="selection")
    approved = _date(block, "approved", problems, where="selection", optional=True)
    participants = _identifier_list(block, "participants", problems, where="selection")
    sessions = block.get("sessions")
    if sessions is None or sessions == []:
        # A dataset with one unnamed session per participant declares none, and DS-003 is one.
        # An empty list is a statement; a wrong type is not.
        sessions_tuple: tuple[str, ...] | None = ()
    else:
        sessions_tuple = _identifier_list(block, "sessions", problems, where="selection")
    if reason is None or approved_by is None or participants is None or sessions_tuple is None:
        return None
    return Selection(
        reason=reason,
        approved_by=approved_by,
        approved=approved,
        participants=participants,
        sessions=sessions_tuple,
    )


def _files(document: dict[str, Any], problems: list[str]) -> tuple[FileEntry, ...] | None:
    entries = document.get("files")
    if entries is None:
        problems.append("files: the section is missing")
        return None
    if not isinstance(entries, list):
        problems.append(f"files: expected a list, found {type(entries).__name__}")
        return None
    if not entries:
        problems.append("files: the list is empty, so this manifest verifies nothing")
        return None
    built: list[FileEntry] = []
    seen: set[PurePosixPath] = set()
    for index, entry in enumerate(entries):
        label = f"files[{index}]"
        if not isinstance(entry, dict):
            problems.append(f"{label}: expected a mapping, found {type(entry).__name__}")
            continue
        for key in sorted(set(entry) - FILE_KEYS):
            problems.append(f"{label}: unknown key {key!r}; allowed: {sorted(FILE_KEYS)}")
        raw_path = _text(entry, "path", problems, where=label)
        path = _relative_posix(raw_path, f"{label}.path", problems) if raw_path else None
        size = entry.get("bytes")
        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            problems.append(f"{label}.bytes: expected a non-negative integer, found {size!r}")
            size = None
        digest = entry.get("sha256")
        if not isinstance(digest, str) or not SHA256.match(digest):
            problems.append(
                f"{label}.sha256: {digest!r} is not 64 lowercase hex characters. "
                "ADR-0003 point 4: verification is a precondition, not a courtesy."
            )
            digest = None
        if path is None or size is None or digest is None:
            continue
        if path in seen:
            problems.append(f"{label}.path: {path.as_posix()} is listed more than once")
            continue
        seen.add(path)
        built.append(FileEntry(path=path, size_bytes=size, sha256=digest))
    if len(built) != len(entries):
        return None
    return tuple(built)


def _integrity(document: dict[str, Any], problems: list[str]) -> Integrity | None:
    block = _section(document, "integrity", problems)
    if block is None:
        return None
    hashed = _date(block, "hashed", problems, where="integrity", optional=True)
    tool = _text(block, "tool", problems, where="integrity")
    total = block.get("total_bytes")
    if not isinstance(total, int) or isinstance(total, bool) or total < 0:
        problems.append(f"integrity.total_bytes: expected a non-negative integer, found {total!r}")
        total = None
    if tool is None or total is None:
        return None
    return Integrity(hashed=hashed, tool=tool, total_bytes=total)


def _total_bytes_agrees(
    files: tuple[FileEntry, ...], integrity: Integrity, problems: list[str]
) -> None:
    """One number stated twice must be asserted to agree, or the manifest rots quietly.

    A `total_bytes` that disagrees with the file list means a file was added or removed by hand
    after the digests were computed, which is exactly the drift ADR-0003 says the checksum check
    exists to detect — and this one costs a sum rather than a read of every byte.
    """
    stated = integrity.total_bytes
    summed = sum(entry.size_bytes for entry in files)
    if stated != summed:
        problems.append(
            f"integrity.total_bytes says {stated} but the file list sums to {summed}; "
            "a manifest edited by hand after hashing describes bytes nobody verified"
        )
