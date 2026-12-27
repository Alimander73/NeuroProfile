"""What a bad epoch is, applied before anything is computed, with the count it leaves behind.

Story `#118` of `PRD-003`, requirements `RF-6`, `RF-7`, `RF-8` and `RF-14`, criteria `CA-4`,
`CA-5`, `CA-7` and `CA-11`. **The first layer in this repository that rejects anything.**

## Why here, and why not one layer earlier

`PRD-001` and `PRD-002` both refuse to reject, in writing, and both shipped on that refusal while
`Q-007` was open. `Q-007` closed on 2026-12-22 and named **the first layer that computes a number**
as where its rule applies; `PRD-003` is that layer and this module is where the rule lands.
`PRD-002` is untouched - `signal/windows.py` still counts dropped samples without discarding a
trial, its `CA-6` is unchanged, and `tests/test_rejection.py` asserts that the rejection did not
migrate backwards into it (`CA-7`).

## The two thresholds, and why they do not move together

This is the whole of `Q-017` and the thing an implementation gets wrong **by being faithful**:

- **An RMS is a mean of squares and does not grow with the window**, so 100 µV transfers from a
  6 s epoch to a 60 s reference window unchanged.
- **A dropped-sample count is a sum and does grow**, so 35 of 1,500 rescales to **350 of 15,000**,
  which is the same **2.3 %**.

Carrying 35 onto a window ten times longer is not the same criterion applied faithfully; it is a
criterion **ten times stricter** applied by accident. Measured on `DS-003`, that error fails
**14 of 18** footings while the rule fails **none**. So the limit is chosen by **what kind of
segment is being judged** and never by the length of the array in hand, and `REJECTION` carries
both thresholds and both windows in one place for that choice to be read off.

## What travels with the count

`RF-8` and [`validation-protocol.md`](../../../docs/science/validation-protocol.md)'s *What a
rejection obliges*: the proportion rejected is reported **per difficulty band**, zero as zero, with
each criterion counted separately and its provenance named - `dropped > 35` is the referent's own
`max_dropped_samples_eeg: 35.0` and `RMS > 100 µV` is **not** the referent's, which has no voltage
criterion at all.

So the count is **carried and not printed**. `screen` returns no bare collection of surviving
epochs: it returns `Survivor` objects, each holding its epoch **and the whole `RejectionReport`**,
so a later layer that reaches a feature has already been handed the proportion it owes its reader.
That is the one design decision this story made for itself, and the reason is `RF-8`'s own wording -
the proportion *"travels with the feature table rather than being computable from it on request"*.
A report that can be recomputed on request is a report somebody can forget to request.

It is **not a cage**, in exactly the sense `normalisation.py` already states: anybody can take
`survivor.epoch` and walk away with it. What is enforced is that the **named** path yields no set
without its count, and a test fails if that stops being true.

## Where this stops

No band power, no frequency band, no attenuation, no footing operator, no interpretation: those are
stories `#119` to `#122`. Nothing here estimates a spectrum - the rejection runs **before** a
spectrum exists, which is `RF-7`, and this module imports nothing from `spectra.py`. A test asserts
both halves of that boundary.

**A rejection is not a repair.** `Q-007` decided only the first: no ICA, no interpolation, no
channel repair, and no participant-level criterion - its closure declines the referent's stage-1 QC
explicitly, and `Q-017` kept it that way. A participant whose footing fails **falls back to
`RF-10`'s floor, named**, and is never excluded.

**And zero footings over a threshold is not a quality certificate.** An RMS is one number for a
whole 60 s window and for all 19 channels at once, so it cannot see a brief artefact or one bad
channel diluted by eighteen good ones - which is exactly how a 1,390.9 µV epoch lives inside a
recording whose footing reads 50.57 µV.
"""

from __future__ import annotations

import enum
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from neuroprofile.signal.normalisation import Footing
from neuroprofile.signal.windows import Epoch, Epochs, Reference

