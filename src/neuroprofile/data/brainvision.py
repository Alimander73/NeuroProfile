"""The samples behind a recording, and the one place MNE is allowed to read them.

Story `#58` of `PRD-002`: requirement `RF-1`, non-functional `RNF-2`, `RNF-3` and `RNF-4`,
criterion `CA-7`, and `PRD-001`'s `CA-5` which this module puts under pressure for the first time.

`PRD-001` reports what a recording **is** — 24 channels, 19 of them EEG, 250 Hz, a linked-ear
reference — and never opens the binary. This module opens it. What comes back is a `numpy` array
with the channel names and the sampling rate beside it, and **no MNE object leaves this file**.

## Why MNE is here at all, and why it is only here

`ADR-0006` (2026-12-13): MNE-Python may be called from **exactly two places** — this reader, and the
IIR filter of story `#61` — and the samples leave it immediately as an array. What decided that was
not the reader. `DS-003`'s BrainVision is the simplest variant there is and identical across all 18
participants, so a reader of our own was genuinely small; the **filter** decided it, because the
referent applies `RF-7`'s four values *zero-phase*, which squares the magnitude response, and four
numbers that do not say how they were applied do not identify a filter. A reader of our own would
not have avoided the dependency, only the guarantee.

`tests/test_layer_boundaries.py` asserts the boundary rather than describing it: a module outside
the two permitted files that imports `mne` fails the suite, and so does any module of ours that
imports `pooch` or `mne.datasets` — the downloader MNE brings into the environment, which `RNF-2`
has no business touching.

## What it refuses, and why each refusal is cheaper than the trust it replaces

A header is a set of **claims about a binary file**, and nothing in BrainVision makes them true.
Each of these is a claim this module checks instead of believing:

1. **The declared shape.** `BINARY`, `MULTIPLEXED`, `IEEE_FLOAT_32`: the only variant this project
   has seen, declared in `DS003_BRAINVISION` with where the declaration comes from. Another variant
   is refused rather than read — not because it would fail, but because nobody here has checked
   what it would do.
2. **The channel count against the binary's size.** `size = channels x 4 x samples` exactly, or the
   file is not what the header says it is. A header claiming 24 channels over a binary written for
   23 reads every sample into the wrong channel, and nothing about the result looks wrong.
3. **The sampling rate against the sidecar `PRD-001` already read.** Two files declare it; when one
   fact is declared twice, the two are asserted to agree (`CLAUDE.md`).
4. **The channel names against `channels.tsv`.** Same rule, same reason: `PRD-001` answers "19 or
   24?" with a list, and a list that disagrees with the header is a dataset nobody understands yet.
5. **`DataFile` pointing anywhere but beside the header.** The header is data from outside this
   repository, and a `DataFile` carrying a separator or a parent reference is a path this module
   will not build. `ADR-0003` keeps the bytes out of Git; this keeps the reader out of the rest of
   the filesystem.

## What it does not do

It does not filter, re-reference, interpolate, epoch or reject (`PRD-002` §3; `Q-007` closed on
2026-12-22 and is applied further downstream than this).
It does not resample: the rate is reported, never changed. And it holds no state — every call reads
the file again, because a cache is a second source of truth about bytes `ADR-0003` keeps out of Git.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

import mne  # type: ignore[import-untyped]
import numpy as np
from numpy.typing import NDArray

from neuroprofile.data.recordings import Recording
from neuroprofile.refusal import RefusalError

__all__ = [
    "DS003_BRAINVISION",
    "HEADER_SUFFIX",
    "CONVERTED_UNITS",
    "MICROVOLTS",
    "NOT_DECLARED",
    "VOLTS",
    "BinaryShape",
    "Samples",
    "SamplesError",
    "declared_channel_units",
    "header_declarations",
    "read_samples",
]

HEADER_SUFFIX = ".vhdr"
"""BrainVision's text header, which is the file a `Recording` points at in `DS-003`."""

