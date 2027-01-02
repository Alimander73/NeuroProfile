"""A `DS-003`-shaped recording that **reads, filters, epochs and reports**, built in `tmp_path`.

Issues `#175` and `#176` both ended at the same missing thing on 2026-12-30: no fixture in this
repository built a readable `DS-003` recording. Every test of the pipeline above the reader builds
its `FeatureTable` objects directly, so nothing exercised the chain the command actually walks, and
`#174`'s second refusal had to be pinned over the source rather than run. The gap was named twice in
one day from two directions, which is when it stops being worth rediscovering.

*Completed the same day:* `first_reads_second_does_not` builds the dataset that second refusal
needed - one participant that reads and reports, one that verifies and cannot be read - so it is
now exercised, and the test that read the source has been removed with its obituary in
`tests/test_dataset.py`.

## Why this is `conftest.py` and not a module beside the tests

Story `#139` settled that a test module importing another does not resolve under `mypy` and that the
answer is **not** to make the import work. A `conftest.py` is the one place pytest shares fixtures
from without an import, so it is the only arrangement that gives two test modules the same recording
without the thing `#139` refused. Nothing here is imported by anything.

## What it is, and what it deliberately is not

It is **synthetic and says so**: 19 channels of shaped sine, not EEG. It is not a replacement for
`DS-003` and no number measured on it means anything about a brain. What it reproduces is the
**shape** the pipeline requires, each piece of which is a decision recorded elsewhere:

| Piece | Where the shape comes from |
| --- | --- |
| 19 channels, the referent's five regions | `RF-16`, `REGIONS`: 19 of 19 assigned |
| 250 Hz, `IEEE_FLOAT_32`, multiplexed | `DS003_BRAINVISION`, measured on all 18 |
| µV in the header, volts in the array | MNE converts; `filtering.py` wants volts |
| seven bands, `0.6-1.5` to `6.0-6.9` | `DS003_DIFFICULTY`; the file has the last word |
| cue row, then outcome row 2 s later | `Q-009`: the cue is the **input box** |
| the calc window is the 6 s before it | `CALC_SECONDS`, and nothing here chooses it |
| the underscored cue spelling | `cue_form`, derived from the band itself |
| `started_tutorial_artihmetic`, typo and all | `BASELINE_MARKER` |
| a 60 s baseline after it | `Q-011`, `BASELINE_SECONDS` |
| `istutorial` agreeing with its block | `Q-010`, and one fact declared twice |
| one dropout annotation, by `marker_stream` | `PRD-001` on `UoHDataOffsetStream` |

Every window is placed so that **nothing is rejected and nothing is refused**: the first cue is at
70 s, so no calc window reaches back into the baseline, and the signal's amplitude is far below
`Q-007`'s 100 µV RMS. A fixture that exercised the refusals would not exercise the walk.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import struct
from pathlib import Path

import numpy as np
import pytest
import yaml

RATE_HZ = 250.0
"""`DS-003`'s rate. `SamplingInterval=4000` µs is the same statement in the header's own unit."""

CHANNELS: tuple[str, ...] = (
    "Fp1",
    "Fp2",
    "F3",
    "F4",
    "F7",
    "F8",
    "Fz",
    "C3",
    "C4",
    "Cz",
    "P3",
    "P4",
    "Pz",
    "T7",
    "T8",
    "P7",
    "P8",
    "O1",
    "O2",
)
"""The 19 `REGIONS` assigns: 7 frontal, 3 central, 3 parietal, 4 temporal, 2 occipital."""

BANDS: tuple[str, ...] = (
    "0.6-1.5",
    "1.5-2.4",
    "2.4-3.3",
    "3.3-4.2",
    "4.2-5.1",
    "5.1-6.0",
    "6.0-6.9",
)
"""Q1 to Q7 in steps of 0.9, from `DS-003`'s README and Booth et al. (2026). Seven, not eight."""

DURATION_S = 180.0
"""Long enough for the last window to be inside the recording, and no longer: 45,000 samples."""

AMPLITUDE_V = 20e-6
"""20 µV of sine. `Q-007` rejects above 100 µV RMS, so this is a fifth of the threshold."""

TUTORIAL_CUES_S: tuple[float, ...] = (70.0, 80.0)
"""After the 60 s baseline, so `RF-10` never has to truncate the reference."""

MAIN_CUES_S: tuple[float, ...] = (100.0, 110.0, 120.0, 130.0, 140.0, 150.0, 160.0)
"""One per band, 10 s apart: the 6 s windows cannot touch each other."""

DROPPED_SAMPLES = 5
"""One annotation inside the first main window. Below `Q-007`'s 35, so nothing is rejected."""


