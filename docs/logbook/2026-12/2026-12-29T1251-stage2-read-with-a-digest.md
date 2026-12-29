---
date: 2026-12-29
type: note
refs: [Q-018, ADR-0006, PRD-002, RF-7, C-1, DS-003, "#153", "#109"]
---

# The referent's `stage2` was read with a digest, and nothing removes DC before its band-pass

Issue `#153` asked one narrow thing: **does `analysis_pipeline/stage2_preprocess.py` subtract the
channel mean before filtering?** The answer is **no**, and the file says so at a line number. This
entry records the reading and nothing else: **no requirement changes, no line of `src/` changes, no
question opens or closes here.** It is the procedure
[`2026-12-23T1012-stage4-read-first-hand.md`](2026-12-23T1012-stage4-read-first-hand.md) followed
for `stage4`, applied to `stage2`.

It also repairs a citation and reports **two findings the issue did not ask for**, both of which
are the owner's and neither of which is acted on here.

## What was fetched

```bash
curl -sS -L -o stage2_preprocess.py \
  https://raw.githubusercontent.com/LMBooth/Arithmetic_Workload_Estimation/main/analysis_pipeline/stage2_preprocess.py
```

**34,678 bytes, 879 lines**, `sha256
78a402563a7e091a26e3e5b6f40996e7f9c95c81c42322a0c22c769e3c5c1ada`, **`HTTP 200`**, fetched
**2026-12-29** from the default branch **`main`** (`default_branch` read from
`https://api.github.com/repos/LMBooth/Arithmetic_Workload_Estimation`, which also reports
`private: false` and `pushed_at 2026-06-08T10:19:31Z`). The repository's licence is **CC0-1.0**,
read from the same API's `/license`, which is why the quotations below are unrestricted.

Three further files were fetched the same way, because the answer is not in `stage2` alone:

| File | Bytes | `sha256` | Why it is here |
| --- | --- | --- | --- |
| `analysis_pipeline/eeg_units.py` | 2,162 | `fc2de0865c1739c6714d7eafef591e1f37a869b1c6b21234f7ba8df505cae8cf` | **the only thing that touches the EEG between reading and filtering** |
| `analysis_pipeline/config/pipeline_unified_classic_nn_baseline_preproc.yaml` | 6,241 | `4c52c633daa3da4e60a441711eeb8f286a6b4ffe13be9650cbf337181f34ef8d` | what the comparable run actually overrode |
| `requirements.txt` | 210 | `57fccd52100395180f40b5bba1fc57b75f28102c3135727a1909baa5dba20655` | which MNE the defaults below resolve against |

All four were downloaded into the session scratchpad and **never into this repository**. Line numbers
below are these copies'. **Every block of the referent's code is fenced ```text, not ```python, and
was extracted literally by line number rather than retyped** — indentation included. The convention
comes from the `stage4` entry: a quotation a style tool may edit is not a quotation. Since
2026-12-24 `pyproject.toml` also excludes `docs/**/*.md` from the formatter, with that incident as
its stated reason, so the fence is now belt and braces rather than the only guard — and it stays,
because it is what makes a quotation of somebody else's source visible as one.

## The citation this repairs, before anything else

The 2026-12-13 reading that
[`ADR-0006`](../../architecture/adr/0006-mne-as-a-tool-not-the-architecture.md) rests on records
`stage2_preprocess.py` as *"34,678 B, obtained and read"* and records **no `sha256`** — not in
[that entry](2026-12-13T1141-adr-0006-mne-as-a-tool.md), not in the ADR, not in `PRD-002` §8. So the
zero-phase finding `RF-7` and the whole *declared equals applied* discipline stand on could not be
pinned to a specific copy of the file.