VOLTS = "V"
MICROVOLTS = "uV"
NOT_DECLARED = "n/a"

CONVERTED_UNITS: Mapping[str, str] = {"\u00b5V": VOLTS, "\u03bcV": VOLTS, "uV": VOLTS}
"""The units MNE converts to SI, and what they become. Anything else is refused, not guessed.

Three spellings of the same unit, because a file may carry any of them: `DS-003` writes U+00B5, the
MICRO SIGN; U+03BC, GREEK SMALL LETTER MU, is a different codepoint that looks identical; and `uV`
is the ASCII fallback. A reader that knew only one of them would refuse a file it understands.

MNE applies the header's per-channel `Resolution` and converts a microvolt channel to volts, so
that channel's row of `Samples.data` is in **volts** - a conversion stated here because a module
that silently changes the unit of a measurement is the quietest way to be wrong by a factor of a
million.

**A channel whose unit column says `n/a` is not converted**, and its row is left in whatever the
file stored. Measured on `DS-003` on 2026-12-13: its headers declare 19 EEG channels in µV and
five (`D1` ECG, `D2`-`D5` MISC) as `n/a`, and MNE returns the first nineteen around 0.15-1.5 V
while the other five come back around 1e6, one of them constant at -2.25e6. So **one unit for a
whole recording is a claim this data does not support**, and `Samples` carries one unit per
channel instead. It said `V` for all 24 until this was measured; story `#61` fixed it.
"""


class SamplesError(RefusalError):
    """A recording's samples cannot be read, or the header does not match its own binary.

    A `RefusalError` since `#176`, which is what `#155` had already made true of it in practice:
    every one of its raise sites is a statement about the file.
    """

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source}:\n{listing}")


@dataclass(frozen=True, slots=True)
class BinaryShape:
    """The BrainVision variant a reader is declared to understand, with its provenance."""

    data_format: str
    data_orientation: str
    binary_format: str
    bytes_per_sample: int
    source: str


DS003_BRAINVISION = BinaryShape(
    data_format="BINARY",
    data_orientation="MULTIPLEXED",
    binary_format="IEEE_FLOAT_32",
    bytes_per_sample=4,
    source=(
        "measured on all 18 released participants of DS-003 on 2026-12-13: every *_eeg.vhdr "
        "declares these three values, 24 channels and SamplingInterval=4000.0 us (250 Hz), and "
        "every *_eeg.eeg divides exactly by channels x 4 bytes. Written by pybv 0.7.6"
    ),
)
"""`DS-003`'s variant. The file has the last word: a disagreement raises."""


@dataclass(frozen=True, slots=True)
class Samples:
    """The signal of one recording: an array, and what is needed to read it correctly.

    `data` is `(channels, samples)` in the header's channel order — which is also `channel_names`'
    order, and which this module asserts against `channels.tsv`. **The unit is per channel**, in
    `channel_units` and in that same order: a recording whose channels do not all declare the same
    unit cannot be described by one string, and `DS-003`'s do not.
    """

    source: str
    channel_names: tuple[str, ...]
    sampling_frequency_hz: float
    channel_units: tuple[str, ...]
    data: NDArray[np.float64]

    @property
    def n_channels(self) -> int:
        return len(self.channel_names)

    @property
    def n_samples(self) -> int:
        return int(self.data.shape[1])

    @property
    def duration_s(self) -> float:
        """How long the recording is, from its own sample count. Never from an events table."""
        return self.n_samples / self.sampling_frequency_hz

    def unit_of(self, name: str) -> str:
        """The unit of one channel's row, which is not the unit of the recording."""
        if name not in self.channel_names:
            raise KeyError(f"{self.source} has no channel {name!r}; it has {self.channel_names}")
        return self.channel_units[self.channel_names.index(name)]

    def one_unit(self) -> str:
        """The single unit of every channel, when there is one. `DS-003` has no such thing.

        A caller that wants one unit for the whole array has to say so, and gets a refusal rather
        than the first channel's unit standing in for the rest.
        """
        distinct = set(self.channel_units)
        if len(distinct) != 1:
            raise SamplesError(
                self.source,
                [
                    f"this recording declares {len(distinct)} units, "
                    f"{sorted(distinct)}, so it has no single unit. Select the channels you mean "
                    "and ask again: one unit for a mixed recording is a claim about channels that "
                    "do not have it"
                ],
            )
        return next(iter(distinct))

    def channel(self, name: str) -> NDArray[np.float64]:
        """One channel's samples, by the name the file gives it."""
        if name not in self.channel_names:
            raise KeyError(f"{self.source} has no channel {name!r}; it has {self.channel_names}")
        row: NDArray[np.float64] = np.asarray(
            self.data[self.channel_names.index(name)], dtype=np.float64
        )
        return row

    def __str__(self) -> str:
        return (
            f"{self.n_channels} channels x {self.n_samples} samples "
            f"at {self.sampling_frequency_hz:g} Hz ({self.duration_s:.3f} s) "
            f"in {', '.join(dict.fromkeys(self.channel_units))}"
        )


