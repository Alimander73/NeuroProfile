# Documentation

This directory is the **source of truth** of the product. People and agents both read and write
it. If the documentation and the code disagree, the documentation is the contract and the code is
the defect — unless an ADR says otherwise.

## Reading order for an agent

1. [`current-state.md`](current-state.md) — where the work stands today. It moved out of
   `CLAUDE.md` on 2026-12-30 so that the canon carries rules and this carries state.
2. [`product/vision.md`](product/vision.md) — what the product is, and what it is not.
3. [`product/glossary.md`](product/glossary.md) — the vocabulary of the domain.
4. [`science/open-questions.md`](science/open-questions.md) — what is not settled. Anything that
   depends on an open question is not settled either.
5. [`process/workflow.md`](process/workflow.md) — how work flows.
6. [`process/definition-of-done.md`](process/definition-of-done.md) — when something is finished.
7. The PRD assigned in [`product/prd/`](product/prd/) and its `depends_on`.
8. [`architecture/`](architecture/overview.md) and the relevant ADRs, before touching code.

## Map

| Path | Contents |
|---|---|
| [`current-state.md`](current-state.md) | Where the work stands: what is done, the numbers, the questions closed. **State, not rules** |
| [`product/vision.md`](product/vision.md) | Purpose, audience, principles, non-goals |
| [`product/glossary.md`](product/glossary.md) | Domain terms, EEG and cognitive workload |
| [`product/prd/`](product/prd/) | One PRD per capability (`PRD-NNN-slug.md`) |
| [`architecture/overview.md`](architecture/overview.md) | Target technical architecture |
| [`architecture/adr/`](architecture/adr/) | Architecture decisions, numbered and immutable |
| [`science/open-questions.md`](science/open-questions.md) | Open scientific questions (`Q-NNN`) |
| [`science/validation-protocol.md`](science/validation-protocol.md) | Split policy and leakage rules, one rule per claim |
| [`science/datasets/`](science/datasets/) | One datasheet per dataset considered |
| [`process/`](process/workflow.md) | Workflow, definition of done, agent roles, platforms |
| [`logbook/`](logbook/) | What was done and why, one file per entry |

Outside `docs/`, two directories the factory owns:

| Path | Contents |
|---|---|
| [`../factory/`](../factory/README.md) | The budget declaration, the budget gates, the orchestrator, the ledger writer, and what is deliberately not built yet |
| [`../ops/`](../ops/README.md) | What the factory did: `runs/YYYY-MM.jsonl`, append-only |

**The factory has a launcher since 2026-12-13**, built as five pieces on `workflow.md`'s third
track — no PRD and no `PRD-` number, one issue per piece citing the `ADR` point it implements.
`#77` declared the launching machine (`ADR-0005` point 1) and put the host in every ledger row;
`#78` gave `factory/budgets.yaml`'s ceilings their first reader, **nine gates** that each deny with
a reason, and `#103` added a tenth that is not about the budget at all — the commit of the checkout
that is launching; `#80` put `.github/` on the guard's protected list, which `ADR-0004`'s 2026-12-13
amendment had recorded and left for an issue; `#79` is the orchestrator — Python with uv, seven
steps, a wrapper around the Claude Code CLI in headless mode — and **the only thing in this
repository that sets `FACTORY_AGENT`**, which is what the guard wakes on, so until it existed every
declared `write_paths`, every refused command and every gate of `ADR-0004` was prose; and `#81`
created the **first agent**, the `QA & Validation Engineer`, which writes only in `docs/logbook/`,
reports and never approves.

Each piece was **seen to fail** before it was merged, which that track does not waive: three
assertions for `#77`, twenty-six of thirty-six for `#78` against a `check()` that refused nothing,
a write to `.github/workflows/ci.yml` allowed with exit code 0 for `#80`, and five deliberate
breaks for `#79`.

What has **not** happened: the Claude Code CLI is not installed on the declared machine, so the
spelling of its flags is unverified and `ops/runs/` is still empty. The first real run is the
owner's to authorise, and it is also the box of
[`process/definition-of-done.md`](process/definition-of-done.md) that only he can tick.

## Index of PRDs

