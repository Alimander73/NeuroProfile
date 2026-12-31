"""Where a figure came from, and what a table may not claim. Story `#122` of `PRD-003`.

Requirements `RF-11`, `RF-12` and `RF-13`; criteria `CA-8` and `RNF-7`, and the reporting halves of
`CA-5`, `CA-13` and `CA-14`. **The last story of epic `#116`**, and the one that is about everything
the other five produce: `#117` estimates a spectrum, `#118` rejects, `#119` integrates a band,
`#120` measures the attenuation and `#121` divides by the participant's own rest - and none of them
can say, from the object in hand, *which trial of which participant this is* or *what a reader may
not conclude from it*.

## Why provenance and caveats are one module and not two

Because a table that can be built without its caveats is a table somebody will build without them.
`RF-13`'s whole sentence is *these sentences travel with the figures, not with the documentation*,
and the cheapest way to keep that is for the only constructor of a reportable figure to be the one
that attaches both. The repository has paid twice for the other arrangement - `Q-014`'s option C
(the caveat beside the table) lost to option D (the caveat on the feature), and `Q-015`'s option A
lost to option E for being uncheckable over the output.

## The shape this story chose, and the reason

`RF-11` asks for ten things. Five of them were already on the objects `#119`, `#120` and `#121`
built - the band, the attenuation of that band at both edges with its phase, the normalisation
footing **with its value in that band**, the pair that reconstructs the referent's subtraction, and
the channel or region. Those are inherited whole from `Feature.declared()` and are **not spelled a
second way here**. The five that were missing - participant, trial index, difficulty band,
`istutorial` and the window bounds **in samples** - plus the dataset version from the manifest, live
on `windows.Epoch` and `windows.Provenance`, and the chain from an `Epoch` to a `Feature` runs
through `Spectrum`, which carries a `source` **sentence** and not a `Provenance`.

So there were two ways to close that gap, and this is the one taken:

**The reportable path takes a `rejection.Survivor`, and `Spectrum` gains nothing.** A `Survivor`
carries the `Epoch` whole, the `Judgement` that admitted it and the `RejectionReport` of the set it
survived, so every missing field of `RF-11` arrives with it, *including* the rejection criteria in
force, which would otherwise have been looked up. The alternative - a `Provenance` field on
`Spectrum` - was discarded on two counts: half of what is missing (`trial`, the difficulty band,
`istutorial`, the window bounds) is on the `Epoch` and **not** on `Provenance`, so a provenance
field would not have carried it; and a `Spectrum` is also estimated for a `Footing`, which has no
trial, no band and no label at all, so the field would have been empty on the divisor's side of
every ratio.

**What this costs, said out loud**: a caller holding only a `BandPowers` cannot build a reportable
figure, and `features_of` remains callable without one. That is deliberate and is this repository's
own arrangement, not a compromise - `normalisation.footing_of` and `features.footing_powers_of`
defend the **named** path rather than making the other one unrepresentable, which is what story
`#63` settled on 2026-12-22. What is defended here is that nothing comes out of *this* module
without its provenance and its caveats.

## `RF-12`'s six refusals, and where each one already lived

Two were already built and are **not duplicated**: *a footing that carries a condition*
(`features.footing_powers_of`, twice over - in this layer's words and again through
`validation.normalisation_violations`) and *an attenuation figure for a frequency not in
`MEASURED_RESPONSE`* (`attenuation.measured_at`). The other four are this module's:

1. **A declared filter that is not `RF-7`'s.** `#120` refuses `None` and a filter the response table
   was not measured on, which is `RF-5`'s own and narrower: a filter measured at the same edges but
   applied **single pass** passes that check and is not `RF-7`'s. Here the comparison is against
   `DS003_FILTER` itself, phase included.
2. **An epoch whose length is not the 1,500 samples `PRD-002` guarantees**, read from
   `REJECTION.epoch_window_samples` and never retyped.
3. **A frequency band outside `RF-2`**, as `RF-12`'s refusal and with its reason, at the lookup
   where a reader asks for one. `BANDS.band` already raises `BandError` underneath; two locks on
   the same door, like `CA-6`'s.
4. **A rejected epoch offered to the feature path** - the one that could not be asked before,
   because a `BandPowers` does not know whether the epoch behind it survived `Q-007`. A `Survivor`
   does.

And one that is `RF-11`'s rather than `RF-12`'s, refused in the same place for the same reason: a
**dataset version** that is blank. This layer opens no file and cannot look it up, and `RF-11`
says a feature that cannot say where it came from is not reportable.
"""

from __future__ import annotations

import enum
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from neuroprofile.signal.attenuation import BandAttenuation
from neuroprofile.signal.bands import BANDS, Scope, band_powers
from neuroprofile.signal.features import (
    Feature,
    Features,
    FloorFigure,
    FloorFigures,
    FootingPowers,
    Unit,
    features_of,
    floor_figures_of,
)
from neuroprofile.signal.filters import DS003_FILTER, FilterParameters
from neuroprofile.signal.rejection import (
    REJECTION,
    FootingVerdict,
    Judged,
    Judgement,
    RejectionReport,
    RejectionRule,
    Survivor,
)
from neuroprofile.signal.spectra import estimate_spectrum
from neuroprofile.signal.windows import SampleSpan

