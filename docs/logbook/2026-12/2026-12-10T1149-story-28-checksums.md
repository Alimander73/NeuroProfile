---
date: 2026-12-10
type: milestone
refs: [PRD-001, ADR-0003, DS-003]
---

# Verification exists, and a missing file stopped being the same problem as a corrupt one

## What landed

Story `#28`. `src/neuroprofile/data/checksums.py` — the command
`data/manifests/_template.yaml` has named in its `integrity.tool` field since 2026-12-07 and that
did not exist until today:

    uv run python -m neuroprofile.data.checksums data/manifests/DS-003-arithmetic-8-level.yaml

Requirement `RF-5` and `RNF-5`, criteria `CA-1` and `CA-2`. **207 tests, up from 185.**

## Four outcomes, not a boolean, and that is criterion `CA-2`

`ADR-0003` point 4 says a mismatch is *"an error, never a warning"*. It does not say what kind of
error, and the kinds have different causes and different fixes:

| Outcome | What it usually means | What you do about it |
| --- | --- | --- |
| `ok` | — | — |
| `missing` | an interrupted download, or a wrong `--root` | fetch again |
| `size differs` | a truncated or appended file | fetch again |
| `digest differs` | **the provider re-released the data, or the disk is lying** | re-read the manifest's version, and `ADR-0003`'s own warning that a withdrawn dataset cannot be recovered |

A single *"verification failed"* collapses all of this. The last row is the one that matters: it is
the only outcome that can mean the dataset itself changed under a published version, which is the
risk `ADR-0003` records as *"to watch"* and cannot mitigate.

So `Outcome` has four values. Criterion `CA-2` asked for missing to be distinguishable from
mismatching; what it got is three distinguishable failures.

## The size is checked before the digest, and that is not an optimisation

A file whose length already disagrees with the manifest **cannot** match it. Hashing it is work
with a known answer.

`ADR-0003` records that *"computing `sha256` over 202 GB is slow"* and asks for the cost to be
stated rather than hidden. The cheapest honest saving is not reading what is already known to be
wrong, and the test asserts the saving rather than trusting it: a file of the wrong length must
report `bytes_read == 0`.

It also changes what the failure *says*. `size differs: the manifest says 3410 byte(s), the file
has 3415` names the contradiction. A digest mismatch on the same file would have said only that two
64-character strings differ.

## The bytes are counted, not taken from `stat`

`RNF-5` asks the command to report its own runtime. `digest()` returns the digest **and the number
of bytes it actually read**, and the report sums those.

The alternative was `path.stat().st_size`, and it is wrong for a narrow reason worth keeping: a
cost report that takes its number from the metadata of the thing it was verifying is reporting a
number it did not measure. The whole point of this module is that the metadata might be lying.

## The known-answer test, which is the control the rest of the file needs

Every digest in `tests/test_checksums.py` is **computed in the fixture**, never pasted — a test
that pastes its expected digest proves that two copies of one constant agree.

That leaves a gap the whole file would have fallen into: if the module computed some *other* digest
consistently, every test would still pass. So one test is a known answer — the published `sha256`
of zero bytes, `e3b0c442…52b855`. It is the only hardcoded digest in the file and it is there for
the opposite of the usual reason.

## Seen to fail, by mutation

Four rules removed one at a time, the suite re-run, all restored and the tree verified clean:

| Mutation | Result |
| --- | --- |
| A missing file reports `digest differs` (collapses criterion `CA-2`) | **4 failed**, including the one that compares the two scenarios |
| The digest comparison becomes `if False` (criterion `CA-1`) | **3 failed** |
| The size check becomes `if False and …` | **2 failed**, including the one asserting nothing was read |
| `hasher.update(chunk[:-1] or chunk)`, breaking the chunked read | **1 failed** — and the zero-byte known-answer test **passed** |

The last row is the useful one. The known-answer test alone did **not** catch a broken chunk loop,
because an empty file never enters the loop; the large-file test did, by hashing the same payload at
`chunk_bytes=7` and at twice its length and requiring both to agree. **A known-answer test and a
chunking test cover different defects, and this is the measurement that says so** rather than an
assumption that one implies the other.

## A layout decision this story had to take, and it was small but real

`ADR-0003` point 2 keeps the bytes under `data/raw/`. It does not say how two datasets share that
directory, and the command needs a default root.

**One directory per dataset identifier: `data/raw/DS-003/`.** The identifiers are the one naming in
this project that is *"never reused and never renumbered"*, while a provider accession (`ds007262`)
is the provider's to change. A flat `data/raw/` collides the moment two datasets both contain a
`sub-001`, and `DS-001` and `DS-003` both do. `--root` overrides it, which is what every test uses.

## Three exit codes, because "nothing to verify" is not "verified and failed"

`0` every file matches · `1` some failed · `2` the manifest is unusable.

The third is separate on purpose. A `ManifestError` or an unreadable file means the thing being
trusted could not be read at all, so no verification happened — reporting that as a verification
failure would make a typo in a path look like a corrupt dataset.

## What was measured

| Claim | Command |
| --- | --- |
| Suite and contract, **207 passed** (185 before) | `uv run --frozen pytest -q` |
| Lint, format, types clean | `uv run --frozen ruff check .`, `ruff format --check .`, `mypy` → no issues in 16 source files |
| The four mutations above each failed the tests that cover them | `uv run --frozen pytest -q -k …` per mutation, tree restored and `git status` verified |
| The digest of zero bytes is the published one | `tests/test_checksums.py::test_the_digest_of_zero_bytes_is_the_published_one` |
| Canon within its ceiling | `wc -c CLAUDE.md` → **5406** of 8000 |
| This entry's timestamp | `date "+%Y-%m-%dT%H%M %Z"` → `2026-12-10T1149 CET` — read, not estimated |

## What was deliberately not done

- **No new dependency.** `hashlib` is in the standard library.
- **No progress bar, no parallel hashing, no resume.** 202 GB would want all three; the dataset in
  scope is 1.92 GB and the subset smaller. `ADR-0003` asks for the cost to be *stated*, which the
  summary line does; optimising a cost nobody has measured is the thing `budgets.yaml` refuses to do
  with numbers.
- **The command was not run against a real dataset**, because nothing has been downloaded and
  `ADR-0003` point 5's approval has not been given. Criterion `CA-8` is the owner's, and it is where
  this command meets real bytes for the first time.
- **No manifest was written**, and the `DatasetDOI` question from `#27` is still open — see below.
- **`require_verified` was not wired into anything**, because there is no pipeline yet. It exists so
  that requirement `RF-5`'s *"no pipeline function accepts a file that has not passed"* has a single
  function to pass through, and it raises rather than returning a flag so that ignoring it takes an
  explicit `try`.

## Pending

| Pending | Owner |
| --- | --- |
| `DatasetDOI`: a `source.doi` field in the template, or `RF-1` read as already satisfied | the owner, before story `#33` |
| `ADR-0003` approval to download `DS-003`, with the two modality choices | the owner |
| Whether the factory gets an orchestrator, which is what would make an agent possible | the owner |
| Stories `#29` to `#32`, none of which is blocked | whoever starts them |
| `DS-004`, still owed before any COG-BCI ingestion | whoever writes it |