__all__ = [
    "REJECTION",
    "BandCount",
    "Criterion",
    "FootingVerdict",
    "Judged",
    "Judgement",
    "RejectionError",
    "RejectionReport",
    "RejectionRule",
    "Screened",
    "Survivor",
    "judge_epoch",
    "judge_reference",
    "rms_uv",
    "screen",
]


class Judged(enum.StrEnum):
    """What kind of segment is being judged, which is what picks the dropped-sample limit.

    The limit is chosen by this and **never** by the length of the array in hand. A reference
    window that `RF-10` truncated by one sample is still a reference window, and rescaling the
    threshold to its own 14,999 would be a rule the owner did not write (`RF-14`: the absolute 350).
    """

    EPOCH = "epoch"
    REFERENCE = "reference window"

    @property
    def as_phrase(self) -> str:
        """The kind with its article, for a sentence a reader meets rather than a field name."""
        return "an epoch" if self is Judged.EPOCH else "a reference window"


class Criterion(enum.StrEnum):
    """The two halves of the rule, named so that each can be counted on its own (`RF-8`)."""

    DROPPED = "dropped samples"
    RMS = "RMS"


class RejectionError(ValueError):
    """This segment cannot be judged, with every reason at once.

    A `ValueError` in `SpectrumError`'s shape rather than `normalisation.py`'s `AssertionError`:
    what is refused here is an input the rule has no reading for, not a result that must not be
    reported.
    """

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems: tuple[str, ...] = tuple(problems)
        listing = "\n".join(f"  - {problem}" for problem in self.problems)
        super().__init__(f"{source}:\n{listing}")


@dataclass(frozen=True, slots=True)
class RejectionRule:
    """`Q-007`'s rule and `Q-017`'s translation of it: both thresholds and both windows, once.

    In `DS003_FILTER`'s and `WELCH`'s shape, and for `RF-5`'s reason one layer up: these are not
    arguments any caller passes. There is no `thresholds=` parameter on any function in this module,
    so there is nothing for a caller to choose and therefore nothing to get wrong - and a threshold
    read from a configuration file would be a figure nobody declared (`CA-4`).

    The **window** fields are not decoration. A sample count is only a criterion against the window
    it was written for, and holding the two windows here is what lets `dropped_limit_rescaled_to`
    derive the 350 from the 35 rather than state it twice.
    """

    epoch_window_samples: int
    epoch_max_dropped_samples: int
    reference_window_samples: int
    reference_max_dropped_samples: int
    max_rms_uv: float
    dropped_provenance: str
    rms_provenance: str
    source: str

    @property
    def epoch_dropped_share(self) -> float:
        """35 of 1,500 as a share of the window: 2.3 %."""
        return self.epoch_max_dropped_samples / self.epoch_window_samples

    @property
    def reference_dropped_share(self) -> float:
        """350 of 15,000 as a share of the window, which is the same 2.3 %."""
        return self.reference_max_dropped_samples / self.reference_window_samples

    def dropped_limit_rescaled_to(self, window_samples: int) -> int:
        """`Q-017`'s translation, done rather than asserted: the epoch's share, onto a window.

        This is how **350** is arrived at from **35**, and `tests/test_rejection.py` asserts that
        the stated `reference_max_dropped_samples` is exactly what this returns for 15,000 samples -
        so the two numbers in this constant cannot drift apart without a test saying so.
        """
        return int(round(self.epoch_dropped_share * window_samples))

    def dropped_limit_for(self, kind: Judged) -> int:
        """The dropped-sample limit of the kind of segment, as an absolute count.

        Not a function of the array's own length: `RF-14` applies the **absolute 350** the owner
        wrote, and says so rather than rescaling per window behind his sentence. The two readings
        differ by at most one sample - 349.98 against `sub-003`'s truncated 14,999 - and every one
        of the eighteen footings sits below half the limit on either.
        """
        if kind is Judged.EPOCH:
            return self.epoch_max_dropped_samples
        return self.reference_max_dropped_samples

    def rms_limit_uv_for(self, kind: Judged) -> float:
        """The same 100 µV for both, because a mean of squares does not grow with the window.

        The `kind` argument is here precisely because it changes nothing: the symmetry with
        `dropped_limit_for` is what makes the asymmetry between the two criteria readable, and a
        test asserts that this value is equal for both kinds while the other is not.
        """
        del kind
        return self.max_rms_uv

    def provenance_of(self, criterion: Criterion) -> str:
        """Where each number comes from, because they do not come from the same place (`RF-8`)."""
        if criterion is Criterion.DROPPED:
            return self.dropped_provenance
        return self.rms_provenance

    def declared(self) -> Mapping[str, str]:
        """The rule as text, for a report that has to say what it discarded things by."""
        return {
            "epoch_dropped_limit": (
                f"more than {self.epoch_max_dropped_samples} of {self.epoch_window_samples} samples"
            ),
            "reference_dropped_limit": (
                f"more than {self.reference_max_dropped_samples} of "
                f"{self.reference_window_samples} samples"
            ),
            "dropped_share": f"{100 * self.epoch_dropped_share:.1f}% of the window, both of them",
            "rms_limit_uv": f"above {self.max_rms_uv:g} uV, for both windows",
            "dropped_provenance": self.dropped_provenance,
            "rms_provenance": self.rms_provenance,
            "source": self.source,
        }

    def __str__(self) -> str:
        return (
            f"rejected above {self.epoch_max_dropped_samples} dropped samples of "
            f"{self.epoch_window_samples} for an epoch, above "
            f"{self.reference_max_dropped_samples} of {self.reference_window_samples} for a "
            f"reference window (the same {100 * self.epoch_dropped_share:.1f}%), or above "
            f"{self.max_rms_uv:g} uV RMS for either"
        )


