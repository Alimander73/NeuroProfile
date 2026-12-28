---
date: 2026-12-28
type: milestone
refs: ["#143", "#138", PRD-004, ADR-0003, RF-10, RF-11, CA-6, Q-007, PRD-001]
---

# Story `#143`: nothing is read unverified, and no rejected epoch reaches the table

`ADR-0003` point 4 has been in force since 2026-12-08: *a pipeline refuses to run on a file whose
checksum does not match its manifest; a mismatch is an error, never a warning.* Until today the
reporting command read whatever the root held, and `#140` and `#142` both said so in their own text
rather than leaving it to be discovered.

## The refusal, on the real copy, without touching a byte of it

The data is not editable — `ADR-0003` keeps it outside Git and nothing here writes to `data/raw/`.
So the demonstration goes the other way round: **one character of one digest in a copy of the
manifest**, pointed at the real directory.

```text
$ uv run neuroprofile features <a copy of the manifest with one digit changed> <path to data/raw/DS-003> --output /tmp/should-not-exist
neuroprofile features: DS-003: nothing was read, because 1 file(s) do not match the manifest
(ADR-0003 point 4: a mismatch is an error, never a warning); .bidsignore: digest differs -
expected 49d45866eaa03a57fa139f81d956d22fd8ee5a489908c0b8d48b9c8dfe9a2798,
computed 39d45866eaa03a57fa139f81d956d22fd8ee5a489908c0b8d48b9c8dfe9a2798

$ echo $?
2
$ ls /tmp/should-not-exist
ls: ...: No such file or directory
```

**The output directory was never created.** That is a stronger statement than *the table is
absent*, and it is the one `CA-6` is after: nothing was read and nothing was written.

## And the verified run, which is the same run as before

```text
$ uv run neuroprofile features data/manifests/DS-003-arithmetic-8-level.yaml <root> --output data/processed/run-143
wrote 149,640 rows to data/processed/run-143/DS-003-features.csv
and 9,996 records beside it in data/processed/run-143/DS-003-features-caveats.csv
0091e90def0536e9117b529edc90387165b2eec4c37d2c45d9ecf83856630234  DS-003-features.csv  (344,544,370 bytes)
a8af08bf5ba9da9ef7417786d69d9b19a8400301b3c036caff6d01f1bc9dc288  DS-003-features-caveats.csv  (6,903,116 bytes)
digests in data/processed/run-143/DS-003-features-digests.yaml

real	1m50.323s
```

**The same two digests as `#142`'s two runs**, which makes three runs now, and the first of them on
a command that hashes 209 files and 900,160,531 bytes before it reads one. The whole run, the
verification included, is **1 minute 50 seconds** with the files in the page cache — `#141`'s first
run of the same pipeline took twelve minutes cold, which is the honest range and the reason `RNF-7`
says the run is allowed to be slow.

## Where the gate is, and why not in the command

In `data/dataset.py`, in `open_dataset`, **above** the line that calls `read_recordings`. Three
reasons, in the order they decided it:

- `read_recordings` opens every sidecar under the root. A verification below that line would be a
  verification after the first file was read, which is not what the ADR says.
- `open_dataset` is where two command-line strings become a dataset, so every consumer this layer
  grows is verified without remembering to be. An `OpenDataset` **exists only on the far side of
  the check**, and a reader of that type does not have to ask.
- `PRD-001`'s `require_verified` is **called, not reimplemented** — which `RF-10` asks for in as
  many words, and which is the only arrangement in which the two can never disagree about what
  verified means.

**There is no flag to skip it.** A pipeline that can be asked to trust its input is one that will
be, and a test asserts the signature rather than the intention: `open_dataset(manifest, root)` and
nothing else, so a `verify=False` added later fails a test instead of passing review.

What the refusal adds to `require_verified`'s own is the **failures, each named**: a missing file, a
file of the wrong length and a file of the wrong digest are three outcomes with three different
fixes, which is `PRD-001`'s `CA-2` carried into this layer rather than flattened to *verification
failed*.

## `RF-11`: the rejected epoch, and the difference between absent and refused

The 13 epochs `Q-007` rejects on the real copy have never reached a figure — `screen` runs before
anything is computed from a sample, and `reported_tables` builds its tables from
`screened.survivors`. What this story adds is the **test at this layer**, and it is two claims, not
one:

- **Absent**: an epoch whose RMS is over `Q-007`'s 100 µV limit — by amplitude, not by a flag the
  test sets — contributes **no row**, and the rows and the count agree because both come from the
  same run (`len(rows) == kept × 120`). The proportion travels **per band**, which `Q-007`'s rule
  requires and no total can replace.
- **Refused**: a rejected epoch offered to the reporting path raises, **with the reason it was
  rejected for**. `screen` cannot build that survivor, so the test assembles one by hand: a refusal
  no input can reach would be worse than no refusal, and `#122` established that shape.

The mutation that shows the two are different: **`screen` keeps the epochs it rejected**. The rows
test fails, the agreement test fails — and the third fails with a `ProvenanceError` rather than a
wrong number, because the path takes a `Survivor` and `feature_table_of` refuses one that was
rejected. A table of rejected epochs is not something this pipeline can write by mistake; it is
something it can only refuse.

## The mutations, and which test each broke

| Mutation | What failed |
| --- | --- |
| Verified **after** reading instead of before | `test_nothing_is_read_when_a_checksum_does_not_match`, which is the only one that could see it |
| A mismatch becomes a warning and the run continues | 6, every refusal in the file |
| The refusal stops naming which file and why | 4, including the one that reads the command's own output |
| `screen` keeps the epochs it rejected | 3, one of them by refusal rather than by count |

## What this story does not do

It does not change `Q-007`'s thresholds or anything in `signal/rejection.py`: **35 dropped samples
or 100 µV RMS**, closed 2026-12-22, consumed here. It does not report the verification on standard
output — `OpenDataset.verified` carries the bytes read and `RF-8`'s walk is `#144`, the last story
of this epic. Nothing here is a result.

One thing it found and did not fix, because `PRD-004` §3 says a change in `signal/` or in a layer
this consumes is a finding and not a change: **a recording that verifies and is still unreadable
leaves a traceback**, not a refusal. `read_samples` raises its own error and the command does not
catch it. It is outside every `RF` of this PRD — the manifest's whole point is that this cannot
happen to a verified copy — and it is reported here so the next PRD can decide.
