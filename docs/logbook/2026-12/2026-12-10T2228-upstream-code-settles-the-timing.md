---
date: 2026-12-10
type: decision
refs: [DS-003, Q-009, Q-010, Q-011, Q-012, Q-007, PRD-001]
---

# The experiment's own source code settles the timing, and corrects this morning's reading

## What happened

`DS-003`'s README links the code that produced it. That link was followed for the first time today,
and the repository behind it holds **the experiment program itself** — not a description of the
protocol, the protocol. A second repository, linked from the first, holds the authors' **analysis
pipeline**, including the definitions of the windows they epoch.

Between them they settle the factual half of `Q-009`, `Q-010` and `Q-011`, **correct a conclusion
this repository published eight hours ago**, and surface one thing nobody had asked about, which is
now `Q-012`.

Sources, both public and both CC-BY-4.0:

- `LMBooth/QT-arithmetic_study` — `Arithmetic_Difficulty/mainExperiment.py` (the PyQt5 runner that
  emits the LSL markers), `README.md`, and `conversion_package/` (XDF to BIDS).
- `LMBooth/Arithmetic_Workload_Estimation` — `analysis_pipeline/build_trial_table.py`,
  `stage4_extract_features.py`, and `config/pipeline_unified_classic_nn_baseline_preproc.yaml`,
  the profile its own README calls the default.

**Nothing was downloaded into `data/`.** Reading a provider's source repository is not acquisition:
no `ADR-0003` approval was needed and none was used.

## The protocol, from the code that ran it

`mainExperiment.py`, with the marker each step emits:

| Step | Marker pushed | Timer |
| --- | --- | --- |
| Tutorial begins | `Started tutorial artihmetic` | `singleShot(60000, DoRoutine)` — fixation `x` |
| A question appears | **none** | `singleShot(6000, DoAnswerInputRoutine)` |
| The input box appears | `qmin-qmax` (bare band) | waits for the participant |
| The answer is confirmed | `qmin-qmax Correct\|Wrong[ tutorial]` | `singleShot(500, DoRoutine)` |
| Experiment block begins | `Started arithmetic` | `singleShot(1000, DoRoutine)` |

Its README says the same in prose: *"Tutorial starts with a 60 second fixation ("x") period"*,
*"Each question is displayed for 6 seconds before the input box appears"*, *"After an answer, the
next trial begins after 0.5 seconds"*.

The events table's `marker` column carries those raw strings, so the mapping needs no inference:

| Row in `_events.tsv` | Raw `marker` | What it is |
| --- | --- | --- |
| underscored `1_5_2_4` | `1.5-2.4` | **the input box appearing**, 6 s after the question |
| dotted `1.5-2.4` | `1.5-2.4 Correct tutorial` | **the answer being confirmed** |

Checked on all 18: every underscored row's marker is a bare band, and every dotted row's marker ends
in `Correct`, `Wrong`, `Correct tutorial` or `Wrong tutorial`. No other shape occurs.

## Three timing identities, measured against the code's own constants

| Measured on all 18 participants | The code says | Result |
| --- | --- | --- |
| `started_tutorial_artihmetic` → first input box | 60,000 + 6,000 ms | **65.995 – 66.028 s**, median 66.011 |
| `started_arithmetic` → first input box | 1,000 + 6,000 ms | **6.994 – 7.020 s**, median 7.004 |
| answer → next input box, inside a block | 500 + 6,000 ms | **6.486 – 6.528 s**, median 6.505, n = 1,224, **zero outside 6.4–6.6** |

Three constants, three agreements, worst disagreement 28 ms. The script that produced the table is
at the end of this entry, because this repository has nowhere to put an analysis script yet and a
number without its command is against the rules.

## The correction this entry owes

This morning's entry and `DS-003`'s datasheet both state that **the underscored row is when the
question appeared**. It is not. The question appeared **six seconds earlier, and no marker records
it.** The underscored row is the input box.

The measurement behind the wrong reading was right — `onset(underscored) + response_time ==
onset(dotted)`, 1,260 pairs, zero failures — and the **interpretation was wrong**: an identity that
holds between two rows says nothing about what either row is. The sidecar's *"Task marker"* was
treated as uninformative when the `marker` column in the same file was decisive.

What `response_time` actually measures is the time from the input box appearing to the answer being
confirmed — typing time, not reaction time. Two numbers make that unambiguous:

- **minimum 0.282 s** over 1,260 trials, so it cannot contain the 6 s presentation;
- **279 of 1,260 trials are ≥ 6 s**, so the labelled row can sit an arbitrary distance after the
  arithmetic, up to **62.8 s**.

And the spread this morning could not explain — 67.1 s to 96.9 s from the tutorial marker to the
first labelled row — is now exactly accounted for: **60 s fixation + 6 s presentation + that
participant's typing time**. Measured to the input box instead, the same 18 participants fall in a
33 ms band. Same data, same files, one reading that explains it and one that does not.

## The authors' own window definitions

`build_trial_table.py` names the three windows, and this is the vocabulary to adopt or depart from
deliberately:

```
cue_onset_s    = cue_event.onset              # the underscored row
calc_start_s   = cue_onset_s - trial_duration_s
calc_end_s     = cue_onset_s
answer_start_s = cue_onset_s
answer_end_s   = event.onset                  # the dotted row
```

`--trial-duration` defaults to `6.0`, and its help text is *"Expected calculation window duration in
seconds before each cue marker."* The default profile epochs `window_mode: calc_fixed` with
`fixed_window_s: 6.0`. So **the arithmetic is the six seconds before the cue**, and the alternative
profile the authors ship cuts 3 s windows at 50 % overlap over the same span.

The same script's defaults count the trials: `--expected-total-trials 70`,
`--expected-main-trials 63`, `--expected-tutorial-trials 7`. Our own measurement of one tutorial
item per band is their design, stated as a default.

## `Q-010`: the default profile keeps the tutorial items

`stage5_build_fused_table.py` takes `--include-tutorial` and its own help says *"Default excludes
tutorial trials."* The checked-in default profile sets **`include_tutorial: true`**, and names its
outputs accordingly (`features_fused_tutorial_baseline.tsv`).

So the authors' shipped configuration trains on **70 trials per participant, ten per band**, the
tutorial item included. That is the footing `Q-010` asked about. It is **not** proof that the
published **0.269** was obtained that way — the publication was not re-read for this entry, and the
pipeline's README targets `ds007262` **v1.0.6** while the copy on this disk is **v1.1.0**.

## `Q-011`: the baseline exists, and its boundaries are not ours to choose

`singleShot(60000, …)` immediately after `Started tutorial artihmetic`, fixation `x` on screen.
Measured: the first cue lands 66.011 s later and the presentation is 6 s, so the fixation is
**60.011 s wide, within 28 ms across all 18**.

**The baseline is `[onset(started_tutorial_artihmetic), +60 s]`.** Three independent sources agree —
the program's timer, the upstream README's prose, and the arithmetic on the real copy. The datasheet
was wrong about the column and right about the protocol, and the window nobody could delimit this
morning is delimited to the millisecond.

## `Q-012`, which nobody had asked

The authors' features are expressed **relative to each participant's own baseline** —
`stage4_extract_features.py` computes a per-subject reference and emits EEG band power per ROI and
`ecg_hr_mean_bpm_delta_base` against it. For a product whose construct is *cognitive load relative
to the individual's own capacity* (`Q-002`), that is the right shape.

**The window it uses is not the fixation.** `_read_first_started_arithmetic_onset` takes the first
`started_arithmetic` onset, and `_baseline_bounds` returns `[that − baseline_seconds, that)` with
`--baseline-seconds` defaulting to **60.0**. So the reference is the 60 s **before the experiment
block**, not the 60 s **after the tutorial marker**.

Measured on the real copy, the gap between the two is not marginal:

| Measured on all 18 | Result |
| --- | --- |
| Inter-block pause, `finished_tutorial_arithmetic` → `started_arithmetic` | **1.72 – 19.75 s**, median 5.10 |
| How far the upstream window reaches back into the tutorial block | **40.25 – 58.28 s** |
| Participants where it reaches into the tutorial block | **18 of 18** |
| Participants where the two windows overlap at all | **0 of 18** |

The two candidate baselines are **disjoint in every participant**, and the upstream one is mostly
tutorial arithmetic rather than rest. A feature named `delta_base` computed that way is a delta
against task, not against rest.

Stated with its limits, because they matter: this is **what the default profile's code does**, read
first-hand. It is **not** a claim about what the publication reports, which was not re-read, and not
a defect anyone has confirmed — `--baseline-seconds` is a parameter and a run may have overridden
it. What it does establish is that **the reference a per-participant feature is normalised against
is an open choice**, and `Q-012` is where this project makes it.

