---
date: 2026-12-29
type: note
refs: [PRD-003, RF-11, "#122", "#154", "#124"]
---

# Eleven of thirteen rendered nine, and no assertion over the tuple could see it

`RF_11_FIELDS` carries **thirteen** keys and `RF-11` names **ten** items. The sentence under the
tuple explained the difference like this:

> Eleven of the thirteen are `RF-11`'s ten (the filter counts twice, because *with their phase* is
> a separate promise, and the attenuation counts twice, because `RF-3` forbids one figure for a
> band); `footing_power_v2` is the amendment of 2026-12-24 [...]; and `dataset_version` is the one
> that comes from the manifest and from nowhere this layer can reach.

It sets `dataset_version` outside the count, as though the manifest's field arrived from somewhere
other than the requirement. `RF-11`'s tenth item is *the dataset version from the manifest*
(`PRD-003`, line 218), so it is one of the ten and not an extra. Count the eleven keys the sentence
means - everything but `footing_power_v2` and `dataset_version` - and they render items 1 to 9, the
filter and the attenuation twice each: **nine** of the ten, not ten. The thirteen keys do render all
ten; the sentence describing how was wrong by one.

## What was changed

One paragraph, in `src/neuroprofile/signal/provenance.py`:

- **twelve** of the thirteen are `RF-11`'s ten, `dataset_version` among them and named as the one of
  the ten that comes from the manifest;
- the **thirteenth** is `footing_power_v2`, the amendment of 2026-12-24;
- a dated correction note under it, which says what the paragraph used to say and why it was wrong,
  rather than replacing the sentence silently.

Nothing else moved. No key was added, renamed or removed, no object changed shape, no figure and no
written byte is affected: `RF_11_FIELDS` is exactly the tuple it was, the thirteen keys still reach
every one of the 149,640 rows, and the two `sha256` of `PRD-004`'s run are untouched by a docstring.

## Why a test now reads prose, for the second time in a week

Every assertion in `tests/test_provenance.py` reads the tuple or a row built from it. Both were
always right, so all 34 passed while the sentence above them was wrong - the same blindness `#154`
found in `spectra.py` two days ago, and `#124` found in `RF-15`'s note two days before that. Three
in six days, all of one shape: **a wrong sentence beside a correct object**.

So `test_the_prose_of_this_module_counts_the_same_as_its_tuple` reads the module's own text and
asserts that it says *twelve of the thirteen*, with **both words spelled from `len(RF_11_FIELDS)`**
rather than typed in the test, plus `#154`'s blunt half: the English word for 11 appears nowhere in
that file. Add a provenance field without following the sentence and the first assertion fails; put
the old wording back and it fails naming what it expected - checked by doing exactly that before
this commit, then restoring.

The suite's own header said *every assertion here is about the output object*. That sentence is
**amended with its date rather than deleted**, in the same spirit as `#122` amending `#121`'s scope
assertion: this file now has exactly one test that reads prose, and it says why.

## What this is not

Not a defect in the output, in `RF-11`, or in any figure reported from it. `docs/README.md` and
`docs/architecture/overview.md` both already say **thirteen** fields and are right; the miscount
lived in one paragraph of one module and nowhere else - checked with a grep for the words over
`main` before editing.

## Verified before the pull request

- `uv run pytest tests/test_provenance.py -q` - 34 passed.
- The mutation: the old wording restored, the new test fails with its own message; file restored.
- `awk 'length > 100'` over both files - no line over the 100-character limit.
