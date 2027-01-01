---
date: 2027-01-01
type: decision
refs: [PRD-005, RF-5, RF-18, CA-6, CA-8, "#203", "#220"]
---

# The sixth one, and the fixture that would have hidden it too

`#220` catalogues five tests written on 2027-01-01 that were right about their subject and empty
about their evidence. This is **the sixth**, found by the session investigating the other five,
and it was in a test this repository had already merged.

`tests/test_eighteen_scores.py` asserted:

```python
assert scored.declared()["quartile_method"] == QUARTILE_METHOD
```

That compares the reported string **with the constant it was read from**, so it is true whatever
the constant says. Verified rather than argued: changing `QUARTILE_METHOD` from `"linear"` to
`"lower"` left the entire suite green - **1571 passed** - while moving every interquartile range
this project will report.

## The fixture would have hidden the fix as well

The obvious repair is to check that the quartiles come from the convention the record names, on
the fixture. **Measured before writing it**, and the fixture cannot carry that check: both
synthetic participants score `0.142857...`, which is `1/7` and is chance, and every one of
`numpy`'s nine interpolations returns the same pair on two equal figures. The repair would have
been the seventh instance of the defect it was repairing.

So the check builds **eighteen figures that separate the conventions**, and
`test_the_fixture_could_not_have_shown_this` asserts the fixture's do **not** - so that a fixture
which one day stops being degenerate makes that reasoning fail loudly instead of leaving it
silently stale.

## Two assertions, because they catch different things, and each was seen to catch it

| broken on purpose | what failed |
|---|---|
| `QUARTILE_METHOD` changed to `"lower"` | `test_the_convention_is_numpys_default_written_out` |
| `quartiles` computed with `"lower"` while the constant stayed `"linear"` | `test_the_quartiles_come_from_the_convention_the_record_names` |

Neither catches the other's case, which is why both are here rather than one. The first is the
move `CA-2` already makes for the estimator's values: pinning the literal makes a change to the
convention a deliberate act that breaks a test and needs a note. The second is the one with teeth
for `CA-8` - **the record may not say one thing while the arithmetic does another** - and two
expressions of one choice drift unless something holds them together.

## What this does not fix

`#220`'s other five are untouched, and its investigation's own conclusion stands: of the five,
a mechanical check buys two. This one was found by a person reading, like the rest.

`uv run pytest`: 1571 passed, 5 skipped. `ruff check`, `ruff format --check` and `mypy` clean.