**Today's fetch is 34,678 bytes — the same count, to the byte.** The digest above is now on the
record, and the 2026-12-13 reading is attached to a copy that can be checked. *Stated as the limit it
is:* an identical byte count is **strong evidence and not proof** that the bytes are identical, since
no digest was taken then to compare against. What is proved is that the file read today has the size
the file read then had, and that everything the 2026-12-13 entry concluded is true of **this** copy —
verified below rather than carried forward.

## 1 — Nothing removes DC before the band-pass, and the file says where

The EEG path runs from line **374** to line **505**. Between reading the recording and filtering it,
**exactly two things touch the EEG**, and neither removes DC.

**Line 377** reads the recording; **line 382** copies it and picks the EEG channels; **line 383** is
the only call that modifies samples before the filter:

```text
            raw_eeg._data, eeg_scale_info = ensure_eeg_data_in_volts(raw_eeg._data)
```

**Lines 390-402**, the notch and the band-pass, whole and verbatim:

```text
            if args.eeg_notch_hz > 0 and args.eeg_notch_hz < (raw_eeg.info["sfreq"] / 2.0):
                raw_eeg.notch_filter(
                    freqs=[args.eeg_notch_hz], picks="eeg", verbose="ERROR"
                )
            if str(args.eeg_filter_method).strip().lower() == "iir_butter":
                raw_eeg.filter(
                    l_freq=args.eeg_l_freq,
                    h_freq=args.eeg_h_freq,
                    picks="eeg",
                    method="iir",
                    iir_params={"order": int(args.eeg_butter_order), "ftype": "butter"},
                    verbose="ERROR",
                )
```

So, by line:

- **No mean subtraction.** `grep -n "np\.median\|np\.mean\|nanmedian\|\.mean("` over the whole file
  returns seven lines: 144 (a time step), 183-184 (heart-rate summaries), 191 (a robust scale of the
  **filtered ECG**), 242-243 (a median across the 19 channels' standard deviations, inside
  bad-channel detection, which subtracts nothing from any signal) and **518**. **Line 518 is the only
  place in the file where a central value is subtracted from a channel of samples, and it is the
  ECG.**
- **No detrend.** `grep -c "detrend"` returns **0** in `stage2_preprocess.py` and **0** in
  `eeg_units.py`.
- **No high-pass before the band-pass.** The only thing before it is the **notch at line 391**, a
  band-stop at `--eeg-notch-hz`, **default 50.0** (line 707), which the condition at line 390 enables
  at `DS-003`'s 250 Hz. A band-stop at 50 Hz leaves DC in its passband; it removes mains, not DC.
- **The band-pass itself is the high-pass**, `l_freq` **default 2.0** (line 720), `h_freq` **40.0**
  (line 721), `--eeg-butter-order` **3** (line 717), `--eeg-filter-method` **`iir_butter`** (line
  711). The run profile's `stage2` block sets exactly those four keys and nothing else (profile lines
  42-46), so the comparable run is the defaults. In steady state DC is not in that filter's passband
  — which is `Q-018`'s point 1, now read rather than assumed.
- **Nothing after it removes DC either, before the data leaves the stage**: bad-channel detection
  (line 410), montage (415), interpolation (418-423), **average reference (426)** and optional ICA
  (428) all run *after* the filter. The average reference removes the across-channel mean at each
  time point, which is not a per-channel temporal mean and not a pre-filter operation.
- **No resampling and no crop on the EEG path.** `grep -n "resample\|\.crop("` returns only the
  pupillometry resampling.

## 2 — What the centring actually is, and the trap `#153` was right to name

Issue `#153` warned that `detrend="constant"` inside Welch is not the same thing as subtracting the
channel mean from the recording. **The same trap is set a second time, in `stage2`'s own log**, and
it is worth writing down because the names invite exactly the wrong reading.

`stage2` writes two fields into its per-subject metadata, **lines 491-492**:
`demeaned_p95_abs_input` and `demeaned_p95_abs_output_volts`. A reader who met those names and went
no further would conclude the EEG was demeaned. **It was not.**

`eeg_units.py` **lines 12-21**, whole and verbatim:

