# Current state

**Where the work stands.** This file was `CLAUDE.md`'s *Current state* section until 2026-12-30, and
its contents moved here **unedited** — **and have been edited since**, which is the point of the file:
**here a correction replaces the claim it corrects** instead of sitting beside it dated. That is the
opposite of the convention in [`science/open-questions.md`](science/open-questions.md), and
deliberately so: open questions record **what was believed when**, and this file is a claim about
**now**. The reason for the move is in
[`../tests/test_canon_size.py`](../tests/test_canon_size.py): the canon is loaded in every session
and is the most expensive text in the project, so it carries the **rules**, which change slowly. The
state changes with every piece of work, and it had grown to 60 % of the canon — **4,804 bytes against
3,147 of rules** — which is why three separate edits in one evening had to pay for a fact by deleting
another. After the split the canon's ceiling came down **8,000 → 5,000** on the owner's instruction,
since 8,000 over a 4,637-byte file had stopped being a ceiling and become a permission: **the canon is
4,637 bytes with 363 to spare, its state section 1,320 of an allowed 1,500, and a third test checks
that those two numbers still agree.** **This file has no ceiling**, and that is what lets a fact be
added here without another being deleted to pay for it.

**What belongs here**: what is done, the numbers the work produced, which questions closed and when,
what the referent was measured to do. **What does not**: anything an agent must obey. A rule found
here is in the wrong file — move it to `CLAUDE.md`, which has the room now.

Every claim here is reported with the command or the document that produced it, and an inference is
labelled as one. Where a figure and this file disagree, the PRD, the datasheet or the logbook entry
that owns it wins, and this file is corrected.

---

