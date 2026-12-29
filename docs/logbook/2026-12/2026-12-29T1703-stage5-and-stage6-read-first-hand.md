---
date: 2026-12-29
type: note
refs: [Q-019, Q-004, Q-012, C-1, RF-15, DS-003, "#160", "#153"]
---

# `Q-019`'s option A is discharged: the model consumes the absolute features and nothing re-standardises per participant

`Q-019` was opened hours ago with two settling tests, and option **A** said to answer them by reading
the referent's `stage5` and `stage6` first-hand, the way `stage2` and `stage4` were read. **A has
run.** Both tests are answered, and **neither answer dissolves the inference** — which is the outcome
that made the reading worth doing rather than the one that would have made it cheap.

**This entry answers `Q-019`'s two tests and does not close `Q-019`.** What remains is not a
measurement but a decision about `Q-004`'s third floor, and that is the owner's.

## What was fetched

My first attempt guessed the filenames and got two `HTTP 404`s — `stage5_build_datasets.py` and
`stage6_train_classic.py` do not exist. **Recorded because guessing a path is how a reading starts
being about a file nobody has.** The directory was then listed rather than guessed:

```bash
curl -sS -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/LMBooth/Arithmetic_Workload_Estimation/contents/analysis_pipeline?ref=main"
```

| File | Bytes | Lines | `sha256` | HTTP |
| --- | --- | --- | --- | --- |
| `analysis_pipeline/stage5_build_fused_table.py` | **66,734** | 1,642 | `bc80df00ef4b91a2c94bdc59924de098c6a3b18988b7a8fd3d96769b7a553ff0` | **200** |
| `analysis_pipeline/stage6_train_classic_ml.py` | **125,740** | 2,970 | `5895ae91b832edd83dc431cc83bda9329c1d6ae2216858f50f8e21cdeed3828d` | **200** |

Branch **`main`**, fetched **2026-12-29**, into the session scratchpad and **never into this
repository**. The same listing confirms the two files already read here at the sizes this repository
recorded: `stage2_preprocess.py` **34,678** and `stage4_extract_features.py` **45,073**, plus
`eeg_units.py` **2,162** — three independent agreements with digests taken earlier today and on
2026-12-23. The run profile
`config/pipeline_unified_classic_nn_baseline_preproc.yaml` (6,241 B, `sha256 4c52c633…`) is the copy
fetched this morning. Line numbers below are these copies'. Quotations are fenced ```text and
extracted literally; the repository is **CC0-1.0**.

## Test 1 — which features the published model consumed. **All of them, absolute included.**

`Q-019` asked this because if the model used only relative features, ratios and normalised
quantities, a constant per-participant factor cancels and the question closes changing nothing.

It does not use only those. **`_select_feature_columns`, lines 1519-1535, whole and verbatim:**

```text
def _select_feature_columns(df: pd.DataFrame, target_col: str) -> list[str]:
    feature_cols: list[str] = []
    for col in df.columns:
        if col == target_col:
            continue
        if col in NON_FEATURE_COLUMNS:
            continue
        if col.startswith("preproc_version_"):
            continue
        if col.startswith("baseline_start_s_"):
            continue
        if col.startswith("baseline_end_s_"):
            continue
        if col.startswith("has_"):
            continue
        feature_cols.append(col)
    return feature_cols
```

**It is a denylist, not an allowlist.** Every column that is not the target, not one of the 36 names
in `NON_FEATURE_COLUMNS` (lines 75-111, **35 entries, counted and not estimated** — identifiers,
labels, window bounds, dropout bookkeeping,
`split_group`, `modality`, `participant_id`) and does not carry one of four named prefixes **becomes
a feature**. `eeg_abs_{band}_{roi}` matches no exclusion. Neither does
`eeg_abs_{band}_{roi}_delta_base`, which the 2026-12-23 reading established is a plain difference of
absolute band powers and therefore carries the factor too. Neither do the time-domain features `var`,
`rms`, `mav`, `mean_power`, `median_power`, `line_length`, nor Hjorth `activity`.

**And nothing culls them downstream**: the run profile sets `feature_selectors: ["none"]` (profile
line 106), so the pipeline's selector step is `"passthrough"` (line 1261).

**So the factor does not cancel.** Test 1 is answered against the benign reading.

## Test 2 — whether anything re-standardises per participant. **No.**

This was the other way the question could have closed cheaply: a per-participant z-score applied after
feature extraction absorbs a constant factor.

**There is none.** `_build_pipeline`, **lines 1262-1271, whole and verbatim:**