```text
def _center_by_channel(data: np.ndarray) -> np.ndarray:
    arr = np.asarray(data, dtype=np.float64)
    if arr.ndim == 1:
        return arr - np.nanmedian(arr)
    if arr.ndim == 2:
        return arr - np.nanmedian(arr, axis=1, keepdims=True)
    lead_dim = arr.shape[0]
    reshaped = arr.reshape(lead_dim, -1)
    centered = reshaped - np.nanmedian(reshaped, axis=1, keepdims=True)
    return centered.reshape(arr.shape)
```

Three things about it, each at a line:

1. **It is the per-channel `nanmedian`, not the mean** (lines 15, 17, 20). Even where it is applied
   it is not the operation `#153` asked about.
2. **Its result is a local variable used to compute one statistic.** `infer_eeg_scale_to_volts` calls
   it at **line 29** and immediately reduces it, **lines 29-30** and **40-45**:

   ```text
       centered = _center_by_channel(data)
       finite = np.abs(centered[np.isfinite(centered)])
   ```

   ```text
       p95_abs_input = float(np.nanpercentile(finite, 95))
       scale_factor = 1.0
       input_unit = "V"
       if p95_abs_input > float(p95_abs_sanity_threshold_v):
           scale_factor = MICROVOLT_TO_VOLT
           input_unit = "uV"
   ```

   The centred array exists only to decide **whether the input is volts or microvolts**, against
   `EEG_P95_ABS_SANITY_THRESHOLD_V = 1e-2` (line 8). It is centred *so that* a large DC offset cannot
   fool that test — the centring is in service of the unit check, not of the signal.
3. **The centred array is never returned and never filtered.** `ensure_eeg_data_in_volts`,
   **lines 65-71**, whole and verbatim:

   ```text
       scale_factor = float(info["scale_factor_to_volts"])
       if scale_factor == 1.0:
           return data, info

       arr = np.asarray(data)
       scaled = (arr.astype(np.float64, copy=False) * scale_factor).astype(arr.dtype, copy=False)
       return scaled, info
   ```

   What comes back is either **the original object untouched** (line 67) or **the original multiplied
   by a scalar** (lines 70-71). A scalar multiplication does not move the mean to zero; it scales the
   offset along with everything else. So `demeaned_p95_abs_input` is **a statistic about a demeaned
   copy, not evidence that anything was demeaned** — precisely the conflation `#153` exists to avoid,
   met in a second place and in a form the issue did not anticipate.

**And the file settles it beyond argument by doing the operation elsewhere.** The ECG path, **lines
518-520**, whole and verbatim:

```text
            centered = raw_vals - np.median(raw_vals)
            broad = _apply_bandpass(centered, sfreq_val, args.ecg_broad_l_freq, args.ecg_broad_h_freq)
            peak = _apply_bandpass(centered, sfreq_val, args.ecg_peak_l_freq, args.ecg_peak_h_freq)
```

**The same file centres the ECG before filtering it and does not centre the EEG.** That is not an
omission that has to be inferred from an absence: the operation is present, named, and applied to one
modality and not the other. **This is not an ambiguous file**, and the answer to `#153` does not
depend on a parameter set elsewhere or on an MNE default.

## 3 — `Q-018`'s closure stands as written, and now on evidence rather than beside it

[`Q-018`](../../science/open-questions.md) closed on **option A** on 2026-12-28, and its own words
record the state honestly: the comparability question was *"not answered, only no longer in the way"*.
It is now answered.

| | |
| --- | --- |
| Does the referent subtract the channel mean before filtering? | **No** — §1 above, lines 374-402 |
| Does this pipeline? | **No** — `filtering.py` hands `mne.filter.filter_data` the raw volts, as `Q-018` records |
| So option **C** would have | **diverged from the referent**, as `Q-018` suspected and could not verify |