`src/neuroprofile/data/` and `signal/` exist: `PRD-001`'s readers, `PRD-002`'s epocher and
`PRD-003`'s features, **all three `done`**, so the real copy gives **1,260 epochs of 1,500 samples**, **13 rejected** by `Q-007` and **149,640
features** over the 1,247 survivors, each with `RF-11`'s 13 provenance fields and `RF-13`'s 8
caveats. The **acquisition command is the only module that may reach the network**. **Rows are not
samples**: 9,032 annotations cover 18,543, 8,137 inside the windows. Still absent: **models, web**;
`PRD-004` is **`done`** (2026-12-28): `neuroprofile features` writes the rows, the records beside
them and the `sha256` of both — **all three or none**, the same bytes twice, **nothing read before
its checksum matches**, no way to skip, and the run **reports its own walk**. **Since 2026-12-30 it
refuses rather than raising** (`#155`): a recording that **matches its digest and cannot be read**
is a case verification cannot see, and it is now a sentence naming the file and exit `2` in **both**
places samples are read — the first participant at `next(walking)`, every later one inside
`write_both`, where the promise *nothing was written* is kept by unlinking every partial.
**`PRD-005` is written and its five decisions are all answered** (2027-01-01, **`ready`**, **merged as `6a5d3f1`** on pull request `#195`, epic **`#198`** sliced into nine stories `#199`–`#207`): the label is the seven Q-value bands, floor 2 is `theta` at `Fz`, the estimator is multinomial logistic regression with its eight values written out, the model sees the 95 per-channel figures, and the **shape** of any later hyperparameter selection is specified there while nothing in it selects. **`CA-10` is ticked**, by the owner's own comment on that pull request — where `definition-of-done.md` puts an owner's tick — and `CA-11` cannot be, since it needs a first result. He moved it to **`ready`** the same day (`workflow.md` step 3) and asked for the slice: epic **`#198`**, nine stories, each requirement cited exactly once. **`#199` must be the first implementation commit** — `CA-3` reads the repository's history and fails unless the frozen floor's constant precedes the module that fits a model, which is the one requirement here that a story order can destroy. **Story `#199` is merged** (`567559c`, 2027-01-01, pull request `#208`): the frozen floor's constant is in code as `theta` at `Fz`, with its ordering check. It is the **first implementation commit** of `PRD-005`, which is what `CA-3` needs it to be. **Story `#200` is merged too** (`3c7ccd5`, pull request `#211`): `PRD-004`'s table is verified against its own digests - **every file it names, not only the table** - before a row is read, and a label space holding an eighth class is refused with the reason, `baseline` named. **Story `#207` is merged, and with it the whole of epic `#198`**: `RF-21`'s four clauses are code that judges a selection, each seen to refuse a deliberately wrong stub. **Nothing selects anything**, and `RF-19`'s `alpha=1.0` stays frozen. **Story `#206` is merged too**: what the features carried and what the result may not claim travel with it, and **no sentence is invented** - every caveat is one `provenance.py` wrote or one of §3's three, quoted. The per-band rejection reaches the result from the caveat's own text, because **the rejected epochs are not in the table to be recounted**. **Story `#205` is merged too**, and with it **`RF-1` is whole**: the experiment record exists, and a model run that would be the first row for a dataset and claim is **refused**. `#199` guaranteed the commit order; this guarantees the run order, which is a different property - the constant can be committed first and a model still be the first thing ever recorded. **The directory is still empty**: nothing has been run on `DS-003`. **Story `#204` is merged too**: a score can no longer be written alone. `Result` refuses to exist without all three of `Q-004`'s floors and without the split each was obtained under, and floor 3 is **0.201** with its seven protocol clauses and `Q-019` - **never the 0.269**, which `CA-5` refuses as floor 3 by checking the floor's own field and not the repository's text, so `#196`'s caveats are left to `#196`. **Story `#203` is merged too**: balanced accuracy exists, as per-participant scores with their median and interquartile range and **no mean anywhere** - `Scores` offers none to read, which `CA-6` asserts rather than trusts. **A score is still not a result**: `CA-4` makes one unreportable without its three floors, and those are `#204`, so what this produces is something `RF-7` would refuse to deliver. **Story `#202` is merged too**: the first module in this repository that fits anything, so `CA-3`'s real assertion **stops skipping** - `models/floor.py`'s commit is an ancestor of `models/estimator.py`'s, read from the repository's own history. `scikit-learn` is a dependency as of today, declared when first needed (`ADR-0002` point 6), and `RF-19` was **amended by the owner**: `scikit-learn` 1.10 removed `penalty` and deprecated `C`, so the code uses `alpha=1.0` and `l1_ratio=0.0`, measured identical to `C=1.0, penalty="l2"` with the command in the requirement. **Still nothing is scored.** **Story `#201` is merged too**: `validation.py`, written 2026-12-13 and never called by a pipeline, now builds the folds and judges every one of them before a caller sees it - one fold per participant, the footing read off the table and handed to `assert_admissible` rather than judged here. **All nine are merged, and story `#225` adds the tenth the slice was missing**: nine stories built modules and none built the entry point the epic's own first sentence promises, though `RF-16`, `RF-17` and `CA-11` all presuppose it - not new scope, the wiring left out. **`neuroprofile baseline` now runs the pipeline end to end** on a verified table: the floor run recorded before the model run, the three floors assembled, the caveats carried, and `RF-16`'s exit `2` **executed for the first time since `#200` wrote it**, over five refusals. It found two things a one-participant fixture could not show. **`claims.py` refused `DS-003`**: `#206` read `Q-007`'s rule as being over the whole dataset and refused a second rejection sentence, while `provenance.py` writes one **per participant** - the sentence says so itself, reading *"Over 9 epochs of sub-001"* - so eighteen participants write eighteen and the check refused at the second. The sentences are now carried per participant and **never added up**. And `domain/` may not so much as import `pathlib`, so the writing, the reading beside the table and every path the command needed moved into `data/`. What is *still not done*: **nothing has been run on `DS-003`**. `ops/experiments/` is empty, no result exists, and no figure from this repository may be reported. **`RF-1` is not finished**: parts 1 and 2 landed, and part 3 - the floor's row first in `ops/experiments/` - is `#205`, where the record comes to exist. `#199` fixed the **commit** order; the **run** order is still open. **`src/` still computes no metric** - `#199` to `#204` add a declaration, a guard, a verified reader, a label refusal, a checked split, a fitted pipeline, a score that carries its three floors and a record that refuses the wrong run order the caveats that travel with a result and a selection rule with nothing to select and nothing else - **nothing has been run on `DS-003`**, and `RF-1`'s own check **skips** until `#202` adds a module that imports the estimator, which is why that check is exercised in both directions against constructed repositories instead. **Nothing is a result**: no split, no model, no metric, no interval. **`Q-004`/`Q-005` closed
2026-12-29**: every result carries **three floors** — chance/majority, one band-power feature
**frozen before any score**, the published group-holdout figure with its protocol — in **balanced
accuracy**, as **per-participant scores with median and IQR**, never a symmetric interval. **The
third floor's figure is `0.201` since the owner amended `Q-004` on 2027-01-01**, and it is cited with
**`Q-019`** and with its protocol in full: **EEG alone, group-holdout, a seven-class scenario
carrying a `baseline` class with one band dropped, best of eleven models with per-fold inner
selection, 13 of 18 participants, 153 features**. **It is not 0.269**, which the publication's
scenario table — read first-hand 2027-01-01, `sha256 ba279a14…` — shows to be a mean across **five
class scenarios** (8, 7, 7, 4, 3 classes, every one carrying a `baseline` class) **and four
modalities**: *(arithmetic)* Fused 0.309, EEG 0.277, pupil 0.267, ECG 0.222 → 0.26875. **No scenario
matches a seven-class problem without a baseline class**, so 0.201 is the nearest honest number and
not an equivalent one, and it is still a **maximum over eleven models** where this project will fit
one. Nothing in `src/` computes a metric yet — and **`features.py` and `provenance.py` still name
0.269 in caveats a reader meets on every reported row**, with tests pinning the string. They are not
wrong in what they say (they are about `RF-17`'s reconstruction of the referent's operator, not about
the floor), but the number is no longer floor 3's. Open as **`#196`**, reported and deliberately not
fixed in the pull request that moved the other seven.

