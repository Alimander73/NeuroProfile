"""What was recorded, and how: sessions, channels, sampling rate, and the files themselves.

Story `#30` of `PRD-001`, requirement `RF-6` and part of `RF-11`.

Everything here is read from the dataset's own BIDS metadata — the directory layout,
`*_channels.tsv` and `*_eeg.json`. **No figure from a datasheet appears in this module.** Run
against the real copy, this reader must report `DS-003`'s 19 channels, 250 Hz and linked-ear
reference *because it read them*, which is the only arrangement in which the code and the datasheet
can ever contradict each other — and criterion `CA-8` is the owner doing exactly that.

## Channel names, not a channel count

`DS-003`'s datasheet records a conflict it had to resolve: a third-party catalogue lists the dataset
as 24 channels, NEMAR and the project specification say 19, and the datasheet settled it **by
reading the names** — Fp1 … O2, with ECG typed separately in `channels.tsv`.

> A reader that reports a count without being able to list the names has resolved nothing.

So `Recording.channels` carries every channel with its **type**, `channel_names` lists them, and
`eeg_channels` filters on the type the file declares. ECG on the same amplifier is not an EEG
channel, and that is a property of `channels.tsv`, not of our arithmetic.

## Sessions are modelled even where there is only one

`DS-003` has one session per participant and, in BIDS, a single session may be recorded with **no
`ses-` directory at all**. Both layouts are read, and a dataset with no session level is reported as
one session whose label is `None` rather than being flattened away.

Two reasons. The next dataset has more than one session, and a reader that cannot express a session
cannot be split by one. And the absence is itself a scientific fact: `DS-003`'s datasheet states
that **no claim `C-2` (unseen session) is available from this dataset at all**, which a consumer can
only check if the session structure is visible.

## What it refuses

Nothing here preprocesses, and nothing here drops a channel or a recording — `PRD-001`'s
requirement `RF-9`. It refuses only to *guess*: a missing sampling rate, a recording whose filename
disagrees with the directory it sits in, a duplicated channel name, a dataset with no recordings.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from neuroprofile.data.participants import Cohort
from neuroprofile.data.tsv import TableError, read_table

__all__ = [
    "COMPANION_SUFFIXES",
    "PRIMARY_SUFFIXES",
    "Channel",
    "LayoutError",
    "Recording",
    "Recordings",
    "consistency_problems",
    "read_recordings",
]

PRIMARY_SUFFIXES = frozenset({".vhdr", ".edf", ".bdf", ".set", ".fif"})
"""The BIDS EEG formats whose one file names the recording. `DS-003` is BrainVision, so `.vhdr`."""

COMPANION_SUFFIXES = frozenset({".eeg", ".vmrk", ".fdt", ".dat"})
"""Files a primary format carries beside it. Present, listed by the manifest, not recordings."""

MODALITY = "eeg"


class LayoutError(ValueError):
    """A BIDS dataset is not laid out the way its own standard says. Carries every problem."""

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source} is not a readable BIDS dataset:\n{listing}")


@dataclass(frozen=True, slots=True)
class Channel:
    """One row of `channels.tsv`, with the type the file declares and not one we inferred."""

    name: str
    type: str
    units: str | None
    extra: Mapping[str, str | None]


@dataclass(frozen=True, slots=True)
class Recording:
    """One recording, addressable: `root / path` is the file (requirement `RF-11`, in part)."""

    participant: str
    session: str | None
    task: str
    path: PurePosixPath
    sidecar: PurePosixPath
    channels_table: PurePosixPath | None
    events_table: PurePosixPath | None
    sampling_frequency_hz: float
    reference: str | None
    channels: tuple[Channel, ...]

    @property
    def channel_names(self) -> tuple[str, ...]:
        """Every channel name, in file order. The answer to "19 or 24?" is a list, not a number."""
        return tuple(channel.name for channel in self.channels)

    @property
    def eeg_channels(self) -> tuple[Channel, ...]:
        """The channels `channels.tsv` types as EEG. ECG on the same amplifier is not one."""
        return tuple(channel for channel in self.channels if channel.type.upper() == "EEG")


@dataclass(frozen=True, slots=True)
class Recordings:
    """Every recording under one dataset root, with the structure they form."""

    root: Path
    recordings: tuple[Recording, ...]

    @property
    def participants(self) -> tuple[str, ...]:
        """The participants that have data, in sorted order. Not the same as the cohort."""
        return tuple(sorted({recording.participant for recording in self.recordings}))

    @property
    def tasks(self) -> tuple[str, ...]:
        return tuple(sorted({recording.task for recording in self.recordings}))

    @property
    def has_session_level(self) -> bool:
        """Whether the dataset uses `ses-` directories. `DS-003` does not."""
        return any(recording.session is not None for recording in self.recordings)

    def sessions_of(self, participant: str) -> tuple[str | None, ...]:
        """That participant's sessions. `(None,)` where the dataset has no session level."""
        found = [r.session for r in self.recordings if r.participant == participant]
        if not found:
            raise KeyError(f"{participant} has no recordings under {self.root.as_posix()}")
        seen: list[str | None] = []
        for session in found:
            if session not in seen:
                seen.append(session)
        return tuple(seen)

    def of(self, participant: str) -> tuple[Recording, ...]:
        return tuple(r for r in self.recordings if r.participant == participant)

    def __len__(self) -> int:
        return len(self.recordings)