__all__ = [
    "NOT_EVIDENCE_ABOUT_THE_BRAIN",
    "ONLY_WITH_A_FOOTING",
    "REQUIRED_OF_EVERY_ROW",
    "RF_11_FIELDS",
    "RF_13_SUBJECTS",
    "Caveat",
    "Caveats",
    "FeatureTable",
    "Origin",
    "ProvenanceError",
    "ReportedFeature",
    "Subject",
    "checked",
    "feature_table_of",
    "floor_table_of",
    "origin_of",
]


RF_11_FIELDS: tuple[str, ...] = (
    "participant",
    "trial",
    "difficulty_band",
    "is_tutorial",
    "window_bounds_samples",
    "filter",
    "filter_phase",
    "attenuation_lower_edge",
    "attenuation_upper_edge",
    "normalisation_basis",
    "footing_power_v2",
    "rejection_criteria",
    "dataset_version",
)
"""`RF-11`'s list, as the keys a reported figure's declaration has to carry, in its own order.

Written as a constant so that *a feature missing a provenance field fails* is a property of the
**output** and not of a reviewer's attention: `feature_table_of` checks every row's declaration
against this tuple and refuses the whole table if one key is absent or empty. Twelve of the thirteen
are `RF-11`'s ten (the filter counts twice, because *with their phase* is a separate promise, and
the attenuation counts twice, because `RF-3` forbids one figure for a band), `dataset_version` among
them - the one of the ten that comes from the manifest and from nowhere this layer can reach. The
thirteenth, `footing_power_v2`, is the amendment of 2026-12-24: the footing's **value** in that band
rather than only which window it came from.

***Corrected 2026-12-29.*** This paragraph said **11** and then set `dataset_version` outside that
count, as if the manifest's field were not one of `RF-11`'s ten. It is the tenth of them, so those
11 keys rendered **nine** of the requirement's items and not ten. The tuple was right, `RF-11` was
right, and only the arithmetic between them was wrong - the same shape as `#124` on `RF-15` and
`#154` on `spectra.py`, three times in six days that a wrong sentence sat beside correct objects.
`test_the_prose_of_this_module_counts_the_same_as_its_tuple` now spells both numbers from
`len(RF_11_FIELDS)` rather than taking them on trust.

Six of the keys are spelled by other stories - `attenuation_lower_edge` and `attenuation_upper_edge`
by `#120`, `normalisation_basis` and `footing_power_v2` by `#121` - and are inherited rather than
re-spelled here, which is what `#121`'s hand-over note asked for.
"""


NOT_EVIDENCE_ABOUT_THE_BRAIN: tuple[str, ...] = ("delta", "highbeta")
"""The two bands `RF-13` names. **The owner's list, not this layer's reading of the measurement.**

This tuple is deliberately **not** derived from `BandAttenuation.is_clean`, and the difference is
the whole of a decision taken on 2026-12-27. Measured at all ten band edges by story `#120`, `alpha`
alone is clean at both of its own: `theta`'s lower edge is `delta`'s upper and loses 1.21 %, and
**`beta`'s upper edge loses 18.28 % at 30 Hz**. Deriving the list from the figures would therefore
name `beta` and `theta`, which is `Q-014`'s option C - *reopen the question and widen the
sentence* - and the owner was asked and took **option A**: `RF-13` stays as it is and `beta` is
not named in it (`docs/logbook/2026-12/2026-12-27T1605-beta-is-not-named-in-rf-13.md`, commit
`f7189a4`).

**No caveat is lost by that**, which is why option A could be taken rather than held: every band
carries its own measured pair on every figure under `RF-3`, zero written out as zero, so a `beta`
figure states its 18.28 % whether or not `RF-13` names the band. What the two named bands get here
is the **stronger** sentence - *not evidence about the brain on this signal* - and that sentence
is a claim about what a result may say, which is the owner's to make and not a measurement's.

One subtlety the caveat below carries, because the loose version is wrong: `RF-2`'s interval is half
open, so **`beta` does not integrate the 30 Hz bin at all** - it is `highbeta`'s first bin - and
`RF-3` states every band's caveat at its **nominal** edges, as `PRD-003` itself does for `delta` at
4 Hz. `beta`'s own highest bin is 29.5 Hz, which is not a band edge and is deliberately not in
`MEASURED_RESPONSE`.
"""


class Subject(enum.StrEnum):
    """What a caveat is about. One per sentence a table has to carry, and no sentence without one.

    The first four are `RF-13`'s own bullets, in the order issue `#122` writes them. The next three
    are `CA-14`'s - the asymmetry, the unit and the pair - which `RF-17` requires of *every reported
    figure* and which are therefore the table's business too. The last is `PRD-003` §8's bound,
    which is the one a reader is likeliest to breach by accident.
    """

    LABEL = "label"
    BANDS = "bands"
    NORMALISATION = "normalisation"
    REJECTION = "rejection"
    ESTIMATOR = "estimator"
    UNIT = "unit"
    PAIR = "pair"
    NOT_A_RESULT = "not-a-result"


