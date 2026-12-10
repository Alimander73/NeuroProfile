"""The one module that may reach the network, tested without reaching it.

Story #33 of PRD-001: requirements `RF-4` and `RNF-6`, criterion `CA-7`.

`RNF-2` says the suite cannot reach the network, and that it is a property of the build rather than
a mock. So `Transport` is a **seam**, not a mock: the real implementation is the default and no
test here ever builds it. `refusing()` returns a transport whose members raise, which is how the
most important test in this file - an unapproved manifest costs nothing and reaches nobody - can
assert that **no request was attempted**, rather than asserting that a stub was not called.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import urllib.error
from dataclasses import replace
from pathlib import Path, PurePosixPath
from typing import Any

import pytest
import yaml

from neuroprofile.data.acquire import (
    EXIT_NOT_APPROVED,
    EXIT_UNUSABLE_MANIFEST,
    AcquisitionError,
    Available,
    NotApproved,
    Transport,
    approval_problems,
    catalogue,
    download,
    draft,
    fetch,
    file_url,
    main,
    retrying,
    select,
)
from neuroprofile.data.manifests import parse_manifest

DATASET = "ds000000"
TAG = "1.0.0"

PAYLOADS: dict[str, bytes] = {
    "dataset_description.json": b'{"Name": "a fixture"}',
    "participants.tsv": b"participant_id\tanalysis_included\nsub-001\ttrue\n",
    "sub-001/eeg/sub-001_task-t_eeg.vhdr": b"header",
    "sub-001/eeg/sub-001_task-t_eeg.eeg": b"signal bytes, pretend",
    "sub-001/pupil/sub-001_task-t_pupil.tsv": b"pupil, not wanted",
    "sourcedata/sub-001.xdf": b"the original stream, not wanted",
}


def refusing() -> Transport:
    """A transport that fails the test if anything touches the network."""

    def no_get(url: str) -> bytes:
        raise AssertionError(f"the network was reached: GET {url}")

    def no_post(url: str, payload: dict[str, Any]) -> dict[str, Any]:
        raise AssertionError(f"the network was reached: POST {url}")

    return Transport(get=no_get, post_json=no_post)


def serving(payloads: dict[str, bytes] | None = None) -> tuple[Transport, list[str]]:
    """A transport that answers from `PAYLOADS`, and the list of URLs it was asked for."""
    held = PAYLOADS if payloads is None else payloads
    asked: list[str] = []

    def get(url: str) -> bytes:
        asked.append(url)
        key = url.rsplit("/files/", 1)[-1].replace(":", "/")
        if key not in held:
            raise AcquisitionError(f"the provider has no {key}")
        return held[key]

    def post_json(url: str, payload: dict[str, Any]) -> dict[str, Any]:
        asked.append(url)
        query = str(payload["query"])
        prefix = ""
        if "tree:" in query:
            prefix = query.split('tree: "', 1)[1].split('"', 1)[0] + "/"
        names: dict[str, bool] = {}
        for path in held:
            if not path.startswith(prefix):
                continue
            rest = path[len(prefix) :]
            head, slash, _ = rest.partition("/")
            names[head] = bool(slash)
        files = [
            {
                "id": f"{prefix}{name}",
                "filename": name,
                "size": 0 if is_dir else len(held[f"{prefix}{name}"]),
                "directory": is_dir,
            }
            for name, is_dir in sorted(names.items())
        ]
        return {"data": {"snapshot": {"files": files}}}

    return Transport(get=get, post_json=post_json), asked


def manifest_text(
    *, approved: str, approved_by: str = "owner", files: list[str] | None = None
) -> str:
    chosen = ["dataset_description.json"] if files is None else files
    document: dict[str, Any] = {
        "id": "DS-003",
        "name": "a fixture",
        "datasheet": "docs/science/datasets/DS-003.md",
        "source": {
            "provider": "OpenNeuro",
            "url": f"https://openneuro.org/datasets/{DATASET}",
            "doi": "10.0000/fixture.ds-003.v1",
            "version": f"v{TAG}",
            "retrieved": dt.date(2026, 12, 10),
        },
        "licence": {
            "spdx": "CC0-1.0",
            "terms_url": "https://openneuro.org/",
            "terms_read": dt.date(2026, 12, 8),
            "redistribution_permitted": True,
            "notes": "",
        },
        "selection": {
            "reason": "a fixture",
            "approved_by": approved_by,
            "approved": approved,
            "participants": ["sub-001"],
            "sessions": [],
        },
        "files": [
            {
                "path": path,
                "bytes": len(PAYLOADS[path]),
                "sha256": hashlib.sha256(PAYLOADS[path]).hexdigest(),
            }
            for path in chosen
        ],
        "integrity": {
            "hashed": "",
            "tool": "python -m neuroprofile.data.checksums",
            "total_bytes": sum(len(PAYLOADS[path]) for path in chosen),
        },
    }
    return yaml.safe_dump(document, sort_keys=False)


def parsed(**kwargs: Any) -> Any:
    return parse_manifest(manifest_text(**kwargs), source="<test>")


# --- the gate: ADR-0003 point 5, checked before anything is requested ----------------------


def test_an_unapproved_manifest_reaches_nobody(tmp_path: Path) -> None:
    """Criterion `CA-7`, and the reason the transport is a seam rather than a mock.

    The transport raises on any use, so this asserts that **no request was attempted** - not that
    a stub went uncalled.
    """
    with pytest.raises(NotApproved, match="ADR-0003 point 5"):
        fetch(
            parsed(approved=""),
            tmp_path,
            dataset=DATASET,
            tag=TAG,
            transport=refusing(),
        )


def test_an_approved_manifest_is_fetched_and_verified(tmp_path: Path) -> None:
    transport, asked = serving()
    report = fetch(
        parsed(approved="2026-12-10"),
        tmp_path,
        dataset=DATASET,
        tag=TAG,
        transport=transport,
    )
    assert report.ok
    assert len(asked) == 1
    assert (tmp_path / "dataset_description.json").read_bytes() == (
        PAYLOADS["dataset_description.json"]
    )


def test_a_manifest_approved_by_nobody_is_refused(tmp_path: Path) -> None:
    """Unreachable through the loader, which already refuses an empty `approved_by`, and kept
    anyway: `fetch` takes a `Manifest`, and nothing stops a caller building one by hand."""
    approved = parsed(approved="2026-12-10")
    anonymous = replace(approved, selection=replace(approved.selection, approved_by="  "))
    with pytest.raises(NotApproved, match="names nobody"):
        fetch(anonymous, tmp_path, dataset=DATASET, tag=TAG, transport=refusing())


def test_a_manifest_naming_no_files_is_refused(tmp_path: Path) -> None:
    approved = parsed(approved="2026-12-10")
    empty = replace(approved, files=())
    with pytest.raises(NotApproved, match="names no files"):
        fetch(empty, tmp_path, dataset=DATASET, tag=TAG, transport=refusing())


def test_the_refusal_says_what_is_missing_rather_than_returning_a_flag() -> None:
    problems = approval_problems(parsed(approved=""))
    assert len(problems) == 1
    assert "selection.approved is empty" in problems[0]
    assert "Nothing was requested" in problems[0]


def test_an_approved_manifest_has_nothing_to_report() -> None:
    assert approval_problems(parsed(approved="2026-12-10")) == []


def test_the_command_exits_with_its_own_code_when_nobody_approved(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """`3`, not `1`: "nobody approved this" is not "the download failed"."""
    path = tmp_path / "DS-003.yaml"
    path.write_text(manifest_text(approved=""), encoding="utf-8")
    code = main(["fetch", str(path), "--dataset", DATASET, "--tag", TAG, "--root", str(tmp_path)])
    assert code == EXIT_NOT_APPROVED
    assert "ADR-0003 point 5" in capsys.readouterr().err


def test_the_command_refuses_an_unreadable_manifest_before_anything_else(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "broken.yaml"
    path.write_text("id: not a dataset id\n", encoding="utf-8")
    code = main(["fetch", str(path), "--dataset", DATASET, "--tag", TAG, "--root", str(tmp_path)])
    assert code == EXIT_UNUSABLE_MANIFEST
    assert "usable manifest" in capsys.readouterr().err


def test_the_repositorys_own_template_is_refused_by_the_command(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The positive control: a shape with empty digests must never be fetchable."""
    template = Path(__file__).resolve().parents[1] / "data" / "manifests" / "_template.yaml"
    code = main(
        ["fetch", str(template), "--dataset", DATASET, "--tag", TAG, "--root", str(tmp_path)]
    )
    assert code == EXIT_UNUSABLE_MANIFEST
    assert list(tmp_path.iterdir()) == []