def read_recordings(root: Path) -> Recordings:
    """Every EEG recording under `root`. Raises `LayoutError` listing every problem."""
    if not root.is_dir():
        raise LayoutError(root.as_posix(), ["the dataset root does not exist"])

    problems: list[str] = []
    found: list[Recording] = []
    for participant_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        if not participant_dir.name.startswith("sub-"):
            continue
        for session_dir, session in _session_directories(participant_dir):
            modality = session_dir / MODALITY
            if not modality.is_dir():
                continue
            found.extend(_recordings_in(modality, root, participant_dir.name, session, problems))

    if not found and not problems:
        problems.append(
            f"no {MODALITY} recording was found under any sub-*/ directory. "
            f"Recognised formats: {sorted(PRIMARY_SUFFIXES)}"
        )
    sessions = {recording.session is None for recording in found}
    if len(sessions) > 1:
        problems.append(
            "some recordings sit under a ses- directory and some do not. A dataset cannot be "
            "split by session when the session level is present for only part of it"
        )
    if problems:
        raise LayoutError(root.as_posix(), problems)
    return Recordings(root=root, recordings=tuple(found))


def consistency_problems(cohort: Cohort, recordings: Recordings) -> list[str]:
    """Where `participants.tsv` and the directories on disk disagree.

    Reported rather than raised, and the asymmetry is the point. An **excluded** participant with
    no data directory is **expected** — `DS-003` releases 18 of 20 — so only two things are
    problems: a released participant with no recording, and a recording belonging to nobody in the
    table. Raising on the first would make a correctly trimmed dataset unreadable.

    This is where stories `#29` and `#30` meet, and only the owner's real copy can settle it:
    criterion `CA-8`.
    """
    problems: list[str] = []
    with_data = set(recordings.participants)
    released = set(cohort.identifiers)
    excluded = {person.id for person in cohort.excluded}

    for participant in sorted(released - with_data):
        problems.append(
            f"{participant} is released in {cohort.source} and has no recording on disk"
        )
    for participant in sorted(with_data - released - excluded):
        problems.append(f"{participant} has recordings on disk and no row in {cohort.source}")
    for participant in sorted(with_data & excluded):
        problems.append(
            f"{participant} is excluded in {cohort.source} and still has recordings on disk; "
            "the data is present and must not be used"
        )
    return problems


# --- the pieces ---------------------------------------------------------------------------


def _session_directories(participant_dir: Path) -> list[tuple[Path, str | None]]:
    """The session directories, or the participant directory itself where there is no `ses-`."""
    sessions = sorted(
        (child, child.name)
        for child in participant_dir.iterdir()
        if child.is_dir() and child.name.startswith("ses-")
    )
    if sessions:
        return [(path, label) for path, label in sessions]
    return [(participant_dir, None)]


def _entities(stem: str) -> dict[str, str]:
    """The BIDS key-value entities of a filename stem, ignoring the trailing suffix."""
    entities: dict[str, str] = {}
    for part in stem.split("_"):
        key, separator, value = part.partition("-")
        if separator:
            entities[key] = value
    return entities


