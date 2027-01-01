"""`RF-2` and `RF-3` of `PRD-005`: eighteen folds, and the checker that has been waiting.

`validation.py` was written on 2026-12-13 by stories `#60` and `#63`, `tests/test_validation.py`
asserts every one of its rules in both directions, and **no pipeline has ever built a fold with
it.** It is a checker waiting for something to check; this module is what it was waiting for.

`C-1`'s protocol prescribes leave-one-participant-out *at or below about twenty participants, where
a single split is a lottery*, and `DS-003` has 18.

**The splitter is not reimplemented and the checker is not skipped.** `validation-protocol.md`
makes the two deliberately independent - *the part that makes it real* - so calling the splitter is
not a substitute for calling the checker: a bug in the splitter that the checker would catch is
exactly what the two-sided design exists for. Every fold this module hands back has been through
`assert_clean`, and the footing through `assert_admissible`, before any caller sees it.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from ..refusal import RefusalError
from ..signal.features import CLAIM
from ..validation import (
    Epoch,
    Fold,
    Normalisation,
    assert_admissible,
    assert_clean,
    leave_one_group_out,
)

__all__ = ["FoldError", "Split", "epochs_of", "footing_of", "split_of"]

PARTICIPANT_COLUMN = "participant"
TRIAL_COLUMN = "trial"
WINDOW_COLUMN = "window_realised_s"
BASIS_COLUMN = "normalisation_basis"

NO_SESSION = "(DS-003 declares no session level)"
"""What goes in `Epoch.session`, because there is nothing true to put there.

Measured 2026-12-13 and recorded in `Q-016`: **none of `DS-003`'s 18 participants has a session
level at all.** An `Epoch` needs the field, so it gets a value that says what is missing rather
than a plausible `"1"`, which would read as a session that exists. The same for `device`.

