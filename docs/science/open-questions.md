# Open scientific questions

What this project does **not** know yet. Anything downstream of an open question is not settled
either, and no model work starts on top of one.

Identifiers are never reused and never renumbered. **Next free identifier: `Q-020`.**
*Corrected 2026-12-11: this line still said `Q-012` after `Q-012` had been opened on 2026-12-10.*

Each question states what would settle it, because a question with no answerable test is an
opinion.

---

## Q-001 — Which of the candidate datasets actually qualify?

**Status:** **closed 2026-12-08** — the second question in this file to close · the verdicts are
below, and they create one new obligation that `PRD-001` inherits

**The verdicts, taken by the owner on 2026-12-08** on the agent's recommendation, after the owner
chose to read the publications first rather than waive the specification's §6 requirement:

| Dataset | Verdict | Position | What it carries |
| --- | --- | --- | --- |
| [`DS-003`](datasets/DS-003-arithmetic-8-level.md) | **IN, and first** | `PRD-001` ingests this one, alone | `C-1`, with a published group-holdout number to beat |
| [`DS-002`](datasets/DS-002-neuroergonomic-2021.md) (MOABB derivative `nm000206`) | **OUT** | — | rejected: a fraction of its own source |
| The original **COG-BCI** release on Zenodo | **adopted in direction** | second | `C-1`, `C-2`, `C-3`, and the only perceived-load label in the portfolio |
| [`DS-001`](datasets/DS-001-cognitive-overload-and-rest.md) | **IN, conditionally** | third | `C-1` at large N, `C-3`; **not ingested** until its staircase rule is readable or the gap is accepted in writing |

**Why `DS-003` first, which inverts the agent's earlier advice.** It is the only candidate that
arrives with an honest figure to beat under the split this project requires — 0.269 group-holdout.
`DS-002`'s better-known 69.40% is within-participant, so no cross-participant result of ours could
be compared to it in either direction. Its benchmark also preprocesses inside the fold and
publishes the pipeline, which gives `C-1` a published reference implementation. Full reasoning in
each sheet's Decision section.

**The obligation this creates, and it is not small.** Adopting the original COG-BCI release is a
**change of dataset**, not an upgrade, so this file's own rule applies: *a dataset with no
datasheet is not a candidate, it is a rumour.*

> **`DS-004` must be written for the original COG-BCI release before anything is ingested from it.**
> It does not exist. Until it does, the decision above is a decision about direction only.

So this question closes on what it actually asked — *which of the three named candidates
qualify* — and all three now have a verdict with reasons and conditions recorded. It does **not**
mean the portfolio is documented: `DS-004` gates ingestion from COG-BCI, and `ADR-0003`'s separate
approval to **download** has not been given for anything.

*Corrected 2026-12-09.* This sentence used to call `DS-004` *"a prerequisite of `PRD-001`, listed as
such"*, which contradicted the verdict table above: `PRD-001` ingests `DS-003` **alone**, so nothing
it does touches COG-BCI. The blockquote two paragraphs up had the condition right all along —
*before anything is ingested from it* — and this summary of it drifted.

*Overtaken 2026-12-10, and left standing as the record of what was true at closure.* Both of the
conditions in that paragraph have since been met, in the other order: `DS-004` was written on
2026-12-10, and the `ADR-0003` approval was given the same day — **for `DS-003` alone**, EEG only.
For `DS-001`, `DS-002` and `DS-004` it still has not been given.

**What is still true of the §6 gap:** `DS-001`'s Methods were not read and cannot be by any
available route. That is the one remaining gap, it is recorded in its sheet, and it is why that
dataset is third and conditional rather than first.

### What was done on 2026-12-08, before the verdicts

The three named candidates were reviewed against their own BIDS
metadata and now have datasheets:

| Sheet | Dataset | Licence | Participants | What it turns on |
|---|---|---|---|---|
| [DS-001](datasets/DS-001-cognitive-overload-and-rest.md) | OpenNeuro `ds008302`, cognitive overload and rest | CC0 | 124 | difficulty is **adaptive to the participant**, so it is confounded with ability |
| [DS-002](datasets/DS-002-neuroergonomic-2021.md) | NEMAR `nm000206`, Neuroergonomic 2021, MATB-II | **CC-BY-SA-4.0** | 15 | a MOABB **derivative**, share-alike; the only candidate with sessions, counted at two |
| [DS-003](datasets/DS-003-arithmetic-8-level.md) | OpenNeuro `ds007262`, 8-level arithmetic | CC0 | 18 of 20 | **randomised** difficulty, so it is not confounded with time; but no dataset publication was found |

**Why it was still open until the verdicts.** Three reasons, none of which an agent could close —
the first two are now settled, the third was settled by the owner above:

1. **STEW and LEMON have no datasheet** — but the specification, read on 2026-12-08, does not make
   them candidates. It says other public datasets *"se podran evaluar"* **provided** their
   methodology and labels suit the model's concrete objectives. They are a conditional option, not
   part of the first portfolio, so this question does **not** need a datasheet for them in order to
   close. Whether to open that option is still the owner's call.