def test_drafting_without_an_approver_is_refused(tmp_path: Path) -> None:
    with pytest.raises(NotApproved, match="names nobody"):
        draft(
            dataset=DATASET,
            tag=TAG,
            identifier="DS-003",
            name="n",
            datasheet="docs/science/datasets/DS-003.md",
            doi="10.0000/x.v1",
            url="https://openneuro.org/",
            provider="OpenNeuro",
            licence="CC0-1.0",
            terms_url="https://openneuro.org/",
            redistribution_permitted=True,
            reason="r",
            approved_by="  ",
            approved=dt.date(2026, 12, 10),
            include=["*"],
            exclude=[],
            root=tmp_path,
            today=dt.date(2026, 12, 10),
            transport=refusing(),
        )


# --- the selection -------------------------------------------------------------------------


def available(*paths: str) -> list[Available]:
    """Sorted, because `select` and `download` preserve the order they are given."""
    return [Available(path=PurePosixPath(p), size_bytes=len(PAYLOADS[p])) for p in sorted(paths)]


def test_exclusions_win_over_inclusions() -> None:
    chosen = select(available(*PAYLOADS), include=["*"], exclude=["sourcedata/*", "*/pupil/*"])
    assert [str(e.path) for e in chosen] == [
        "dataset_description.json",
        "participants.tsv",
        "sub-001/eeg/sub-001_task-t_eeg.eeg",
        "sub-001/eeg/sub-001_task-t_eeg.vhdr",
    ]


