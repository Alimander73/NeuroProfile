"""`RF-11`, `RF-13` and `CA-7` of `PRD-005`: what the features carried, and what this may not claim.

**No sentence here is invented.** Every caveat is either one `PRD-003`'s objects already wrote
into the file beside the table, or one of `PRD-005` §3's three, quoted. *A caveat invented at
reporting time is a caveat nobody agreed to and nothing tests.*

The two travel **together or not at all**, which is the shape `PRD-004`'s `RF-6` established: a
result whose caveats are missing is the artifact that requirement exists to prevent.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from ..refusal import RefusalError

__all__ = [
    "CAVEAT_PREFIX",
    "MAY_NOT_CLAIM",
    "REJECTION",
    "BandRejection",
    "ClaimError",
    "Inherited",
    "ParticipantRejection",
    "inherited_from",
    "rejection_per_band",
]

CAVEAT_PREFIX = "caveat "
"""How `provenance.py` names a caveat row in the file beside the table."""

REJECTION = f"{CAVEAT_PREFIX}rejection"
BANDS_CAVEAT = f"{CAVEAT_PREFIX}bands"

_BAND = re.compile(
    r"(?P<band>[\d.]+-[\d.]+) (?P<rejected>\d+) of (?P<considered>\d+) "
    r"\((?P<proportion>[\d.]+)%\), (?P<by_dropped>\d+) by dropped samples "
    r"and (?P<by_rms>\d+) by RMS"
)
"""`Q-007`'s per-band clause as `rejection.py` spells it.

**This parses a sentence, and that is a seam worth naming.** The rejected epochs are not in the
table - they were rejected - so the only place the proportions survive is the caveat's own text.
`RF-15` forbids a second extraction path, so re-deriving them is not available either. The strict
reading below is the price: a sentence that stops matching this is **refused** rather than
silently read as no bands at all.
"""

MAY_NOT_CLAIM: tuple[tuple[str, str], ...] = (
    (
        "experienced-load",
        "nothing here is evidence about experienced cognitive load: the construct Q-002 chose is "
        "cognitive load relative to the individual's own capacity, and this pipeline's label is "
        "DS-003's difficulty_range, nominal item difficulty, a property of the question computed "
        "before any participant saw it. A result on one label is never reported as evidence about "
        "another [PRD-005 section 3, RF-13]",
    ),
    (
        "other-claims",
        "nothing here is evidence about C-2 or C-3: a C-1 score says the model works on a person "
        "it has never seen, and says nothing about that person on another day or on other "
        "hardware. On DS-003 neither question is even askable [PRD-005 section 3, RF-13]",
    ),
    (
        "floor-three",
        "no comparison with floor 3 is reported without Q-019: the figure is 0.201 since Q-004's "
        "amendment of 2027-01-01, never the 0.269. The referent's pipeline targets ds007262 "
        "v1.0.6, whose EEG the dataset's own CHANGES records as inadvertently scaled by 10^6 and "
        "not true microvolts; this project holds v1.1.0, verified by sha256 against the dataset's "
        "annex keys [PRD-005 section 3, RF-8, RF-13]",
    ),
)
"""§3's three sentences, **quoted and not paraphrased**, each naming where it was decided.

A sentence in a report whose source nobody can name is the same defect as a number whose command
nobody can name, and this repository treats the two the same way (`provenance.Caveat`).
"""


class ClaimError(RefusalError):
    """A result that cannot carry what it has to carry, refused rather than written thinner."""


@dataclass(frozen=True, slots=True)
class BandRejection:
    """One difficulty band's loss, **each criterion apart**, as `Q-007`'s rule requires.

    A **difficulty band** is `DS-003`'s `difficulty_range` and never a frequency band; `PRD-003`
    keeps the two words apart and so does this.
    """

    band: str
    rejected: int
    considered: int
    by_dropped: int
    by_rms: int

    @property
    def proportion(self) -> float:
        """**Zero is a proportion and not an absence**, which is `rejection.py`'s own rule."""
        return self.rejected / self.considered if self.considered else 0.0

    def stated(self) -> str:
        return (
            f"{self.band} {self.rejected} of {self.considered} ({self.proportion:.2%}), "
            f"{self.by_dropped} by dropped samples and {self.by_rms} by RMS"
        )


@dataclass(frozen=True, slots=True)
class ParticipantRejection:
    """One participant's rejection sentence, parsed, **kept as theirs**.

    `Q-007`'s rule is computed over one participant's epochs, so `provenance.py` writes one
    sentence per participant and eighteen participants write eighteen. Story `#225` found this by
    running the pipeline on two of them: the code here had been written against a fixture with
    one, where a rule per participant and a rule per dataset are the same rule.

    The sentences are **carried and not added up**. Summing them per band would be a figure no
    caveat states, and it would lose which participant lost what - which is exactly the
    granularity `RF-10` keeps the scores at, so losing it here would make the caveats coarser than
    the result they travel with.
    """

    participant: str
    bands: tuple[BandRejection, ...]


