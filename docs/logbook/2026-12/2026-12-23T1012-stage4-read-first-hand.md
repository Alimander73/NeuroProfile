---
date: 2026-12-23
type: note
refs: [PRD-003, ADR-0006, Q-012, Q-014, Q-017, DS-003]
---

# The referent's `stage4` was read, and it is `scipy.signal.welch` with a 2 s segment and a plain subtraction

`PRD-003` §8 question A says in terms that this file's *"PSD code has not been read here, and nothing
in this document describes it"*, and makes reading it the precondition of its own recommendation.
Three of §8's four questions wait on that reading. It has now happened. **This entry records what
the file does and nothing else**: no option is adopted, no question is answered, `PRD-003` stays
`draft`, and `Q-012` and `Q-014` are untouched. It is the procedure `ADR-0006` followed for
`stage2`, applied to `stage4`.

## What was fetched

```bash
curl -sS -L -o stage4_extract_features.py \
  https://raw.githubusercontent.com/LMBooth/Arithmetic_Workload_Estimation/main/analysis_pipeline/stage4_extract_features.py
```

**45,073 bytes, 1,236 lines**, `sha256
57ff65f5dcee6a16f12e944d68422c88c9c3188d1a923faa19902efd2ccf5757`, `HTTP 200`, fetched 2026-12-23
from the default branch `main`. Two further files were fetched the same way and are cited below where
they are used: `analysis_pipeline/config/pipeline_unified_classic_nn_baseline_preproc.yaml` (6,241 B)
and `requirements.txt` (210 B). Line numbers below are this copy's.

### How the quotations below are handled, and one thing the first push of this entry got wrong

**Every block of the referent's code below is fenced ```text, not ```python, and was extracted
literally** from the verified copy by line number rather than retyped — indentation included. Two
reasons, and the second is the one that matters.

`ruff format` **reformats Python code blocks inside Markdown**, and `src = ["src", "tests"]` in
`pyproject.toml` does not spare `docs/`, so a ```python fence makes a quotation of somebody else's
source a thing the formatter may silently rewrite. A quotation that the formatter can edit is not a
quotation. A ```text fence is the smallest change that fixes that, and it is local to this entry.

**Whether `docs/` should be excluded from the formatter repository-wide is not decided here.** It
would cover every future entry that quotes source, which makes it a convention rather than a fix, and
conventions are the owner's. This entry takes the local option and leaves the general one open.

**And the thing worth recording rather than quietly fixing.** The first push of this entry presented
the baseline-operator block as a quotation when it was a *condensation*: it dropped
`roi_current = roi_abs.get(roi, {})`, removed the file's indentation, aligned `cur  =` with a space
the referent does not have, and — the real fault — **replaced the referent's `if/else` with a
ternary**. The conclusion drawn from it was right, and the code shown was not the code read. That is
`CLAUDE.md`'s *nothing is invented* broken in the quietest way available: inside a document whose
entire value is that a checksum sits beside it. All three blocks are now literal extractions, and the
line below is why the change is visible at all — the formatter's complaint about an invented space is
what exposed it.

## 1 — The PSD estimator, and every parameter it carries

One call, inside `_compute_eeg_roi_features` (line 358). **Lines 369-370, verbatim**:

```text
    nperseg = min(n_samples, max(int(round(sfreq * 2.0)), 64))
    freqs, psd = sp_signal.welch(data, fs=sfreq, nperseg=nperseg, axis=1)
```

**Welch, with a segment of 2.0 seconds** — `sfreq * 2.0`, floored at 64 samples and capped at the
length of whatever array it is handed. **Four arguments are passed: `fs`, `nperseg`, `axis`, and the
data.** Every other parameter is a `scipy` default; the file sets none of them.

Resolved against `scipy 1.18.1` as installed in this repository
(`uv run python -c "import scipy, inspect; from scipy import signal as sp;
print(scipy.__version__, inspect.signature(sp.welch))"`):

| Parameter | Value in the comparable run | Where it comes from |
| --- | --- | --- |
| `nperseg` | **500** at 250 Hz | line 369, computed |
| `noverlap` | `None` → **`nperseg // 2` = 250**, 50 % | `scipy` default |
| `window` | **`hann_periodic`** | `scipy` default |
| `nfft` | `None` → **`nperseg` = 500** | `scipy` default |
| `detrend` | **`constant`** — the segment mean is removed | `scipy` default |
| `scaling` | **`density`** — V²/Hz | `scipy` default |
| `return_onesided` | **`True`** | `scipy` default |
| `average` | **`mean`** across segments | `scipy` default |