def test_a_star_crosses_a_slash_which_is_why_exclusions_exist() -> None:
    """Surprising enough to assert: `*.tsv` is every TSV anywhere, not only at the root."""
    chosen = select(available(*PAYLOADS), include=["*.tsv"], exclude=[])
    assert [str(e.path) for e in chosen] == [
        "participants.tsv",
        "sub-001/pupil/sub-001_task-t_pupil.tsv",
    ]


def test_a_selection_that_matches_nothing_is_refused() -> None:
    with pytest.raises(AcquisitionError, match="matches none of the"):
        select(available(*PAYLOADS), include=["*.nope"], exclude=[])


def test_the_file_url_writes_a_slash_as_a_colon() -> None:
    url = file_url(DATASET, TAG, "sub-001/eeg/x.vhdr")
    assert url.endswith("/files/sub-001:eeg:x.vhdr")
    assert f"/datasets/{DATASET}/snapshots/{TAG}/" in url


# --- walking what the provider holds ---------------------------------------------------------


def test_the_catalogue_walks_into_directories() -> None:
    transport, asked = serving()
    found = catalogue(DATASET, TAG, transport=transport)
    assert [str(e.path) for e in found] == sorted(PAYLOADS)
    assert all(e.size_bytes == len(PAYLOADS[str(e.path)]) for e in found)
    assert len(asked) == 5, "the root, sourcedata, sub-001, and its eeg and pupil"


def test_a_provider_that_lists_nothing_is_an_error() -> None:
    transport, _ = serving({})
    with pytest.raises(AcquisitionError, match="lists no files at all"):
        catalogue(DATASET, TAG, transport=transport)


