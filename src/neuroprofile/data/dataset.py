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

## `RF-10`: nothing is read before it is verified

Story `#143`. `ADR-0003` point 4 is unambiguous — *a pipeline refuses to run on a file whose
checksum does not match its manifest; a mismatch is an error, never a warning* — and until that
story this module read whatever the root held.

The gate is here and not in the command, because this is where the two strings become a dataset:
every consumer this layer grows gets the check without remembering it, and **`read_recordings` is
not reached** when it fails. `PRD-001`'s `require_verified` is **called, not reimplemented**, which
is also the only way the two can never disagree about what verified means.

There is **no flag to skip it**. A pipeline that can be asked to trust its input is a pipeline that
will be, and the point of the ADR is that this one cannot be.

What it costs is stated rather than hidden: the manifest's 209 files are 900,160,531 bytes, and
hashing them is seconds at the start of a run that takes minutes (`RNF-7`).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from ..refusal import RefusalError
from .brainvision import Samples, read_samples
from .checksums import Report, VerificationError, require_verified
from .events import Events, read_events
from .manifests import Manifest, load_manifest
from .recordings import Recording, Recordings, read_recordings


class DatasetError(RefusalError):
    """What stops this dataset being read, named rather than raised as the first `OSError`.

    A `RefusalError` since `#176`: a manifest that does not match its bytes is the input's problem
    and not this code's, so the command refuses with the reason and exits `2`.
    """


@dataclass(frozen=True, slots=True)
class OpenDataset:
    """A manifest, a root, and what was found under it. The only holder of a path above `data/`.

    One of these exists only on the far side of `RF-10`'s verification: `open_dataset` is the one
    constructor a caller has, and it does not return before every file the manifest names has
    matched it. A reader of this type therefore does not have to ask whether it was checked.
    """

    manifest: Manifest
    root: Path
    found: Recordings
    verified: int
    """Bytes read while verifying, counted by `checksums` and not taken off `stat` (`RF-10`)."""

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
    loaded = load_manifest(manifest_path)
    # RF-10, and the order is the requirement: verified first, read second. read_recordings opens
    # every sidecar under the root, so a line below this one would be a file read unverified.
    report = verified_or_refused(loaded, root_path)
    return OpenDataset(
        manifest=loaded,
        root=root_path,
        found=read_recordings(root_path),
        verified=report.bytes_read,
    )


def verified_or_refused(manifest: Manifest, root: Path) -> Report:
    """`ADR-0003` point 4, in this layer's own words: a mismatch is an error, never a warning.

    `require_verified` already raises, and this adds one thing to it - the failures in the
    `DatasetError` every caller of this module already handles, each named with **which** file and
    **why**, because an interrupted download and a provider that re-released the data have
    different fixes and *verification failed* hides which one it is (`checksums`' `Outcome`, and
    `PRD-001`'s `CA-2`).
    """
    try:
        return require_verified(manifest, root)
    except VerificationError as mismatch:
        raise DatasetError(
            "; ".join(
                [
                    f"{manifest.id}: nothing was read, because "
                    f"{len(mismatch.report.failures)} file(s) do not match the manifest "
                    f"(ADR-0003 point 4: a mismatch is an error, never a warning)",
                    *(
                        f"{failure.path}: {failure.outcome} - {failure.detail}"
                        for failure in mismatch.report.failures
                    ),
                ]
            )
        ) from mismatch