## A bonus for `Q-007`, recorded and not adopted

The same profile carries the authors' rejection thresholds, which `Q-007` has had no referent for:
stage 1 `max_dropped_samples_main_trial_mean: 20.0` and `p95: 35.0`; stage 3
`max_dropped_samples_eeg: 35.0`; stage 5 `dropout_policy: "absolute"`, `dropout_threshold: 35.0`.
Noted in `Q-007` as a referent. **Not adopted** — what rejects a recording is the owner's, and
`PRD-001` rejects nothing by design.

## What was deliberately not done

- **No question was closed.** `Q-009`, `Q-010` and `Q-011` now have their evidence and need no
  outside source. The anchoring rule, the tutorial decision and the use of the baseline are scope
  and experimental conditions, which `CLAUDE.md` reserves to the owner.
- **No code was changed.** `require_difficulty_shape` still refuses the real events file, still for
  the right reason, and the fix now has a known shape: the baseline is a **window delimited by a
  marker**, not a value of `difficulty_range`. How to represent that is the owner's call and it
  touches `PRD-001`'s `CA-4`.
- **Nothing was downloaded** and no manifest changed.

## The script behind the tables

Ad-hoc, embedded rather than committed because `CA-5` keeps filesystem access inside
`src/neuroprofile/data/` and this repository has no home for analysis scripts yet. Run from the
repository root with `uv run python -I <path>`, with `DS-003` on disk.

```python
import csv, glob, re, statistics

ROOT = "data/raw/DS-003"
BAND = re.compile(r"^\d\.\d-\d\.\d$")
CUE = re.compile(r"^\d_\d_\d_\d$")

tut, exp, gaps, rts, pauses, reach = [], [], [], [], [], []
for f in sorted(glob.glob(f"{ROOT}/sub-*/eeg/*_events.tsv")):
    sub = "sub-" + f.split("/sub-")[1][:3]
    rows = [
        r
        for r in csv.DictReader(open(f, newline=""), delimiter="\t")
        if r["marker_stream"] == "arithmetic-Markers"
    ]
    first = lambda tt: min(float(r["onset"]) for r in rows if r["trial_type"] == tt)
    t_tut, t_fin, t_arith = (
        first("started_tutorial_artihmetic"),
        first("finished_tutorial_arithmetic"),
        first("started_arithmetic"),
    )
    seq = [
        r
        for r in rows
        if CUE.match(r["trial_type"])
        or BAND.match(r["trial_type"])
        or r["trial_type"].startswith(("started_", "finished_"))
    ]
    cues = [float(r["onset"]) for r in seq if CUE.match(r["trial_type"])]
    tut.append(min(c for c in cues if c > t_tut) - t_tut)
    exp.append(min(c for c in cues if c > t_arith) - t_arith)
    for a, b in zip(seq, seq[1:]):  # answer -> next cue, inside a block
        if BAND.match(a["trial_type"]) and CUE.match(b["trial_type"]):
            gaps.append(float(b["onset"]) - float(a["onset"]))
    rts += [
        float(r["response_time"])
        for r in seq
        if CUE.match(r["trial_type"]) and r["response_time"] != "n/a"
    ]
    pauses.append(t_arith - t_fin)  # Q-012: the two candidate baselines
    reach.append(max(0.0, t_fin - (t_arith - 60.0)))

for name, v in (
    ("start_tutorial -> 1st cue (60+6)", tut),
    ("start_arith -> 1st cue (1+6)", exp),
    ("answer -> next cue (0.5+6)", gaps),
    ("response_time", rts),
    ("inter-block pause", pauses),
    ("upstream window inside tutorial", reach),
):
    print(
        f"{name:36} n={len(v):5}  min={min(v):8.3f}  median={statistics.median(v):8.3f}  max={max(v):8.3f}"
    )
print(f"response_time >= 6 s: {sum(1 for x in rts if x >= 6)} of {len(rts)}")
```

## The lesson, which is the same one as this morning with one more step

This morning: *a dataset's column dictionary is the first thing to read.* Tonight: **the dataset's
README links the code that generated it, and that link is part of the dataset.** Both were on disk
or one click away for the whole day the questions stayed unanswerable.

And one that is new, and sharper: **an identity between two rows does not tell you what either row
is.** A measurement with zero failures licensed a conclusion that was wrong by six seconds and by
up to sixty-three, and the column that would have refused it was in the file being read.
