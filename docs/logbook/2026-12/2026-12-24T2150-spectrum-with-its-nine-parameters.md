---
date: 2026-12-24
type: milestone
refs: [PRD-003, RF-15, RF-18, RF-1, CA-12, CA-15, ADR-0002, ADR-0006, DS-003]
---

# Story `#117`: a spectrum exists, and it names all nine of the parameters that produced it

The first number this repository computes from a sample. `src/neuroprofile/signal/spectra.py` holds
`WELCH` — `RF-15`'s nine values in one constant — and `estimate_spectrum`, which takes an `Epoch`, a
`Reference` or a `Footing` and returns the Welch PSD of its channels. **It stops at the array**: no
band is named, no band power is integrated, no attenuation is carried, nothing is rejected and no
footing is referenced. Those are stories `#118` to `#122`, and a test asserts the boundary rather
than a sentence promising it.

## Where it lives, and why not in a new package

In **`signal/`**, not in a new `src/neuroprofile/features/`. `overview.md`'s layer diagram assigns
*"Preprocessing and feature extraction"* to `src/neuroprofile/signal/`, so a new top-level package
would be a structural change, and `CLAUDE.md` reserves those to the owner. The story did not need
one: the module consumes `signal/windows.py`'s types and `signal/normalisation.py`'s `Footing`, and
putting it beside them keeps `RNF-1`'s filesystem boundary and `ADR-0006`'s array boundary exactly
where they already are. If a later story of this epic wants its own package, that is a question to
ask and not a directory to create.

## Nine values, and the eight that were the risk

The referent's `stage4_extract_features.py` passes **four** arguments to `scipy.signal.welch` at its
line 370 and inherits eight. Its own `requirements.txt` says `scipy>=1.10`, **unpinned**, and the
eight were read against this repository's **1.18.1** with nothing checking that any has been stable
since 1.10. Inherited, a dependency upgrade moves a published number and nothing fails; written, a
test fails. That is the owner's answer to `PRD-003` §8 A, recorded in
`2026-12-24T2023-prd-003-question-a-answered.md`, and the referent's file was read first-hand with
its `sha256` in `2026-12-23T1012-stage4-read-first-hand.md`. **Nothing was re-fetched for this
story and no number was re-derived from the referent**; the issue body carried them all.

`nperseg` is the referent's own expression rather than a value, because it depends on the array:
`min(n_samples, max(int(round(sfreq * 2.0)), 64))`. The three constants that expression is made of
are fields of `WelchParameters`, so each has a test where it is set — including the two cases that
make the `max` and the `min` more than decoration.

`estimate_spectrum` takes **no parameters argument at all**, not even a defaulted one. `RF-15` asks
that the nine not be an argument any caller passes, which is `RF-7`'s shape: `filters.py` made the
filter's parameters a declaration one layer down. The signature is itself asserted.

## What was seen to fail, which is the part that counts

`definition-of-done.md`: *a test that has never been seen to fail is a line that executes.* Seven
mutations were applied to a working tree and reverted; the output of each is quoted in the pull
request. The two worth recording here are the two that behave differently from each other:

- **`noverlap` left to the library** fails **one** test — and **no numeric test at all**, because
  `scipy` 1.18.1 defaults to the same 250. That is the whole argument for `RF-15` made visible: the
  defect this story exists to prevent is invisible in today's output and only a check over the
  **call** can see it. So two of the tests read this repository's own source with `ast`, the way
  `test_layer_boundaries.py` does.
- **`scaling="spectrum"` instead of `"density"`** fails three, one of them numerically: the integral
  of the density over the whole frequency axis is the signal's variance, `0.5`, `2.0` and `0.125`
  V² for sinusoids of amplitude 1, 2 and 0.5 V, and under `spectrum` scaling it comes out `0.375`,
  `1.5` and `0.09375` — wrong by the Hann window's equivalent noise bandwidth. That integral is
  over the **whole** spectrum and is not a band power: it checks the unit, and `RF-2`'s band names
  appear nowhere in the suite.

A **1 s segment instead of 2** fails thirteen, and **`average` left to the library** — the eighth
parameter, the one that motivated the decision — fails two.

## `scipy`, declared by the story that first needs it

`scipy>=1.18` is now in `pyproject.toml`'s runtime dependencies with the comment naming this story
(`ADR-0002` point 6; the precedent is `tzdata` in issue `#78`). It was never a new install, only an
**undeclared** one: `uv pip show scipy` reports `Required-by: mne` and no `pyproject.toml` named it.
The floor is 1.18 rather than the referent's `>=1.10` because the seven inherited defaults were read
against 1.18.1, and a floor below the version they were read at would be a claim nobody checked.
Licence **BSD-3-Clause**, verified from the installed
`.venv/.../scipy-1.18.1.dist-info/LICENSE.txt` against this repository's Apache-2.0 and reported in
the pull request, not asserted from memory.

**`MNE_ALLOWED` is unchanged and `ADR-0006` is not amended.** A new test asserts the list is exactly
the two names that ADR fixed, because every other check in that file would pass just as happily with
a third one added — which is the erosion the ADR's own Consequences name. `SCIPY_ALLOWED` sits
beside it with one name, and `test_every_third_party_import_in_the_package_is_a_declared_dependency`
makes the `tzdata` shape fail over **what the package imports** rather than over a list somebody
maintains.

## The numbers, with the command that produced them

```bash
uv run pytest -q
```

```text
873 passed, 4 skipped in 20.06s
```

The grid arithmetic asserted over the estimator's own output, and not restated from the entry that
verified it: **0.5 Hz, 251 bins to Nyquist**, **5** segments averaged for the 1,500-sample epoch,
**59** for the 15,000-sample reference window and **58** for `sub-003`'s truncated 14,999. The two
grids coincide exactly, which is what makes a later ratio well defined, and they carry **5 against
59** segments, which is the variance asymmetry `RF-17` inherits and this module only names.

## What this entry does not claim

No figure about `DS-003` is reported here. The suite runs on **synthetic sinusoids built in the
test**, with `data/raw/` untouched and no network reached, so what is asserted is the estimator's
arithmetic and not anything about a recording. A PSD is also not a measurement of a mental state and
is not presented as one: it is V²/Hz from samples, and every interpretation above it is a later
story's to earn.