**A is confirmed, and the reason it was right is now measured instead of assumed.** `Q-018` declined
C on the transient measurement and carried *"the unverified comparability risk with the referent's
`stage2_preprocess.py` on top of that"*. **That risk was real**: C would have introduced a
pre-filter operation the referent does not perform, which is `Q-014`'s option B argument — breaking
comparability less visibly than changing the filter would — in its exact form.

**Nothing reopens.** A was the cheapest option and it is also the one that matches the referent, so
the two reasons point the same way. `Q-018` stays closed, `PRD-003` stays `done`, and no figure
moves.

## 4 — The zero-phase finding, verified on this copy rather than carried forward

`ADR-0006` turns on one claim: *MNE's `method="iir"` is zero-phase by default*, so the referent's
four Butterworth numbers identify a **squared** magnitude response. The referent passes **no `phase`
argument** (lines 395-402). Resolved against the MNE installed in this repository:

```bash
uv run python -c "import mne, inspect; print(mne.__version__, inspect.signature(mne.io.BaseRaw.filter).parameters['phase'].default)"
```

| Measured | Result |
| --- | --- |
| `mne.__version__` here | **1.13.2** |
| `BaseRaw.filter` default `phase` | **`zero`** |
| What `mne.filter._iir_filter` dispatches to at `phase="zero"` | **`scipy.signal.sosfiltfilt`**, padded `reflect_limited` |
| `construct_iir_filter({"order": 3, "ftype": "butter"})`, no `output` key | returns **`sos`**, `padlen` **209** |
| The same with this repository's explicit `"output": "sos"` | **identical `sos`** (`np.array_equal` → `True`), `padlen` **209** |

So the referent's `iir_params` and this repository's differ by one key that **changes nothing**: MNE
1.13.2 already defaults that path to second-order sections, so both produce the same filter and both
reach `sosfiltfilt`. **`ADR-0006`'s footing is firmer than it was**, not narrower: the application
matches, and not only the four numbers. `RF-7` is unchanged.

*The limit, stated:* `requirements.txt` says **`mne>=1.6`, unpinned**, so the row above is what those
arguments resolve to **here**, at 1.13.2. This entry has **not** verified that the `output` default
and the `phase` default have been the same across every release since 1.6 — the same caveat the
`stage4` entry made for `scipy`.

## 5 — A finding `#153` did not ask for: three of the referent's five exclusions do not match

This repository states, in three places, that the referent's `stage2` does *"no ICA, no
interpolation, no re-referencing, no notch, no resampling"* — `PRD-002` §3's note, `docs/README.md`,
and the 2026-12-11 entry. On 2026-12-13 that claim was **corrected for ICA alone**, with the reason
recorded: it had rested on a config block holding only filter keys, and *"a `stage2` config block
holding only filter keys did not mean the stage only filters"*. **The same reasoning applies to three
more of the five, and was not applied.** Read today:

| Claim | What the file does | Where | Does it hold? |
| --- | --- | --- | --- |
| no ICA | `--run-ica`, `action="store_true"`, **off** by default; profile does not set it | 735, 428-429 | **holds** — as corrected 2026-12-13 |
| no resampling | nothing resamples EEG | `grep` | **holds** |
| **no notch** | `--eeg-notch-hz` **default 50.0**, condition true at 250 Hz, profile does not disable it → **the notch runs** | 707, 390-393 | **does not hold** |
| **no interpolation** | `--eeg-interpolate-bads` carries **`default=True`**, with `--no-eeg-interpolate-bads` to switch it off; profile does not | 722-734, 418-423 | **does not hold** — it acts whenever `_detect_bad_eeg_channels` (237-249) returns a channel |
| **no re-referencing** | `set_eeg_reference("average", projection=False)`, **behind no flag at all** | 426 | **does not hold** |

The notch is the **opposite** of the ICA case and that is why it was missed: ICA was a capability
*off* by default, so the conclusion survived the correction. The notch is a capability **on** by
default, so the conclusion does not.

```text
            raw_eeg.set_eeg_reference("average", projection=False, verbose="ERROR")
```

