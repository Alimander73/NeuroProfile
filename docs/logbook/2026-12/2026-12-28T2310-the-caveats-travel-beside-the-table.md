---
date: 2026-12-28
type: decision
refs: ["#141", "#138", PRD-004, PRD-003, RF-4, RF-6, RF-13, CA-4, RF-11, Q-002]
---

# Story `#141`: no table leaves without what it may not claim

```text
$ uv run neuroprofile features data/manifests/DS-003-arithmetic-8-level.yaml <path to data/raw/DS-003>
wrote 149,640 rows to data/processed/DS-003-features.csv
and 9,996 records beside it in data/processed/DS-003-features-caveats.csv
```

Since this morning this repository could write a table. Until now it wrote one that `RF-6` would
have refused to deliver — 149,640 figures on disk and not one sentence saying what they may not
claim — and `#140` said so in its own text rather than papering over it.

## The decision, and why it is a `decision` entry and not a `milestone`

Two requirements pulled apart and the owner settled them before any of this was written.

`RF-4` said the table's columns are `ReportedFeature.declared()`'s keys, written without
reinterpretation. `RF-6` says the caveats travel in a file **beside** the table. But `declared()`
merges the caveats into every row — it was built to describe **one figure completely**, which is
what `PRD-003` needed of it — so the literal reading of `RF-4` writes the same eight sentences on
each of 149,640 rows. `#140` measured the same shape in the provenance itself: **24 of the 59
columns identical on every row**, 2,565 characters repeated 149,640 times.

**The owner's decision**: what belongs to the table is written **once, beside it**. `RF-4` and
`RF-6` were amended in `PRD-004` **before** this code existed, which is `workflow.md`'s *a decision
is written before the code that implements it*; the history table carries the row.

Alternatives weighed and not taken:

| Option | Why not |
| --- | --- |
| Leave the caveats on every row | 149,640 × 8 sentences, and `RF-6` says *in a file beside it* in as many words |
| A second file for the constants, a third for the caveats | Doubles the together-or-neither surface `RF-6` is about, and buys a reader nothing |
| One caveats file for the whole dataset | **Wrong.** The caveats are not constant: `caveat label` names *this epoch's* difficulty band and `caveat rejection` carries *this participant's* proportions. One file for all of them would be a sentence saying something false about 148,000 rows |

## What the second file is, and the measurement that shaped it

`caveat label` takes **7** distinct values over the real copy, `caveat normalisation` **18**,
`caveat rejection` **18**, `caveat estimator` **2** — `sub-003`'s truncated footing again. Only
`bands`, `unit`, `pair` and `not-a-result` are the same everywhere. So the file carries a **scope**:

```text
scope,participant,trial,key,value
dataset,,,unit,V**2
...
epoch,sub-001,1,caveat label,"the label of every row here is difficulty_range — …"
```

The join is `participant` and `trial`, which the table already carries as two of `RF-11`'s
thirteen, so the command **invents no identifier**.

`SAME_ON_EVERY_ROW` names **20** keys, every one of them measured over all 149,640 rows and not
assumed — `attenuation_source` at 536 characters, `filter_source` at 535, `cancellation` at 489 and
`label` at 227 carry most of the cost. Four more constants stay as columns on purpose: `filter`,
`filter_phase`, `rejection_criteria` and `dataset_version` are four of `RF_11_FIELDS`, and a
provenance field a reader has to look up in another file is not a column. Twenty plus four is
`#140`'s twenty-four.

`aggregation` is the twenty-fifth constant and is **absent**, which is the detail that makes the
list checkable rather than a list somebody maintains: only a region row states it, so writing it
once would say of 149,640 rows something true of 31,175. `Beside` refuses a key that **not every
row states, with the same value**, so the list cannot quietly grow one — and a key that stops being
constant on a second dataset is a refusal naming the key rather than a sidecar quietly lying about
a third of its rows.

## Verified over the two written files

Read back from disk, which is what `CA-4` asks for:

| Checked on `data/processed/` | |
| --- | --- |
| table rows | **149,640** — unchanged, the move costs no row |
| table columns | **39**, down from 59 |
| rows missing one of `RF-11`'s 13 fields | **0** |
| all 13 provenance fields still columns | **yes** |
| a column that is also written once | **none** |
| a caveat left as a column | **none** |
| rows carrying an absolute path | **0** |
| records beside the table | **9,996** — 20 at `dataset` scope, 9,976 at `epoch` |
| epochs covered by a caveat | **1,247 of 1,247** |
| distinct caveat subjects, all 8 of `RF_13_SUBJECTS` | **8** |
| table bytes | **344,544,370**, from 696,048,973 |
| both files together | **351,447,486** — **344.6 MB less than the table alone was** |

