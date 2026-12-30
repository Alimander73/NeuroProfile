---
date: 2026-12-30
type: milestone
refs: [Q-019, Q-004, C-1, DS-003, ADR-0003]
---

# The factor is 1e6, measured on all 18, and the referent's pipeline uses one scale

## What the owner authorised, and why it needed authorising

**Downloading `ds007262` v1.0.6** — a version of `DS-003` this project has **not** adopted — for one
purpose: to check whether the dataset's own sentence, *"the EEG channels were inadvertently scaled by
10⁶"*, is literally true. Which datasets are used and under which conditions is the owner's by
`CLAUDE.md`, and a second release of an adopted dataset is a second dataset for that purpose.

**All 18 recordings, 396,009,216 bytes**, into a scratch directory outside the repository. **Nothing
entered Git** (`ADR-0003`), **every file was verified against its own `SHA256E` annex key before
being read**, and the EEG was deleted when the measurement finished. The 18 digests are at the end of
this entry, so anyone can repeat it from the published snapshot.

## How the bytes are read, which the header states and both versions share

`.vhdr` is **not** among the 38 files that differ between the snapshots, so one reading serves both:

```text
DataFormat=BINARY
DataOrientation=MULTIPLEXED
BinaryFormat=IEEE_FLOAT_32
NumberOfChannels=24
Ch1=Pz,,0.1,µV   …   Ch19=FP1,,0.1,µV
Ch20=D1,,0.1,n/a …   Ch24=D5,,0.1,n/a
```

**Channels 1-19 are the EEG** — the same 19 `Q-013` names — and **20-24 are auxiliaries**. No MNE was
used and no channel layout was assumed beyond this.

## The first program: divide one version by the other, channel by channel

```python
names = sys.argv[1].split(",")
n_ch = int(sys.argv[2])
for arg in sys.argv[3:]:
    old_path, new_path = (Path(p) for p in arg.split(","))
    old = np.fromfile(old_path, dtype="<f4").astype(np.float64)
    new = np.fromfile(new_path, dtype="<f4").astype(np.float64)
    for c in range(n_ch):
        o, n = old[c::n_ch], new[c::n_ch]
        m = n != 0.0
        r = o[m] / n[m]
        same = bool(np.array_equal(o, n))
```

### Its output for `sub-001`, unedited

```text
=== sub-001: 172704 samples x 24 channels ===
 ch name        min ratio       max ratio    median ratio  identical?
  1 Pz         999999.958      1000000.04         1000000       False
  2 Fz         999999.966      1000000.03         1000000       False
  3 Cz         999999.962      1000000.04         1000000       False
  4 T6         999999.967      1000000.03         1000000       False
  5 T5         999999.941      1000000.06         1000000       False
  6 T4         999999.969      1000000.03         1000000       False
  7 T3         999999.959      1000000.04         1000000       False
  8 F8          999999.94      1000000.06         1000000       False
  9 F7         999999.942      1000000.06         1000000       False
 10 O2         999999.954      1000000.05         1000000       False
 11 O1         999999.961      1000000.04         1000000       False
 12 P4         999999.963      1000000.04         1000000       False
 13 P3         999999.949      1000000.05         1000000       False
 14 C4         999999.955      1000000.05         1000000       False
 15 C3          999999.96      1000000.04         1000000       False
 16 F4         999999.967      1000000.03         1000000       False
 17 F3         999999.956      1000000.04         1000000       False
 18 FP2        999999.949      1000000.05         1000000       False
 19 FP1        999999.965      1000000.03         1000000       False
 20 D1                  1               1               1        True
 21 D2                  1               1               1        True
 22 D3                  1               1               1        True
 23 D4                  1               1               1        True
 24 D5                  1               1               1        True
```

**Two things are measured there and neither was assumed.** The EEG channels differ by **1e6**, the
spread being `float32` precision and nothing else — seven significant digits recovered from two of
them lands within ±0.06. And `D1`-`D5` are **bit-identical**, which is the dataset's own
*"ECG/auxiliary channels were unaffected"*, checked rather than quoted.

### And across all 18, unedited

```text
participant    samples    EEG min ratio    EEG max ratio    EEG median   D1-D5 identical
------------------------------------------------------------------------------------------
sub-001         172704        999999.94       1000000.06       1000000              True
sub-003         189126        999999.94       1000000.06       1000000              True
sub-004         193128        999999.94       1000000.06       1000000              True
sub-005         230124        999999.94       1000000.06       1000000              True
sub-006         206130        999999.94       1000000.06       1000000              True
sub-007         214158        999999.94       1000000.06       1000000              True
sub-008         384246        999999.94       1000000.06       1000000              True
sub-009         214458        999999.94       1000000.06       1000000              True
sub-010         267384        999999.94       1000000.06       1000000              True
sub-011         299502        999999.94       1000000.06       1000000              True
sub-012         198000        999999.94       1000000.06       1000000              True
sub-013         200502        999999.94       1000000.06       1000000              True
sub-014         223128        999999.94       1000000.06       1000000              True
sub-015         205530       999999.941       1000000.06       1000000              True
sub-016         284628        999999.94       1000000.06       1000000              True
sub-018         227748        999999.94       1000000.06       1000000              True
sub-019         208632        999999.94       1000000.06       1000000              True
sub-020         205968        999999.94       1000000.06       1000000              True
```

## The second program: the referent's own six lines, on the referent's own version