**So the figure a reader meets is not yet the figure in force**, and that is the state until `#196`
lands: the documentation says 0.201 in all seven places and the code still says 0.269.

**What a refusal means, decided 2026-12-30** (`#176`). Two bases in `neuroprofile/refusal.py`, a
module that **imports nothing but `__future__`**: `RefusalError` is *this input cannot be processed*,
which the command reports with the reason and exit `2`, and `InvariantError` is *this code
contradicts itself*, which ends in a **traceback on purpose** — where the person who can fix it is
reading the stack. The command catches **one base** where it named four types, a list that was always
one module behind. The measurement is the part worth keeping: **counting** the families its walk can
raise said **ten**, **reading** their raise sites one by one said **three** whole refusals
(`DatasetError`, `SamplesError`, `EventsError`), **two** splits (`FilterError`, 6 sites of 9;
`WindowError`, 4 of 6) and **five guards** — `RejectionError`, `SpectrumError`, `AttenuationError`,
`BandError`, `ProvenanceError` — that **no file can arrange**, so their traceback is correct and they
were left alone. **`#182` then decided the two sites of `FeatureError` and `MontageError` that a
dataset can reach** (option C, the same day): a montage `RF-16`'s frozen map was not written for and
a band power of zero where `RF-17`'s ratio is undefined are refusals now —
`MontageCoverageError` and `UndefinedRatioError`, each inheriting its old family as well, so no
caller changed — and both were **driven end to end** before they were written, by an electrode
labelled `Oz` instead of `O2` and by one flat from end to end, which is what a disconnected
electrode writes to disk. **`#182` closed on 2026-12-31 on option C, the two families split**: read one by one,
each of its four remaining sites had a story about a recording and **each story was closed somewhere
else** — by `_comparable`, by `_footing`, by a literal, and by the branch `#188` put in
`reported_tables` that same day. `MontageError`'s two sites are unreachable *by the shape of the
accessors* and raise `InvariantError` now, leaving that class with **no raise site at all** as the
base `MontageCoverageError` carries; the class itself was not reparented, because
`InvariantError` is an `AssertionError` and `RefusalError` a `ValueError` and the coverage refusal
cannot be both. `FeatureError` **stays neither base**, because its sites are unreachable only
*because something else checks first*, and `tests/test_refusal.py` now pins each one to the guard it
depends on by name. Behaviour is unchanged either way: both ended in a traceback before and after.
`refusal.py` is imported by `data/` and `signal/` alike, which
[`architecture/overview.md`](architecture/overview.md) records as a deliberate exception. **`#175`
closed the same day on option A**: the `KeyError` for a name that does not exist stays, because there
are **ten of them in five modules** and `brainvision.py`'s two are instances of a convention rather
than a lapse in it. What the rule bought with no clause added: an events table declaring **six** task
bands where seven are declared now ends in a sentence instead of a traceback.