ONLY_WITH_A_FOOTING: frozenset[str] = frozenset(
    {
        "feature",
        "feature_in_decibels",
        "footing_power_v2",
        "footing_segments",
        "reconstructed_difference_v2",
        "reconstructed_ratio",
        "reconstruction",
        "segment_asymmetry",
    }
)
"""The columns a reported row carries **only where there is a footing** (`RF-10`, `#185`, `#190`).

Eight: the figure, its decibel form, the footing's own band power, the footing's segment count, the
asymmetry between the two counts, and the three the reconstruction spells. A row on `RF-10`'s floor
carries none of them and carries **nothing else a normalised row does not** - measured against both
declarations by `test_only_with_a_footing_is_measured_against_both_shapes`, so the two cannot drift
apart without a named failure.

It exists because a file holds both kinds and a writer refuses a column it was not told about. The
header is the **union**, which is the normalised shape, so which participant sorts first stops
deciding whether the command writes at all.

**A declared list of all 65 columns was considered and rejected** (`#190`, 2026-12-31): it would be
a second source of truth for an order the code already fixes, one day after `#189` took such a list
out. Eight names the test measures is the smaller surface.
"""

REQUIRED_OF_EVERY_ROW: tuple[str, ...] = tuple(
    field for field in RF_11_FIELDS if field not in ONLY_WITH_A_FOOTING
)
"""`RF-11`'s fields required of **every row whatever its kind**, in `RF-11`'s own order.

Twelve of the thirteen, **derived** from the two constants above and not spelled a second time. The
thirteenth is `footing_power_v2`, which `RF-11` as amended 2026-12-31 requires *where there is a
footing*, and that half is enforced one layer up by `checked`, which both `feature_table_of` and
`floor_table_of` return through and which does know what a floor is.

This is the list the **file writer** is handed. `data/tables.py` is the layer that does not know
what a feature is, so it cannot be told about floors: what it can be told is what is true of every
row.
Handing it all thirteen made a floor table unwritable in either participant order - `TableError:
required but not a column: footing_power_v2` - with `RF-11`'s amendment one day old and honoured
everywhere except the place that refuses.
"""

RF_13_SUBJECTS: tuple[Subject, ...] = tuple(Subject)
"""Every subject a table carries; one missing is refused, which is `RF-13` over the output."""


class ProvenanceError(ValueError):
    """A figure that could not say where it came from, or a table that could not say what it is not.

    `.problems` like `SpectrumError`, `RejectionError`, `MontageError`, `AttenuationError` and
    `FeatureError`, and for the same reason: every reason at once, so that a caller fixing one does
    not discover the next on the following run.
    """

    def __init__(self, source: str, problems: Sequence[str]) -> None:
        self.source = source
        self.problems = tuple(problems)
        super().__init__(f"{source}: " + "; ".join(problems))


@dataclass(frozen=True, slots=True)
class Origin:
    """The half of `RF-11` that lives on the epoch, carried once per epoch and read per figure.

    Everything here comes off a `rejection.Survivor` and nothing is passed in: the participant, the
    trial, the difficulty band and `istutorial` are the `Epoch`'s own fields, the window bounds are
    its `SampleSpan`, the filter and the dataset version are its `Provenance`, and the rejection
    criteria in force are the `RejectionRule` the survivor was judged by. A caller choosing any of
    them would be a caller writing provenance, which is the thing `CLAUDE.md` calls invented.
    """

    participant: str
    trial: int
    difficulty_band: str
    is_tutorial: bool
    block: str
    window: SampleSpan
    dataset: str
    dataset_version: str
    recording: str
    trials_source: str
    sampling_frequency_hz: float
    channel_names: tuple[str, ...]
    filter_parameters: FilterParameters
    judgement: Judgement
    screening: RejectionReport
    source: str

    @property
    def rule(self) -> RejectionRule:
        """`RF-11`'s *rejection criteria in force*, which are the rule this epoch was judged by."""
        return self.screening.rule

    @property
    def bounds(self) -> str:
        """The window **in samples**: the unit `RF-11` asks for, and the one that is exact."""
        return f"[{self.window.start}, {self.window.stop}) = {self.window.n_samples} samples"

    def declared(self) -> Mapping[str, str]:
        """Where this epoch came from, in words, for a row that has to say more than a number.

        The keys here are chosen not to collide with the ones `Feature.declared()` already
        spells - there is no `band`, no `unit`, no `source` and no `phase` among them, because those
        belong to `#119`, `#120` and `#121` and a second spelling of a key is a second answer to the
        same question.
        """
        return {
            "participant": self.participant,
            "trial": str(self.trial),
            "difficulty_band": (
                f"{self.difficulty_band} (difficulty_range, DS-003's own column; Q-002's label)"
            ),
            "is_tutorial": "yes" if self.is_tutorial else "no",
            "block": self.block,
            "window_bounds_samples": self.bounds,
            "window_realised_s": (
                f"[{self.window.realised_start_s:.6f}, {self.window.realised_end_s:.6f}) s "
                f"at {self.window.sampling_frequency_hz:g} Hz"
            ),
            "window_requested_s": (
                f"[{self.window.requested_start_s:.6f}, {self.window.requested_end_s:.6f}) s, "
                f"drift {self.window.drift_s:+.6f} s"
            ),
            "dataset": self.dataset,
            "dataset_version": self.dataset_version,
            "recording": self.recording,
            "trials_source": self.trials_source,
            "sampling_frequency": f"{self.sampling_frequency_hz:g} Hz",
            "channels_recorded": str(len(self.channel_names)),
            # RF-11 asks for the filter parameters *with their phase*, so the phase is a key of its
            # own as well as part of the sentence: a reader checking one promise checks one key.
            "filter": str(self.filter_parameters),
            "filter_phase": str(self.filter_parameters.phase),
            "filter_source": self.filter_parameters.source,
            "rejection_criteria": str(self.rule),
            "rejection_verdict": str(self.judgement),
            "rejection_trial_set": self.screening.trial_set,
            "origin": self.source,
        }

    def __str__(self) -> str:
        return (
            f"trial {self.trial} of {self.participant}, difficulty band {self.difficulty_band}, "
            f"{'tutorial' if self.is_tutorial else 'not tutorial'}, {self.bounds}, "
            f"{self.dataset} {self.dataset_version}"
        )