```python
N_CH, N_EEG, CAL, THRESHOLD = 24, 19, 1e-7, 1e-2
raw = np.fromfile(p, dtype="<f4").astype(np.float64) * CAL
eeg = np.stack([raw[c::N_CH] for c in range(N_EEG)])
centred = eeg - np.nanmedian(eeg, axis=1, keepdims=True)
p95 = float(np.nanpercentile(np.abs(centred), 95))
over = p95 > THRESHOLD
```

### Its output, unedited

```text
participant     p95 |centred| (V)   > 1e-2 ?   branch taken
------------------------------------------------------------
sub-001                 16970.888       True    uV -> x1e-6
sub-003                48182.9428       True    uV -> x1e-6
sub-004                17609.7329       True    uV -> x1e-6
sub-005                12492.2462       True    uV -> x1e-6
sub-006                32911.9695       True    uV -> x1e-6
sub-007                72739.9793       True    uV -> x1e-6
sub-008                20660.3813       True    uV -> x1e-6
sub-009                 29797.164       True    uV -> x1e-6
sub-010                 32465.014       True    uV -> x1e-6
sub-011                8147.61902       True    uV -> x1e-6
sub-012                17502.7336       True    uV -> x1e-6
sub-013                59814.6823       True    uV -> x1e-6
sub-014                5917.49448       True    uV -> x1e-6
sub-015                79086.5904       True    uV -> x1e-6
sub-016                16891.7467       True    uV -> x1e-6
sub-018                64803.4943       True    uV -> x1e-6
sub-019                42184.5965       True    uV -> x1e-6
sub-020                7580.73262       True    uV -> x1e-6
------------------------------------------------------------
distinct branches across 18 participants: ['uV -> x1e-6']
```

## What this settles

**The referent's pipeline applies one scale factor to every participant of `DS-003`, not two.** The
15-of-18 split `Q-019` was opened about is what that code does to **v1.1.0**, a version it was never
pointed at.

**And the prediction holds to the digit.** The correction written yesterday said, from arithmetic
alone, that v1.0.6's `p95` would run *"5,917 to 79,087"*. Measured: **5,917.49 to 79,086.59**. That is
worth recording not because the arithmetic was clever but because **it was written down before the
measurement could flatter it**.

## What it does not settle, and this is now the only qualification left

**The third floor is still a figure computed on `ds007262` v1.0.6**, whose EEG amplitudes its
maintainers have since corrected with *"anyone who used EEG amplitudes from an earlier version should
re-download"*. That qualification never depended on the split, stands on its own, and is in `C-1`'s
*Reporting* line where a number gets published.

Two limits recorded on 2026-12-29 are also untouched: **which held-out pairs ran** is still unknown
and still outside that repository, and **no publication has been read here**.

## The 18 digests, so this can be repeated

Fetched from `https://openneuro.org/crn/datasets/ds007262/snapshots/1.0.6/files/<sub>:eeg:<sub>_task-arithmetic_eeg.eeg`,
each `HTTP 200`, each matching the `SHA256E` key in that snapshot's annex pointer.

```text
dbeabc72983b73283a2c736134714d157fed862f7abaaa7f416d91f139c07cef  sub-001.eeg
5f18cd947d0263d6c8041c9de8bde48d927ae608e5c14aa8dd1cdadb5c98f4a3  sub-003.eeg
f2b48d0de429b4087486043f612915243f73f1cfe4ca49ccdc84da7704e2c1fb  sub-004.eeg
d348ff30838ebcb4ba9acf9ab1c1ce42eef409dc4cdb4e42c5a9959d412456ad  sub-005.eeg
9956da877e2f9de4e4872d6d593739445089e1aba21662e40199240eca562096  sub-006.eeg
520b686142f82716bf243c9132b8b6edea0120dd4af9e85954caff1b1e470849  sub-007.eeg
c5cdbaea66582447a924a9c456db0a9c17f776abc8942f0f38cbae4df71ff6ff  sub-008.eeg
7c90af9e8bdb26a89ad0de49665fe01a96bad2d3d933b95d938a8bad29a13023  sub-009.eeg
2523ec10a4534953dfc6c52508c1f2363c3cdef52731f2c6aa6a78c2dee269e9  sub-010.eeg
1793eda1a056cdd35424603d2ed69d9658c8ce1939edfd5760ff8e1ecba2c66e  sub-011.eeg
d25ffdd6d1101ee4d995aa6fa97a0c6e8d2ad6b8c11c7d59770fa4cd4a744abb  sub-012.eeg
7f7d587c6e692130b7a50f6e23c3b5da15edf37878cc0466f3d2c3a0c758ed4b  sub-013.eeg
b279a1b1a331c3ea394cd99a8f57621c30f9f985201e06527d3cf4d6ee38cba3  sub-014.eeg
285d2a1d4f4393919cc57e11e0c7c49f115b6628a94942da2fbe21a3420d387f  sub-015.eeg
6068f06cc61f99b1624f080849969af288f3192efa2b50e8878eb4b7985c0d31  sub-016.eeg
1fdf0da767bf2114874ca7236aec8af407bafcc53a47b23b2b9f00c99893e9e0  sub-018.eeg
b0f2ae1242e5e1edbae3bf467a6013691504c685198f9114d51279c44efe5e5c  sub-019.eeg
1f61f48627eff4aa24219b0f6d52a8fd9b6e9f481576c367d4db6f6428811ca9  sub-020.eeg
```

## What did not change

No code, no requirement, no criterion, no metric, and no byte of `DS-003` on this disk. `CLAUDE.md`
was not touched: it carries the rules, and nothing here changes what an agent must do.