REJECTION = RejectionRule(
    epoch_window_samples=1_500,
    epoch_max_dropped_samples=35,
    reference_window_samples=15_000,
    reference_max_dropped_samples=350,
    max_rms_uv=100.0,
    dropped_provenance=(
        "the referent's own per-trial threshold, max_dropped_samples_eeg: 35.0 at its stage 3, "
        "adopted by Q-007 for the reason Q-010 and Q-013 adopted theirs - the one candidate that "
        "arrived with a comparable C-1 figure arrived with its preprocessing published. Rescaled "
        "to 350 of 15,000 for the reference window by Q-017 (2026-12-23, option D), because a "
        "count is a sum and does grow with the window"
    ),
    rms_provenance=(
        "not the referent's: the reference pipeline has no voltage criterion at all. It is a "
        "conventional figure for filtered EEG, chosen with DS-003's distribution in sight - "
        "between 80 and 100 uV there are seven further epochs, so the threshold sits on a slope "
        "and not on a chasm. What it buys is the one thing a dropped-sample count cannot see: "
        "sub-005's epoch at position 1, 1,390.9 uV RMS with a peak of 14,887.6 uV, whose dropped "
        "count is 7. Transferred to the reference window unchanged by Q-017, because an RMS is a "
        "mean of squares and does not grow with the window"
    ),
    source=(
        "RF-6 and RF-14. Q-007, closed by the owner 2026-12-22 with option B: an epoch is "
        "rejected if more than 35 of its samples are dropped, or if its RMS over the 19 EEG "
        "channels exceeds 100 uV, applied identically to every condition - 13 trials of 1,260 on "
        "DS-003, spread 3, 2, 2, 2, 2, 2, 0 from the easiest difficulty band to the hardest in six "
        "participants. Q-017, closed by the owner 2026-12-23 with option D and option B's "
        "consequence: the reference window is judged on its own terms, 100 uV unchanged and 35 "
        "rescaled to 350 of 15,000, and a participant whose footing fails falls back to RF-10's "
        "floor rather than out of the set - zero of the eighteen footings fail, worst sub-004 at "
        "1.053% against 2.3% and loudest sub-005 at 50.57 uV against 100. These are not defaults "
        "and do not change without reopening Q-007 or Q-017"
    ),
)
"""The rule, in one place. Not a configuration: a decision, with the decision's name on it."""