@dataclass(frozen=True, slots=True)
class Caveat:
    """One sentence a table may not be read without, and the decision that put it there.

    `decided_by` is the caveat's own provenance. A sentence in a report whose source nobody can
    name is the same defect as a number whose command nobody can name, and this repository treats
    the two the same way.
    """

    subject: Subject
    sentence: str
    decided_by: str

    def stated(self) -> str:
        return f"{self.sentence} [{self.decided_by}]"

    def __str__(self) -> str:
        return self.stated()


@dataclass(frozen=True, slots=True)
class Caveats:
    """What a table may not claim, as an object rather than as a paragraph somebody remembers.

    `RF-13`: *these sentences travel with the figures, not with the documentation.* The check that
    makes that more than a wish is `missing()`, which `feature_table_of` consults before it hands
    anything back - a caveat present in the logbook and absent from here fails before a reader ever
    sees a figure.
    """

    items: tuple[Caveat, ...]

    @property
    def subjects(self) -> tuple[Subject, ...]:
        return tuple(caveat.subject for caveat in self.items)

    def of(self, subject: Subject) -> Caveat:
        for caveat in self.items:
            if caveat.subject is subject:
                return caveat
        raise ProvenanceError(
            "caveats",
            (
                f"this table carries no caveat about {subject}, and RF-13 asks that every table "
                f"carry what it may not claim. Present: "
                f"{', '.join(str(s) for s in self.subjects) or 'nothing'}",
            ),
        )

    def missing(self) -> tuple[Subject, ...]:
        """Which of `RF_13_SUBJECTS` this set does not cover, in the subjects' own order."""
        present = set(self.subjects)
        return tuple(subject for subject in RF_13_SUBJECTS if subject not in present)

    def declared(self) -> Mapping[str, str]:
        return {f"caveat {caveat.subject}": caveat.stated() for caveat in self.items}

    def __str__(self) -> str:
        return "\n".join(f"- {caveat.subject}: {caveat.stated()}" for caveat in self.items)


@dataclass(frozen=True, slots=True)
class ReportedFeature:
    """One feature that can say where it came from and what it may not claim. `RF-11` and `RF-13`.

    There is deliberately **no** constructor here that takes a bare `Feature`: the only path to one
    of these is `feature_table_of`, which builds the figures from the epoch it was handed, so the
    provenance on a row cannot be about a different epoch than the figure on it. The same shape as
    `FootingPowers`, and for the same reason.
    """

    feature: Feature | FloorFigure
    origin: Origin
    caveats: Caveats

    @property
    def band(self) -> str:
        return self.feature.band.name

    @property
    def where(self) -> str:
        return self.feature.where

    @property
    def attenuation(self) -> BandAttenuation:
        return self.feature.attenuation

    def declared(self) -> Mapping[str, str]:
        """`RF-11`'s whole list, in one mapping, and `RF-13`'s sentences beside it.

        `Feature.declared()` is merged **whole and first**, so `#119`'s band, `#120`'s attenuation
        pair and `#121`'s operator, pair, basis and asymmetry arrive in their own spelling. What is
        added is this story's half of `RF-11` and the caveats.
        """
        stated = dict(self.feature.declared())
        stated.update(self.origin.declared())
        stated.update(self.caveats.declared())
        return stated

    @property
    def on_the_floor(self) -> bool:
        """Whether this row is one of `RF-10`'s floor, which decides what `RF-11` may ask of it."""
        return isinstance(self.feature, FloorFigure)

    def missing(self) -> tuple[str, ...]:
        """Which of `RF_11_FIELDS` this row cannot state. Empty, or it is not reportable.

        `footing_power_v2` is required **where there is a footing** (`RF-11`, amended 2026-12-31
        with `RF-10`): on the floor there is none, and `normalisation_basis` - which this list also
        requires, of every row - carries the reason in its place. Every other field is asked of a
        floor row exactly as of any other, because the floor costs a divisor and not a provenance.
        """
        stated = self.declared()
        wanted = tuple(
            field
            for field in RF_11_FIELDS
            if not (self.on_the_floor and field == "footing_power_v2")
        )
        return tuple(field for field in wanted if not str(stated.get(field, "")).strip())

    def __str__(self) -> str:
        return f"{self.feature}\n  from {self.origin}"


