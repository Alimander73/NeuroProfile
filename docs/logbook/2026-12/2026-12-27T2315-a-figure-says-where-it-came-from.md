---
date: 2026-12-27
type: milestone
refs: [PRD-003, RF-11, RF-12, RF-13, RF-3, RF-5, RF-7, RF-8, RF-17, CA-5, CA-8, CA-13, CA-14, RNF-6, RNF-7, Q-002, Q-007, Q-012, Q-014, Q-017, DS-003]
---

# A figure says where it came from, and a table says what it may not claim

Story [`#122`](https://github.com/Alimander73/NeuroProfile/issues/122), the **last** of epic
[`#116`](https://github.com/Alimander73/NeuroProfile/issues/116). `RF-11`'s provenance, `RF-12`'s
refusals and `RF-13`'s caveats are
[`src/neuroprofile/signal/provenance.py`](../../../src/neuroprofile/signal/provenance.py), and with
it **every requirement of `PRD-003` has code**. Both owner-only criteria were already met — `CA-10`
on 2026-12-24, `CA-9` on 2026-12-27 — so what is left of the epic is
[`workflow.md`](../../process/workflow.md)'s step 8, the closure, which is not an agent's.

**Run against the real copy the same day: 149,640 reported features, none missing a provenance
field, all 13 rejected epochs refused, 0 tables missing a caveat.** The program and its unedited
output are below.

## Why provenance and caveats are one module

Because a table that can be built without its caveats is a table somebody will build without them.
`RF-13`'s own sentence is *these sentences travel with the figures, not with the documentation*, and
the cheapest way to keep that is for the only constructor of a reportable figure to be the one that
attaches both. The repository has paid twice for the other arrangement: `Q-014`'s option C — the
caveat beside the table — lost to option D, and `Q-015`'s option A lost to option E for being
uncheckable over the output.

## The shape decision, and the alternative it was taken against

`RF-11` asks for ten things and **five were already on the objects `#119`, `#120` and `#121` built**:
the band, the attenuation of that band at both edges with its phase, the normalisation footing with
its **value** in that band, the pair that reconstructs the referent's subtraction, and the channel or
region. Those are inherited whole from `Feature.declared()` and **are not spelled a second way**,
which is what `#121`'s hand-over note asked. What was missing — participant, trial index, difficulty
band, `istutorial`, the window bounds **in samples** — plus the dataset version from the manifest,
lives on `windows.Epoch` and `windows.Provenance`, and the chain from an `Epoch` to a `Feature` runs
through `Spectrum`, which carries a `source` **sentence** and not a `Provenance`.

**Taken: the reportable path takes a `rejection.Survivor`, and `Spectrum` gains nothing.** A
`Survivor` carries the `Epoch` whole, the `Judgement` that admitted it and the `RejectionReport` of
the set it survived, so every missing field arrives with it — *including* `RF-11`'s *rejection
criteria in force*, which would otherwise have been looked up — and `RF-12`'s refusal that no earlier
story could ask becomes possible at all.

**Discarded: a `Provenance` field on `Spectrum`**, on two counts and not on taste. Half of what is
missing — `trial`, the difficulty band, `istutorial`, the window bounds — is on the `Epoch` and
**not** on `Provenance`, so the field would not have carried it; and a `Spectrum` is estimated for a
`Footing` too, which has no trial, no band and no label, so the field would have been empty on the
divisor's side of every ratio.

**What it costs, said out loud**: a caller holding only a `BandPowers` cannot build a reportable
figure, and `features_of` stays callable without one. That is this repository's own arrangement and
not a compromise — `normalisation.footing_of` and `features.footing_powers_of` defend the **named**
path rather than making the other one unrepresentable, which is where story `#63` landed on
2026-12-22. What is defended here is that nothing leaves *this* module without its provenance and its
caveats.

## `RF-11`: thirteen keys, and why thirteen for ten things

`RF_11_FIELDS` is a constant, so *a feature missing a provenance field fails* is a property of the
output rather than of a reviewer's attention: `checked` reads **every** row's declaration against it
and refuses the whole table if one key is absent or blank. Ten requirements become thirteen keys
because the filter counts twice (*with their phase* is a separate promise, so `filter_phase` is a key
of its own), the attenuation counts twice (`RF-3` forbids one figure for a band), and the footing
counts twice — `normalisation_basis` for the window and `footing_power_v2` for the **value**, which is
the 2026-12-24 amendment and the one without which the referent's subtraction cannot be rebuilt.

**Every row is checked, not the first.** The epoch-side half is one object shared by all 120 rows,
but the attenuation pair and the footing's value are per figure — which is exactly what `RF-3` and
`RF-17`'s amendment exist to keep. Checking one row would be checking the half that cannot vary.

## `RF-12`: six refusals, two of which were already built

**Not duplicated**, and a test asserts the reportable path does not route round them: *a footing that
carries a condition* is `features.footing_powers_of`'s, twice over; *an attenuation figure for a
frequency not in `MEASURED_RESPONSE`* is `attenuation.measured_at`'s. The other four are this
module's, and each one is reachable by an input a caller can actually hand over — a branch no input
can reach would be worse than no branch:

1. **A declared filter that is not `RF-7`'s.** `#120` refuses `None` and a filter the response table
   was not measured on, which is `RF-5`'s own and **narrower**: the same edges applied *single pass*
   are measured, pass that check and are not `RF-7`'s filter. Here the comparison is against
   `DS003_FILTER` itself, phase included.
2. **An epoch whose length is not the 1,500 samples `PRD-002` guarantees**, read from
   `REJECTION.epoch_window_samples` and never retyped.
3. **A frequency band outside `RF-2`**, in `RF-12`'s terms at the lookup where a report is read, with
   `BANDS.band`'s `BandError` still underneath — two locks on one door, like `CA-6`'s.
4. **A rejected epoch offered to the feature path.** The interesting one, and the reason for the
   shape above: a `BandPowers` has no idea whether the epoch behind it survived `Q-007`, and a
   `Survivor` does. `screen` never builds such an object; a caller can, and this refuses it with the
   reasons the epoch was rejected for.

And one that is `RF-11`'s rather than `RF-12`'s, in the same place: **a blank dataset version**. This
layer opens no file (`RNF-1`) and cannot look it up, and a feature that cannot say where it came from
is not reportable.

**One consequence worth stating rather than hiding**: refusal 1 strictly subsumes `#120`'s on this
path. Every edge of `RF-7`'s own filter is measured, so `measured_at`'s refusal **cannot** fire for a
table — the stricter refusal comes first. The test asserts both halves: the earlier refusal on the
reportable path, and the later one still reached through `band_powers`, which is its own story's path.

## `RF-13`: eight sentences, every number in them derived

The four bullets issue `#122` writes — the label (`Q-002`), the two bands that are in part a
measurement of the filter (`Q-014`), the per-participant normalisation (`Q-012`) and the rejection
proportion per difficulty band (`Q-007`) — plus `CA-14`'s three, which it requires of *every reported
figure*: the 5-against-59 segment asymmetry, the unit, and the pair that rebuilds the referent's
`cur - base`. The eighth is `PRD-003` §8's own bound: **this is a table of features and not a
result**, and a median of a column here is not a test.

**Nothing in them is a literal**, and a test asserts it by refusing any segment count or window
length as a numeric constant in the module. `#121`'s note had the measurement behind that request: a
`59` written down would have been the wrong caveat for `sub-003`, whose reference window `PRD-002`'s
`RF-10` truncates to 14,999 samples and which averages **58** — and the run below reports **two**
distinct estimator caveats across 18 participants, which is that finding again.

**Two sentences are quoted rather than rewritten.** The normalisation caveat carries
`OPERATOR.declared()["label"]` verbatim, because `#121` put that sentence on the operator and a
second spelling is a second answer; the rejection caveat inherits `RejectionReport.declared()`'s own
words, so a reader meets the ones `#118` wrote, with each criterion's provenance attached as `RF-8`
point 4 requires.

### The list of two bands is the owner's, not the measurement's

`NOT_EVIDENCE_ABOUT_THE_BRAIN` names `delta` and `highbeta` and is **deliberately not derived from
`BandAttenuation.is_clean`**. Derived, it would name `beta` — 18.28 % at 30 Hz, measured by `#120` —
and `theta`, whose lower edge is `delta`'s upper at 1.21 %, and that is `Q-014`'s option C, which the
owner was asked and **declined on 2026-12-27 with option A**. So the list is a constant with that
date on it, and the caveat says in its own words why the omission is not an absence: **every other
band carries its measured pair on every figure under `RF-3`**, zero written out as zero, so an
unnamed band is not an uncaveated one. The figures inside the sentence are read from the row's own
bands, stated at each band's **nominal** edges, with `RF-2`'s half-open interval noted — so `beta`
does not integrate the 30 Hz bin at all.

## The three decisions this story took for itself

Named here and in the pull request, the way `#119`, `#120` and `#121` each named theirs.

1. **The `Survivor` shape above**, which is the one that matters.
2. **A blank dataset version is refused**, which `RF-12` does not list. `RF-11` says a feature that
   cannot say where it came from is not reportable, and the alternative was a row stating `""` under
   a key a reader would read as answered.
3. **`checked` is public.** `feature_table_of` returns through it, so a table assembled any other way
   can be held to `RF-11` and `RF-13` rather than looking complete because nothing asked it.

## What ran against the real copy

The `CA-9` walk as story `#121` extended it, with `feature_table_of` in place of `features_of` and
what a reported figure and a caveat table can be asked about themselves. It reads the real downloaded
copy of `DS-003` in the **main checkout** by absolute path — `data/raw/` is absent from every
worktree — writes nothing, and no EEG entered Git (`ADR-0003`). **It is not a re-walk of `CA-9`**:
that criterion was met and ticked by the owner earlier the same day and is not an agent's to tick.

Run **twice**, once from a file and once through the heredoc quoted here, and the two outputs are
**byte-identical**, so what is quoted is what produced the figures.

```bash
uv run python - /Users/vincenzomusumeci/Developer/Claude/NeuroProfile/data/raw/DS-003 data/manifests/DS-003-arithmetic-8-level.yaml <<'PY'
"""The CA-9 walk, extended to RF-11's provenance and RF-13's caveats. Story #122.

Reads the real downloaded copy of DS-003 and builds, for every surviving epoch, the 120 reported
features of PRD-003's RF-11: log10(power / footing) with where it came from and what it may not
claim. Story #121's walk with feature_table_of in place of features_of, plus what a reported figure
and a caveat table can be asked about themselves.

Usage:  uv run python - <data/raw/DS-003> <data/manifests/DS-003-arithmetic-8-level.yaml>

Nothing is written. The EEG stays on disk and out of Git (ADR-0003).
"""

import sys
from collections import Counter
from pathlib import Path

from neuroprofile.data.brainvision import read_samples
from neuroprofile.data.events import baseline_window, dropouts, read_events
from neuroprofile.data.manifests import load_manifest
from neuroprofile.data.recordings import read_recordings
from neuroprofile.data.trials import TutorialItems, trial_table
from neuroprofile.signal.features import footing_powers_of
from neuroprofile.signal.filtering import filter_samples
from neuroprofile.signal.normalisation import footing_of
from neuroprofile.signal.provenance import (
    RF_11_FIELDS,
    RF_13_SUBJECTS,
    ProvenanceError,
    Subject,
    feature_table_of,
)
from neuroprofile.signal.rejection import Survivor, screen
from neuroprofile.signal.windows import epoch_recording

root = Path(sys.argv[1])
manifest = load_manifest(Path(sys.argv[2]))
found = read_recordings(root)

considered = rejected = kept = rows_built = 0
per_band_considered: Counter[str] = Counter()
per_band_rejected: Counter[str] = Counter()
who: Counter[str] = Counter()
footings: list[tuple[str, int, bool, int]] = []
incomplete_rows = 0
tables_missing_a_caveat = 0
subjects_seen: set[str] = set()
versions: set[str] = set()
bounds_widths: set[int] = set()
tutorial_flags: set[str] = set()
difficulty_bands: set[str] = set()
phases: set[str] = set()
criteria: set[str] = set()
band_caveats: set[str] = set()
estimator_caveats: set[str] = set()
refusals: list[str] = []
sample_row = None

for participant in found.participants:
    recording = found.of(participant)[0]
    events = read_events(root / recording.events_table)
    epochs = epoch_recording(
        filter_samples(read_samples(root, recording), recording.channels),
        trial_table(events, tutorial=TutorialItems.INCLUDED),
        baseline_window(events),
        participant=participant,
        dataset=manifest.id,
        dataset_version=manifest.source.version,
        dropouts=dropouts(events),
    )
    footing = footing_of(epochs.reference)
    screened = screen(epochs, footing)
    report = screened.report

    considered += report.considered
    rejected += report.rejected
    kept += report.kept
    who[participant] += report.rejected
    for row in report.per_band:
        per_band_considered[row.band] += row.considered
        per_band_rejected[row.band] += row.rejected

    rest = footing_powers_of(screened.footing)
    footings.append(
        (participant, footing.n_samples, screened.footing.failed, rest.spectrum.n_segments)
    )

    # RF-12's fifth refusal, exercised on the real copy: every epoch this recording rejected is
    # offered to the reportable path, which must refuse each one with its reason.
    for judgement in screened.rejected:
        try:
            feature_table_of(
                Survivor(
                    epoch=next(
                        e
                        for e in epochs.epochs
                        if e.trial == judgement.trial and e.band == judgement.band
                    ),
                    screening=report,
                    judgement=judgement,
                ),
                rest,
            )
        except ProvenanceError as refused:
            refusals.append(refused.problems[0])
        else:  # pragma: no cover - a rejected epoch that was not refused is the defect
            refusals.append("NOT REFUSED: " + str(judgement))

    for survivor in screened.survivors:
        table = feature_table_of(survivor, rest)
        rows_built += table.n_rows
        if table.caveats.missing():
            tables_missing_a_caveat += 1
        subjects_seen.update(str(s) for s in table.caveats.subjects)
        band_caveats.add(table.caveats.of(Subject.BANDS).sentence)
        estimator_caveats.add(table.caveats.of(Subject.ESTIMATOR).sentence)
        for row in table.rows:
            if row.missing():
                incomplete_rows += 1
            stated = row.declared()
            versions.add(stated["dataset_version"])
            tutorial_flags.add(stated["is_tutorial"])
            difficulty_bands.add(stated["difficulty_band"].split(" ")[0])
            phases.add(stated["filter_phase"])
            criteria.add(stated["rejection_criteria"])
            bounds_widths.add(row.origin.window.n_samples)
        if sample_row is None:
            sample_row = table.of_channel("Fz", "alpha")
            sample_table = table

print("OBSERVED DATA - DS-003, the real downloaded copy, read by this branch's code")
print(f"participants       {len(found.participants)}")
print(f"epochs in          {considered}")
print(f"rejected           {rejected}")
print(f"epochs out         {kept}")
print()
print("rejected per difficulty band, easiest to hardest:")
for band in sorted(per_band_considered):
    print(
        f"  {band:>9}  {per_band_rejected[band]} of {per_band_considered[band]}"
        f"  ({100 * per_band_rejected[band] / per_band_considered[band]:.2f} %)"
    )
print("  spread:", [per_band_rejected[band] for band in sorted(per_band_considered)])
print("  participants with a rejection:", sorted(p for p, n in who.items() if n))
print()
print(f"footings           {len(footings)}, failed {sum(1 for f in footings if f[2])}")
print(f"  samples          {sorted({f[1] for f in footings})}")
print(f"  segments averaged {sorted({f[3] for f in footings})}")
print()
print("RF-11 - PROVENANCE")
print(f"reported features  {rows_built}  ({rows_built // kept} per surviving epoch)")
print(f"rows missing a provenance field: {incomplete_rows}")
print(f"fields required    {len(RF_11_FIELDS)}: {', '.join(RF_11_FIELDS)}")
print(f"dataset versions   {sorted(versions)}")
print(f"window widths      {sorted(bounds_widths)} samples")
print(f"difficulty bands   {sorted(difficulty_bands)}")
print(f"istutorial values  {sorted(tutorial_flags)}")
print(f"filter phases      {sorted(phases)}")
print(f"distinct rejection criteria in force: {len(criteria)}")
print()
print("RF-12 - REFUSALS")
print(f"rejected epochs offered to the reportable path: {len(refusals)}")
print(f"  refused: {sum(1 for r in refusals if not r.startswith('NOT REFUSED'))}")
print(f"  not refused: {sum(1 for r in refusals if r.startswith('NOT REFUSED'))}")
print(f"  distinct first reasons: {len(set(refusals))}")
print(f"  reasons stated by more than one: {[r for r, n in Counter(refusals).items() if n > 1]}")
print()
print("RF-13 - CAVEATS")
print(f"tables missing a caveat: {tables_missing_a_caveat}")
print(f"subjects on every table: {sorted(subjects_seen)}")
print(f"required:                {sorted(str(s) for s in RF_13_SUBJECTS)}")
print(f"distinct band caveats:      {len(band_caveats)}")
print(f"distinct estimator caveats: {len(estimator_caveats)}")
print()
print("one reported figure in full, as the layer itself states it:")
assert sample_row is not None
for key in RF_11_FIELDS:
    print(f"  {key}: {sample_row.declared()[key]}")
print()
print("the caveat table that travels with it:")
print(sample_table.caveats)
PY
```

```text
OBSERVED DATA - DS-003, the real downloaded copy, read by this branch's code
participants       18
epochs in          1260
rejected           13
epochs out         1247

rejected per difficulty band, easiest to hardest:
    0.6-1.5  3 of 180  (1.67 %)
    1.5-2.4  2 of 180  (1.11 %)
    2.4-3.3  2 of 180  (1.11 %)
    3.3-4.2  2 of 180  (1.11 %)
    4.2-5.1  2 of 180  (1.11 %)
    5.1-6.0  2 of 180  (1.11 %)
    6.0-6.9  0 of 180  (0.00 %)
  spread: [3, 2, 2, 2, 2, 2, 0]
  participants with a rejection: ['sub-005', 'sub-008', 'sub-011', 'sub-012', 'sub-013', 'sub-020']

footings           18, failed 0
  samples          [14999, 15000]
  segments averaged [58, 59]

RF-11 - PROVENANCE
reported features  149640  (120 per surviving epoch)
rows missing a provenance field: 0
fields required    13: participant, trial, difficulty_band, is_tutorial, window_bounds_samples, filter, filter_phase, attenuation_lower_edge, attenuation_upper_edge, normalisation_basis, footing_power_v2, rejection_criteria, dataset_version
dataset versions   ['v1.1.0']
window widths      [1500] samples
difficulty bands   ['0.6-1.5', '1.5-2.4', '2.4-3.3', '3.3-4.2', '4.2-5.1', '5.1-6.0', '6.0-6.9']
istutorial values  ['no', 'yes']
filter phases      ['zero-phase']
distinct rejection criteria in force: 1

RF-12 - REFUSALS
rejected epochs offered to the reportable path: 13
  refused: 13
  not refused: 0
  distinct first reasons: 12
  reasons stated by more than one: ["this epoch was rejected and a rejected epoch never reaches a feature (RF-7, RF-12): 42 dropped samples of 1500 (2.80%) is more than the 35 this rule allows an epoch - the referent's own per-trial threshold, max_dropped_samples_eeg: 35.0 at its stage 3, adopted by Q-007 for the reason Q-010 and Q-013 adopted theirs - the one candidate that arrived with a comparable C-1 figure arrived with its preprocessing published. Rescaled to 350 of 15,000 for the reference window by Q-017 (2026-12-23, option D), because a count is a sum and does grow with the window"]

RF-13 - CAVEATS
tables missing a caveat: 0
subjects on every table: ['bands', 'estimator', 'label', 'normalisation', 'not-a-result', 'pair', 'rejection', 'unit']
required:                ['bands', 'estimator', 'label', 'normalisation', 'not-a-result', 'pair', 'rejection', 'unit']
distinct band caveats:      1
distinct estimator caveats: 2

one reported figure in full, as the layer itself states it:
  participant: sub-001
  trial: 1
  difficulty_band: 1.5-2.4 (difficulty_range, DS-003's own column; Q-002's label)
  is_tutorial: yes
  window_bounds_samples: [18075, 19575) = 1500 samples
  filter: IIR Butterworth order 3, 2-40 Hz, zero-phase (2 passes, effective order 6), on EEG channels
  filter_phase: zero-phase
  attenuation_lower_edge: 0.00% attenuated at 8 Hz (100.00% of the power surviving, 0.00 dB, measured under zero-phase)
  attenuation_upper_edge: 0.00% attenuated at 13 Hz (100.00% of the power surviving, 0.00 dB, measured under zero-phase)
  normalisation_basis: sub-001: the per-participant footing, the 60 s fixation window from 'started_tutorial_artihmetic' (Q-012)
  footing_power_v2: 7.05299753e-11
  rejection_criteria: rejected above 35 dropped samples of 1500 for an epoch, above 350 of 15000 for a reference window (the same 2.3%), or above 100 uV RMS for either
  dataset_version: v1.1.0

the caveat table that travels with it:
- label: the label of every row here is difficulty_range - the nominal difficulty of the arithmetic item, the range of its operands, 1.5-2.4 for this epoch - and never experienced load. A result on this label is a result about what the item printed, not about what the participant felt, and the construct this project chose (cognitive load relative to the individual's own capacity) is the second level of Q-002 and waits for a dataset carrying a label of that kind [Q-002, closed 2026-12-09, in two levels; RF-13]
- bands: no result on delta or highbeta is evidence about the brain on this signal: the filter is 2-40 Hz, so delta loses 99.98% at 1 Hz and 1.21% at 4 Hz; highbeta loses 18.28% at 30 Hz and 75.00% at 40 Hz. Every other band carries its own measured pair on every figure under RF-3, zero written out as zero, so an unnamed band is not an uncaveated one - and the two named here are the owner's list rather than this layer's reading of the measurement, which would also have named beta and theta. The figures are stated at each band's nominal edges, and RF-2's interval is half open [Q-014, option D, 2026-12-22, kept as it stands by the owner's option A of 2026-12-27; RF-13, with RF-3's figures measured by story #61 and #120]
- normalisation: these figures are normalised per participant - sub-001: the per-participant footing, the 60 s fixation window from 'started_tutorial_artihmetic' (Q-012) - and that changes nothing about what the label is: a result under this normalisation is a result about nominal item difficulty (difficulty_range) and never about the construct, which is Q-008's subject and waits for a dataset carrying a label of that kind (Q-012's own boundary) [Q-012, closed 2026-12-11; RF-9, RF-10 and RF-13]
- rejection: whatever is computed on these rows is computed on the survivors of Q-007's rule, and the proportion rejected travels per difficulty band and never only as a total: 0.6-1.5 0 of 10 (0.00%), 0 by dropped samples and 0 by RMS; 1.5-2.4 0 of 10 (0.00%), 0 by dropped samples and 0 by RMS; 2.4-3.3 0 of 10 (0.00%), 0 by dropped samples and 0 by RMS; 3.3-4.2 0 of 10 (0.00%), 0 by dropped samples and 0 by RMS; 4.2-5.1 0 of 10 (0.00%), 0 by dropped samples and 0 by RMS; 5.1-6.0 0 of 10 (0.00%), 0 by dropped samples and 0 by RMS; 6.0-6.9 0 of 10 (0.00%), 0 by dropped samples and 0 by RMS. Over 70 epochs of sub-001, tutorial items included - on DS-003 that is 70 trials per participant with them and 63 without (PRD-002's RF-4). The criteria do not come from the same place: 0 (the referent's own per-trial threshold, max_dropped_samples_eeg: 35.0 at its stage 3, adopted by Q-007 for the reason Q-010 and Q-013 adopted theirs - the one candidate that arrived with a comparable C-1 figure arrived with its preprocessing published. Rescaled to 350 of 15,000 for the reference window by Q-017 (2026-12-23, option D), because a count is a sum and does grow with the window), 0 (not the referent's: the reference pipeline has no voltage criterion at all. It is a conventional figure for filtered EEG, chosen with DS-003's distribution in sight - between 80 and 100 uV there are seven further epochs, so the threshold sits on a slope and not on a chasm. What it buys is the one thing a dropped-sample count cannot see: sub-005's epoch at position 1, 1,390.9 uV RMS with a peak of 14,887.6 uV, whose dropped count is 7. Transferred to the reference window unchanged by Q-017, because an RMS is a mean of squares and does not grow with the window). zero over a threshold is not a quality certificate: an RMS is one number for a whole window and for all channels at once, so it cannot see a brief artefact or one bad channel diluted by the others. No participant is rejected by this rule, and no artefact is repaired by it [Q-007, option B, 2026-12-22, with Q-017's translation of it to the reference window, 2026-12-23; RF-8, RF-13 and validation-protocol.md's What a rejection obliges]
- estimator: the two sides are not equally well estimated: the epoch averages 5 Welch segment(s) and the footing 59, so the numerator (the epoch) is the noisier, and a logarithm of a ratio of two noisy estimates is biased and not merely noisy. RF-17 names this and does not fix it; the figure carries it where it is reported [RF-15 and RF-17; CA-14's fifth failure]
- unit: every figure in this table is in log10(power / footing). 10 x this figure is the same figure in dB, and a table using it says so, and this table does not use it [RF-17; CA-14's fourth failure]
- pair: every row carries both band powers in V**2 (epoch_power_v2 and footing_power_v2), so the referent's cur - base is reconstructible exactly - and the figure in this table is not that difference. A table comparing a result with the published 0.269 is comparing the reconstruction and says so; each row states that in its own terms [RF-11 as amended 2026-12-24 with RF-17; CA-14's second failure]
- not-a-result: this is a table of features and not a result: there is no split, no model, no metric and no interval in it. A claim needs C-1's group holdout, a baseline (Q-004, open) and a way of expressing uncertainty (Q-005, open), and the moment any of these figures feeds a classifier Q-005 blocks that work and Q-004 blocks interpreting its result. A median of a column here is not a test [PRD-003 section 8's bound; Q-004 and Q-005, both open]
```

## What the figures say, and what they do not

- **149,640 reported features, 120 per surviving epoch** — one per band power, no third object
  emitted, which is the same count `#121`'s walk read for features and `#120`'s for band powers.
- **`rows missing a provenance field: 0`** over all 149,640. `RF-11` holds on the real copy and not
  only on a fixture, and the check that says so looked at every row.
- **13 rejected epochs offered to the reportable path, 13 refused, 0 not refused.** `RF-12`'s fifth
  refusal exercised on the epochs `Q-007` actually rejects rather than on a constructed one. The
  **12** distinct first reasons are not a defect: two of the thirteen have **42 dropped samples**
  each and therefore state the same sentence, which the run prints rather than leaves to be guessed.
- **`tables missing a caveat: 0`**, and the eight subjects on every table are exactly
  `RF_13_SUBJECTS`.
- **`distinct estimator caveats: 2`** — the `(5, 58)` and `(5, 59)` of `#121`'s finding, on real
  data. A written-down `59` would have been wrong for `sub-003`.
- **`distinct band caveats: 1`** — every recording passes through the same filter, so the pair is the
  same everywhere. It is still derived per table rather than written once.
- **`istutorial values ['no', 'yes']`** and **seven difficulty bands**, so the two fields that could
  have been constants in the fixtures are not constants on the real copy.
- Everything `CA-9` names reproduces line for line: 18 participants, **1,260** in, **13** rejected
  with the spread **3, 2, 2, 2, 2, 2, 0** across `sub-005`, `sub-008`, `sub-011`, `sub-012`,
  `sub-013`, `sub-020`, **1,247** out, **18 footings none failed** at 14,999 and 15,000 samples.

**No figure here is interpreted and none is a result.** The per-difficulty frontal `theta` column
`#121`'s walk printed is deliberately **not** reprinted: it licenses nothing, for the four reasons
`2026-12-27T2209-the-ca-9-walk-extended-to-features.md` gives, and this story's own `not-a-result`
caveat is the sentence that now travels with any table somebody builds from these features. The
RMS-by-difficulty gradient `Q-007` recorded — median RMS falling 36.54 → 30.72 µV — is likewise left
as the observation it is: this layer makes it computable band by band and separating the hypotheses
behind it is an experiment under `workflow.md`'s own path, with `Q-004` blocking the interpretation.

## The four mutations, seen to fail

Issue `#122` names four and each was applied to the module, run, and reverted. The output is pytest's.

### 1 — a feature whose declared filter phase is `single pass` while a zero-phase filter produced it

The comparison in `_reportable` was weakened to the method, the order and the two edges, which is
`RF-5`'s own reading and the one `#120` already applies:

```text
MUTATION 1 applied: the filter comparison ignores the phase
>       with pytest.raises(ProvenanceError) as raised:
E       Failed: DID NOT RAISE ProvenanceError
FAILED tests/test_provenance.py::test_samples_whose_declared_filter_is_not_rf_7s_are_refused
```

### 2 — a footing recorded as a window but not as a value

`ReportedFeature.declared()` was made to drop `footing_power_v2`, leaving `normalisation_basis` — the
window — in place:

```text
MUTATION 2 applied: the footing travels as a window and not as a value
E   neuroprofile.signal.provenance.ProvenanceError: the reported features of trial 7 of sub-001,
    difficulty band 3.3-4.2: 120 of this table's 120 figures cannot state footing_power_v2, which
    RF-11 requires - the first is delta of channel Pz. A feature that cannot say where it came from
    is not reportable under CLAUDE.md's nothing is invented
FAILED tests/test_provenance.py::test_every_reported_feature_states_every_field_rf_11_requires
FAILED tests/test_provenance.py::test_a_reported_feature_states_the_footing_as_a_value_and_not_only_as_a_window
```

### 3 — a caveat present in the logbook and absent from the table

The band caveat was removed from `_caveats` **and** from `RF_13_SUBJECTS`, which is the shape that
matters: removing it from the builder alone is caught by `checked`, and removing it from both is the
silent version:

```text
MUTATION 3 applied: RF-13's band caveat is in the logbook and not in the table
E       AssertionError: assert () == (<Subject.BANDS: 'bands'>,)
E         Right contains one more item: <Subject.BANDS: 'bands'>
FAILED tests/test_provenance.py::test_a_table_built_without_one_of_its_caveats_is_refused
FAILED tests/test_provenance.py::test_the_band_caveat_names_delta_and_highbeta_and_not_beta
```

**What this mutation taught**: `test_every_table_carries_every_caveat_rf_13_requires` **passed**
under it, because the requirement list shrank with the caveat. The completeness check and the test
that names the sentence cover different halves, and only the second catches a caveat removed from the
requirement itself. Both are kept, and neither is redundant.

### 4 — a determinism check that passes only because it compares a run with itself

`ReportedFeature.declared()` was made to carry `id(self)` in its `origin` key, so a row's declaration
stopped being a function of its inputs while **still** equalling itself:

```text
MUTATION 4 applied: a row's declaration is no longer a function of its inputs
E           assert {'band': 'del...channel', ...} == {'band': 'del...channel', ...}
E             Differing items:
E             {'origin': "... (RNF-1) [row 4739731328]"} != {'origin': "... (RNF-1) [row 4737008064]"}
FAILED tests/test_provenance.py::test_two_independent_runs_of_the_whole_chain_give_identical_declarations
```

And, under the same mutation, what the check this story did **not** write would have said:

```text
one.declared() == one.declared(): True
row.declared() == same row.declared(): True
two independent runs agree: False
```

That is the whole of the mutation: a self-comparison is `True` while the module is not
deterministic. The test builds two tables, asserts they are different objects, and compares their
rows.

## One assertion amended deliberately

`tests/test_features.py::test_the_operator_is_applied_in_exactly_one_module_of_the_package` was
written by `#121` as *no other module of the package names `OPERATOR`, `features_of` or
`footing_powers_of` at all*, and a provenance assembler has to call `features_of`. It was **not
deleted**. It is split in two, which is what `#121`'s own note asked of whoever met it:

- `test_the_operator_is_computed_in_exactly_one_module_of_the_package` — no other module constructs a
  `LogRatioOperator`, calls `applied_to` or calls `in_decibels`. That is the guarantee worth keeping:
  one place computes `log10(power / footing)`, so there is one place to read to know what a feature
  is.
- `test_only_the_named_module_calls_the_operators_functions` — the set of other modules naming those
  three is asserted to be exactly `MAY_CALL_THE_OPERATOR`, a named constant holding `provenance.py`
  with the reason beside it. Adding a second is an edit to that constant and not a line quietly
  appearing somewhere.

`tests/test_bands.py`'s scope test is untouched and still forbids `log10` and `footing_of` in
`bands.py`, and `tests/test_features.py` still reads that file's source to say so.

## The four checks

```text
$ uv run pytest
SKIPPED [1] tests/test_layer_boundaries.py:388: permitted by SCIPY_ALLOWED
SKIPPED [1] tests/test_layer_boundaries.py:443: permitted by NETWORK_ALLOWED
======================= 1112 passed, 4 skipped in 24.54s =======================

$ uv run ruff check .
All checks passed!

$ uv run ruff format --check .
67 files already formatted

$ uv run mypy
Success: no issues found in 58 source files
```

`MNE_ALLOWED` still names exactly `ADR-0006`'s two call sites and `SCIPY_ALLOWED` still names one
module: this module imports no `scipy`, no `mne` and no `numpy` at all, and a test asserts all three.
`RNF-7` holds and `ADR-0006` is not amended.

## What was not verified

- **`CA-9` was not re-walked and is not this story's to tick.** It was met and ticked by the owner on
  2026-12-27. The run above is measurement, taken from a different checkout, and it reproduces what
  he read.
- **The suite is synthetic** (`RNF-5`): every refusal and every caveat asserted in
  `tests/test_provenance.py` is asserted on built fixtures, and the only figures from a recording are
  the ones printed above.
- **No table was reported anywhere.** This layer produces rows and sentences; nothing consumes them,
  there is still **no CLI**, and whether this layer gets a command is structural and the owner's.
  The walk remains a logbook entry and not a committed script — `PRD-001`'s and `PRD-002`'s own
  precedent.
- **`PRD-003` was not moved to `done`.** Every requirement has code and both owner-only criteria are
  met, but `workflow.md` step 8 is the closure change and follows the story closing, not this pull
  request. Issue `#122`'s own closing sentence — *when this closes, what remains of the epic is
  `CA-9`* — is **stale**: `CA-9` was ticked hours before the story started, and it is reported here
  rather than acted on.