def rms_uv(data: NDArray[np.float64]) -> float:
    """The RMS of a segment in microvolts, over all of its channels at once.

    **The expression `Q-007` was closed on, character for character** -
    `float(np.sqrt(np.mean(epoch.data.astype(np.float64) ** 2))) * 1e6`, from the command in
    `docs/logbook/2026-12/2026-12-13T2144-q-007-asymmetry-measured.md`. One figure over the
    nineteen channels together and not one per channel: `PRD-003`'s `RF-6` marks that as a reading
    of `Q-007`'s sentence rather than a restatement of it, pinned to the command that produced the
    13. Per channel is a different criterion with a different cost and nobody has measured it.

    The `* 1e6` is a volts-to-microvolts conversion and it is sound because `filtering.py` refuses
    to filter a channel whose declared unit is not volts - so every filtered segment's samples are
    in volts, and `RF-6`'s RMS is over the filtered signal.
    """
    return float(np.sqrt(np.mean(data.astype(np.float64) ** 2))) * 1e6


@dataclass(frozen=True, slots=True)
class Judgement:
    """One segment weighed against the rule, carrying both measurements and both limits.

    It says what it was judged *as* and against *which window's* limit, because a sample count
    means nothing without the window it is a count over. A judgement that merely said "rejected"
    would be the figure `Q-017` exists to prevent.
    """

    kind: Judged
    what: str
    participant: str
    band: str | None
    trial: int | None
    n_channels: int
    window_samples: int
    dropped_samples: int
    dropped_limit: int
    rms_measured_uv: float
    rms_limit_uv: float
    failed: tuple[Criterion, ...]
    rule: RejectionRule

    @property
    def rejected(self) -> bool:
        return bool(self.failed)

    @property
    def dropped_share(self) -> float:
        """What share of this window the dataset marked as lost, against its own length."""
        return self.dropped_samples / self.window_samples if self.window_samples else 0.0

    def failed_by(self, criterion: Criterion) -> bool:
        return criterion in self.failed

    def reasons(self) -> tuple[str, ...]:
        """Why it was rejected, each with the provenance of the number that rejected it."""
        said: list[str] = []
        for criterion in self.failed:
            if criterion is Criterion.DROPPED:
                said.append(
                    f"{self.dropped_samples} dropped samples of {self.window_samples} "
                    f"({100 * self.dropped_share:.2f}%) is more than the {self.dropped_limit} "
                    f"this rule allows {self.kind.as_phrase} - "
                    f"{self.rule.provenance_of(criterion)}"
                )
            else:
                said.append(
                    f"{self.rms_measured_uv:.1f} uV RMS over {self.n_channels} channels is above "
                    f"{self.rms_limit_uv:g} uV - {self.rule.provenance_of(criterion)}"
                )
        return tuple(said)

    def declared(self) -> Mapping[str, str]:
        """This verdict in words, for a report that has to say what it discarded and why."""
        return {
            "judged_as": str(self.kind),
            "what": self.what,
            "participant": self.participant,
            "band": (
                "none - a reference window carries no condition" if self.band is None else self.band
            ),
            "window_samples": str(self.window_samples),
            "dropped_samples": f"{self.dropped_samples} (limit {self.dropped_limit})",
            "rms_uv": f"{self.rms_measured_uv:.2f} (limit {self.rms_limit_uv:g})",
            "rejected": "yes" if self.rejected else "no",
            "failed": ", ".join(str(criterion) for criterion in self.failed) or "nothing",
        }

    def __str__(self) -> str:
        if not self.rejected:
            return (
                f"{self.what}: kept, {self.dropped_samples} dropped of {self.window_samples} "
                f"(limit {self.dropped_limit}), {self.rms_measured_uv:.1f} uV RMS "
                f"(limit {self.rms_limit_uv:g})"
            )
        return f"{self.what}: rejected - " + "; ".join(self.reasons())