@dataclass(frozen=True, slots=True)
class Inherited:
    """What the features carried, carried one layer further and not restated."""

    caveats: tuple[tuple[str, str], ...]
    rejection: tuple[ParticipantRejection, ...]

    @property
    def bands_rejected(self) -> tuple[BandRejection, ...]:
        """Every participant's bands in one sequence, for a caller that asks which bands there
        were rather than who lost them. A band appears once per participant that names it."""
        return tuple(band for who in self.rejection for band in who.bands)

    @property
    def subjects(self) -> tuple[str, ...]:
        """The distinct caveat subjects carried, each possibly with more than one sentence."""
        return tuple(sorted({key for key, _ in self.caveats}))

    def declared(self) -> tuple[dict[str, str], ...]:
        """The rows that travel beside the scores: what was inherited, then what is forbidden."""
        rows = [{"scope": "inherited", "key": key, "value": value} for key, value in self.caveats]
        rows += [
            {
                "scope": "rejection",
                "key": f"{who.participant} {band.band}".strip(),
                "value": band.stated(),
            }
            for who in self.rejection
            for band in who.bands
        ]
        rows += [
            {"scope": "may-not-claim", "key": key, "value": value} for key, value in MAY_NOT_CLAIM
        ]
        return tuple(rows)


def rejection_per_band(sentence: str) -> tuple[BandRejection, ...]:
    """`CA-7`: per band, zero as zero, each criterion apart - and **never only a total**.

    A sentence carrying a total and no bands is refused here rather than read as a result with no
    rejection in it: *an absent number and a zero are indistinguishable to a reader and opposite
    in meaning.*
    """
    found = tuple(
        BandRejection(
            band=match["band"],
            rejected=int(match["rejected"]),
            considered=int(match["considered"]),
            by_dropped=int(match["by_dropped"]),
            by_rms=int(match["by_rms"]),
        )
        for match in _BAND.finditer(sentence)
    )
    if not found:
        raise ClaimError(
            "the rejection caveat names no difficulty band. CA-7 requires the proportion per "
            "band and never only as a total, because a band missing from the table is a question "
            "and a band with nothing rejected is evidence."
        )
    seen = [band.band for band in found]
    if len(set(seen)) != len(seen):
        raise ClaimError(f"the rejection caveat names a band twice: {sorted(seen)}.")
    return found


def covers(rejection: Iterable[BandRejection], labels: Iterable[str]) -> None:
    """Refuse a result whose rejection caveat **drops a band** the scores were computed over.

    Given every participant's bands together, because a participant who never saw a band has
    nothing to report for it and the label space is the dataset's. **What this does not check is
    each participant against their own bands**: that would need each participant's label space,
    which `inherited_from` is not given, and it is the stricter question.
    """
    stated = {band.band for band in rejection}
    wanted = set(labels)
    missing = sorted(wanted - stated)
    if missing:
        raise ClaimError(
            f"the scores cover {len(wanted)} difficulty band(s) and the rejection caveat names "
            f"{len(stated)}, missing {missing}. CA-7: a result that drops a band fails, because "
            "a band with nothing rejected is evidence and a band that is absent is a question."
        )


def inherited_from(
    records: Iterable[Mapping[str, str]], *, labels: Iterable[str] = ()
) -> Inherited:
    """Carry every caveat the features wrote, and the per-band rejection, onto the result.

    `RF-11`: *a metric computed on them inherits them.* Nothing is summarised, nothing is
    rephrased - the sentences arrive as `provenance.py` wrote them, including any that a later
    issue will correct. `#196` is open and some of these name the superseded 0.269; **carrying
    them unchanged is the requirement**, and fixing them here would make this story that issue.
    """
    rows = list(records)
    # A caveat whose sentence differs between epochs is carried as **every** distinct sentence,
    # not as one of them. The `label` caveat names the band of the epoch it is about, so keeping
    # the first would assert of all the epochs something true of one - the same defect
    # reporting.py records at its `_once` set, arriving by another door.
    caveats: dict[str, list[str]] = {}
    for row in rows:
        key = row.get("key", "")
        if key.startswith(CAVEAT_PREFIX):
            subject = key.removeprefix(CAVEAT_PREFIX)
            value = row.get("value", "")
            if value not in caveats.setdefault(subject, []):
                caveats[subject].append(value)
    if not caveats:
        raise ClaimError(
            "the file beside the table carries no caveat. RF-11: every caveat the features carry "
            "reaches the result, and a table that states none is a table provenance.py would not "
            "have published."
        )
    if REJECTION.removeprefix(CAVEAT_PREFIX) not in caveats:
        raise ClaimError(
            f"no {REJECTION!r} among {sorted(caveats)}. CA-7 needs the proportion rejected per "
            "difficulty band, and the rejected epochs are not in the table to be recounted."
        )
    # The rejection caveat is read a second time, by participant, because `Q-007`'s rule is
    # computed over **one participant's** epochs and the grouping above threw the participant
    # away. Until #225 this read `len(stated) != 1` and refused, on the reasoning that the rule
    # was over the whole dataset - a reading the one-participant fixture could not distinguish
    # from this one, and which refuses DS-003 at the second participant.
    sentences: dict[str, list[str]] = {}
    for row in rows:
        if row.get("key", "") == REJECTION:
            who = row.get("participant", "")
            value = row.get("value", "")
            if value not in sentences.setdefault(who, []):
                sentences[who].append(value)
    doubled = sorted(who for who, said in sentences.items() if len(said) != 1)
    if doubled:
        raise ClaimError(
            f"the rejection caveat says two different things about {doubled}. Q-007's rule is "
            "computed over one participant's own epochs, so one participant has one sentence and "
            "two mean the same participant was read twice."
        )
    rejection = tuple(
        ParticipantRejection(participant=who, bands=rejection_per_band(sentences[who][0]))
        for who in sorted(sentences)
    )
    covers([band for who in rejection for band in who.bands], labels)
    return Inherited(
        caveats=tuple(
            (subject, sentence) for subject in sorted(caveats) for sentence in caveats[subject]
        ),
        rejection=rejection,
    )
