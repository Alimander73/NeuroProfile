---
date: 2026-12-10
type: milestone
refs: [PRD-001, DS-003, Q-003]
---

# 18 and not 20, with every route back to 20 closed

## What landed

Story `#29`. Two modules, because stories `#29` and `#30` read three BIDS tables between them and
the strictness belongs in one place:

| File | What it is |
| --- | --- |
| `src/neuroprofile/data/tsv.py` | a strict reader for BIDS' tab-separated tables. Shared with `#30` |
| `src/neuroprofile/data/participants.py` | the cohort, and the two participants who look like they are in it |

Requirement `RF-7`, part of `RF-6`, criterion `CA-3`. **260 tests, up from 207.**

## The trap, and the one line that closes it

`DS-003`'s datasheet, under *Risks for this project*:

> **20 recorded, 18 released.** `sub-002` and `sub-017` were excluded by the providers, and **they
> remain in `participants.tsv`** with `analysis_included=false`. A pipeline that reads
> `participants.tsv` and does not filter on that column will silently include two participants the
> providers rejected.

**Silently** is the whole problem. Nothing raises, nothing is red, and every number computed from
that cohort is wrong by two participants out of twenty — which on a dataset whose binding
constraint is *ten trials per band per participant* is not a rounding error.

So the property a pipeline reaches for is filtered:

```python
@property
def identifiers(self) -> tuple[str, ...]:
    return tuple(p.id for p in self.included)
```

Nothing is thrown away: `excluded` is there, because the datasheet records the exclusions as
*documented and reversible*. But reaching the rejected participants takes **asking for them by
name**, which is the right amount of friction. A pipeline that says "the participants" gets
eighteen.

## Three refusals, because each lenient alternative rebuilds the trap

| Refused | Why not the lenient reading |
| --- | --- |
| A `participants.tsv` with **no** `analysis_included` column | Reading it as *"everybody is included"* produces **exactly the trap's wrong answer**, by a different route. A dataset with no exclusions says so with a column of `true` |
| An inclusion value this reader does not recognise | Defaulting an unreadable value to "in" is the trap again |
| `n/a` inclusion | Unknown inclusion is not inclusion |

And a fourth: a table where **every** row is excluded is refused. A cohort of zero is not a cohort,
and `Q-003`'s splits cannot be made from it — `validation.py` already raises on fewer than two
groups, and failing at the reader says why instead of saying *"needs at least two units"* three
layers later.

## What was deliberately **not** refused

**Demographics.** `age`, `sex` and `handedness` come back as the strings the file holds, with
`age_years` parsed beside them only when the value unambiguously is an integer.

The alternative was considered and rejected in both directions. **Refusing** an age of `20-25`
would lose an entire cohort over a covariate. **Coercing** it would invent a midpoint. A reader
whose job is to report what the dataset contains does neither, and the raw value is always there.

This is the same rule the TSV reader applies to everything: **nothing is coerced.**
`difficulty_range` holds values like `0.6-1.5`, and a reader that guesses types either mangles that
or refuses it — which story `#31` would then have to work around.

## What the TSV reader is strict about, and the one that matters most

**A ragged row is an error.** Read leniently, a row with one missing field shifts every value after
the gap into the wrong column. Nothing fails; an `age` lands in `sex` and a handedness in
`analysis_included`, and *that* is a route back to twenty nobody would look for.

Also refused: an empty field (BIDS spells absence `n/a`, so a blank is a file somebody edited), a
blank line between records, a repeated or unnamed column, and a header with no records.

## Seen to fail, by mutation

| Mutation | Result |
| --- | --- |
| `identifiers` stops filtering — the trap, reinstated | **7 failed**, criterion `CA-3`'s test among them |
| A missing `analysis_included` column no longer refuses | **1 failed** |
| An unrecognised inclusion value returns `True` | **1 failed** |
| The ragged-row check removed from the TSV reader | **2 failed** |

The last row taught something the first three did not. With the explicit check gone, the failure
came from `zip(..., strict=True)` as an **uncaught `ValueError`**, not as a `TableError`. So the
explicit check is not redundant with `strict=True`: `strict=True` is what stops a ragged row from
being read, and the explicit check is what turns a crash into a problem with a line number and a
reason. Both, and the mutation is what showed the difference.

## What is wrong in this module on purpose, and how it will be found

`TRUTHY` and `FALSY` — `true/yes/1` and `false/no/0`, case-folded — are **not read from the real
file.** `DS-003` is not downloaded, and its datasheet quotes the value as `analysis_included=false`
without saying how the file spells it.

This is written in the module's own comment, because the direction of the error is chosen: a
spelling this list does not know is **refused loudly**, so criterion `CA-8` — the owner running the
reader against the real copy — either matches one of these or fails with the value in the message.
What it will never do is quietly include somebody.

## What was measured

| Claim | Command |
| --- | --- |
| Suite and contract, **260 passed** (207 before) | `uv run --frozen pytest -q` |
| Lint, format, types clean | `uv run --frozen ruff check .`, `ruff format --check .`, `mypy` → no issues in 20 source files |
| The four mutations above each failed the tests that cover them | `uv run --frozen pytest -q -k …` per mutation, tree restored and `git status` verified |
| Canon within its ceiling | `wc -c CLAUDE.md` → **5515** of 8000 |
| This entry's timestamp | `date "+%Y-%m-%dT%H%M %Z"` → `2026-12-10T1200 CET` — read, not estimated |

## What was deliberately not done

- **No new dependency.** `csv` is in the standard library and reads tab-separated files with
  `delimiter="\t"`. `pandas` would have been a 30 MB dependency to split strings on tabs.
- **The 18 is not in the code.** Nowhere. The cohort size is whatever the file says, and a test
  asserts the reader reports five for a five-row fixture. **The code must be able to contradict the
  datasheet, or neither of them can ever be checked** — which is criterion `CA-8`'s entire purpose.
- **No sessions, channels or recordings.** Story `#30`, which is why `tsv.py` is shared rather than
  folded into `participants.py`.
- **The per-modality 13–15 participant sets were not implemented.** `PRD-001` §3 put them out of
  scope and §8 recorded why: ingestion rejects nobody, and importing the publication's quality
  control here would make the first number this project produces a number it inherited. The
  providers' own `analysis_included` is a different thing — it is in the dataset, not in a paper.
- **`DS-003`'s datasheet was not edited.** It is right, and this module is now capable of proving
  it wrong, which is better than agreeing with it.

## Pending

| Pending | Owner |
| --- | --- |
| `DatasetDOI`: a `source.doi` field in the template, or `RF-1` read as already satisfied | the owner, before story `#33` |
| `ADR-0003` approval to download `DS-003`, with the two modality choices | the owner |
| Confirming the `analysis_included` spelling against the real file | criterion `CA-8`, the owner |
| Whether the factory gets an orchestrator | the owner |
| Stories `#30`, `#31`, `#32` | whoever starts them |
| `DS-004`, still owed before any COG-BCI ingestion | whoever writes it |