def header_declarations(text: str) -> dict[str, str]:
    """Every `key=value` a BrainVision header declares, outside the channel table.

    Deliberately not a parser: the header is INI-shaped, this reads the claims that have to be
    checked, and MNE does the reading of the data those claims describe. Comment lines begin with
    `;` and section headers with `[`; both are skipped.
    """
    declarations: dict[str, str] = {}
    section = ""
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(";"):
            continue
        if stripped.startswith("["):
            section = stripped.strip("[]").casefold()
            continue
        if section.startswith("channel") or "=" not in stripped:
            continue
        key, _, value = stripped.partition("=")
        declarations.setdefault(key.strip(), value.strip())
    return declarations


def declared_channel_units(text: str) -> tuple[str, ...]:
    """The unit column of every `Ch<n>=` row, in channel order, exactly as the header wrote it.

    `Ch<n>=<name>,<reference>,<resolution in unit>,<unit>`, and the unit may be absent. This reads
    the fourth field and nothing else; what it means is decided by `CONVERTED_UNITS`.
    """
    rows: dict[int, str] = {}
    section = ""
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(";"):
            continue
        if stripped.startswith("["):
            section = stripped.strip("[]").casefold()
            continue
        if not section.startswith("channel") or "=" not in stripped:
            continue
        key, _, value = stripped.partition("=")
        if not key.casefold().startswith("ch") or not key[2:].isdigit():
            continue
        fields = value.split(",")
        rows[int(key[2:])] = fields[3].strip() if len(fields) > 3 else ""
    return tuple(rows[number] for number in sorted(rows))


def _units_of(text: str, channels: int | None, source: str, problems: list[str]) -> tuple[str, ...]:
    """What each channel's row is in, after MNE's conversion. Refuses a unit never checked."""
    written = declared_channel_units(text)
    if channels is not None and len(written) != channels:
        problems.append(
            f"the header declares NumberOfChannels={channels} and its [Channel Infos] has "
            f"{len(written)} Ch rows, so the channel table and the header disagree about how many "
            "channels this recording has"
        )
    units: list[str] = []
    for number, unit in enumerate(written, start=1):
        if unit in CONVERTED_UNITS:
            units.append(CONVERTED_UNITS[unit])
        elif unit in {NOT_DECLARED, ""}:
            units.append(NOT_DECLARED)
        else:
            problems.append(
                f"channel {number} declares its unit as {unit!r}, which this reader has not been "
                f"checked against. It converts {sorted(set(CONVERTED_UNITS))} to volts and leaves "
                f"{NOT_DECLARED!r} alone; anything else would be a guess about a factor"
            )
            units.append(unit)
    del source
    return tuple(units)


