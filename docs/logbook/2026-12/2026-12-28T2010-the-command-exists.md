---
date: 2026-12-28
type: milestone
refs: ["#139", "#138", PRD-004, RF-1, RF-2, RF-12, CA-1, ADR-0003, RNF-6]
---

# Story `#139`: `neuroprofile` exists, and nothing already written down stopped working

The first line of code of `PRD-004`, and the first executable change this repository has had since
`PRD-003` closed this morning. `uv run neuroprofile` now works and names what it can do.

```text
usage: neuroprofile <command> [arguments]

Analyse EEG recordings to study cognitive workload. Research and education only:
not a diagnostic device.

commands:
  acquire    download an approved dataset, or draft the manifest describing one
  checksums  verify that a manifest's files are the files it describes

Run `neuroprofile <command> --help` for a command's own arguments.
```

## Three decisions, each with its reason

### The wrapper knows three things about a command and no more

Its name, one line of what it does, and how to call it. Everything after the command's name goes to
that command untouched.

The alternative was to declare each command's arguments again in the wrapper. That would mean **two
descriptions of one command**, and the day they disagree the help is wrong while every test passes.
`acquire` already knows that `draft` needs an approval date and `fetch` does not.

### The split is by hand, and `argparse`'s subparsers were tried first

The obvious shape — a subparser per command with `nargs=argparse.REMAINDER` — was built and
**rejected for a reason worth recording**: the wrapper subparser answers `--help` itself.
`neuroprofile checksums --help` printed the wrapper's empty usage instead of the command's real one,
which is the single most useful thing a person can ask of a command they have not used before.

Splitting on the first word is four lines, has no such corner, and makes `--help` at each level
belong to whoever can actually answer it. Verified:

```text
$ uv run neuroprofile checksums --help
usage: neuroprofile checksums [-h] [--root ROOT] [--chunk-bytes CHUNK_BYTES]
                              manifest

$ uv run python -m neuroprofile.data.checksums --help
usage: python -m neuroprofile.data.checksums [-h] [--root ROOT]
                                             [--chunk-bytes CHUNK_BYTES]
                                             manifest
```

### `prog` became a parameter, so no usage line names an invocation the reader did not type

Both commands fixed their `prog` to the `python -m` form. Delegating without touching it would have
made `neuroprofile checksums --help` print a usage naming **a different invocation** — exactly the
kind of small untruth this repository exists to avoid.

So `main` in both modules takes `prog: str | None = None`, defaulting to the documented form. `RF-2`
holds as a property of the signature, and a test asserts that default rather than trusting it:
*calling `main` as before changes nothing.*

## `RF-12`, and one step past it

`tests/test_layer_boundaries.py` scans each module's own text, so importing `acquire` would not have
tripped it. The imports still sit **inside** the functions that run each command, so
`neuroprofile checksums` never loads the module that may reach the network at all.

That is more than `RNF-6` asks — loading a module opens no connection — and the difference is that it
is **checkable**. A subprocess runs `checksums` and reports whether `neuroprofile.data.acquire` is in
`sys.modules`. It prints `ABSENT`.

## A defect in my own tests, found by mutating them

`installed()` skips when the entry point is absent, which is right for a fresh checkout and **wrong
as the only check**. Deleting the `[project.scripts]` line turned the subprocess test into a *skip*
rather than a failure — the mutation passed in silence.

Fixed by a test that reads `pyproject.toml` itself and **cannot be skipped**. The mutation then fails
where it should:

```text
=== the entry point disappears from pyproject ===
SKIPPED [1] tests/test_cli.py:36: neuroprofile is not installed beside .../.venv/bin/python
FAILED tests/test_cli.py::test_the_entry_point_is_declared_where_packaging_reads_it
1 failed, 11 passed, 1 skipped
```

## The four mutations, each seen to fail

| Mutation | What failed |
| --- | --- |
| The entry point disappears from `pyproject.toml` | `test_the_entry_point_is_declared_where_packaging_reads_it` — **and the subprocess test skipped**, which is why that test exists |
| `prog` stops reaching the command | `test_a_command_s_exit_code_is_returned_unchanged` |
| The command's exit code is swallowed and `0` returned | `test_a_command_s_exit_code_is_returned_unchanged` |
| The import of `acquire` moves to the top of the module | `test_running_one_command_does_not_load_the_module_that_may_reach_the_network` |

Reverted, all 12 pass — twelve and not thirteen, because one test was removed on review: it
asserted that `NETWORK_ALLOWED` names the acquisition command alone, which
`tests/test_layer_boundaries.py` already asserts, and that `cli.py` is absent from it, which that
file's `test_no_module_reaches_the_network` already covers by running over **every** module of the
package. `mypy` found it first — the import of a test module from another test module does not
resolve — and the right fix was to delete a second copy of someone else's claim rather than to make
the import work.

## The canon refused the first draft, again

`tests/test_canon_size.py` rejected the `CLAUDE.md` paragraph at **8,123 bytes** against the 8,000
ceiling, and then again at 8,010 and at 8,002. The number was not raised: the paragraph was
compressed to what an arriving agent needs — that `neuroprofile` exists and that **it still reports
no table** — and `CLAUDE.md` sits at **7,991 bytes**. Second day running that this check has done its
job.

## What this story does not do

**It reports nothing.** No table, no output, no reading of a dataset. This is the door, not what is
behind it: `features` is story `#140`, and until it lands `neuroprofile` can verify checksums and
fetch an approved dataset, which is exactly what it could do before through a longer invocation.

Nothing here is a result, and `CA-7` and `CA-8` remain the owner's.