@dataclass(frozen=True, slots=True)
class BandCount:
    """What one difficulty band lost, with its own denominator and each criterion apart.

    A **difficulty band** is `DS-003`'s `difficulty_range`, which is what `Epoch.band` holds -
    never a frequency band. `PRD-003` keeps the two words apart everywhere and so does this module.
    """

    band: str
    considered: int
    rejected: int
    by_dropped: int
    by_rms: int

    @property
    def kept(self) -> int:
        return self.considered - self.rejected

    @property
    def proportion(self) -> float:
        """Zero is a proportion, not an absence (`RF-8`, and the protocol's own rule)."""
        return self.rejected / self.considered if self.considered else 0.0

    def __str__(self) -> str:
        return (
            f"band {self.band}: {self.rejected} of {self.considered} rejected "
            f"({100 * self.proportion:.2f}%), {self.by_dropped} by dropped samples and "
            f"{self.by_rms} by RMS"
        )


@dataclass(frozen=True, slots=True)
class FootingVerdict:
    """The divisor, judged - and where the participant lands when it fails.

    `Q-017`'s own words, and the half of option B that survived: a participant whose reference
    window fails **falls back to `RF-10`'s floor - no per-participant normalisation, named per
    participant beside the figure - and is not excluded.** Exclusion was option C and the owner
    discarded it for `Q-007`'s own stated reason.
    """

    footing: Footing
    judgement: Judgement

    @property
    def participant(self) -> str:
        return self.footing.participant

    @property
    def failed(self) -> bool:
        return self.judgement.rejected

    @property
    def excluded(self) -> bool:
        """Always false, and a property rather than a comment so that it can be asserted.

        `Reference` has no `band` field for the same reason: the cheapest way to keep a decision is
        to make the alternative hard to represent and easy to assert.
        """
        return False

    @property
    def basis(self) -> str:
        """Which of `Q-012`'s two footings this participant's figures are over, named."""
        if self.failed:
            return (
                "RF-10's floor: no per-participant normalisation, because this participant's "
                "reference window fails RF-14"
            )
        return (
            f"the per-participant footing, the 60 s fixation window from "
            f"{self.footing.marker!r} (Q-012)"
        )

    def for_normalisation(self) -> Footing | None:
        """The footing a feature may be divided by, or `None` where the floor applies.

        `None` is not an absence of information: `basis` and `named` say which footing the
        participant is on and why, which is what `CA-11` asks a table to name per participant. A
        figure computed against a **failed** footing is what that criterion fails, so the named
        path hands back nothing to divide by.
        """
        return None if self.failed else self.footing

    def named(self) -> str:
        """The sentence that travels beside the figure, per participant."""
        return f"{self.participant}: {self.basis}"

    def declared(self) -> Mapping[str, str]:
        stated = dict(self.judgement.declared())
        stated.update(
            {
                "normalisation_basis": self.basis,
                "excluded": "no - Q-017 discarded exclusion (option C)",
                "named_per_participant": self.named(),
            }
        )
        return stated

    def __str__(self) -> str:
        return f"{self.judgement}\n  {self.named()}"


