---
date: 2026-12-30
type: milestone
refs: ["#175", "#176", "#174", "#139", PRD-004, Q-009, Q-010, RF-6, RF-16]
---

# The suite can read a recording, and the command's success path is walked by a test at last

Both issues opened this afternoon ended at the same sentence: **no fixture in this repository builds
a readable `DS-003` recording.** It exists now, in `tests/conftest.py`, and the first thing it turned
up is what its absence had been hiding.

## What was not tested, and nobody had noticed

```
grep -rn "EXIT_OK" tests/
```

`EXIT_OK` appears in `tests/test_checksums.py` and **nowhere in any test of `neuroprofile
features`**. Every automated test of that command asserted a *refusal* — a checksum that does not
match, a recording that verifies and cannot be read. `PRD-004`'s criteria were ticked by running the
command on the real 900 MB copy by hand, which is exactly what `CA-6` forbids a test from leaning on,
so the success path had no test at all. Not a gap anybody chose: there was no recording to walk.

## What the fixture is

19 channels of 20 µV sine at 250 Hz, 180 s, **6 files and 3,422,363 bytes** verified against a
manifest whose every digest is computed from the bytes it describes. Synthetic and saying so: a
figure computed on it is a figure about a sine. What it reproduces is the **shape**, and every piece
of that shape is a decision already recorded — `RF-16`'s 19 channels so `REGIONS` assigns 19 of 19,
`DS003_BRAINVISION`'s binary variant, µV in the header because MNE converts and `filtering.py`
requires volts, seven bands because `DS003_DIFFICULTY` declares seven, the dataset's own typo in
`started_tutorial_artihmetic`, a 60 s baseline after it, and **a cue row six seconds before the
window it labels** because `Q-009` says the underscored row is the input box and not the question.

It walked on the first run. Measured, from the run itself:

| | |
| --- | --- |
| epochs considered | **9** — 2 tutorial cues and 7 main ones, `Q-010`'s footing `INCLUDED` |
| rejected | **0**, every band reported including the six that lost nothing |
| rows | **1,080** = 9 x 120, and 120 = (19 channels + 5 regions) x 5 bands |
| columns | **39**, the same as the real run |
| records beside | **92** |
| trial 1's window | `[16000, 17500) = 1500 samples [64.000000, 70.000000) s at 250 Hz` |
| trial 3's verdict | `5 dropped of 1500 (limit 35), 14.1 uV RMS (limit 100)` |

That last row is `RF-6` doing its job: the fixture annotates 5 lost samples at 96 s, the first main
cue is at 100 s, and the count lands in `[94, 100)` **and in no other window**.

## Three decisions, and what each refuses

**It is a `conftest.py`.** Story `#139` settled that a test module does not import another and that
the answer is not to make the import work. `conftest.py` is the one place pytest shares a fixture
from without an import, so it is the only arrangement that gives two modules the same recording
without reopening `#139`. **No `tests/__init__.py` was added** — that would be making the import
work, which is the thing that was refused.

**The expected figures are read from the fixture's own files, never imported from it.** The tests
parse the `events.tsv` and `channels.tsv` the fixture wrote, with this repository's own reader, and
derive 9 epochs, 7 bands, 19 channels and 5 dropped samples from them. Importing the constants would
have been the same refusal wearing a different hat, and deriving them is the stronger assertion
anyway: a fixture that changes changes the expectation with it instead of failing three modules away.

**The fixture is session-scoped and therefore read-only.** Building it writes 3.4 MB and walking it
takes seconds; a test that wants to sabotage a file must copy the tree first. Stated in its
docstring rather than left as a trap.

One line outside the fixture: `test_no_test_builds_a_path_into_the_repositorys_own_raw_data` globbed
`test_*.py` and would not have seen `conftest.py` — the one file where a path into the real copy
would spread furthest. It reads it now.

## Seen to fail, and what the mutation surfaced

The rule this fixture exists to protect is `Q-009`'s, the one that **looked right** for most of
2026-12-10. Anchoring the epoch on the row that carries the label — `calc_start = outcome.onset_s -
CALC_SECONDS` — and running the new module:

```
uv run pytest tests/test_features_command.py -q   →   6 failed
```

**All six.** The first of them not by an assertion but with
`ProvenanceError: trial 1 of sub-001: this epoch holds 1000 samples and PRD-002 guarantees 1500`,
which is a guard deep in `signal/provenance.py` catching the mutation before any figure is written.

And that traceback is a **third instance of `#176`'s family, this time demonstrated rather than
argued**: `ProvenanceError` is not caught by the command either, so a run that trips that guard ends
in a stack trace. `#176` was opened on `FilterError` from reading the source; now there is a fixture
that can make the failure happen. Reported here and **not fixed**: which refusal types the command
catches is the owner's decision, `#175` and `#176` are both open on it, and widening a catch in
passing is what both issues say not to do.

## What did not change

**Nothing in `src/`.** No requirement, no criterion, no metric, no model, no split. The suite goes
from 1,238 to **1,244 tests**, `uv run pytest -q` in 28.49 s, `ruff` and `mypy` clean.