def test_a_provider_that_answers_with_errors_is_an_error() -> None:
    def post_json(url: str, payload: dict[str, Any]) -> dict[str, Any]:
        return {"errors": [{"message": "no such dataset"}]}

    transport = Transport(get=refusing().get, post_json=post_json)
    with pytest.raises(AcquisitionError, match="refused the query"):
        catalogue(DATASET, TAG, transport=transport)


def test_a_provider_answering_something_shapeless_is_an_error() -> None:
    def post_json(url: str, payload: dict[str, Any]) -> dict[str, Any]:
        return {"data": {"snapshot": None}}

    transport = Transport(get=refusing().get, post_json=post_json)
    with pytest.raises(AcquisitionError, match="no file list"):
        catalogue(DATASET, TAG, transport=transport)


# --- writing ------------------------------------------------------------------------------------


def test_every_file_lands_where_the_manifest_says(tmp_path: Path) -> None:
    transport, _ = serving()
    done = download(DATASET, TAG, available(*PAYLOADS), tmp_path, transport=transport)
    assert len(done) == len(PAYLOADS)
    for entry in done:
        target = tmp_path / entry.path
        assert target.read_bytes() == PAYLOADS[str(entry.path)]
        assert entry.sha256 == hashlib.sha256(PAYLOADS[str(entry.path)]).hexdigest()
        assert entry.skipped is False


def test_no_temporary_file_is_left_behind(tmp_path: Path) -> None:
    """What this asserts, and what it does not.

    `download` writes to a neighbouring `.part` name and renames, so a download in progress never
    carries the final name - which is what makes "the size already matches, skip it" safe on a
    re-run. This test asserts only that **no temporary file survives**.

    The atomicity itself is **not** asserted, and that is a measured gap rather than an assumption:
    replacing the write-and-rename with a direct `write_bytes` leaves every test in this file
    passing. The difference is visible only to a reader who interrupts the process mid-write, which
    nothing here can arrange, and a contrived test that hooked the write would assert the
    implementation rather than the property.
    """
    transport, _ = serving()
    download(DATASET, TAG, available("participants.tsv"), tmp_path, transport=transport)
    assert [p.name for p in tmp_path.rglob("*") if p.is_file()] == ["participants.tsv"]
    assert list(tmp_path.rglob(".*.part")) == []


def test_an_interrupted_download_leaves_nothing_at_the_final_name(tmp_path: Path) -> None:
    def dropping(url: str) -> bytes:
        raise AcquisitionError("the connection dropped")

    transport = Transport(get=dropping, post_json=refusing().post_json)
    with pytest.raises(AcquisitionError, match="dropped"):
        download(DATASET, TAG, available("participants.tsv"), tmp_path, transport=transport)
    assert list(tmp_path.rglob("*")) == []


def test_a_file_already_at_the_declared_size_is_kept_and_not_refetched(tmp_path: Path) -> None:
    transport, asked = serving()
    one = available("participants.tsv")
    download(DATASET, TAG, one, tmp_path, transport=transport)
    assert len(asked) == 1
    again = download(DATASET, TAG, one, tmp_path, transport=transport)
    assert len(asked) == 1, "nothing was fetched the second time"
    assert again[0].skipped is True
    assert again[0].sha256 == hashlib.sha256(PAYLOADS["participants.tsv"]).hexdigest()


def test_a_file_of_the_wrong_length_on_disk_is_fetched_again(tmp_path: Path) -> None:
    transport, asked = serving()
    (tmp_path / "participants.tsv").write_bytes(b"truncated")
    done = download(DATASET, TAG, available("participants.tsv"), tmp_path, transport=transport)
    assert len(asked) == 1
    assert done[0].skipped is False
    assert (tmp_path / "participants.tsv").read_bytes() == PAYLOADS["participants.tsv"]