@dataclass(frozen=True, slots=True)
class FeatureTable:
    """One surviving epoch's 120 reported features: every figure with its origin and its caveats.

    `rows` is the table. `features` and `origin` are what built it, kept so that nothing here is a
    copy of a number computed elsewhere, and `caveats` is the same object on every row.
    """

    rows: tuple[ReportedFeature, ...]
    features: Features | FloorFigures
    origin: Origin
    caveats: Caveats
    source: str

    @property
    def n_rows(self) -> int:
        return len(self.rows)

    @property
    def per_channel(self) -> tuple[ReportedFeature, ...]:
        return tuple(row for row in self.rows if row.feature.scope is Scope.CHANNEL)

    @property
    def per_region(self) -> tuple[ReportedFeature, ...]:
        return tuple(row for row in self.rows if row.feature.scope is Scope.REGION)

    @property
    def on_the_floor(self) -> bool:
        """Whether this is a floor table: every row of one, or none (`RF-10`, `#185`)."""
        return isinstance(self.features, FloorFigures)

    @property
    def unit(self) -> Unit | None:
        """The unit every figure in this table is in, named rather than assumed (`CA-14`).

        `None` on `RF-10`'s floor, where there is no figure to have a unit - the rows carry the
        epoch's band power in `V**2` and say so in their own declaration. `None` rather than a
        string, so that a caller printing a unit has to decide what to print and cannot inherit a
        ratio's unit for a number that is not a ratio.
        """
        return None if isinstance(self.features, FloorFigures) else self.features.operator.unit

    def of_channel(self, channel: str, band: str) -> ReportedFeature:
        """One channel's reported figure in one band. A sixth band is `RF-12`'s own refusal."""
        self._known(band)
        wanted = self.features.of_channel(channel, band)
        return self._row_of(wanted)

    def of_region(self, region: str, band: str) -> ReportedFeature:
        """One region's reported figure in one band, over the same region of the same rest."""
        self._known(band)
        wanted = self.features.of_region(region, band)
        return self._row_of(wanted)

    def _known(self, band: str) -> None:
        """`RF-12`'s third refusal, with its reason, at the place a reader asks for a band.

        `BANDS.band` raises `BandError` underneath with `Q-014`'s name in it, which is `#119`'s own
        and is kept. What this adds is the refusal in
        `RF-12`'s terms - *it refuses, with the reason, rather than guessing* - at the boundary
        where a report is read, because a reader asking for `gamma` gets a sentence about what is
        computable here rather than a `KeyError`.
        """
        if band not in BANDS.names:
            raise ProvenanceError(
                self.source,
                (
                    f"{band!r} is not one of RF-2's five bands ({', '.join(BANDS.names)}), so "
                    f"there is no figure of it in this table and none can be computed by the named "
                    f"path. Computing a band the referent does not define is a new question and "
                    f"not this one biting harder (Q-014, option D, 2026-12-22; CA-3)",
                ),
            )

    def _row_of(self, feature: Feature | FloorFigure) -> ReportedFeature:
        for row in self.rows:
            if row.feature is feature:
                return row
        raise ProvenanceError(  # pragma: no cover - unreachable while every feature yields a row
            self.source, ("a feature exists for which no reported row was built",)
        )

    def declared(self) -> Mapping[str, str]:
        """What this table is, for a report that has to state its own limits beside its numbers."""
        stated = dict(self.features.declared())
        stated.update(self.origin.declared())
        stated.update(
            {
                "rows": str(self.n_rows),
                "provenance_fields": ", ".join(RF_11_FIELDS),
                "table_unit": str(self.unit)
                if self.unit is not None
                else (
                    "none: RF-10's floor, where there is no ratio to have a unit - every number "
                    "on these rows is the epoch's own band power in V**2"
                ),
                "table_source": self.source,
            }
        )
        stated.update(self.caveats.declared())
        return stated

    def __str__(self) -> str:
        return (
            f"{self.n_rows} reported features of {self.origin}, in "
            f"{self.unit if self.unit is not None else 'no unit (RF-10 floor)'}, over "
            f"{self.features.basis}\n{self.caveats}"
        )


def origin_of(survivor: Survivor) -> Origin:
    """`RF-11`'s epoch-side half, off the survivor and off nothing a caller chose.

    It is public because a report about a set of epochs wants one of these without wanting the 120
    figures, and because everything in it is readable from the survivor anyway: what the function
    adds is that the reading is written once.
    """
    epoch = survivor.epoch
    provenance = epoch.provenance
    _reportable(survivor, f"trial {epoch.trial} of {provenance.participant}")
    assert provenance.filter_parameters is not None  # refused above; narrows the type for mypy
    return Origin(
        participant=provenance.participant,
        trial=epoch.trial,
        difficulty_band=epoch.band,
        is_tutorial=epoch.is_tutorial,
        block=epoch.block,
        window=epoch.span,
        dataset=provenance.dataset,
        dataset_version=provenance.dataset_version,
        recording=provenance.recording,
        trials_source=provenance.trials_source,
        sampling_frequency_hz=provenance.sampling_frequency_hz,
        channel_names=tuple(provenance.channel_names),
        filter_parameters=provenance.filter_parameters,
        judgement=survivor.judgement,
        screening=survivor.screening,
        source=(
            f"RF-11, from the Survivor that rejection.screen returned: {epoch}. The dataset "
            f"version is the manifest's and arrives as data - this layer opens no file (RNF-1)"
        ),
    )


