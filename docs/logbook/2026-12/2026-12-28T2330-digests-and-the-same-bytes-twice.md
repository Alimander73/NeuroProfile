---
date: 2026-12-28
type: milestone
refs: ["#142", "#138", PRD-004, RF-7, RF-13, CA-5, RNF-1, ADR-0003]
---

# Story `#142`: what was written can be checked, and twice gives the same bytes

```text
$ uv run neuroprofile features data/manifests/DS-003-arithmetic-8-level.yaml <root> --output data/processed/run-a
wrote 149,640 rows to data/processed/run-a/DS-003-features.csv
and 9,996 records beside it in data/processed/run-a/DS-003-features-caveats.csv
0091e90def0536e9117b529edc90387165b2eec4c37d2c45d9ecf83856630234  DS-003-features.csv  (344,544,370 bytes)
a8af08bf5ba9da9ef7417786d69d9b19a8400301b3c036caff6d01f1bc9dc288  DS-003-features-caveats.csv  (6,903,116 bytes)
digests in data/processed/run-a/DS-003-features-digests.yaml
```

The same command into `run-b`, a **second process**, printed the same two digests. Then:

```text
$ cmp data/processed/run-a/DS-003-features.csv data/processed/run-b/DS-003-features.csv
$ cmp data/processed/run-a/DS-003-features-caveats.csv data/processed/run-b/DS-003-features-caveats.csv
$ cmp data/processed/run-a/DS-003-features-digests.yaml data/processed/run-b/DS-003-features-digests.yaml
$ shasum -a 256 data/processed/run-a/*.csv
a8af08bf5ba9da9ef7417786d69d9b19a8400301b3c036caff6d01f1bc9dc288  …-caveats.csv
0091e90def0536e9117b529edc90387165b2eec4c37d2c45d9ecf83856630234  …-features.csv
```

Three silent `cmp`s: **byte-identical, digests included**, which is `CA-5`. And `shasum`, which
knows nothing about this repository, agrees with what the command wrote down.

## What the digests file is

`RF-7` asks for the `sha256` *in the same shape the manifest uses for the data it describes*, so it
is that shape and not a shape of our own:

```yaml
files:
- path: DS-003-features.csv
  bytes: 344544370
  sha256: 0091e90def0536e9117b529edc90387165b2eec4c37d2c45d9ecf83856630234
- path: DS-003-features-caveats.csv
  bytes: 6903116
  sha256: a8af08bf5ba9da9ef7417786d69d9b19a8400301b3c036caff6d01f1bc9dc288
integrity:
  tool: neuroprofile features
  total_bytes: 351447486
```

A reader who can check `DS-003` can check this with the same eyes, the same parser and the same
three keys. `pyyaml` is already a runtime dependency, so `RNF-2` is untouched.

## Three decisions, and the one that is a deliberate departure

**The digest is taken of the temporary file, before the rename.** Same bytes, and the destination
is therefore never in place unhashed. `RF-6`'s *together or neither* grew a third file with no
argument needed: all three partials, then three renames, the table last.

**The bytes are counted while hashing and not read off `stat`** — `checksums`' own doctrine, reused
rather than restated: a report that trusts the metadata of the thing it was verifying reports a
number it did not measure. `digest()` is `PRD-001`'s and is called, not copied.

**There is no date in it**, and the manifest has one. `integrity.hashed` records a human act at a
moment; this records the bytes of a file the command has just written. `RF-13` asks that the same
inputs give the same outputs, and **a date is not an input**: it would make two runs differ at
midnight and agree by luck the rest of the time, which is the worst of both. The test says so as
*these keys and no others*, so a timestamp under any name fails it.

**`tool` is a constant and never `parser.prog`.** `RF-2` keeps two ways of invoking this command
alive; two runs over the same bytes must not differ by which of them was typed.

## What determinism was already resting on, and where the test cannot see it

Nothing here had to be *made* deterministic — what this story did was **look for what was not**:

| Asked of | Answer |
| --- | --- |
| The order of participants | `read_recordings` sorts the directories and `Recordings.participants` sorts again. `tests/test_recordings.py` writes `sub-003` **before** `sub-001` and asserts the sorted pair, so the claim was already tested where it is made |
| The line terminator of the table | pinned to `\n` by `#140`, which `RNF-1` needed on two platforms |
| The line terminator of the digests | `newline=""` on the handle. Text through a plain `open` would grow `\r\n` on Windows and break `CA-5` there and nowhere else |
| Floating-point formatting | every figure is formatted by its own `declared()` with an explicit spec; nothing is `str(float)` |
| A set iterated anywhere on the path | none. `Beside` iterates `sorted(self.shared)` and otherwise dicts and tuples; the sets it holds are asked for membership only |
| A seed | none in force. `PRD-003`'s `RNF-6` already says an estimator with a random component would carry its seed into `RF-11` |

**Where the in-process test cannot see**: a set of strings iterates in the same order twice inside
one process, because `PYTHONHASHSEED` is fixed for its lifetime. So
`test_two_runs_over_the_same_epoch_give_byte_identical_files` would **pass** over an ordering that
varies between machines. What covers that is the pair of runs above, which are two processes, and
the fact that there is no set on the path to begin with. Reported rather than left implied.

**What this does not promise**: *byte-identical on two different machines*. `CA-5` says two runs,
and two runs is what is asserted. The figures come from `scipy` and `numpy` over the same bytes,
and whether those agree across platforms is not something this command can promise — it is also
not asked, here or anywhere else in `PRD-004`.

## The mutations, and which test each broke

| Mutation | What failed |
| --- | --- |
| A digest records one byte more than it read | `test_the_bytes_recorded_are_the_bytes_the_file_has` |
| A date joins the digests | `test_nothing_dated_reaches_the_digests`, and the total-bytes test with it |
| The digests file is opened with `newline="\r\n"` | `test_the_line_ending_of_the_digests_does_not_depend_on_the_platform` |
| The keys are sorted, so the manifest's order is lost | `test_the_digests_are_written_in_the_shape_the_manifest_uses` |
| The digests' partial file is left out of the cleanup | `test_no_file_survives_a_run_whose_digests_cannot_be_written` |

And the positive control, because a comparison that always passes is not a comparison:
`test_a_run_over_different_rows_does_not_give_the_same_bytes` changes one participant and the
digests differ.

## What this story does not do

**No checksum is verified before reading** — `ADR-0003` point 4 and story `#143`, so this still
reads whatever the root holds. The report on standard output is still four lines and not `RF-8`'s
walk — `#144`. Nothing here is a result.