def test_nothing_is_written_outside_the_root(tmp_path: Path) -> None:
    """The manifest loader refuses `..`, and so does this, because a catalogue is not a manifest."""
    root = tmp_path / "raw"
    root.mkdir()
    escape = [Available(path=PurePosixPath("../escaped.txt"), size_bytes=1)]
    with pytest.raises(AcquisitionError, match="outside"):
        download(DATASET, TAG, escape, root, transport=refusing())


def test_each_file_is_announced_as_it_lands(tmp_path: Path) -> None:
    transport, _ = serving()
    seen: list[str] = []
    download(
        DATASET,
        TAG,
        available(*PAYLOADS),
        tmp_path,
        transport=transport,
        announce=lambda entry: seen.append(str(entry.path)),
    )
    assert seen == sorted(PAYLOADS)


# --- drafting -------------------------------------------------------------------------------------


def drafted(tmp_path: Path, **overrides: Any) -> str:
    transport, _ = serving()
    arguments: dict[str, Any] = {
        "dataset": DATASET,
        "tag": TAG,
        "identifier": "DS-003",
        "name": "Cognitive Workload 8-level arithmetic",
        "datasheet": "docs/science/datasets/DS-003-arithmetic-8-level.md",
        "doi": "10.18112/openneuro.ds007262.v1.1.0",
        "url": f"https://openneuro.org/datasets/{DATASET}",
        "provider": "OpenNeuro",
        "licence": "CC0-1.0",
        "terms_url": f"https://openneuro.org/datasets/{DATASET}",
        "redistribution_permitted": True,
        "reason": "EEG only, approved 2026-12-10",
        "approved_by": "owner",
        "approved": dt.date(2026, 12, 10),
        "include": ["*"],
        "exclude": ["sourcedata/*", "*/pupil/*"],
        "root": tmp_path,
        "today": dt.date(2026, 12, 10),
        "transport": transport,
    }
    arguments.update(overrides)
    return draft(**arguments)


def test_a_drafted_manifest_is_one_the_loader_accepts(tmp_path: Path) -> None:
    """The round trip that matters: story #33 writes what story #27 refuses to misread."""
    manifest = parse_manifest(drafted(tmp_path), source="<drafted>")
    assert manifest.id == "DS-003"
    assert manifest.source.doi == "10.18112/openneuro.ds007262.v1.1.0"
    assert manifest.source.version == "v1.0.0"
    assert manifest.selection.approved == dt.date(2026, 12, 10)
    assert manifest.is_approved


def test_a_draft_records_the_bytes_that_arrived_and_not_the_ones_announced(
    tmp_path: Path,
) -> None:
    """A provider that lists one size and serves another produces a manifest describing the bytes.

    This is the difference between a manifest that *verifies* and one that merely agrees with a
    press release. `verify` reads the disk, so a manifest copied from the catalogue would fail
    against the very files it was written from.
    """
    truth = b"what actually arrived, which is longer than announced"
    transport, _ = serving({"sub-001/eeg/only.bin": truth})

    def lying_post(url: str, payload: dict[str, Any]) -> dict[str, Any]:
        answer = transport.post_json(url, payload)
        snapshot = answer["data"]["snapshot"]
        assert isinstance(snapshot, dict)
        for node in snapshot["files"]:
            node["size"] = 7
        return answer

    manifest = parse_manifest(
        drafted(tmp_path, transport=Transport(get=transport.get, post_json=lying_post)),
        source="<drafted>",
    )
    (entry,) = manifest.files
    assert entry.size_bytes == len(truth)
    assert entry.sha256 == hashlib.sha256(truth).hexdigest()
    assert manifest.integrity.total_bytes == len(truth)


def test_a_drafted_manifest_describes_the_bytes_on_disk(tmp_path: Path) -> None:
    """Every number is measured from what landed, never from what the provider announced."""
    manifest = parse_manifest(drafted(tmp_path), source="<drafted>")
    for entry in manifest.files:
        payload = (tmp_path / entry.path).read_bytes()
        assert entry.size_bytes == len(payload)
        assert entry.sha256 == hashlib.sha256(payload).hexdigest()
    assert manifest.integrity.total_bytes == sum(e.size_bytes for e in manifest.files)