def _recordings_in(
    modality: Path, root: Path, participant: str, session: str | None, problems: list[str]
) -> list[Recording]:
    found: list[Recording] = []
    primaries = sorted(
        path
        for path in modality.iterdir()
        if path.is_file() and path.suffix.casefold() in PRIMARY_SUFFIXES
    )
    if not primaries:
        # Not a problem on its own: a modality directory may hold only companions of a format we
        # do not recognise, and the dataset-level check above catches a dataset with no recordings
        # at all. Saying "sub-001 has none" here would fire on every unknown format.
        return found

    for path in primaries:
        stem = path.name.removesuffix(path.suffix)
        entities = _entities(stem)
        label = f"{path.relative_to(root).as_posix()}"

        if entities.get("sub") != participant.removeprefix("sub-"):
            problems.append(
                f"{label}: its filename says sub-{entities.get('sub')} and it sits in "
                f"{participant}/. A file in the wrong participant's directory is the one error "
                "that makes every number afterwards wrong about the wrong person"
            )
            continue
        expected_session = session.removeprefix("ses-") if session is not None else None
        if entities.get("ses") != expected_session:
            problems.append(
                f"{label}: its filename says ses-{entities.get('ses')} and it sits in "
                f"{session or 'no session directory'}"
            )
            continue
        task = entities.get("task")
        if task is None:
            problems.append(f"{label}: BIDS requires a task- entity on an {MODALITY} recording")
            continue

        sidecar = modality / f"{stem}.json"
        if not sidecar.is_file():
            problems.append(
                f"{label}: there is no {sidecar.name}. BIDS requires it, and without it the "
                "sampling rate is unknown"
            )
            continue
        metadata = _sidecar(sidecar, root, problems)
        if metadata is None:
            continue
        sidecar_path = PurePosixPath(sidecar.relative_to(root).as_posix())
        frequency = _sampling_frequency(metadata, sidecar_path, problems)
        if frequency is None:
            continue

        channels_table = _beside(modality, stem, "channels", ".tsv")
        channels = _channels(channels_table, root, problems) if channels_table is not None else ()
        if channels is None:
            continue

        found.append(
            Recording(
                participant=participant,
                session=session,
                task=task,
                path=PurePosixPath(path.relative_to(root).as_posix()),
                sidecar=sidecar_path,
                channels_table=(
                    PurePosixPath(channels_table.relative_to(root).as_posix())
                    if channels_table is not None
                    else None
                ),
                events_table=_relative(_beside(modality, stem, "events", ".tsv"), root),
                sampling_frequency_hz=frequency,
                reference=_reference(metadata),
                channels=channels,
            )
        )
    return found


def _relative(path: Path | None, root: Path) -> PurePosixPath | None:
    return None if path is None else PurePosixPath(path.relative_to(root).as_posix())


def _beside(modality: Path, stem: str, kind: str, suffix: str) -> Path | None:
    """A sidecar named by replacing the stem's modality suffix, e.g. `_eeg` -> `_channels`."""
    base = stem.removesuffix(f"_{MODALITY}")
    candidate = modality / f"{base}_{kind}{suffix}"
    return candidate if candidate.is_file() else None


def _sidecar(path: Path, root: Path, problems: list[str]) -> dict[str, object] | None:
    label = path.relative_to(root).as_posix()
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        problems.append(f"{label}: it is not valid JSON ({error.msg})")
        return None
    if not isinstance(loaded, dict):
        problems.append(f"{label}: the sidecar is a {type(loaded).__name__}, not an object")
        return None
    return loaded


def _sampling_frequency(
    metadata: dict[str, object], label: PurePosixPath, problems: list[str]
) -> float | None:
    value = metadata.get("SamplingFrequency")
    if value is None:
        problems.append(
            f"{label.as_posix()}: SamplingFrequency is absent. There is no default sampling "
            "rate: a guessed one makes every frequency-domain feature wrong by a factor nobody "
            "wrote down"
        )
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        problems.append(
            f"{label.as_posix()}: SamplingFrequency is {value!r}, which is not a number"
        )
        return None
    if value <= 0:
        problems.append(f"{label.as_posix()}: SamplingFrequency is {value}, which is not a rate")
        return None
    return float(value)


def _reference(metadata: dict[str, object]) -> str | None:
    """`EEGReference`, reported as the file states it. `DS-003` records a linked-ear reference."""
    value = metadata.get("EEGReference")
    return value if isinstance(value, str) and value.strip() else None


def _channels(path: Path, root: Path, problems: list[str]) -> tuple[Channel, ...] | None:
    label = path.relative_to(root).as_posix()
    try:
        table = read_table(path)
    except TableError as error:
        problems.extend(f"{label}: {problem}" for problem in error.problems)
        return None

    missing = [column for column in ("name", "type") if not table.has(column)]
    if missing:
        problems.append(
            f"{label}: BIDS requires the column(s) {missing} in a channels table; "
            f"it has {list(table.columns)}"
        )
        return None

    channels: list[Channel] = []
    seen: set[str] = set()
    for row in table:
        name = row.fields.get("name")
        kind = row.fields.get("type")
        if name is None or kind is None:
            problems.append(f"{label}, line {row.number}: name and type are both required")
            continue
        if name in seen:
            problems.append(
                f"{label}, line {row.number}: {name!r} appears twice, so a channel cannot be "
                "addressed by name"
            )
            continue
        seen.add(name)
        channels.append(
            Channel(
                name=name,
                type=kind,
                units=row.fields.get("units"),
                extra={
                    column: value
                    for column, value in row.fields.items()
                    if column not in {"name", "type", "units"}
                },
            )
        )
    if problems:
        return None
    return tuple(channels)
