"""Who is in the dataset, and the two participants who look like they are and are not.

Story `#29` of `PRD-001`, requirement `RF-7` and part of `RF-6`.

`DS-003`'s datasheet records the trap this module exists to close, under *Risks for this project*:

> **20 recorded, 18 released.** `sub-002` and `sub-017` were excluded by the providers for
> multi-modal acquisition failures, and **they remain in `participants.tsv` with
> `analysis_included=false`.** A pipeline that reads `participants.tsv` and does not filter on that
> column will silently include two participants the providers rejected.

**Silently** is the whole problem. Nothing fails; the cohort is just wrong, and every number
computed from it is wrong by two participants out of twenty.

So `Cohort.identifiers` — the property a pipeline reaches for when it wants "the participants" —
returns the **included** ones and nothing else. Getting at the excluded ones takes asking for them
by name, which is the right amount of friction: the exclusions are documented and reversible, and a
later story may well want to report them.

Three refusals, each because the lenient alternative recreates the trap:

- **A `participants.tsv` with no `analysis_included` column is an error.** Not an implicit
  "everybody is included": that is the same wrong answer the trap produces, reached by a different
  route. A dataset that genuinely has no exclusions says so with a column of `true`.
- **An inclusion value this module does not recognise is an error.** Defaulting an unreadable
  value to "included" is the trap again.
- **`n/a` inclusion is an error.** Unknown inclusion is not inclusion.

Demographics are **not** refused and **not** coerced. `age`, `sex` and `handedness` come back as
the strings the file holds, with `age_years` parsed beside them when it is unambiguously an
integer. A reader that refused an age of `20-25` would lose a whole cohort over a covariate, and
one that coerced it would invent a number. Neither is this module's business.

**Nothing here is hardcoded from the datasheet — including the 18.** The count is whatever the file
says, which is the only way the code can ever contradict the datasheet and so the only way either
can be found to be wrong.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from neuroprofile.data.tsv import Row, Table, TableError, read_table

__all__ = [
    "INCLUSION_COLUMN",
    "Cohort",
    "CohortError",
    "Participant",
    "read_participants",
]

INCLUSION_COLUMN = "analysis_included"
"""The column `DS-003` carries the providers' own exclusions in."""

PARTICIPANT_COLUMN = "participant_id"

# Spellings accepted for the inclusion column. Deliberately a closed list: anything else is an
# error, because the one unacceptable behaviour is treating a value nobody understood as "in".
#
# NOT READ FROM THE REAL FILE. `DS-003` is not downloaded, and its datasheet quotes the value as
# `analysis_included=false` without saying how the file spells it. These are the spellings BIDS
# tables use in practice; criterion `CA-8` is where the real file either matches one of them or
# fails loudly, which is the direction this list is wrong in on purpose.
TRUTHY = frozenset({"true", "yes", "1"})
FALSY = frozenset({"false", "no", "0"})


class CohortError(ValueError):
    """A `participants.tsv` cannot be read as a cohort. Carries every problem found."""

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source} is not a usable participants table:\n{listing}")


@dataclass(frozen=True, slots=True)
class Participant:
    """One row of `participants.tsv`, with its demographics as the file holds them."""

    id: str
    analysis_included: bool
    age: str | None
    sex: str | None
    handedness: str | None
    extra: Mapping[str, str | None]

    @property
    def age_years(self) -> int | None:
        """The age as an integer when it unambiguously is one, otherwise `None`.

        `age` keeps the raw value either way. A dataset that records `20-25` has said something,
        and it is not this module's place to refuse it or to invent a midpoint.
        """
        if self.age is None:
            return None
        try:
            return int(self.age)
        except ValueError:
            return None