def test_a_drafted_manifest_excludes_what_was_not_approved(tmp_path: Path) -> None:
    manifest = parse_manifest(drafted(tmp_path), source="<drafted>")
    paths = [str(entry.path) for entry in manifest.files]
    assert not any(p.startswith("sourcedata/") for p in paths)
    assert not any("/pupil/" in p for p in paths)
    assert "sub-001/eeg/sub-001_task-t_eeg.eeg" in paths


def test_the_participants_in_a_draft_are_the_ones_that_arrived(tmp_path: Path) -> None:
    """`ADR-0003` point 3: an explicit list, never "all", and never one nobody counted."""
    manifest = parse_manifest(drafted(tmp_path), source="<drafted>")
    assert manifest.selection.participants == ("sub-001",)


def test_a_draft_records_who_approved_it_and_when(tmp_path: Path) -> None:
    document = yaml.safe_load(drafted(tmp_path))
    assert document["selection"]["approved_by"] == "owner"
    assert document["selection"]["approved"] == dt.date(2026, 12, 10)
    assert document["integrity"]["hashed"] == dt.date(2026, 12, 10)


def test_a_tag_without_a_v_is_recorded_with_one(tmp_path: Path) -> None:
    assert yaml.safe_load(drafted(tmp_path))["source"]["version"] == "v1.0.0"
    assert yaml.safe_load(drafted(tmp_path, tag="v1.0.0"))["source"]["version"] == "v1.0.0"


def test_the_drafted_text_is_yaml_and_not_json(tmp_path: Path) -> None:
    text = drafted(tmp_path)
    assert text.startswith("id: DS-003")
    assert json.loads(json.dumps(yaml.safe_load(text), default=str))["name"]


# --- retrying, which exists because the provider produced the failure -------------------------


def test_a_transient_failure_is_tried_again() -> None:
    """Two `HTTP 500`s and then an answer: the third attempt is the one that counts."""
    attempts: list[int] = []

    def flaky(url: str) -> bytes:
        attempts.append(len(attempts) + 1)
        if len(attempts) < 3:
            raise urllib.error.HTTPError(url, 500, "Internal Server Error", {}, None)  # type: ignore[arg-type]
        return b"answered"

    slept: list[float] = []
    call = retrying(flaky, attempts=3, pause=0.0, wait=slept.append)
    assert call("https://example.invalid/x") == b"answered"
    assert attempts == [1, 2, 3]
    assert len(slept) == 2, "it waits between attempts, not after the last one"


def test_giving_up_says_how_many_times_and_what_the_last_failure_was() -> None:
    def always(url: str) -> bytes:
        raise urllib.error.URLError("connection refused")

    call = retrying(always, attempts=2, pause=0.0, wait=lambda _: None)
    with pytest.raises(AcquisitionError, match="failed 2 times in a row"):
        call("https://example.invalid/x")


def test_a_call_that_works_is_not_retried() -> None:
    calls: list[str] = []

    def works(url: str) -> bytes:
        calls.append(url)
        return b""

    call = retrying(works, attempts=3, pause=0.0, wait=lambda _: None)
    call("https://example.invalid/x")
    assert len(calls) == 1


def test_asking_for_no_attempts_at_all_is_refused() -> None:
    with pytest.raises(ValueError, match="at least 1"):
        retrying(lambda url: b"", attempts=0)


def test_an_error_that_is_not_the_network_is_not_retried() -> None:
    """A manifest problem is not a flaky connection, and retrying it three times hides it."""
    calls: list[int] = []

    def broken(url: str) -> bytes:
        calls.append(1)
        raise AcquisitionError("the provider has no such file")

    call = retrying(broken, attempts=3, pause=0.0, wait=lambda _: None)
    with pytest.raises(AcquisitionError, match="no such file"):
        call("https://example.invalid/x")
    assert len(calls) == 1
