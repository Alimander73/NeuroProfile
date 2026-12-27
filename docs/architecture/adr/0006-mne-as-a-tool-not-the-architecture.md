# ADR-0006 — MNE as a tool, not as the architecture

- **Status:** accepted
- **Date:** 2026-12-13
- **Accepted 2026-12-13** by the owner. From this line on the decision is immutable: it is
  superseded, or amended with a dated note, never edited.

## Context

Story `#58` of `PRD-002` was opened `blocked`, because nothing in this repository can read a sample
and the way that is fixed shapes every layer after it. `CLAUDE.md` reserves structural change to the
owner, so the option was put rather than taken. `ADR-0002` point 6 — a task declares the dependency
it needs, with the reason in its pull request — does **not** cover adopting a framework that would
appear in every signature downstream.

**What exists.** `PRD-001` reads BrainVision *metadata* — 24 channels of which 19 EEG, the sampling
rate, the reference — from the `*_eeg.json` sidecar and `*_channels.tsv`, and never opens the
`*_eeg.eeg` binary. `pyproject.toml` declares **one runtime dependency, `pyyaml`**.

**What `DS-003` is**, measured across all 18 participants on 2026-12-13: `DataFormat=BINARY`,
`DataOrientation=MULTIPLEXED`, `BinaryFormat=IEEE_FLOAT_32`, `NumberOfChannels=24`,
`SamplingInterval=4000.0` µs — **250 Hz**, confirmed against the sidecar's `SamplingFrequency`. The
header is 49 lines and 1,131 bytes, written by `pybv 0.7.6`; every binary divides exactly by
channels × 4 bytes. A reader for *this* variant is genuinely small, and that was never in doubt.

**What decides it is not the reader.** `analysis_pipeline/stage2_preprocess.py` of the reference
pipeline was obtained and read on 2026-12-13. It reads BrainVision with
`mne.io.read_raw_brainvision(..., preload=True)`, and it filters with MNE's own IIR path:

```python
raw_eeg.filter(..., method="iir", iir_params={"order": 3, "ftype": "butter"})
```

MNE's `method="iir"` applies the filter **zero-phase** by default — forward and backward — which
**squares the magnitude response**. Measured consequence at the band edges: at 40 Hz a single pass
leaves 50.0 % of power and a zero-phase pass 25.0 %; at 50 Hz, −6.83 dB becomes −13.65 dB.

Therefore **"Butterworth, order 3, 2.0-40.0 Hz" does not identify a filter.** It identifies four
numbers that two different filters share. `Q-013` adopted those four values *for comparability* with
the only `C-1` figure this project has to beat, so a filter with the same numbers and a different
application defeats the reason the decision was taken — and does it invisibly, producing a plausible
number about a differently-shaped signal. That is the failure mode of 2026-12-10 wearing another
costume.

## Options considered

**1. A minimal BrainVision reader of our own, plus `numpy`, and our own filter.** The reader part is
real: the format is an INI header and interleaved `float32`, uniform across all 18 participants, and
a reader that refuses any other variant would be small and auditable. Rejected **as a whole**,
because the reader was never the risk. Matching the referent's filter requires either using theirs or
proving equivalence against theirs, and proving equivalence requires having it installed anyway — so
this option does not avoid the dependency, it only forfeits the guarantee. Kept as the fallback in
`#58`'s issue with the condition it would have carried: `#61` demonstrates equivalence with MNE as a
test-time reference.

**2. MNE-Python as the project's EEG backbone**, with `Raw`, `Epochs` and `Info` as the working
types and much of `PRD-002` becoming its configuration. Rejected: `PRD-002` §3 excludes precisely
what MNE is most valuable for — ICA, interpolation, re-referencing, rejection — and two of its
non-functional requirements push the other way. `RNF-1` says `src/neuroprofile/signal/` takes arrays
and returns arrays, and `RNF-6` demands bit-identical epochs, which is auditable over arrays and
opaque over framework objects.

**3. MNE as a tool at two named points, stopping at the array boundary (chosen).**

Also considered and rejected: deciding this in `#58`'s pull request under `ADR-0002` point 6. A
dependency that only two functions may touch, with a boundary a test enforces, is a structural rule
about where it may appear — and rules about structure belong in an ADR, not in a pull request body
that nobody re-reads.

## Decision

**MNE-Python enters the dependencies, and it may be called from exactly two places.**

1. **Reading** (`#58`): `mne.io.read_raw_brainvision` to obtain the samples, which leave MNE
   immediately as a `numpy` array together with the channel names and the sampling rate. The array
   is what travels.
2. **Filtering** (`#61`): MNE's `filter(method="iir", iir_params={"order": 3, "ftype": "butter"})`
   with `RF-7`'s band, so that **the application matches the referent and not only its four
   parameters**. The output declares the phase alongside the four values, because a parameter set
   that does not say how it was applied is the ambiguity this ADR exists to remove.