def _microvolts(channel: int, sample: int) -> float:
    """A shaped value, distinct per channel, written as the file stores it.

    A sine rather than noise so that a spectrum computed on it is something a human can check by
    eye, and a per-channel phase so no two rows of the table are identical.
    """
    phase = channel * 0.37
    return float((AMPLITUDE_V / 1e-6) * np.sin(2.0 * np.pi * 10.0 * (sample / RATE_HZ) + phase))


def _header(stem: str, channels: tuple[str, ...], samples: int) -> str:
    del samples
    lines = [
        "Brain Vision Data Exchange Header File Version 1.0",
        "; Written by tests/conftest.py, in DS-003's own shape. Synthetic, not EEG.",
        "",
        "[Common Infos]",
        "Codepage=UTF-8",
        f"DataFile={stem}.eeg",
        f"MarkerFile={stem}.vmrk",
        "DataFormat=BINARY",
        "DataOrientation=MULTIPLEXED",
        f"NumberOfChannels={len(channels)}",
        "; Sampling interval in microseconds",
        f"SamplingInterval={1_000_000.0 / RATE_HZ}",
        "",
        "[Binary Infos]",
        "BinaryFormat=IEEE_FLOAT_32",
        "",
        "[Channel Infos]",
        "; Each entry: Ch<Channel number>=<Name>,<Reference>,<Resolution>,<Unit>",
    ]
    lines += [f"Ch{index + 1}={name},,1.0,µV" for index, name in enumerate(channels)]
    return "\n".join(lines) + "\n"


def _marker_file(stem: str) -> str:
    return (
        "\n".join(
            [
                "Brain Vision Data Exchange Marker File, Version 1.0",
                "",
                "[Common Infos]",
                "Codepage=UTF-8",
                f"DataFile={stem}.eeg",
                "",
                "[Marker Infos]",
                "Mk1=New Segment,,1,1,0,00000000000000000000",
            ]
        )
        + "\n"
    )


def _binary(channels: int, samples: int, flat: frozenset[int] = frozenset()) -> bytes:
    """Multiplexed little-endian float32: channel 1 sample 1, channel 2 sample 1, ...

    A channel in `flat` is written as zeros from end to end — a dead electrode, which a montage
    records and a filter leaves at zero, so its band power is **exactly** zero.
    """
    interleaved = [
        0.0 if channel in flat else _microvolts(channel, sample)
        for sample in range(samples)
        for channel in range(channels)
    ]
    return struct.pack(f"<{len(interleaved)}f", *interleaved)


def _channels_tsv(channels: tuple[str, ...]) -> str:
    rows = "".join(f"{name}\tEEG\tmicroV\n" for name in channels)
    return "name\ttype\tunits\n" + rows


def _events_tsv(bands: tuple[str, ...] = BANDS) -> str:
    """The rows `Q-009` through `Q-011` describe, in time order, cue before outcome.

    The columns are `DS-003`'s: a cue carries no `difficulty_range`, an outcome carries it with
    `istutorial`, and a dropout annotation is told apart by its `marker_stream`.
    """
    columns = (
        "onset",
        "duration",
        "trial_type",
        "difficulty_range",
        "istutorial",
        "dropped_samples",
        "marker_stream",
    )
    rows: list[tuple[str, ...]] = [
        ("0.0", "0.0", "started_tutorial_artihmetic", "n/a", "n/a", "n/a", "n/a")
    ]

    def pair(cue_s: float, band: str, *, tutorial: bool) -> list[tuple[str, ...]]:
        spelling = band.replace(".", "_").replace("-", "_")
        flag = "true" if tutorial else "false"
        return [
            (f"{cue_s:.1f}", "0.0", spelling, "n/a", "n/a", "n/a", "n/a"),
            (f"{cue_s + 2.0:.1f}", "0.0", band, band, flag, "n/a", "n/a"),
        ]

    for index, cue_s in enumerate(TUTORIAL_CUES_S):
        rows += pair(cue_s, bands[index], tutorial=True)
    rows.append(("85.0", "0.0", "finished_tutorial_arithmetic", "n/a", "n/a", "n/a", "n/a"))
    rows.append(("90.0", "0.0", "started_arithmetic", "n/a", "n/a", "n/a", "n/a"))
    for band, cue_s in zip(bands, MAIN_CUES_S[: len(bands)], strict=True):
        rows += pair(cue_s, band, tutorial=False)
    rows.append(("170.0", "0.0", "finished_arithmetic", "n/a", "n/a", "n/a", "n/a"))
    rows.append(
        (
            "96.0",
            "0.02",
            "dropped_samples",
            "n/a",
            "n/a",
            str(DROPPED_SAMPLES),
            "UoHDataOffsetStream",
        )
    )
    body = "".join("\t".join(row) + "\n" for row in rows)
    return "\t".join(columns) + "\n" + body