def feature_table_of(survivor: Survivor, footing: FootingPowers) -> FeatureTable:
    """One surviving epoch's reported features: the only path to a figure that can be reported.

    What a caller passes is a `Survivor` - the epoch **and** the verdict that admitted it and the
    report of the set it survived - and the participant's own rest from `footing_powers_of`. What it
    does not pass is a spectrum, a band, an edge, an attenuation, a filter, an operator, a unit or a
    divisor: the figures are computed here from the epoch in hand, which is what makes the
    provenance on a row a statement about *that* epoch rather than about whatever the caller
    believed.

    Refuses before it computes anything, in `RF-12`'s own terms and with every reason at once. After
    it computes, it refuses again: a row that cannot state one of `RF_11_FIELDS` and a table that
    does not carry one of `RF_13_SUBJECTS` are both refused rather than handed over looking
    complete when they are not.
    """
    origin = origin_of(survivor)
    source = (
        f"the reported features of trial {origin.trial} of {origin.participant}, "
        f"difficulty band {origin.difficulty_band}"
    )

    features = features_of(band_powers(estimate_spectrum(survivor.epoch)), footing)
    caveats = _caveats(features, origin)
    rows = tuple(
        ReportedFeature(feature=feature, origin=origin, caveats=caveats)
        for feature in (*features.per_channel, *features.per_region)
    )
    return checked(
        FeatureTable(rows=rows, features=features, origin=origin, caveats=caveats, source=source)
    )


def floor_table_of(survivor: Survivor, verdict: FootingVerdict) -> FeatureTable:
    """One surviving epoch's reported figures on `RF-10`'s floor: every figure, and no ratio.

    The sibling of `feature_table_of`, for the participant whose reference window fails `RF-14`.
    `Q-017` decided on 2026-12-23 that such a participant **falls to the floor and is not
    excluded**, `PRD-003` carried that twice, and until 2026-12-31 the pipeline did neither: the
    refusal `footing_powers_of` is right to raise escaped into the command and ended the run for
    all eighteen. `#185` found it; the owner decided option C - the rows are here, and the derived
    columns are absent.

    Same refusals before it computes as `feature_table_of`: a rejected epoch, a verdict about some
    other epoch, a table that cannot state `RF-13`, a row that cannot state `RF-11` less the one
    field that needs a footing. What it adds is `floor_figures_of`'s own refusal of a verdict that
    **passed**, so the two paths cannot be taken for each other.
    """
    origin = origin_of(survivor)
    source = (
        f"the reported figures of trial {origin.trial} of {origin.participant}, "
        f"difficulty band {origin.difficulty_band}, on RF-10's floor"
    )

    figures = floor_figures_of(band_powers(estimate_spectrum(survivor.epoch)), verdict)
    caveats = _caveats(figures, origin)
    rows = tuple(
        ReportedFeature(feature=figure, origin=origin, caveats=caveats)
        for figure in (*figures.per_channel, *figures.per_region)
    )
    return checked(
        FeatureTable(rows=rows, features=figures, origin=origin, caveats=caveats, source=source)
    )


def _reportable(survivor: Survivor, source: str) -> None:
    """`RF-12`'s four refusals that nothing before this story could ask, and `RF-11`'s one.

    Every one of them is a thing a caller can actually hand over - a `Survivor` is a frozen
    dataclass and `numpy` takes no instructions from this file - which is the test `#121`'s note
    asked for: a branch no input can reach is a worse thing than no branch.
    """
    epoch = survivor.epoch
    judgement = survivor.judgement
    problems: list[str] = []

    # RF-12, the refusal that needed this story: a BandPowers does not know whether the epoch
    # behind it survived Q-007, and a Survivor does. RF-7 is that a rejected epoch never reaches a
    # feature; this is where that stops being an order of operations and becomes a refusal.
    if judgement.rejected:
        problems.append(
            "this epoch was rejected and a rejected epoch never reaches a feature (RF-7, RF-12): "
            + "; ".join(judgement.reasons())
        )
    # A judgement of some other epoch would make "not rejected" a claim about something else, so the
    # verdict is checked to be this epoch's. screen builds the pair together and cannot break this;
    # a Survivor assembled by hand can.
    if (
        judgement.kind is not Judged.EPOCH
        or judgement.participant != epoch.provenance.participant
        or judgement.trial != epoch.trial
    ):
        problems.append(
            f"the verdict carried beside this epoch is {judgement.what!r}, judged as "
            f"{judgement.kind}, and this epoch is trial {epoch.trial} of "
            f"{epoch.provenance.participant}, so 'not rejected' here is a statement about a "
            "different window (RF-12, RF-7)"
        )
    # RF-12: an epoch whose length is not the 1,500 samples PRD-002 guarantees. The number is read
    # from REJECTION and never retyped - tests/test_rejection.py asserts over this repository's own
    # source that none of the rule's figures is written a second time.
    if epoch.n_samples != REJECTION.epoch_window_samples:
        problems.append(
            f"this epoch holds {epoch.n_samples} samples and PRD-002 guarantees "
            f"{REJECTION.epoch_window_samples}, so its window is not the one every figure of this "
            "layer is comparable across, and its dropped-sample limit was set for that length "
            "(RF-12, and Q-017's own lesson: a count is a sum and does grow with the window)"
        )
    # RF-12: samples whose declared filter is not RF-7's. #120 refuses None and a filter the
    # response table was not measured on, which is RF-5's and narrower: the same edges applied
    # single pass are measured, pass that check and are not RF-7's filter.
    declared_filter = epoch.provenance.filter_parameters
    if declared_filter is None:
        problems.append(
            "these samples declare no filter at all, so there is no measured attenuation to carry "
            "and RF-5's derivation has nothing to derive from (RF-12). None means unfiltered here "
            "and not unknown"
        )
    elif declared_filter != DS003_FILTER:
        problems.append(
            f"these samples declare {declared_filter} and RF-7's filter is {DS003_FILTER}, so a "
            "figure from them is not comparable with the published 0.269 and its band's "
            "attenuation is not the measured response this layer carries. The phase is part of "
            "the comparison: the same edges applied single pass are a different response, 1.25% "
            "surviving at 1 Hz against 0.02% zero-phase (RF-12, RF-7's declared equals applied)"
        )
    # RF-11: the dataset version comes from the manifest and this layer opens no file (RNF-1), so a
    # blank one cannot be repaired here and a feature that cannot say where it came from is not
    # reportable.
    if not epoch.provenance.dataset_version.strip():
        problems.append(
            "this epoch declares no dataset version, and RF-11 asks for the version from the "
            "manifest. This layer opens no file (RNF-1), so it cannot be looked up here, and a "
            "feature that cannot say where it came from is not reportable under CLAUDE.md's "
            "nothing is invented"
        )
    if problems:
        raise ProvenanceError(source, problems)