```text
    return Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("clip", QuantileClipper(lower_q=args.clip_lower_quantile, upper_q=args.clip_upper_quantile)),
            ("scale", RobustScaler(with_centering=True)),
            ("var", VarianceThreshold(threshold=0.0)),
            ("selector", selector_step),
            ("model", estimator),
        ]
    )
```

Three things decide it, each at a line:

1. **Every step is fitted per column, over the training fold pooled across participants.**
   `QuantileClipper.fit` (lines 549-566) walks `range(arr.shape[1])` and takes one quantile pair per
   column over every row it is given; `RobustScaler` does the same with a median and an IQR. **No
   `groupby` and no participant axis anywhere in the chain.**
2. **The pipeline cannot see who the participant is.** `participant_id` is in `NON_FEATURE_COLUMNS`
   (line 79), so it is never a column of `X`.
3. **The fitting is correctly scoped to the training fold**, which is what makes this bite rather
   than what rescues it. `_fit_predict` ends at **lines 1369-1370**:

   ```text
            pipe.fit(X_train, y_train)
            y_pred = pipe.predict(X_test)
   ```

   Fitted on train, applied to test. **That is right, and it is the problem**: a held-out participant
   carried on the other scale is transformed with bounds and a scale fitted on the group it is not in.

**`stage5` adds nothing either.** `grep -n -i "groupby\|zscore\|standardi\|normali\|scale"` over its
1,642 lines returns uses of `participant_id` for grouping rows, per-subject dropout thresholds, split
construction and row counting — and **no transform of any feature value**. It fuses modalities into a
table; it does not rescale one.

## What the two answers mean, with observation and inference kept apart

**Observation.** The comparable run's `group_holdout` protocol holds out **2 participants at a time,
5 repeats** (profile lines 71-72, `group_holdout_counts: [2]`, `group_holdout_repeats: 5`), with
`GroupKFold` on `participant_id` inside for tuning (line 1400). The features fed to it include the
scale-carrying ones; the only transform applied to them is a per-column clip at **0.01/0.99** and a
per-column robust scale, fitted on the training fold (profile lines 110-111 set the same quantiles as
the defaults at lines 2011-2012).

**Arithmetic on figures already in hand, not a simulation.** 3 of 18 participants sit on the other
scale, so **≈16.7 % of rows** carry the large values. A 0.99 upper quantile truncates the top **1 %**.
**16.7 % > 1 %**, so clipping cannot absorb the split: only the extreme tail is cut. And `RobustScaler`
centres on the median and divides by the IQR — the 25th, 50th and 75th percentiles all fall inside the
83 % majority.

**Inference, and only that.** The 10⁶ factor measured in `Q-019` therefore survives into the matrix
the published models were fitted on, for every scale-carrying column, and is not absorbed by the
clip, the scale, the selector or anything in `stage5`. Whether that changed the **0.269** is still
**not** established — see the limits below.

## Three limits, stated rather than left to be assumed

- **Which splits actually ran is not knowable from the repository.** The five held-out pairs live in
  `split_manifest_tutorial_baseline.json`, a run artefact. `analysis_pipeline/reports/` on `main`
  contains **one file, `.gitkeep`, 0 bytes**. So whether any repeat held out `sub-011`, `sub-014` or
  `sub-020` — the three on the other scale — **is unknown here**, and the worst case and the harmless
  case are both consistent with what is on disk.
- **It is not established that this profile, protocol and model produced the published 0.269.** The
  2026-12-23 entry recorded the same limit, and this reading does not remove it. No paper, figure or
  table has been read by this repository.
- **It is evidence about two files on one branch on one day.** Which commit produced any published
  result is unknown.

## What this leaves, and what it does not touch

**`Q-019` stays open**, with option **A discharged** and its two tests answered in the question
itself. What remains is a decision and not a measurement: `Q-004` closed on 2026-12-29 making the
0.269 one of three floors *with its protocol*, and whether that protocol now needs a dated
qualification naming this is **the owner's** — `Q-004` is closed, and `CLAUDE.md` reserves anything
touching the validation methodology to him. **This entry recommends that qualification and does not
write it.**

**Nothing else moves.** No requirement, no criterion, no figure, no line of `src/`; `PRD-002`,
`PRD-003` and `PRD-004` stay `done`; `Q-004` is **not** reopened and the 0.269 is **not** withdrawn.
`Q-012` is untouched, though it is worth recording for whoever next reads it that the referent's
answer to the same question — what a per-participant feature is normalised against — is now known in
full: **a per-ROI baseline subtraction inside `stage4` and no participant-wise step after it.**