def recording_files(
    participant: str,
    bands: tuple[str, ...] = BANDS,
    channels: tuple[str, ...] = CHANNELS,
    flat: frozenset[str] = frozenset(),
) -> dict[str, bytes]:
    """One participant's five files plus its marker file, in `DS-003`'s own layout.

    Three arguments make a recording that is **well formed and still cannot be used**, each
    reaching a different refusal, and all three verify against the manifest:

    | | What it makes | Who refuses it |
    | --- | --- | --- |
    | `bands` | an events table contradicting its declared shape | `EventsError` (`#176`) |
    | `channels` | a montage `RF-16`'s frozen map was not written for | `MontageCoverageError` |
    | `flat` | a dead electrode, whose band power is exactly zero | `UndefinedRatioError` |
    """
    stem = f"{participant}_task-arithmetic"
    prefix = f"{participant}/eeg/{stem}"
    samples = int(DURATION_S * RATE_HZ)
    sidecar = {
        "TaskName": "arithmetic",
        "SamplingFrequency": int(RATE_HZ),
        "EEGReference": "linked ears",
    }
    return {
        f"{prefix}_eeg.vhdr": _header(f"{stem}_eeg", channels, samples).encode("utf-8"),
        f"{prefix}_eeg.vmrk": _marker_file(f"{stem}_eeg").encode("utf-8"),
        f"{prefix}_eeg.eeg": _binary(
            len(channels), samples, frozenset(channels.index(name) for name in flat)
        ),
        f"{prefix}_eeg.json": json.dumps(sidecar).encode("utf-8"),
        f"{prefix}_channels.tsv": _channels_tsv(channels).encode("utf-8"),
        f"{prefix}_events.tsv": _events_tsv(bands).encode("utf-8"),
    }


def truncated_recording_files(participant: str) -> dict[str, bytes]:
    """The same participant, with a binary its own header contradicts: `#155`'s case exactly.

    Everything is left alone but the `.eeg`, which holds 32 arbitrary bytes while the header still
    declares 19 channels at 4 bytes a sample. The manifest records **those** 32 bytes and their
    digest, so the file **verifies** — `ADR-0003`'s check answers *are these the bytes we were
    given?* and cannot see that the header and the binary disagree. `channels.tsv`, the sidecar and
    the events table stay valid, because `read_recordings` reads the channel table when the dataset
    is opened: breaking it would move the refusal earlier and test something else.
    """
    files = recording_files(participant)
    binary = next(name for name in files if name.endswith("_eeg.eeg"))
    files[binary] = bytes(range(32))
    return files


def manifest_document(files: dict[str, bytes], participants: list[str]) -> dict[str, object]:
    """A manifest describing exactly those bytes, every digest computed here and never pasted."""
    return {
        "id": "DS-003",
        "name": "Cognitive Workload 8-level arithmetic",
        "datasheet": "docs/science/datasets/DS-003-arithmetic-8-level.md",
        "source": {
            "provider": "OpenNeuro",
            "url": "https://openneuro.org/datasets/ds007262",
            "doi": "10.0000/fixture.ds-003.v1",
            "version": "v1.1.0",
            "retrieved": dt.date(2026, 12, 10),
        },
        "licence": {
            "spdx": "CC0-1.0",
            "terms_url": "https://openneuro.org/datasets/ds007262",
            "terms_read": dt.date(2026, 12, 8),
            "redistribution_permitted": True,
            "notes": "",
        },
        "selection": {
            "reason": "a synthetic recording built in tmp_path; not DS-003's bytes",
            "approved_by": "owner",
            "approved": "",
            "participants": participants,
            "sessions": [],
        },
        "files": [
            {
                "path": relative,
                "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
            }
            for relative, payload in files.items()
        ],
        "integrity": {
            "hashed": dt.date(2026, 12, 10),
            "tool": "python -m neuroprofile.data.checksums",
            "total_bytes": sum(len(payload) for payload in files.values()),
        },
    }


def write_dataset(
    root: Path,
    manifest_path: Path,
    participants: list[str],
    unreadable: frozenset[str] = frozenset(),
    bands: tuple[str, ...] = BANDS,
    channels: tuple[str, ...] = CHANNELS,
    flat: frozenset[str] = frozenset(),
) -> dict[str, bytes]:
    """Write the tree and the manifest that describes it, and hand back the bytes.

    A participant named in `unreadable` gets `truncated_recording_files`: it verifies and cannot be
    read. The manifest describes whatever was written, so the dataset opens either way.
    """
    files: dict[str, bytes] = {}
    for participant in participants:
        if participant in unreadable:
            files.update(truncated_recording_files(participant))
        else:
            files.update(recording_files(participant, bands, channels, flat))
    for relative, payload in files.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
    manifest_path.write_text(
        yaml.safe_dump(manifest_document(files, participants), sort_keys=False), encoding="utf-8"
    )
    return files