**What it integrates over to reach a band power** is `_band_power`, **lines 314-323, whole and
verbatim**:

```text
def _band_power(psd: np.ndarray, freqs: np.ndarray, fmin: float, fmax: float) -> np.ndarray:
    mask = (freqs >= fmin) & (freqs < fmax)
    if not np.any(mask):
        return np.zeros(psd.shape[0], dtype=np.float64)
    # NumPy <2.0 does not expose np.trapezoid.
    if hasattr(np, "trapezoid"):
        band = np.trapezoid(psd[:, mask], freqs[mask], axis=1)
    else:
        band = np.trapz(psd[:, mask], freqs[mask], axis=1)
    return band.astype(np.float64, copy=False)
```

A **trapezoidal integral of the density over a half-open interval**, with a `np.trapz` fallback for
NumPy < 2.0 (line 322). An empty mask returns **zero, not `nan`** (line 317) — worth naming, because
a band with no bin becomes a legitimate-looking 0.0.

**The band edges**, `BANDS_HZ`, **lines 19-23**: `delta` 1-4, `theta` 4-8, `alpha` 8-13, `beta`
13-30, `highbeta` 30-40 Hz.

**Measured, not assumed.** On a 1,500-sample epoch at 250 Hz — `DS-003`'s epoch, and the referent's
own `fixed_window_s: 6.0` in the run profile cited below — run here against `scipy 1.18.1`:

| | |
| --- | --- |
| `nperseg` | **500** (2.0 s) |
| Frequency resolution | **0.5 Hz**, 251 bins to Nyquist |
| Segments averaged, 1,500-sample epoch | **5** |
| Segments averaged, 60 s baseline window (15,000 samples) | **59** |
| Bins per band | `delta` **6**, `theta` **8**, `alpha` **10**, `beta` **34**, `highbeta` **20** |

So `PRD-003` §8 A's worked example — *"at 1 Hz resolution a `delta` band of 1-4 Hz contains three
usable bins"* — was the arithmetic of a resolution the referent does not use. At the referent's
2 s segment the resolution is **0.5 Hz and `delta` has six bins**, the first at 1.0 Hz. This changes
the size of the problem; it does not change which band `Q-014` already decided about, and nothing is
concluded from it here.

**Two observations recorded without a recommendation attached**, because both are properties of the
file rather than opinions about it:

- The **same `nperseg` of 500** serves both the 6 s epoch and the 60 s baseline window, because the
  `min(n_samples, …)` only ever binds the short one. The frequency grids therefore match exactly,
  which is what makes a difference between them well-defined — and the two estimates are averaged
  over **5 segments and 59**, so they do not carry the same variance.
- `scaling="density"` means the quantity integrated is V²/Hz and the band power is V². This is the
  file's default, not a choice it states.

## 2 — The ROI definitions, and what the file emits

The file **defines them**, `ROI_CHANNELS`, **lines 28-35**:

| ROI | Channels | n |
| --- | --- | --- |
| `frontal` | Fp1, Fp2, F3, F4, F7, F8, Fz | 7 |
| `central` | C3, C4, Cz | 3 |
| `parietal` | P3, P4, Pz | 3 |
| `temporal` | T7, T8, P7, P8 | 4 |
| `occipital` | O1, O2 | 2 |

`_normalize_ch_name` (**lines 262-276**) maps the legacy names first: `T3→T7`, `T4→T8`, `T5→P7`,
`T6→P8`, plus case fixes. `DS-003`'s 19 EEG channels are named in `DS-003`'s own card as *Fp1, Fp2,
F7, F3, Fz, F4, F8, T3, C3, Cz, C4, T4, T5, P3, Pz, P4, T6, O1, O2*. Applying that alias table to
that list and assigning by `ROI_CHANNELS`: **19 of 19 assigned, none left over, none missing** —
7 + 3 + 3 + 4 + 2. The map was written for this montage. (`Oz` appears in the alias table and in no
ROI; `DS-003` has no `Oz`.)

**Band power is emitted per ROI, not per channel** (lines 377-400):