@dataclass(frozen=True, slots=True)
class RejectionReport:
    """The proportion rejected, per difficulty band, with everything `RF-8` says it must state.

    Four things, because each one is a way the figure could mislead: the proportion **per band**
    and not only the total; **zero as zero**; **which trial set** it is over, 70 with the tutorial
    items or 63 without (`PRD-002`'s `RF-4`); and **each criterion counted separately with its own
    provenance**, since the two numbers do not come from the same place.
    """

    participant: str
    per_band: tuple[BandCount, ...]
    judgements: tuple[Judgement, ...]
    tutorial_items: str
    footing: FootingVerdict
    rule: RejectionRule

    @property
    def considered(self) -> int:
        return len(self.judgements)

    @property
    def rejected(self) -> int:
        return sum(1 for judgement in self.judgements if judgement.rejected)

    @property
    def kept(self) -> int:
        return self.considered - self.rejected

    @property
    def proportion(self) -> float:
        return self.rejected / self.considered if self.considered else 0.0

    @property
    def by_dropped(self) -> int:
        return sum(1 for j in self.judgements if j.failed_by(Criterion.DROPPED))

    @property
    def by_rms(self) -> int:
        return sum(1 for j in self.judgements if j.failed_by(Criterion.RMS))

    @property
    def trial_set(self) -> str:
        """Which denominator this is over, named rather than assumed (`RF-8`, `CA-5`).

        The count is this run's own; the 70 and the 63 are `DS-003`'s per-participant figures under
        `PRD-002`'s `RF-4`, named because a proportion over 63 is a different denominator from a
        proportion over 70 and a reader cannot tell them apart from the percentage alone.
        """
        return (
            f"{self.considered} epochs of {self.participant}, tutorial items "
            f"{self.tutorial_items} - on DS-003 that is 70 trials per participant with them and "
            f"63 without (PRD-002's RF-4)"
        )

    def proportion_per_band(self) -> Mapping[str, float]:
        """Every band this run saw, each with a number. A band that lost nothing says `0.0`."""
        return {count.band: count.proportion for count in self.per_band}

    def rejected_judgements(self) -> tuple[Judgement, ...]:
        return tuple(judgement for judgement in self.judgements if judgement.rejected)

    def declared(self) -> Mapping[str, str]:
        """Everything that has to travel beside a figure computed on the survivors."""
        stated: dict[str, str] = {
            "participant": self.participant,
            "considered": str(self.considered),
            "rejected": str(self.rejected),
            "kept": str(self.kept),
            "proportion": f"{100 * self.proportion:.2f}%",
            "trial_set": self.trial_set,
            "by_dropped_samples": (
                f"{self.by_dropped} ({self.rule.provenance_of(Criterion.DROPPED)})"
            ),
            "by_rms": f"{self.by_rms} ({self.rule.provenance_of(Criterion.RMS)})",
            "rule": str(self.rule),
            "footing": self.footing.named(),
            "what_it_may_not_claim": (
                "zero over a threshold is not a quality certificate: an RMS is one number for a "
                "whole window and for all channels at once, so it cannot see a brief artefact or "
                "one bad channel diluted by the others. No participant is rejected by this rule, "
                "and no artefact is repaired by it"
            ),
        }
        for count in self.per_band:
            stated[f"band {count.band}"] = (
                f"{count.rejected} of {count.considered} ({100 * count.proportion:.2f}%), "
                f"{count.by_dropped} by dropped samples, {count.by_rms} by RMS"
            )
        return stated

    def __str__(self) -> str:
        lines = [
            f"{self.rejected} of {self.considered} epochs rejected "
            f"({100 * self.proportion:.2f}%) for {self.participant}: "
            f"{self.by_dropped} by dropped samples, {self.by_rms} by RMS",
            f"  over {self.trial_set}",
            *(f"  {count}" for count in self.per_band),
            f"  {self.footing.named()}",
        ]
        return "\n".join(lines)


@dataclass(frozen=True, slots=True)
class Survivor:
    """One epoch that passed, **and the count of what did not**, in the same object.

    This is how `RF-8`'s *"travels with"* is kept: there is no surviving epoch in this module's
    output that is not holding the report of the set it survived. Taking `survivor.epoch` out is of
    course possible - `numpy` takes no instructions from this file - but it is a thing somebody
    does on purpose, and the named path never hands over a set without its proportion.
    """

    epoch: Epoch
    screening: RejectionReport
    judgement: Judgement

    @property
    def band(self) -> str:
        return self.epoch.band

    def __str__(self) -> str:
        return (
            f"{self.epoch} (kept; {self.screening.rejected}/{self.screening.considered} rejected)"
        )