**The suite can read a recording since 2026-12-30**, and until that day it could not.
`tests/conftest.py` builds a synthetic `DS-003`-shaped participant — **19 channels of 20 µV sine at
250 Hz, 180 s, 6 files, 3,422,363 bytes**, every digest computed from the bytes it describes — and it
walks end to end: **9 epochs, 0 rejected, 1,080 rows in 39 columns, 92 records beside them**. It is
**not EEG**: a figure computed on it is a figure about a sine. What its absence had hidden is the
reason it matters — **`EXIT_OK` appeared in no test of `neuroprofile features`**. Every automated test
of that command asserted a *refusal*, and `PRD-004`'s criteria were ticked by running it on the real
copy **by hand** — which is the thing `PRD-001`'s **`CA-6`** exists to forbid: the whole suite
passes with no network and with `data/raw/` absent. The success path is walked by a test now, and so
is `#155`'s second refusal, which until then was pinned over the source because nothing could reach
it.

`Q-001`-`Q-003` closed 2026-12-08 and -09: the datasets are chosen (`DS-003` first and
alone; original COG-BCI second, its `DS-004` written; `DS-001` third and conditional), the split
policy is accepted, and the label is decided in two levels — the
**construct** is cognitive load relative to the individual's own capacity, the **first pipeline's
label** is `DS-003`'s `difficulty_range`, nominal item difficulty, never experienced load. A
result on one label is never reported as evidence about another.

`PRD-001` (ingestion) is **`done`**, scope `DS-003` alone. **Neither the reader nor
the epocher rejects anything**: rejection starts in `signal/rejection.py`. **`Q-007`'s rule**, closed
2026-12-22: above **35 dropped samples** or **100 µV RMS** an epoch is rejected, the proportion
reported per band. `DS-004` gates COG-BCI, a later PRD.

The `ADR-0003` download was approved 2026-12-10, EEG only, **widened to every modality**:
`DS-003` is on disk, `eeg/` + `ecg/` + `pupil/`, **209 files, 900,160,531 bytes**, every checksum
verified, **nothing reads ECG or pupillometry**, the manifest versioned, the bytes not. **18
participants, no session level.**

**`Q-009`–`Q-012` closed 2026-12-11**: the **cue** is the underscored row and the calc window is
`[cue − 6 s, cue)`; tutorial items are **in**; the baseline is **not a
class** but the 60 s window after `started_tutorial_artihmetic`.
`Q-013` closed the same day: Butterworth order 3, **2-40 Hz**, applied **zero-phase** (which squares
the response) to the **19 EEG channels** only; `Q-014` closed 2026-12-22: five bands, two carrying
their attenuation. **`Q-015` closed**: a reference and a labelled window **share no sample**, so the
baseline is truncated in samples where they meet — `RF-10`. **`ADR-0006`**: MNE is a **tool at two
call sites** - reading and filtering - never the architecture, and a test keeps its objects out of
`signal/`. Fitting a per-participant transform on labelled trials is **refused with its reason**;
the footing is the fixation window; the **named** path is enforced (`#63`). **`Q-016` is open**:
whether that rule reaches `C-2`/`C-3`, the strict reading provisional.