- `eeg_abs_{band}_{roi}` — `np.nanmean` **across the ROI's channels of each channel's band power**.
  The PSD is per channel at line 370; the averaging into an ROI happens at line 386, and the feature is written at line 388.
- `eeg_rel_{band}_{roi}` — the same divided by `roi_total`, itself the `nanmean` of each channel's
  **1-40 Hz** total power (lines 374, 381, 390). Note the denominator's band is **1-40 Hz**, not the sum
  of the five named bands.
- Three ratios per ROI over the relative values: `theta/alpha`, `theta/beta`, `alpha/beta`
  (lines 392-400).

**Three per-channel exceptions exist and are named rather than general**:
`eeg_frontal_alpha_asymmetry_f4_minus_f3` = `log(alpha F4) − log(alpha F3)` (**lines 468-478**, the value at 478), and
`eeg_fz_theta_abs` / `eeg_fz_theta_rel` from Fz alone (**lines 480-489**). So: **no per-channel band
power is emitted as a feature**, but two channels are singled out by name.

Also emitted per ROI, listed for completeness and because this repository has never recorded that
they exist: time-domain `var`, `rms`, `mav`, `mean_power`, `median_power`, `line_length`,
`zero_crossings` (+rate), `ssc` (+rate) (lines 402-437); Hjorth activity/mobility/complexity
(lines 439-464); and `eeg_spectral_entropy_{roi}`, a normalised Shannon entropy of the **1-40 Hz**
PSD bins, per channel then averaged (lines 452-457, emitted at 465-466; `_spectral_entropy` lines 326-335).

## 3 — The operator against the per-participant baseline

In `_extract_eeg_features_from_epoch` (defined at line 822). **Lines 871-881, whole and
verbatim**:

```text
    # Baseline deltas for key bands (theta/alpha/beta), by ROI.
    for roi, baseline_bands in baseline.eeg_band_abs_by_roi.items():
        roi_current = roi_abs.get(roi, {})
        for band in ("theta", "alpha", "beta"):
            cur = roi_current.get(band)
            base = baseline_bands.get(band)
            key = f"eeg_abs_{band}_{roi}_delta_base"
            if cur is None or base is None:
                out[key] = "n/a"
            else:
                out[key] = _format_float(cur - base, 9)
```

**It is a plain arithmetic difference, `cur - base`.** Not a ratio, not a log-ratio, not a z-score —
there is no dispersion of the baseline anywhere in the file to divide by. And it is **narrower than
the name `_delta_base` suggests**:

- On **absolute** band power only (`eeg_abs_…`). The relative features and the three ratios get **no
  baseline-referenced counterpart at all**.
- On **three bands only**: `theta`, `alpha`, `beta`. **`delta` and `highbeta` get none**, though they
  are computed.
- Per ROI. No per-channel baseline feature exists, including for the F3/F4 and Fz features above.
- A missing side yields the string **`"n/a"`**, not a number (line 879).

`PRD-003` §8 C was right to refuse to read `ecg_hr_mean_bpm_delta_base` as evidence about EEG. Read
now, the ECG one is the same operator — `float(hr_mean) - baseline.ecg_hr_mean_bpm`, **line 922** —
as are the pupil ones (**lines 968, 973**). The whole file uses subtraction and only subtraction.
**That it turned out to agree does not retroactively make the inference sound**: it was unread, and
`delta_base` is a name that a ratio would have worn just as well.

**The baseline's own PSD is the same code.** `_compute_subject_baseline` calls
`_compute_eeg_roi_features(data[:, idx], sfreq, ch_names)` at **line 737** over the window
`[base_start, base_end)`, and keeps only `eeg_roi_abs` — the per-ROI absolute band powers — throwing
the rest away with `_ = eeg_feats` (line 738). Estimator, segment, window and integration are
therefore identical on both sides of the subtraction; what differs is the segment count, 59 against
5.

**The window is unchanged from what this repository recorded on 2026-12-11** and re-read here:
`_baseline_bounds`, **lines 690-697**, `end_s = first_start_s`,
`start_s = max(0.0, end_s - baseline_seconds)`, `--baseline-seconds` default **60.0** (line 1021).
That is the 60 s *before* the first `started_arithmetic`, which `Q-012`'s evidence measured as
disjoint from the protocol's fixation window in **18 of 18** participants. **Nothing in this reading
disturbs that finding, and this entry does not revisit it.**

## 4 — Which library computes the spectrum