def checked(table: FeatureTable) -> FeatureTable:
    """A row that cannot state `RF-11`, or a table that cannot state `RF-13`, is not handed over.

    **Every row is checked, not the first one.** The epoch-side half of the provenance is the same
    object on all 120, but the attenuation pair and the footing's value in the band are per figure,
    and those are exactly the two `RF-3` and `RF-17`'s amendment exist to keep. Checking one row
    would be checking the half that cannot vary.

    It is **public**, and that is the point: `feature_table_of` returns what this function passed,
    so a table assembled any other way can be held to the same two requirements rather than looking
    complete because nothing asked it.
    """
    problems: list[str] = []
    absent = table.caveats.missing()
    if absent:
        problems.append(
            f"this table carries no caveat about {', '.join(str(s) for s in absent)}, and RF-13 "
            "asks that every table carry what it may not claim - with the sentences travelling "
            "with the figures and not with the documentation"
        )
    # Grouped by which fields are missing rather than listed per row: 120 rows missing the same
    # field is one defect, and a refusal that prints it 120 times is a refusal nobody reads.
    incomplete: dict[tuple[str, ...], list[str]] = {}
    for row in table.rows:
        absent_fields = row.missing()
        if absent_fields:
            where = f"{row.band} of {row.feature.scope} {row.where}"
            incomplete.setdefault(absent_fields, []).append(where)
    for fields, wheres in incomplete.items():
        problems.append(
            f"{len(wheres)} of this table's {len(table.rows)} figures cannot state "
            f"{', '.join(fields)}, which RF-11 requires - the first is {wheres[0]}. A feature that "
            "cannot say where it came from is not reportable under CLAUDE.md's nothing is invented"
        )
    if problems:
        raise ProvenanceError(table.source, problems)
    return table