def read_samples(
    root: Path, recording: Recording, shape: BinaryShape = DS003_BRAINVISION
) -> Samples:
    """The samples of one recording, or `SamplesError` listing every problem at once.

    `root` and `recording` come from `read_recordings`: **no path is built here** beyond joining
    the two and resolving the header's own `DataFile` beside it, which is requirement `RF-1`.
    """
    header = root / Path(recording.path)
    source = recording.path.as_posix()
    if header.suffix.casefold() != HEADER_SUFFIX:
        raise SamplesError(
            source,
            [
                f"this reader reads BrainVision, and {header.name!r} is not a {HEADER_SUFFIX} "
                "header. PRD-001 points a Recording at the header; the binary is named inside it"
            ],
        )
    if not header.is_file():
        raise SamplesError(
            source,
            [
                f"{header.name!r} is not on disk under {root}. ADR-0003 keeps the bytes out of "
                "Git, so an absent recording is the normal state of a fresh clone, not a defect"
            ],
        )

    text = header.read_text(encoding="utf-8", errors="replace")
    declared = header_declarations(text)
    problems: list[str] = []
    _check_shape(declared, shape, problems)
    channels = _declared_int(declared, "NumberOfChannels", problems)
    rate = _declared_rate(declared, recording, problems)
    binary = _binary_beside(header, declared, problems)
    units = _units_of(text, channels, source, problems)

    expected_samples: int | None = None
    if binary is not None and channels is not None:
        expected_samples = _samples_in(binary, channels, shape, problems)
    if problems:
        raise SamplesError(source, problems)

    raw = mne.io.read_raw_brainvision(header, preload=True, verbose="error")
    names: tuple[str, ...] = tuple(str(name) for name in raw.ch_names)
    read_rate = float(raw.info["sfreq"])
    data: NDArray[np.float64] = np.asarray(raw.get_data(), dtype=np.float64)

    _check_against_the_header(names, read_rate, data, channels, rate, expected_samples, problems)
    _check_against_the_sidecar(names, recording, problems)
    if problems:
        raise SamplesError(source, problems)
    return Samples(
        source=source,
        channel_names=names,
        sampling_frequency_hz=read_rate,
        channel_units=units,
        data=data,
    )


def _check_shape(declared: Mapping[str, str], shape: BinaryShape, problems: list[str]) -> None:
    for key, expected in (
        ("DataFormat", shape.data_format),
        ("DataOrientation", shape.data_orientation),
        ("BinaryFormat", shape.binary_format),
    ):
        found = declared.get(key)
        if found is None:
            problems.append(
                f"the header declares no {key}, so the variant it is written in is unknown. "
                f"Declared by: {shape.source}"
            )
        elif found.casefold() != expected.casefold():
            problems.append(
                f"{key} is {found!r} and {expected!r} was declared. This reader has been checked "
                f"against one variant only, and reads another rather than guessing what it would "
                f"do. Declared by: {shape.source}"
            )


def _declared_int(declared: Mapping[str, str], key: str, problems: list[str]) -> int | None:
    raw = declared.get(key)
    if raw is None:
        problems.append(f"the header declares no {key}")
        return None
    try:
        return int(raw)
    except ValueError:
        problems.append(f"{key} is {raw!r}, which is not a whole number")
        return None


def _declared_rate(
    declared: Mapping[str, str], recording: Recording, problems: list[str]
) -> float | None:
    """The rate the header declares, checked against the sidecar `PRD-001` already read."""
    raw = declared.get("SamplingInterval")
    if raw is None:
        problems.append(
            "the header declares no SamplingInterval, so its sampling rate cannot be checked "
            "against the sidecar's SamplingFrequency"
        )
        return None
    try:
        interval_us = float(raw)
    except ValueError:
        problems.append(f"SamplingInterval is {raw!r}, which is not a number of microseconds")
        return None
    if interval_us <= 0:
        problems.append(f"SamplingInterval is {interval_us}, and a sample cannot take 0 us")
        return None
    rate = 1_000_000.0 / interval_us
    if abs(rate - recording.sampling_frequency_hz) > 1e-6:
        problems.append(
            f"the header's SamplingInterval={interval_us:g} us is {rate:g} Hz and the sidecar "
            f"declares {recording.sampling_frequency_hz:g} Hz. One fact declared in two places "
            "must agree: every window this project cuts is counted in samples, so the wrong rate "
            "is the wrong seconds for every epoch of this recording"
        )
    return rate