2. ~~**The specification requires the publications to be reviewed**, and they were not read.~~
   **Closed 2026-12-08, on the owner's instruction to read them before giving the verdicts.** What
   the review found, and it changed every sheet:

   | Dataset | Publication | Status of the reading |
   | --- | --- | --- |
   | `DS-001` | Kotyusov *et al.* (2026), *One digit too many*, **bioRxiv preprint**, CC-BY | **Identified, abstract only.** bioRxiv refuses automated access (Cloudflare 403) on the article page, the JATS source and a real browser; Europe PMC indexes it as `PPR1358845` with no full text. Metadata verified twice, independently |
   | `DS-002` | Hinss *et al.* (2023), Scientific Data 10:85 | **Read in full** via `PMC9918545`. Peer-reviewed, and a genuine dataset descriptor |
   | `DS-003` | Booth, Mehmood and Zeinali (2026), Bioengineering 13(7):820 | **Read in full** via `PMC13405904`. A benchmark, not a descriptor — but by one of the dataset's own authors |

   **`DS-003` was said to have no publication. It has one, and it is the most useful of the three.**
   That claim was a failure of searching, not a fact: one web search on the authors and the
   accession number found it. It reports three validation protocols separately, states that only
   the participant-aware one may be cited as generalisation, and **quantifies the inflation from
   ignoring the participant grouping** on this very dataset.

   The other corrections are in the sheets: `DS-002`'s demographic contradiction is **resolved and
   no number was wrong** (the derivative inherited its parent's 29-participant metadata); its three
   MATB-II levels are **different combinations of subtasks**, a confound no sheet had recorded and
   which its own authors raise; the release has **four tasks, three sessions one week apart and an
   RSME subjective scale after every task**, none of which is in the derivative. `DS-001`'s adaptive
   design is **individually normalised on purpose** — span versus span+1 — which this sheet had
   mischaracterised as a defect, and its participant count disagrees with the paper by one.

   One gap remains, and it is narrower than the original: **`DS-001`'s Methods have not been read.**
   Its staircase rule, condition order, instrument for the subjective measure and exclusion
   criteria rest on an abstract. Everything attributed to it is marked as such.
3. **The verdict on each of the three is the owner's**, per the canon. Every sheet's Decision
   section is deliberately unfilled.

The specification names three candidates plus STEW and LEMON as possibilities, and says explicitly
that this is a research portfolio and not a final selection. Before any of them enters the
pipeline, each needs its publication, labels, acquisition conditions, data quality and licence
reviewed.

**What settled it:** a datasheet per candidate in [`datasets/`](datasets/) following
`_template.md`, each publication reviewed, and the owner's decision on which ones are in — taken
2026-12-08 and recorded at the top of this question. *A dataset with no datasheet is not a
candidate, it is a rumour*, which is exactly why adopting the original COG-BCI release obliges
`DS-004` before anything is read from it.

## Q-002 — What exactly is the label, in each dataset?

**Status:** **closed 2026-12-09** — the third question in this file to close · it closes on what it
asked, and it creates one obligation that nothing else in this file tracks

**The decision, taken by the owner on 2026-12-09** on the agent's recommendation. The question
turned out to contain two, and answering only one of them would have been wrong in both
directions:

| Level | Answer |
| --- | --- |
| **The construct this product models** | **Cognitive load relative to the individual's own capacity.** |
| **The label the first pipeline models** | [`DS-003`](datasets/DS-003-arithmetic-8-level.md)'s `difficulty_range` — **nominal difficulty of the arithmetic item**, seven Q-value bands plus a baseline |

**Why two levels and not one.** [`../product/vision.md`](../product/vision.md) says *"people do not
respond identically to the same task"*, and its principles commit to progressive personalisation
and to a Cognitive Digital Twin. Of the three available dependent variables, the one that embodies
that is `DS-001`'s span-relative contrast; the one **furthest** from it is `DS-003`'s `Q-value`,
which is a property of the question and identical for everyone who sees it. So naming only `DS-003`
would have made this project's stated hypothesis the opposite of its vision, and naming only
`DS-001` would have rested the first label on a staircase rule that **cannot currently be read**.
The two-level answer takes neither of those.

It also says plainly what the first pipeline is for: it is a **plumbing and protocol** exercise
against the only honest number in the portfolio — 0.269 group-holdout — and not the scientific
hypothesis.

**The rule that stops this becoming a loophole**, and it is the single most important sentence of
this closure:

> A result obtained on one label is **never** reported as evidence about another, and never as
> evidence about the construct unless the label **is** the construct's. The first pipeline's number
> is a statement about the nominal difficulty of an arithmetic item. It is not a weak statement
> about cognitive load; it is not a statement about cognitive load at all.

**What the first pipeline may claim:** that EEG features discriminate the `difficulty_range` band
of the item being shown, in participants the model has not seen (`C-1` of
[`validation-protocol.md`](validation-protocol.md)), reported against the published **0.269
group-holdout** figure and against a trivial baseline (`Q-004`), with per-participant dispersion
(`Q-005`).

**What it may never claim:** that it measures experienced or perceived load; that it measures load
relative to anyone's capacity; anything about a participant's state. Not even *"task demand"*
without the qualifier `DS-003`'s own sheet insists on — the Q-value was computed **before any
participant saw the question**.

### The obligation this closure creates

**The construct named above has no documented label in any datasheet.** That was checked rather
than assumed, sheet by sheet:

| Dataset | What its Labels table documents | A label for individual-relative load? |
| --- | --- | --- |
| [`DS-003`](datasets/DS-003-arithmetic-8-level.md) | `difficulty_range`, `trial_type`, pupil diameter as a covariate | **No**, and its own sheet says so |
| [`DS-001`](datasets/DS-001-cognitive-overload-and-rest.md) | rest/task, **sequence length** (`behavioural`, *"varies per participant"*), per-digit recall | **Not as documented.** The span-versus-span+1 contrast is **not a row in that table**: it comes from the publication's abstract |
| COG-BCI | — | **No sheet exists.** `DS-004` is unwritten |

So the construct is named on the strength of one publication read in full (`PMC9918545`) and one
abstract, and the portfolio currently offers a **proxy** for it and nothing more. That is stated
here so that no later document can treat the construct as something this project already measures.

There are two routes to a documented label for it, and each carries a prerequisite this file
already tracks elsewhere:

1. **COG-BCI's `RSME`** — a perceived-load label, per task per session. Needs **`DS-004`**, per
   `Q-001`'s verdicts: *a dataset with no datasheet is not a candidate, it is a rumour.*
2. **`DS-001`'s span-versus-span+1 contrast** — load relative to that person's own capacity by
   construction. Needs either its Methods to become readable **or** the owner's acceptance of the
   gap in writing. Neither has happened, and the second is not an agent's to take.

Until one of them lands, **a claim phrased in terms of the construct is unavailable**, exactly as a
perceived-load claim was unavailable before.

**Updated 2026-12-10.** Route 1's prerequisite is met: [`DS-004`](datasets/DS-004-cog-bci.md) is
written, so the table row above that reads *"No sheet exists"* records what was true on 2026-12-09
and not what is true now. **The route is open and it is not walked**: reading the record turned the
RSME from a label waiting for a datasheet into a decision with three parts — what kind of quantity
it is, what granularity it has, and what it drifts with. That decision is the owner's and is asked
as `Q-008` below. **A claim phrased in terms of the construct is still unavailable**, and this
closure is unchanged by the new sheet.

### What this does to `C-3`, which is the consequence nobody would look for

[`validation-protocol.md`](validation-protocol.md) already records the problem and hands it to this
question: *"`C-3` compares models trained on labels that are not the same quantity … `Q-002` governs
that, and until it is settled a device-transfer number is a technical result, not a scientific
one."*

Closing `Q-002` does **not** settle it. It makes it sharper and slightly worse: `DS-003`'s
`Q-value` and COG-BCI's `RSME` are not the same quantity in any sense, so a model transferred
between them answers no single question. The condition is therefore named here rather than left to
be rediscovered:

> **`C-3` remains a technical result, not a scientific one, until two datasets in the portfolio
> carry a label of the same kind.** This binds `Q-006` and, through it, the Cognitive Digital Twin.

### The original question, and what settled it

EEG does not measure cognitive workload. A model can only learn the association between signal
patterns and something that was actually recorded. That something differs per dataset: a rest/task
contrast, a difficulty level, a behavioural score, a subjective questionnaire. These are not
interchangeable, and a model trained against one cannot claim the other.

**What would settle it:** for each selected dataset, the label documented in its datasheet as one
of `condition`, `behavioural` or `self-report`, with the exact field it comes from, plus an
explicit statement of what the resulting model may and may not claim.

**Advanced 2026-12-08.** Done for all three candidates, in their Labels sections. Three findings
are worth lifting out of them:

- ~~**Not one of the three has a self-report label.**~~ **Corrected 2026-12-08 by reading the
  publications.** That sentence was a statement about the *released files reviewed here* presented
  as a statement about the *studies*, and both of the studies that have a readable description did
  collect a subjective measure:
  - **`DS-002`:** the **Rating Scale Mental Effort** was administered after *every* task in *every*
    session — a 150 mm scale from "absolutely no effort" to "extreme effort" — plus the Karolinska
    Sleepiness Scale three times per session. It is in the **original COG-BCI release on Zenodo**
    and **not** in the MOABB derivative this project was looking at. The paper also reports it
    drifting downward across sessions at constant difficulty, which is a measured argument for C-2.
  - **`DS-001`:** the abstract states *"subjective mental demand increased"*, so a measure exists.
    Which instrument, how often, and whether it is released are **unknown** — the full text is
    behind an automated-access block.
  - **`DS-003`:** none found, and the benchmark paper uses none.

  So the correct statement is narrower and more useful: **no self-report label is available in the
  files currently identified, but one certainly exists upstream of `DS-002` and probably upstream
  of `DS-001`.** Obtaining it is a decision about *which release* to take, not a dead end. On the
  current portfolio a perceived-load claim is still unavailable.
- The usable labels are `condition` in every case, plus `behavioural` in DS-001 (per-digit recall)
  and possibly in DS-003 (not established).
- `DS-003`'s label field is `difficulty_range`, whose values are **one baseline plus seven** Q-value
  bands, not eight task difficulties. The dataset's name says eight levels; a pipeline that
  believes the name will mislabel baseline as a difficulty.

**Unblocked 2026-12-08.** This used to say *"this cannot close until the datasets are selected,
which is Q-001."* They are selected, so the blocker is gone and this is now the next question in
line.

**Answered 2026-12-09.** This block used to end by naming what the question still needed — *"which
label this project actually models"* — and listing the three dependent variables on offer:

- `DS-003`: `Q-value`, nominal **item** difficulty, seven ordered bands plus a baseline.
- `DS-001`: **span-relative** overload (span vs span+1), i.e. difficulty normalised per person.
- COG-BCI (`DS-004`, unwritten): condition **and** an `RSME` subjective rating per task per session.

They are three different dependent variables, and a model trained on one does not answer a question
asked of another. Choosing among them was the owner's, per the canon, because it is the hypothesis.
**The choice is at the top of this question**, and it chose a construct and a first label separately
rather than conflating them.

## Q-003 — Which split prevents leakage, and is it enough?

**Status:** **closed 2026-12-08** · the first question in this file to close

**What closed it:** [`validation-protocol.md`](validation-protocol.md), **accepted** by the owner on
2026-12-08, with one rule per claim — C-1 unseen participant, C-2 unseen session, C-3 unseen device
— the rules executing in [`validation.py`](../../src/neuroprofile/validation.py) and asserted in
[`test_validation.py`](../../tests/test_validation.py).

It closed on acceptance rather than on the file existing, which is the distinction this file is for.
The protocol now governs every reported metric; the questions it does **not** answer are `Q-004`
(the baseline), `Q-005` (the metric and uncertainty) and `Q-007` (what rejects a recording). A split
licenses a sentence. It does not say whether the number in the sentence is any good.

Segments from one recording are highly correlated, so a random split over epochs inflates any
score. The plausible options are splitting by participant, by session, or both, and the right
choice depends on which generalisation claim is being made.

**Which claims, settled by the specification** (read 2026-12-08). This question used to treat the
choice of claim as open. It is not: section 7 of the specification requires *"prevencion de data
leakage, especialmente entre sesiones y participantes"* and *"evaluacion de la generalizacion entre
personas y dispositivos"*. So **all three claims are in scope by the owner's own statement** —
unseen participant, unseen session, unseen device — and the protocol needs one rule for each rather
than a single rule to be chosen between them.

The same section adds a fourth requirement that belongs here: *"un resultado de alta precision
sobre un unico dataset no sera suficiente para considerar validado el modelo"*. A metric from one
dataset is a result; validation needs more than one.

What the datasheets say each candidate can actually support:

| Claim | DS-001 | DS-002 | DS-003 |
|---|---|---|---|
| Unseen participant | yes, 124 | yes, 15 — so leave-one-participant-out, not a single split | yes, 18 |
| Unseen session | not stated as sessions | **yes, and only here**: 2 per participant, counted on 2026-12-08 — so two folds, both reported | **no** — one session per participant |
| Unseen device | only across datasets: 64-ch Brain Products vs 62-ch ActiCHamp vs 19-ch mobile at 250 Hz | | |

So the device claim is only testable **between** datasets, which is the same reason the
specification asks for more than one.

**What would settle it:** a written split policy in a validation protocol document, one rule per
generalisation claim (unseen participant, unseen session, unseen device), **and a test that fails
if a split places epochs of the same participant on both sides.** The test is the part that makes
it real; the prose alone has never stopped a leak.

## Q-004 — What is the baseline each result must beat?

**Status:** **closed 2026-12-29** — the fourteenth question in this file to close · open since
bootstrap · **advanced 2026-12-08**, when the published figures were read with their splits, and
**advanced 2026-12-11**, when the pupillometry reached the disk · what it blocked: interpreting
any metric

*Advanced 2026-12-11, in its first half only.* `DS-003`'s **pupillometry is now on disk** — the owner
applied `PRD-001` §8's first recommendation, so `pupil/` (36 files, 388,987,452 bytes) and `ecg/`
(36 files, 113,844,279 bytes) sit beside `eeg/`, all `sha256` verified. That removes a *practical*
obstacle to the trivial-baseline half of this question: a pupil-diameter baseline no longer needs a
second owner approval before it can be tried.

It answers nothing. **No code here reads either modality**, which baseline is the right one is still
open, and the published figures in the table below are unchanged. What is recorded is only that the
bytes are available — not that a baseline was chosen, and not that pupil diameter is the one.

An accuracy figure means nothing on its own. It needs a trivial baseline (majority class, a single
band-power feature) and, where one exists, a published result on the same dataset and the same
split.

**What the publications supply, with their splits — read 2026-12-08.** The second half of this
question is now answerable for two of the three candidates, and the splits are the whole story:

| Dataset | Published figure | Protocol it was obtained under | Usable as a `C-1` reference? |
| --- | --- | --- | --- |
| `DS-002` | **69.40% ± 12.50%** accuracy, MATB-II 3-class, Riemannian MDM | 5-fold CV over epochs, **not grouped by participant**; analysed per participant | **No.** This is within-participant, the split `C-1` forbids |
| `DS-002` | chance ceiling **41.7%** (upper limit of the 95% CI for 33%) | — | Yes, as a chance level |
| `DS-003` | **0.382** mean best-balanced accuracy | within-participant, stratified 80/20 inside each participant | No |
| `DS-003` | **0.321** | pooled-stratified, participants on both sides | **No — this is the leakage case, included by its authors as a demonstration** |
| `DS-003` | **0.269** | **group-holdout, leave-2-participants-out × 5** | **Superseded 2027-01-01**: read as a single figure here, it is a mean over five class scenarios and four modalities. The `C-1` number to beat is the per-cell **0.201** — see the 2027-01-01 amendment below |
| `DS-001` | none found | — | — |

Two consequences, and the first one is the point of this question:

1. **The best-known figure on `DS-002` cannot be used as our baseline.** 69.40% is a
   within-participant score. Beating it with a cross-participant model would be a real achievement
   and failing to beat it would mean nothing, because the two numbers answer different questions.
   Cited without its split it would make any cross-participant result look like a regression.
2. **`DS-003`'s authors measured the inflation**: 0.321 pooled-stratified against 0.269
   group-holdout on the same data, same features, same models. About **5 points of balanced
   accuracy bought by ignoring the participant grouping**, and about 11 by evaluating
   within-participant. That is `C-1`'s justification, quantified, on a dataset in this portfolio.

### The decision

**Option A, taken by the owner on 2026-12-29** on the agent's recommendation, from four labelled
options. The rule:

> **Every reported result carries three floors, each with the split it was obtained under.**
>
> 1. **The chance level and the majority class** of the set the result was evaluated on.
> 2. **A single-feature baseline** — one band-power feature, **named and frozen before any score
>    is read**, fitted and evaluated under the same `C-1` split as the result it is a floor for.
> 3. **The published group-holdout figure on the same dataset**, cited with its protocol and
>    never as a bare number. For `DS-003` that is **0.269** balanced accuracy,
>    leave-two-participants-out five times over.
>
> A figure that clears none of the three is not reported as a result.

> ***Amended 2027-01-01 by the owner: the third floor's figure is 0.201, and the rule above is not
> edited.*** **What changed is which number floor 3 names, not that it has one.** The publication's
> scenario table was read first-hand on his authorisation while `PRD-005` §8 `A` was being put to
> him — Europe PMC `PMC13405904`, 257,896 B, `sha256 ba279a14…`, **CC BY**, never into this
> repository, the command and the tables in
> [`../logbook/2027-01/2027-01-01T1342-the-scenario-table-read-first-hand.md`](../logbook/2027-01/2027-01-01T1342-the-scenario-table-read-first-hand.md) —
> and the **0.269 is not what this question took it for**:
>
> - it is a mean across **five class scenarios** of 8, 7, 7, 4 and 3 classes, **every one of which
>   carries a `baseline` class**, four of them dropping a difficulty band;
> - it is also a mean across **four modalities** — *(arithmetic)* Fused 0.309, EEG 0.277,
>   pupillometry 0.267, ECG 0.222 average to **0.26875** — two of which this project does not read
>   and one of which, ECG, is the paper's own weakest throughout;
> - each cell inside it is **the best of eleven models**, selected per fold by inner 3-fold
>   stratified cross-validation.
>
> **The owner's decision, from three candidates put to him with their costs:** floor 3 for `DS-003`
> is the **per-cell figure at the nearest cardinality — `0.201` balanced accuracy, EEG only,
> group-holdout** — and not the 0.269 and not the EEG-only scenario mean of 0.277. Its protocol,
> which *"cited with its protocol"* now means in full: **EEG alone, group-holdout
> (leave-two-participants-out × 5), a seven-class scenario that includes a `baseline` class with one
> difficulty band dropped, the best of eleven models with per-fold inner selection, 13 of the 18
> participants, 153 features, 6 s windows** — and `Q-019` with it, unchanged, since it is the same
> run on the same release.
>
> **The figure is read from two cells and they agree**: `omit_easiest` (logistic regression) and
> `omit_hardest` (random forest), both **0.201**. At eight classes the same column gives **0.170**.
>
> **Why the per-cell figure and not the means.** A floor that averages in pupillometry and ECG is not
> a floor for a pipeline that reads neither, and a floor that averages a 3-class scenario into a
> 7-class one is not a floor for either. What the choice costs is said with it: **0.201 is still a
> maximum over eleven models and ours is one frozen model**, so the comparison stays asymmetric in
> the referent's favour, and **no scenario matches a seven-class problem without a baseline class**,
> which is what `Q-011` leaves this project with. The floor is the nearest honest number, not an
> equivalent one.
>
> **What this does not do.** It does not reopen this question, does not touch floors 1 and 2, does
> not change the metric or the split, and does not withdraw anything: a result that fails 0.201 fails
> it. `Q-011`'s decision that the rest block is **not a class** stands — it was decided on the
> measurement that no events file carries `baseline` in `difficulty_range`, true in all 18 — while
> two statements made beside it do not: that the 0.269 *"is a seven-class figure"*, and that *"the
> reference pipeline does not create such a class either"*. The pipeline constructs the class in all
> five scenarios; the files do not hold it, and the inference ran from the second to the first.

> ***Qualified 2026-12-29 by the owner, hours after this closed, and the rule above is not edited.***
> **The third floor keeps its place and gains a named caveat**, because *"cited with its protocol"*
> now has something specific to cite. `Q-019` — opened the same day, after issue `#153`'s reading of
> `stage2_preprocess.py` — measured that the referent **infers volts or microvolts from the data
> itself** and, on `DS-003`, **rescales 15 of the 18 participants by 1e-6 and leaves 3 unchanged**
> (`sub-011`, `sub-014`, `sub-020`). Reading `stage5` and `stage6` first-hand the same day closed both
> of the ways that could have been harmless: the published model consumes the **scale-carrying**
> features too — `_select_feature_columns` is a denylist and the profile selects none — and **nothing
> re-standardises per participant**, since every pipeline step is fitted per column over the pooled
> training fold.
>
> **So floor 3's protocol is, from today, these three sentences and not only the split.** *Observation:*
> the 0.269 was obtained under leave-two-participants-out × 5 on features that, for 3 of 18
> participants, are carried on a scale 10⁶ from the other 15. *Inference, and only that:* that
> difference reaches the matrix the models were fitted on. *Unknown, and not knowable from the
> referent's repository:* whether any of the five held-out pairs contained one of those three — the
> split manifest is a run artefact and `analysis_pipeline/reports/` holds a 0-byte `.gitkeep`.
>
> **What this does not do.** It does **not** withdraw the floor, **not** reopen this question, and
> **not** change the metric, the split or any figure. A result that fails 0.269 is still a result that
> fails 0.269. What changes is that **the comparison may no longer be reported as a bare protocol
> either**: whoever cites the floor cites `Q-019` with it, and `Q-019` is open. The full reading, with
> digests and line numbers, is in
> [`../logbook/2026-12/2026-12-29T1703-stage5-and-stage6-read-first-hand.md`](../logbook/2026-12/2026-12-29T1703-stage5-and-stage6-read-first-hand.md).

**Why the second floor carries the weight, and this is the measurement the decision turned on.**
`DS-003`'s design is balanced — 180 trials in each of the seven difficulty bands — and after
`Q-007`'s rejection the surviving counts are `[177, 178, 178, 178, 178, 178, 180]`, 1,247 of
1,260, from the owner's own `CA-9` walk of 2026-12-27. Arithmetic over those counts, labelled as
arithmetic and not as measurement:

| Floor | On the surviving set |
| --- | --- |
| Chance, one of seven | **14.29 %** |
| Majority class, 180 of 1,247 | **14.43 %** |

They are **0.14 points apart**, because the rejection is nearly uniform across the bands. So floor
1 is free to compute and says almost nothing here: it catches a pipeline that is broken, not one
that is empty. On this dataset the floor that separates a real result from a flattering one is
**floor 2** — one number against 149,640.

**Why the third floor is comparable at all, and where it stops being so.** `Q-010` kept the
tutorial items, so this pipeline's footing is **ten items per band and 70 trials per
participant**, which is the footing the published 0.269 was obtained on. What still differs is the
preprocessing, which is this repository's, and the **13 epochs** `Q-007` rejects. Those
differences are why the figure is carried **with its protocol** and never as a bare number to
beat.

**Why A and not the rest.** This question's own *what would settle it* named two things: the
trivial baseline **and** every published reference with its protocol. **A** delivers both halves.
**B** drops the only external number this portfolio has, which the question itself asked to carry.
**C** keeps only that one, and a figure that clears chance but fails 0.269 would then have no
reading at all — you could not tell whether the pipeline or the features were at fault, and that
band is where a first result usually lands. **D** asks the sharpest question of the four and is a
PRD rather than a decision.

| | Option | Trade-off |
| --- | --- | --- |
| **A** | **Chosen.** Three floors: chance and majority class, a single frozen feature, and the published group-holdout figure with its protocol | Delivers both halves of what this question asks. Floor 1 is free, floor 3 is already written in the table above, floor 2 is one extra fit per fold. Costs three numbers beside every result, for as long as the project lasts |
| **B** | The trivial floors only; 0.269 kept as context and not as a bar | Safest against an unfair comparison, since the preprocessing is not theirs — but it discards the one external figure in the portfolio, which this question's own closing paragraph asked for |
| **C** | The published 0.269 alone | Rejected. Without floor 2 a figure between chance and 0.269 is uninterpretable, and that is the band most first results land in |
| **D** | Add a pupillometry floor now, from the `pupil/` bytes on disk since 2026-12-11 | The sharpest baseline there is — a non-EEG model answering *is the EEG needed at all* — but it needs a reader for a second modality that nothing has. It is a PRD, and it stays available: those bytes are verified and on disk |

**What this closure does not license.** It chooses no model and produces no result. It does not
authorise **reading** pupillometry or ECG: those bytes stay on disk and unread, and **D** above is
a future PRD and not a permission. It does not make 0.269 an apples-to-apples comparison — the
caveat two paragraphs up travels with it wherever it is cited. And it does not say **which** band-
power feature floor 2 uses: that is named in the PRD that computes it, and the binding half of the
rule is that it is named **before** any score is read, because choosing it afterwards is the
hyperparameter-by-score leak `C-1` forbids in its own words.

**The obligation it creates.** Whichever PRD first computes a metric inherits all three floors as
requirements, and `Q-005`'s reporting rule applies to them too — a floor is a figure and carries
its split. Nothing asserts this today because **nothing in `src/` computes a metric**, which is
the same sentence `Q-015` needed for three days: documentation is not enforcement until a test
fails without it.

**What would reopen it.** A second dataset arriving with its own published figure under a
`C-1`-compatible split — COG-BCI through `DS-004`, whose label `Q-008` is still open — or a
better `C-1`-compatible result published on `DS-003`. A new floor is the same rule applied
again, not a new question.

## Q-005 — Which metric, and how is uncertainty reported?

**Status:** **closed 2026-12-29** — the fifteenth question in this file to close · open since
bootstrap · closed the same day as `Q-004`, which is the other half of the same question: `Q-004`
says what a result must beat, this one says what a result *is* · half of it had already been
answered somewhere else, and that is the first thing below

Accuracy on balanced conditions, balanced accuracy, AUC, or a regression error are different
claims. A single number without a confidence interval over participants hides the between-subject
variability that is the whole point of this project.

**Half of this was already decided, in the protocol and not here.** [`validation-
protocol.md`](validation-protocol.md)'s `C-1` has said since bootstrap that the split is **leave-
one-participant-out at or below about twenty participants** and that a result reports **the per-
participant scores and their dispersion, never a bare mean**. What was open was the **metric** and
the **estimator of the spread** — and the sentence that pointed here for both.

### The decision

**Option A, taken by the owner on 2026-12-29** on the agent's recommendation, from three labelled
options. The rule:

> **The primary metric is balanced accuracy.** A result is reported as **the per-participant
> scores**, their **median** and their **interquartile range**; where a single interval is wanted
> it is a **percentile bootstrap over participants**. Never a mean with a symmetric interval, and
> **no figure without the split that produced it.**

**Why balanced accuracy.** It is the metric the one usable external figure is in — 0.269, group-
holdout, from `Q-004`'s table — so the comparison exists at all. On `DS-003` preferring it costs
nothing: the design is balanced and `Q-007` rejects nearly uniformly, so accuracy and balanced
accuracy almost coincide, 1,247 of 1,260 with a worst-band loss of 3 in 180. On a dataset that is
not balanced the two diverge, and then balanced accuracy is the one a majority class cannot
inflate.

**Why the median, the interquartile range and a bootstrap, with 18 participants.** Leave-one-
participant-out gives **18 scores**, one per person. A mean with a symmetric interval over 18
points assumes near-normality and hides skew: `DS-002`'s published **69.40 % ± 12.50 %** is
exactly that shape, and it cannot tell you whether one participant sits at 40 %. The median and
the interquartile range assume nothing, the 18 scores themselves stay as the evidence, and a
percentile bootstrap **resamples the participants**, which is the unit the uncertainty is actually
about. Between-subject variability is this project's object of study and not noise to be averaged
away.

| | Option | Trade-off |
| --- | --- | --- |
| **A** | **Chosen.** Balanced accuracy, leave-one-participant-out, the 18 scores with their median and interquartile range, and a percentile bootstrap over participants where a single interval is wanted | Comparable with the external figure, uses all 18 points, assumes no distribution, and leaves the spread visible rather than summarised |
| **B** | Balanced accuracy with a mean and a 95 % interval over participants | One familiar line, and the shape `DS-002` publishes. Rejected: over 18 points it asserts more than the data gives, and a symmetric interval flattens exactly the asymmetry this project exists to see |
| **C** | Two metrics — balanced accuracy as the primary, and a mean error in difficulty-band units beside it | The strongest argument against A. Not chosen **now** and not rejected on its merits — see below |

**Why not C, which is the serious alternative.** Its premise is true: the label is **ordered**
(0.6-1.5 … 6.0-6.9), confusing band 1 with band 2 is not the same error as confusing it with band
7, and balanced accuracy is blind to the difference. Two reasons it waits. First, this question's
job is to make **one** figure interpretable, and choosing a second metric before a single result
exists is deciding ahead of the evidence — the argument that kept `Q-014` asleep from 2026-12-11
to 2026-12-22. Second, it costs nothing to add later: the reporting half of the rule above is
**metric-agnostic**, so a second metric would obey it unchanged. What C needs beside it is a
sentence fixing which metric is the headline, because `workflow.md`'s *experiments are not
stories* exists for exactly the temptation that two metrics create.

**What this closure does not license.** No model, no result, and no split beyond the one `C-1`
already fixed. It does not reopen `Q-002`'s label or `Q-003`'s split policy. It does not decide
the **shape** of hyperparameter selection: that a hyperparameter may not be chosen by looking at
scores is already `C-1`'s own rule, and whether the selection is a nested cross-validation or
something else belongs to the PRD that first fits a model.

**The obligation it creates.** `validation-protocol.md`'s `C-1` *Reporting* line stops pointing at
an open question and states the rule. Whichever PRD first computes a metric carries it, and until
one does this is documentation: **nothing in `src/` computes a metric**, so there is nothing for a
test to refuse yet.

**What would reopen it.** A dataset with enough participants that leave-one-out stops being the
protocol's own prescription — `DS-001`'s 124 would be grouped *k*-fold, and then the reporting
rule is about folds rather than about people, which is a different sentence. Or a result whose
reading genuinely needs the ordered-label metric, which is **C**, waiting.

## Q-006 — Does anything transfer across devices and montages?

**Status:** open · gates the Cognitive Digital Twin

The candidates range from 19 to 64 channels with different montages and hardware. Whether a model
trained on one transfers to another is an empirical question, and the long-term product depends on
the answer.

**What would settle it:** a cross-dataset evaluation, with the result reported whichever way it
comes out. A negative result here is a finding, not a failure.

## Q-007 — What rejects a recording?

**Status:** **closed 2026-12-22** — the tenth question in this file to close · open since bootstrap ·
it blocked preprocessing, and the two layers that shipped while it was open did so only because
**neither rejects anything**

Artifact handling is where a pipeline can quietly manufacture a result: aggressive rejection that
correlates with condition will produce a classifier that detects the rejection, not the workload.

**What would settle it:** written, fixed quality criteria applied identically to all conditions,
with the proportion rejected per condition reported so that an asymmetry is visible.

### The decision

**Option B, taken by the owner on 2026-12-22** on the agent's recommendation, from four labelled
options. The rule, applied identically to every condition:

> **An epoch is rejected if more than 35 of its samples are dropped, or if its RMS over the 19 EEG
> channels exceeds 100 µV.** The proportion rejected is reported **per difficulty band** beside any
> result computed on what survived.

Both halves are there because the two criteria are **disjoint, measured rather than assumed**: on
`DS-003` the eleven trials the first half rejects and the two the second half rejects share no trial.
Together they cost **13 trials of 1,260 — 1.03 %**, in six participants, spread 3, 2, 2, 2, 2, 2, 0
from the easiest band to the hardest.

**Where each number comes from, because they do not come from the same place.**

- `dropped_samples > 35` is **the referent's own per-trial threshold** — `max_dropped_samples_eeg: 35.0`,
  stage 3 — adopted for the reason `Q-010` and `Q-013` adopted theirs: the one candidate that arrived
  with a comparable `C-1` figure arrived with its preprocessing published, and spending that
  comparability on a parameter nobody here has a measured preference for is spending the reason this
  dataset was chosen. 35 samples is **2.3 %** of a 1,500-sample window.
- `RMS > 100 µV` is **not the referent's**: it has no voltage criterion at all, which is why this
  closure states the criterion's provenance wherever it is reported. It is a conventional figure for
  filtered EEG, which lives in tens of µV, and it was chosen **with `DS-003`'s distribution in
  sight** — a cost this closure does not hide, because between 80 and 100 µV there are **seven**
  further epochs, so the threshold sits on a slope and not on a chasm. What it buys is the one thing
  a dropped-sample count cannot see: `sub-005`'s epoch at **position 1** of the recording,
  **1,390.9 µV RMS with a peak of 14,887.6 µV** — an electrode settling, not a brain — whose dropped
  count is **7** and which therefore passes the referent's threshold untouched.

**Why B and not the rest.** All four options were live and none was dissolved by measurement.

- **A**, the referent's dropped-sample threshold alone — 11 trials, 0.87 %, and maximum
  comparability. Discarded for one measured reason: it leaves the 14,887.6 µV peak in the set,
  because a dropped-sample count does not see amplitude at all. **Two criteria that see different
  things are not redundancy**, and the disjointness is now a measurement.
- **C**, reject nothing ever and report the counts — the stance `PRD-001` and `PRD-002` both took,
  and the only option that cannot possibly manufacture a classifier of the rejection. Discarded
  because it does not close this question, it **moves** it: whoever first computes a number would
  face the same decision with no layer having written the criteria down, which is the drift this
  file exists to prevent.
- **D**, write the procedure now and choose the thresholds when a metric exists — an **advance
  rather than a closure**, and legitimate if the numbers were missing. Discarded because they are
  not: the asymmetry is measured on both axes and the cost of every candidate threshold is known, so
  waiting would buy nothing this question has not already been given.

**What is conservative here is the measurement and not a preference.** At `> 45 µV` the amplitude
half would discard 166 epochs split **91 easy against 55 hard**, and the median RMS per band falls
monotonically with difficulty. So **tightening the amplitude half reopens this question**, and that
91/55 split is the number anybody proposing to tighten it has to answer. Loosening the dropped-sample
half does not: its flatness is carried down to `> 5`, where 564 events split **239 against 239**.

**What this closure does not license.**

- It says nothing about **any dataset other than `DS-003`**. Both thresholds are written over
  quantities every dataset has, but their cost was measured here and nowhere else.
- It does **not** adopt the referent's **stage-1 participant QC**
  (`max_dropped_samples_main_trial_mean: 20.0`, `max_dropped_samples_main_trial_p95: 35.0`): those
  have **never been measured on `DS-003`**, and adopting a threshold whose cost is unknown is the
  thing this question exists to refuse. **No participant is rejected by this closure** — the rule is
  per epoch, and `sub-008` keeps 69 of its 70 trials.
- It does not exclude `sub-008`, which `PRD-002` §8 refused on its own reasoning and which
  `data_quality_overall` calls `pass` in all 18.
- It draws **no inference** from the RMS gradient. What that gradient *is* needs band-resolved
  power, which is `Q-014`'s subject.
- It is **not an artifact-handling decision**: no ICA, no interpolation, no channel repair.
  Rejecting an epoch and repairing one are different things, and only the first is decided.
- It licenses no statistical claim about the eleven or the two. Thirteen events across seven bands
  support none, and the flatness that justifies the first half rests on the low thresholds where
  there are hundreds.

**The obligation it creates, and it is not implemented.** `PRD-002` is `done` and **still rejects
nothing**: `RF-6` and `CA-6` are unchanged, and the per-window counts they emit are exactly what
makes this rule applicable one layer later. Until a PRD carries the criterion, **this is
documentation, and documentation is not enforcement** — the sentence `Q-009` and `Q-015` each needed
first. The reporting half is in [`validation-protocol.md`](validation-protocol.md) as a rule from
today, because a rejection proportion that is not published is precisely the asymmetry nobody can
see.

> ***Carried 2026-12-27 by story [`#118`](https://github.com/Alimander73/NeuroProfile/issues/118)***,
> the second story of `PRD-003`'s epic. The obligation above is discharged in
> `src/neuroprofile/signal/rejection.py`: the rule is applied before any number is computed from a
> sample, and the proportion rejected per difficulty band travels with whatever survived it.
> **`PRD-002` is unchanged** — `RF-6` and `CA-6` still reject nothing, and a test fails if the
> criterion migrates back into that layer. The paragraph above is kept as it was written; what is
> no longer true is only its first sentence, and it is true of the day it was written.

**What would reopen it:** a tightening of either threshold; a dataset whose loss or amplitude profile
is not `DS-003`'s; or the arrival of any artifact handling, which changes what the amplitude
criterion is measuring.

### The evidence it was closed on, kept as it was measured

**A referent appeared on 2026-12-10, and was not adopted.** The reference pipeline's default profile
(`LMBooth/Arithmetic_Workload_Estimation`,
`analysis_pipeline/config/pipeline_unified_classic_nn_baseline_preproc.yaml`) states its rejection
rule in numbers, where this question had none to compare against:

| Stage | Threshold |
| --- | --- |
| 1, participant QC | `max_dropped_samples_main_trial_mean: 20.0`, `max_dropped_samples_main_trial_p95: 35.0`, the same two for ECG |
| 3, epoching | `max_dropped_samples_eeg: 35.0`, `max_dropped_samples_ecg: 35.0` |
| 5, table building | `dropout_policy: "absolute"`, `dropout_threshold: 35.0` |

All of them count **dropped samples**, which `DS-003` annotates itself, and none of them is a
voltage criterion — so this referent covers acquisition loss and says nothing about artifacts.
**Recorded, not adopted**: what rejects a recording is the owner's, and it would have to be checked
for the asymmetry this question asks about before it could be. `PRD-001` rejects nothing by design,
so nothing shipped depends on it yet.

**What that threshold would cost on `DS-003`, measured 2026-12-13** during story `#59`'s `CA-8` walk,
now that the trial table makes the windows addressable. Counting the dataset's own
`dropped_samples` annotations that fall inside each calc window, over all 18 participants and 1,260
trials:

| Measured | Result |
| --- | --- |
| Trials with at least one dropped sample in the calc window | **1,163 of 1,260 — 92.3%** |
| Dropped samples inside calc windows, in total | **8,137** of the **18,543** in the recordings |
| Worst single trial, per participant | between **12** and **113** samples; a window is **1,500** samples (6 s at 250 Hz) |
| Trials over the referent's `max_dropped_samples_eeg: 35.0` | **11 of 1,260**, in five participants: `sub-008` 1, `sub-011` 1, `sub-012` 1, `sub-013` 5, `sub-020` 3 |
| Dropped samples inside the 18 **reference** windows | **1,207** — the baseline `Q-012` normalises against is missing samples too |

> ***Corrected 2026-12-13 by story `#62`, which counted this properly.*** Two of the figures above
> were rewritten and the conclusion is unchanged. First, **rows are not samples**: the denominator
> said *"of the 9,032 annotated"*, and 9,032 is the number of annotation **rows**, which cover
> **18,543 samples** — from 159 rows and 236 samples in `sub-001` to 1,082 rows and 2,897 samples in
> `sub-008`. Second, the count is now the **intersection** of each annotation with the window rather
> than the whole annotation whenever its onset fell inside, which moves 8,209 to 8,137 and the worst
> trial from 125 to 113. **The eleven are the same eleven**, in the same five participants, so what
> this question would cost is unchanged. The reference-window row is new, and it belongs to whoever
> closes `Q-012`'s normalisation as much as to this question.

So the choice this question faces is cheaper than the 92.3% suggests: **dropouts are nearly
universal and nearly always trivial** — 35 samples is 2.3% of a window and 113 is 7.5% — and
adopting the referent's per-trial threshold would reject **eleven trials**, not hundreds. The
asymmetry this question asks about is still unmeasured: the eleven have not been broken down by
difficulty band, and they should be before any threshold is adopted. `PRD-002` still rejects
nothing by design (`RF-6`, `CA-6`), so nothing shipped depends on this either.

**A second measurement, 2026-12-13, story `#61`.** Now that the filter exists, the amplitude of
what this question would be judging can be stated: filtering all 18 participants' 19 EEG channels
at `RF-7`'s 2-40 Hz zero-phase and taking the RMS per channel over the whole recording gives

| Measured | Result |
| --- | --- |
| RMS per channel, over 18 x 19 channels | **14.3 to 345.1 µV** |
| Participants whose worst channel is above 100 µV | **four**: `sub-004` 115.9, `sub-005` 219.0, `sub-010` **345.1**, `sub-016` 103.6 |
| Participants whose channels all sit below 100 µV | **fourteen**, most of them in the tens |

Ordinary filtered EEG is tens of µV, so `sub-005` and `sub-010` are carrying something an amplitude
criterion would catch and a dropped-sample count would not. That is **two different questions wearing
one name**, and this question currently asks only the second. Nothing is rejected on either count
today, and no threshold is proposed here: the figure is recorded so that whoever closes this knows
there are two axes to close it on.

**A third measurement, 2026-12-13, after `PRD-002` closed: the asymmetry this question asks about,
measured on both axes.** This question's first sentence is that aggressive rejection *correlated
with condition* manufactures a classifier that detects the rejection. Until today that was a stated
risk with no number against it. The command is in the logbook entry
`2026-12-13T2144-q-007-asymmetry-measured.md`; it reads all 18 recordings, filters at `RF-7`'s
values and counts what each candidate threshold would discard, per difficulty band.

`DS-003`'s design helps: **exactly 180 trials per band** and 18 tutorial items in each, so no
imbalance of its own confuses the count.

*Axis 1, dropped samples: no asymmetry at any threshold.*

| Threshold | Lost | Per band, easiest to hardest | Easy vs hard |
| --- | --- | --- | --- |
| `> 35` *(the referent's)* | 11 — 0.87 % | 3, 2, 2, 1, 1, 2, 0 | 7 / 3 |
| `> 20` | 54 — 4.29 % | 10, 6, 10, 8, 8, 6, 6 | 26 / 20 |
| `> 10` | 194 — 15.40 % | 33, 26, 30, 23, 27, 32, 23 | 89 / 82 |
| `> 5` | 564 — 44.76 % | 86, 75, 78, 86, 82, 81, 76 | **239 / 239** |

The **easiest** band contributes three of the eleven and the **hardest contributes none**, which is
the opposite of the feared direction, and the flatness holds as the threshold descends into the bulk
of the data. What the eleven concentrate in is **participants, not bands**: four are `sub-013`'s and
three are `sub-020`'s, ten of eleven are main items and one is a tutorial item.

*Axis 2, amplitude: the two axes are now shown to be disjoint.* Epochs above 100 µV RMS across the
19 EEG channels: **two of 1,260, both `sub-005`'s** — 1,390.9 µV at **position 1** of the recording
(peak 14,887.6 µV, an electrode settling, not a brain) and 149.8 µV at position 50. **Neither is
among the eleven**: their dropped counts are 7 and 14. A dropped-sample criterion does not see them,
which is what *"two questions wearing one name"* meant, now measured rather than suspected.

| Amplitude threshold | Lost | Per band, easiest to hardest | Easy vs hard |
| --- | --- | --- | --- |
| `> 100 µV` | 2 — 0.16 % | 0, 0, 0, 1, 1, 0, 0 | 0 / 1 |
| `> 80 µV` | 9 — 0.71 % | 1, 3, 1, 1, 2, 1, 0 | 5 / 3 |
| `> 60 µV` | 32 — 2.54 % | 5, 7, 3, 3, 5, 5, 4 | 15 / 14 |
| `> 50 µV` | 96 — 7.62 % | 18, 15, 16, 12, 14, 11, 10 | 49 / 35 |
| `> 45 µV` | 166 — 13.17 % | **39, 28, 24, 20, 23, 17, 15** | **91 / 55** |

**A conservative amplitude threshold carries no asymmetry; an aggressive one does**, and the bin
fills with **easy** items. That is this question's own risk, in the direction nobody wrote down.

**The observation underneath it, labelled as an observation.** Median RMS per band falls
monotonically with difficulty — with the four loud participants removed, **36.54, 34.57, 33.07,
31.28, 30.63, 30.37, 30.72 µV**, a 16 % fall from the easiest band to the hardest.

It is **not a time trend**, ruled out in two directions: the mean position of each band in the
recording runs 32.97–37.86 of 70, so the bands are interleaved rather than ordered; and median RMS
by block of ten positions is flat — 35.14, 33.60, 33.50, 33.56, 34.11, 33.25, 33.66 µV.

**What it is remains an inference and is not made here.** Alpha desynchronisation with engagement is
one hypothesis and there are others; separating them needs band-resolved power, which is `Q-014`'s
subject and the feature PRD's work. What matters for *this* question is the consequence, and it is
sharp: **if amplitude carries difficulty information, an aggressive amplitude criterion discards
signal rather than noise**, and leaves a set in which *"survived the filter"* correlates with
*"was easy"* — the classifier this question exists to prevent, arrived at from the other side.

**The cheap configuration, measured:** `dropped > 35` **or** `RMS > 100 µV` costs **13 trials of
1,260 — 1.03 %**, spread 3, 2, 2, 2, 2, 2, 0 across six participants.

**What this licenses and what it does not.** It licenses saying that the referent's dropped-sample
threshold introduces no difficulty asymmetry in `DS-003`: that is visible at `> 5`, where 564 events
split **239 against 239**. It does **not** license a statistical test on the eleven — eleven events
across seven bands support none, and reading 3-2-2-1-1-2-0 as evidence of symmetry would be
inventing a conclusion. The flatness is carried by the low thresholds, not by the eleven. And it
decides nothing: **no threshold is adopted, and nothing is rejected in any layer.**

> ***Settled 2026-12-22 with option B***, nine days after this evidence was gathered. See the
> decision at the top of this question. The second sentence above is still true of every layer that
> exists: `PRD-002` is `done` and rejects nothing, so until a PRD carries the criterion the threshold
> is adopted on paper and applied nowhere.

> ***And applied 2026-12-27***, by `PRD-003`'s story `#118`, in `signal/rejection.py`. `PRD-002`
> still rejects nothing: the layer that computes a number is the one that carries the criterion,
> which is what this closure named.

## Q-008 — Is COG-BCI's `RSME` the construct's label, and at what granularity?

**Status:** open · **opened 2026-12-10** by [`DS-004`](datasets/DS-004-cog-bci.md) · blocks any
claim phrased in terms of the **construct** `Q-002` named

`Q-002` named two routes to a documented label for *cognitive load relative to the individual's own
capacity*, and made the first of them — COG-BCI's **Rating Scale Mental Effort** — conditional on a
datasheet existing. It exists. So the question that was blocked is now askable, and writing the
sheet turned up three reasons why it is a decision and not a formality. Each of them is read from
the record or the descriptor, and each is in `DS-004` with its citation:

1. **It is an absolute self-rating of invested effort**, a 150 mm line from *"0 = absolutely no
   effort"* to *"130 = extreme effort"*, administered after each task presentation. **Nothing in
   the instrument normalises it to the rater's own capacity.** So it is a label for *perceived
   effort*; whether a per-participant normalisation turns it into a label for *load relative to
   capacity*, or merely into a differently-scaled self-report, is a question about the hypothesis.
2. **Its granularity is one value per task presentation** — one number for five to ten minutes of
   EEG. An epoch-level model broadcasts that rating across hundreds of dependent epochs, so the
   number of independent labelled units is the number of **blocks**. Whether the unit of analysis
   is the epoch or the block, and what may then be reported, is methodology.
3. **It drifts across sessions at constant difficulty** — MATB-II session `F(2,104) = 17.15,
   p < 0.005`; N-back session `F(2,104) = 3.52, p < 0.05` — while the descriptor's own prose says
   it does not. So a model fitted on RSME pooled over sessions may be fitting the session.

**What would settle it:** the owner's decision, recorded here, naming

- whether the `RSME` is adopted as **the construct's label** or only as a **covariate**;
- the normalisation, if any, applied per participant, and the reason for it;
- the **unit of analysis** — with a rule beside `C-1` and `C-2` in
  [`validation-protocol.md`](validation-protocol.md) that a block-level label is never reported as
  if it had epoch-level support;

and, before any of it can be implemented, two facts that **cannot be read without the `ADR-0003`
download approval**: how `RSME.txt` joins to a participant, a session and a task, and how many
ratings there are per session. The provider describes that file in five words — *"a table in .txt
format"* — and the descriptor never mentions it at all.

**What this question does not ask.** Whether COG-BCI is ingested, and which of its four tasks are
used, are separate decisions and also the owner's; `DS-004`'s Decision section lists them. This
question is about the label alone, which is the part `Q-002` left open by name.

## Q-009 — What is one trial in `DS-003`?

**Status:** **closed 2026-12-10** — the fourth question in this file to close · opened the same day
from the real copy, and closed on the dataset's own source code plus the owner's rule

**The decision, taken by the owner on 2026-12-10** on the agent's recommendation, from two labelled
options and a third that the evidence had already ruled out. The rule, in the terms
[`glossary.md`](../product/glossary.md) now carries:

> **The cue is the underscored row.** One trial's arithmetic is the **calc window**,
> **`[cue.onset − 6.0 s, cue.onset)`**, and its label is the `difficulty_range` of the **paired
> dotted row**. An epoch is never anchored on the row that carries the label.

Precisely, so that an epocher can be written against it and a test can fail on it:

| Term | In `DS-003`'s `_events.tsv` |
| --- | --- |
| **cue** | the row whose `trial_type` is the underscored band (`0_6_1_5`) and whose raw `marker` is the bare band (`0.6-1.5`) |
| **calc window** | `[cue.onset − 6.0, cue.onset)` — the six seconds the question was on screen |
| **answer window** | `[cue.onset, outcome.onset)`, which equals the cue row's `response_time` |
| **label** | the `difficulty_range` of the paired dotted row, paired first-in-first-out per band, as the authors' `build_trial_table.py` pairs them |

**The 6.0 s is not a parameter.** It is `singleShot(6000, DoAnswerInputRoutine)` in the program that
ran the experiment, confirmed on all 18 participants to within 28 ms. A different window length is a
different experiment, not a different setting — which is the point of option **B** being recorded
below as a later experiment rather than as this rule.

**Why A and not B.** `[cue − 6 s, cue)` is the definition in the reference pipeline's own code, so a
number obtained under it compares with the published work without a footnote; and its six seconds
are a fact of the protocol rather than a choice of ours. The 3 s / 50 % overlap profile the authors
also ship stays available as an **experiment**, under `workflow.md`'s *Experiments are not stories*,
and its own `stage7` contrasts it against the 6 s profile, so it is not the neutral reference.

**What this closure does not license.** It fixes where a trial is and what labels it, and **nothing
else**: it says nothing about whether the tutorial items are included (`Q-010`), whether the
baseline block is used and how (`Q-011`), what a per-participant feature is normalised against
(`Q-012`), or what rejects a recording (`Q-007`). A pipeline anchored correctly on a contaminated
reference is still wrong.

**The obligation it creates, and nothing in this file tracks it but this line:** when an epocher
exists, **a test must fail if an epoch is anchored on the labelled row.**

> ***Discharged 2026-12-13, story `#59`.*** The trial table exists
> ([`trials.py`](../../src/neuroprofile/data/trials.py)) and
> `tests/test_trials.py::test_no_window_is_anchored_on_the_row_that_carries_the_label` is the test
> this line asked for — seen to fail before merge, with the window deliberately anchored on the
> labelled row: `assert 62.0 != (68.0 - 6.0)`. The rule is no longer documentation only. What is
> still prose until story `#60`: no *epoch* exists yet, so the assertion is over the **windows** the
> table carries rather than over cut signal; `#60` inherits the same obligation one layer down. Until then the rule is
documentation, and documentation is not enforcement. `require_difficulty_shape` in
[`events.py`](../../src/neuroprofile/data/events.py) still refuses the real events file, correctly,
for a reason that belongs to `Q-011`.

The evidence that made the decision possible is kept below, unedited, including the reading it
corrected.

The events table does not hold one row per question. Measured on all 18 released participants,
identically: **144 rows** that are not dropout annotations, of which **70 carry a
`difficulty_range`** and 74 do not. Each question appears **twice** — once with `trial_type` in
dotted form (`0.6-1.5`) carrying the label, the `outcome` and the `response_time`, and once with
`trial_type` in underscore form (`0_6_1_5`) carrying none of them — plus four session markers
(`started_arithmetic`, `finished_arithmetic` and the two tutorial ones).

Nothing in `DS-003`'s datasheet or its README says which of the two rows marks what. Until it is
known, an epoch cannot be cut: the onsets differ, and a window anchored to the wrong row is a
window over the wrong seconds.

A second hazard sits in the same column and is not an open question, only a trap worth naming:
grouping by `trial_type` yields **14 apparent classes**, not seven, because every band is spelled
two ways. The label lives in `difficulty_range`.

**What would settle it:** a statement from the dataset's own documentation or its authors saying
what each of the two rows is — stimulus onset and response, or marker-in and marker-out — and which
one an epoch is anchored to. Failing that, a decision by the owner, written down, that a pipeline
uses the labelled row and why.

**Answered by the dataset, 2026-12-10, and still open because closing it is the owner's.** The
dataset's own BIDS column dictionary, `task-arithmetic_events.json`, calls the dotted `trial_type`
*"Arithmetic trial with difficulty_range=…"* and the underscored one *"Task marker"*. The arithmetic
settles what that leaves vague:

| Measured | Result |
| --- | --- |
| `onset(underscored) + response_time == onset(dotted)` | **1,260 pairs, largest disagreement 0.000000000 s, 0 failures** |
| Does the band of the pair agree? | **0 mismatches in 1,260 pairs** |

The **underscored row is when the question appeared**; the **dotted row is when the participant
answered**, exactly `response_time` later, in every pair of every participant.

> **Corrected the same day, 2026-12-10, in the section below.** The underscored row is **not** the
> question's onset — it is the **input box appearing, six seconds after the question**, and the
> question itself is marked by nothing. The identity above is real and the inference from it was
> wrong.

**So the row that carries the label is not the row an epoch is anchored to.** A six-second window
from the dotted onset begins at the moment the answer was given and covers the period *after* the
arithmetic. Nothing about it looks wrong — the label is there, the duration is 6 s, a number comes
out — which is what makes it the most expensive mistake this dataset offers.

**What is left for the owner:** the anchoring rule itself, written down, and a test that enforces it
once an epocher exists. The evidence no longer requires asking the authors; the decision is still a
decision.

**Settled by the experiment's own source code, 2026-12-10.** `DS-003`'s README links the repository
that produced it, `LMBooth/QT-arithmetic_study`, and that repository holds the PyQt5 program that ran
the experiment. `Arithmetic_Difficulty/mainExperiment.py` pushes a marker at the input box and
another at the answer, and **none when the question appears**:

| Step in `mainExperiment.py` | Marker pushed | Timer that follows |
| --- | --- | --- |
| `BeginRoutine`, tutorial | `Started tutorial artihmetic` | `singleShot(60000, DoRoutine)`, fixation `x` |
| `DoRoutine` shows a question | **none** | `singleShot(6000, DoAnswerInputRoutine)` |
| `DoAnswerInputRoutine` shows the input box | `qmin-qmax` | waits for the participant |
| `HandleAnswer` | `qmin-qmax Correct\|Wrong[ tutorial]` | `singleShot(500, DoRoutine)` |
| `BeginRoutine`, experiment | `Started arithmetic` | `singleShot(1000, DoRoutine)` |

The events table's **`marker` column carries those raw strings**, so the mapping needs no inference:
the underscored row's marker is a bare band and the dotted row's ends in `Correct` or `Wrong`.
Checked on all 18 participants, no other shape occurs. So the underscored row is the **cue**, six
seconds after the question, and the dotted row is the **answer**.

Three timing identities, each against a constant in the program, measured on all 18:

| Measured | The code says | Result |
| --- | --- | --- |
| `started_tutorial_artihmetic` → first cue | 60,000 + 6,000 ms | **65.995 – 66.028 s**, median 66.011 |
| `started_arithmetic` → first cue | 1,000 + 6,000 ms | **6.994 – 7.020 s**, median 7.004 |
| answer → next cue, inside a block | 500 + 6,000 ms | **6.486 – 6.528 s**, median 6.505, n = 1,224, **zero outside 6.4–6.6** |

**`response_time` is typing time, not reaction time**: minimum **0.282 s** over 1,260 trials, so it
cannot contain the 6 s presentation, and **279 of 1,260 are ≥ 6 s**, to a maximum of **62.8 s**. The
labelled row therefore sits an arbitrary distance after the arithmetic, not a fixed six seconds.

**The authors' own vocabulary for the three windows**, from
`LMBooth/Arithmetic_Workload_Estimation`, `analysis_pipeline/build_trial_table.py`:

```
cue_onset_s    = cue_event.onset              # the underscored row
calc_start_s   = cue_onset_s - trial_duration_s
calc_end_s     = cue_onset_s
answer_start_s = cue_onset_s
answer_end_s   = event.onset                  # the dotted row
```

`--trial-duration` defaults to `6.0`, described as *"Expected calculation window duration in seconds
before each cue marker"*, and their default profile epochs `window_mode: calc_fixed` with
`fixed_window_s: 6.0`. **The arithmetic is the six seconds before the cue.**

**What is left for the owner:** the anchoring rule written down — adopt the authors' `calc` window,
`[cue − 6 s, cue)`, or depart from it with a reason — and the consequence for the reader, since
`require_difficulty_shape` checks a shape that assumes one labelled row per trial. The evidence
needs no outside source any more; the decision is still a decision.

## Q-010 — Are the seven tutorial items part of what a model sees?

**Status:** **closed 2026-12-11** — the fifth question in this file to close · opened 2026-12-10
from the real copy

**The decision, taken by the owner on 2026-12-11** on the agent's recommendation:

> **The tutorial items are included. The primary figure is on 70 trials per participant, ten per
> band. The 63-trial variant is reported beside it as a pre-registered sensitivity analysis, and
> every result states which of the two it was obtained on.**

**Why, in order of weight.**

1. **Comparability.** The reference pipeline's checked-in default profile sets
   `include_tutorial: true`, and four of its parameters coincide exactly with the protocol the
   publication describes, as [`DS-003`'s datasheet](datasets/DS-003-arithmetic-8-level.md)
   transcribed it:

   | The publication, per the datasheet | The default profile |
   | --- | --- |
   | group-holdout, **leave-2-participants-out** | `group_holdout_counts: [2]` |
   | **× 5** repeats | `group_holdout_repeats: 5` |
   | **seed 42** | `random_seed: 42` |
   | *"quantile clipping at the 1st and 99th percentiles"* | `clip_lower_quantile: 0.01`, `clip_upper_quantile: 0.99` |

   Every canonical artefact of that profile is named `*_tutorial_baseline`. **Inference, labelled as
   such:** the published **0.269** was very probably obtained on 70 trials. **Not verified** — the
   publication was not re-read, and the analysis repository's `reports/` directory is empty, so
   there is no published number to check a configuration against. A result on 63 would carry a
   footnote **this project cannot quantify**.
2. **There is no class-by-time confound to remove.** It is exactly **one tutorial item per band**,
   so the start-of-session trials are **balanced across all seven classes**. Excluding them removes
   10 % of the data without removing a bias.
3. **The statistical cost of excluding is real.** Under leave-2-participants-out the test fold goes
   from 140 trials to 126, in a seven-class problem whose reference score is 0.269. Eighteen
   participants are not a surplus.
4. **The contaminant is known and bounded, and the sensitivity analysis measures it.** `istutorial`
   is a column of the events table, so the 63-trial variant costs a filter.

**What was weighed and not chosen.** If the claim were about genuine arithmetic effort, 63 is the
cleaner footing — the first seven trials of a session are confounded with task novelty. But this
pipeline's label is **nominal item difficulty** (`Q-002`), not effort, so cleanliness of effort is
not what this label claims.

**The obligation this creates.** A number on 70 and a number on 63 are not interchangeable, and
**neither may be reported without saying which it is**. If the two diverge materially, that
divergence is itself a result and belongs in the logbook under `workflow.md`'s *Experiments are not
stories*.

Of the 70 labelled questions per participant, **seven carry `istutorial = true`** and 63 carry
`false` — the same split in all 18, so it is the protocol and not an accident.

This matters more than seven rows should. `DS-003`'s binding constraint is **ten questions per band
per participant**, and the published group-holdout benchmark this project must beat is **0.269**
balanced accuracy on that footing. If the tutorial items are inside those ten, a pipeline that drops
them is working with **nine per band**, and one that keeps them is training partly on items the
participant was being taught on. Neither is wrong; what is wrong is not knowing which was done when
a number is reported.

**What would settle it:** reading how the publication treated them, and a decision by the owner
recorded in the preprocessing PRD — with the per-band count after the decision stated beside any
result.

**Measured 2026-12-10: they are one per band.**

| Per band | `sub-001` | `sub-003` | `sub-008` |
| --- | --- | --- | --- |
| total | 10 | 10 | 10 |
| `istutorial = true` | 1 | 1 | 1 |
| **real questions** | **9** | **9** | **9** |

So the question is not whether seven stray rows matter. It is whether this dataset's binding
constraint is **ten per band and 70 trials** or **nine per band and 63** — and the README's *"70
questions, 10 at each difficulty level"* counts the tutorial item, so the figure quoted everywhere,
this repository included, is the one that includes them.

They sit inside the block bracketed by `started_tutorial_artihmetic` and
`finished_tutorial_arithmetic`, so excluding them needs no inference.

**What is left for the owner:** the decision, and the consequence that goes beside every result — a
number obtained on 63 trials per participant is not comparable with one obtained on 70, and the
published **0.269** group-holdout figure was obtained under whichever of the two its authors chose.

**Answered by the authors' own pipeline, 2026-12-10.** Two of its defaults count the trials exactly
as this project measured them — `build_trial_table.py` takes `--expected-total-trials 70`,
`--expected-main-trials 63` and `--expected-tutorial-trials 7`, so **one tutorial item per band is
their design and not an artifact**.

And the footing this question asked about is declared:
`stage5_build_fused_table.py` takes `--include-tutorial`, whose own help says *"Default excludes
tutorial trials"*, while the profile the pipeline's README calls the default,
`config/pipeline_unified_classic_nn_baseline_preproc.yaml`, sets **`include_tutorial: true`** and
names its outputs `features_fused_tutorial_baseline.tsv`.

**So the authors' shipped configuration trains on 70 trials per participant, ten per band, the
tutorial item included.** Said with its limits: the publication was **not** re-read for this, so
this is the checked-in default profile and **not** a demonstration that the published **0.269** was
obtained that way — and the pipeline's README targets `ds007262` **v1.0.6** while the copy on this
disk is **v1.1.0**.

**What is left for the owner:** the decision for this project, and the number stated beside every
result. Comparing against 0.269 argues for keeping them, since the reference configuration does; a
construct about genuine arithmetic effort argues for dropping items the participant was being taught
on. Both are defensible and only one can be reported without a footnote.

## Q-011 — Does `DS-003` carry a baseline condition, and where?

**Status:** **closed 2026-12-11** — the sixth question in this file to close · opened 2026-12-10
from the real copy · it corrected a datasheet claim and it unblocks `PRD-001`

**The decision, taken by the owner on 2026-12-11** on the agent's recommendation. The question held
**two** questions, and they are answered differently:

> **The baseline block is not a class. It is the normalisation reference, which is `Q-012`.** The
> window is `[onset(started_tutorial_artihmetic), +60 s]`, and it is never derived from anything
> else.

**Why it is not an eighth class.** Rest against task is trivially separable from EEG, so an
eight-class result would be **inflated by one easy class and not comparable with 0.269**, which is a
seven-class figure. This is not an opinion added today: the module docstring of
[`events.py`](../../src/neuroprofile/data/events.py) already names the trap — a pipeline that reads
"8 levels" *"will quietly train on baseline-versus-task while reporting an eight-class difficulty
result"*. And the reference pipeline does not create such a class either: **no file read on
2026-12-10 produces a row labelled `baseline`**, and `baseline_from_tutorial_label` only reorders
labels that already exist.

**Why it is the normalisation reference.** Because `Q-002`'s construct is load relative to the
individual's own capacity, and a 60 s per-participant rest window is the only segment in this
dataset that can serve as that reference. `Q-012` decides it, and chose this window.

**The consequence for `PRD-001`, which is what this closure unblocks.** `CA-4` says *"the reader
reports seven task bands and one baseline"*, against a declared shape — and the baseline is **not a
value of `difficulty_range`**, so `require_difficulty_shape` refuses the real events file. The
criterion is not reworded into one; it becomes two, because they fail for different reasons:

- **`CA-4`, amended:** a test fails if an **eighth band** in `difficulty_range` is accepted
  silently. That is what the reader already does, correctly.
- **`CA-9`, new:** a test fails if the baseline window is derived from **anything other than** the
  `started_tutorial_artihmetic` marker and a 60 s duration.

**The obligation this creates.** The reader has to stop refusing the real file, which is code and
therefore a story, not this closure — `workflow.md`: *the decision commit precedes the
implementation commit.* Once it lands, `CA-8` is walked again and **`PRD-001` can close**.

`DS-003`'s datasheet states that `baseline` is the **eighth value of `difficulty_range`**, which is
how the dataset's *8-level* name was reconciled with its seven Q-value bands.

**Measured on all 18 participants: no `difficulty_range` value is `baseline`, in any events file.**
The seven bands are the only values present. Whatever the eighth level is, it is not a value of that
column.

This does not restore the eight difficulty levels — the seven bands are confirmed, ten questions
each — but it removes the explanation the datasheet gave for the name, and with it any assumption
that a rest condition can be selected from this column.

**What would settle it:** reading the dataset's README and publication for what the baseline block
is and how it is delimited — the `started_arithmetic` / `finished_arithmetic` markers are the
obvious candidate for *what is not between them* — and either a correction to the datasheet or a
statement that this release carries no baseline.

**Half answered 2026-12-10, by the dataset's own README.** It says: *"Baseline for 60 seconds and
then 70 questions, 10 at each difficulty level presented for 6 seconds each."* **So the rest block
exists.** What it is not is labelled: not as a `difficulty_range` value, and not as a `trial_type`
level in the sidecar's own list of nineteen.

It falls between `started_tutorial_artihmetic` and the first tutorial item, and that interval is
**not 60 seconds** — measured across the 18 it runs from **67.1 s** (`sub-012`) to **96.9 s**
(`sub-013`). Sixty seconds of baseline are inside it and **the file does not say from where**.

So the datasheet's claim was wrong about the *column* and right about the *protocol*, and selecting
the block would mean choosing its boundaries oneself — a choice that would enter every later number
without appearing anywhere.

**What is left:** this is the one of the three that still needs an outside source — the conversion
code the README links (`LMBooth/QT-arithmetic_study`, `conversion_package`), the publication, or the
authors. Until then, a task-versus-rest claim on `DS-003` is not available.

**A collision of words to keep apart:** `Q-004`'s *baseline* is a **trivial level a result must
beat**; `DS-003`'s *baseline* is a **rest condition**. Same word, unrelated things, and a sentence
that says "baseline" without saying which will be misread.

**Settled factually, 2026-12-10, by the program that ran the experiment.** `mainExperiment.py`, in
`BeginRoutine`, pushes `Started tutorial artihmetic`, sets the screen to a fixation `x`, and calls
`singleShot(60000, self.DoRoutine)`. Sixty thousand milliseconds, in the source.

Its README says the same in prose — *"Tutorial starts with a 60 second fixation ("x") period"* — and
the real copy agrees to the millisecond: the first cue lands **66.011 s** after the marker (range
65.995 – 66.028 across the 18) and the presentation that precedes a cue is 6 s, leaving the fixation
**60.011 s wide, within 28 ms in every participant**.

> **The baseline is `[onset(started_tutorial_artihmetic), +60 s]`.** Three independent sources
> agree: the program's timer, the upstream README's prose, and the arithmetic on the real copy.

And the spread this question could not explain is explained: the 67.1 – 96.9 s it measured was to
the **labelled** row, which is 60 s of fixation **plus** 6 s of presentation **plus** that
participant's typing time. Measured to the cue instead, the same 18 fall in a 33 ms band.

So the datasheet was wrong about the column, right about the protocol, and **the boundaries are not
ours to choose after all** — they are a constant in the authors' source code.

**What is left for the owner:** whether this project uses the block at all, and as what. It is a
60 s rest window per participant, available from a marker, and it is **not** a value of
`difficulty_range` — so representing it means deciding how, which touches `PRD-001`'s `CA-4` and the
shape `require_difficulty_shape` enforces. A separate question, `Q-012`, asks what a
per-participant feature is normalised against, and this block is one of its candidates.

## Q-012 — What is a per-participant feature normalised against?

**Status:** **closed 2026-12-11 for the first pipeline** — the seventh question in this file to
close · opened 2026-12-10 from the reference pipeline's own code · downstream of `Q-002`

**The decision, taken by the owner on 2026-12-11** on the agent's recommendation:

> **Primary: the protocol's own 60 s fixation, per participant** —
> `[onset(started_tutorial_artihmetic), +60 s)`, the window `Q-011` fixed. **Floor: no
> per-participant normalisation at all**, reported beside it. **Deferred: a per-participant z-score
> over that participant's own trials**, until this protocol carries a rule for it and a test.

**Two options were ruled out by fact rather than by preference.**

- **The reference pipeline's own window: out.** It is `[first started_arithmetic − 60 s, that
  onset)`, which reaches **40.25 – 58.28 s into the tutorial block in 18 of 18 participants** and is
  **disjoint from the protocol's fixation in all 18**. A feature normalised against it is a delta
  against task, not against rest.
- **A per-trial pre-cue interval: it does not exist.** Measured: between one trial's answer and the
  next question there are **0.5 s**, and before that lies the answer window, which is typing. **This
  dataset has no intra-trial rest.**

**What decided it among the three that remained: what each one can leak.**

| Option | What it uses from a held-out participant | Verdict |
| --- | --- | --- |
| The 60 s fixation | a segment that contains **no trial, no band, no condition** | **primary** — there is no label in it to leak |
| A z-score over that participant's own trials | the **labelled trials themselves**, so it could encode the fold's class distribution | **deferred** — defensible and common, but it is transductive over labelled data and needs a written rule first |
| No normalisation | nothing | **the floor**, reported beside the primary; it is also what the publication does inside each fold (robust scaling) |

And the window of the primary option **is fixed by the protocol rather than chosen by us**, which is
the lesson of 2026-12-10 applied one layer up.

**What this closure does not decide.** It is the decision **for the first pipeline**, whose label is
nominal item difficulty. The product-level answer — what "relative to the individual's own capacity"
is computed against when a model is to be read as being *about* that construct — waits for a dataset
that carries a label of the construct's kind, which is `Q-002`'s unresolved obligation and `Q-008`'s
subject. **A result under this normalisation is still a result about nominal item difficulty.**

> ***The unfinished half has code — 2026-12-27, story `#121`.*** This closure decided **what** the
> footing is and left **what is done with it** open; `PRD-003` §8 C closed that on 2026-12-24 with
> the owner's option **C3**, and today it is `src/neuroprofile/signal/features.py`:
> `log10(power / footing)` for the same band and the same channel or region, zero when the epoch
> matches its own rest, and the **pair** — both band powers — travelling beside every figure so that
> the referent's `cur - base` stays reconstructible exactly. The closure's own boundary is
> **unchanged and is carried in the code**: a result under this normalisation is still a result
> about nominal item difficulty, never about the construct, and every feature's declaration says so
> in those words. What is still absent is a model, so no result of any kind exists to say it about.

**The obligation this creates — *discharged 2026-12-13 by story `#63`*.**
[`validation-protocol.md`](validation-protocol.md) carries the rule as of 2026-12-11 and owed the
test that enforces it. Both halves now exist: `signal/normalisation.py` hands over a footing only
from the fixation window and **refuses labelled trials with its reason**, naming this question; and
`validation.normalisation_violations` judges a declaration of what a transform was fitted on without
touching an array, so the rule is asserted with no recording on disk. The deferred option stays
deferred **and a test fails if it stops being refused**. What is enforced is the **named** path —
nobody is prevented from concatenating arrays by hand, and `PRD-002` states that limit rather than
implying a sandbox.

`Q-002` settled that the **construct** is cognitive load **relative to the individual's own
capacity**. Nothing has yet said what "relative to" is computed against, and the reference pipeline
makes the choice visible by making it differently than expected.

`LMBooth/Arithmetic_Workload_Estimation`, `analysis_pipeline/stage4_extract_features.py`, computes a
per-subject reference and expresses features against it — EEG band power per ROI, and
`ecg_hr_mean_bpm_delta_base` for the heart rate. **For a product with this construct, that is the
right shape.** The window is the question:

```
first_start = _read_first_started_arithmetic_onset(events_tsv)   # first `started_arithmetic`
base_start, base_end = _baseline_bounds(first_start, baseline_seconds)
#   end_s   = first_start_s
#   start_s = max(0.0, end_s - baseline_seconds)      # --baseline-seconds default 60.0
```

So the reference is the **60 s before the experiment block**, while the protocol's fixation is the
**60 s after the tutorial marker**. Measured on the real copy, those are not near each other:

| Measured on all 18 | Result |
| --- | --- |
| Inter-block pause, `finished_tutorial_arithmetic` → `started_arithmetic` | **1.72 – 19.75 s**, median 5.10 |
| How far the upstream window reaches back into the tutorial block | **40.25 – 58.28 s** |
| Participants where it reaches into the tutorial block | **18 of 18** |
| Participants where the two candidate windows overlap at all | **0 of 18** |

The two are **disjoint in every participant**, and the upstream window is mostly tutorial arithmetic
rather than rest. A feature called `delta_base` computed that way is a delta against task.

Stated with its limits, because they decide what this question may claim: this is **what the default
profile's code does**, read first-hand. It is **not** a claim about what the publication reports,
which was not re-read, and **not** a confirmed defect — `--baseline-seconds` is a parameter and a
run may have overridden it.

**What would settle it:** a decision by the owner, recorded in the preprocessing PRD, naming the
reference a per-participant feature is normalised against — the protocol's 60 s fixation, a
per-trial pre-cue interval, a per-participant distribution over that participant's own trials, or no
normalisation at all — and the consequence stated beside any result that compares with a published
number obtained against a different reference.

**Why it is not a detail:** it is the operator that turns an absolute measurement into the construct
`Q-002` chose. Get it wrong and the pipeline still runs, still reports a number, and the number is
about something else — the same shape of failure as `Q-009`'s anchoring, one layer up.

## Q-013 — What filter does the signal pass through, and with what band?

**Status:** **closed 2026-12-11** — the eighth question in this file to close · opened 2026-12-11
while writing `PRD-002` · decided by the owner

### The decision

**Option A: adopt the referent exactly.** IIR Butterworth, **order 3**, band **2.0–40.0 Hz**, as
`config/pipeline_unified_classic_nn_baseline_preproc.yaml` publishes it. `PRD-002`'s `RF-7` now
carries these four values, and `CA-9` is ticked.

The reason is the one `Q-010` closed on: the only candidate dataset that arrived with a comparable
figure under `C-1` arrived **with its preprocessing published**, and spending that comparability on
a parameter nobody here has a measured preference for is spending the reason this dataset was
chosen.

**What this decision costs, stated once and then repeated beside every result.** Two findings
measured while recommending it — arithmetic on the published parameters, not a measurement of the
reference's output. The Butterworth magnitude is exact for the analogue prototype,
`|H(f)| = 1/sqrt(1 + (f_c/f)^(2n))` high-pass and `1/sqrt(1 + (f/f_c)^(2n))` low-pass; a zero-phase
forward-backward application squares it, and **whether the reference applies it that way was not
verified in their code**.

1. **The referent's own feature bands straddle its own rolloff.** `stage4.py` declares
   `delta: (1.0, 4.0)` and `highbeta: (30.0, 40.0)` while filtering at 2–40 Hz:

   | Band, as the referent defines it | Power surviving at the edges, single pass |
   | --- | --- |
   | `delta` 1–4 Hz | **1.5%** … 98.5% |
   | `theta` 4–8 Hz | 98.5% … 100.0% |
   | `alpha` 8–13 Hz | 100.0% … 99.9% |
   | `beta` 13–30 Hz | 99.9% … 84.9% |
   | `highbeta` 30–40 Hz | 84.9% … **50.0%** |

   At 1 Hz, **1.5%** of the power survives one pass and **0.02%** two. So a delta feature computed
   on this signal is substantially **a measurement of the filter**, and `highbeta` ends exactly on
   the −3 dB point. Three of the five bands are clean; two are not.

2. **Mains interference is attenuated, not excluded** — see the correction below.

**Therefore, and this goes in the datasheet and beside any band-power result:** on a 2–40 Hz
signal, **`delta` and `highbeta` are in part a measure of the filter**, and a result on either is
not evidence about the brain. Near the upper edge, residual 50 Hz is a live confound.

> ***Measured 2026-12-13, story `#61`. The decision stands; two of its numbers were a different
> filter's.*** Everything above was arithmetic on the published parameters, and said so. Story
> `#61` applied the filter and measured what it does — a 120 s sinusoid at 250 Hz, RMS over the
> middle 80 s so no edge is in the window, `mne.filter.filter_data` with
> `iir_params={"order": 3, "ftype": "butter", "output": "sos"}`:
>
> | Frequency | Zero-phase (power) | Single pass (power) | Recorded above, single pass |
> | --- | --- | --- | --- |
> | 1 Hz | **0.02 %** | **1.25 %** | 1.5 % |
> | 2 Hz, the edge | 25.00 % | 50.00 % | — |
> | 4 Hz | 98.79 % | 99.39 % | 98.5 % |
> | 10 Hz | 100.00 % | 100.00 % | 100.0 % |
> | 20 Hz | 99.33 % | 99.67 % | — |
> | 40 Hz, the edge | 25.00 % | 50.00 % | 50.0 % |
> | **50 Hz, mains** | **2.03 %** | **14.25 %** | 20.8 % |
>
> **At the edges the arithmetic was exact and at the skirts it was not**, and the reason is one
> filter versus two. A Butterworth sits at half power at its cutoff whatever its order, so 40 Hz was
> always going to be 50.0 % single pass — but the formula above is a *lone* third-order stage, and
> what MNE designs for two edges at once has **steeper skirts**. Away from the cutoffs the real
> filter attenuates **more**: 14.25 % of mains survives a single pass and **2.03 % the zero-phase
> application this project uses**, not the 20.8 % and 4.3 % recorded in the correction below.
>
> Mains is therefore a **smaller** confound than this question recorded, and `delta` a slightly
> larger measure of the filter. Neither changes the decision, and the sentence above stands: a
> result on `delta` or `highbeta` is not evidence about the brain. The numbers are now measurements
> with a command behind them instead of arithmetic about a filter nobody had run.

**What this decision does not settle.** Which bands may legitimately be computed on a 2–40 Hz
signal is **`Q-014`**, opened by this closure and belonging to the feature-extraction PRD, not to
`PRD-002` — which extracts no features. Option **B** survives as a **sensitivity experiment**
against A, reported beside a result and never as a variant of the rule, exactly as `Q-009`'s
option B was handled.

**What this decision is not.** It is not a finding about the reference's published 0.269. That
figure was obtained under this filter *and* these bands, rolloff included, which is precisely why
reproducing both is what comparability means here.

`PRD-002`'s `RF-7` filters the signal and has no values to filter with. This is a question rather
than a setting because **every number this project ever reports passes through it**, and because the
reference publishes its own choice, so defaulting ours silently would throw away the one comparison
this dataset was chosen for.

**The referent, read from the reference pipeline on 2026-12-10**
(`config/pipeline_unified_classic_nn_baseline_preproc.yaml`, stage 2):

| Parameter | Value |
| --- | --- |
| `eeg_filter_method` | `iir_butter` |
| `eeg_butter_order` | `3` |
| `eeg_l_freq` | **2.0 Hz** |
| `eeg_h_freq` | **40.0 Hz** |

**What is at stake, stated so the choice is not blind.** `DS-003` is sampled at 250 Hz, so Nyquist
is 125 Hz and the low-pass is not a resampling constraint. Two consequences matter:

- A **2 Hz high-pass discards delta** (≈0.5–4 Hz), which is a band the workload literature
  implicates — and is also where electrode drift and sweat potentials live. This release carries
  **no ICA, no interpolation and no artifact handling**, and `Q-007` is open, so nothing downstream
  would catch drift if it were let in.
- A **40 Hz low-pass excludes mains interference** without a notch filter. The recordings come from
  the University of Hull, where mains is **50 Hz**, so the low-pass does that job on its own.

  > *Corrected 2026-12-11, the same day it was written, before the decision was taken.* **It does
  > not exclude it.** An order-3 Butterworth at 40 Hz gives **−6.83 dB at 50 Hz — 20.8% of the
  > power survives** a single pass, and −13.65 dB with 4.3% if applied zero-phase. *(Superseded
  > 2026-12-13 by the measurement above: what MNE builds for two edges at once is steeper, and
  > 50 Hz comes out at −8.46 dB with 14.25% single pass and −16.92 dB with 2.03% zero-phase.)*
  > That is
  > attenuation, not rejection, and the word "excludes" overstated it. The sentence is left
  > standing because the rest of it is true: mains is 50 Hz and there is no notch filter. The
  > consequence is recorded in the decision above as a live confound near the upper edge, not
  > as a reason to choose differently — a wider band is worse on this count, with 33% of the power
  > surviving at 45 Hz.

| | Option | Trade-off |
| --- | --- | --- |
| **A** | Adopt the referent exactly: IIR Butterworth order 3, 2–40 Hz | Comparability with the only honest number this project has to beat, with published parameters. Costs delta, permanently and visibly |
| **B** | A wider band, for example 0.5–45 Hz | Keeps delta, and with it drift, with no artifact handling to remove it and `Q-007` open. Every comparison with 0.269 then carries a footnote |
| **C** | Decide after looking at the data per participant | Rejected on sight: a filter chosen by looking at the data it will be judged on is a hyperparameter fitted on the test set |

**What would settle it:** the owner's decision. If **B**, a stated reason and a sensitivity analysis
against **A** reported beside any result.

**The recommendation on the record is A**, for the same reason `Q-010` chose 70 trials: the only
candidate dataset that arrived with a comparable number under `C-1` arrived with its preprocessing
published, and spending that comparability on a parameter nobody has a measured preference for is
spending the reason this dataset was chosen. Its cost is explicit and goes in the datasheet and
beside every result: **this project makes no claim about delta on `DS-003`.**

## Q-014 — Which bands may be computed on a 2-40 Hz signal?

**Status:** **closed 2026-12-22** — the eleventh question in this file to close · opened 2026-12-11
by `Q-013`'s closure and closed before the PRD it blocks was written · it never blocked `PRD-002`,
which extracts no features

### The decision

**Option D, taken by the owner on 2026-12-22** on the agent's recommendation, from four labelled
options — the three this question was opened with and a fourth the agent proposed the same day:

> **All five of the referent's bands are computed, `delta` (1-4 Hz) and `highbeta` (30-40 Hz)
> included, and every band-power feature carries the measured attenuation of its own band under the
> filter that produced it** — so a table that omits the caveat is **detectable** rather than merely
> reprehensible.

**What D is, against C, which it contains.** C and D state the same truth and differ in what holds it
up: C's caveat is prose beside a table and depends on somebody remembering to write it, D's travels
with the feature. The argument is not new here — it is **`Q-015`'s**, where option E beat option A
because it was *checkable over the output* rather than dependent on a report being read later. The
repository has two precedents that the prose does not hold on its own: `RF-7` made the filter
parameters **not an argument any caller passes**, and story `#63` made the forbidden normalisation a
**refusal** rather than a recommendation.

**What is attenuated, measured rather than computed** — story `#61`, 2026-12-13, which replaced
`Q-013`'s arithmetic about a lone third-order stage:

| Band, as the referent defines it | Under `RF-7`'s zero-phase application |
| --- | --- |
| `delta` 1-4 Hz | **0.02 %** of the power survives at 1 Hz |
| `theta` 4-8 Hz | clean |
| `alpha` 8-13 Hz | clean |
| `beta` 13-30 Hz | clean |
| `highbeta` 30-40 Hz | **25.00 %** at 40 Hz — a **-6 dB** edge, not the -3 dB this question assumed when it was opened |

Stated precisely, because the loose version is wrong in a way that matters: a `delta` feature on this
signal is **not noise**. It is **a measurement of 2-4 Hz wearing a 1-4 Hz label**, and `highbeta`'s
upper half is present but attenuated, with residual 50 Hz mains at **2.03 %** living just beyond its
edge. Three of the five bands are unaffected.

**Why not the rest.**

- **A**, the five bands unchanged and nothing said about them, was live and is the cheapest to
  maintain. Discarded because it leaves exactly the gap this repository exists to refuse: a number
  computed over 1-4 Hz, read as evidence about delta, is *"an inference presented as a
  measurement"* in its cheapest form.
- **B**, compute only inside the passband — drop `delta`, cap at 35 Hz — was live and is the only
  option where every feature measures signal alone. Discarded for the reason its own trade-off column
  gave when the question was opened: it **breaks comparability with the published 0.269 as surely as
  changing the filter would, and does it less visibly**, because the filter still matches. If it is
  ever wanted it is a **sensitivity experiment reported beside a result**, which is where `Q-013`'s
  option B and `Q-009`'s option B both went, and never the rule.
- **C**, all five with the attenuation reported beside them, was live and is what D contains. It is
  not wrong; it is unenforceable, and this project has already paid twice for the difference.

**What this closure does not license.**

- It is **not a feature list**. It says which of the referent's bands may be computed and what each
  must carry; it does not say that band power is the feature set, which is the feature PRD's and
  `Q-005`'s business.
- It does **not** reopen the filter. `Q-013`'s four values and their zero-phase application are
  settled, and this question was only ever about what is computed on top of them.
- It permits **no claim about delta**. The cost `Q-013` recorded stands word for word: on a 2-40 Hz
  signal `delta` and `highbeta` are in part a measure of the filter, and a result on either is not
  evidence about the brain.
- It settles nothing about **normalisation**, which `Q-012` left to the feature PRD, nor about the
  RMS-by-difficulty gradient `Q-007` recorded as an observation. Separating the hypotheses behind
  that gradient needs band-resolved power, which this closure makes computable and does not
  interpret.

**The obligation it creates, and it is deliberately not implemented.** No feature exists in this
repository, so nothing carries anything yet. **`PRD-003` is not written by this closure** — writing
it is its own piece of work, and moving a PRD to `ready` is [`workflow.md`](../process/workflow.md)
step 3 and the owner's alone. What is written down for whoever writes it:

1. The five bands are the referent's, named as the referent names them.
2. A band-power feature carries the **measured** attenuation of its band under the filter that
   produced it — measured, as `MEASURED_RESPONSE` in `signal/filters.py` already is, never computed
   from the nominal parameters, because that arithmetic was wrong twice.
3. A test asserts it, in the shape `RF-7`'s *declared equals applied* and `#63`'s refusal both took:
   the obligation holds by construction, not by discipline.

The reporting half is in [`validation-protocol.md`](validation-protocol.md) from today, beside the
rule `Q-007`'s closure put there the same day.

> ***Half carried 2026-12-27 by story [`#119`](https://github.com/Alimander73/NeuroProfile/issues/119)***,
> the third story of `PRD-003`'s epic. **Point 1 is discharged**: the five bands and their edges are
> `BANDS` in `src/neuroprofile/signal/bands.py`, named as the referent names them, in one constant
> that is not an argument any caller passes, and a band outside the five is refused with this
> closure's name in the refusal. **Point 2 is not**: no figure carries its band's measured
> attenuation yet, which is story `#120`, so the obligation above is still owed and the paragraph
> is kept as it was written. **Point 3 holds for what exists**: `tests/test_bands.py` asserts the
> five and their edges against a table written independently of the module, and `CA-3` fails if a
> sixth band becomes computable. What this closure permits is unchanged — **no claim about
> `delta`** — and `#119` makes no claim at all: it computes an absolute number and says what it
> integrated over.

> ***Carried in full 2026-12-27 by story [`#120`](https://github.com/Alimander73/NeuroProfile/issues/120)***,
> the fourth story of that epic. **Points 2 and 3 are now discharged too.** Every band-power figure
> carries the measured attenuation of its own band **at both of its edges**, read from
> `MEASURED_RESPONSE` and never computed from the nominal parameters; a figure cannot be built
> without one, because the field has no default; and a clean band carries its two zeros rather than
> omitting them, since an absent caveat and a caveat of zero are indistinguishable to a reader.
> `tests/test_attenuation.py` asserts the figures against a table written independently of the
> module, and asserts over the module's own source that the **derived** response —
> `FilterParameters.power_at_edge` and `amplitude_at_edge` — is not read there, which is the route
> the arithmetic took wrong twice.
>
> **`RF-4` is discharged by measurement**: 8, 13 and 30 Hz were measured on 2026-12-27 with story
> `#61`'s own command, so the ten frequencies now cover all ten band edges and no figure is read off
> the curve. **One of the three is not what this question assumed.** `theta`'s 8 Hz and `alpha`'s 8
> and 13 Hz come back clean at the table's four decimal places, as expected; **30 Hz does not —
> 81.72 % of the power survives zero-phase**, so `beta`'s upper edge loses 18.28 % and `highbeta`'s
> lower edge is already inside the rolloff. The sentence *"the three clean bands are unaffected"* in
> the evidence section below was written on 2026-12-13 against the seven frequencies measured then
> and is kept as it was; **measured at all ten edges, `alpha` alone is clean at both of its own**.
> **Whether what this closure permits should change was put to the owner and not decided by the
> measurement**: *no claim about `delta` or `highbeta`* is the rule in force and `beta` is not in it,
> so adding it is a decision about what a table may claim and a reopening of this question rather
> than a consequence of it. It was asked on `#120`'s pull request with three labelled options and a
> recommendation, and **the owner answered the same day with option A: `RF-13`'s sentence stays as
> it is and `beta` is not named in it.**
>
> ***Answered 2026-12-27, option A.*** Three reasons, and the first is why the question could be
> closed rather than held: **the figures already carry it**, so a `beta` figure states 18.28 % at
> 30 Hz whatever the sentence says, and an omitted caveat is still detectable — which is the whole
> of option D. Second, **`beta` is different in kind from the two named bands and not merely
> smaller**. Counted in bins on the 0.5 Hz grid: `delta` loses three of six almost entirely,
> `highbeta` loses all twenty between 18.28 % and about 73 %, and `beta` keeps **17 of its 34 under
> 1 %** — below 1 % to about 21 Hz, past 6 % from 26 Hz, **16.29 % on its highest bin, 29.5 Hz**,
> measured for that question and deliberately **not** added to `MEASURED_RESPONSE`, since 29.5 Hz is
> not a band edge and `RF-4` adds a frequency in the change that needs it. Note that `RF-2`'s
> interval is half open, so **`beta` does not integrate the 30 Hz bin at all**; it is `highbeta`'s
> first bin, and `RF-3` states every band's caveat at its **nominal** edges, as this closure does
> for `delta` at 4 Hz. Third, the published 0.269 was obtained over this same band under this same
> filter, so a sentence equating `beta` with `delta` would cost comparability **in the reading**
> what it does not cost in the numbers.
>
> **Option B** — name `beta` with its own wording — and **option C** — reopen this question and
> decide the whole caveat list at once — were both live and are both discarded, B for over-stating
> the defect in the one direction this project cannot afford, since `beta` is where a workload
> effect is most often looked for, and C for costing a question where the figures already answer it.
> **What would reopen it is named**: if `beta`'s top bins turn out to carry whatever effect `Q-005`
> ends up measuring, the 16.29 % stops being a footnote. Nothing has measured that, and `#120`
> measures nothing about where an effect is. Until then it is a **sensitivity experiment reported
> beside a result**, which is where this question's own option B and `Q-013`'s both went.

> ***The reporting half has code — 2026-12-27, story `#122`.*** Points 1 and 2 of the obligation
> above were discharged by `#119` and `#120`; what was left was that a *table* say what it may not
> claim, which is `RF-13`. It is now
> [`src/neuroprofile/signal/provenance.py`](../../src/neuroprofile/signal/provenance.py): the
> sentences are an **object carried on every row**, and a table that cannot state one of them is
> **refused before a reader sees a figure** rather than published with a caveat somebody forgot.
> The band sentence states each named band's measured pair — on `DS-003`, `delta` 99.98 % at 1 Hz
> and 1.21 % at 4 Hz, `highbeta` 18.28 % at 30 Hz and 75.00 % at 40 Hz — **derived from the figures
> and not typed into the module**, which a test asserts by refusing any segment count or window
> length as a literal there.
>
> **The list of two is this closure's and not a reading of the measurement, and the code says so.**
> `NOT_EVIDENCE_ABOUT_THE_BRAIN` is a constant naming `delta` and `highbeta` with option A's date on
> it, deliberately **not** derived from `is_clean`: derived, it would name `beta` (18.28 % at 30 Hz)
> and `theta` (1.21 % at 4 Hz), which is this question's option C and the owner's to take. What the
> caveat adds, so that the omission is not read as an absence, is that **every other band carries
> its own measured pair on every figure under `RF-3`** — an unnamed band is not an uncaveated one.

**What would reopen it:** a change to the filter, which would change every number in the table above;
a dataset filtered differently; or a decision to compute a band the referent does not define, which
is a new question rather than this one biting harder.

### The evidence it was closed on, kept as it was written

`Q-013` adopted the referent's filter, 2-40 Hz. The referent then computes band power over
`delta: (1.0, 4.0)` and `highbeta: (30.0, 40.0)`, both of which straddle that filter's own rolloff:
at 1 Hz **1.25%** of the power survives a single pass, and `highbeta`'s upper edge sits exactly on
the -3 dB point. The figures and the formula are in `Q-013`.

*Updated 2026-12-13 by story `#61`, which measured the filter instead of computing it.* The numbers
this question needs are now measurements: at 1 Hz **1.25 %** of power survives one pass and
**0.02 %** the two that `RF-7` actually applies; at 40 Hz, `highbeta`'s upper edge, **50.00 %** and
**25.00 %**. So under the zero-phase application the project uses, `delta` is **more** filter and
less signal than this question was opened believing, and `highbeta` ends on a **-6 dB** point rather
than a -3 dB one. The three clean bands are unaffected. Nothing here is decided by that: it sharpens
option **C**'s caveat and option **B**'s cut, and the decision is still the owner's when a PRD first
needs a feature.

So a question that does not arise until something here computes a feature, and must be answered
before it does:

| | Option | Trade-off |
| --- | --- | --- |
| **A** | Compute the referent's five bands unchanged, `delta` and `highbeta` included | The only configuration comparable to the published 0.269, because that figure was obtained with these bands under this filter. Two of five features are partly the filter |
| **B** | Compute only bands inside the passband, e.g. drop `delta` and cap at 35 Hz | Every feature then measures signal. Breaks comparability with 0.269 as surely as changing the filter would, and the break is **less visible** because the filter still matches |
| **C** | Compute all five, and report `delta` and `highbeta` with their attenuation beside them | Keeps the comparison and states the defect. Costs a caveat on every table for as long as the project runs |

> **`D` was added on 2026-12-22**, the day the question was put to the owner, and is the option he
> took: **C made checkable over the output** — each feature carries its band's measured attenuation,
> so an omitted caveat is detectable. The three rows above are kept as they were written on
> 2026-12-11, and the decision is at the top of this question.

**What is already decided and does not need re-deciding:** the filter is `Q-013`'s and is settled.
This question is only about what is computed **on top of** it.

**What would settle it:** the owner's decision, when a PRD first needs a feature. Not before - the
alternatives are cheap to hold open and expensive to decide blind, and `Q-005` (which metric) is
open too.

> ***Settled 2026-12-22 with option D***, eleven days after it was opened and **before** the PRD that
> needs a feature exists. The sentence above is left standing because its reasoning was sound and was
> overtaken rather than refuted: what made deciding it cheap today is that `#61` replaced every
> figure in this question with a measurement, so nothing had to be decided blind. `Q-005` is still
> open and this closure does not touch it.

**A collision of words to keep apart, again:** the `baseline` in this question is nothing. `Q-004`'s
baseline is a trivial score to beat and `DS-003`'s is a rest condition; neither appears here.

## Q-015 — May the baseline reference window share samples with a labelled trial?

**Status:** **closed 2026-12-13** — the ninth question in this file to close · opened the same day by
story `#59`'s `CA-8` walk against the real copy, and closed the same day by the owner · downstream of
`Q-012`, which made that window the normalisation reference

### The decision

**Option E, taken by the owner on 2026-12-13** on the agent's recommendation, from five labelled
options of which one had already been dissolved by measurement. The rule, in the unit the data is
actually in:

> **A reference window and a labelled window share no sample.** Where they would meet, the reference
> window keeps every sample that is not inside a labelled window, and **says in its own provenance
> that it was truncated, by how many samples, and against which trial.**

Stated in **samples and not in seconds**, which is what the measurement below forced: in seconds the
two windows overlap in two participants, and in samples in only one. A rule written in seconds would
truncate `sub-008`'s reference by 0.338 ms to remove nothing.

**What it costs, in full:** `sub-003`'s reference window loses **one sample of 15,000** — 0.0067 % —
and every other participant's is untouched. No trial is dropped, the 70 / 7 / 63 footing of `Q-010`
holds in all 18, `baseline_window`'s 60.0 s stays the protocol's constant everywhere it is not
truncated, and `CA-3` keeps passing.

**Why E and not the rest.** It is the only option that is **checkable over the output** — a test
asserts that no sample index appears in both the reference window and any labelled window — rather
than relying on somebody reading a report later, which is what **A** (truncate in seconds) and
**D** (report and change nothing) both come to. It is **independent of the sampling convention**
`#60` has yet to adopt: what the convention changes is which participant it bites, never what is
required. And it is the cheapest of the options that actually resolve: **B** (drop the first trial of
the two participants) would spend criterion `CA-3` — *70 / 7 / 63 identical in all 18* — on a
five-millisecond disagreement of the experiment's timer, which is paying with the hardest invariant
this dataset gave us.

**What this closure does not license.** It says nothing about *how* a feature is normalised against
the reference — that is the feature-extraction PRD's, and `Q-012` left the admissible transform to
it. It says nothing about what rejects a window (`Q-007`, open) and it does not reopen the two
constants: the 6.0 s of `Q-009` and the 60 s of `Q-011` are both correct, and this question was only
ever about the one sample where two correct windows meet.

**The obligation it creates:** `PRD-002` carries it as requirement **`RF-10`** and criterion
**`CA-10`**, and story `#60` applies it with a test seen to fail. Until that story merges the rule is
documentation, and documentation is not enforcement — the same sentence `Q-009` needed for three
days.

**What would reopen it:** a dataset whose clock makes the overlap larger than a sample or two. The
rule is written over the relation between windows rather than over `DS-003`, so a wider overlap would
be the same rule biting harder, not a new question — but a *systematic* overlap would mean the
protocol, not the timer, and that is a different question.

### The evidence it was closed on, kept as it was measured

`DS-003`'s protocol intends 60 s of fixation and then a question on screen for 6 s, so the first cue
should land **66.000 s** after `started_tutorial_artihmetic`. The timer does not keep that promise to
the millisecond. Measured on all 18 participants, marker to first cue: **65.994504 – 66.028216 s**.

Where the interval falls **below** 66.000, `Q-011`'s baseline window `[marker, marker + 60 s)` and
`Q-009`'s first calc window `[cue − 6 s, cue)` **overlap**:

| Participant | Overlap | At 250 Hz |
| --- | --- | --- |
| `sub-003` | **5.496 ms** | **1.374 samples** |
| `sub-008` | 0.338 ms | 0.084 samples — less than one |
| the other 16 | none | 0 |

**Why this is a question and not a rounding error.** `Q-012` decided that a per-participant feature
is normalised **against that window**, and
[`validation-protocol.md`](validation-protocol.md) forbids a transform fitted on labelled trials
until it carries a rule of its own. A reference window that contains a sample of the first labelled
trial is that forbidden thing, in miniature: one or two samples out of 15,000. The rule is about
**kind**, and this is the kind. The magnitude is what makes the options cheap, not what makes the
question go away.

| | Option | Trade-off |
| --- | --- | --- |
| **A** | Truncate the baseline window where it meets the first calc window, and say so in the window's own provenance | Keeps all 1,260 trials and makes disjointness a property of the output. Costs: one participant's reference is **59.994504 s** rather than 60.000, so `BASELINE_SECONDS` stops being exactly the protocol's constant for everybody, and any per-participant normalisation divides by a very slightly different amount of data |
| **B** | Drop the first trial of the two overlapping participants | Keeps the baseline exactly 60 s everywhere. Costs **2 trials of 1,260** and breaks the thing `Q-010`'s footing asserts — that every participant has the same 70 — for a reason unrelated to the task |
| **C** | Declare that an overlap smaller than one sample is not an overlap | **Dissolved by measurement before the decision**, not rejected by preference: counted in samples, `sub-008` shares **none**, so the case this option exists to cover is not an overlap at all, and `sub-003` is left needing A, B or E anyway. It is half a rule |
| **D** | Report the overlap per participant and change neither window | The stance `PRD-002` §3 takes everywhere else: report, reject nothing, let the next layer decide. Costs: the contamination stays possible and is now *documented* as known, which is worse than unknown if nobody acts on it |
| **E** | **Chosen.** Truncate in **samples**: the reference window keeps every sample that is not inside a labelled window, and declares the truncation | Keeps all 1,260 trials, touches **only `sub-003`** and **only one sample**, is checkable by a test over the output, and is stated in the unit the recordings are in |

**The recommendation on the record was A until the overlap was counted in samples, and then E**,
which is A in the unit that decides it. Both keep every trial and both make the window declare the
truncation — `BaselineWindow` already carries a `source`, and a window that was shortened and does
not say so is the kind of silent difference this repository exists to refuse. What separated them is
that A, in seconds, would also shorten `sub-008`'s reference to remove **no** sample.

**Measured for the decision, and labelled as what it is.** The onsets are measurements of the file.
Which sample index falls inside the overlap is an **inference under a declared convention** — samples
at `t = i / 250` from the start of the recording, windows half-open — because the convention `#60`
will use is not decided yet:

| | Overlap | Samples actually shared | What that first trial is |
| --- | --- | --- | --- |
| `sub-003` | 5.496 ms | **1** — index 18713 | a **tutorial** item, band `2.4-3.3` |
| `sub-008` | 0.338 ms | **0** | a **tutorial** item, band `5.1-6.0` |

Both affected trials are tutorial items, so under `Q-010`'s 63-footing neither is in the table at
all: as the data stands, the contamination is **one sample, in one participant, on the 70-footing
only**. That is what makes every option cheap; it is not what makes the question go away, because the
rule it tests is about kind rather than size.

**What would settle it:** the owner's decision, before `#60` cuts a window. Nothing is implemented in
the meantime, and `baseline_window` keeps returning exactly 60.0 s, as `Q-011` fixed it.

> ***Settled 2026-12-13, the same day, with option E.*** See the decision at the top of this
> question. `baseline_window` still returns exactly 60.0 s and will keep doing so until `#60`
> implements the truncation, because this layer has no samples to count yet.

**What this question is not about:** the 6.0 s of the calc window, which is `Q-009`'s and settled, and
the 60 s of the baseline, which is `Q-011`'s and settled. Both constants are right. What is not
decided is what happens in the **one or two samples** where the two windows, each correct, meet.

---

## Q-016 — Does `C-1`'s per-participant normalisation rule hold under `C-2` and `C-3`?

**Status:** **open — raised 2026-12-13 by story `#63`**, which found that it had been answered by a
module rather than by anybody · downstream of `Q-012` · **not blocking**: no dataset on disk can
reach the claims it is about

**The question, in one sentence.** `validation-protocol.md` added a rule to claim `C-1` on
2026-12-11 — *a per-participant transform may be fitted on a held-out participant's own data only
when the segment it is fitted on carries no condition* — and says nothing about `C-2` or `C-3`.
Under `C-2` the participant **may** legitimately appear on both sides of the split, which is the
design and not a leak, so the question is whether the same prohibition applies there, and in what
form.

**Why it exists at all, and the honest version of how.** Story `#63` had to implement
`normalisation_violations` for whatever claim it is handed. The protocol's rule is written under one
claim; the function accepts three. The module applied the same rule to all three — the strict
direction — and declared the extension as a reading rather than hiding it. **That reading is an
implementation detail standing where a decision should be**, which is what this number is for.

**What is at stake, in the terms that make it a real question.** Under `C-2` a per-participant
z-score fitted on the **training session's** labelled trials has not seen the test session's labels.
It has almost certainly seen their distribution: the same person, the same task, another day. Under
`C-3` the unit is the device, so a per-participant transform is not what the claim is about at all,
and whether this rule even has a subject there is part of the question.

**Measured 2026-12-13, which is what makes this not urgent.**

| Measured | Result |
| --- | --- |
| Participants of `DS-003` on disk | **18** |
| Session levels in `DS-003` | **none** — `session` is `None` in all 18, counted from the files |
| `C-2` availability | **`DS-002` only**; the protocol states `DS-003` cannot support it |
| `C-3` availability | **no single candidate supports it**; it exists only between datasets |
| What the checker does today | applies the strict rule to all three claims, **one problem each** |

So this is not a decision about what will be measured next. **It is a decision about what the
checker says on the day `C-2` becomes reachable**, which arrives with `DS-002` or with the original
COG-BCI release, and not before.

**The owner's position, taken 2026-12-13: option D.** Four were put, and the first three were about
what the checker should say today:

| | Option | Verdict |
| --- | --- | --- |
| A | Confirm the strict reading as a decision for all three claims | **not taken** — it would close by decree a question nobody has looked at |
| B | Restrict the rule to `C-1`; under the others the checker refuses to judge and says so | **not taken now**, and it is the shape a closure may well take: it needs *"not allowed"* and *"no rule written"* to stop being the same empty list, the distinction `#32` already made between *not present* and *not verified* |
| C | Restrict it to `C-1` and leave the others permitted | **rejected** — the protocol's silence would become permission |
| **D** | **Open this question; the checker stays strict and provisional meanwhile** | **taken** |

**What D settles and what it does not.** It settles the **label**: the strict position stops being a
module's reading and becomes a recorded open question with a number, which is how this repository
remembers things. It does not change one line of behaviour — the checker still applies the strict
rule to all three claims, and `tests/test_normalisation.py` still asserts it, now citing this
question as the reason the behaviour is provisional.

**What would settle it:** the owner, once a dataset that supports `C-2` is on disk — so that the
rule is written against files rather than against a hypothesis, which is the lesson of 2026-12-10
applied again. Until then the strict position stands, and the cost of standing it is zero, because
nothing can run under those claims.

**What this question is not about.** It does not reopen `Q-012`: the transductive option stays
deferred under `C-1`, decided by the owner on 2026-12-11. It does not decide whether `C-2` is
available in any dataset — the files decide that, and today they say no. And it does not touch
`violations`, which enforces `C-1`'s original rule about what the training side may have seen.


---

## Q-017 — Does what rejects an epoch also reject the reference window?

**Status:** **closed 2026-12-23** — the twelfth question in this file to close · raised, measured
and decided the **same day**, which no other question here has been · downstream of `Q-007` and
`Q-012` · it never blocked anything, and the closure changes no number that exists today

### The decision

**Option D, with option B's consequence, taken by the owner on 2026-12-23** on the agent's
recommendation, hours after the measurement that option **E** asked for was taken:

> **The reference window is judged, and on its own terms.** The amplitude threshold transfers
> **unchanged** — above **100 µV RMS** over the 19 EEG channels. The dropped-sample threshold is
> **scaled to the window**: above **350 of 15,000 samples**, which is `Q-007`'s 35 of 1,500
> written as the same **2.3 %**. A participant whose reference window fails falls back to
> `Q-012`'s floor — **no per-participant normalisation, named per participant beside the figure** —
> and is **not excluded**.

**Why the two thresholds move differently, which is what decides this question.** `Q-007` wrote them
in one sentence because in a six-second epoch they fit in one. They are not the same kind of
quantity, and a window ten times longer is exactly where that stops being invisible:

| `Q-007`'s threshold | What kind of quantity | Onto a 15,000-sample window |
| --- | --- | --- |
| **100 µV RMS** | a mean of squares — it does **not** grow with the window | transfers **unchanged** |
| **35 dropped samples** | a sum — it **does** grow with the window | must be **rescaled**, or it is a different rule |

So **D does not contradict `Q-007`; it translates it.** Carrying 35 onto a window ten times longer
is not the same criterion applied faithfully, it is a criterion **ten times stricter** applied by
accident. The measurement showed precisely that: **14 of 18** footings clear 35 while **every one of
the eighteen** sits below **1.1 %** of its own length. That 14 was never a statement about the
footings. It was the unit error made visible, and it is the whole of this question.

**What it costs on `DS-003`: nothing, and with margin.** The worst footing, `sub-004`, carries 158
dropped samples — **1.053 %** against a 2.3 % limit, under half. The loudest, `sub-005`, is
**50.57 µV** against 100, also half. **No participant changes and none is named.** A criterion that
rejected nothing *by a hair* would be worth distrusting; this one rejects nothing with room on both
axes.

**Why not the rest.**

- **A**, the rule is per epoch only and a reference window is never rejected, was live and is the
  cheapest — it is what `PRD-003` applies today and says it applies. Discarded because it leaves the
  gap this question was opened to name: eighteen windows that happen to pass a rule **nobody decided
  reaches them** are still eighteen windows no layer judges. That is the shape of `Q-007`'s own risk
  — a quantity nobody judged entering every number — arrived at through the **divisor** instead of
  through the dividend. The measurement does not close that gap; it only shows the gap is currently
  empty on one dataset.
- **B as written**, the same two thresholds unchanged, is discarded **on its own measurement**: it
  would withdraw per-participant normalisation from **14 of 18 participants** over a mismatch of
  units, and a set split 14–4 for that reason is worse than the unjudged divisor it set out to fix.
  **Its second half survives and is in the decision above** — what happens when a footing fails was
  always `B`'s contribution, and nothing measured here argues against it.
- **C**, exclusion, is discarded for `Q-007`'s own stated reason, which this measurement does not
  touch: it would be this project's **first participant-level rejection**, and the referent's own
  participant QC has never been measured here. Under `B`'s literal reading it would have excluded 14
  of 18. Nothing in the eighteen footings asks for a tool this heavy.
- **E**, measure first, was **done**, and it is what made this closure possible rather than an
  alternative to it. It is not discarded; it is discharged. The measurement is at the end of this
  question.

**What this closure does not license.**

- It is **not** a claim that the footings are clean. Zero of eighteen over a threshold is not a
  quality certificate, and **RMS is one number for a whole 60 s window and for all 19 channels at
  once** — it cannot see a brief artefact or one bad channel diluted by eighteen good ones, which is
  exactly how a 1,390.9 µV epoch lives inside a recording whose footing reads 50.57 µV.
- It changes **no number that exists today** and **no code**. `PRD-002` is `done` and rejects
  nothing; `PRD-003` is not in `main`. Like `Q-007`'s own thresholds, this criterion is **adopted on
  paper and applied nowhere** until a PRD carries it.
- **`PRD-003` must be brought into line before it merges.** It applies option **A** and says so in
  its `RF-6`, which was correct when it was drafted and is not now. It lives on an open pull
  request, not here, so this closure cannot fix it — and merging it unchanged would put a
  contradiction into `main`.
- It says nothing about any dataset other than `DS-003`. **D costing nothing here is a fact about
  `DS-003`**, and the next dataset decides for itself — the lesson of 2026-12-10, which is why this
  question was not decided before its number existed.
- It does not reopen `Q-012`, whose floor it uses, or `Q-015`, whose truncation it inherits.

> ***Applied 2026-12-27 by story [`#118`](https://github.com/Alimander73/NeuroProfile/issues/118).***
> Two of the sentences above have stopped being true and are kept as they were written. `PRD-003`
> **was** brought into line before it merged, on 2026-12-23, and this criterion is no longer adopted
> on paper only: `signal/rejection.py` judges the reference window on its own terms — the 100 µV
> transferred and the 350 rescaled, chosen by *what kind of segment* is being judged and never by the
> length of the array in hand — and a test reproduces the price of the unit error, **14 of the 18
> footings against the rule's none**, from the table measured below. A participant whose footing
> fails lands on `RF-10`'s floor, named, and is not excluded. It still changes **no number that
> exists today**: on `DS-003` nothing fails, which is a fact about `DS-003`.

**The question, in one sentence.** `Q-007`'s rule is written **per epoch** — above 35 dropped
samples or 100 µV RMS — and the **reference window is not an epoch**: it carries no condition, no
band and no label, by construction (`Q-011`, and `PRD-002`'s `Reference` has no class field at all).
It is also the thing **every per-participant feature is divided by** (`Q-012`). So either the rule
reaches it or nothing judges the divisor.

**Why it is a question and not an oversight.** `Q-007` was closed on the evidence of 2026-12-13,
which measured epochs. The same evidence recorded, in passing, that the reference windows are not
pristine either: **1,207 dropped samples across the 18**, which is **0.447 %** of their 270,000
samples. What it did **not** measure, and what nobody in this repository has measured since, is
**the RMS of a reference window**. The amplitude axis — the one that caught `sub-005`'s electrode
settling at 1,390.9 µV and that a dropped-sample count cannot see — has never been run over the
footings.

**The consequence, stated so it is not discovered later.** Under the literal reading, **a
participant whose footing is bad keeps every one of its features**, each normalised against that
footing, and no layer notices. That is the shape of `Q-007`'s own risk — a quantity nobody judged
entering every number — arrived at through the divisor instead of through the dividend.

**What is already decided and is not reopened here:** what the footing **is** (`Q-012`: the 60 s
fixation window, and nothing fitted on labelled trials), the fact that a reference and a labelled
window share no sample (`Q-015`, `RF-10`), and the two thresholds themselves (`Q-007`, option B).
This question is only about **whether those thresholds reach that window, and what happens if one
fails them.**

| | Option | Trade-off |
| --- | --- | --- |
| **A** | The rule is **per epoch only**, as written. A reference window is never rejected | What `PRD-003` implements today, and the only option that needs no new number. The divisor stays unjudged, and the gap is visible only because `RF-8` reports the reference window's dropped count per participant |
| **B** | The **same two thresholds** apply to the reference window, and a participant whose footing fails falls back to `Q-012`'s floor — **no per-participant normalisation**, named per participant beside the figure | Judges the divisor without losing a participant, and the floor already exists and is already reportable (`RF-10`). Costs a set in which some participants are normalised and others are not, which is a difference every later comparison has to carry |
| **C** | The same thresholds apply, and a participant whose footing fails is **excluded** | The cleanest set and the most expensive: it would be this project's **first participant-level rejection**, which `Q-007` deliberately declined to adopt because the referent's own participant QC has never been measured here |
| **D** | **Taken.** A threshold **of its own**, proportionate to the window — 35 of 1,500 samples is 2.3 %, so 350 of 15,000 | Judges a 60 s window on 60 s terms rather than on an epoch's. **What it would cost is unmeasured**: the 1,207 has never been broken down per participant |
| **E** | **Discharged 2026-12-23.** **Measure first**: the dropped count per reference window and the RMS of each, then decide among A-D with the numbers in hand | The cheapest thing nobody has done. It is one run of story `#61`'s and `#62`'s own commands over the 18 footings, and it decides nothing by itself |

**No option is recommended, and that is deliberate.** Every other question in this file that was
decided well was decided with its cost measured — `Q-007` on 13 of 1,260, `Q-015` on one sample of
15,000, `Q-013` once `#61` replaced its arithmetic. Here the central number does not exist: **the
RMS of the 18 reference windows has never been computed**, so three of the five options have no
price on them. Recommending before that measurement would be the thing this file exists to prevent.

> ***`E` was taken on 2026-12-23***, the day this question was opened, and the decision followed it
> the same day. The central number exists — the measurement is at the end of this question — and
> three of the five options got the price they had lacked. **The paragraph above is kept exactly as
> it was written**, because it is the reason the decision waited for the measurement instead of
> preceding it. The decision itself is at the top of this question.

**What would settle it:** the measurement of **E** first — dropped samples and RMS per reference
window, over the 18, with the command — and then the owner's decision among the options above,
recorded here. Nothing is implemented in the meantime: `PRD-003` applies **A**, says it applies it,
and reports the reference window's dropped count per participant so that the gap is visible rather
than silent.

> ***Settled the same day, with option D***. The sentence above describes `PRD-003` as it stands on
> its open pull request, where it applies **A**. That is now the thing that has to change before it
> merges, and it is named in the closure at the top of this question.

**What would make it urgent:** the first per-participant normalised figure reported as a result.
Until then no number depends on the answer, which is why this question can be opened without
blocking anything.

### The measurement `E` asked for, taken 2026-12-23

Run the day this question was opened, over `DS-003`'s eighteen fixation reference windows as
`PRD-002` emits them. The **full command and its raw output** are in the logbook entry
[`2026-12-23T0929-q-017-the-eighteen-footings-measured.md`](../logbook/2026-12/2026-12-23T0929-q-017-the-eighteen-footings-measured.md);
what follows is its result, filed here because this is where the question lives.

Two things about how it was taken are what let these figures be read beside the ones this question
already cites:

- **The dropped count is not recomputed.** It is `Reference.dropped.samples` — `RF-6`'s own
  intersection, applied to the window that layer actually emits. No second implementation was
  written, so there is no second rule to drift.
- **The RMS is the expression `Q-007` was closed on**, character for character, over signal
  **after** `RF-7`'s filter and over the **19 EEG channels** only. It therefore sits on the same
  axis as the per-epoch distribution of 2026-12-13.

#### Observation

| Participant | Samples | Dropped | Of the window | RMS |
| --- | --- | --- | --- | --- |
| `sub-001` | 15,000 | 24 | 0.160 % | 19.25 µV |
| `sub-003` | **14,999** | 82 | 0.547 % | 28.85 µV |
| `sub-004` | 15,000 | **158** | **1.053 %** | 48.93 µV |
| `sub-005` | 15,000 | 96 | 0.640 % | **50.57 µV** |
| `sub-006` | 15,000 | 55 | 0.367 % | 29.62 µV |
| `sub-007` | 15,000 | 49 | 0.327 % | 30.75 µV |
| `sub-008` | 15,000 | 40 | 0.267 % | 28.84 µV |
| `sub-009` | 15,000 | 26 | 0.173 % | 38.61 µV |
| `sub-010` | 15,000 | 58 | 0.387 % | 39.93 µV |
| `sub-011` | 15,000 | 64 | 0.427 % | **22.33 µV** |
| `sub-012` | 15,000 | 64 | 0.427 % | 32.05 µV |
| `sub-013` | 15,000 | 132 | 0.880 % | 40.45 µV |
| `sub-014` | 15,000 | 32 | 0.213 % | 43.40 µV |
| `sub-015` | 15,000 | 55 | 0.367 % | 39.50 µV |
| `sub-016` | 15,000 | 55 | 0.367 % | 38.68 µV |
| `sub-018` | 15,000 | **25** | 0.167 % | 27.08 µV |
| `sub-019` | 15,000 | 94 | 0.627 % | 40.27 µV |
| `sub-020` | 15,000 | 98 | 0.653 % | 31.27 µV |

**Dropped: 24 to 158 samples**, median 58 — **0.160 % to 1.053 %** of each window, median 0.387 %.
**RMS: 19.25 to 50.57 µV**, median 38.61, a factor of 2.6 between the quietest footing and the
loudest. **No footing exceeds 100 µV**; the loudest sits at half it.

**The sum is 1,207**, exactly the aggregate this question cites from 2026-12-13. That is a check on
the method rather than a new figure: it says this run reaches the same windows, through the same
`RF-6`, as the run whose total it reproduces.

**`sub-003`'s window is 14,999 samples**, not 15,000 — `RF-10`'s one-sample truncation, which
`Q-015` decided. It is reported as the 14,999 it is, and its share is computed against 14,999.
**No annotation straddles an edge** in any of the eighteen, so no boundary rounding is at stake
anywhere in the table.

#### Arithmetic

Counting over the table above. **These are not proposals, and an empty row is not an argument for
the option it belongs to.**

| Line | Catches, of 18 |
| --- | --- |
| RMS > 100 µV — `Q-007`'s amplitude threshold unchanged (**option B**) | **0** |
| dropped > 35 — `Q-007`'s dropped threshold unchanged (**option B**) | **14** |
| dropped > 350 — 2.3 % scaled to 15,000 (**option D**) | **0** |

The second row is easy to misread, so it is stated plainly: **35 is an absolute sample count written
for a 1,500-sample window**, and a reference window is ten times longer. Fourteen footings clear 35
while **every one of the eighteen** sits below 1.1 % of its own length. The 14 measures that
mismatch of units, not the quality of the footings — and which of the two readings `Q-007`'s
threshold was meant to carry is exactly what this question asks.

#### Inference

Marked as inference, and kept apart from both sections above.

**The footings' amplitudes look like the quiet part of the epoch distribution, not like its tail.**
The per-band median epoch RMS of 2026-12-13 ran 30.37–36.54 µV with the four loud participants
removed; these eighteen run 19.25–50.57 µV with nobody removed. Consistent with sixty seconds of
ordinary signal. An inference, because the two sets are different windows of different lengths in
different parts of the recording, and the comparison was looked at rather than tested.

**`sub-005` is interesting in the quiet direction.** It owns **both** epochs above 100 µV RMS,
including the 1,390.9 µV at position 1 that 2026-12-13 read as an electrode settling — and its
footing is the loudest of the eighteen at 50.57 µV, still under half the threshold. That the
settling was brief and local to the start of the recording is **consistent** with this and is not
established by it: one number cannot separate *"the artefact was short"* from *"the footing happens
to miss it"*.

**`sub-004` has both the most dropped samples and the second-loudest footing** — 158 and 48.93 µV.
Whether the two quantities are associated was not tested; eighteen points would not support it.

#### What this measurement does not license

It does **not** answer this question and does not narrow it to one option. What changed is that
three options now have a price where they had none.

It does **not** say the footings are fine. *"No footing exceeds a threshold nobody has decided
applies to it"* is not a quality judgement, and reading the zero in the RMS row as reassurance would
be inventing a conclusion out of an arithmetic result.

It does **not** make **A** safe or **D** cheap. **D** costing nothing on `DS-003` says something
about `DS-003` and nothing about the next dataset — the lesson of 2026-12-10. And **A**'s gap is
**unchanged**: eighteen windows that happen to pass a rule nobody has decided reaches them are still
eighteen windows no layer judges.

And **RMS is one number for a whole window and for all 19 channels at once.** It cannot see a short
artefact inside a long window, nor one bad channel diluted by eighteen good ones — which is exactly
how a 1,390.9 µV epoch lives inside a recording whose footing reads 50.57 µV. Nothing here is
evidence that the footings contain no artefact; it is evidence about their mean square, which is a
different claim.

---

## Q-018 — Does the recording's DC offset leave a startup transient inside any window this project reports?

**Status:** **closed 2026-12-28** — the thirteenth question in this file to close · **raised,
measured and decided the same day**, the second to manage that after `Q-017` · raised by issue
`#109`, closed as `not planned`, whose second observation was the only part of it worth keeping ·
downstream of `Q-013` (the filter) and `Q-007` (what rejects an epoch) · it never blocked anything,
and the closure changes **no number and no line of code**

### The decision

**Option A, taken by the owner on 2026-12-28** on the agent's recommendation, after the agent ran
option **B** the same day and reported it: *the margin is sufficient, and this closes.* What makes
A defensible is not the margin at all — it is that **under `Phase.ZERO_PHASE` there is no transient
to have a margin against**. The measurement is below, and nothing in the repository changes.

**Why A and not B as a standing obligation**, which is the only real alternative once B had run: B's
number exists and is zero at every tolerance tried. Keeping the question open to re-measure it would
be keeping open a question whose answer does not depend on anything that changes — not on the data,
not on a threshold, not on a participant. It depends on the **phase**, and `RF-7` makes the phase
travel with every figure, so a change to it cannot happen silently.

**What stays on the record rather than closing with it:** `Phase.SINGLE_PASS` remains representable,
and under it the transient is **2.712 s of up to 1,276,379 µV**. That figure is this closure's own,
and it is the reason to read this question first if a declaration ever selects that phase. It is not
a new question: nothing selects it, and `RF-7` means nothing can select it without saying so.

**The question, in one sentence.** `filtering.py` hands `mne.filter.filter_data` the raw volts of
the 19 EEG channels without subtracting each channel's mean first, and a Butterworth IIR filter fed
a large step at its first sample rings before it settles — so the question is whether that ringing
reaches far enough into the recording to land inside a window this project epochs, and if it does,
what to do about it.

**Why it exists, and where it came from, stated plainly.** Issue `#109` arrived as a technical
report wrapped around a request to list this repository on a third-party site. Its first point —
that the effective order doubles under `Phase.ZERO_PHASE` — was **already discharged**, and more
strongly than it asked: `FilterParameters` carries `passes` and `effective_order` and states them on
every figure, and story `#61` **measured** the response instead of computing it. Its second point is
this one, and nothing in this repository had looked at it. A promotional envelope does not make an
observation wrong, and discarding it with the envelope would have been the easy mistake.

**Measured 2026-12-28, on the real downloaded copy.** The program is quoted whole with its unedited
output in
[`../logbook/2026-12/2026-12-28T1407-the-dc-offset-and-where-the-first-window-starts.md`](../logbook/2026-12/2026-12-28T1407-the-dc-offset-and-where-the-first-window-starts.md).

| Measured | Result |
| --- | --- |
| Largest \|DC offset\| on any EEG channel of any participant | **1,461,507.6 µV** — 1.46 V |
| Smallest of the 18 per-participant maxima | **133,561.4 µV** |
| Median \|offset\| across a participant's 19 channels | **92,678 to 803,651 µV** |
| Earliest window of all 18, epoch or reference, in samples | **3,073** — `sub-001` |
| The same, in seconds from the first sample | **12.3 s** |
| Latest first window | **123.0 s** — `sub-010` |
| Participants with a rejected epoch, and their margin | `sub-005` 89.9 s, `sub-008` 20.2 s, `sub-011` 59.6 s, `sub-012` 13.8 s, `sub-013` 33.2 s, `sub-020` 29.2 s |
| `sub-001`, the shortest margin **and** the largest offset | **no rejected epoch at all** |

**So the premise is confirmed and the conclusion is not.** The offsets are real and they are large —
the issue was right about that. What it does not establish, and what this repository has not
measured, is **how long the transient lasts**. The smallest margin, 12.3 s, is the same order of
magnitude as the "multi-second" the issue describes, so the margin does not settle it either way.

**Three things already stand between that offset and a reported figure**, which is why this is a
question and not a defect:

1. **The filter is a 2-40 Hz band-pass.** In steady state the DC component is not in the passband at
   all; only the settling is at issue, not the offset itself.
2. **`RF-15`'s `detrend="constant"`**: Welch removes the mean of **each 500-sample segment** before
   its FFT, so whatever slow residue survives inside a window is removed per segment before any band
   power is computed. This is the referent's own setting, read first-hand on 2026-12-23.
3. **`Q-007`'s 100 µV RMS**, which would reject an epoch whose ringing were large enough to dominate
   it — and on `sub-001`, the worst case on both counts, it rejects nothing.

None of the three is a measurement of the transient. The first two bound *which* component survives,
not *how long*; the third is one number for a whole window and all 19 channels at once, and
`Q-007`'s own closure says in terms that zero over a threshold is not a quality certificate.

**One thing not verified, and it decides more than it looks.** Whether the referent's
`stage2_preprocess.py` subtracts the channel mean before filtering is **unknown here**: only
`stage4` was read first-hand, on 2026-12-23. If it does not, then subtracting it would make this
pipeline diverge from the published one, and `C-1`'s comparison against the **0.269** group-holdout
figure is a comparison of pipelines. That is `Q-014`'s option **B** argument again — *breaking
comparability less visibly than changing the filter would* — and it is why option C below is not the
obvious fix it appears to be.

> ***Verified 2026-12-29, and the answer is no.*** Issue `#153` asked for this one thing and nothing
> else. `analysis_pipeline/stage2_preprocess.py` was fetched first-hand from the default branch
> `main` — **34,678 bytes, 879 lines**, `sha256
> 78a402563a7e091a26e3e5b6f40996e7f9c95c81c42322a0c22c769e3c5c1ada`, `HTTP 200` — and read, with the
> commands, the line numbers and the quotations in
> [`../logbook/2026-12/2026-12-29T1251-stage2-read-with-a-digest.md`](../logbook/2026-12/2026-12-29T1251-stage2-read-with-a-digest.md).
> **It does not subtract the channel mean, it does not detrend, and nothing high-passes before the
> band-pass.** Between reading the recording (line 377) and filtering it (lines 395-402), exactly two
> things touch the EEG: a unit-scaling call (line 383) and a **50 Hz notch** (lines 390-393), and a
> band-stop at 50 Hz leaves DC in its passband. `grep -c "detrend"` returns **0**.
>
> **The trap this question named is set twice, and the second one is in `stage2`'s own log.** Its
> metadata carries `demeaned_p95_abs_input` and `demeaned_p95_abs_output_volts` (lines 491-492), which
> read like evidence of demeaning and are not: `eeg_units.py` centres a **local copy** by the
> per-channel **nanmedian** (lines 12-21) only to decide whether the input is volts or microvolts
> against a 1e-2 V threshold (lines 29-30, 40-45), and returns either the original object or the
> original times a scalar (lines 65-71). **The centred array is never filtered.** The same file
> *does* centre the **ECG** before filtering it — `centered = raw_vals - np.median(raw_vals)`, line
> 518 — so the EEG's omission is a present operation applied to one modality and not the other, not
> an absence that has to be inferred. **The file is not ambiguous on this point.**
>
> **So option A is confirmed and the risk it carried was real.** C would have introduced a pre-filter
> operation the referent does not perform, which is exactly the `Q-014` option **B** failure named
> above. A was both the cheapest option and the one that matches the referent; the two reasons point
> the same way. **Nothing reopens**, and the closure below stands as written — what changes is that
> the sentence *"not answered, only no longer in the way"* now has its answer.

**The options, with the agent's recommendation and not its decision.**

| | Option | Verdict | What it costs, and what it buys |
| --- | --- | --- | --- |
| **A** | **Declare the margin sufficient and close this** | **taken 2026-12-28** | When written it was *cheapest and not defensible*, because nobody had measured the transient. **B** measured it at zero, so A closes on a measurement instead of on an absence of one, at no cost in code |
| B | Measure how long the transient lasts, change nothing until the number exists | **run, and discharged the same day** | **Recommended when written, and it was the right order.** Filter each recording as it is and again with the channel mean removed, and report the first sample at which the two agree. It produced the one number every other option needed, and answered A in A's favour |
| C | Subtract the channel mean before filtering, always | **not taken** | Removes a cause that does not exist here, and **may break comparability with the referent**, which is unverified above. A change to the preprocessing pipeline, which is the owner's. ***Verified 2026-12-29***: the referent does **not** subtract it, so C **would** have broken comparability — the risk was real and C is declined on two measurements now |
| D | Trim a declared lead-in from the recording before epoching | **not taken** | Would discard real signal to avoid nothing. `sub-001`'s first window at 12.3 s means a safe trim could have cost labelled trials |

**Measured 2026-12-28, option B discharged the same day it was recommended.** The program and its
unedited output are in
[`../logbook/2026-12/2026-12-28T1701-the-transient-under-zero-phase-is-zero.md`](../logbook/2026-12/2026-12-28T1701-the-transient-under-zero-phase-is-zero.md).
Each of the 18 recordings was filtered as this repository filters it and again with each channel's
mean removed first; the difference between the two **is** the transient, because the two runs differ
in nothing else.

| Measured | Result |
| --- | --- |
| Largest \|difference\| anywhere, any channel, any participant | **0.0 µV** |
| Settling point at 100 µV / 10 µV / 1 µV / 0.1 µV | **sample 0** at every one of the four |
| Does the transient reach any window this project epochs? | **No**, at every tolerance |

**Why, shown and not inferred.** `scipy.signal.sosfiltfilt` initialises the filter state with
`sosfilt_zi` **scaled by the signal's first value**, so a zero-phase pass begins already in steady
state and a constant component produces no transient at all. A 10 µV tone at 10 Hz with and without
DS-003's worst 1.46 V offset, through this repository's own filter design:

| Phase | First sample | Largest | Settles below 0.1 µV |
| --- | --- | --- | --- |
| **`zero-phase`** (`sosfiltfilt`) | **0.000 µV** | **0.000 µV** | sample **0** — never present |
| `single pass` (`sosfilt`) | 74,676.227 µV | **1,276,379.483 µV** | sample **678** = **2.712 s** |

**Issue `#109` was right about the transient and wrong about this pipeline, and its own two points
are why.** Under `Phase.SINGLE_PASS` the transient is exactly the multi-second one it described;
under `Phase.ZERO_PHASE` there is none. **The phase that doubles the effective order — its first
point — is the same phase that removes the transient — its second.** It reported both and connected
neither.

**What this changes in the options above.** **B** is discharged. **A** — *declare the margin
sufficient and close this* — is now defensible with a measurement behind it rather than with an
absence of one, and costs no line of code; the 12.3 s margin turns out not to be what protects
anything, since there is nothing to protect from. **C** and **D** have nothing left to fix, and the
unverified `stage2_preprocess.py` above is no longer in the way of anything, though it is still
unread. *(Read 2026-12-29 under issue `#153`, and it does not subtract the channel mean — the note
above. **C** stays declined and now on two reasons instead of one.)* **`Phase.SINGLE_PASS` stays
representable**: `FilterParameters` accepts it and under it the
transient is 2.7 s of up to 1.28 V, so a future declaration that selects it has this measurement
waiting.

**What settled it:** **B**'s measurement, then the owner, both on 2026-12-28. If the transient is extinguished
inside a second, A becomes defensible with a figure behind it and this closes without touching a
line of code. If it reaches past 12.3 s on any channel of any participant, then C and D become a
real choice and the comparability question above has to be answered first — which means reading
`stage2_preprocess.py` first-hand, the way `stage4` was read.

**What this question does not touch, before or after its closure.** No requirement, criterion or
figure of `PRD-001`, `PRD-002` or `PRD-003` changed by its existence or by its closure, and
`PRD-003` stays `done`: its own closure rests on `CA-9` and `CA-10`, neither of which is about this.
Nothing downstream is settled by it either way, because nothing downstream exists yet. **This is the
first question in this file to close without changing anything at all** — and that is the point: it
closes because something was measured, not because it was waved away.

## Q-019 — Does the referent's unit heuristic put `DS-003`'s participants on two different scales, and does that reach `C-1`?

**Status:** **closed 2026-12-29 by the owner**, the same day issue `#160` raised it — itself a
by-product of issue `#153`'s reading, which was looking for something else · downstream of `Q-004`'s
third floor (the published **0.269** with its protocol) and of `C-1` · **closed with its inference
standing and not dissolved**: everything this repository can measure was measured, the floor it
protects now cites it, and the one fact still missing lives only with the referent's authors, who
have been asked · **never blocking**: nothing in `src/` computes a metric · ***corrected
2026-12-30***: **the fourth row of its own closure table applies** — the heuristic *"ran on
different data"*, so the section below says where it is wrong

**The question, in one sentence.** The referent's `stage2_preprocess.py` infers *volts or
microvolts* **from the data itself** before filtering, and on `DS-003` that inference does not come
out the same for every participant — so the question is whether the published **0.269** is a figure
computed over participants carried on two different scales, and if it is, whether it is still the
floor `Q-004` made it.

**What was measured, and how.** Issue `#153` fetched `analysis_pipeline/stage2_preprocess.py`
first-hand (**34,678 B**, `sha256 78a40256…`, `HTTP 200`, branch `main`) to answer a different
question — whether it subtracts the channel mean before filtering, which it does not. The one call
that touches the EEG between reading and filtering, `ensure_eeg_data_in_volts` at line 383, from
`analysis_pipeline/eeg_units.py` (**2,162 B**, `sha256 fc2de086…`), turned out not to be the no-op it
resembles. It centres a local copy by each channel's `nanmedian` (lines 12-21), takes the 95th
percentile of the absolute values (line 40), and **multiplies the whole recording by 1e-6** if that
percentile exceeds `EEG_P95_ABS_SANITY_THRESHOLD_V = 1e-2` (lines 43-45, 65-71).

Run against the real downloaded copy, all 18 recordings, with the program and its unedited output in
[`../logbook/2026-12/2026-12-29T1251-stage2-read-with-a-digest.md`](../logbook/2026-12/2026-12-29T1251-stage2-read-with-a-digest.md)
§6. The referent's module was **not** imported; its six decisive lines were reimplemented literally.

| Measured | Result |
| --- | --- |
| `p95` of \|median-centred\| across the 18 participants | **0.005917488 to 0.079086600 V** |
| The threshold it is compared against | **1e-2 V** |
| Participants inferred `uV` and multiplied by **1e-6** | **15 of 18** |
| Participants inferred `V` and returned **unchanged** | **3** — `sub-011` (0.00815), `sub-014` (0.00592), `sub-020` (0.00758) |
| Distinct scale factors applied across one dataset | **two**: `1e-06` and `1.0` |

**Why the threshold is straddled at all**, measured on `sub-001`: MNE applies the header's own
calibration — `Resolution 0.1`, `Unit µV` — so `get_data()` is the `.eeg` float32 bytes times
**1e-7** exactly (`min = max = median = 1e-07` over every non-zero sample of `Pz`). The bytes reach
1.46e7, so MNE returns values up to **1.46 V**, which is the offset `Q-018` measured as
1,461,507.6 µV. After median-centring what remains is drift, and the drift's `p95` falls on either
side of 10 mV depending on the participant.

**Observation and inference, kept apart.** *Observation:* the referent's pipeline applies a
**per-participant, data-dependent 10⁶ scale factor** to 15 of `DS-003`'s 18 participants and not to
the other 3. *Inference, and only that:* a heuristic written to catch a mislabelled unit appears to
be tripped by drift instead, in which case the referent's **absolute** band power (`eeg_abs_*`, V²
under `RF-15`'s `scaling="density"`) differs by **10¹²** between those two groups, while its relative
features, its three ratios and its spectral entropy — all normalised — do not.

**What this question is not.** It is **not** a defect report about this project: `PRD-001`'s reader
applies **no** data-dependent scaling, refuses to guess a unit and carries one unit per channel, and
that is the choice `data/brainvision.py` states in terms. It is **not** a claim that the published
figure is wrong. And it is **not** downstream of anything that exists here: nothing in `src/`
computes a metric, so no number of ours moves either way.

**Why it is a question and not a note.** `Q-004` closed on 2026-12-29 making the published **0.269**
one of the **three floors** every result of this project must carry, *with its protocol*. A floor is
a claim about what a number means. If that number was computed over features that differ by 10¹²
between two groups of the same 18 participants, then what the floor measures is in question — not
necessarily wrong, but **not established either**, and `Q-004` did not consider it because nobody had
read the file.

**What would settle it.** Reading `stage5` and `stage6` of the referent first-hand, the way `stage2`
and `stage4` were read, with digests, and establishing two things:

1. **Which features the published model consumed.** If it used only relative features, ratios and
   normalised quantities, the scale factor cancels and this question closes on a measurement with
   nothing changed. If it used `eeg_abs_*` or any other scale-carrying feature, it does not.
2. **Whether anything downstream re-standardises per participant.** A per-participant z-score applied
   after feature extraction would absorb a constant factor, which would also close this — and would
   itself be worth recording, since `Q-012` is about exactly that operation on our side.

**Until it is settled**, the honest form of the floor is what `Q-004` already requires: the 0.269 is
reported **with its protocol**, and this question is part of that protocol. Nothing is withdrawn and
nothing is re-stated.

**The options, with the agent's recommendation and not its decision.**

| | Option | What it costs, and what it buys |
| --- | --- | --- |
| **A** | **Read `stage5` and `stage6` first-hand and answer the two tests above** | **Run and discharged 2026-12-29**, the same day it was recommended, on the owner's instruction. It bought the second of the two things it was said to buy, not the first: **both tests answered against the benign reading**, so what is before the owner is a `Q-004` qualification and not a clean closure |
| B | Leave this open and unmeasured until a result of ours actually needs the floor | Cheapest, and defensible while nothing computes a metric. The risk is that the floor gets used before the question is answered, which is the failure `Q-004` exists to prevent |
| C | Drop the 0.269 as a floor until the question is answered | Over-correction. It would discard the only `C-1` figure this project has on an inference, and `Q-004` would have to be reopened to do it — the owner's, and not warranted by what is measured |
| D | Reproduce the referent's run and measure the effect directly | Decisive and far the most expensive: it needs the referent's environment, its unpinned dependencies and its full pipeline. Not proportionate to a question nothing waits on |

**What settles it:** the owner, after option **A**'s reading, or his decision that **B** is enough
for now. **No code changes under any of the four.**

## `Q-019`, measured 2026-12-29: option A ran, and neither test dissolves the inference

The reading is recorded with its digests, its line numbers and its quotations in
[`../logbook/2026-12/2026-12-29T1703-stage5-and-stage6-read-first-hand.md`](../logbook/2026-12/2026-12-29T1703-stage5-and-stage6-read-first-hand.md).
Two files, fetched from branch `main`: `stage5_build_fused_table.py` (**66,734 B**, 1,642 lines,
`sha256 bc80df00…`, `HTTP 200`) and `stage6_train_classic_ml.py` (**125,740 B**, 2,970 lines,
`sha256 5895ae91…`, `HTTP 200`). The same directory listing re-confirms `stage2_preprocess.py` at
**34,678 B** and `stage4_extract_features.py` at **45,073 B**, agreeing with the digests taken today
and on 2026-12-23.

**Test 1 — which features the published model consumed: all of them, the scale-carrying ones
included.** `_select_feature_columns` (lines 1519-1535) is a **denylist, not an allowlist**: a column
becomes a feature unless it is the target, one of the 35 names in `NON_FEATURE_COLUMNS` (lines
75-111) or carries one of four named prefixes. `eeg_abs_{band}_{roi}` matches no exclusion, nor does
`…_delta_base` — a plain difference of absolute band powers, read 2026-12-23 — nor `var`, `rms`,
`mav`, `mean_power`, `median_power`, `line_length` or Hjorth `activity`. And nothing culls them later:
the profile sets `feature_selectors: ["none"]`, so the selector step is `"passthrough"` (line 1261).
**The factor does not cancel.**

**Test 2 — whether anything re-standardises per participant: no.** The pipeline (lines 1262-1271) is
`SimpleImputer(strategy="median")` → `QuantileClipper(0.01, 0.99)` → `RobustScaler(with_centering=True)`
→ `VarianceThreshold(0.0)` → `"passthrough"` → the model. Every step is fitted **per column over the
training fold pooled across participants** — `QuantileClipper.fit` walks `range(arr.shape[1])` (lines
549-566) and `RobustScaler` takes one median and one IQR per column; there is **no `groupby` and no
participant axis** in the chain, and `participant_id` is in `NON_FEATURE_COLUMNS` (line 79), so the
pipeline never sees it. `stage5` applies **no transform to any feature value**: it uses
`participant_id` for grouping, per-subject dropout thresholds, split construction and row counting,
and fuses modalities without rescaling one.

**And the fitting is correctly scoped, which is what makes it bite rather than what rescues it.**
`_fit_predict` does `pipe.fit(X_train, y_train)` then `pipe.predict(X_test)` (lines 1369-1370) — no
leak, and therefore a held-out participant on the other scale is transformed with bounds and a scale
fitted on the group it is not in. The comparable run holds out **2 participants at a time, 5 repeats**
(`group_holdout_counts: [2]`, `group_holdout_repeats: 5`).

**Arithmetic on figures already in hand, not a simulation:** 3 of 18 participants sit on the other
scale, so **≈16.7 % of rows** carry the large values while the clip truncates the top **1 %**.
**16.7 % > 1 %**, so the clip cannot absorb the split; and the 25th, 50th and 75th percentiles that
`RobustScaler` uses all fall inside the 83 % majority.

**Inference, and only that:** the 10⁶ factor survives into the matrix those models were fitted on,
for every scale-carrying column.

**Three limits, which is why this question does not close on the reading alone.**

- **Which splits ran is not knowable from the repository.** The five held-out pairs live in a run
  artefact, and `analysis_pipeline/reports/` on `main` holds **one file, `.gitkeep`, 0 bytes**. So
  whether any repeat held out `sub-011`, `sub-014` or `sub-020` **is unknown here** — the harmless
  case and the worst case are both consistent with what is on disk.
- **It is not established that this profile, protocol and model produced the published 0.269**, the
  same limit the 2026-12-23 reading recorded and this one does not remove.
- **No paper, figure or table has been read by this repository.**

**What is now before the owner, and it is not a measurement.** `Q-004` closed on 2026-12-29 making
the 0.269 one of three floors *with its protocol*. The agent recommends that **the protocol carry a
dated qualification naming this**, and has **not** written it: `Q-004` is closed, amending it touches
the validation methodology, and `CLAUDE.md` reserves that to him. Nothing is withdrawn, nothing is
reopened, and no line of `src/` changed.

> ***Taken 2026-12-29 by the owner, the same day.*** The qualification is written: `Q-004`'s rule
> carries a dated note — **the rule itself is not edited** — and `C-1`'s *Reporting* line in
> [`validation-protocol.md`](validation-protocol.md) and `docs/README.md` both say that floor 3's
> protocol now cites this question. **`Q-019` stays open**, which is the point of citing it: the floor
> stands, and what it is a floor *about* is qualified rather than settled. What would still close this
> question is the one thing the referent's repository cannot supply — **which of the five held-out
> pairs ran**.

## `Q-019` closed 2026-12-29: the measurement is done, and the residue is carried by the protocol

**The owner closed it the same day it was opened, on the reading and the qualification rather than on
an answer.** That is unusual enough to state in terms: **this question does not close because its
inference was dissolved.** Option A was run and neither of the two tests it was expected to settle
came out benign — the referent's model consumes the scale-carrying features and nothing downstream
re-standardises per participant. The inference recorded above stands exactly as written.

**What closes it is that the question has no answerable test left in this repository.** Each question
here *"states what would settle it, because a question with no answerable test is an opinion"*, and
`Q-019`'s remaining test — **which of the five held-out pairs ran** — was measured to be outside what
the referent's repository can supply: `analysis_pipeline/reports/` on `main` holds one file,
`.gitkeep`, 0 bytes. A question whose only remaining test cannot be run from here is not an open
question; it is a **recorded limit on somebody else's number**, and that is what it now is.

**The three things that make closing it safe, and they are not promises.**

1. **The floor already carries it.** `Q-004`'s third floor cites `Q-019` by name, in the rule's dated
   note, in `C-1`'s *Reporting* line in [`validation-protocol.md`](validation-protocol.md) and in
   `docs/README.md`. **Closing the question does not uncite it** — the citation points at this
   section, and this section records the inference, the arithmetic and the three limits.
2. **Nothing downstream of it exists.** No split, no model, no metric. A closed question that turns
   out to matter costs a reopening; there is nothing built on top of this one to unwind.
3. **The canon states the divergence.** `CLAUDE.md` carries `Q-019`'s measurement in its current
   state, so an agent that reads only the canon still learns that the referent rescales 15 of 18.

**A question has been put to the referent's authors**, on the owner's instruction of the same day:
[`LMBooth/Arithmetic_Workload_Estimation#1`](https://github.com/LMBooth/Arithmetic_Workload_Estimation/issues/1), opened 2026-12-29 20:39 UTC, asking for the
split manifest — which participants each `group_holdout` repeat held out — or the seed and commit
that would reproduce it. It also states the unit-heuristic reading with its line numbers and invites
correction, because they are better placed than anyone to say the reading is wrong. **Two facts about
that channel, so no one later reads silence as an answer**: it is the **first issue ever opened** on
that repository, and its last push was **2026-06-08**. **This closure does not wait on it and does
not depend on it.** What an answer would change, stated before it arrives so that the record
cannot be written to fit it:

| If they answer | What it changes here |
| --- | --- |
| The manifest, and no repeat held out `sub-011`, `sub-014` or `sub-020` | A note on this closed question: the worst case is excluded, the inference narrows, **the floor's citation stays** — the two-scale training matrix is unaffected by which pairs were held out |
| The manifest, and some repeat did hold one out | A note on this closed question, and a reason to put **reopening** to the owner — the inference would then have a named instance, not only a magnitude |
| Nothing, or that the manifest is gone | Nothing at all. This closure already assumes no answer |
| That the heuristic never ran as read, or ran on different data | **This section is wrong and says so**, with their words quoted and the reading re-done |

**Verdict on the four options as they were put.**

| | Option | Verdict |
| --- | --- | --- |
| **A** | Read `stage5` and `stage6` first-hand | **Run 2026-12-29** and discharged the same day it was recommended. It answered both tests **against** the benign reading |
| **B** | Leave this open and unmeasured until a result needs the floor | **Not taken as written.** Its reasoning was accepted — nothing waits on this — but leaving a question open when its last test cannot be run from here keeps a placeholder, not a question |
| C | Drop the 0.269 as a floor | **Refused**, for the reason given when it was offered: it would discard the only `C-1` figure this project has, on an inference |
| D | Reproduce the referent's run | **Not taken.** It was also measured to be weaker than it looks: without their commit, their environment and their seeds it would measure the heuristic's effect on their code *as it stands today*, which is not the same claim as an effect on the published figure |

**No code changed under any of this**, and no requirement, criterion or metric moved. What moved is
one status line, one count in `docs/README.md`, and the fact that a reader of the floor is now sent
to a closed section instead of an open one — **with the same contents**.

## `Q-019` corrected 2026-12-30: it ran on a version of the dataset the referent never used

**This correction is not a new finding politely added. It is the fourth row of this question's own
closure table**, written on 2026-12-29 before anything was asked, which said that an answer meaning
the heuristic *"never ran as read, or ran on different data"* obliges this section to **say it is
wrong**. The answer did not come from the authors. It came from the dataset.

**Measured 2026-12-30**, from the referent's own `docs/reproducibility.md`
(**7,063 B**, `sha256 4ac8c57f…`, `HTTP 200`, branch `main`) and from OpenNeuro's published
snapshots.

| Measured | Result |
| --- | --- |
| Version the referent's pipeline targets | **`ds007262` v1.0.6** — stated twice in `reproducibility.md`, in the snapshot flag of its own download command |
| Version on this disk | **v1.1.0** — and **not** on the strength of the DOI string this time: `sub-001`'s `.eeg` is `sha256 e07c82e1…`, which is byte-for-byte the **v1.1.0 annex key**, against `dbeabc72…` for v1.0.6 |
| Files that differ between the two snapshots | **38**: `CHANGES`, `dataset_description.json`, and every participant's `.eeg` **and** `events.tsv` — 42 commits |
| What `events.tsv` gained | One column, **`response_time`**, appended. `sub-001` has **304 rows in both**, the other eleven columns and their order unchanged |

**And what the dataset's own `CHANGES` says v1.1.0 did**, quoted:

> Corrected EEG amplitude scaling — in v1.0.6 and earlier the EEG channels were inadvertently scaled
> by 10⁶ during XDF→BIDS conversion and weren't true microvolts; they're now in correct µV (so
> channels.tsv's "µV" units are accurate). ECG/auxiliary channels were unaffected; anyone who used
> EEG amplitudes from an earlier version should re-download.

### Where this section was wrong

**`ensure_eeg_data_in_volts` is not a heuristic that misfires. It is the fix for exactly this
defect**, written for data that genuinely was scaled by 10⁶ and genuinely was not in microvolts. The
measurement recorded above — 15 participants rescaled, 3 left alone — was taken by running **v1.0.6
code against v1.1.0 data**, which is not what the referent ran and not what it was written for.

*Inference, and only that, stated with its assumption:* if *"scaled by 10⁶"* means a uniform factor
on every EEG sample, then v1.0.6's `p95` for all 18 participants is 10⁶ × the 0.0059–0.0791 V
measured here, i.e. **5,917 to 79,087**, every one of them far above the `1e-2` threshold. The
heuristic would then take the **same branch for all 18** and the dataset would carry **one scale,
not two**. **The split this question was opened about almost certainly did not happen in the
referent's run.** The assumption is the `CHANGES` sentence; **v1.0.6's bytes have not been
downloaded or measured here**, and doing so is a dataset decision that belongs to the owner.

**What does not change:** the two tests of 2026-12-29 were read correctly. The model does consume the
scale-carrying features and nothing does re-standardise per participant — those readings stand. What
falls is the premise that there were two scales to be consumed.

### What replaces it, and it is the stronger qualification

The third floor's problem was never the heuristic. It is that **the published 0.269 was computed on
`ds007262` v1.0.6**, a version whose maintainers have since corrected the EEG amplitudes and told
anyone who used them to re-download. This project holds the corrected version, verified by `sha256`.

*Observation:* the floor and this project's future results are computed on **different releases of
the same recordings**. *Inference, and only that:* if the referent's heuristic did divide uniformly
by 10⁶, its features end up on the same scale as ours and the floor remains comparable; its relative
features, ratios and spectral entropy would be unaffected either way.

**Why none of this disturbs this project's own numbers.** Our copy is the corrected one, and the
large amplitudes measured here are a DC offset and not signal: `Q-007`'s rule rejects above **100 µV
RMS** and, after the 2–40 Hz band-pass, **2 epochs of 1,260** were rejected on RMS. The AC content is
microvolt-scale, which is what the 2 Hz high-pass leaves.

### What this leaves open, and for whom

- **Whether `Q-019` should be reopened** rather than carry this correction. The agent's view, offered
  and not taken: **no** — a question is reopened to run a test, and the test that remains is still the
  split manifest, still outside this repository. The correction belongs where the claim was made.
- ~~**Whether to measure v1.0.6's bytes.**~~ ***Done 2026-12-30 on the owner's instruction. The
  inference below is now a measurement, and it came out exactly as predicted*** — see the section
  after this one.
- ~~**Whether to correct the public issue.**~~ ***Done 2026-12-30 12:13 UTC, on the owner's
  instruction and after he read the wording.***
  [`LMBooth/Arithmetic_Workload_Estimation#1`](https://github.com/LMBooth/Arithmetic_Workload_Estimation/issues/1)
  carries [a correction](https://github.com/LMBooth/Arithmetic_Workload_Estimation/issues/1#issuecomment-8220491700) and is **closed as `not_planned`**. It states that their heuristic is
  the fix for the v1.0.6 defect and not a misfire, **withdraws the request for the split manifest**
  rather than restating it — the only reason for wanting it was a premise now known to be wrong — and
  tells them, as information, that v1.1.0 was released **twelve days after this repository's last
  push**. It does **not** certify the 0.269: the uniform-branch reading is an inference, and giving
  them a clean bill of health would be the first issue's error turned around.

## `Q-019`, measured 2026-12-30: the factor is 1e6 on all 18, and the branch is the same for all 18

**The one inference left in this question is now a measurement.** The owner authorised downloading
`ds007262` **v1.0.6** — a dataset version this project has not adopted — for the single purpose of
checking whether *"scaled by 10⁶"* is literally true. **All 18 recordings** were fetched to a
scratch directory, outside the repository and outside Git, and **every one verified against its own
`SHA256E` annex key before being read**. The programs and their unedited output are in
[`../logbook/2026-12/2026-12-30T1345-the-factor-is-measured.md`](../logbook/2026-12/2026-12-30T1345-the-factor-is-measured.md).

**The header says how to read the bytes**, and it is the same header in both versions — `.vhdr` is
not among the 38 files that differ: `DataFormat=BINARY`, `DataOrientation=MULTIPLEXED`,
`BinaryFormat=IEEE_FLOAT_32`, **`NumberOfChannels=24`**. Channels **1-19** are the EEG in `µV` at
`Resolution 0.1` — the same 19 `Q-013` names — and **20-24** are `D1`-`D5`, unit `n/a`.

### What the division says, per channel

| Measured, `sub-001`, all 24 channels | Result |
| --- | --- |
| Channels 1-19 (`Pz` … `FP1`), ratio v1.0.6 ÷ v1.1.0 | **999999.94 to 1000000.06, median exactly 1000000** |
| Channels 20-24 (`D1`-`D5`) | **bit-identical**, `np.array_equal` → `True`, ratio exactly 1 |

**The spread is float32 and nothing else**: a `float32` carries about seven significant digits, so a
true ratio of 1e6 recovered from two of them lands within ±0.06. **And the auxiliary channels being
untouched is the dataset's own sentence, measured**: *"ECG/auxiliary channels were unaffected."*

### Across all 18

Every participant gives the **same** figures — EEG min `999999.94`, max `1000000.06`, median exactly
`1000000`, `D1`-`D5` identical — the only variation being `sub-015`'s min at `999999.941`.

### And the heuristic itself, run on the version the referent targets

The six decisive lines of `eeg_units.py` were reimplemented once more and run **on v1.0.6**:

| | Result |
| --- | --- |
| `p95` of \|median-centred\| across the 18, in volts | **5,917.49 to 79,086.59** |
| The threshold | **1e-2** |
| Participants above it | **18 of 18** |
| Distinct branches taken | **one**: `uV → ×1e-6` |

**So the referent's pipeline applies one scale factor to every participant of `DS-003`, not two.**
The 15-of-18 split this question was opened about is what that code does to **v1.1.0**, which it was
never pointed at. The prediction written into the correction on the same day — *5,917 to 79,087, all
far above the threshold* — is confirmed to the digit by direct measurement rather than by
multiplying.

**What this leaves of `Q-019`:** nothing that was feared, and one thing that was not. The scale split
did not happen. **The third floor is still a figure computed on `ds007262` v1.0.6**, whose EEG
amplitudes its maintainers have since corrected, and that qualification stands on its own and is now
the only one. `C-1`'s *Reporting* line carries it.

**The EEG was deleted after the measurement.** Nothing of it entered Git (`ADR-0003`), and the
`sha256` of all 18 files is in the logbook entry, so the measurement can be repeated from the
published snapshot by anyone who wants to check it.
