"""Chaining the layers for one participant, so that a figure can be reported.

Story `#140` of `PRD-004`: the half of `RF-3` and `RF-4` that is not about files.

## What this is for

`PRD-003` ends with `feature_table_of`, which turns one surviving epoch into 120 reported features.
Between a recording on disk and that call there are six steps — read, filter, epoch, foot, screen,
report — and until now they existed only inside walks quoted in logbook entries. Each walk wrote
them again, and the `CA-9` walk and the `#122` walk had to agree by inspection.

Here they are once.

## Why it is in `domain/` and takes no path

`docs/architecture/overview.md`'s second rule: **no module outside `data/` builds a filesystem
path**. `signal/` may not read, and the layer that may read is the one that may not know about
`signal/` without inverting the direction the diagram draws.

So this service receives what `data/` has already read — samples, channels, events — and returns
what `signal/` computed. It opens nothing, names no path, and imports neither `pathlib` nor `csv`.
The caller reads before and writes after.

## What it does not decide

Not the output format, not where anything is written, not which participants to walk. Those belong
to the command, which is in `data/` because they are all about files.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from ..data.brainvision import Samples
from ..data.events import Events, baseline_window, dropouts
from ..data.recordings import Recording
from ..data.trials import TutorialItems, trial_table
from ..signal.features import footing_powers_of
from ..signal.filtering import filter_samples
from ..signal.normalisation import footing_of
from ..signal.provenance import FeatureTable, feature_table_of
from ..signal.rejection import RejectionReport, screen
from ..signal.windows import epoch_recording

MACHINE_PATHS: frozenset[str] = frozenset({"trials_source"})
"""Declared keys whose value is an absolute path on the machine that ran the command.

`trials_source` names the events file the trials were read from, and `PRD-003` spells it absolute:
on the real copy it reads `/Users/<name>/.../DS-003/sub-001/eeg/..._events.tsv`. A table is written
to be read elsewhere, and a username is not a property of a band power.

It is left out of the written table rather than rewritten, by the owner's decision of 2026-12-28:
none of `RF_11_FIELDS` is lost, so `RF-5` still holds, and rewriting the value would be the
reinterpretation `RF-4` forbids. Whether `PRD-003` should spell it relative in the first place is
reported to the owner and not decided here.

The list is the explicit half. The half that protects is a test over the **written file**: no cell
may contain an absolute path, so a second key that grows one is caught without this being edited.
"""


@dataclass(frozen=True, slots=True)
class Reported:
    """One participant's reportable tables, and the screening that decided which they are.

    `screening` is kept rather than recomputed because `Q-007`'s rule requires the proportion
    rejected to be reported per band, and a count derived a second way is a count that can disagree
    with the rows beside it.
    """

    participant: str
    tables: tuple[FeatureTable, ...]
    screening: RejectionReport

    @property
    def n_rows(self) -> int:
        return sum(table.n_rows for table in self.tables)


def reported_tables(
    recording: Recording,
    samples: Samples,
    events: Events,
    *,
    dataset: str,
    dataset_version: str,
) -> Reported:
    """Every reportable table of one recording: read, filter, epoch, foot, screen, report.

    `samples` and `events` arrive already read, from the layer that may read them. The steps and
    their order are the `CA-9` walk's, which is the order `PRD-002` and `PRD-003` fixed between
    them: nothing here chooses a parameter, and every one it uses is declared by the layer that
    owns it.
    """
    epochs = epoch_recording(
        filter_samples(samples, recording.channels),
        trial_table(events, tutorial=TutorialItems.INCLUDED),
        baseline_window(events),
        participant=recording.participant,
        dataset=dataset,
        dataset_version=dataset_version,
        dropouts=dropouts(events),
    )
    screened = screen(epochs, footing_of(epochs.reference))
    rest = footing_powers_of(screened.footing)
    tables = tuple(feature_table_of(survivor, rest) for survivor in screened.survivors)
    return Reported(
        participant=recording.participant,
        tables=tables,
        screening=screened.report,
    )


def caveat_keys(table: FeatureTable) -> frozenset[str]:
    """Which of a row's declared keys belong to the table rather than to the row.

    Asked of the caveats themselves rather than listed here, so a ninth caveat needs no edit.
    """
    return frozenset(table.caveats.declared())


def rows_of(
    tables: Sequence[FeatureTable], without: frozenset[str] = frozenset()
) -> list[dict[str, str]]:
    """Every reported feature of every table, as the mapping it declares about itself.

    `RF-4` says the row is `ReportedFeature.declared()` written without reinterpretation, so this
    reinterprets nothing: it calls it and keeps what comes back, less the keys `without` names.

    `without` exists because a caveat belongs to the **table** and is the same object on all 120 of
    its rows. Writing them per row would put eight identical sentences on each of 149,640 rows, and
    `RF-6` puts them in a file of their own in story `#141`. The caller passes `caveat_keys`.
    """
    return [
        {name: value for name, value in row.declared().items() if name not in without}
        for table in tables
        for row in table.rows
    ]