@dataclass(frozen=True, slots=True)
class Screened:
    """What one recording's epochs came to: who survived, who did not, and the count.

    There is deliberately **no attribute holding a bare tuple of surviving epochs.** That would be
    the convenient path, and the convenient path is where a proportion gets dropped on the floor -
    which is the whole of `RF-8` and the reason `validation-protocol.md` writes the reporting half
    of `Q-007` as a rule rather than as advice.
    """

    survivors: tuple[Survivor, ...]
    report: RejectionReport
    footing: FootingVerdict

    def __len__(self) -> int:
        return len(self.survivors)

    @property
    def rejected(self) -> tuple[Judgement, ...]:
        return self.report.rejected_judgements()

    def in_band(self, band: str) -> tuple[Survivor, ...]:
        return tuple(survivor for survivor in self.survivors if survivor.band == band)

    def __str__(self) -> str:
        return str(self.report)


def judge_epoch(epoch: Epoch) -> Judgement:
    """`RF-6`: one epoch against the rule, at the thresholds written for an epoch's window.

    The dropped-sample count is **`PRD-002`'s own** - `RF-6` of that PRD, the intersection of the
    dataset's annotations with the window, in samples - and is not recounted here. The RMS is
    computed on the filtered signal, over all of the epoch's channels together.
    """
    _judgeable(epoch.data, epoch.provenance.is_filtered, _what_it_is(epoch))
    return _judgement(
        kind=Judged.EPOCH,
        what=_what_it_is(epoch),
        participant=epoch.provenance.participant,
        band=epoch.band,
        trial=epoch.trial,
        data=epoch.data,
        dropped_samples=epoch.dropped.samples,
    )


def judge_reference(window: Reference | Footing) -> Judgement:
    """`RF-14`: the divisor, judged on its own terms, so it is not the quantity nobody looked at.

    The same 100 µV, because an RMS does not grow with the window; **350** dropped samples and not
    35, because a count does. The limit comes from `Judged.REFERENCE` and not from the array's
    length, so `sub-003`'s window - truncated to 14,999 samples by `RF-10` so that it shares none
    with a labelled trial - is judged by the same absolute figure as the other seventeen.
    """
    _judgeable(window.data, window.provenance.is_filtered, _what_it_is(window))
    return _judgement(
        kind=Judged.REFERENCE,
        what=_what_it_is(window),
        participant=window.provenance.participant,
        band=None,
        trial=None,
        data=window.data,
        dropped_samples=window.dropped.samples,
    )


def screen(epochs: Epochs, footing: Footing) -> Screened:
    """Every epoch of one recording judged, the footing with them, and the count that results.

    `RF-7`: this runs **before** anything is computed from a sample, so a rejected epoch never
    reaches a feature and the denominator of every later number is the surviving set, stated. It is
    not a filter over an output - nothing in this module estimates a spectrum, and a test asserts
    that it imports nothing from `spectra.py`.

    The footing is passed rather than taken out of `epochs` on the caller's behalf. That is
    `normalisation.py`'s rule and not politeness: `footing_of` refuses an `Epochs` precisely so
    that the caller writes `footing_of(epochs.reference)` and means it, and a convenience here
    would make the inadmissible path the easy one.
    """
    if footing.participant != epochs.provenance.participant:
        raise RejectionError(
            f"footing of {footing.participant} against epochs of {epochs.provenance.participant}",
            [
                "a footing judges the divisor of its own participant's features, so screening one "
                "participant's epochs against another's reference window would name the wrong "
                "participant in every figure that travels out of here (RF-14, RF-8)",
                f"pass footing_of(epochs.reference) for {epochs.provenance.participant}",
            ],
        )
    judgements = tuple(judge_epoch(epoch) for epoch in epochs.epochs)
    verdict = FootingVerdict(footing=footing, judgement=judge_reference(footing))
    report = RejectionReport(
        participant=epochs.provenance.participant,
        per_band=_per_band(judgements),
        judgements=judgements,
        tutorial_items=(
            "included" if any(epoch.is_tutorial for epoch in epochs.epochs) else "excluded"
        ),
        footing=verdict,
        rule=REJECTION,
    )
    survivors = tuple(
        Survivor(epoch=epoch, screening=report, judgement=judgement)
        for epoch, judgement in zip(epochs.epochs, judgements, strict=True)
        if not judgement.rejected
    )
    return Screened(survivors=survivors, report=report, footing=verdict)


