"""A dataset opened once, so that no layer above this one builds a path.

Story `#140` of `PRD-004`: the part of `RF-3` that is about finding things on disk.

## Why this exists

`docs/architecture/overview.md`'s second rule is that **no module outside `data/` builds a
filesystem path**. The reporting command needs a manifest, a dataset root, one recording per
participant, and that recording's samples and events — five paths, four of them derived from the
other one.

Before this module, every walk that wanted them wrote `root / recording.events_table` itself. In a
logbook entry that is fine; in a committed command it would put path arithmetic in a layer that the
architecture says may not have it.

So this is the one place that joins a root to what is under it. Everything above receives an
`OpenDataset` and asks it for objects.

## What it does not do

It verifies no checksum. `ADR-0003` point 4 requires that before anything is read, and it is
story `#143` — this module reads whatever the root holds, which is exactly the gap that story
closes.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .brainvision import Samples, read_samples
from .events import Events, read_events
from .manifests import Manifest, load_manifest
from .recordings import Recording, Recordings, read_recordings


class DatasetError(ValueError):
    """What stops this dataset being read, named rather than raised as the first `OSError`."""


@dataclass(frozen=True, slots=True)
class OpenDataset:
    """A manifest, a root, and what was found under it. The only holder of a path above `data/`."""

    manifest: Manifest
    root: Path
    found: Recordings

    @property
    def participants(self) -> tuple[str, ...]:
        return self.found.participants

    @property
    def version(self) -> str:
        """The dataset version every reported figure declares (`RF-11`)."""
        return self.manifest.source.version

    def recording_of(self, participant: str) -> Recording:
        """The one recording of this participant. `DS-003` has no session level."""
        recordings = [r for r in self.found.recordings if r.participant == participant]
        if not recordings:
            raise DatasetError(f"{participant} has no recording under {self.root.as_posix()}")
        return recordings[0]

    def samples_of(self, recording: Recording) -> Samples:
        return read_samples(self.root, recording)

    def events_of(self, recording: Recording) -> Events:
        if recording.events_table is None:
            raise DatasetError(f"{recording.participant} has no events table")
        return read_events(self.root / recording.events_table)


def open_dataset(manifest: str, root: str) -> OpenDataset:
    """Open a dataset from two strings, so that the caller never builds a path.

    The strings come straight from a command line. Turning them into paths here is what keeps
    `pathlib` out of every layer above `data/`.
    """
    manifest_path = Path(manifest)
    root_path = Path(root)
    if not manifest_path.is_file():
        raise DatasetError(f"no manifest at {manifest_path.as_posix()}")
    if not root_path.is_dir():
        raise DatasetError(f"no dataset directory at {root_path.as_posix()}")
    return OpenDataset(
        manifest=load_manifest(manifest_path),
        root=root_path,
        found=read_recordings(root_path),
    )