def _binary_beside(header: Path, declared: Mapping[str, str], problems: list[str]) -> Path | None:
    """The binary the header names, refused if it points anywhere but beside the header."""
    name = declared.get("DataFile")
    if name is None:
        problems.append(
            "the header declares no DataFile, so it does not say which binary it is for"
        )
        return None
    pure = PurePosixPath(name.replace("\\", "/"))
    if pure.is_absolute() or len(pure.parts) != 1 or name.strip() in {".", ".."}:
        problems.append(
            f"DataFile is {name!r}, which is not a plain file name beside the header. A header is "
            "data from outside this repository, and this reader builds no path out of it"
        )
        return None
    binary = header.with_name(pure.name)
    if not binary.is_file():
        problems.append(
            f"the header names {pure.name!r} as its binary and that file is not beside it. "
            "The header travels with two other files and all three have to be present"
        )
        return None
    return binary


def _samples_in(binary: Path, channels: int, shape: BinaryShape, problems: list[str]) -> int | None:
    """How many samples the binary holds, refusing a size the header cannot explain."""
    if channels <= 0:
        problems.append(f"NumberOfChannels is {channels}, and a recording has at least one channel")
        return None
    size = binary.stat().st_size
    stride = channels * shape.bytes_per_sample
    if size == 0:
        problems.append(f"{binary.name!r} is empty, so there is no signal behind this header")
        return None
    remainder = size % stride
    if remainder:
        problems.append(
            f"{binary.name!r} is {size} bytes, which is not a whole number of samples for "
            f"{channels} channels x {shape.bytes_per_sample} bytes ({remainder} bytes over). "
            "Either the channel count or the binary format is not what the header declares, and "
            "reading it anyway would put every sample in the wrong channel"
        )
        return None
    return size // stride


def _check_against_the_header(
    names: tuple[str, ...],
    read_rate: float,
    data: NDArray[np.float64],
    channels: int | None,
    rate: float | None,
    expected_samples: int | None,
    problems: list[str],
) -> None:
    """What was read, against what the header claimed. MNE is trusted to parse, not to agree."""
    if channels is not None and len(names) != channels:
        problems.append(
            f"the header declares {channels} channels and {len(names)} were read: {list(names)}"
        )
    if rate is not None and abs(read_rate - rate) > 1e-6:
        problems.append(f"the header declares {rate:g} Hz and {read_rate:g} Hz was read")
    if data.ndim != 2:
        problems.append(
            f"the signal read has {data.ndim} dimension(s) and (channels, samples) was expected"
        )
        return
    if len(names) != int(data.shape[0]):
        problems.append(
            f"{len(names)} channel name(s) and {int(data.shape[0])} row(s) of signal were read"
        )
    if expected_samples is not None and int(data.shape[1]) != expected_samples:
        problems.append(
            f"the binary holds {expected_samples} sample(s) per channel and "
            f"{int(data.shape[1])} were read"
        )


def _check_against_the_sidecar(
    names: tuple[str, ...], recording: Recording, problems: list[str]
) -> None:
    """The channel names against `channels.tsv`, which `PRD-001` read from the same recording."""
    declared = recording.channel_names
    if not declared:
        return
    if tuple(declared) != names:
        missing = [name for name in declared if name not in names]
        extra = [name for name in names if name not in declared]
        detail = (
            f"missing from the header: {missing}; not in channels.tsv: {extra}"
            if missing or extra
            else "the same names in a different order"
        )
        problems.append(
            f"the header's channels and channels.tsv disagree - {detail}. PRD-001 answers "
            "'19 or 24?' with a list, and a list that disagrees with the header is a recording "
            "whose channel order nobody can trust"
        )