**The referent is read first-hand** — `stage2`, `stage4`, `stage5`, `stage6` and its `docs/`, each
with its `sha256`. It does **not** subtract the channel mean and does not detrend; its filter is
MNE's zero-phase IIR, measured identical to ours; its feature selection is a **denylist**, so the
absolute band-power columns reach its model, and its preprocessing stack is fitted **per split with
no participant axis**, which is correct and leak-free.

**One divergence stands, recorded and not fixed:** `PRD-002` §3's exclusion of **notch, interpolation
and average reference** is a divergence from the referent, not the match it was kept as.

**And one qualification travels with the third floor.** The referent targets `ds007262` **v1.0.6**;
this project holds **v1.1.0**, and that rests on a checksum rather than a DOI string — `sub-001`'s
`.eeg` is the v1.1.0 annex key exactly. The dataset's own `CHANGES` says v1.0.6's EEG was
**inadvertently scaled by 10⁶ and was not true microvolts**, corrected in v1.1.0, with *"anyone who
used EEG amplitudes from an earlier version should re-download"*. **So the published figure floor 3
cites — `0.201` since 2027-01-01, and the 0.269 it replaced — was computed on a release its
maintainers have since corrected**, which `C-1`'s *Reporting* line now says. The amendment changes
which cell of that run is cited and not the run, so `Q-019` travels with it unchanged.

**`Q-019` is closed, corrected and measured, and what it feared did not happen.** Opened 2026-12-29
on the referent rescaling 15 of 18 participants by 1e-6, it was corrected the next day — that was its
v1.0.6 code run on our v1.1.0 data — and then measured on **all 18 recordings of v1.0.6**, downloaded
with the owner's authorisation, each verified against its own `SHA256E` annex key, **none of it
entering Git** and all of it deleted afterwards. **The factor is exactly 1e6 on the 19 EEG channels**
(999999.94 to 1000000.06, the spread being `float32` precision) and `D1`-`D5` are **bit-identical**;
run on v1.0.6 the referent's heuristic takes **one branch for all 18**. **There were never two
scales.** A question was put to the authors on 2026-12-29 — the first issue in that repository's
history — and **corrected and closed by us the next day**, because the premise it rested on was the one
the measurement overturned; nothing is outstanding on their side. What remains unknown is **which
held-out pairs ran**, which lives only in a run artefact that repository does not publish, and **no
publication has been read here**.