@pytest.fixture(scope="session")
def readable_dataset(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[Path, Path, dict[str, bytes]]:
    """One participant whose recording reads and reports: the manifest, the root and the bytes.

    **Session-scoped, and therefore read-only.** Building it writes 3.4 MB and reading it through
    the whole pipeline takes seconds, so it is built once; a test that wants to sabotage a file
    must copy the tree first, or it sabotages it for every test after it. The command writes into
    its own `--output` under a function-scoped `tmp_path`, so nothing shared is written to.
    """
    base = tmp_path_factory.mktemp("readable")
    root = base / "raw"
    manifest = base / "DS-003-arithmetic-8-level.yaml"
    files = write_dataset(root, manifest, ["sub-001"])
    return manifest, root, files


@pytest.fixture(scope="session")
def two_readable_participants(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[Path, Path, dict[str, bytes]]:
    """Two participants that both read and report, which `C-1` needs and one cannot give.

    `readable_dataset` has one, and `validation.py` refuses a leave-one-participant-out split over
    a single unit - *"a claim about unseen units cannot be made from one unit"*. Anything that
    runs the pipeline end to end therefore needs this one. **Session-scoped and read-only**, for
    the reason `readable_dataset` gives: building it writes about 6.8 MB.
    """
    base = tmp_path_factory.mktemp("two-readable")
    root = base / "raw"
    manifest = base / "DS-003-arithmetic-8-level.yaml"
    files = write_dataset(root, manifest, ["sub-001", "sub-002"])
    return manifest, root, files


@pytest.fixture(scope="session")
def first_reads_second_does_not(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[Path, Path, dict[str, bytes]]:
    """Two participants: `sub-001` reads and reports, `sub-002` verifies and cannot be read.

    The order matters and is not incidental: `participants` is sorted and stated (`RF-13`), so the
    readable one is walked first and the unreadable one is reached **while the rows of the first are
    already streaming into `write_both`**. That is the second of the two places `#174` catches
    `SamplesError`, and the only way to arrive at it.

    Read-only, like [`readable_dataset`][]: session-scoped so that one 3.4 MB build serves every
    test that needs it.
    """
    base = tmp_path_factory.mktemp("mixed")
    root = base / "raw"
    manifest = base / "DS-003-arithmetic-8-level.yaml"
    files = write_dataset(root, manifest, ["sub-001", "sub-002"], frozenset({"sub-002"}))
    return manifest, root, files


@pytest.fixture(scope="session")
def events_declare_six_bands(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[Path, Path, dict[str, bytes]]:
    """A recording that **reads** and whose events table contradicts its own declared shape.

    Six task bands where `DS003_DIFFICULTY` declares seven. Every file verifies - the manifest is
    computed over these bytes - and the samples read perfectly: the problem is one table's
    contents, which is what `EventsError` is for and what, since `#176`, the command reports with a
    sentence instead of raising. Before that rule this dataset ended `neuroprofile features` in a
    traceback.
    """
    base = tmp_path_factory.mktemp("six_bands")
    root = base / "raw"
    manifest = base / "DS-003-arithmetic-8-level.yaml"
    files = write_dataset(root, manifest, ["sub-001"], bands=BANDS[:6])
    return manifest, root, files


@pytest.fixture(scope="session")
def a_montage_the_map_was_not_written_for(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[Path, Path, dict[str, bytes]]:
    """`O2` recorded as `Oz`: the instance `bands.py` names, and a real one.

    `Oz` is in the referent's alias table and in none of its five regions, so the map has a channel
    it cannot place **and** declares one this montage does not record. Both directions at once,
    which is what `RF-16`'s check is for. Since `#182` this is a refusal rather than a traceback.
    """
    base = tmp_path_factory.mktemp("other_montage")
    root = base / "raw"
    manifest = base / "DS-003-arithmetic-8-level.yaml"
    montage = tuple("Oz" if name == "O2" else name for name in CHANNELS)
    files = write_dataset(root, manifest, ["sub-001"], channels=montage)
    return manifest, root, files


@pytest.fixture(scope="session")
def a_dead_electrode(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[Path, Path, dict[str, bytes]]:
    """`O2` flat from end to end, which is what a disconnected electrode writes to disk.

    Its band power is exactly zero on both sides of `RF-17`'s ratio, so `log10(power / footing)`
    is not a number. Since `#182` the command says so and exits `2`.
    """
    base = tmp_path_factory.mktemp("dead_electrode")
    root = base / "raw"
    manifest = base / "DS-003-arithmetic-8-level.yaml"
    files = write_dataset(root, manifest, ["sub-001"], flat=frozenset({"O2"}))
    return manifest, root, files