3. **No MNE object crosses into `src/neuroprofile/signal/`**, and **a test asserts it** — the same
   shape of boundary as `PRD-001`'s `CA-5`, which asserts that only `src/neuroprofile/data/` touches
   files. A boundary that is written only in prose is not a boundary.
4. **`macos-latest` returns to the pull-request matrix in the same pull request** as the dependency.
   This is not a courtesy: `ADR-0002`'s second amendment names `numpy`, `scipy`, `torch` and `mne`
   one by one as the trigger, because platform-specific wheels, BLAS backends and numerical
   differences are what a single-platform run cannot see. Today the pull-request matrix is Ubuntu and
   Windows only.

   > ***Noted 2026-12-27: that last sentence is stale, and this point is already satisfied.*** It was
   > written on 2026-12-13, the same day story `#58` removed the conditional from `ci.yml` because
   > this very trigger had fired for **`mne` and `numpy`** — so the pull-request matrix has been the
   > three platforms since then, and **`scipy`'s arrival on 2026-12-27 in story `#117` required no
   > change**. What `ci.yml` was amended for that day is the opposite end: macOS leaves **`push` to
   > `main`**, which no decision ever asked for and which the conditional's removal had reinstated as
   > a side effect. Measured over the last 14 runs, the macOS job got a runner in 7 and was cancelled
   > unassigned in 7, which is why `main` carried a red run with every other job green. **macOS on
   > the pull-request matrix is not the same thing as macOS in the gate**: it is not a required
   > check, `ADR-0001` and `ci.yml` both say it must not become one, and making it one is the
   > owner's decision and would cost what those 7 cancellations say it would.
5. **MNE's licence is verified against this repository's Apache-2.0 in `#58`'s pull request**, and
   recorded there. It is not asserted here from memory.

## Consequences

**Good**

- The one comparison this project has — the referent's `C-1` figure — stays honest, because the
  filter is the referent's filter and not four numbers that resemble it.
- `ADR-0002` anticipated this: its Context already names `mne` 1.13.2 and `numpy` 2.5.5, and records
  that `numpy` is the constraint fixing the Python version. This confirms that toolchain decision
  rather than straining it.
- `RNF-1` and `RNF-6` survive intact, because what leaves the two call sites is an array.
- The project does not inherit a framework's opinion about what an epoch is, at the one moment in its
  life when it is deciding exactly that.

**Bad, or to watch**

- **The dependency tree grows from one package to a scientific stack.** `uv.lock` will change out of
  all proportion to the code that uses it. Both options brought `numpy`, so this is a difference of
  degree, not of kind — but the degree is large.
- **Two call sites is a rule, and rules erode.** The temptation to reach for `mne.Epochs` once MNE is
  installed is exactly the drift point 3's test exists to catch. If that test is ever deleted, this
  ADR is decoration.
- **CI gets slower and more fragile** once macOS is back on every pull request, which is the point of
  having it rather than a side effect.
- **This ADR says nothing about later layers.** Whether feature extraction uses MNE, `scipy`, or
  neither is the feature PRD's decision, and `Q-014` is open. Two call sites means two, today.

  > ***Noted 2026-12-22.*** `Q-014` closed that day with option **D**, and this point is unchanged:
  > the question decided **which bands may be computed and what each feature must carry**, not what
  > computes them. Which library the feature PRD uses is still that PRD's decision, and **two call
  > sites still means two**. What the closure adds for whoever writes it is that the attenuation it
  > must carry comes from `MEASURED_RESPONSE` in `signal/filters.py` — measured, and on our side of
  > the boundary this ADR draws.

  > ***Noted 2026-12-24: the decision this point reserved has been taken, and this ADR is unchanged
  > by it.*** `PRD-003` §8 D closed with **`scipy`** — `RF-18` — so **no third call site exists and
  > none is asked for**. The reason is this ADR's own argument rather than convenience: the referent
  > computes its spectrum with `scipy.signal.welch` and uses MNE **once**, to read a `.fif`, so
  > matching the *application* and not only the parameters points at `scipy` here exactly as it
  > pointed at MNE for the filter. **Two call sites still means two**, `MNE_ALLOWED` is unchanged,
  > and a third is still an amendment and still the owner's. What `PRD-003` adds beside this
  > boundary, by analogy and not by widening it, is that `scipy` is itself called from **one named
  > place** and asserted there — it crosses nothing into `signal/`, since it takes and returns numpy
  > arrays.
- **`PRD-002` §3's exclusion of artifact handling is now a choice, not an absence.** `stage2` does
  import `mne.preprocessing.ICA` and run `fastica`; it is gated by `--run-ica`, off by default, and
  the baseline profile does not set it. So the comparable run had none — but with MNE installed, ICA
  is one call away, and the exclusion holds only while somebody keeps choosing it.