def _caveats(features: Features | FloorFigures, origin: Origin) -> Caveats:
    """`RF-13`'s sentences, with every number in them derived from the table they travel with.

    Either kind of figure set. Four of the eight sentences are the same either way, because they
    come from the epoch, the bands and the screening report - the floor changes the divisor, not
    what the label is or which bands were computed. The other four are about the ratio and the pair,
    and on `RF-10`'s floor there is neither, so they say that instead of saying nothing.

    `#121`'s hand-over note asked for this in so many words, and it had the measurement behind it:
    a `59` written into a module instead of read off the spectra would have been the wrong caveat on
    `sub-003`, whose reference window `PRD-002`'s `RF-10` truncates to 14,999 samples and which
    averages **58** segments - 8,220 of the real copy's 149,640 features. So nothing here is a
    literal: the segment counts come from the two spectra, the attenuation figures from the bands'
    own measured pairs, the rejection proportions from the report, and the operator's own sentence
    from the operator.
    """
    attenuations = features.powers.attenuations
    named = tuple(
        attenuations[band] for band in NOT_EVIDENCE_ABOUT_THE_BRAIN if band in attenuations
    )
    report = origin.screening
    floor = isinstance(features, FloorFigures)

    if isinstance(features, FloorFigures):
        normalisation = (
            f"these figures are **not** normalised per participant - {features.basis} - so they "
            f"are the epoch's own band power in V**2 and nothing has divided out this "
            f"participant's scale. A figure on RF-10's floor is NOT comparable with one against a "
            f"footing, and the rows are here rather than excluded because Q-017 discarded "
            f"exclusion on 2026-12-23: what is absent is one derived column, not the participant"
        )
        estimator = (
            "one spectrum and not two, so RF-17's 5-against-59 segment asymmetry does not arise "
            "for these rows: there is no footing spectrum to be asymmetric with"
        )
        unit_said = (
            "every number on these rows is the epoch's own band power in V**2. There is no figure "
            "in RF-17's units here and none in decibels, because the operator is a ratio and this "
            "participant has no divisor (RF-10, amended 2026-12-31 closing #185)"
        )
        pair_said = (
            "one of the two band powers only (epoch_power_v2), so the referent's cur - base is "
            "NOT reconstructible for these rows and no comparison with the published 0.269 can be "
            "made from them. The floor costs the pair as well as the ratio"
        )
    else:
        operator = features.operator
        normalisation = (
            f"these figures are normalised per participant - {features.basis} - and that "
            f"changes nothing about what the label is: " + operator.declared()["label"]
        )
        estimator = features.segments.stated()
        unit_said = (
            f"every figure in this table is in {operator.unit}. "
            + operator.declared()["decibels"]
            + ", and this table does not use it"
        )
        pair_said = (
            "every row carries both band powers in V**2 (epoch_power_v2 and "
            "footing_power_v2), so the referent's cur - base is reconstructible exactly - "
            "and the figure in this table is not that difference. A table comparing a "
            "result with the published 0.269 is comparing the reconstruction and says so; "
            "each row states that in its own terms"
        )

    return Caveats(
        items=(
            Caveat(
                subject=Subject.LABEL,
                sentence=(
                    f"the label of every row here is difficulty_range - the nominal difficulty of "
                    f"the arithmetic item, the range of its operands, {origin.difficulty_band} for "
                    f"this epoch - and never experienced load. A result on this label is a result "
                    f"about what the item printed, not about what the participant felt, and the "
                    f"construct this project chose (cognitive load relative to the individual's "
                    f"own capacity) is the second level of Q-002 and waits for a dataset carrying "
                    f"a label of that kind"
                ),
                decided_by="Q-002, closed 2026-12-09, in two levels; RF-13",
            ),
            Caveat(
                subject=Subject.BANDS,
                sentence=(
                    "no result on "
                    + " or ".join(NOT_EVIDENCE_ABOUT_THE_BRAIN)
                    + " is evidence about the brain on this signal: the filter is 2-40 Hz, so "
                    + "; ".join(
                        f"{pair.band} loses {pair.lower.power_attenuated:.2%} at "
                        f"{pair.lower.frequency_hz:g} Hz and "
                        f"{pair.upper.power_attenuated:.2%} at {pair.upper.frequency_hz:g} Hz"
                        for pair in named
                    )
                    + ". Every other band carries its own measured pair on every figure under "
                    "RF-3, zero written out as zero, so an unnamed band is not an uncaveated one - "
                    "and the two named here are the owner's list rather than this layer's reading "
                    "of the measurement, which would also have named beta and theta. The figures "
                    "are stated at each band's nominal edges, and RF-2's interval is half open"
                ),
                decided_by=(
                    "Q-014, option D, 2026-12-22, kept as it stands by the owner's option A of "
                    "2026-12-27; RF-13, with RF-3's figures measured by story #61 and #120"
                ),
            ),
            Caveat(
                subject=Subject.NORMALISATION,
                sentence=normalisation,
                decided_by=(
                    "Q-012, closed 2026-12-11; RF-9, RF-10 and RF-13"
                    + (", with RF-10's amendment of 2026-12-31 closing #185" if floor else "")
                ),
            ),
            Caveat(
                subject=Subject.REJECTION,
                sentence=(
                    "whatever is computed on these rows is computed on the survivors of Q-007's "
                    "rule, and the proportion rejected travels per difficulty band and never only "
                    "as a total: "
                    + "; ".join(
                        f"{count.band} {count.rejected} of {count.considered} "
                        f"({100 * count.proportion:.2f}%), {count.by_dropped} by dropped samples "
                        f"and {count.by_rms} by RMS"
                        for count in report.per_band
                    )
                    + f". Over {report.trial_set}. The criteria do not come from the same place: "
                    f"{report.declared()['by_dropped_samples']}, {report.declared()['by_rms']}. "
                    + report.declared()["what_it_may_not_claim"]
                ),
                decided_by=(
                    "Q-007, option B, 2026-12-22, with Q-017's translation of it to the reference "
                    "window, 2026-12-23; RF-8, RF-13 and validation-protocol.md's What a rejection "
                    "obliges"
                ),
            ),
            Caveat(
                subject=Subject.ESTIMATOR,
                sentence=estimator,
                decided_by="RF-15 and RF-17; CA-14's fifth failure",
            ),
            Caveat(
                subject=Subject.UNIT,
                sentence=unit_said,
                decided_by="RF-17; CA-14's fourth failure",
            ),
            Caveat(
                subject=Subject.PAIR,
                sentence=pair_said,
                decided_by="RF-11 as amended 2026-12-24 with RF-17; CA-14's second failure",
            ),
            Caveat(
                subject=Subject.NOT_A_RESULT,
                sentence=(
                    "this is a table of features and not a result: there is no split, no model, no "
                    "metric and no interval in it. A claim needs C-1's group holdout, a baseline "
                    "(Q-004, open) and a way of expressing uncertainty (Q-005, open), and the "
                    "moment any of these figures feeds a classifier Q-005 blocks that work and "
                    "Q-004 blocks interpreting its result. A median of a column here is not a test"
                ),
                decided_by="PRD-003 section 8's bound; Q-004 and Q-005, both open",
            ),
        )
    )