**Observation and inference, labelled.** *Observation:* the comparable run applies a 50 Hz notch and
an unconditional average reference, and interpolates any channel its own detector flags, while this
pipeline does none of the three. *Inference, and only that:* `PRD-002` §3's exclusions are therefore
**a divergence from the referent** rather than a match with it, which is the opposite of the
comparability argument on which the owner kept them on 2026-12-11. **Whether that matters for `C-1`
is not established here** and is not this entry's to settle: it bears on what the **0.269** figure is
a figure about, and `PRD-002` is `done`, so changing §3 is a change of scope — the PRD first, and the
decision the owner's.

## 6 — A second finding, measured: the referent rescales 15 of `DS-003`'s 18 participants and not the other 3

`ensure_eeg_data_in_volts` is a heuristic with a threshold, and on **this dataset it does not take
the same branch for every participant.** Measured on the real downloaded copy, all 18 recordings,
reading each with MNE and applying `eeg_units.py` lines 16-17 and 40-45 **reimplemented literally**
— the referent's module was **not** imported, because it is downloaded code and this measurement does
not run it:

**Both programs of this section are quoted whole, with their unedited output, at the end of this
entry.**

| Measured | Result |
| --- | --- |
| `p95` of \|centred\| across the 18 participants | **0.005917488 to 0.079086600 V** |
| The threshold it is compared against | **1e-2 V** (`eeg_units.py` line 8) |
| Participants inferred **`uV`** and multiplied by **1e-6** | **15 of 18** |
| Participants inferred **`V`** and returned **unchanged** | **3** — `sub-011` (0.00815), `sub-014` (0.00592), `sub-020` (0.00758) |
| Distinct scale factors applied across one dataset | **two**: `1e-06` and `1.0` |

**Why the threshold is straddled at all**, measured on `sub-001`: MNE applies the header's own
calibration — `Resolution 0.1`, `Unit µV` — so `get_data()` is the bytes times **1e-7** exactly
(`min = max = median = 1e-07` over every non-zero sample of `Pz`). The bytes run to 1.46e7, so MNE
returns values up to **1.46 V**, which is the offset `Q-018` measured as 1,461,507.6 µV. After
median-centring, what is left is drift, and the drift's `p95` lands on either side of 10 mV
depending on the participant.