The command that produced the two files is quoted at the top of this entry. The one that read
them back, `uv run python verify.py`:

```text
"""What the two written files say, read back from the files and not from the objects."""
import csv, sys
from collections import Counter
from pathlib import Path

from neuroprofile.domain.reporting import SAME_ON_EVERY_ROW
from neuroprofile.signal.provenance import RF_11_FIELDS, RF_13_SUBJECTS

table = Path("data/processed/DS-003-features.csv")
caveats = Path("data/processed/DS-003-features-caveats.csv")

with caveats.open(encoding="utf-8", newline="") as handle:
    records = list(csv.DictReader(handle))
scopes = Counter(r["scope"] for r in records)
subjects = {r["key"] for r in records if r["key"].startswith("caveat ")}
epochs = {(r["participant"], r["trial"]) for r in records if r["scope"] == "epoch"}

rows = 0
paths = 0
missing = 0
with table.open(encoding="utf-8", newline="") as handle:
    reader = csv.DictReader(handle)
    columns = list(reader.fieldnames or [])
    for row in reader:
        rows += 1
        if any(field for field in RF_11_FIELDS if not str(row.get(field, "")).strip()):
            missing += 1
        if any("/Users/" in str(v) or str(v).startswith("/") for v in row.values()):
            paths += 1

print(f"table rows                       {rows:,}")
print(f"table columns                    {len(columns)}")
print(f"rows missing one of RF-11's 13   {missing}")
print(f"all 13 provenance fields present {all(f in columns for f in RF_11_FIELDS)}")
print(f"columns also written once        {sorted(set(columns) & SAME_ON_EVERY_ROW)}")
print(f"caveat columns in the table      {[c for c in columns if c.startswith('caveat ')]}")
print(f"rows carrying an absolute path   {paths}")
print(f"beside: records                  {len(records):,}")
print(f"beside: by scope                 {dict(scopes)}")
print(f"beside: distinct caveat subjects {len(subjects)}")
print(f"beside: every RF-13 subject      {all(f'caveat {s}' in subjects for s in RF_13_SUBJECTS)}")
print(f"beside: epochs covered           {len(epochs):,}")
print(f"table bytes                      {table.stat().st_size:,}")
print(f"beside bytes                     {caveats.stat().st_size:,}")
print(f"both together                    {table.stat().st_size + caveats.stat().st_size:,}")
```

## `CA-4` is two tests and not one

Story `#122` of the previous epic learned this the hard way: a check that asks the caveats how many
they are **survives a requirements list that shrinks along with the caveat**. So there are two, and
they fail for different reasons:

- `test_the_file_beside_the_table_names_every_subject_rf_13_requires` reads the file and finds each
  of `RF_13_SUBJECTS` **by name**, with the sentence equal to the caveat's own `stated()`.
- `test_the_file_beside_the_table_carries_eight_caveats` asserts the **literal eight**. If
  `RF_13_SUBJECTS` loses one, the first test passes over the shortened list and this one fails.

A third guards the degenerate pass: a file of eight labels and no sentences would satisfy both, so
`test_a_caveat_in_the_file_is_the_sentence_and_not_only_its_name` asks `caveat label` for
`difficulty_range`, for *never experienced load* and for `Q-002`'s name.

## The mutations, and which test each broke

| Mutation | What failed |
| --- | --- |
| The table is renamed as soon as its rows are written, before the caveats | 3, among them `test_neither_file_is_written_when_the_one_beside_the_table_is_refused` — **the artifact `RF-6` forbids, produced on purpose** |
| A key no row states is accepted instead of refused | `test_a_key_a_row_does_not_state_is_refused` |
| A key the rows disagree about is flattened to the first value | `test_a_key_the_rows_disagree_about_is_refused` |
| The caveats are recorded once per row instead of once per epoch | 3, including both halves of `CA-4` |
| One caveat is dropped on the way to the file | 5, including both halves of `CA-4` |
| `filter` joins the keys written once | 5, first `test_a_provenance_field_is_never_written_once` |
| `aggregation` joins the keys written once | 11, first `test_nothing_declared_is_lost_between_the_two_files` |

The single-file writer went with the change rather than staying as dead code: the command writes a
pair, and a test exercising a path the command no longer takes is a test of nothing.

## What this story does not do

No digests and no determinism guarantee — `#142`. **No checksum is verified before reading**:
`ADR-0003` point 4 requires it and `#143` is where it lands, so this still reads whatever the root
holds. The report on standard output is still two lines and not `RF-8`'s walk — `#144`.

Nothing here is a result. `CA-7` and `CA-8` are the owner's, and `CA-8` now covers two files.
