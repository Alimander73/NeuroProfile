---
date: 2026-12-13
type: decision
refs: [PRD-002, ADR-0006, ADR-0002, ADR-0001, RF-1, CA-7, RNF-2]
---

# Story `#58`: the samples can be read, and MNE is only allowed through two doors

The first byte of signal this repository has ever read. `src/neuroprofile/data/brainvision.py`
takes the `Recording` that `PRD-001` produces and returns a frozen `Samples`: a `numpy` array of
`(channels, samples)` in volts, with the channel names, the sampling rate and the unit beside it.
25 tests, on a BrainVision triplet **written by the fixture** — header, markers and a binary of
known values — with the expected array computed in the test rather than pasted into it (`RNF-5`).

## MNE is in, and the boundary is a test

`ADR-0006` decided it and this story spends it: `mne.io.read_raw_brainvision` is called **here and
nowhere else**, and `#61` will add the filter. `tests/test_layer_boundaries.py` now carries a fourth
rule beside the filesystem, platform and network ones — **only the modules in `MNE_ALLOWED` may
import MNE** — with the same shape of positive control as the others. *A boundary written only in
prose is not a boundary.*

**Seen to fail before merge**, which for this rule meant writing a real offender: a
`src/neuroprofile/signal/__init__.py` that imports `mne` and takes a `Path`. Two rules fired at once
and both messages are the right ones — `CA-5`'s *"touches the filesystem: line 3: imports pathlib"*
and the new *"imports MNE"*. That is the issue's third required failure, *a signal module given a
path instead of an array*, caught by the two rules that exist for it. The probe module was deleted.

## What the dependency actually costs, measured

| Measured | Result |
| --- | --- |
| Licence | **BSD-3-Clause**, read from the installed `LICENSE.txt` (*"Copyright 2011-2025 MNE-Python authors"*), not from memory — permissive and compatible with this repository's Apache-2.0 |
| Packages in the environment | **10 → 39** |
| `uv.lock` | **+841 lines** |
| What came with it | `matplotlib`, `scipy`, `numpy`, `tqdm`, and **`pooch`**, which brings `requests`, `urllib3` and `certifi` |

That last row is the one worth naming. MNE brings a **downloader** into the environment, and
`RNF-2` says no module of this layer reaches the network. The requirement is still true of our code
and this is what keeps it true: **`pooch` and `mne.datasets` are now in the network check's banned
list**, so no file of ours can import them. The limit of that check is the same as the others' — it
reads our source, not the environment, and nothing stops a transitive import at runtime.

`numpy` is declared in `pyproject.toml` on its own, with its reason, rather than inherited from
MNE's requirements: `brainvision.py` names it, so `ADR-0002` point 6 says this task declares it.

## `mypy` strict against a library with no types

Measured: `mne` ships **no `py.typed`**, so `import mne` under `--strict` is
`error: Skipping analyzing "mne": module is installed, but missing library stubs or py.typed
marker`. `CLAUDE.md` says *strict, no per-file exceptions*, so where that exception lives was the
owner's to choose. **He took option B on 2026-12-13**: a single
`# type: ignore[import-untyped]` on the one line that imports MNE.

Why B over a `[[tool.mypy.overrides]]` entry (**A**) or hand-written stubs (**C**): B puts the
exception exactly where `ADR-0006` draws the boundary, it **expires by itself** — with
`warn_unused_ignores` on, the day MNE ships `py.typed` the suite fails for an ignore that is no
longer needed — and it leaves an unauthorised `import mne` in some other module still failing, which
is the point of the ADR. **A** would have been a standing permission for every future import; **C**
would have had mypy check our calls against a stub asserting what we believe the signature to be.

## What the reader refuses, and the one that nothing else would catch

A header is a set of **claims about a binary**, and BrainVision makes none of them true. Five are
checked: the declared variant (`BINARY`, `MULTIPLEXED`, `IEEE_FLOAT_32`, declared in
`DS003_BRAINVISION` with its provenance), the channel count against the binary's exact size, the
sampling rate against the sidecar `PRD-001` already read, the channel names against `channels.tsv`,
and a `DataFile` that points anywhere but beside the header — *a header is data from outside this
repository, and this reader builds no path out of it.*

The second one earned the story. Seen to fail with the size check removed, on a header that is
**internally consistent** — four channel rows, `NumberOfChannels=4` — over a binary holding three
channels' worth of samples: `Failed: DID NOT RAISE SamplesError`. **MNE reads it and returns an
array.** Every sample lands in the wrong channel, the shape looks right, a number comes out. The
rate check was seen to fail the same way, and the first attempt at the size fixture was *corrected*
rather than kept: it declared four channels while listing three, which MNE refuses by itself with a
`RuntimeError` about the channel table, so it was proving someone else's check.

And one thing the tests found rather than asserted: MNE reads a `VECTORIZED` header **without
complaining** and lays the same bytes out in another order, so the values differ and nothing looks
wrong. `test_the_declared_shape_is_a_parameter_and_not_a_constant` now shows both halves — the
declaration refuses the variant, and a different declaration accepts the same file and returns
different numbers.

## `macos-latest` is back on the pull-request matrix

`ADR-0002`'s second amendment names `numpy`, `scipy`, `torch` and `mne` one by one as the trigger,
and ends *"this list is the reason they will know to"*. It fired today, so the conditional in
`ci.yml` is gone and the matrix is three platforms on every event.

`ADR-0001` is **amended with a dated note** rather than left stale: its sentence said macOS *"is not
in the pull-request matrix"*, which is now false, while its conclusion is unchanged and matters more
than ever — macOS is **not a required check and must not become one**, because the fifteen-minute
queue and the zero-step cancellation that were measured on 2026-12-08 have not changed. The three
required checks are now a **subset** of what a pull request runs, deliberately.

## What this does not leave behind

No epoch, no filter, no feature, no number. `#60` cuts the windows — and now has `RF-10` and
`CA-10` from this morning's `Q-015` to honour — `#61` applies the filter with its phase, `#62`
counts dropped samples and `#63` refuses the leaky fit. Nothing is rejected and nothing is
resampled: the rate is reported, never changed.