@dataclass(frozen=True, slots=True)
class Cohort:
    """Every row of `participants.tsv`, and the subset a pipeline is allowed to assume."""

    source: str
    participants: tuple[Participant, ...]

    @property
    def included(self) -> tuple[Participant, ...]:
        """The participants the providers released."""
        return tuple(p for p in self.participants if p.analysis_included)

    @property
    def excluded(self) -> tuple[Participant, ...]:
        """The participants the providers rejected, kept because the exclusion is reversible."""
        return tuple(p for p in self.participants if not p.analysis_included)

    @property
    def identifiers(self) -> tuple[str, ...]:
        """**The** participant set: the included ones, in file order.

        This is what requirement `RF-7` is about. A caller that asks for "the participants" gets
        the released ones; reaching the excluded ones takes naming them.
        """
        return tuple(p.id for p in self.included)

    def __len__(self) -> int:
        """How many rows the file has — not how many participants are usable."""
        return len(self.participants)


def read_participants(path: Path) -> Cohort:
    """The cohort described by a `participants.tsv`. Raises `CohortError` with every problem."""
    try:
        table = read_table(path)
    except TableError as error:
        raise CohortError(error.source, error.problems) from error
    return _cohort(table)


def _cohort(table: Table) -> Cohort:
    problems: list[str] = []
    if not table.has(PARTICIPANT_COLUMN):
        problems.append(
            f"there is no {PARTICIPANT_COLUMN!r} column, so this is not a participants table; "
            f"it has {list(table.columns)}"
        )
    if not table.has(INCLUSION_COLUMN):
        problems.append(
            f"there is no {INCLUSION_COLUMN!r} column. This is refused rather than read as "
            "'everybody is included', which is the wrong answer DS-003's two provider-excluded "
            "participants produce. A dataset with no exclusions says so with a column of 'true'."
        )
    if problems:
        raise CohortError(table.source, problems)

    participants: list[Participant] = []
    seen: set[str] = set()
    for row in table:
        identifier = _identifier(row, problems)
        included = _included(row, problems)
        if identifier is None or included is None:
            continue
        if identifier in seen:
            problems.append(f"line {row.number}: {identifier} appears more than once")
            continue
        seen.add(identifier)
        participants.append(
            Participant(
                id=identifier,
                analysis_included=included,
                age=row.fields.get("age"),
                sex=row.fields.get("sex"),
                handedness=row.fields.get("handedness"),
                extra={
                    column: value
                    for column, value in row.fields.items()
                    if column
                    not in {PARTICIPANT_COLUMN, INCLUSION_COLUMN, "age", "sex", "handedness"}
                },
            )
        )

    if problems:
        raise CohortError(table.source, problems)
    if not any(p.analysis_included for p in participants):
        raise CohortError(
            table.source,
            [
                f"every row has {INCLUSION_COLUMN} false, so the dataset releases nobody. "
                "A cohort of zero is not a cohort, and a split cannot be made from it."
            ],
        )
    return Cohort(source=table.source, participants=tuple(participants))


def _identifier(row: Row, problems: list[str]) -> str | None:
    value = row.fields.get(PARTICIPANT_COLUMN)
    if value is None:
        problems.append(
            f"line {row.number}: {PARTICIPANT_COLUMN} is n/a, and it identifies the row"
        )
        return None
    if not value.startswith("sub-") or value == "sub-":
        problems.append(
            f"line {row.number}: {value!r} is not a BIDS participant label; BIDS requires 'sub-'"
        )
        return None
    return value


def _included(row: Row, problems: list[str]) -> bool | None:
    value = row.fields.get(INCLUSION_COLUMN)
    if value is None:
        problems.append(
            f"line {row.number}: {INCLUSION_COLUMN} is n/a. Unknown inclusion is not inclusion."
        )
        return None
    folded = value.strip().casefold()
    if folded in TRUTHY:
        return True
    if folded in FALSY:
        return False
    problems.append(
        f"line {row.number}: {INCLUSION_COLUMN} is {value!r}, which this reader does not "
        f"recognise. Accepted: {sorted(TRUTHY | FALSY)}. An unreadable value is refused rather "
        "than treated as included, because treating it as included is the defect this "
        "column exists to prevent."
    )
    return None