def _judgement(
    *,
    kind: Judged,
    what: str,
    participant: str,
    band: str | None,
    trial: int | None,
    data: NDArray[np.float64],
    dropped_samples: int,
) -> Judgement:
    """The rule applied, with every number it was applied with kept on the verdict."""
    dropped_limit = REJECTION.dropped_limit_for(kind)
    rms_limit = REJECTION.rms_limit_uv_for(kind)
    measured = rms_uv(data)
    failed: list[Criterion] = []
    if dropped_samples > dropped_limit:
        failed.append(Criterion.DROPPED)
    if measured > rms_limit:
        failed.append(Criterion.RMS)
    return Judgement(
        kind=kind,
        what=what,
        participant=participant,
        band=band,
        trial=trial,
        n_channels=int(data.shape[0]),
        window_samples=int(data.shape[1]),
        dropped_samples=dropped_samples,
        dropped_limit=dropped_limit,
        rms_measured_uv=measured,
        rms_limit_uv=rms_limit,
        failed=tuple(failed),
        rule=REJECTION,
    )


def _per_band(judgements: Sequence[Judgement]) -> tuple[BandCount, ...]:
    """One row per difficulty band this run saw, in the bands' own order, zero included.

    The denominator is counted and never assumed, and a band that lost nothing still gets a row:
    *an absent caveat and a caveat of zero are indistinguishable to a reader.*
    """
    bands = sorted({judgement.band for judgement in judgements if judgement.band is not None})
    counted: list[BandCount] = []
    for band in bands:
        of_this_band = [judgement for judgement in judgements if judgement.band == band]
        counted.append(
            BandCount(
                band=band,
                considered=len(of_this_band),
                rejected=sum(1 for judgement in of_this_band if judgement.rejected),
                by_dropped=sum(
                    1 for judgement in of_this_band if judgement.failed_by(Criterion.DROPPED)
                ),
                by_rms=sum(1 for judgement in of_this_band if judgement.failed_by(Criterion.RMS)),
            )
        )
    return tuple(counted)


def _what_it_is(segment: Epoch | Reference | Footing) -> str:
    """Name what is being judged in the caller's terms, so a report can say what it discarded."""
    participant = segment.provenance.participant
    if isinstance(segment, Epoch):
        return f"trial {segment.trial} of {participant}, band {segment.band}"
    if isinstance(segment, Reference):
        return f"reference window of {participant} from {segment.marker!r}"
    return f"footing of {participant} from {segment.marker!r}"


def _judgeable(data: NDArray[np.float64], is_filtered: bool, source: str) -> None:
    """What the rule has no reading for, refused with every reason at once.

    Two of them, and both are `RF-6`'s own sentence rather than an invention of this module. The
    RMS is computed **on the filtered signal** - *"applying the same threshold to unfiltered samples
    would reject a different set and the 13 would not reproduce"* - and an array with no channel or
    no sample has no mean of squares at all. `RF-12`'s wider list of refusals, the declared filter
    that is not `RF-7`'s among them, is story `#122`'s and is not anticipated here.
    """
    problems: list[str] = []
    if data.ndim != 2:
        problems.append(
            f"the samples are {data.ndim}-dimensional and a segment is (channels, samples), so "
            "there is no RMS over channels to take"
        )
    else:
        if data.shape[0] < 1:
            problems.append("the segment holds no channel, so it has no RMS")
        if data.shape[1] < 1:
            problems.append("the segment holds no sample, so it has no RMS")
    if not is_filtered:
        problems.append(
            "the segment declares no filter, and RF-6's RMS is computed on the filtered signal: "
            "the 100 uV threshold was measured over RF-7's 2-40 Hz zero-phase band, and applying "
            "it to unfiltered samples would reject a different set, so the 13 of 1,260 would not "
            "reproduce"
        )
    if problems:
        raise RejectionError(source, problems)