This matters more than it looks. `CLAIMS["unseen-session"]` groups on `(participant, session)`, so
a constant session makes that claim's grouping **identical to this one's** - one group per
participant. A split built here and handed to `unseen-session` would come back clean and license
nothing, which is why `split_of` refuses any claim but `C-1`'s.
"""

NO_DEVICE = "(DS-003 declares one device and does not name it per recording)"
"""`Epoch.device`. Same reasoning, and `unseen-device` has the same trap: one constant device makes
every epoch one group, which `leave_one_group_out` refuses outright - but `violations` would find
nothing wrong with a hand-built split, so the guard is in `split_of` and not left to luck."""

_WINDOW = re.compile(r"^\[(?P<start>-?\d+(?:\.\d+)?),")
_MARKER = re.compile(r"from '(?P<marker>[^']+)'")


class FoldError(RefusalError):
    """A table that cannot be split, named rather than split badly."""


@dataclass(frozen=True, slots=True)
class Split:
    """The folds, with what was checked to get them, so a caller reports rather than claims."""

    claim: str
    folds: tuple[Fold, ...]
    footing: Normalisation
    epochs: int

    @property
    def participants(self) -> int:
        return len(self.folds)

    def __str__(self) -> str:
        return (
            f"{self.participants} fold(s) over {self.epochs:,} epoch(s), one participant held out "
            f"each time, every fold checked against {self.claim!r} and the footing admissible"
        )


def epochs_of(rows: Iterable[Mapping[str, str]]) -> tuple[Epoch, ...]:
    """One `Epoch` per epoch, from a table that carries 120 rows for each.

    The identity of an epoch is `(participant, trial)`: the table's own columns, both required of
    every reported row. `offset_s` carries the window's real start, which is what makes two epochs
    of one participant distinguishable when a later story joins a fold back to its rows.
    """
    seen: dict[tuple[str, str], Epoch] = {}
    for row in rows:
        for column in (PARTICIPANT_COLUMN, TRIAL_COLUMN, WINDOW_COLUMN):
            if not row.get(column):
                raise FoldError(
                    f"a row has no {column}. PRD-004 requires it of every reported row, so this "
                    "is either not that table or not all of it, and a split cannot be built from "
                    "rows that cannot say which epoch they belong to."
                )
        key = (row[PARTICIPANT_COLUMN], row[TRIAL_COLUMN])
        if key in seen:
            continue
        found = _WINDOW.match(row[WINDOW_COLUMN].strip())
        if found is None:
            raise FoldError(
                f"a row's {WINDOW_COLUMN} is {row[WINDOW_COLUMN]!r}, which does not begin with the "
                "window's start. PRD-002 writes it as `[start, end) s at N Hz`."
            )
        seen[key] = Epoch(
            participant=key[0],
            session=NO_SESSION,
            device=NO_DEVICE,
            offset_s=float(found.group("start")),
        )
    if not seen:
        raise FoldError("the table has no rows, so there are no epochs to split.")
    return tuple(seen.values())


def footing_of(rows: Iterable[Mapping[str, str]]) -> Normalisation:
    """The normalisation declaration the features carry, as `validation.py` judges one.

    **This layer does not decide whether the footing is admissible**; it reads what the table
    declares and hands it to `assert_admissible`. The marker is parsed out rather than assumed, so
    a table normalised against something else arrives at the checker **as what it is** and is
    refused there, by the module that owns the rule, with `Q-012`'s reason.

    `labelled_trials` is `0` because the segment is the fixation window, which is the one segment
    `Q-012` established carries no condition - **established there and not measured here**. If the
    marker is anything else, the zero is irrelevant: the checker's second rule refuses it on the
    marker alone.
    """
    markers: set[str] = set()
    for row in rows:
        basis = row.get(BASIS_COLUMN, "")
        if not basis:
            raise FoldError(
                f"a row has no {BASIS_COLUMN}. RF-11 requires it of every reported row: a figure "
                "that cannot say what it was normalised against cannot be judged for leakage."
            )
        found = _MARKER.search(basis)
        if found is None:
            raise FoldError(
                f"a row's {BASIS_COLUMN} is {basis!r}, which does not name the segment it was "
                "fitted on. PRD-003 writes it as `... the 60 s fixation window from 'MARKER'`."
            )
        markers.add(found.group("marker"))
    if len(markers) != 1:
        raise FoldError(
            f"the table declares {len(markers)} different normalisation segments: "
            f"{', '.join(sorted(markers)) or 'none'}. One table is one footing; two means two "
            "pipelines' output has been put in one file."
        )
    return Normalisation(marker=markers.pop(), labelled_trials=0, per_participant=True)


def split_of(rows: Iterable[Mapping[str, str]], *, claim: str = CLAIM) -> Split:
    """Eighteen folds on `DS-003`, each judged before it is handed back (`RF-2`, `RF-3`).

    `claim` is an argument so that the refusal below is reachable and tested, **not** so that a
    caller can pick one: only `C-1`'s is accepted here, because the epochs this module builds carry
    a constant session and a constant device and would make any other claim's grouping a lie that
    looks clean. `Q-016` is open and nothing downstream of an open question is settled.
    """
    if claim != CLAIM:
        raise FoldError(
            f"this split is built for {CLAIM!r} and was asked for {claim!r}. DS-003 has no session "
            "level in any of its 18 participants, measured 2026-12-13, and names no device per "
            "recording, so the epochs here carry a constant for both. Grouping on them would "
            "return a split that passes every leakage check and licenses nothing - Q-016 is open, "
            "and nothing downstream of an open question is settled."
        )
    material = list(rows)
    footing = footing_of(material)
    assert_admissible(footing, claim=claim)
    epochs = epochs_of(material)
    folds = tuple(leave_one_group_out(epochs, claim=claim))
    for fold in folds:
        assert_clean(fold.train, fold.test, claim=claim)
    return Split(claim=claim, folds=folds, footing=footing, epochs=len(epochs))