**`scipy`, through `scipy.signal.welch`.** Imported at **line 16** as
`from scipy import signal as sp_signal`, called at **line 370** and nowhere else — `grep -n "welch"`
returns one line.

**MNE is imported (line 13) and used once**, at **line 680**:
`mne.io.read_raw_fif(path, preload=True, verbose="ERROR")`, to load the cleaned recording from which
the baseline window is sliced. `grep -n "mne\."` over the whole file returns **that single line**.
MNE computes no spectrum here. The epochs themselves do not come through MNE at all: they are
`np.load`ed from `.npz` (line 836), with channel names read from a sidecar JSON (lines 853-857).

`numpy` does the integration (`np.trapezoid`, line 320) and all the averaging.

## What this reading does not license

**It is evidence about one file at one commit, and nothing more.**

- **It is not a claim about what the publication reports.** No paper, figure or table was read. The
  0.269 balanced accuracy remains a number this repository has from elsewhere, and this reading does
  not connect it to these parameters beyond the fact that they live in the same repository.
- **It is not proof that this is the code that produced that figure.** The default branch was fetched
  today; which commit, and which invocation, produced any published result is unknown here.
- **Defaults are read from `scipy 1.18.1`, which is this repository's scipy, not the referent's.**
  Its `requirements.txt` says `scipy>=1.10` — **unpinned**. The eight-row table above is what those
  arguments resolve to *here*. `scipy 1.18.1` reports the default window as `hann_periodic`; older
  releases name the same default `hann`, and this entry has **not** verified across versions that
  every default in that table has been stable since 1.10.
- **One parameter could have been overridden by a run, and the checked-in profile does not override
  it.** `analysis_pipeline/config/pipeline_unified_classic_nn_baseline_preproc.yaml` passes `stage4`
  exactly three arguments — `epoch_manifest`, `out_dir`, `summary_json` (lines 59-62) — and neither
  `baseline_seconds` nor `pupil_low_conf_threshold`. **`nperseg`, the band edges and the ROI map are
  not CLI arguments at all**: they are a hardcoded expression (line 369) and two module constants
  (lines 19, 28), so no run could have changed them without changing the file. That this profile is
  the one behind the published figure is **not** established here.
- **It decides nothing.** `PRD-003` stays `draft`, `Q-012` and `Q-014` are not amended, `Q-017` is
  not touched, and no option under §8 A, B, C or D is adopted. Adoption of any of it is the owner's
  under `CLAUDE.md`, and `D1` in particular would be an amendment to `ADR-0006`, which is structural.

## Where the §8 amendment goes

`PRD-003` is open as pull request **#110** and **not merged** at the time of writing (checked with
`gh pr view 110 --json state,mergedAt` → `OPEN`, `mergedAt: null`). Its branch belongs to another
session and is not pushed to from here. **So §8 is not amended in this pull request.** The four
findings live in this entry; folding them into §8 A, B, C and D as evidence — still as evidence,
still recommending nothing beyond what the file shows — **waits for #110 to merge** and is a separate
change against `main`.

## What it settles and what it leaves open

- **A — what computes the spectrum, and with which parameters.** The *factual* half is answered in
  full: estimator, segment, overlap, window, scaling, integration and band edges are all above, with
  lines. **The decision is not**: whether this repository adopts them (A1) or chooses its own (A2) is
  the owner's, and A's own precondition — *read it first* — is what has been discharged, not A.
- **B — per channel or per ROI.** The precondition in §8's recommendation is met: the referent's ROI
  definitions are read, not guessed, and they cover `DS-003`'s 19 channels exactly. B's conditional
  recommendation of **B3** therefore has its condition satisfied — **which is not the same as B being
  decided**, and it is not decided here.
- **C — the operator.** The referent's operator is now known: a difference, on absolute band power,
  for three bands, per ROI. **`Q-012`'s unfinished half is still open**, because what the referent
  does is one input to the owner's choice and not the choice. §8 says *no option is recommended before
  A's reading*; A's reading exists now, and this entry still recommends none.
- **D — MNE, `scipy` or neither.** The conditional in **D1** is **not** met: the referent does not
  compute its PSD through MNE, so the argument that decided `ADR-0006` — match the application, not
  only the parameters — does not reach here. **D2's condition is met**: the referent's estimator is
  `scipy`'s. **D remains the owner's decision**, and D3 is untouched by any of this.