| ID | Title | Status | Scope |
|---|---|---|---|
| [PRD-001](product/prd/PRD-001-dataset-ingestion.md) | Dataset ingestion: `DS-003` registered, verified and queryable | **done** | `DS-003` alone |
| [PRD-002](product/prd/PRD-002-preprocessing-and-epoching.md) | Preprocessing and epoching: `DS-003`'s calc windows, labelled and leak-free | **done** | `DS-003` alone |
| [PRD-003](product/prd/PRD-003-feature-extraction.md) | Feature extraction: the first numbers this repository computes, each carrying what it may not claim | **done** | `DS-003` alone |
| [PRD-004](product/prd/PRD-004-the-reporting-command.md) | The reporting command: the first table a person can open | **done** 2026-12-28, epic [#138](https://github.com/Alimander73/NeuroProfile/issues/138) closed — six stories, `CA-7` and `CA-8` ticked by the owner | `DS-003` alone |
| [PRD-005](product/prd/PRD-005-the-first-baseline.md) | The first baseline: the first number this repository has to defend, and the floor that is fixed before it | **ready** 2027-01-01 — **all five decisions answered** that day (the label, the seven Q-value bands; the frozen floor, `theta` at `Fz`; the estimator, multinomial logistic regression with its eight values written out; the feature set, the 95 per-channel figures; and the **shape** of hyperparameter selection written here while nothing here selects), **`CA-10` ticked** by the owner on `#195` and `status: ready` his same-day call. epic **`#198`**, sliced into nine stories `#199`–`#207` with every requirement cited exactly once, of which **`#199` is started** (pull request `#208`, stacked on `#195`); `CA-11` needs a result and there is none | `DS-003` alone, `C-1` alone |

**`DS-003` is on disk since 2026-12-10**, by the owner's `ADR-0003` approval: EEG only, 135 files,
397,328,122 bytes, every checksum verified. *Widened 2026-12-11* — the owner reversed that narrower
choice and applied `PRD-001` §8's first recommendation, so **all modalities are on disk: 209 files,
900,160,531 bytes**, `eeg/` + `ecg/` + `pupil/`, every checksum verified, and `sourcedata/` still
deliberately left behind. Nothing reads ECG or pupillometry yet — the readers are unchanged and
report exactly what they reported before. The bytes are not in Git — `data/manifests/DS-003-arithmetic-8-level.yaml`
is. Reading it against the readers opened `Q-009`, `Q-010` and `Q-011`, so **three open scientific
questions now block the first pipeline** where none blocked ingestion.

*Later the same day, four.* Following the link in `DS-003`'s own `README.md` to the code that
generated it settled the **factual** half of all three — the baseline is the 60 s of fixation after
`started_tutorial_artihmetic`, one trial's arithmetic is the 6 s **before** the underscored cue row,
and the authors' default profile keeps the tutorial items — and **corrected** this repository's
reading of which row is which. Each stays open because closing one is the owner's. The same source
opened **`Q-012`**: what a per-participant feature is normalised against, which is downstream of
`Q-002`'s construct and was not a question before. See
[`logbook/2026-12/2026-12-10T2228-upstream-code-settles-the-timing.md`](logbook/2026-12/2026-12-10T2228-upstream-code-settles-the-timing.md).

*And then three.* **`Q-009` closed the same evening**, on the owner's rule: the **cue** is the
underscored row, one trial's arithmetic is the **calc window** `[cue − 6.0 s, cue)`, and the label
is the paired dotted row's `difficulty_range`. **An epoch is never anchored on the row that carries
the label.** The three terms are in [`product/glossary.md`](product/glossary.md). Still open and
still blocking the first pipeline: **`Q-010`** (do the tutorial items count), **`Q-011`** (is the
baseline block used, and as what) and **`Q-012`** (the normalisation reference).

*And on 2026-12-11, none of the three.* The owner closed **`Q-010`** (tutorial items **in**: 70
primary, 63 reported beside it), **`Q-011`** (the baseline is **not a class**; it is the 60 s window
after `started_tutorial_artihmetic`, which splits `PRD-001`'s `CA-4` and adds `CA-9`) and
**`Q-012`** (normalise against that window; a transform fitted on labelled trials is forbidden until
[`science/validation-protocol.md`](science/validation-protocol.md) carries a rule for it). He also
decided the factory's order — **product first, and the first agent is the `QA & Validation
Engineer`**, recorded in `ADR-0004`.

So **[`PRD-002`](product/prd/PRD-002-preprocessing-and-epoching.md) exists, in `draft`**, and the
only question blocking it is **`Q-013`**, opened while writing it: the filter band and method, which
`RF-7` cannot default silently. Seven of thirteen questions are closed.

*And `Q-013` closed the same day it opened.* The owner took the referent exactly — IIR Butterworth,
**order 3, 2.0–40.0 Hz** — so `RF-7` carries four values that are a decision and not a default, and
`CA-9` is ticked. **Nothing blocks `PRD-002`**; it stays `draft` only because moving it to `ready`
is [`process/workflow.md`](process/workflow.md) step 3 and the owner's alone. Eight of fourteen
questions are closed.

Recommending it turned up two things that are now on the record as the decision's **cost**, both
arithmetic on the published parameters: the referent's own `delta` (1–4 Hz) and `highbeta`
(30–40 Hz) straddle its own filter's rolloff — at 1 Hz **1.5 %** of the power survives — so on this
signal those two bands are in part a measure of the filter; and a 40 Hz low-pass **attenuates mains
by 6.83 dB rather than excluding it**, which corrects a sentence written in `Q-013` the same
morning. Which bands may be computed on a 2–40 Hz signal is **`Q-014`**, opened by the closure, and
it belongs to the feature-extraction PRD rather than to `PRD-002`, which extracts none.

> ***Corrected 2026-12-13 by story `#61`, and recorded here 2026-12-22.*** Both figures in the
> paragraph above are **arithmetic about a lone third-order stage**, which is not the filter MNE
> builds for two edges at once. Measured: at 1 Hz **1.25 %** of the power survives a single pass and
> **0.02 %** the zero-phase application `RF-7` actually uses; at 50 Hz, **14.25 %** and **2.03 %** —
> so mains is attenuated by **8.46 dB** single-pass and **16.92 dB** as applied, not 6.83. The
> paragraph is left standing because its conclusion is unchanged and stronger: on this signal
> `delta` is **more** filter and less signal than the arithmetic said, and `highbeta` ends on a
> **-6 dB** edge rather than a -3 dB one. `Q-013`, `Q-014` and `RF-7` have carried the measurements
> since 2026-12-13; this file had not.

*And `PRD-002` is **`ready`** since 2026-12-11*, the owner's call under
[`process/workflow.md`](process/workflow.md) step 3. He reviewed §3's five exclusions and kept them.
The one that was genuinely still open — **artifact handling**, meaning no ICA, no interpolation and
no re-referencing — was kept **on evidence**: the reference pipeline's `stage2` block declares four
keys and all four are the filter, so the exclusion matches the referent. That evidence comes from
the configuration which parameterises that stage, and `stage2.py` itself was never read.

> ***Corrected 2026-12-29, having read it under issue*** `#153`. *The file is no longer unread:
> `analysis_pipeline/stage2_preprocess.py`,* **34,678 bytes**, `sha256 78a40256…`, `HTTP 200` *from
> branch* `main`, *with the full reading in*
> [`logbook/2026-12/2026-12-29T1251-stage2-read-with-a-digest.md`](logbook/2026-12/2026-12-29T1251-stage2-read-with-a-digest.md).
> **Two of the five exclusions match the referent and three do not.** *Holding:* **no ICA**
> (`--run-ica` off by default, as corrected on 2026-12-13) *and* **no resampling**. *Not holding:*
> **the notch runs** (`--eeg-notch-hz` default **50.0**), **interpolation runs**
> (`--eeg-interpolate-bads` default **`True`**, on any channel the file's own detector flags), *and*
> **the average reference is applied unconditionally, behind no flag at all** (line 426). The run
> profile overrides none of the three. *So the sentence above is right that the exclusions were kept
> on evidence and wrong about what the evidence said:* **§3's exclusions are a divergence from the
> referent, not a match with it.** *What that means for* `C-1` *is a scope question for* `PRD-002`
> *and* **the owner's** — *recorded in that entry, acted on nowhere.* `PRD-002` *stays* `done` *and
> no line of* `src/` *changed.*

**But `epic` is still `null` and no story is cut, on purpose.** Steps 4 and 5 wait on a decision
`PRD-002` does not contain: its stories are the first here that **decide no science**, which is the
condition [`architecture/adr/0004-the-agent-factory.md`](architecture/adr/0004-the-agent-factory.md)
recorded on 2026-12-11 for building the orchestrator and creating the first agent. Cutting them
first would settle that by omission, which is the drift the amendment exists to prevent. So
`ready` says something true about this PRD and nothing about where its work runs.

*Settled on 2026-12-13, so that paragraph's wait is over.* The owner decided the factory's shape
after the reference's four orchestrator files were read: `ADR-0004` carries a **third amendment**
(Python with uv; the `when` moved to *once `PRD-002`'s stories are cut*, revising the 2026-12-11
note and saying why; seven steps in and five subsystems out; the trust ladder deferred to the fifth
merged agent pull request), and **`ADR-0005`** decides that **one declared machine launches the
factory**, which is what `ADR-0004` required before anything runs unattended. Factory work also got
its own path in [`process/workflow.md`](process/workflow.md) — **no PRD and no `PRD-` number**, one
issue per piece citing the ADR point it implements — which records what the guard, the budget
declaration and the ledger already did in commit `f2ff720`. So steps 4 and 5 wait on nothing now. *And on 2026-12-13 they were taken:* `PRD-002` carries
**`epic: 57`** and six stories, `#58`–`#63`, named by what becomes possible and sliced so that each
fits one pull request. `#58` — reading BrainVision samples — was **`blocked`** until `ADR-0006`
settled it: MNE is a tool at two call sites, never the architecture. `#59`, the trial table,
depended on nothing and closed first: `[cue − 6.0 s, cue)` per trial, first-in-first-out pairing per
band, 70 / 7 / 63 on all 18 read from the real copy, and `Q-009`'s anchoring obligation discharged
in a test rather than in prose. **All six closed on 2026-12-13, and `PRD-002` is `done`** — see the
end of this section.

*And the `CA-8` walk was run the same day, on the owner's exceptional instruction, with the tick left
where it belongs.* 18 of 18 read, 70 / 7 / 63 identical, seven bands, every calc window 6.0 s, one
baseline window of 60.000 s each, and the answer window equal to `response_time` in **1,260 of
1,260** — the one check a fixture cannot make, because it uses a column the trial table never reads.
It found two things, neither of them a defect in `#59` and both belonging to layers that do not exist
yet. **`Q-015`**, opened by it: `Q-011`'s baseline window and `Q-009`'s first calc window **overlap
by 1.374 samples in `sub-003` and 0.084 in `sub-008`**, because the experiment's timer puts the first
cue at 65.994504–66.028216 s rather than at 66.000 — two constants that are each correct, meeting in
one or two samples of 15,000, which `Q-012` makes a question about the normalisation reference rather
than a rounding error. **`Q-015` closed the same day it opened**, on the owner's option **E**: a reference window and a
labelled window **share no sample**, the baseline is truncated in **samples** where they meet, and
the truncation is declared. Counting in samples rather than seconds is what decided it — `sub-003`
shares **one** sample and `sub-008` shares **none**, so a rule in seconds would have shortened one
reference to remove nothing. `PRD-002` carries it as **`RF-10`** and **`CA-10`**, and story `#60`
applies it. **Nine of sixteen questions are closed** *(ten since 2026-12-22, when `Q-007` closed —
see the paragraph below)*, `Q-016` being the newest and the only one
raised by an implementation rather than by a reading: story `#63` had to apply `C-1`'s normalisation
rule to three claims that the protocol writes for one, and the owner chose to give that reading a
number rather than confirm it. Nothing can run under the claims it concerns, so it waits without
costing anything.

***And on 2026-12-22, `Q-007` closed — the oldest question in the file, open since bootstrap.*** The
owner took option **B**: an epoch is rejected if **more than 35 of its samples are dropped** or if
its **RMS over the 19 EEG channels exceeds 100 µV**, applied identically to every condition, with the
proportion rejected **per difficulty band** reported beside any result — the obligation the question
itself asked for, now a rule in
[`science/validation-protocol.md`](science/validation-protocol.md). The two criteria are **disjoint,
and that is measured**: the eleven trials the first rejects and the two the second rejects share
none, and together they cost **13 trials of 1,260 — 1.03 %**, in six participants. What discarded
the alternatives was measurement in both directions — the referent's threshold alone leaves
`sub-005`'s epoch at position 1 in the set, **1,390.9 µV RMS with a 14,887.6 µV peak**, because a
dropped-sample count cannot see amplitude at all; and an **aggressive** amplitude threshold is the
one thing this question exists to forbid, since at `> 45 µV` the 166 epochs lost split **91 easy
against 55 hard**. **No participant is rejected**: the referent's stage-1 participant QC is not
adopted and has never been measured here. And **no layer rejects anything yet** — `PRD-002` is `done`
with `CA-6` intact, so the threshold is adopted on paper and applied nowhere. **Ten of sixteen
questions are closed.**

***And `Q-014` closed the same day, 2026-12-22, before the PRD it blocks was written.*** The owner
took option **D**: all five of the referent's bands are computed — `delta` and `highbeta`
included — and **every band-power feature carries the measured attenuation of its own band under the
filter that produced it**, so a table that omits the caveat is **detectable** rather than merely
reprehensible. That is `Q-015`'s argument reused: option E beat option A there because it was
checkable over the output instead of dependent on somebody reading a report. Discarded: **A**, the
five bands with nothing said about them, which would let a figure computed over 1-4 Hz be read as
evidence about delta; **B**, compute only inside the passband, which breaks comparability with the
0.269 as surely as changing the filter would and **less visibly**, and which survives as a
sensitivity experiment beside a result rather than as the rule; **C**, the same truth as D told in
prose, which this project has twice paid to learn does not hold on its own. **Nothing is
implemented** — no feature exists here, so this is an obligation recorded for whoever writes the
feature PRD, and moving it to `ready` stays `workflow.md` step 3 and the owner's. ***Corrected
2026-12-24***: *when this paragraph was written* `PRD-003` *did not exist. It does now, it is*
`ready` *since 2026-12-24 by the owner's own step 3, and it is where this obligation stops being
documentation —* `RF-2` *to* `RF-5` *carry the five bands and the attenuation each figure must
state. That nothing is implemented is still true: the PRD holds requirements and no code.*
**Twelve of seventeen questions are closed**, and the five that remain are `Q-004`, `Q-005`,
`Q-006`, `Q-008` and `Q-016`. ***Corrected 2026-12-28***: *now* **thirteen of eighteen**, *and the
five that remain are the same five.* ***Corrected 2026-12-29***: **fifteen of eighteen**, *and the
three that remain are* `Q-006`, `Q-008` *and* `Q-016`. ***Corrected again the same day***:
**fifteen of nineteen**, *because* `Q-019` *was opened — not closed — on the owner's instruction, so
the four that remain are* `Q-006`, `Q-008`, `Q-016` *and* `Q-019`. *It asks whether the referent's
unit heuristic puts* `DS-003`*'s participants on two different scales, measured at* **15 of 18
rescaled by 1e-6 and 3 left unchanged**, *and whether that reaches* `C-1`. *It is the first question
here raised by a reading that was looking for something else, and the first downstream of* `Q-004`*'s
third floor.* ***Corrected once more the same day***: **sixteen of nineteen**, *because* `Q-019`
*closed that evening too, so the three that remain are* `Q-006`, `Q-008` *and* `Q-016`. *It is the
first question here closed with its inference* **standing**: *both of its tests came out against the
benign reading, and what closed it is that its last test —* **which held-out pairs ran** — *cannot be
run from this repository at all. The floor still cites it, and the citation now points at a closed
section with the same contents.* `Q-004` *and* `Q-005` *closed the same day on
the owner's* **option A** *in each, the baremo in two halves:* `Q-004` *gives every result* **three
floors** — *chance and the majority class, a single band-power feature named and frozen before any
score is read, and the published* **0.269** *group-holdout figure with its protocol* — ***qualified
the same day***, *so that protocol now cites* `Q-019` *as well as the split.* ***And amended
2027-01-01, when the publication's scenario table was read first-hand: the 0.269 is a mean across
five class scenarios and four modalities, so floor 3's figure is now the per-cell*** **0.201** —
***EEG alone, group-holdout, seven classes including a baseline class, best of eleven models, 13 of
18 participants.*** *And* `Q-005`
*fixes the metric as* **balanced accuracy**, *reported as the* **per-participant scores with their
median and interquartile range**, *never a mean with a symmetric interval. The arithmetic that
decided which floor matters: on the surviving set chance is* **14.29 %** *and the majority class*
**14.43 %**, *0.14 points apart, so the floor that bites is the single feature and not the trivial
one.* `Q-018` *was raised, measured and closed that day — the second
to do all three in one day — on* **option A**, *after the agent ran the measurement its own option* **B**
*asked for:* **under `Phase.ZERO_PHASE` the startup transient is zero**, 0.0 µV *at every sample of
every channel of all 18 participants, because* `sosfiltfilt` *starts in steady state. Under*
`Phase.SINGLE_PASS` *it would be* **2.712 s of up to 1,276,379 µV**, *which is the figure kept on the
record rather than closed with it. Issue* `#109` *reported the phase doubling the effective order and
the transient as two separate observations; the first is why the second does not apply here.*
**`Q-017` was raised, measured and closed on 2026-12-23**, which no
other question here had been before it: `Q-007`'s rule is written **per epoch**, and the reference window
every per-participant feature is divided by **is not an epoch**. Its option **E** was run first —
the 18 footings carry **24 to 158 dropped samples**, 0.160 % to 1.053 % of each window, and their
RMS, **never computed in this repository until that day**, runs **19.25 to 50.57 µV** with none
above 100. The owner then took option **D**: the reference window is judged on its own terms, the
100 µV transferring unchanged because RMS does not grow with the window and the 35 dropped samples
rescaling to **350 of 15,000** because a count does. A footing that fails drops to `Q-012`'s floor,
named per participant, and **is not excluded**. It rejects **no participant** on `DS-003`, changes
**no number that exists**, and is adopted on paper and **applied nowhere** until a PRD carries it.
***Corrected 2026-12-24***: `PRD-003` *was drafted on the superseded option* **A** *and said so, and
it was brought into line on 2026-12-23, before merging, as* `RF-14` *and* `CA-11`*. That it is
applied nowhere is still true, and is now a statement about code rather than about that PRD.*

***And `PRD-003` is `done` since 2026-12-28***, the owner's `workflow.md` step 8, with the six
stories of epic `#116` closed and each pull request carrying his own comment recording its boxes.
**Both owner-only criteria are met**: `CA-10` on 2026-12-24, and `CA-9` on 2026-12-27 when he ran
the layer himself from the main checkout — `1260 in`, **13 rejected**, `1247 out`, the spread
**3, 2, 2, 2, 2, 2, 0** from the easiest difficulty band to the hardest across six participants,
**18 footings** none failed, **149,640** band-power figures and **five** distinct attenuation rows.
`CA-9` earned its place on its first run: it refused all 1,260 epochs with
`MontageError: FP2, FP1 belong to no region of RF-16's map` **against a suite green at 1,029 tests**,
because the fixture and the module agreed with each other and both disagreed with `channels.tsv`.
On 2026-12-28 he ran story `#122`'s walk too and read **149,640** reported features, **0** rows
missing a provenance field, **13 of 13** rejected epochs refused, **0** tables missing a caveat and
**two** distinct estimator caveats — `sub-003`'s footing averages 58 Welch segments and the rest 59,
a figure no fixture would have produced. What `PRD-003` does **not** leave behind: **no result** —
no split, no model, no metric, no interval, and `PRD-003` section 8's bound stands, so the moment
any of these figures feeds a classifier `Q-005` blocks that work and `Q-004` blocks interpreting it
(***corrected 2026-12-29***: *both closed that day, so they now* **govern** *that work rather than
block it*);
**no consumer and no CLI**, so no table is reported anywhere yet. ***Corrected 2026-12-28***: *the command exists since story* `#139` *of* `PRD-004` — `neuroprofile`, *with* `acquire` *and* `checksums` *under it and the documented* `python -m` *form kept. It still reports no table:* *that is* `features`, *story* `#140`. ***Corrected again 2026-12-28***: `#140` *landed the same day.* `uv run neuroprofile features <manifest> <root>` *writes* **149,640 rows** *under* `data/processed/`, *each with all* **13** *of* `RF-11`'s *provenance fields, verified over the written file. Two findings the real copy produced and no fixture would have: a region row states no channel and a channel row states no region, so* `RF-5` *is about the thirteen and not about every column; and* `trials_source` *spells an absolute path carrying the username, left out of the table by the owner's decision.* ***Corrected a third time 2026-12-28***: `#141` *landed too, and the command now writes* **two files**. `RF-4` *and* `RF-6` *were amended first, the owner's decision: what belongs to the* **table** *rather than to the row is written* **once, beside it** — *the caveats, which are one object per epoch, and the* **20** *keys whose value is the same on all 149,640 rows. The table is* **39 columns** *where it was 59 and* **344,544,370 bytes** *where it was 696,048,973; beside it are* **9,996 records**, *20 of them true of every row and 9,976 covering all* **1,247** *epochs with the eight sentences of* `RF-13`. *Neither file reaches disk unless both do, and a key the rows disagree about is a refusal rather than a value quietly flattened.* ***Corrected a fourth time 2026-12-28***: `#142` *landed too. A* **third** *file carries the* `sha256` *of the other two in the shape the manifest uses —* `files:` *with* `path`, `bytes` *and* `sha256`, *and an* `integrity:` *block — and all three are written together or none is. Two runs over the real copy, in two processes, gave* **byte-identical** *files, digests included:* `0091e90d…` *for the table and* `a8af08bf…` *for the caveats, which* `shasum -a 256` *confirms from outside this repository. There is deliberately no date in it: a date is not an input, and* `RF-13` *asks that the same inputs give the same bytes.* ***Corrected a fifth time 2026-12-28***: `#143` *closed the gap the two entries above both named.* **Nothing is read before its checksum matches its manifest** (`ADR-0003` *point 4), in* `open_dataset` *and above the line that reads, with* `PRD-001`'s `require_verified` *called rather than reimplemented and* **no flag to skip it**. *Shown on the real copy by changing one character of one digest in a copy of the manifest: the command refuses naming the file and why, exits* `2` *and* **never creates its output directory**. *The verified run is the same run —* **1 m 50 s** *warm, the same two digests — and the* **13** *epochs* `Q-007` *rejects still reach no row: a rejected epoch offered to the reporting path is* **refused with its reason**, *not quietly dropped.* ***Corrected a seventh time 2026-12-28***: `PRD-004` *is* **`done`** *and epic* `#138` *is closed — the owner ticked* `CA-7` *and* `CA-8` *after the command was run from* `main` *against the real copy and the two* `sha256` *were recomputed with* `shasum` *outside the tool that wrote them.* ***Corrected a sixth time 2026-12-28***: `#144` *landed, and with it the last requirement of the epic.* **The walk is a command**: the run prints what it verified before reading,* **1,260** *epochs considered and* **13** *rejected (1.03%) —* **11 by dropped samples and 2 by RMS**, *a split never written down before — the proportion* **per difficulty band** *as* `Q-007` *requires, including the band that lost nothing, and the rows and records written. It adds* **no sentence of its own** *about what the figures mean, which is asserted as a property of its output.* `CA-7` *and* `CA-8` *are the owner's and are what the epic now waits on.* ***Corrected 2026-12-28***, the
same day: *this paragraph reported* `CA-12`'s *count as an **open point**, the criterion's* **eight**
*values against the nine of* `#117`'s *table. It is not open and never was.* `RF-15`'s *own note of
2026-12-27 already reconciled them — and there are **four** counts, not three: **seven** inherited
from* `scipy`*, **eight** parameters this constant fixes (*`CA-12`'s*, the seven plus* `nperseg`*),
**nine** keys* `declared()` *hands a report (plus the estimator), and **ten** fields the constant
carries to express them (*`nperseg` *takes two). None is wrong about what it counts and no figure
moves under any of them. The error came from a hand-over note written hours before that correction
and carried forward without checking it against the PRD; it is rectified on* `#124` *and anchored in*
`tests/test_spectra.py` *so the four counts are checkable over the output rather than told in
prose — which is* `Q-014`'s *option D over its option C, applied to a count.*

***`PRD-002` is `done` since 2026-12-13.*** The owner ran `CA-8` against the downloaded copy and
read the three verdict lines — `participants: 18`, `all 70/7/63: True`, `one 60.000 s baseline each:
True` — which, with `CA-9` ticked on 2026-12-11 and the six stories closed, meets every criterion.
The agent had run the same command earlier in the day; that is not what the criterion asks. **Step 3
of the analysis cycle is the first one this repository can actually perform**, and what it produces
is 1,260 epochs of 1,500 samples that each say which samples they were, from which participant, at
which difficulty band, under which filter, from which version of the dataset, and how many samples
the recording had already lost inside them. None of them says anything about a mind, which is
`PRD-003`'s problem and not a defect of this one.

*And `#63` closed the last story of the epic by refusing something.*
Five stories built; this one **prohibits**. A per-participant transform may be fitted on the 60 s
fixation — where there is no trial, no band and no label to leak — and asking to fit it on the
labelled trials is refused with its reason, naming `Q-012`, which **deferred** that option rather
than rejecting it. Two documents had said in writing that they were owed this assertion; both are
updated. The limit is stated too: what is enforced is the **named** path, not a sandbox.

*And `#62` counted what the dataset lost, without throwing anything away.*
Every window — epoch and reference alike — now says how many samples `DS-003` itself marked as
dropped inside it, counted as the **intersection** of each annotation with the window. The finding
that came with it: **rows are not samples.** The 9,032 figure this repository had been carrying is
the number of annotation **rows**; they cover **18,543 samples**, and `Q-007`'s denominator was
corrected along with the two figures that moved. Measured: **8,137** dropped samples inside the
1,260 calc windows, 92.3 % of trials touched, worst **113** of 1,500, and **1,207** inside the 18
reference windows that `Q-012` normalises against. **Nothing is rejected** — a window that is
entirely dropped samples is still emitted, and a tripwire refuses to hand back fewer epochs than
the table has trials, naming `Q-007` as the reason it must not.

*And `#61` closed the day: the filter now travels with what it filtered.*
`signal/filters.py` declares what a filter is and `signal/filtering.py` applies it, the second and
last of `ADR-0006`'s two call sites. `RF-7`'s *declared equals applied* holds **by construction**:
the parameters are not an argument a caller passes but something filtered samples carry, so an epoch
cannot declare a filter it did not get. The response was **measured instead of computed**, which
corrected two numbers `Q-013` had recorded from the arithmetic of a lone third-order stage — at
50 Hz, **14.25 %** of power survives one pass and **2.03 %** the zero-phase application, not 20.8 %
and 4.3 %. At the edges the old arithmetic was exact; at the skirts it was not, because what MNE
designs for two edges at once is steeper. And the owner decided which channels the filter touches
(option A, 2026-12-13): the **19** that `channels.tsv` declares as EEG, with the other five named and
left — measured the same day, **the ECG channel is `D1` in seven participants and `D3` in eleven**,
so the selection is read from the dataset's declaration and never from a name or a position. One
defect of `#58` was fixed on the way: `Samples` claimed `V` for five channels that declare no unit,
and now carries a unit per channel.

*And `#60` landed the same day too, so this repository can produce an **epoch**.*
`src/neuroprofile/signal/` exists — the package the architecture had carried as `planned` since day
one — and `windows.py` cuts every trial's `[cue - 6 s, cue)` window and the reference beside it, in
samples, each carrying its provenance. On the real copy: **1,260 epochs, every one exactly 1,500
samples**, references of 15,000 but `sub-003`'s **14,999**, truncated by the one sample `Q-015`
predicted and **declaring** it. The baseline cannot become a class, because `Reference` has no band,
no label and no condition field at all. And a test that *passed when it should have failed* is
recorded rather than quietly fixed: stretching the reference to 66 s was masked by `RF-10`
truncating it back to 15,000 samples, so the test now asserts the window **asked** for before the
samples it became.

*And `#58` landed the same day, so this repository can read a sample.*
`src/neuroprofile/data/brainvision.py` turns a `Recording` into a `numpy` array of
`(channels, samples)` **in volts**, with the names, the rate and the unit beside it, and `ADR-0006`'s
two-call-site boundary is now **a test** rather than a sentence: only the modules in `MNE_ALLOWED`
may import MNE, seen to fail against a real `signal/` module that imported `mne` and took a `Path`.
The header's claims are checked and not believed — the declared variant, the channel count against
the binary's **exact size**, the rate against the sidecar, the names against `channels.tsv`, and a
`DataFile` that may not point anywhere but beside the header. The size check earns its place on a
measurement: **MNE reads a header declaring four channels over a binary holding three without
complaining**, and every sample lands in the wrong channel. MNE is **BSD-3-Clause**, verified from
the installed licence file; the environment grows from 10 to 39 packages, `pooch` and `mne.datasets`
are banned from every module of ours, and **`macos-latest` is back on the pull-request matrix** with
`ADR-0001` amended rather than left stale. And `Q-007` now carries the price of
the referent's threshold on this dataset: dropped samples fall inside **92.3%** of calc windows, but
only **11 trials of 1,260** exceed `max_dropped_samples_eeg: 35.0`. **And cutting them met `ADR-0004`'s
trigger**, noted there on 2026-12-13: the orchestrator is now the next piece of factory work and not a
pending condition, with one prerequisite left — the orchestrator itself — since the reference's files
are read and `ADR-0005` answers the two-machine problem.

*Unblocked the same day.* **`ADR-0006`**: MNE-Python enters the dependencies and may be called from
**exactly two places** — `read_raw_brainvision` in `#58` and the IIR filter in `#61` — stopping at the
array boundary, which **a test asserts**. What decided it was not the reader, which is small and
measured: the referent's `stage2_preprocess.py` filters with MNE's IIR path, whose default phase is
**zero**, and a zero-phase pass **squares the magnitude response**. So `RF-7`'s four values do not
identify a filter, and `Q-013` adopted them *for comparability*. The dependency also obliges
`macos-latest` back onto the pull-request matrix in `#58`'s own pull request (`ADR-0002`). **These are the first
stories in this repository that decide no science**, which is what made them `ADR-0004`'s trigger.

*And later on 2026-12-11, **`PRD-001` is `done`*** — the first PRD of this repository to close.
Story `#50` made the reader accept `DS-003`'s real events table (`require_difficulty_shape` refused
**18 of 18** participants and now refuses **none**, without becoming lenient: every unlabelled row
must be a cue of a band in the same file or one of four declared block markers), and the owner
ticked **`CA-8`** on the walk through the public readers against the real copy — 18 of 18 read,
one band tuple of seven, **70 / 7 / 63 identical in all 18**, baseline window exactly 60.0 s,
9,032 dropout annotation rows kept. Epic `#26` is closed with it.

What `PRD-001` does **not** leave behind: no epoch, no feature, no model, no number about a mental
state. It leaves a reader that **refuses what it does not understand** and a dataset whose shape is
written down where the next layer can read it.

`Q-001` (which datasets), `Q-003` (which split), `Q-002` (which label) and `Q-009` (what one trial
is) of
[`science/open-questions.md`](science/open-questions.md) are closed — the first two on 2026-12-08,
`Q-002` on 2026-12-09 — so **no open scientific question blocks PRD-001 (dataset ingestion)**.
The owner moved `PRD-001` to `ready` on 2026-12-10, which is
[`process/workflow.md`](process/workflow.md) step 3 and the owner's alone. Steps 4 and 5 followed:
**epic `#26`, sliced into seven stories `#27`–`#33`**, six of which need no further decision.
**`ready` is not permission to download anything** — `ADR-0003`'s approval is a separate decision,
it has not been given, and it is what story `#33` waits on.

> *Corrected 2026-12-11.* The approval **was** given, on 2026-12-10, and story `#33` is closed; see
> the paragraph on `DS-003` being on disk, above. The sentence is left as it was written because it
> states the rule correctly — `ready` is still not permission — and only its tense is stale.

What `Q-002` settled, in one line, because a PRD that ingests `DS-003` has to carry it: the
**construct** this product models is cognitive load relative to the individual's own capacity, and
the **label the first pipeline models** is `DS-003`'s `difficulty_range` — nominal item difficulty,
never experienced load. A result on one label is never evidence about the other.

**`PRD-001`'s scope is `DS-003` alone**, decided by the owner on 2026-12-09 and already implied by
`Q-001`'s verdict table — *"PRD-001 ingests this one, alone"*. So **`DS-004` is not a prerequisite
of `PRD-001`**: it gates ingestion from the original COG-BCI release, which belongs to a later PRD.
**It was written on 2026-12-10** — see the index below — which changes nothing inside `PRD-001`:
writing a datasheet ingests nothing, downloads nothing and approves nothing.

*Corrected 2026-12-09.* This paragraph used to say that `PRD-001` inherited `DS-004` as a
prerequisite, which contradicted the verdict it claimed to inherit from. The precise statements
elsewhere — `Q-001`'s own obligation and `DS-002`'s Decision section — had it right: `DS-004` is
required *before anything is ingested from COG-BCI*, not before `PRD-001`.

What holds for every dataset: nothing is ingested from a dataset without a datasheet, and
`ADR-0003`'s separate approval to download is asked for **one dataset at a time**. It has been
given **once**, for `DS-003` on 2026-12-10, and for no other.

## Index of datasheets

One datasheet per dataset considered, in [`science/datasets/`](science/datasets/). `ADR-0003`
point 5 makes the sheet a precondition for entering a dataset at all: *a dataset with no datasheet
is not a candidate, it is a rumour.*

| ID | Dataset, as the provider publishes it | Licence | Where `Q-001` left it |
|---|---|---|---|
| [DS-001](science/datasets/DS-001-cognitive-overload-and-rest.md) | OpenNeuro `ds008302`, cognitive overload and rest, 124 participants | CC0 | **IN, conditionally** — third, and not ingested while its staircase rule is unreadable |
| [DS-002](science/datasets/DS-002-neuroergonomic-2021.md) | NEMAR `nm000206`, a MOABB **derivative** of COG-BCI, 15 participants | CC-BY-SA-4.0 | **OUT** — a fraction of its own source |
| [DS-003](science/datasets/DS-003-arithmetic-8-level.md) | OpenNeuro `ds007262` v1.1.0, 8-level arithmetic, 18 of 20 participants | CC0 | **IN, and first** — the one `PRD-001` ingests, alone |
| [DS-004](science/datasets/DS-004-cog-bci.md) | Zenodo `7413650` **version 4**, the original COG-BCI database, 29 participants, 3 sessions | CC-BY-4.0 | **adopted in direction, second** — the ingestion verdict is **not taken**, and `Q-008` asks about its label |

`DS-004` was written on 2026-12-10 against the Zenodo record, the provider's `COG-BCI_info.pdf` and
the descriptor paper. **Of this table, only `DS-003` has been downloaded** — on 2026-12-10, EEG
only, by the owner's `ADR-0003` approval. For `DS-001`, `DS-002` and `DS-004` that approval is a
separate decision and it has not been given.

## Index of ADRs

| ID | Title | Status |
|---|---|---|
| [ADR-0001](architecture/adr/0001-branching-and-commit-conventions.md) | Branching and commit conventions | accepted |
| [ADR-0002](architecture/adr/0002-cross-platform-toolchain.md) | Cross-platform toolchain | accepted |
| [ADR-0003](architecture/adr/0003-eeg-data-outside-git.md) | EEG data outside Git | accepted |
| [ADR-0004](architecture/adr/0004-the-agent-factory.md) | The agent factory: permissions, budget and the record | accepted |
| [ADR-0005](architecture/adr/0005-one-launching-machine.md) | One machine launches the factory | accepted |
| [ADR-0006](architecture/adr/0006-mne-as-a-tool-not-the-architecture.md) | MNE as a tool, not as the architecture | accepted |

## Conventions

- Each PRD carries YAML frontmatter with `id`, `status`, `priority`, `depends_on`, `epic`.
- PRD states: `draft` -> `ready` -> `in-progress` -> `done` (or `deprecated`).
- Functional requirements are `RF-n`, non-functional `RNF-n`, acceptance criteria `CA-n`. Every
  issue and every pull request cites the ones it covers.
- Identifier series are never reused and never renumbered: `PRD-`, `ADR-`, `Q-`, `DS-`, `C-`.
- `C-n` is a **generalisation claim** of
  [`science/validation-protocol.md`](science/validation-protocol.md) — `C-1` unseen participant,
  `C-2` unseen session, `C-3` unseen device. It was added to this line on 2026-12-08, after being
  used for a day without being registered here, which made this list incomplete rather than merely
  unopinionated.
- **`C-n` keeps its name. Decided by the owner on 2026-12-08, and this question is closed.** The
  near-collision with `CA-n` above is real — `C-` is a claim of the validation protocol, `CA-` is
  an acceptance criterion inside a PRD, and they are one letter apart — but the rename was priced
  rather than guessed, and the price was paid for nothing it would buy. Measured on 2026-12-08:
  **70 occurrences across 12 files**, up from 61 across 10 the same morning, including an
  **accepted** protocol and a **closed** question. Measured at the same time: **no file in the
  repository contains both series.** The hazard is not in the documents where each identifier
  lives; it is in a pull request or an issue that cites both, which is why the control is a rule
  about how they are written and not a rename:

  > **An identifier of either series carries its noun beside it on first use in any pull request,
  > issue or commit message:** *claim `C-1`*, *criterion `CA-3`*. Two words, and the two series
  > stop being distinguishable only by a letter.

  This matters in exactly one place, and that place is coming: a pull request implementing a story
  of a PRD that touches the split will cite `CA-n` for what the story must satisfy and `C-n` for
  what the split licenses, in the same body.
- Epics and stories live in GitHub Issues. A PRD links its epic.
- An accepted ADR is never edited: it is superseded by a new one, or amended with a dated note.
