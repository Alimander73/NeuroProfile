"""The one module in this project that reaches the network.

Story `#33` of `PRD-001`: requirement `RF-4`, completing `RF-1`, and `RNF-6` — *the acquisition
command is the only one*. `tests/test_layer_boundaries.py` names this file in `NETWORK_ALLOWED`
and refuses the import to every other module in the package.

## The gate, and what it honestly is

`ADR-0003` point 5: *"Downloading data is a decision for the owner, not a routine agent task."*

So `fetch` refuses a manifest whose `selection.approved` is empty, **before any request is made**,
and `draft` refuses to run without the approval stated on the command line, which it then writes
into the manifest it produces.

This is a **record**, not a security boundary, and saying otherwise would be the kind of claim this
repository exists to avoid: anybody who can run the command can type a date. What it buys is that
every byte on disk is traceable to a named approval with a date, in a file that is versioned and
reviewed — which is `ADR-0003` point 3's *"a stated, reviewable decision rather than an accident of
whoever ran the download"*.

## Two commands, because a manifest cannot describe a download that has not happened

`fetch` is the reproducible path: it takes a manifest, downloads exactly the paths it names, and
verifies every digest. Anyone can re-run it and get the same bytes or an error.

`draft` is how a manifest comes to exist in the first place. A file list, byte sizes and `sha256`s
are not knowable before the files are fetched, so this is the one place they are produced — and
producing them with a shipped, re-runnable command rather than a one-off script is what lets the
manifest's provenance be a command instead of somebody's word.

## Writes are atomic

Every file is written to a neighbouring temporary name and renamed once complete, so a partial
download never carries the final name. That is what makes "the size already matches, skip it" safe
to do on a re-run, and a re-run of 379 MiB over a dropped connection is otherwise a re-download.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

import yaml

from neuroprofile.data.checksums import Report, default_root, digest, verify
from neuroprofile.data.manifests import Manifest, ManifestError, load_manifest

__all__ = [
    "EXIT_FAILED",
    "EXIT_NOT_APPROVED",
    "EXIT_OK",
    "EXIT_UNUSABLE_MANIFEST",
    "OPENNEURO",
    "AcquisitionError",
    "Available",
    "Fetched",
    "NotApproved",
    "Transport",
    "approval_problems",
    "catalogue",
    "default_transport",
    "download",
    "draft",
    "fetch",
    "file_url",
    "main",
    "retrying",
    "select",
]


class _Plain(yaml.SafeDumper):
    """`safe_dump` writes `&id001` / `*id001` when one date object is used three times.

    It round-trips perfectly and it is unreadable. A manifest is reviewed by a person — ADR-0003
    point 3 calls the subset "a stated, reviewable decision" — and an alias in a `terms_read` field
    is exactly what makes a reviewer skip the line.
    """

    def ignore_aliases(self, data: object) -> bool:
        return True


OPENNEURO = "https://openneuro.org"
GRAPHQL = f"{OPENNEURO}/crn/graphql"
SNAPSHOT_FILES = OPENNEURO + "/crn/datasets/{dataset}/snapshots/{tag}/files/{key}"

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_UNUSABLE_MANIFEST = 2
EXIT_NOT_APPROVED = 3
"""Its own code. "Nobody approved this" is not "the download failed"."""


class AcquisitionError(RuntimeError):
    """A download could not be completed, or a provider answered something unusable."""


class NotApproved(AcquisitionError):
    """`ADR-0003` point 5 was not satisfied. Raised before any request is made."""


@dataclass(frozen=True, slots=True)
class Transport:
    """Every network call in this module goes through here.

    A seam, not a mock. The default is the real implementation, and the suite passes a `Transport`
    whose members raise, so a test can assert that **nothing was requested**. `RNF-2` holds because
    no test ever builds the default one.
    """

    get: Callable[[str], bytes]
    post_json: Callable[[str, dict[str, Any]], dict[str, Any]]


@dataclass(frozen=True, slots=True)
class Available:
    """One file the provider says the snapshot holds."""

    path: PurePosixPath
    size_bytes: int


@dataclass(frozen=True, slots=True)
class Fetched:
    """One file now on disk, with what it actually weighs and hashes to."""

    path: PurePosixPath
    size_bytes: int
    sha256: str
    skipped: bool


# --- the network, behind one seam ---------------------------------------------------------


def _get(url: str, *, timeout: float = 300.0) -> bytes:
    request = urllib.request.Request(url, headers={"Accept": "*/*"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload: bytes = response.read()
    return payload


def _post_json(url: str, payload: dict[str, Any], *, timeout: float = 120.0) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        answer: dict[str, Any] = json.load(response)
    return answer


def retrying[**P, T](
    call: Callable[P, T],
    *,
    attempts: int = 3,
    pause: float = 2.0,
    wait: Callable[[float], None] = time.sleep,
) -> Callable[P, T]:
    """Try again on a transient failure, and give up loudly rather than silently.

    This sits **above** the seam, wrapping the real transport in `default_transport`, which is the
    only reason it can be tested at all: the suite exercises it with a plain callable that fails
    twice and then succeeds. A retry buried inside `_get` would have been network code testable
    only over the network.

    It exists because the provider produced one: regenerating this project's first real manifest
    hit `HTTP 500` from OpenNeuro's GraphQL endpoint on a request that had succeeded minutes
    earlier, with every byte already on disk.
    """
    if attempts < 1:
        raise ValueError("attempts must be at least 1")

    def attempt(*args: P.args, **kwargs: P.kwargs) -> T:
        last: Exception | None = None
        for number in range(1, attempts + 1):
            try:
                return call(*args, **kwargs)
            except (urllib.error.URLError, TimeoutError, OSError) as error:
                last = error
                if number < attempts:
                    wait(pause * number)
        raise AcquisitionError(
            f"the provider failed {attempts} times in a row; the last was: {last}"
        ) from last

    return attempt


def default_transport(*, attempts: int = 3) -> Transport:
    """The real one. Never constructed by the suite — that is what keeps `RNF-2` true."""
    return Transport(
        get=retrying(_get, attempts=attempts), post_json=retrying(_post_json, attempts=attempts)
    )


def file_url(dataset: str, tag: str, path: PurePosixPath | str) -> str:
    """OpenNeuro addresses a file in a snapshot by its path with `/` written as `:`."""
    return SNAPSHOT_FILES.format(dataset=dataset, tag=tag, key=str(path).replace("/", ":"))


# --- what the provider holds ----------------------------------------------------------------

_FIELDS = "id filename size directory"
_QUERY = '{{ snapshot(datasetId: "{dataset}", tag: "{tag}") {{ files{tree} {{ {fields} }} }} }}'


def catalogue(dataset: str, tag: str, *, transport: Transport) -> tuple[Available, ...]:
    """Every file in one snapshot, walked depth-first. Reaches the network once per directory."""
    found: list[Available] = []
    queue: list[tuple[str, dict[str, Any]]] = [
        ("", node) for node in _tree(dataset, tag, None, transport)
    ]
    while queue:
        prefix, node = queue.pop(0)
        path = f"{prefix}{node['filename']}"
        if node.get("directory"):
            queue.extend(
                (f"{path}/", child) for child in _tree(dataset, tag, node["id"], transport)
            )
        else:
            found.append(Available(path=PurePosixPath(path), size_bytes=int(node["size"] or 0)))
    if not found:
        raise AcquisitionError(f"{dataset} {tag}: the provider lists no files at all")
    return tuple(sorted(found, key=lambda entry: str(entry.path)))


def _tree(
    dataset: str, tag: str, tree_id: str | None, transport: Transport
) -> list[dict[str, Any]]:
    query = _QUERY.format(
        dataset=dataset,
        tag=tag,
        tree="" if tree_id is None else f'(tree: "{tree_id}")',
        fields=_FIELDS,
    )
    answer = transport.post_json(GRAPHQL, {"query": query})
    if "errors" in answer:
        raise AcquisitionError(
            f"{dataset} {tag}: the provider refused the query: {answer['errors']}"
        )
    try:
        snapshot = answer["data"]["snapshot"]
        files = snapshot["files"]
    except (KeyError, TypeError) as error:
        raise AcquisitionError(
            f"{dataset} {tag}: the provider's answer has no file list ({error})"
        ) from error
    if not isinstance(files, list):
        raise AcquisitionError(f"{dataset} {tag}: the provider's file list is not a list")
    return files


def select(
    entries: Sequence[Available], include: Sequence[str], exclude: Sequence[str] = ()
) -> tuple[Available, ...]:
    """The subset, by glob on the posix path. **Exclusions win**, and are applied first.

    `fnmatch` is used, so `*` crosses `/` — `*.json` means *every* JSON anywhere, not only at the
    root. That is surprising enough to say out loud, and it is why `exclude` exists and why the
    manifest records the resulting **paths** rather than the patterns: the patterns are how a
    subset was derived once, the file list is what it is.
    """
    chosen = [
        entry
        for entry in entries
        if not any(fnmatch.fnmatch(str(entry.path), rule) for rule in exclude)
        and any(fnmatch.fnmatch(str(entry.path), rule) for rule in include)
    ]
    if not chosen:
        raise AcquisitionError(
            f"the selection matches none of the {len(entries)} files the provider holds; "
            f"include={list(include)} exclude={list(exclude)}"
        )
    return tuple(chosen)


# --- fetching -------------------------------------------------------------------------------


def download(
    dataset: str,
    tag: str,
    entries: Sequence[Available],
    root: Path,
    *,
    transport: Transport,
    announce: Callable[[Fetched], None] | None = None,
) -> tuple[Fetched, ...]:
    """Fetch these paths under `root`, writing each atomically. Nothing outside `root` is written.

    A file already on disk at the declared size is kept and hashed rather than re-fetched. That is
    safe only because a download in progress never carries its final name.
    """
    root = root.resolve()
    done: list[Fetched] = []
    for entry in entries:
        target = (root / entry.path).resolve()
        if root not in target.parents:
            raise AcquisitionError(
                f"{entry.path} would be written outside {root.as_posix()}; refusing"
            )
        if target.is_file() and target.stat().st_size == entry.size_bytes:
            found, read = digest(target)
            fetched = Fetched(path=entry.path, size_bytes=read, sha256=found, skipped=True)
        else:
            payload = transport.get(file_url(dataset, tag, entry.path))
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(f".{target.name}.part")
            temporary.write_bytes(payload)
            temporary.replace(target)
            found, read = digest(target)
            fetched = Fetched(path=entry.path, size_bytes=read, sha256=found, skipped=False)
        done.append(fetched)
        if announce is not None:
            announce(fetched)
    return tuple(done)


def approval_problems(manifest: Manifest) -> list[str]:
    """`ADR-0003` point 5, as a list rather than a boolean, so the reason travels."""
    problems: list[str] = []
    if manifest.selection.approved is None:
        problems.append(
            f"{manifest.id}: selection.approved is empty. ADR-0003 point 5 makes downloading a "
            "decision for the owner, and this manifest records none. Nothing was requested"
        )
    if not manifest.selection.approved_by.strip():
        problems.append(f"{manifest.id}: selection.approved_by names nobody")
    if not manifest.files:
        problems.append(f"{manifest.id}: the manifest names no files to fetch")
    return problems


def fetch(
    manifest: Manifest,
    root: Path,
    *,
    dataset: str,
    tag: str,
    transport: Transport,
    announce: Callable[[Fetched], None] | None = None,
) -> Report:
    """Download exactly what the manifest names, then verify it. Raises `NotApproved` first.

    The order is the point: the approval is checked before a `Transport` member is ever called, so
    an unapproved manifest costs nothing and reaches nobody.
    """
    problems = approval_problems(manifest)
    if problems:
        raise NotApproved("\n".join(problems))
    entries = tuple(
        Available(path=entry.path, size_bytes=entry.size_bytes) for entry in manifest.files
    )
    download(dataset, tag, entries, root, transport=transport, announce=announce)
    return verify(manifest, root)


# --- drafting the manifest --------------------------------------------------------------------


def draft(
    *,
    dataset: str,
    tag: str,
    identifier: str,
    name: str,
    datasheet: str,
    doi: str,
    url: str,
    provider: str,
    licence: str,
    terms_url: str,
    redistribution_permitted: bool,
    reason: str,
    approved_by: str,
    approved: dt.date,
    include: Sequence[str],
    exclude: Sequence[str],
    root: Path,
    today: dt.date,
    transport: Transport,
    announce: Callable[[Fetched], None] | None = None,
) -> str:
    """Fetch a chosen subset and return the manifest that describes **what was actually fetched**.

    Every number in the result is measured from the bytes on disk: the sizes and digests come from
    hashing the files, not from what the provider said they would be. A provider that serves
    something other than what it listed produces a manifest that describes the bytes, and `verify`
    then agrees with it — which is why the datasheet, reviewed by a person, is the other half of
    `ADR-0003` point 5 and this command is not.
    """
    if not approved_by.strip():
        raise NotApproved("a draft needs the approval it will record: approved_by names nobody")
    chosen = select(catalogue(dataset, tag, transport=transport), include, exclude)
    fetched = download(dataset, tag, chosen, root, transport=transport, announce=announce)
    participants = sorted(
        {
            part
            for entry in fetched
            for part in (str(entry.path).split("/")[0],)
            if part.startswith("sub-")
        }
    )
    document: dict[str, Any] = {
        "id": identifier,
        "name": name,
        "datasheet": datasheet,
        "source": {
            "provider": provider,
            "url": url,
            "doi": doi,
            "version": tag if tag.startswith("v") else f"v{tag}",
            "retrieved": today,
        },
        "licence": {
            "spdx": licence,
            "terms_url": terms_url,
            "terms_read": today,
            "redistribution_permitted": redistribution_permitted,
            "notes": "",
        },
        "selection": {
            "reason": reason,
            "approved_by": approved_by,
            "approved": approved,
            "participants": participants,
            "sessions": [],
        },
        "files": [
            {
                "path": str(entry.path),
                "bytes": entry.size_bytes,
                "sha256": entry.sha256,
            }
            for entry in fetched
        ],
        "integrity": {
            "hashed": today,
            "tool": "python -m neuroprofile.data.checksums",
            "total_bytes": sum(entry.size_bytes for entry in fetched),
        },
    }
    return yaml.dump(document, Dumper=_Plain, sort_keys=False, allow_unicode=True, width=100)


# --- the command --------------------------------------------------------------------------------


def main(argv: Sequence[str] | None = None, prog: str | None = None) -> int:
    """`python -m neuroprofile.data.acquire fetch|draft …`.

    `prog` is what the usage line calls this command. It defaults to the documented `python -m`
    form, which `RF-2` of `PRD-004` keeps working unchanged; `neuroprofile acquire` passes its own
    name so that a usage line never names an invocation the reader did not type.
    """
    parser = argparse.ArgumentParser(
        prog=prog or "python -m neuroprofile.data.acquire",
        description="Fetch an approved dataset. ADR-0003 point 5: the approval is the owner's.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    fetching = sub.add_parser("fetch", help="download exactly what a manifest names, and verify")
    fetching.add_argument("manifest", type=Path)
    fetching.add_argument("--dataset", required=True)
    fetching.add_argument("--tag", required=True)
    fetching.add_argument("--root", type=Path, default=None)

    drafting = sub.add_parser("draft", help="fetch a subset and write the manifest describing it")
    drafting.add_argument("--dataset", required=True)
    drafting.add_argument("--tag", required=True)
    drafting.add_argument("--id", required=True, dest="identifier")
    drafting.add_argument("--name", required=True)
    drafting.add_argument("--datasheet", required=True)
    drafting.add_argument("--doi", required=True)
    drafting.add_argument("--url", required=True)
    drafting.add_argument("--provider", default="OpenNeuro")
    drafting.add_argument("--licence", required=True)
    drafting.add_argument("--terms-url", required=True)
    drafting.add_argument("--redistribution-permitted", action="store_true")
    drafting.add_argument("--reason", required=True)
    drafting.add_argument("--approved-by", required=True)
    drafting.add_argument("--approved", required=True, type=dt.date.fromisoformat)
    drafting.add_argument("--include", action="append", required=True)
    drafting.add_argument("--exclude", action="append", default=[])
    drafting.add_argument("--out", type=Path, required=True)
    drafting.add_argument("--root", type=Path, default=None)

    arguments = parser.parse_args(argv)
    transport = default_transport()

    def announce(entry: Fetched) -> None:
        verb = "kept" if entry.skipped else "got"
        print(f"{verb:>4} {entry.size_bytes:>12,}  {entry.path}")

    if arguments.command == "fetch":
        try:
            manifest = load_manifest(arguments.manifest)
        except ManifestError as error:
            print(error, file=sys.stderr)
            return EXIT_UNUSABLE_MANIFEST
        root = arguments.root or default_root(manifest.id)
        try:
            report = fetch(
                manifest,
                root,
                dataset=arguments.dataset,
                tag=arguments.tag,
                transport=transport,
                announce=announce,
            )
        except NotApproved as error:
            print(error, file=sys.stderr)
            return EXIT_NOT_APPROVED
        except AcquisitionError as error:
            print(error, file=sys.stderr)
            return EXIT_FAILED
        print(report.summary())
        return EXIT_OK if report.ok else EXIT_FAILED

    root = arguments.root or default_root(arguments.identifier)
    try:
        text = draft(
            dataset=arguments.dataset,
            tag=arguments.tag,
            identifier=arguments.identifier,
            name=arguments.name,
            datasheet=arguments.datasheet,
            doi=arguments.doi,
            url=arguments.url,
            provider=arguments.provider,
            licence=arguments.licence,
            terms_url=arguments.terms_url,
            redistribution_permitted=arguments.redistribution_permitted,
            reason=arguments.reason,
            approved_by=arguments.approved_by,
            approved=arguments.approved,
            include=arguments.include,
            exclude=arguments.exclude,
            root=root,
            today=dt.date.today(),
            transport=transport,
            announce=announce,
        )
    except NotApproved as error:
        print(error, file=sys.stderr)
        return EXIT_NOT_APPROVED
    except AcquisitionError as error:
        print(error, file=sys.stderr)
        return EXIT_FAILED
    arguments.out.parent.mkdir(parents=True, exist_ok=True)
    arguments.out.write_text(text, encoding="utf-8")
    print(f"wrote {arguments.out}")
    return EXIT_OK


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
