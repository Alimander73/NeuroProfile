---
date: 2026-12-29
type: decision
refs: ["#154", PRD-003, RF-15, CA-12, "#117"]
---

# `#154`: a correction that reached the contract and not the code

On 2026-12-27 `PRD-003` corrected `RF-15`'s explanatory note: the referent inherits **seven**
`scipy.signal.welch` defaults, not eight. Counted against the signature — eleven parameters, the
referent passes `x`, `fs`, `nperseg` and `axis`, leaving `window`, `noverlap`, `nfft`, `detrend`,
`return_onesided`, `scaling` and `average`.

The correction reached the PRD. It reached `tests/test_spectra.py`, which on 2026-12-28 gained a
test reconciling all four counts that are in play — seven inherited, eight fixed by `CA-12`, nine
keys in `declared()`, ten fields in the constant.

**It never reached `src/neuroprofile/signal/spectra.py`**, which went on saying *eight* in four
places: three in the module docstring, and once inside `WELCH.source`, **two sentences after that
same string says seven**. A file that contradicts itself about a count, with the contradiction
inside one string literal.

## Why no test saw it, which is the part worth keeping

Every assertion about those counts reads **objects**: `len(WELCH.declared())`,
`dataclasses.fields(WELCH)`, the set of keywords at the call site, the parameters of
`estimate_spectrum`'s signature. The objects were never wrong. The numbers in them were right on
2026-12-27 and are right today.

The miscount lived in **prose**, and prose is not an object. This repository's whole discipline is
that a figure travels with the sentence that says what it may not claim — so a wrong sentence beside
a right figure is not a cosmetic defect here, it is the defect this project is organised against.

## What now holds it

A test that reads the module's own source text:

- it must say *seven* where it names what the referent inherits, in three places, and the **word is
  not typed in the test**: it comes from `COUNT_WORDS[len(INHERITED_FROM_SCIPY)]`, and
  `INHERITED_FROM_SCIPY` is already tied to the signature by the test beside it;
- and the English word for 8 must appear **nowhere in that file**. Blunt on purpose. `CA-12`'s
  eight is a real count about a real thing, and its place is `RF-15` or the reconciliation test,
  beside the other three, where it cannot be read as the inherited one.

Four mutations, each caught by that test alone except the last:

| Mutation | What failed |
| --- | --- |
| The docstring heading says *eight* again | `test_the_prose_of_this_module_counts_the_same_as_its_code` |
| `WELCH.source` says *eight* again | the same test, on its third assertion |
| *The other seven* becomes *The other 7* | the same test — a digit is not what a reader counts |
| `INHERITED_FROM_SCIPY` loses a parameter | that test **and** the four-counts test: the prose test then looks for *six*, which proves the count is derived and not typed |

## What did not change, and it was checked rather than assumed

**No value, no figure, no written byte.** `WELCH.source` is provenance that does not travel into the
output: `grep -c "scipy>=1.10"` is **0** in `DS-003-features-caveats.csv` and 0 in all 149,640 rows
of `DS-003-features.csv` from the 2026-12-28 run. The run was repeated after this edit and gives the
same two digests, `0091e90d…` and `a8af08bf…` — a sixth identical run.

`PRD-003` stays `done`; `RF-15` is unamended. The only thing that moved is a number in a comment,
and a test that will notice the next one.