**Observation and inference, labelled.** *Observation:* the referent's own pipeline applies a
**per-participant, data-dependent 10⁶ scale factor** to the EEG of 15 of `DS-003`'s 18 participants
and not to the other 3. This pipeline applies **no data-dependent scaling at all**:
`data/brainvision.py` refuses to guess a unit, carries one unit per channel, and says so in terms —
*"a module that silently changes the unit of a measurement is the quietest way to be wrong by a
factor of a million"*. *Inference, and only that:* a heuristic meant to catch a mislabelled unit
appears to be tripped by drift instead, which would make the referent's absolute band power
(`eeg_abs_*`, V² by `RF-15`'s `scaling="density"`) differ by **10¹²** between those two groups of
participants, while its relative features, its three ratios and its spectral entropy — all
normalised — would be untouched.

**What this entry does not claim.** It does **not** claim this affected the published **0.269**.
Which features the published model consumed, and whether anything downstream re-standardises them per
participant, is `stage5` and `stage6` — **unread here**. It does not claim the referent is wrong; it
records what the code does on these bytes and stops. **It changes nothing.**

**Where it now lives.** On the owner's instruction, this finding was filed as issue **`#160`** on
2026-12-29, with its measurement and three ways to close it: `wontfix`, a question in
[`open-questions.md`](../../science/open-questions.md), or reading `stage5` and `stage6` first-hand.
**Which of the three is the owner's**, and the issue recommends without deciding. Nothing in this
repository changes until he answers.

## The two programs of §6, with their unedited output

Neither is committed: both were written to the session scratchpad and run from the repository root
with `-I`, so that nothing is imported from the directory holding the downloaded files. **The
referent's `eeg_units.py` is not imported by either** - it is downloaded code, and its six decisive
lines are reimplemented literally instead, which the source below marks. The EEG stays out of Git
(`ADR-0003`): both programs only read, and `data/raw/DS-003` is reached by an argument.

### Which branch the unit inference takes, per participant

```
uv run python -I <scratchpad>/measure_units_branch.py <path to data/raw/DS-003>
```

```
"""Which branch of the referent's unit inference DS-003 takes.

The two operations below are a literal reimplementation of the referent's
eeg_units.py lines 12-21 (per-channel nanmedian centring) and lines 40-45
(the 95th percentile of |centred| against 1e-2 V). The referent's own module
is NOT imported: it is downloaded code and this program does not run it.
"""

from __future__ import annotations

import sys
from pathlib import Path

import mne
import numpy as np

EEG_P95_ABS_SANITY_THRESHOLD_V = 1e-2
MICROVOLT_TO_VOLT = 1e-6

root = Path(sys.argv[1])
vhdrs = sorted(root.glob("sub-*/eeg/*_task-arithmetic_eeg.vhdr"))
print(f"participants found: {len(vhdrs)}")
print(f"{'subject':10s} {'max|DC| V':>14s} {'p95|centred| V':>16s} {'scale':>10s} {'unit':>6s} {'same object':>12s}")
rows = []
for vhdr in vhdrs:
    raw = mne.io.read_raw_brainvision(vhdr, preload=True, verbose="ERROR")
    raw.pick("eeg")
    data = raw.get_data()
    # eeg_units.py lines 16-17
    centred = data - np.nanmedian(data, axis=1, keepdims=True)
    # eeg_units.py lines 30, 40
    finite = np.abs(centred[np.isfinite(centred)])
    p95 = float(np.nanpercentile(finite, 95))
    # eeg_units.py lines 41-45
    scale = MICROVOLT_TO_VOLT if p95 > EEG_P95_ABS_SANITY_THRESHOLD_V else 1.0
    unit = "uV" if scale != 1.0 else "V"
    max_dc = float(np.max(np.abs(np.nanmedian(data, axis=1))))
    # eeg_units.py lines 66-67: scale_factor == 1.0 returns the SAME object
    same = scale == 1.0
    rows.append((p95, scale))
    print(f"{vhdr.parts[-3]:10s} {max_dc:14.6f} {p95:16.9f} {scale:10.1e} {unit:>6s} {str(same):>12s}")

p95s = [r[0] for r in rows]
scales = {r[1] for r in rows}
print()
print(f"p95|centred| across all participants: min {min(p95s):.9f} V, max {max(p95s):.9f} V")
print(f"threshold: {EEG_P95_ABS_SANITY_THRESHOLD_V:.0e} V")
print(f"largest p95 as a fraction of the threshold: {max(p95s) / EEG_P95_ABS_SANITY_THRESHOLD_V:.6f}")
print(f"distinct scale factors chosen: {sorted(scales)}")
```

Unedited output:

```
participants found: 18
subject         max|DC| V   p95|centred| V      scale   unit  same object
sub-001          1.463977      0.016970900    1.0e-06     uV        False
sub-003          1.337508      0.048182935    1.0e-06     uV        False
sub-004          1.364685      0.017609750    1.0e-06     uV        False
sub-005          0.134408      0.012492247    1.0e-06     uV        False
sub-006          1.223594      0.032911975    1.0e-06     uV        False
sub-007          1.417417      0.072740050    1.0e-06     uV        False
sub-008          0.315513      0.020660375    1.0e-06     uV        False
sub-009          1.303346      0.029797095    1.0e-06     uV        False
sub-010          1.110552      0.032464950    1.0e-06     uV        False
sub-011          0.295604      0.008147625    1.0e+00      V         True
sub-012          1.306704      0.017502805    1.0e-06     uV        False
sub-013          1.286138      0.059814676    1.0e-06     uV        False
sub-014          0.305218      0.005917488    1.0e+00      V         True
sub-015          1.166992      0.079086600    1.0e-06     uV        False
sub-016          0.242382      0.016891750    1.0e-06     uV        False
sub-018          1.028309      0.064803511    1.0e-06     uV        False
sub-019          1.222795      0.042184591    1.0e-06     uV        False
sub-020          0.299687      0.007580737    1.0e+00      V         True

p95|centred| across all participants: min 0.005917488 V, max 0.079086600 V
threshold: 1e-02 V
largest p95 as a fraction of the threshold: 7.908660
distinct scale factors chosen: [1e-06, 1.0]
```

### What factor MNE applies between the `.eeg` bytes and `get_data()`

```
uv run python -I <scratchpad>/check_mne_cal.py \
  <path to data/raw/DS-003>/sub-001/eeg/sub-001_task-arithmetic_eeg.vhdr
```

```
"""What factor MNE applies between the .eeg float32 bytes and get_data()."""
from __future__ import annotations
import sys
from pathlib import Path
import mne
import numpy as np

vhdr = Path(sys.argv[1])
eeg = vhdr.with_suffix(".eeg")
raw = mne.io.read_raw_brainvision(vhdr, preload=True, verbose="ERROR")
n_ch = len(raw.ch_names)
flat = np.fromfile(eeg, dtype="<f4")
bytes_arr = flat.reshape(-1, n_ch).T.astype(np.float64)
mne_arr = raw.get_data()
print("channels:", n_ch, "| bytes shape:", bytes_arr.shape, "| mne shape:", mne_arr.shape)
ch0 = raw.ch_names[0]
print("first channel:", ch0)
print("bytes[0, :4]:", bytes_arr[0, :4])
print("mne  [0, :4]:", mne_arr[0, :4])
nz = np.abs(bytes_arr[0]) > 0
ratio = mne_arr[0][nz] / bytes_arr[0][nz]
print("ratio mne/bytes, first channel: min %.6g max %.6g median %.6g" % (ratio.min(), ratio.max(), np.median(ratio)))
print("per-channel median ratio:", np.round([np.median(mne_arr[i][np.abs(bytes_arr[i])>0] / bytes_arr[i][np.abs(bytes_arr[i])>0]) for i in range(min(5, n_ch))], 12))
print()
print("bytes median per channel (first 5):", np.round(np.median(bytes_arr[:5], axis=1), 3))
print("mne   median per channel (first 5):", np.round(np.median(mne_arr[:5], axis=1), 9))
```

Unedited output:

```
channels: 24 | bytes shape: (24, 172704) | mne shape: (24, 172704)
first channel: Pz
bytes[0, :4]: [1674774.    1675184.5   1675624.125 1675114.75 ]
mne  [0, :4]: [0.1674774  0.16751845 0.16756241 0.16751147]
ratio mne/bytes, first channel: min 1e-07 max 1e-07 median 1e-07
per-channel median ratio: [1.e-07 1.e-07 1.e-07 1.e-07 1.e-07]

bytes median per channel (first 5): [ 1535281.562 14639768.5   13107562.     3868888.25   2266016.   ]
mne   median per channel (first 5): [0.15352816 1.46397685 1.3107562  0.38688882 0.2266016 ]
```

## What this reading does not license

**It is evidence about four files on one branch on one day, and nothing more.**

- **It is not proof that this is the code behind the published figure.** `main` was fetched today;
  which commit and which invocation produced any published result is unknown here.
- **It is not a claim about the publication.** No paper, figure or table was read.
- **It decides nothing.** `Q-018` stays closed on A, `PRD-002` stays `done` with §3 as written,
  `ADR-0006` is amended with a dated note and **not edited**, `RF-7` and `RF-15` are untouched, and
  no option under §5 or §6 above is adopted. Both are the owner's.