**The factory schedules itself since 2027-01-02** (`#227`): `ADR-0004` point 11 gave the schedule to the operator and named `platforms.md` as where it lives, and for three weeks that was a sentence - the factory ran only when a person typed a command, **three times ever, none in January**. `platforms.md` now carries the launchd and Task Scheduler schedules, neither in the repository (`ADR-0002` forbids a `.sh` or a `.ps1`), and `factory/work.py` **derives** the night's task instead of waiting for one. The owner's decision was **a rule, not a queue**: the one agent verifies pull requests, so its work is already written down - every open one with no report on it - and a list would be the owner back in the loop. An agent with no rule is refused by name, which is where the queue arrives when a second kind of work does (`ADR-0004` point 12). A night with nothing to derive exits **`0`**: a scheduler told `1` every quiet night stops reading the log. **This is not a rung climb** - `auto_merge` stays `false`, reviewing is still reporting, and what moved is **when** a person reads a run, next morning instead of live, which `budgets.yaml`'s hours comment now says in place of *"the factory has none [unattended run]"*. **The pipeline was run on `DS-003` for the first time on 2027-01-02**, before `#226` was merged and on purpose. `features` took 95 s and reproduced every figure this file already declared - 1,260 epochs considered, 13 rejected, 1,247 kept, 149,640 rows - from the raw files rather than by quotation. `baseline` **refused**: the model compared two vocabularies for the same nineteen electrodes (`#231`), `DS-003` spelling six of them the older 10-20 way, which is six channels times five bands and the **30 of 95** figures it named missing. Thirteen tests could not see it because the synthetic fixture names its electrodes the referent's way, so its alias table is the identity. With that fixed the run completed in 18 s: **balanced accuracy over 18 participants, median 0.186, IQR [0.161, 0.212]**, against floors 0.143 and 0.144, 0.179 and **0.201**. `CA-8` holds, measured: two runs byte-identical and the result JSON differing in no key. **`ops/experiments/runs.csv` exists**, ten rows from the five runs of 2027-01-02, two each with the floor's first - `RF-1` part 3 as a mechanism. `RF-12` gained **`one_epoch`** the same day, because `RF-10`'s margin reached the screen and the result JSON and not the row, and a record that cannot reproduce the reported sentence is a record of a different run. Adding the column exposed the larger defect: `append` wrote a heading only for a fresh file, so a new column put **twenty-one values under twenty headings in silence** - measured, the runtime lands in a nameless bucket and every later column is read as its neighbour. It now **refuses a heading that is not its own**, and the ten rows are migrated and **left blank**, because a record states what it observed. **`CA-11` was accepted by the owner the same day: this is the project's first reported number**, accepted on the process holding and not on the figure being good. And because of what the figure is, `RF-10` was extended and `CA-13` added: **a reported median carries its margin over floor 2 in epochs**, never the median alone. The median clears chance by three epochs' worth and the frozen single-feature floor by **exactly half of one epoch**, ten of eighteen participants above it - so on this dataset under this protocol `RF-20`'s ninety-five figures are **not distinguishably better than the one figure frozen before any score was read**. The unit is measured from the folds (`1/70` here, and fifteen of the eighteen scores fall exactly on that grid), not written down. Below the published 0.201 is not a failure to reproduce it: that is the best of eleven models over 13 participants under another split. **The first scheduled launch failed, an hour after the schedule existed** (`#229`), and it was run by hand with `launchctl kickstart` **while a person watched**, on purpose. `launchctl getenv PATH` prints nothing - a launchd job inherits almost no `PATH` - so `gh` was not found and the deriver died with a traceback where a verdict belonged. **Latent since the orchestrator was written**: `auto_pr` shells out to `gh` too, and December's three runs were all typed at a terminal where it is always there. Now **gate 11**: the commands a run executes are on `PATH`, as an observation with no default, and the type checker duly refused both existing call sites. **A missing tool and a quiet night are opposite facts**, which is why it is a gate and not a caught exception. The gates are also asked **before** the repository is, so a refused night costs no API call. `claude` under `nvm` sits in a **version-numbered** directory, so a Node upgrade moves it - gate 11 is what makes that a named refusal instead of a silent quiet night. **Eighteen passing tests could not have found this**, because the defect is in the environment a scheduler provides and not in the code's logic. **The factory has run since 2026-12-15.** Factory work takes **no PRD**: its own track in
`workflow.md`, one issue per piece citing its ADR point. Three defects only running found:
`--max-turns` is **not a flag**, `USER` was missing from the child environment, `max_usd_per_run:
0.5` sat **below the floor**. Window `21:00-07:00`, ceilings `3.0` a run and `15` a month —
**plan allowance, not money**: no overage. The `QA & Validation Engineer` **reports and never
approves**: four boxes left to the owner, its inference marked as inference. **The guard has
refused a real agent action since 2026-12-22**, and until then never had: `#101`'s fire drill
carries `denials: 3` with its reasons — two protected paths and `git push belongs to the
orchestrator`. That older claim stood here for eight days after the ledger disproved it, so `#186`
left a test that reads the ledger rather than a sentence that remembers it. The ladder waits for
five merged agent pull requests. Six roles stay `planned`, the `EEG Data Engineer` among them.
