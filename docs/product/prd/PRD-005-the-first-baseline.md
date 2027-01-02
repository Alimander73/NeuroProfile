---
id: PRD-005
status: ready
priority: high
depends_on: [PRD-001, PRD-002, PRD-003, PRD-004]
epic: 198
---

# PRD-005 — The first baseline: the first number this repository has to defend, and the floor that is fixed before it

## 1. Problem

**`src/` computes no metric.** [`current-state.md`](../../current-state.md) says it in four words —
*Nothing is a result* — and every layer below this one was built so that the sentence could stay
true while the work went on: `PRD-001` verifies bytes, `PRD-002` cuts windows, `PRD-003` computes
149,640 band-power figures over 1,247 surviving epochs, and `PRD-004` writes them to a file with
their provenance and a document of what they may not claim. Not one of those four concludes
anything.

The machinery that would let one conclude something **already exists and has never been called**.
[`src/neuroprofile/validation.py`](../../../src/neuroprofile/validation.py) holds
`leave_one_group_out` and `grouped_k_fold`, `violations` and `assert_clean`, `normalisation_violations`
and `assert_admissible`, with `CLAIMS` for `unseen-participant`, `unseen-session` and `unseen-device`,
and [`tests/test_validation.py`](../../../tests/test_validation.py) asserts every rule in both
directions. It was written on 2026-12-13 by stories `#60` and `#63` against a hypothesis. **No
pipeline has ever built a fold with it.** It is a checker waiting for something to check.

So three things are true at once, and the third is the reason this document is written the way it
is:

- **The mark scheme is complete.** `Q-004` and `Q-005` closed on 2026-12-29: three floors, balanced
  accuracy, per-participant scores with median and interquartile range. `Q-019` closed the next day
  and qualified the third floor. [`definition-of-done.md`](../../process/definition-of-done.md) has
  a whole section — *When it touches a model or a metric* — with six boxes that have never been
  ticked by anything, because nothing in this repository has ever touched a model or a metric.
- **The input is a file.** `PRD-004` made the table invocable and digestible. Whatever models it
  reads a table, not a pipeline.
- **This repository currently has a property it will lose on the day this PRD ships, and cannot get
  back.** There is **no number here to defend**. Nothing has ever been tuned to make a figure look
  better, because no figure exists to look better. Every rule about leakage in force today has been
  kept by people and agents who had nothing to gain by breaking it.

The first score destroys that protection. From the moment one exists, every subsequent choice —
which feature, which model, which band, which participant to look at twice — is made by somebody who
knows what the last number was. What is left after that is discipline, and this repository has
measured what discipline alone is worth here: in the nine days to 2026-12-31 it found **the same
defect nine times**, always the same shape — **a property stated without the mechanism that would
keep it true**. A ceiling with no flag that applied it. A closed network with `gh` outside the
guard's pattern. Four owner checkboxes with nowhere to be ticked. `RF-10`'s floor declared in three
places and implemented in none. A state sentence that contradicted its own ledger for eight days. An
amendment one day old that the file writer had never heard of.

`Q-004` states the property. Its own closing paragraph says what the binding half is:

> It does not say **which** band-power feature floor 2 uses: that is named in the PRD that computes
> it, and the binding half of the rule is that it is named **before** any score is read, because
> choosing it afterwards is the hyperparameter-by-score leak `C-1` forbids in its own words.

**This is the PRD that computes it, and today that sentence has no mechanism.** `RF-1` below is this
document's reason for existing. *(Corrected 2027-01-01: this said `RF-6`, which is the label. `RF-1`
is the ordering requirement, and a document whose §1 points at the wrong requirement sends its first
reader to the wrong page.)*

**For whom.** The owner first: the only person who may accept a result, and the only one who can say
whether the first one is accepted as this project's first reported number. Then whoever writes the
second PRD that reports a metric, who inherits whatever this one sets as the shape. Then anybody
reproducing the work from outside, which is what the experiment record in
[`architecture/overview.md`](../../architecture/overview.md) exists for and which has no directory
yet.

### A collision of words this document keeps apart, inherited from `PRD-003`

A **difficulty band** is `DS-003`'s `difficulty_range`: seven Q-value bands, and what `Epoch.band`
holds. A **frequency band** is `delta`, `theta`, `alpha`, `beta` or `highbeta`. A **baseline** is
three unrelated things in this repository and this document means each of them only where it says
so: `Q-004`'s *floor a result must beat*; `DS-003`'s *rest block*, which is the footing
`PRD-003`'s `RF-17` divides by; and this PRD's title, which means **the first model**, the thing
later work is measured against. Neither *band* nor *baseline* is ever written here bare.

***And a third collision, added 2027-01-01 after this document was read end to end: `RF-n` itself.***
This PRD inherits `PRD-003`'s layer and cites its requirements constantly, and **four of its numbers
mean different things in the two documents** — `RF-2`, `RF-15`, `RF-16` and `RF-17` are the split,
the digest, the refusals and the network rule *here*, and the frequency bands, the spectrum
parameters, the 95 figures and the log-ratio *there*. **The rule, in force from here on: a bare
`RF-n` in this document is this document's, and `PRD-003`'s is written `PRD-003`'s `RF-n`.** §4's
requirements and this section are spelled that way; §8 keeps the wording each question was asked in,
so a bare number there that plainly means the feature layer's is resolved by this rule and not by a
rewrite of the record. The collision was live for a day in `RF-1` and `RF-20`, where it pointed a
reader at the wrong requirement of this very document.

### Seven classes, and why that sentence is in the Problem section

**`DS-003` is a seven-class problem.** Its name says eight and the project's own founding
specification says eight, and both are wrong in the same way: the eighth *level* is the rest block,
and `Q-011` — **closed by the owner on 2026-12-11** — decided that the rest block is **not a class**.
It is the normalisation reference, which is `Q-012`, and it is not a value of `difficulty_range` in
any of the 18 events files; that was measured, not assumed.

This is restated here, in the Problem section rather than buried in a requirement, because it is the
**one** inherited fact most likely to be re-broken by whoever picks this PRD up. The trap has already
been named twice in this repository — once in the docstring of
[`events.py`](../../../src/neuroprofile/data/events.py), which says a pipeline reading "8 levels"
*"will quietly train on baseline-versus-task while reporting an eight-class difficulty result"*, and
once by `Q-011` itself, which gives the consequence that matters here: **an eight-class result would
be inflated by one easy class and not comparable with 0.269, which is a seven-class figure.**

So a reader who arrives at this PRD believing the label has eight values will build a model that
clears the third floor by adding an easy class to the problem. Every number in this document —
chance at 14.29 %, the majority class at 14.43 %, ~~the 0.269~~ — is arithmetic over **seven**.
*(Struck 2027-01-01: the 0.269 is arithmetic over five label spaces and four modalities, which is
what the qualification below found. The first two figures are unaffected and are this repository's
own arithmetic over the surviving counts.)*

> ***Qualified 2027-01-01, and the last clause of the paragraph above is where it bites.*** **The
> claim that the 0.269 is a seven-class figure is this repository's, and its own datasheet says
> something else.** `Q-011`, closed 2026-12-11, states it in those words. `DS-003`'s datasheet,
> written 2026-12-08 from the publication itself, captions the table the figure comes from:
> *"Mean best-balanced accuracy, **averaged across five class scenarios**, 6 s windows"*, and the
> paper's own caution speaks of *"the 60 scenario–dataset–protocol cells"* and of Bonferroni
> survivors concentrated in *"the lower-cardinality scenarios"*.
>
> *Observation:* two documents in force characterise the same number differently, and the one
> carrying the scenario qualifier is the one that was read from the publication. *Inference, and
> only that:* a figure averaged across five class scenarios is **not** a single seven-class figure,
> so at most one of the two characterisations can stand. *Unknown, and not recorded anywhere here:*
> **what the five scenarios are.** The phrase occurs exactly once in this whole documentation, in
> that caption. The publication was read in full on 2026-12-08 and the scenario table was not
> carried across.
>
> **What this does not do.** It does **not** withdraw the third floor, **not** reopen `Q-004` or
> `Q-011`, and **not** change the label, which `Q-011` settled on grounds that have nothing to do
> with this — the rest block is not a value of `difficulty_range`, measured in all 18 events files.
> **Seven classes is unaffected.** What it does is remove the *comparability* argument from the
> sentence above and from §8 `A`, which leaned on it: if the 0.269 is a scenario average, our
> seven-class figure was never like-for-like with it either.
>
> **Whose it is.** Resolving it is the owner's, because the third floor is `Q-004`'s and `Q-004` is
> his. What an agent may do is what is done here: state the discrepancy, name what would settle it —
> the publication's scenario table, read first-hand and recorded with its digest, as `stage2`,
> `stage4` and `stage5` were — and not resolve it. §8 `A` carries the same note, because that is the
> decision it reaches.
>
> ***Settled the same day, and the datasheet was right.*** The scenario table was read — §8 `A`
> carries it in full, with the fetch and the digest. The 0.269 is a mean across **five label spaces
> of 8, 7, 7, 4 and 3 classes** and across **four modalities**, each cell the best of eleven models.
> **`Q-011`'s sentence is wrong on this point**, and so is its other half — *the reference pipeline
> does not create such a class either* — because **every one of the five scenarios carries
> `baseline` as a class**. What `Q-011` measured stands: no **events file** has `baseline` in
> `difficulty_range`, in any of the 18. The pipeline constructs the class; the files do not hold it,
> and this repository inferred from the second to the first.
>
> **Seven classes is still unaffected**, which is why this qualification sits beside that claim and
> not against it: `Q-011` decided the label on the measurement, and the measurement is the half that
> held. What falls is only the comparability sentence — and it falls for both options, since **no
> scenario matches seven Q-value bands without baseline**.

## 2. Outcome

A person with this repository, the manifest, the data on disk and `PRD-004`'s table can type **one
command** and read **the first result this project has ever produced**: eighteen per-participant
balanced accuracies under leave-one-participant-out, their median and their interquartile range,
with all three of `Q-004`'s floors beside them, each carrying the split it was obtained under.

And **the second floor was fixed, in public, before the first score existed** — not as a claim in
prose, but as an ordering a test reads off the repository's own history and refuses.

The owner can tell whether this happened by running the command, reading the four figures and the
eighteen scores, and deciding whether he accepts it. That decision is `CA-11`, and nobody else can
take it.

**What it is not.** Not a validated model: [`vision.md`](../vision.md) principle 1 says high accuracy
on a single dataset does not validate anything, and this is one dataset. Not a measurement of
workload: the label is nominal item difficulty. Not a model anybody chose — the estimator and every
one of its hyperparameters are fixed before the first fit, and whatever is chosen **by looking at
scores** belongs to a later PRD because `C-1` calls it leakage.

## 3. Out of scope

Stated so that nobody builds it by inference.

- **Model selection of any kind.** No grid, no sweep, no "we also tried". `C-1`'s own words count
  *any hyperparameter chosen by looking at scores* as leakage, and doing it honestly needs nested
  folds — an inner split inside each of the eighteen, with its own cost and its own reporting rule.
  That is a PRD, and `Q-005`'s closure already said the shape of hyperparameter selection belongs to
  it rather than to the question. **§8 E is where this exclusion was put to the owner**, because
  drawing the line here rather than somewhere else is his.

  > ***Amended 2027-01-01, option E3, and the exclusion narrows rather than lifts.*** **No selection
  > runs here** — that part is unchanged and is what this bullet excludes. What is no longer excluded
  > is **the shape**: `Q-005` sent that question to *"the PRD that first fits a model"*, which is this
  > one, so `RF-21` answers it and `CA-12` tests it against a stub that selects. **Answering the
  > question and running the thing are two different things**, and E1 — the recommendation this
  > document carried — would have deferred a question assigned here rather than declared it out of
  > scope.
- **A second metric.** `Q-005` chose balanced accuracy and recorded its option **C** — an ordered-
  label error in difficulty-band units — as *"not chosen now and not rejected on its merits"*. It
  stays waiting. Adding it here would mean two headline figures on the first result, which is the
  temptation [`workflow.md`](../../process/workflow.md)'s *experiments are not stories* exists for.
- **`C-2` and `C-3`.** `DS-003` has **no session level at all** in its 18 participants, measured
  2026-12-13, so nothing can run under `C-2` here; `C-3` needs a second device and a second dataset.
  **This PRD produces a `C-1` number and claims `C-1`.** That `Q-016` is open costs it nothing, and
  §7 says why in full.
- **A second dataset.** `DS-003` alone, as every PRD before this one. `DS-004` gates COG-BCI and
  `Q-008` is open.
- **Reading ECG or pupillometry.** `Q-004`'s option **D** — a pupillometry floor, the sharpest
  baseline available, answering *is the EEG needed at all* — was weighed and is **a future PRD and
  not a permission**, in that closure's own words. Those bytes stay on disk and unread.
- **Re-extracting features.** The input is the table `neuroprofile features` wrote, read after its
  digest matches (`RF-15`). A second extraction path is a second answer waiting to disagree with the
  first.
- **Changing `signal/` or `data/`.** Those layers are consumed. If a requirement here appears to need
  a change there, `workflow.md` says to report it in the pull request, as `PRD-004` did with `#155`.
- **Versioning the result.** `ADR-0003` line 93 keeps derived artifacts out of Git until a superseding
  ADR says otherwise, and `PRD-004` §8 left that open. The experiment-record **row** is versioned;
  the scores file is not.
- **A web interface.** `web/` stays empty.

### What this PRD does not claim, stated as claims so they can be checked

Three sentences, each of which a reviewer may hold this PRD's output against:

1. **Nothing here is evidence about experienced cognitive load.** The construct `Q-002` chose is
   cognitive load relative to the individual's own capacity; this pipeline's label is `DS-003`'s
   `difficulty_range`, **nominal item difficulty**, a property of the question computed before any
   participant saw it. *A result on one label is never reported as evidence about another.* The
   dataset's own publication says the same in its authors' words, and `RF-13` carries it onto every
   file this PRD writes.
2. **Nothing here is evidence about `C-2` or `C-3`.** A `C-1` score says the model works on a person
   it has never seen. It says nothing about that person on another day or on other hardware, and on
   `DS-003` neither of those questions is even askable.
3. **No comparison with floor 3 is reported without `Q-019`** — the figure being **0.201** since
   `Q-004`'s amendment of 2027-01-01, never the 0.269. The referent's pipeline targets
   `ds007262` **v1.0.6**, whose EEG the dataset's own `CHANGES` records as *inadvertently scaled by
   10⁶ and not true microvolts*; this project holds **v1.1.0**, verified by `sha256` against the
   dataset's annex keys. The floor stands and is cited with that question, every time (`RF-8`).

## 4. Functional requirements

### The ordering that cannot be recovered once it is lost

- **RF-1 — The frozen-feature floor is computed, committed and merged before the model produces its
  first score, and the ordering is a check and not a plan.** This is the requirement this PRD exists
  to carry, and it is written first because every other requirement here can be satisfied in any
  order and this one cannot be satisfied at all once it has been missed.

  `Q-004`'s floor 2 is *a single band-power feature, **named and frozen before any score is read**,
  fitted and evaluated under the same `C-1` split as the result it is a floor for.* A floor chosen
  afterwards is a floor chosen knowing what it competes against, which is `C-1`'s own definition of
  leakage applied to the one number whose job is to make the result interpretable. **It is also
  undetectable from the artefact**: a floor of 0.18 looks exactly the same whether it was named in
  advance or picked from four candidates after the model scored 0.24.

  The mechanism is three parts, each doing a different job, and what it does **not** do is stated
  with it because a property stated without its mechanism is the defect this repository found nine
  times in nine days:

  1. **The declaration is a frozen constant, not an argument.** The band, the scope and the channel
     or region the floor uses live in one constant in the repository, in the shape `PRD-003`'s
     `RF-5` gave the attenuation and its `RF-15` gave the spectrum parameters: *not an argument any
     caller passes*. A floor feature that can be passed in is a floor feature that can be chosen at
     run time, after a score.

     **The value that constant carries was fixed on 2027-01-01, by the owner, answering §8 D with
     option D1: `theta` at `Fz`, as `PRD-003`'s `RF-17` `log10(power / footing)`** against that
     participant's own fixation window — one of the 95 per-channel figures `PRD-003`'s `RF-16`
     already emits, so no extraction path is added. It was answered on the day it was asked, **before any model module exists and
     before any score has been computed by anything**, which is the condition `Q-004` attaches to
     this floor and the only one that cannot be satisfied retrospectively. The constant itself is
     code and therefore a story — `workflow.md`: *the decision commit precedes the implementation
     commit* — and this is the decision commit.
  2. **A test reads the repository's own history and refuses the wrong order.** The commit that adds
     that constant must be an **ancestor** of the commit that adds the module which fits a model, and
     the test fails if it is not. This is checkable because
     [`ADR-0001`](../../architecture/adr/0001-branching-and-commit-conventions.md) already chose the
     merge method that makes it checkable — *the merge method is the merge commit, which is what
     preserves the decision commit before the implementation commit*. The history is the record, and
     the test reads the record rather than trusting a sentence about it. It skips where `git` is
     absent, as `test_docs_contract.py` already does for the tracked-data rule, and it is seen to fail
     against a constructed repository with the two commits the wrong way round (`CA-3`).
  3. **The floor's row precedes the model's row in the experiment record.** `RF-12` creates
     `ops/experiments/`; the floor's row is the first row in it for `DS-003` under `C-1`, it names
     the commit of part 1, and a model row that sorts before it is refused.

  **What this does not do, and it is the honest half.** None of the three can prove that nobody ran
  a model locally, looked at a score, and only then committed the floor first. **Ordering in the
  record is not ordering in anybody's head**, and no mechanism available to this repository can
  reach the second one. What the three parts buy is this: choosing the floor retrospectively stops
  being a thing a person can do by accident or by convenience, and becomes a thing that requires
  rewriting a merged history — visible, deliberate, and refused by CI if attempted on `main`. That
  is strictly less than the property `Q-004` states, it is strictly more than prose, and the gap is
  named here rather than left for a reader to discover.

### The split, and the machinery that has been waiting for it

- **RF-2 — The split is leave-one-participant-out, built by `validation.py` and not reimplemented.**
  `leave_one_group_out(epochs, claim="unseen-participant")`, eighteen folds, one per participant.
  `C-1`'s protocol prescribes leave-one-participant-out *at or below about twenty participants, where
  a single split is a lottery*, and `DS-003` has 18.
- **RF-3 — Every fold is judged before anything is fitted on it.** `assert_clean(train, test,
  claim="unseen-participant")` on each of the eighteen, and `assert_admissible` on the normalisation
  declaration the features carry. The checker and the splitter are deliberately independent
  (`validation-protocol.md`, *The part that makes it real*), and this PRD is the first caller that
  crosses them on real folds. **Calling the splitter is not a substitute for calling the checker**:
  a bug in the splitter that the checker would catch is exactly what the two-sided design exists for.
- **RF-4 — Everything fitted is fitted inside the fold.** Standardisation and anything else an
  estimator needs is fitted on the training side of that fold alone. `C-1` names this in its own
  words: *normalisers, ICA decompositions, channel-rejection decisions, feature scalers and any
  hyperparameter chosen by looking at scores all count. Fitting a scaler on the whole dataset leaks
  without a single epoch crossing over.*
- **RF-5 — No value this pipeline uses is chosen by looking at a score.** Every hyperparameter is a
  constant in the repository, **written out rather than inherited from a library's default**, for
  `RF-15` of `PRD-003`'s reason: *a value that holds because a library's default has not changed is
  not a value this repository can report.* An estimator with no hyperparameters does not satisfy
  this by having nothing to state; it satisfies it by stating the solver's values too.
- **RF-6 — The label is `DS-003`'s seven Q-value bands, and the rest block is not a class.**
  `Q-011`, closed 2026-12-11. A pipeline that emits eight classes is refused with the reason, not
  reported with a caveat.

  ***Confirmed 2027-01-01 by the owner's answer to §8 `A`, option A1, which makes this requirement a
  decision rather than an inheritance.*** Two classes were available to it and neither was taken: the
  eight of `all_bins`, which `Q-011` measured out, and a reduction onto one of the referent's two
  published boundaries. **The reason is measured and not argued.** *(Arithmetic over the referent's
  own five 6 s figures and the chance level of each label space, not a measurement of anything here.)*
  0.230, 0.238, 0.247, 0.399 and 0.505 across 8, 7, 7, 4 and 3 classes are **1.84×, 1.67×, 1.73×,
  1.60× and 1.52×** their own chance levels: **collapsing the label space roughly doubles the headline
  figure and leaves the distance above chance no better.** A reduction buys appearance and not
  discrimination, and `Q-004`'s floor 1 is the floor that would have exposed it, chance moving from
  14.29 % to 33 % with the cut.

  **What A1 costs, written here because `B` and `C` made it exact.** Seven classes over `RF-20`'s 95
  features is 7 × 95 + 7 = **672 parameters** fitted on **~1,178** training rows per fold — *(the
  1,247 survivors less one participant's share; per-participant counts are not uniform and are not
  read here)* — which is **0.57 parameters per row**, against 288 and 0.24 at three classes. `RF-19`'s
  `C=1.0` is frozen blind and `RF-20` states that nothing may be tuned to compensate. On the test side
  each participant contributes about ten epochs per class, so each of the seven recalls rests on
  roughly a decade of epochs. **If the result lands near chance, that is this requirement's doing**,
  and it is accepted as the price of a first figure that is honest rather than good.

### The floors, which are not optional and are not a footnote

- **RF-7 — Every reported score carries all three of `Q-004`'s floors, each with the split it was
  obtained under.** Chance and the majority class of the evaluated set; the frozen single-feature
  floor of `RF-1`, fitted and evaluated under the **same** eighteen folds; and the published
  group-holdout figure — **0.201** since the owner amended `Q-004` on 2027-01-01, EEG alone, a
  seven-class scenario carrying a `baseline` class, best of eleven models, 13 of 18 participants, and
  **never the 0.269**. A result that carries fewer than three is not written (`CA-4`).
- **RF-8 — The third floor is never written without `Q-019`.** Not as a bare number, not as a
  number with a protocol alone: with the question, which carries both the referent's unit heuristic
  and the dataset-version correction. `Q-004`'s qualification says *whoever cites the floor cites
  `Q-019` with it*, and here that is a string in a file and a test that fails without it (`CA-5`).

  ***Qualified 2027-01-01 by the reading in §8 `A`, and the qualification is not this PRD's to
  resolve.*** The figure **0.269** is a mean across **five label spaces** — 8, 7, 7, 4 and 3 classes,
  each including a `baseline` class — and across **four modalities**, two of which this project does
  not read; *(arithmetic)* the group-holdout column's four values average to 0.26875. Each cell in it
  is the **best of eleven models** with per-fold inner selection, on **13** EEG participants and
  **153** features. **No scenario matches this PRD's label**, so the figure has no
  single-cardinality counterpart here. The EEG-only per-cell numbers at the nearest cardinalities are
  **0.201** (seven classes) and **0.170** (eight).

  **What this requirement therefore demands, unchanged in form**: whatever figure `Q-004` names is
  written with its protocol *and* `Q-019`.

  ***Answered 2027-01-01: the owner amended `Q-004` to the per-cell `0.201`***, from the three
  candidates put to him — 0.269, EEG-only 0.277, or this. So the subject of this requirement is
  **0.201**, and *"cited with its protocol"* now means a specific sentence: **EEG alone, group-holdout
  (leave-two-participants-out × 5), a seven-class scenario that includes a `baseline` class with one
  difficulty band dropped, the best of eleven models with per-fold inner selection, 13 of the 18
  participants, 153 features, 6 s windows** — read from two cells that agree, `omit_easiest`
  (logistic regression) and `omit_hardest` (random forest) — and `Q-019` with it, unchanged, since
  it is the same run on the same release.

  **Two costs travel with the floor and are written into it.** `0.201` is a **maximum over eleven
  models** and `RF-19` fits **one**, frozen; and **no scenario matches seven Q-value bands without a
  baseline class**, which is what `Q-011` leaves this pipeline with. **The floor is the nearest
  honest number, not an equivalent one**, and a result that clears it has not matched the referent.
- **RF-9 — Floor 1 is reported even though it says almost nothing here, and the reason travels with
  it.** On the surviving set chance is **14.29 %** and the majority class **14.43 %** — `Q-004`'s
  arithmetic over `[177, 178, 178, 178, 178, 178, 180]`, labelled there as arithmetic and not as
  measurement. They are 0.14 points apart because `Q-007`'s rejection is nearly uniform. Floor 1
  catches a pipeline that is **broken**, not one that is **empty**, and a reader who is not told that
  will read clearing it as an achievement.

### What is reported, and in what shape

- **RF-10 — Balanced accuracy, as eighteen per-participant scores with their median and their
  interquartile range.** `Q-005`, closed 2026-12-29. **Never a bare mean, never a mean with a
  symmetric interval**, and the eighteen scores stay in the output as the evidence rather than being
  summarised away. Where a single interval is wanted it is a **percentile bootstrap over
  participants**, with its seed in the row `RF-12` writes.

  ***Extended 2027-01-02 by the owner, on reading the first real run.*** The sentence also carries
  **the median's distance from `RF-1`'s floor, in epochs** — the margin divided by the finest change
  a single epoch can make to one participant's balanced accuracy. That unit is **measured from the
  folds** and is not a constant: it is `1 / max(epochs held out)`, which on `DS-003` is
  `1/70 = 0.0143`, and **fifteen of the eighteen scores fall exactly on that grid** (the three that
  do not are the folds whose held-out classes are uneven). The first run cleared floor 2 by
  **0.007143, which is exactly 0.50 of one epoch**, with ten of eighteen participants above it.
  *(Measured against the floor's stored `0.178571` and not against the `0.179` the line prints: a
  margin computed from a rounded floor read 0.47, and this document carries the measured one.)* Stating the
  median and its range alone would have been *technically true and practically false*, which is
  what `CLAUDE.md` means by **an inference is not a measurement** — so the margin travels in the
  sentence and is not left for a reader to derive. Floor 2 and not the others because floor 2 is
  the one that asks whether the 95 figures beat the one figure frozen before any score was read;
  chance is cleared by three epochs and floor 3 is under another protocol.
- **RF-11 — Every caveat the features carry reaches the result.** The figures this PRD consumes
  already carry `PRD-003`'s `RF-13` caveats and the attenuation of each frequency band, because
  `provenance.py` refuses to publish a table that cannot state them. A metric computed on them
  inherits them: the proportion rejected **per difficulty band**, zero as zero, each criterion
  counted apart — which `validation-protocol.md` requires of *a metric computed on a set that
  anything was rejected from* — and the sentence that no result on `delta` or `highbeta` is evidence
  about the brain on this signal.
- **RF-12 — Every run appends a row to `ops/experiments/`.** The directory does not exist;
  [`architecture/overview.md`](../../architecture/overview.md) says it *"is created by the task that
  runs the first experiment"*, and this is that task. At least: the dataset manifest and version, the
  split definition, the random seed, the pipeline commit, the metrics and the runtime. **A result
  that is not in that record does not exist for the purposes of this project**, and
  `definition-of-done.md` carries the same sentence as a box.

  ***Extended 2027-01-02, on the owner's say-so, after the record had ten rows.*** The row also
  carries **`one_epoch`**, the unit `RF-10`'s margin is reported in. Without it the sentence
  `RF-10` now requires cannot be rebuilt from the record: floor 2's figure **is** recoverable by
  pairing a run's two rows, the floor's being the first, but the unit is not, because the row
  carries `participants` and not how many epochs were held out. A record that cannot reproduce the
  reported sentence is a record of a different run.

  **And the record refuses a header that is not its own.** `append` wrote the header only when the
  file did not exist, so adding a column would have put twenty-one values under a twenty-column
  heading **and said nothing** — the one failure mode this record exists to prevent, since every
  later reading would be shifted. The ten rows written on 2027-01-02 are **migrated in the same
  change and left blank in the new column**: the unit was not recorded for those runs, and writing
  it in afterwards from what we happen to know would be the record stating something it did not
  observe.
- **RF-13 — What the result may not claim travels with the result.** The three sentences of §3, in
  the file beside the scores, in the shape `PRD-004`'s `RF-6` established: the two are written
  together or neither is written.
- **RF-14 — Per participant, the output says whether that participant's features were normalised or
  on `RF-10`'s floor.** `PRD-003`'s `RF-10` makes *no per-participant normalisation at all* reachable
  and named, for a participant whose reference window fails `Q-017`'s criterion. **On `DS-003` no
  participant falls to it** — measured: the worst footing carries 1.053 % dropped against a 2.3 %
  limit and the loudest is 50.57 µV against 100. The column is written anyway, because a property
  that is only true of today's dataset and is not stated becomes a surprise on the next one.

### What it refuses

- **RF-15 — The input is `PRD-004`'s table, and it is read only after its digest matches.** The
  `sha256` that command writes beside the table is verified first, in `ADR-0003` point 4's shape: *a
  mismatch is an error, never a warning*. No second extraction path exists.
- **RF-16 — It refuses, with the reason, rather than producing a plausible number.** A fold the
  checker faults, a row that cannot state a provenance field, a digest that does not match, an
  eighth class, a fold with an empty side — each is a `RefusalError` from
  [`refusal.py`](../../../src/neuroprofile/refusal.py): a sentence naming the problem and exit `2`.
  `validation.py` already raises on degenerate input *because each of those otherwise produces a
  figure that looks like a result*; this layer does not soften that into a warning.
- **RF-17 — The command does not reach the network.** `NETWORK_ALLOWED` in
  `tests/test_layer_boundaries.py` keeps naming the acquisition command alone.
- **RF-18 — The same inputs produce the same scores.** The seed is stated and recorded, every
  ordering the pipeline chooses is stated rather than incidental, and two runs over the same table
  give byte-identical outputs.

### The estimator

- **RF-19 — The estimator is multinomial logistic regression, with every value written out rather
  than inherited.** Added 2027-01-01 by the owner's answer to §8 B, option **B1**. The pipeline is
  **two steps and no more**: a standardiser fitted inside the fold, then the classifier. The same
  two steps, with the same values, fit `RF-1`'s floor on its **one** feature — so the difference
  between the floor and the result is the feature set and never the machinery.

  **The values, named here and not left to `scikit-learn`:** `StandardScaler(with_mean=True,
  with_std=True)`; `LogisticRegression` with `penalty="l2"`, **`C=1.0`**, `solver="lbfgs"`,
  `tol=1e-4`, `fit_intercept=True`, `class_weight=None` and **`max_iter=1000`**.

  > ***Amended 2027-01-01 by the owner, story `#202`: two of those values no longer exist.***
  > `scikit-learn` **1.10** removed `penalty` outright and deprecated `C` (removed in 1.14). The
  > values above are kept as written because this repository corrects by amendment and not by
  > edit; **what the code uses is the list below**, which is the same estimator under the names the
  > library now has:
  >
  > `StandardScaler(with_mean=True, with_std=True)`; `LogisticRegression` with **`alpha=1.0`**,
  > **`l1_ratio=0.0`**, `solver="lbfgs"`, `tol=1e-4`, `fit_intercept=True`, `class_weight=None` and
  > **`max_iter=1000`**. Nine values, not eight.
  >
  > **`alpha=1.0` is `C=1.0`, and `l1_ratio=0.0` is `penalty="l2"`.** The library documents
  > `alpha = 1/C`; this repository does not report a documented claim as a measured one, so it was
  > measured, on 2027-01-01 with `scikit-learn` 1.10.0 on `x86_64-apple-darwin`, over a
  > 140 x 20 matrix with seven classes:
  >
  > ```
  > uv run python -c "import numpy as np; from sklearn.linear_model import LogisticRegression; \
  >   rng = np.random.default_rng(7); x = rng.normal(size=(140, 20)); \
  >   y = rng.choice(list('abcdefg'), 140); \
  >   a = LogisticRegression(C=1.0, solver='lbfgs', tol=1e-4, fit_intercept=True, \
  >       class_weight=None, max_iter=1000).fit(x, y); \
  >   b = LogisticRegression(alpha=1.0, l1_ratio=0.0, solver='lbfgs', tol=1e-4, \
  >       fit_intercept=True, class_weight=None, max_iter=1000).fit(x, y); \
  >   print(np.abs(a.coef_ - b.coef_).max(), np.abs(a.intercept_ - b.intercept_).max())"
  > 0.0 0.0
  > ```
  >
  > Coefficients, intercepts and predictions identical. **That is a measurement on one version and
  > one machine and not a proof**, which is why the command is here: a later version that moves
  > either value has to be seen to move it.
  >
  > *Why amend rather than pin `scikit-learn<1.10`.* `C` leaves in 1.14 regardless, so the pin
  > defers this decision rather than settling it, and freezes the estimator's line meanwhile. The
  > deciding argument is this requirement's own: it already refuses to pass **`multi_class`**
  > because the library is removing it, and asserts the behaviour over the fitted object instead.
  > `penalty` is in exactly that position today, and the same reasoning answers it the same way.
  >
  > *What the amendment strengthens.* In 1.10 `solver` defaults to `"auto"` and `max_iter` to
  > `100`. Two values that were *a default written out* are now **departures** from what the
  > library would do unaided - so the premise of this requirement, *a value that holds because a
  > library's default has not changed is not a value this repository can report*, is better served
  > after the amendment than before it.

  **Four of those are decisions and not transcriptions of a default**, and each is stated with its
  reason because a value that enters every number this project reports should not have to be
  inferred:

  - **`C=1.0` is `scikit-learn`'s default written out as our own choice**, and that is said plainly
    rather than dressed up: it is a value picked **with no evidence behind it**, because `C-1`
    forbids picking it with evidence — any value chosen by looking at a score is leakage. Writing it
    down is what makes it a decision that can be overturned in a later PRD instead of an accident
    that travels.
  - **`max_iter=1000`, against the default 100.** A `lbfgs` fit that stops at its iteration cap
    emits a `ConvergenceWarning` and returns coefficients anyway: **a figure produced by an
    optimiser that gave up, reported as a figure**. This repository refuses rather than warns
    (`RF-16`), so the cap is raised and a fit that still fails to converge is a refusal.
  - **`class_weight=None`.** `DS-003`'s design is balanced — 180 trials per difficulty band — and
    `Q-007` rejects nearly uniformly, leaving `[177, 178, 178, 178, 178, 178, 180]`. Re-weighting
    classes that are already balanced, under a metric that already corrects for imbalance, is two
    corrections for one problem.
  - **The standardiser is ours and not the referent's.** Its stack clips at quantiles and centres
    with a `RobustScaler`; B3 was not taken, so neither is its preprocessing, and substituting one
    step of it would be the invisible partial resemblance §8 B rejects.

  **Multinomial is asserted and not requested.** `scikit-learn` has deprecated the `multi_class`
  argument and is removing it; passing it would be naming a parameter the library is taking away,
  which is how an inherited value comes back through the door `RF-15` of `PRD-003` closed. The
  requirement is therefore on the **behaviour** — one softmax over the seven classes, not seven
  one-against-rest fits — and `CA-2` asserts it over the fitted object rather than over the call.

  **The resolved version is recorded, not the intention.** `PRD-003`'s `RF-15` argument applies
  unchanged: the referent inherits seven `scipy` defaults against an unpinned floor, and this repository decided
  that a value holding because a library has not changed is not a value it can report. The
  `scikit-learn` version these values resolved against goes in the row `RF-12` writes, beside the
  pipeline commit.

  **What this does not decide**: the feature set, which is §8 `C`. `RF-19` holds whether the model
  sees 95 figures or 25. *(Answered the same day: `RF-20`.)*

- **RF-20 — The model sees `PRD-003`'s 95 per-channel figures and no region figure.** Added
  2027-01-01 by the owner's answer to §8 `C`, option **C1**. Nineteen channels × `PRD-003`'s `RF-2`
  five frequency bands, each as its `RF-17` `log10(power / footing)`.

  > ***Corrected 2027-01-01: the `RF-n` here and in `RF-1` that mean `PRD-003`'s now say so.*** Four
  > numbers collide between the two documents — here `RF-16` is *what it refuses*, `RF-2` *the split*,
  > `RF-17` *no network*, `RF-15` *the digest* — so a bare reference resolved to the wrong requirement
  > of this document, in the one document that opens with a section on keeping colliding words apart.
  > **The rule is now stated in §1** and covers the rest, §8's record included; the referents are
  > unchanged and only their spelling is. **The 25 region figures are read from
  the table and dropped**, named in the row `RF-12` writes so that *which of the 120 columns reached
  the model* is a recorded fact and not a thing to re-derive from the code.

  **Why the channels and not the regions.** `PRD-003`'s `RF-16` chose per channel as the primary
  object and left the topographic claim *"to whatever consumes it"*; this PRD is what consumes it, and
  a baseline that averages 19 channels into 5 makes that claim in the layer that reports, where
  nothing downstream can undo it. The regions stay **derivable** — they are in the table, and that
  requirement's derivation is exact — so a later PRD that wants them has not been shut out of anything.

  **What is not claimed.** That 95 is better than 25 or than 120. **Nothing here was measured**, no
  score exists, and the three feature sets have never been compared on this data — comparing them
  would be selection by score, which `C-1` forbids and §3 excludes. This is a choice of object, taken
  before any evidence could exist, and the reason it is not evidence-based is that evidence-based is
  precisely what it may not be.

  **`RF-19`'s `C=1.0` is frozen blind**, so the count 95 fixes the effective strength of the L2
  penalty and nothing may be tuned to compensate. That cost is this requirement's, and a later PRD
  that changes the feature set changes the regularisation with it.

  **The floor lives inside this set.** `RF-1`'s floor is `theta` at `Fz`, one of these 95, so the
  floor and the result are figures of the same kind over the same object — which `D` could not have
  guaranteed, having been answered first and blind.

- **RF-21 — The shape of hyperparameter selection is written here, and nothing in this PRD selects
  anything.** Added 2027-01-01 by the owner's answer to §8 E, option **E3**. `Q-005`'s closure sent
  this question here in its own words — *whether the selection is a nested cross-validation or
  something else belongs to the PRD that first fits a model* — and this is that PRD. **Answering it
  and executing it are two different things**: this requirement answers it, and §3 still excludes the
  execution.

  **The shape, in four clauses, each of which is a consequence of something already in force and not
  a preference:**

  1. **Selection happens inside a fold, never across folds.** A value is chosen using only the
     training side of the fold it is then evaluated in. Pooling scores across the eighteen folds to
     pick one value for all of them is the *hyperparameter chosen by looking at scores* that `C-1`
     names as leakage, and it is leakage whether or not the inner split is honest.
  2. **The inner split is over participants, like the outer one.** `C-1`'s claim is the unseen
     participant; an inner split that puts a participant's epochs on both of its sides reintroduces
     inside the fold exactly what the outer split exists to prevent. With seventeen training
     participants per fold, the inner split is a grouped one over those seventeen and nothing else.
  3. **Whatever selection the result gets, `RF-1`'s floor gets the same.** `RF-19` states that the
     same two steps with the same values fit the floor on its one feature, *so that the difference
     between the floor and the result is the feature set and never the machinery*. A tuned result
     against an untuned floor makes that sentence false and inflates the result against its own
     floor. **This is the clause that is not obvious**, and it exists only because `B` was answered
     before `E`.
  4. **What was selected is reported, per fold.** A selected value is not a constant and the record
     may not present it as one: `RF-12`'s row carries the value chosen in each fold, so eighteen
     different values read as eighteen and not as one.

  **What this requirement does not do**: it selects nothing, it names no grid and no candidate value,
  and it does not revoke `RF-19`'s `C=1.0`, which stays frozen for this PRD's single baseline. **It
  is a rule for the PRD that first selects, written before that PRD exists.**

  **Its own risk, stated rather than omitted.** A rule written before anything has been fitted can be
  a rule decided ahead of the evidence, which is the defect that kept `Q-014` asleep for eleven days.
  The defence is not that this rule is obviously right: it is that **none of its four clauses is new**
  — three restate `C-1` and `RF-19` in the place where selection would break them, and the fourth is
  `RF-12`'s own rule applied to a value that does not exist yet. A later PRD that finds a clause
  wrong **amends this requirement**, visibly, rather than writing a fresh one around it.

## 5. Non-functional requirements

- **RNF-1 — Windows and macOS.** `pathlib` throughout, no shell, no path built by concatenation, no
  module asking which operating system it is on (`ADR-0002`).
- **RNF-2 — The model layer touches no files.** Only `src/neuroprofile/data/` reads or writes, which
  `definition-of-done.md` requires and `tests/test_layer_boundaries.py` asserts. Reading the table is
  `data/`'s job; `models/` receives rows.
- **RNF-3 — `mypy` strict, no per-file exceptions.**
- **RNF-4 — The suite runs with `data/raw/` absent and with no network**, on the synthetic
  participant `conftest.py` builds. A figure computed on it is a figure about a sine, and no test
  asserts a score's value.
- **RNF-5 — One new dependency, declared by the piece that first needs it.** `scikit-learn` is already named
  in [`architecture/overview.md`](../../architecture/overview.md)'s stack table from the
  specification, and `PRD-003`'s `RF-18` set the precedent for how it arrives: declared with its
  reason in the pull request, called from one place. **PyTorch is not added.**
- **RNF-6 — `ADR-0006`'s boundary holds.** MNE gains no third call site. This layer reads a CSV.
- **RNF-7 — The run is allowed to be slow.** Eighteen folds of a small model over 1,247 rows is not
  where this project's minutes go, and no requirement trades a guarantee for speed.

## 6. Acceptance criteria

The last two are the owner's and cannot be satisfied by an agent. Each criterion below must have at
least one automated test that has been **seen to fail**.

> ***`CA-12` is listed out of numeric order, deliberately, corrected 2027-01-01.*** It was added late
> and first landed between `CA-10` and `CA-11`, which made the sentence above false — the last two
> were then `CA-12` and `CA-11`, and `CA-12` is not the owner's. **The owner-only pair stays last**,
> so the reading order is `CA-1`…`CA-9`, `CA-12`, then `CA-10` and `CA-11`. Renumbering was not done:
> a criterion's number is cited from outside this document.

- **CA-1 — A split that puts one participant's epochs on both sides fails a test.**
  `definition-of-done.md` asks for exactly this under *When it touches a model or a metric*, and it
  is asserted here over folds this pipeline actually builds, not over a fixture.
- **CA-2 — A hyperparameter that can be passed in by a caller fails a test.** Every value the
  estimator is constructed with is read from one constant, and a test demonstrates that no public
  path accepts another. **Extended 2027-01-01 with `RF-19`**: each of its eight values is asserted
  **off the fitted object**, the multinomial behaviour included — one softmax over seven classes,
  not seven one-against-rest fits — so that a default moving underneath this repository fails a test
  instead of moving a published number. A fit that does not converge is a refusal and is asserted as
  one.
- **CA-3 — The ordering of `RF-1` is asserted against the repository's history, and the check is seen
  to fail.** A constructed repository with the model module committed before the frozen-feature
  constant is refused; one with them in the correct order is accepted. A checker that refuses
  everything, or accepts everything, is not a check — both directions are asserted, as
  `test_validation.py` does for every leakage rule.
- **CA-4 — A result written with fewer than three floors fails a test**, and so does a floor written
  without the split it was obtained under.
- **CA-5 — Floor 3 written without `Q-019` fails a test**, and so does floor 3 written as a bare
  number or with a protocol that omits any clause of `RF-8`'s sentence. *Amended 2027-01-01 with*
  `Q-004`: *the figure is* **0.201** *and a test fails on* **0.269** *appearing as floor 3 at all.*
- **CA-6 — A metric reported as a mean, or as a mean with a symmetric interval, fails a test**, and
  the eighteen per-participant scores are present in the output with their median and interquartile
  range.
- **CA-7 — The rejection proportions per difficulty band reach the result**, zero written as zero,
  and a result that aggregates them or drops a band fails a test.
- **CA-8 — Two runs produce byte-identical outputs**, and the row in `ops/experiments/` names the
  seed, the split, the dataset version and the pipeline commit.
- **CA-9 — The whole suite passes with no network and with `data/raw/` absent**, and no test asserts
  the value of a score computed on the synthetic participant.
- **CA-12 — `RF-21`'s four clauses are each a test that fails before it passes, on a stub that
  selects.** Not prose: the selection rule is the only requirement here whose subject does not exist
  yet, so the criterion is that each clause is expressed against a deliberately wrong selector —
  one that pools scores across folds, one whose inner split splits a participant's epochs, one that
  tunes the result and not the floor, one that reports a selected value as a constant — and each
  test is **seen to fail** against it. Until a PRD selects something, that stub is the only thing
  these tests have to judge, and a rule with nothing judging it is the shape `RF-1` exists to
  refuse.
- **CA-10 — *Owner only.* The owner has answered §8's five decisions** before any story is cut, so
  that the label's class count, the estimator, the feature set, the frozen floor and this PRD's
  boundary are each a decision and not a default. **`D` is the one that cannot be postponed**: it is
  the only question in this repository's history whose value is destroyed by being answered late.

  > **All five answered 2027-01-01 — options D1, B1, C1, E3 and A1 — and `CA-10` is TICKED**, by the
  > owner's own comment on pull request `#195`
  > ([`8282585816`](https://github.com/Alimander73/NeuroProfile/pull/195#issuecomment-8282585816),
  > 2027-01-01), which is where `definition-of-done.md` records an owner's tick: *a chat is not the
  > repository*. The comment names the box it ticks, lists the five answers, and **names what it does
  > not tick** — `CA-11`, because no result exists, and the box for criteria exercised against running
  > software, because this is a document. It also records, separately from the five, his amendment of
  > `Q-004`'s third floor, which is a change to the validation methodology and not one of this PRD's
  > questions.
  >
  > It is recorded here and not only at the questions because the value of the five is in *when* they
  > were answered: the label, the floor's feature, the estimator that fits it, the feature set it sits
  > in and the shape of any later selection were all named **on the day they were asked**, with no
  > score anywhere in this repository to have named them against.
- **CA-11 — *Owner only.* The owner reads the first result and says whether he accepts it as this
  project's first reported number.** The eighteen scores, the median, the interquartile range and
  the three floors, run against the real copy. Not whether the number is good — whether it is a
  result. Nobody else can tick this, and `definition-of-done.md` reserves acceptance to him.

- **CA-13 — A result whose sentence gives the median without its margin over floor 2 in epochs
  fails a test.** `RF-10` as extended 2027-01-02. The unit is asserted to be **measured from the
  folds** rather than written down, so a hard-coded `1/70` fails it as well: `DS-003` is not the
  only table this command will ever be given, and a literal would be right here and silently wrong
  on the next dataset. Listed after `CA-12` for the reason given above — **the owner-only pair stays
  last**, so the reading order is `CA-1`…`CA-9`, `CA-12`, `CA-13`, then `CA-10` and `CA-11`.

## 7. Scientific dependencies

**No open question blocks this PRD, and the one that looks as if it should does not.**

- **`Q-016`** asks whether `C-1`'s per-participant normalisation rule holds under `C-2` and `C-3`,
  and it is **open**. It does not block this PRD, and the reason is measured rather than argued:
  `DS-003` has **no session level at all** in its 18 participants, so nothing can run under `C-2`
  here, and `C-3` needs a second device. This PRD runs under `C-1`, where the rule is not
  provisional but decided — `Q-012`, closed 2026-12-11. `Q-016`'s own entry says the strict position
  *"costs nothing while it waits"*, and this is the PRD that demonstrates the cost is zero by
  producing a `C-1` result without touching it. **Nothing downstream of an open question is settled,
  and nothing here is downstream of this one.**
- **`Q-006`** (transfer across devices and montages) needs a second dataset on disk. **`Q-008`**
  (COG-BCI's `RSME`) needs COG-BCI, which is out of scope.
- **Everything this PRD stands on is closed**: `Q-002` (the label, in two levels), `Q-003` (the split
  policy), `Q-004` (the three floors) and `Q-005` (the metric and the estimator of the spread), both
  on 2026-12-29; `Q-007` (what rejects an epoch), `Q-009`–`Q-015` (the cue, the windows, the tutorial
  items, the rest block, the footing, the filter, the frequency bands, the shared samples), `Q-017`
  (the reference window is judged on its own terms), `Q-018` (no startup transient under zero-phase)
  and `Q-019` (the factor is 1e6 on all 18, and the third floor's qualification).

**Datasets assumed**: `DS-003` alone, on disk since 2026-12-10, **209 files and 900,160,531 bytes**
with every checksum verified, **18 participants and no session level**, 1,260 epochs of which
**1,247 survive** `Q-007`, 149,640 band-power figures over them.

**Protocol inherited, not restated**: `C-1` of
[`validation-protocol.md`](../../science/validation-protocol.md), entire. This PRD adds no rule to
it and relaxes none. Relaxing `C-1` *"is a decision for the owner with a dated note there, not an
edit"*, and nothing here is such a note.

## 8. Open questions

> ***Amended 2027-01-01: all five are answered, the first of them the one that could not wait.***
> **`D` is closed on option D1**, **`B` on option B1**, **`C` on option C1**, **`E` on a third option
> the owner was offered and this document had not written, E3**, and **`A` on option A1**, each
> carrying its answer at its own question in the shape `PRD-003` §8 used; `D` is `RF-1` and `CA-3`,
> `B` is `RF-19` and `CA-2`, `C` is `RF-20`, `E` is `RF-21` and `CA-12`, `A` is `RF-6`. **Every one
> was answered before any module fits a model and before anything here has computed a score.**
>
> **`CA-10` is ticked**, by the owner's comment on pull request `#195` of 2027-01-01, which is where
> [`definition-of-done.md`](../../process/definition-of-done.md) records an owner's tick — a chat is
> not the repository. **`CA-11` is not and cannot be**: it needs a first result, and none exists.
> **Moving this PRD out of `draft` is `workflow.md` step 3 and his**, so it stays `draft` until he
> says so.
>
> **The heading, its count and the three paragraphs below it are kept exactly as the questions were
> asked** — *five, all blocking*, *listed in the order they have to be answered*, *`D` has a deadline
> the others do not* — because that is what this section was, and a reader comparing a recommendation
> with its answer needs the question in the words it was put in. **None of them is still open**, and
> the order they were actually answered in was `D`, `B`, `C`, `E`, `A`: not the order below, because
> `D` had the deadline and `A` had to wait for a reading.
>
> **Answering `B` finished the freezing `D` began**: floor 2 is a feature *and* an estimator, and
> until then only the feature was named. **`C` then put the floor inside the model's own feature
> set** — `theta` at `Fz` is one of the 95 — which `D`, answered first and blind, could not have
> guaranteed. All three were fixed before any model module exists and before anything in this
> repository has computed a score.

**Five, all blocking, and that is what keeps this PRD in `draft`.** Each is a decision whose wrong
answer still produces a plausible number, which is this repository's definition of a question worth
asking before the code. Each is written with its trade-off and with a **recommendation marked as a
recommendation**: the owner approves or overturns each one, and none of them is settled by this
document.

They are listed in the order they have to be answered, and **they are not one message**.
[`workflow.md`](../../process/workflow.md): *a message carrying five questions receives one answer
and four assumptions.* **`D` has a deadline the others do not**, and it is stated at `D`.

### A — Seven classes, or a reduced problem?

> ***The precondition is discharged, 2027-01-01, and it settled more than this question.*** The
> scenario table was read first-hand from the publication's open-access full text — Europe PMC,
> `PMC13405904`, 257,896 bytes, `sha256 ba279a14…`, **CC BY**, never into this repository — and the
> reading is in
> [`logbook/2027-01/2027-01-01T1342-the-scenario-table-read-first-hand.md`](../../logbook/2027-01/2027-01-01T1342-the-scenario-table-read-first-hand.md)
> with its command.
>
> **The five scenarios, which nothing here had:** `all_bins` (**8** classes, baseline + Q1…Q7),
> `omit_easiest` (**7**, baseline + Q2…Q7), `omit_hardest` (**7**, baseline + Q1…Q6),
> `4class_omit_hardest` (**4**, baseline + three groups, Q7 dropped) and `low_high_omit_hardest`
> (**3**, baseline + two groups, Q7 dropped). **Every one of the five includes `baseline` as a
> class**, and four of the five discard a difficulty band.
>
> **So `A`'s premise is gone in both directions, and the answer is not the other option.** There is
> **no scenario that matches this PRD's label** — seven Q-value bands *without* baseline — so no
> single-cardinality external figure exists for `A1` **or** for `A2`. The question is no longer
> *which cardinality keeps the comparison*; there is no cardinality that does.
>
> **What the number actually is.** Table 4's group-holdout column is Fused **0.309**, EEG **0.277**,
> pupillometry **0.267**, ECG **0.222**, and *(arithmetic, not measurement)* their mean is
> **0.26875** — the 0.269. A mean across **four modalities and five label spaces**, two of the
> modalities unread by this project. And each cell inside it is the **best of eleven models** with
> per-fold inner 3-fold selection, while `RF-5` and `E` fit **one** model with every value frozen.
> The referent's EEG set is **13 participants** and **153 features**; ours is 18 and 95.
>
> **The comparable numbers are far below it.** EEG-only, group-holdout, per cell: **0.170** at eight
> classes and **0.201** at seven, twice — the nearest cardinalities to ours.
>
> **What this means for `A` itself**, stated plainly because the question still has to be answered:
> `A1` keeps the only arguments that survive — seven bands is the resolution the data has, a
> reduction is derivable from it and the reverse is not, and `Q-005`'s parked option C needs the
> ordered seven — and it no longer keeps the floor-3 argument it was recommended on. **`A2` gains
> nothing it did not have**: the reduced-contrast external figure that exists (**0.500**, fused +
> support vector machine, three classes) is further from this pipeline in modality, label space and
> cardinality at once.
>
> **And one thing that is bigger than `A` and is the owner's.** How floor 3 is **cited** — 0.269, or
> EEG-only **0.277**, or the per-cell **0.201** at the nearest cardinality, each with its own
> protocol — is a change to `Q-004`'s third floor. It is put to him with this question and **not
> decided here**. `Q-004`, `Q-011` and `DS-003`'s datasheet are **not edited**: what they say about
> this figure is what this repository has said since 2026-12-08, and correcting a closed question's
> figure is his.
>
> > ***Answered 2027-01-01: the per-cell `0.201`.*** The owner amended `Q-004` the same day, from
> > those three candidates. Floor 3 for `DS-003` is **0.201 balanced accuracy, EEG alone,
> > group-holdout**, with the protocol `RF-8` now spells in full, and it is carried into `Q-004`,
> > [`validation-protocol.md`](../../science/validation-protocol.md)'s `C-1`,
> > [`definition-of-done.md`](../../process/definition-of-done.md),
> > [`current-state.md`](../../current-state.md), `CLAUDE.md`, `DS-003`'s datasheet and
> > [`docs/README.md`](../../README.md) in this same pull request, since **the documentation is the
> > contract and a figure in force in seven places is wrong in seven places at once**.
> >
> > **One consequence is code and is deliberately not fixed here.**
> > `src/neuroprofile/signal/features.py` and `provenance.py` carry caveat sentences naming the
> > **0.269**, with tests asserting that string, and those sentences reach a reader on every reported
> > row. They are **not** wrong about what they say — they are about `RF-17`'s reconstruction of the
> > referent's operator, not about the floor — but the number they name is no longer the number floor
> > 3 cites. Changing them is a story, this PRD consumes that layer (§3), and the brief this document
> > was written under implements nothing. **Reported, not fixed**, in the shape `PRD-004` reported
> > `#155`, and **open as `#196`** on the owner's say-so the same day. Until it lands, **the number a
> > reader meets on a reported row is not the number this PRD's `RF-8` requires**, which is a gap
> > named here rather than closed quietly.
>
> **`A` itself is still open.** This answered how the floor is cited, not whether the label keeps its
> seven bands.

> ***Held 2027-01-01, with its recommendation's own reason withdrawn and a precondition named.***
> The recommendation below says *the reason is floor 3 and nothing else*, and rests on the 0.269
> being a seven-class figure. **`DS-003`'s datasheet says it is a mean averaged across five class
> scenarios**, and §1's qualification of the same day carries the discrepancy in full. So this
> question's recommendation has lost the argument it was made on, and **the answer is not simply the
> other option**: if the 0.269 is a scenario average, it was never like-for-like with a seven-class
> figure of ours and it is not made worse by a reduction.
>
> **What would settle it**, and it is the shape `PRD-003` §8 `A` used and discharged before its
> answer rather than after: **read the publication's scenario table first-hand** — Booth, Mehmood
> and Zeinali (2026), open access via `PMC13405904`, read in full on 2026-12-08 and not recorded on
> this point — and write down the five scenarios, which protocols each was run under, and whether
> any single scenario is a group-holdout figure at one cardinality. Three things follow from what it
> says and none of them can be settled without it: whether a **seven-class** external number exists
> for `A1`; whether a **reduced-contrast** external number exists for `A2`, which would reverse this
> question's whole premise; and whether `Q-004`'s third floor should be cited as a scenario average
> rather than as a figure, which is the owner's and touches a closed question.
>
> **`A2` also carries a cut nobody has chosen.** Collapsing seven ordered bands into two or three
> means deciding **where** — 3 against 4, or 1–2 against 6–7 with the middle dropped — and that cut
> would be ours, would enter every number, and has no published basis *unless the scenario table
> supplies one*. Which is the same reading.
>
> > ***Corrected 2027-01-01, from the same fetched file: it supplies one, and two.*** The condition
> > in the sentence above is resolved and the answer is yes. Table 3's **mapping** column, read from
> > the file whose digest `A`'s discharge block records:
> >
> > | Scenario | Classes | Mapping |
> > | --- | --- | --- |
> > | `all_bins` | 8 | baseline; Q1; Q2; Q3; Q4; Q5; Q6; Q7 |
> > | `omit_easiest` | 7 | baseline; Q2…Q7 (**Q1 dropped**) |
> > | `omit_hardest` | 7 | baseline; Q1…Q6 (**Q7 dropped**) |
> > | `4class_omit_hardest` | 4 | baseline; **low (Q1–Q2); medium (Q3–Q4); high (Q5–Q6)**; Q7 dropped |
> > | `low_high_omit_hardest` | 3 | baseline; **low (Q1–Q3); high (Q4–Q6)**; Q7 dropped |
> >
> > The bands themselves are Q-value intervals: Q2 = 1.5–2.4, Q3 = 2.4–3.3, Q4 = 3.3–4.2,
> > Q5 = 4.2–5.1, Q6 = 5.1–6.0, Q7 = 6.0–6.9.
> >
> > **So `A2`'s cut need not be invented — but neither published cut can be adopted whole**: both
> > keep `baseline` as a class, which `Q-011` measured out of this project's label, and both **drop
> > `Q7`**, which discards a band this project holds. What is adoptable is the *boundary* — Q1–Q3
> > against Q4–Q6, or Q1–Q2 / Q3–Q4 / Q5–Q6 — with Q7's placement still ours and still unpublished.
> >
> > **And the same text measures what a reduction buys.** The referent's five 6 s figures, one per
> > scenario: **0.230, 0.238, 0.247, 0.399, 0.505** as the label space goes 8, 7, 7, 4, 3 — in its own
> > words, *performance improved as the label space was simplified*. **Which protocol those five are
> > under is not established by what was read**, so they are not floors and are not cited as any.
> >
> > ***(Arithmetic over those figures and the chance level of each scenario, not a measurement.)***
> > Divided by the chance level of their own label space they read **1.84×, 1.67×, 1.73×, 1.60×,
> > 1.52×**. **The reduction roughly doubles the headline figure and leaves the distance above chance
> > no better — slightly worse.** That is the shape of what `A2` buys, measured on the referent rather
> > than argued: a number that looks twice as good for a reason that is the label space and not the
> > pipeline, and `Q-004`'s **floor 1 is exactly the floor that exposes it**, since chance moves from
> > 14.29 % to 33 % with the cut.
>
> **Two things this hold does not touch.** `Q-011`'s decision that the rest block is not a class
> stands on measurement in all 18 events files and has nothing to do with the 0.269. And
> `A1` keeps one argument the reading cannot take away: **seven bands is the resolution the data
> has, a reduction is derivable from it afterwards, and the reverse is not** — `Q-005`'s parked
> option C, the ordered-label error, needs the seven.
>
> The paragraphs below are kept exactly as the question was asked, with the one sentence that has
> lost its basis struck.
>
> > ***Answered 2027-01-01 by the owner: A1, the seven Q-value bands*** — the last of the five, and
> > the only one answered twice over, since the question it was first recommended on no longer
> > existed. **It is not the recommendation this section carried**: that one said *the reason is floor
> > 3 and nothing else*, and floor 3 turned out to be no reason at all. **The answer rests on what was
> > read instead**: on the referent's own figures a reduction roughly doubles the headline and leaves
> > the distance above chance no better, so it buys appearance and not discrimination. `RF-6` carries
> > that arithmetic and the cost of A1 beside it.
> >
> > **Both alternatives were live when he answered.** The eight of `all_bins` was measured out by
> > `Q-011`, and a reduction had, by then, **a published boundary** — `low (Q1–Q3) / high (Q4–Q6)` —
> > so A2 was answerable and not blocked. It was not taken.
> >
> > **And A1's own cost is in `RF-6` rather than in this paragraph**: 672 parameters on ~1,178 rows
> > per fold with a blind `C`, and about ten test epochs per class per participant. If the first
> > result lands near chance, `A1` is why.

Eighteen participants and **ten trials per difficulty band per participant** is the binding
constraint on this dataset, and `DS-003`'s own datasheet says what follows from it: *"Any
eight-class result here will have wide intervals, and reporting one without them would be the error
`Q-005` exists to prevent."* Written of eight, true of seven. Collapsing the seven ordered bands
into two (easy against hard) or three would give every class far more trials, a far better-behaved
score, and a first result that looks like something.

- **A1 — The seven Q-value bands, as `Q-011` left them.**
- **A2 — Collapse the seven into two or three coarser classes**, and report a two- or three-class
  balanced accuracy.

**Recommended: A1**, and the reason is floor 3 and nothing else. ~~The published **0.269** is a
**seven-class** group-holdout figure.~~ *(Struck 2027-01-01: the datasheet says it is averaged across
five class scenarios — see the hold above. The sentences that follow are kept because they are what
was argued, and what they were argued from is gone.)* Reduce the problem and that number stops being
comparable with ours — a two-class result at 0.58 is not better than 0.269, it is a different
question — and
`Q-004`'s three floors become two, on the dataset where floor 1 is 0.14 points wide and says almost
nothing. The protocol asks for three floors; A2 leaves the one that separates a real result from a
flattering one and the one that is free, and discards the only external number in this portfolio.
**A2's premise is true and is not dismissed**: the intervals on A1 will be wide, and the right answer
to that is to report them, which `Q-005` already requires.

**Not available as a reduction, and recorded so it is not proposed later**: *baseline against task*.
`Q-011` decided the rest block is not a class, and using it as one would both contradict a closed
decision and inflate the result with a trivially separable class — that closure's own words.

### B — Which model?

> ***Answered 2027-01-01: option B1.*** **Multinomial logistic regression, L2, with every value
> written out rather than inherited** — `RF-19`, and `CA-2` is its test. The owner took it on the
> agent's recommendation, from three labelled options, the same day as `D`.
>
> **Why B1 and not B3, which is the one with the comparability argument.** `Q-014` option B's
> reason, which this repository has now used three times: **matching the referent in some places and
> not others weakens the comparison *less visibly* than diverging from it openly.** The dataset
> version is already not theirs (`Q-019`), the preprocessing already diverges in the three
> exclusions `PRD-002` §3 records, and the feature object is already `RF-17`'s log-ratio per channel
> against their plain subtraction per ROI. Adopting their estimator on top of that would buy a
> partial resemblance at the price of reporting as ours a stack nobody here chose. **The referent
> stays a comparison, not a template.**
>
> **And B3 had a precondition this document did not state when it asked the question.** The
> referent's **estimator has never been read here.** What was read first-hand on 2026-12-29 is
> `_build_pipeline` — `SimpleImputer(median)`, `QuantileClipper`, `RobustScaler(with_centering=True)`,
> `VarianceThreshold(0.0)`, a `passthrough` selector, and then `("model", estimator)` — and the
> contents of `estimator` are in the 2,970 lines of `stage6_train_classic_ml.py` that nothing in this
> repository has quoted. So B3 was never a decision that could be taken on the day it was asked: it
> was a decision plus a reading, in the shape `PRD-003` §8 A stated as a limit and discharged
> **before** the answer rather than after. **Recorded because offering an option whose precondition
> is unmet, without saying so, is how a choice gets made on a file nobody has.**
>
> **B2 was live and is not discarded as unreasonable.** Linear discriminant analysis has no
> hyperparameter to declare in its default form, which satisfies `RF-5` by having nothing to state —
> and that is the argument against it as well: the solver and the absence of shrinkage are still
> values living in a library's default, and with 95 features over roughly 1,177 training rows and
> seven classes the work is being done by the within-class covariance estimate, which is exactly
> what shrinkage would change. **A model with no hyperparameters does not remove the problem; it
> moves it somewhere a test cannot see it** — `RF-15` of `PRD-003` decided what this repository
> thinks of a value that holds because a library's default has not changed.
>
> **What this answer does not do**: it does not choose the feature set, which is `C` and still open.
> `RF-19`'s values hold whichever way `C` lands.
>
> The paragraphs below are kept exactly as the question was asked.

[`vision.md`](../vision.md) principle 1 asks for **reproducible baselines**. The referent's stack is
published and was read first-hand, so adopting it is available; and a gradient-boosted tree would
almost certainly score higher than either.

- **B1 — Multinomial logistic regression, L2, one stated `C`**, with standardisation fitted inside
  the fold.
- **B2 — Linear discriminant analysis**, which in its default form has no hyperparameter to state at
  all.
- **B3 — The referent's model stack**, for comparability with the 0.269.

**Recommended: B1.** It is describable in one sentence, it is scikit-learn's, its decision is a
weight per feature and therefore inspectable, and it has **exactly one** hyperparameter — which is an
argument *for* it here rather than against: one value, written out, visibly frozen. **B2 is the
serious alternative** and is not dismissed; what is said against it is narrow: a model with no
hyperparameters does not remove the problem, it moves it into a solver's defaults, and `RF-15` of
`PRD-003` already decided what this repository thinks of a value that holds because a library's
default has not changed. **B3 is discarded for `Q-014` option B's reason**, which this repository has
used twice: matching the referent in some places and not others weakens the comparison *less
visibly* than diverging from it openly. The preprocessing is already ours in part and the dataset
version is not theirs. **The referent stays a comparison, not a template.**

### C — Which features does the model see?

> ***Answered 2027-01-01: option C1.*** **The model sees the 95 per-channel figures and no region
> figure** — `RF-20`. The owner took it on the agent's recommendation, from three labelled options,
> after the correction below had moved what the options cost. **The recommendation was made on
> `RF-16`'s deferral of the topographic claim and on interpretability under `RF-19`, and explicitly
> not on collinearity**, which does not exist here; answering it on the corrected reading rather
> than on the wrong one is the only reason the correction was worth making before the question
> instead of after.
>
> **`C3` was live at the moment it was answered**, which it had not been as this section was first
> written. What is said against it is that `RF-19`'s decision is *one weight per feature* — the
> property that won `B1` — and 25 nonlinear summaries of the other 95 make those weights unreadable
> as topography, since a `frontal` weight and an `Fz` weight both load on `Fz`. That is
> interpretability, not arithmetic, and it is weaker than the argument it replaced. **`C2` lost on
> consistency with `B3`**: adopting the referent's feature object while rejecting its estimator and
> its preprocessing, on another version of the dataset, is the partial resemblance `Q-014` option
> B's reason rejects.
>
> **`C1` and `D1` are consistent, and that was not arranged.** Floor 2 is `theta` at `Fz`, a
> per-channel figure, so it lives inside the feature set the model sees. Had `C` landed on `C2` the
> floor would have had to be `D3` — the region-scoped variant — or the floor and the model would
> have been computed on two different objects. **`D` was answered first and blind, so this was luck
> rather than design, and it is recorded as luck.**

> ***Corrected 2027-01-01, before the question was answered and not after.*** **Two sentences below
> are wrong, and one of them was an argument this question rested on.** They are kept as they were
> written, because the correction is the useful part and because this file's own §1 says a property
> asserted without being checked is this repository's recurring defect.
>
> **What is wrong.** A region figure is **not a mean of the channel figures**, and a region column is
> **not a linear combination of its channels' columns**. Read in the code rather than inferred:
> `bands.py` line 646 takes `np.mean` of the **channel band powers**, and `RF-17` then divides by the
> footing and takes the logarithm. So a channel's figure is `log10(Pᶜ / Fᶜ)` and its region's is
> `log10( Σ Pᶜ / Σ Fᶜ )` — **a logarithm of a ratio of sums, which is not a linear function of the
> logarithms of the ratios.**
>
> **What follows, and it moves the options.** There is **no exact collinearity**, so C3 does not make
> the coefficients unidentifiable and is not discarded by arithmetic. What stays true is narrower and
> still worth something: the region figure is a **deterministic function of the same 19 channels'
> powers and footings**, so it is *no new measurement* — `RF-16`'s *one object and its summary, not
> two measurements that can disagree*. But **a linear model cannot build it from the channel
> columns**, so under C3 the 25 regions do add a term the model could not otherwise express. C3 is
> feature engineering, defensible, and a modelling claim — not a duplication.
>
> A region figure is also a **ratio of sums**, which the highest-power channels in the region
> dominate, while the channel figures weight each channel equally. **They answer slightly different
> questions**, which is the fact the wrong sentences hid.
>
> **The recommendation below is unchanged and its reason is not.** C1 is recommended on `RF-16`'s
> deferral of the topographic claim and on interpretability under `RF-19` — 25 nonlinear summaries of
> the other 95 make a weight per feature unreadable as topography, since a `frontal` weight and an
> `Fz` weight both load on `Fz` — and **no longer on collinearity, which does not exist here.**
>
> **One consequence all three share**, and it is new since §8 `B` was answered: `RF-19`'s **`C=1.0`
> is frozen blind**, so the feature count changes the effective strength of the L2 penalty and
> **nothing may be tuned to compensate**. It falls heaviest on C3.

`PRD-003`'s `RF-16` emits **120 figures per epoch**: **95 per channel** (19 × 5 frequency bands) and
**25 per region** (5 × 5). The region figures are **means of the channel figures** — the derivation
is exact, by that requirement's own words — so a feature set containing both contains the same
information twice, and for a linear model each region column is an exact linear combination of its
channels' columns.

- **C1 — Per channel only**, 95 features.
- **C2 — Per region only**, 25 features.
- **C3 — Both**, 120 features.

**Recommended: C1.** `RF-16` chose per channel as the primary object deliberately and left the
topographic claim *"to whatever consumes it"* — and this PRD is what consumes it. A baseline that
averages 19 channels into 5 is making that claim in the layer that reports, where nothing downstream
can undo it. ~~**C3 is discarded on the arithmetic above**, not on taste.~~ *(Struck 2027-01-01: the
arithmetic was wrong, see the correction above. C3 is live, and what is said against it is
interpretability under `RF-19` and 120 features under a blind `C`.)* **C2 is live and its argument
is real**: 25 features against roughly 1,177 training rows is far better conditioned than 95, and the
referent models **per ROI** and emits no per-channel band power at all, so C2 is the feature set
closest to the figure floor 3 comes from. Which way that cuts is the owner's, because it changes what
the 0.269 comparison means.

> ***Added 2027-01-01 with the correction, because answering `B` made it available.*** C2's
> comparability argument now has the same shape as `B3`'s, and `B3` lost: adopting the referent's
> **feature object** while rejecting its estimator, its preprocessing and running on another version
> of the dataset is the **partial resemblance** `Q-014` option B's reason rejects — a comparison
> weakened less visibly than an open divergence. That consistency is an argument for C1 over C2 and
> it did not exist when this question was written.

### D — Which band-power feature is frozen as floor 2, and this one cannot wait

> ***Answered 2027-01-01: option D1.*** **`theta` at `Fz`, as `RF-17`'s `log10(power / footing)`
> against that participant's own fixation window.** The owner took it on the agent's recommendation,
> from three labelled options, **on the day the question was asked and before any model module
> exists** — which is the whole of what this question was for. It is named in `RF-1` as the value
> that constant carries, and `CA-3` is the test that the ordering was kept. **`Q-004` is not edited
> and not reopened**: its closure says *which band-power feature floor 2 uses is named in the PRD
> that computes it*, and this is that naming.
>
> **The decisive reason is not the attenuation.** It is that the **referent singled out `Fz` theta
> by name** before any score existed in this repository, so the choice is inherited from outside
> rather than made blind here — which is the strongest form available of *frozen before any score is
> read*. **D2 was live and its argument was better than D1's on one measured point**: `alpha` is the
> only band clean at both of its edges, while `theta`'s lower edge is `delta`'s upper and carries
> **1.21 %** attenuation at 4 Hz. It was not chosen because nothing outside this repository pointed
> at `alpha` at `Pz` — the referent names an alpha **asymmetry**, F4−F3, which `Q-004` does not
> allow because it asks for **one** feature. **D3** was discarded on `PRD-002` §3: the `frontal`
> region averages `Fz` with `Fp1` and `Fp2`, and with ICA, interpolation and re-referencing all
> excluded there is nothing in this pipeline that cleans the two channels a blink reaches first.
>
> **The 1.21 % travels with the floor**, as `validation-protocol.md` requires of any band-power
> figure: whatever the score turns out to be, it is reported with the measured attenuation of
> `theta`'s own edges under the filter that produced it.
>
> **What is still open, and it is what `RF-5` already says**: the floor's *value* also depends on
> **B**, since it is fitted with the same estimator on one feature instead of many. Both are
> constants and both are fixed before the first fit. The answer below names the feature; it does not
> answer B.
>
> The paragraphs below are kept exactly as the question was asked.

`Q-004` requires *a single band-power feature, named and frozen before any score is read*. The
decision needs four things named together: the **frequency band**, the **scope** (one channel, one
region, or an aggregate), **which** channel or region, and whether the floor uses `RF-17`'s
`log10(power / footing)` — the object the model sees — or the absolute power.

**This decision has to be taken blind, on purpose, and postponing it makes it worthless.** Once the
first score is visible the choice cannot honestly be made at all: `C-1` counts a value chosen by
looking at scores as leakage, and a floor picked from candidates after the model has scored is a
floor selected to be beaten. There is no way to recover this later and no way to detect from the
artefact that it happened — which is why `RF-1` spends a whole requirement on the ordering and `CA-3`
spends a test on it. **An answer of "decide it when we get there" is an answer that deletes floor 2.**

- **D1 — `theta` at `Fz`**, as `RF-17`'s log-ratio against that participant's own footing.
- **D2 — `alpha` at `Pz`**, same shape.
- **D3 — `theta` over the `frontal` region**, same shape, which is the region-scoped version of D1 and
  the one consistent with C2.

**Recommended: D1.** Frontal-midline theta is the single most-cited spectral correlate of task
demand, and the referent **singles out `Fz` theta by name** — `RF-16` records that it does, alongside
the F4−F3 alpha asymmetry, which is not available here because `Q-004` asks for **one** feature and
an asymmetry is two. The log-ratio rather than the absolute power, so that the floor is computed on
**the same object the model sees** and a difference between them is the model and not the units.

**One band-level constraint binds all three options and is not a preference**: the floor may not be
`delta` or `highbeta`. `Q-014`'s closure permits no claim about those two on this signal — `delta`
retains **0.02 %** of the power at 1 Hz under the zero-phase application and `highbeta` ends on a
**-6 dB** edge — so a floor built on either would be a figure about the filter, competing against a
model that is not. `theta`'s lower edge is `delta`'s upper and is **1.21 %** attenuated at 4 Hz;
`alpha` is the only band clean at both edges, which is D2's argument.

### E — Where does this PRD stop?

- **E1 — One baseline**, every hyperparameter fixed in advance, no selection of any kind. Model
  selection, nested folds and anything chosen by looking at a score belong to a later PRD.
- **E2 — Include a small, honestly nested selection here**, so the first result is not needlessly
  weak.

**Recommended: E1**, which is what §3 is written against. Nested selection is not a paragraph of
extra code: it is an inner split inside each of the eighteen folds, its own reporting rule, its own
failure modes, and a new way for the first result this project ever publishes to be wrong. `Q-005`'s
closure already parked the shape of hyperparameter selection for *"the PRD that first fits a model"*
— that is this one, and the recommendation is that it park it one PRD further, having produced the
number that says whether the selection is worth building.

**E2's cost, stated fairly:** the first result will be lower than it needs to be, and somebody will
want to improve it. That is the point at which the protection described in §1 is already gone, and
the improvement happens with a floor that was frozen while it still could be.

> ***Answered 2027-01-01 by the owner: E3, an option this section did not offer, and the
> recommendation above was wrong about what the question was.*** Preparing `E` rather than restating
> it found that **`Q-005` did not leave selection out — it sent the question here**, in its own
> words: *"whether the selection is a nested cross-validation or something else belongs to the PRD
> that first fits a model."* This is that PRD. So **E1 would have deferred a question assigned here
> while §3 described it as out of scope**, and the recommendation *park it one PRD further* was
> written without that sentence in view. The answer is `RF-21` with `CA-12`: **the shape is written
> here and nothing here selects.**
>
> **E2 was live and is not refused for being weak.** The reading of the same day gave it an argument
> it did not have when this section was written: floor 3 is **the best of eleven models with per-fold
> inner selection**, so one frozen model against it is asymmetric and `RF-8` writes that asymmetry
> down rather than correcting it. What E2 does not do is remove the asymmetry — a grid over `C` is
> not eleven model families — and what it costs became precise once `B` was answered: `RF-19` ties the
> floor's machinery to the result's, so tuning the result obliges tuning the floor, which is an inner
> split in **two** places inside each of the eighteen folds. That obligation survives as `RF-21`'s
> third clause, which is the part of E2 worth keeping whoever executes it.
>
> **E1's good argument is not discarded either**: nothing here selects, so the first result carries
> the least machinery that can be wrong. E3 keeps that and pays for it in **text rather than code**.
>
> **And the risk of E3 is written into `RF-21` rather than left out of this paragraph**: a rule
> decided before anything has been fitted can be a rule decided ahead of the evidence. The defence is
> that none of the four clauses is new.

### Recorded as not open, because each was asked and answered while writing this

- **Does this need an ADR?** No. `ops/experiments/` is already specified by
  `architecture/overview.md` and `scikit-learn` is already in its stack table. A subcommand over
  modules that exist is packaging. **If review disagrees, that is the owner's call and this PRD
  waits.**
- **Does the bootstrap of `RF-10` need its own decision?** No. `Q-005` already names it — a
  percentile bootstrap over participants, *where a single interval is wanted* — and `RF-18` makes its
  seed a recorded constant. It is an option on the output, not a second estimator.
- **Does `RF-1`'s history check make CI depend on `git`?** It makes one test depend on a checkout,
  which `test_docs_contract.py` already does and skips without, and the skip is safe because the
  ordering it guards is also recorded in the experiment record's first row (`RF-1`, part 3).

## 9. History

| Date | Change | Reason |
|---|---|---|
| 2027-01-01 | Created, `status: draft` | `PRD-004` closed 2026-12-28 and named whoever opens this one as its second reader. The mark scheme closed 2026-12-29 (`Q-004`, `Q-005`) and was qualified 2026-12-30 (`Q-019`), so what a result must carry is decided and nothing computes one. Written document-first and code-never: five decisions are the owner's (§8) and `workflow.md` step 3 — moving this to `ready` — is his alone |
| 2027-01-01 | `RF-1` written as a requirement with a mechanism and a named limit, rather than as advice | `Q-004` states the frozen floor must be named before any score is read and supplies no mechanism; this repository found **a property stated without the mechanism that would keep it true** nine times in the nine days to 2026-12-31. The ordering is now three parts with a test that can fail, and the part no mechanism can reach is written down instead of being covered over |
| 2027-01-01 | §1 states the label has **seven** classes, in the Problem section | The task this PRD was written from specified **eight**, reading `DS-003`'s name and the project specification rather than `Q-011`, which the owner closed on 2026-12-11: the rest block is **not a class**, it is `Q-012`'s footing, and no events file carries `baseline` in `difficulty_range`. An eight-class result would be inflated by one trivially separable class and **not comparable with 0.269, which is a seven-class figure**. The error was caught before any requirement was written and is recorded here because it is the exact trap `events.py`'s docstring names |
| 2027-01-01 | §8 `D` answered by the owner, option **D1**: `theta` at `Fz`, as `RF-17`'s log-ratio. Named in `RF-1` | Asked and answered the same day, **before any model module exists and before any score has been computed by anything**, which is the condition `Q-004` attaches to floor 2 and the only one in this repository that cannot be satisfied retrospectively. Taken on the referent having singled out `Fz` theta **by name**, so the choice is inherited from outside rather than made blind here. `D2` was live and better on one measured point — `alpha` is the only band clean at both edges, against `theta`'s **1.21 %** at 4 Hz — and lost because nothing outside this repository pointed at it; `D3` was discarded because the `frontal` region averages `Fz` with `Fp1` and `Fp2` and `PRD-002` §3 excludes everything that would clean them. Four decisions remain open and the PRD stays `draft` |
| 2027-01-01 | §8 `B` answered by the owner, option **B1**, and written out as `RF-19` with eight values and `CA-2` extended to assert them off the fitted object | Asked and answered the same day as `D`, which completes the freezing `D` began: floor 2 is a feature **and** an estimator, and only the feature had been named. `B3` lost on `Q-014` option B's reason, used here for the third time — matching the referent in some places and not others weakens the comparison *less visibly* than diverging openly — and it also turned out to carry **a precondition this PRD had not stated**: the referent's estimator has never been read here, only its preprocessing pipeline, so `B3` was a decision plus a reading rather than a decision. `B2` was live; it was not taken because a model with no hyperparameters moves them into a solver's defaults rather than removing them. `C=1.0` is recorded as a default written out as our own choice, **picked with no evidence behind it because `C-1` forbids picking it with evidence** |
| 2027-01-01 | §8 `C` corrected **before** it was answered: a region figure is not a mean of the channel figures and not a linear combination of their columns | Read in `bands.py` line 646 rather than inferred: the mean is taken over the channel **band powers**, and `RF-17` divides and takes the logarithm after, so a region's figure is `log10(Σ Pᶜ / Σ Fᶜ)` against a channel's `log10(Pᶜ / Fᶜ)`. **There is no exact collinearity**, so `C3` was discarded on arithmetic that was wrong. What survives is that the region is no new measurement but **is** a term a linear model cannot build from the channel columns, so `C3` is feature engineering and not duplication. The recommendation stays `C1` on `RF-16`'s deferral and on interpretability under `RF-19`. The wrong sentences are kept with the correction beside them |
| 2027-01-01 | §8 `C` answered by the owner, option **C1**, written out as `RF-20`: the 95 per-channel figures, the 25 regions read and dropped | Answered **on the corrected reading** and not on the wrong one, which is the only reason the correction was worth making before the question. `C3` was live at that moment and lost on interpretability rather than arithmetic — `RF-19`'s decision is one weight per feature, the property that won `B1`, and 25 nonlinear summaries of the other 95 make those weights unreadable as topography. `C2` lost on consistency with `B3`. It also put `RF-1`'s floor **inside the model's own feature set**, `theta` at `Fz` being one of the 95, which `D` could not have guaranteed having been answered first and blind — recorded as luck, not design. **Nothing was measured**: the three feature sets have never been compared here, and comparing them would be the selection by score `C-1` forbids |
| 2027-01-01 | §8 `A` **held**, its recommendation's own reason withdrawn, and §1 qualified with the same discrepancy | Preparing `A` rather than restating it found that **two documents in force characterise the 0.269 differently**: `Q-011` calls it a seven-class figure, and `DS-003`'s datasheet — written from the publication — captions it *"mean best-balanced accuracy, averaged across **five class scenarios**"*. `A`'s recommendation said *the reason is floor 3 and nothing else* and rested on the first. **What the five scenarios are is recorded nowhere here**; the phrase occurs once in the whole documentation. The answer is not the other option either: a scenario average was never like-for-like with a seven-class figure of ours. What would settle it is the publication's scenario table read first-hand, which is `PRD-003` §8 `A`'s shape. **Seven classes is unaffected** — `Q-011` settled the label on measurement in all 18 events files, not on the 0.269 — and resolving how the third floor is cited is the owner's, since `Q-004` is his |
| 2027-01-01 | The publication's scenario table **read first-hand** on the owner's authorisation; §8 `A`, §1 and `RF-8` carry what it says | Europe PMC `PMC13405904`, 257,896 B, `sha256 ba279a14…`, CC BY, never into this repository. The five scenarios are 8, 7, 7, 4 and 3 classes and **every one carries a `baseline` class**; four discard a band. *(Arithmetic)* the 0.269 is the mean of the group-holdout column's four modalities — Fused 0.309, EEG 0.277, pupil 0.267, ECG 0.222 → 0.26875 — each cell being the **best of eleven models** with per-fold inner selection, on 13 EEG participants and 153 features. **No scenario matches this PRD's label**, so `A`'s premise falls for both options; EEG-only per cell is **0.201** at seven classes and **0.170** at eight. `Q-011` is wrong on two counts and right on the one it measured. **Seven classes is unaffected.** How floor 3 is cited is the owner's and is put to him with `A`; `Q-004`, `Q-011` and the datasheet are not edited |
| 2027-01-01 | **`Q-004`'s third floor amended by the owner to the per-cell `0.201`**; `RF-7`, `RF-8`, `CA-5` and §3 carry it, and so do six documents outside this PRD | From the three candidates the reading put to him — 0.269, EEG-only 0.277, or this. A floor that averages in pupillometry and ECG is not a floor for a pipeline that reads neither, and one that averages a 3-class scenario into a 7-class one is not a floor for either. `RF-8` now spells the protocol in full and `CA-5` fails on **0.269** appearing as floor 3 at all. Carried in the same pull request to `Q-004`, `C-1`, `definition-of-done.md`, `current-state.md`, `CLAUDE.md`, `DS-003`'s datasheet and `docs/README.md`, because a figure in force in seven places is wrong in seven places at once. **Two costs written into the requirement**: 0.201 is a maximum over eleven models where `RF-19` fits one, and no scenario matches seven bands without a baseline class — the nearest honest number, not an equivalent one. **One consequence reported and not fixed**: `features.py` and `provenance.py` carry caveats naming 0.269 on every reported row, with tests pinning the string; they are not wrong about what they say, but the number is no longer floor 3's, and changing them is a story (§3, and the brief implements nothing) — **opened as `#196`** the same day on the owner's say-so, so until it lands the number a reader meets on a row is not the number `RF-8` requires |
| 2027-01-02 | `RF-12` extended with **`one_epoch`**, and `append` made to refuse a header that is not `COLUMNS` | Reported on closing the epic and decided by the owner the same hour: `RF-10`'s margin reached the result JSON and the screen but **not the row**, so a later reader with only the record could not rebuild the sentence `RF-10` requires. Floor 2's figure is recoverable by pairing a run's two rows; the unit is not. Adding the column exposed the larger defect — `append` wrote a header only for a fresh file, so a new column would have written twenty-one values under twenty headings **silently**, shifting every later reading. The ten existing rows are migrated and **left blank**: the unit was not observed for those runs |
| 2027-01-02 | **`CA-11` accepted by the owner: the first run is a result.** `RF-10` extended and `CA-13` added, so the reported sentence carries the median **and** its margin over floor 2 in epochs | The pipeline was run on `DS-003` for the first time before `#226` was merged, and refused twice before it gave a figure (`#231`): the model compared two vocabularies for the same nineteen electrodes, and the floor lines printed one label twice with two numbers. With both fixed: **median 0.186, IQR [0.161, 0.212]** over 18 participants, 18 folds, all seven classes present in every one, `CA-8` byte-identical on re-run. The acceptance rests on the **process** holding and not on the figure being good, which is what `CA-11` asks. The extension rests on what the figure turned out to be: floor 2 is cleared by **exactly half of one epoch**, so the median alone would have read as a model that beats one frozen feature, and it does not distinguishably. The unit is measured from the folds, not written down, because the next dataset will not hold out seventy epochs |
| 2027-01-01 | §8 `E` answered by the owner, option **E3** — an option this document had not written — as `RF-21` with `CA-12`: the **shape** of hyperparameter selection is written here and nothing here selects | Preparing `E` rather than restating it found that the question was not the one §8 `E` asked. `Q-005`'s closure sent it here in its own words — *whether the selection is a nested cross-validation or something else belongs to the PRD that first fits a model* — so **E1 would have deferred a question assigned to this PRD while §3 called it out of scope**, and the recommendation *park it one PRD further* was written without that sentence in view. `RF-21` has four clauses, none of them new: selection inside a fold and never across folds (`C-1`'s leakage rule); the inner split grouped over the seventeen training participants (`C-1`'s claim); **whatever the result gets, `RF-1`'s floor gets** — the clause that is not obvious, and which exists only because `B` was answered before `E`, since `RF-19` ties the floor's machinery to the result's; and the selected value reported **per fold** (`RF-12`'s own rule applied to a value that does not exist yet). `CA-12` requires each clause to be **seen to fail** against a stub that selects, because a rule with nothing judging it is the shape `RF-1` exists to refuse. **E2 was live** and gained an argument from the same day's reading — floor 3 is the best of eleven models with per-fold inner selection, so one frozen model against it is asymmetric — and was not taken because a grid over `C` is not eleven model families, while its real obligation survives as clause 3. §3's exclusion **narrows rather than lifts**: no selection runs here. `RF-19`'s `C=1.0` is not revoked |
| 2027-01-01 | §8 `A`'s *«no published basis for the cut»* **corrected from the same fetched file**, and the reduction's effect quantified | Preparing `A` a second time sent me back to the file `A`'s discharge block already records — no new fetch, same digest — for the one thing the first reading did not take: **Table 3's mapping column**. It supplies **two** cuts, `low (Q1–Q2) / medium (Q3–Q4) / high (Q5–Q6)` and `low (Q1–Q3) / high (Q4–Q6)`, so `A2`'s boundary need not be invented. **Neither is adoptable whole**: both keep `baseline` as a class, which `Q-011` measured out of this label space, and both **drop Q7**, a band this project holds — Q7's placement stays ours and unpublished. The same passage gives the referent's five 6 s figures, **0.230, 0.238, 0.247, 0.399, 0.505** across 8, 7, 7, 4 and 3 classes, under a protocol **this reading did not establish**, so they are cited as no floor. *(Arithmetic)* divided by each scenario's own chance level they are **1.84×, 1.67×, 1.73×, 1.60×, 1.52×**: the reduction roughly doubles the headline figure and leaves the distance above chance **slightly worse**. That is what `A2` buys, measured on the referent rather than argued, and **`Q-004`'s floor 1 is the floor that exposes it** |
| 2027-01-01 | §8 `A` answered by the owner, option **A1**, the last of the five; `RF-6` becomes a decision and carries the arithmetic and the cost | **Not the recommendation this section carried** — that one said *the reason is floor 3 and nothing else*, and the reading left floor 3 as no reason at all, in both directions. The answer rests on what replaced it: *(arithmetic over the referent's five 6 s figures and each label space's own chance level)* **1.84×, 1.67×, 1.73×, 1.60×, 1.52×** across 8, 7, 7, 4 and 3 classes, so **a reduction roughly doubles the headline and leaves the distance above chance no better** — appearance, not discrimination, with `Q-004`'s floor 1 as the floor that exposes it. **Both alternatives were live**: eight was measured out by `Q-011`, and by then A2 had a published boundary, `low (Q1–Q3) / high (Q4–Q6)`, so it was answerable and not blocked. **A1's cost is written into `RF-6`, not omitted**: 7 × 95 + 7 = **672 parameters** on **~1,178** training rows per fold, 0.57 per row against 0.24 at three classes, with `RF-19`'s `C=1.0` frozen blind and `RF-20` forbidding any compensation; about **ten** test epochs per class per participant. If the first result lands near chance, this requirement is why, and that is accepted as the price of a figure that is honest rather than good. **`CA-10`'s condition is satisfied and `CA-10` is not ticked**: an owner's tick is a comment from him on the pull request |


| 2027-01-01 | **Read end to end on the owner's ask, after seven amendments in one day; seven defects found and fixed, none of them in a figure** | A document amended in layers is not a document anybody has read. What the read found: **§1 pointed at `RF-6`** — the label — where it meant `RF-1`, the ordering requirement this PRD exists to carry, so its first page sent a first reader to the wrong page, and that error was in the original draft. **`RF-n` itself collides between this PRD and `PRD-003`** on four numbers — here `RF-16` is *what it refuses*, `RF-2` *the split*, `RF-17` *no network*, `RF-15` *the digest* — and bare references to the feature layer run through §8 as well as §4, in the one document that opens with a section on keeping colliding words apart. §4 and §1 are now spelled out, **§1 carries the resolution rule** for the record in §8, and the worst of it was in `RF-1` and `RF-20`, pointing a reader at the wrong requirement of this very document. **§1 still listed the 0.269** among the figures that are *arithmetic over seven*, now struck. **`CA-12` had landed between `CA-10` and `CA-11`**, falsifying §6's own opening sentence that the last two are the owner's; the owner-only pair is last again and the out-of-order number is explained rather than renumbered, since criteria are cited from outside. **§8's amendment ran on into a stale clause** about which questions are still open. And **the history table read the day backwards from its third row on**, every amendment having been inserted on top of a table that began oldest-first. **No figure, requirement or decision changed**: every defect was a reference, an ordering or a sentence left standing past its fact |
| 2027-01-01 | **`CA-10` ticked by the owner**, on the pull request and not in a chat | His comment on `#195` ([`8282585816`](https://github.com/Alimander73/NeuroProfile/pull/195#issuecomment-8282585816)) names the box of `definition-of-done.md` it ticks — *anything affecting scope, architecture, scientific methodology or validation was approved explicitly* — lists the five answers as **A1, B1, C1, D1, E3**, records his amendment of `Q-004`'s third floor **separately**, since it is a methodology change and not one of the five, and says which two of the five answers were **not** this document's recommendations and why those recommendations fell. It also names what it does **not** tick: `CA-11`, which needs a result that does not exist, and the box for criteria exercised against running software, this being a document. `#196` is named as **not** a condition of the tick, so the figure in the code is not read as the figure in force. **`status` stays `draft`**: `workflow.md` step 3 is a separate act and also his |
| 2027-01-01 | **`status: ready`**, no epic cut yet | `workflow.md` step 3, the owner's, on the day the five decisions closed and `CA-10` was ticked on `#195`. §7 states positively that no open question blocks this PRD, so review can check that rather than take it: **`Q-016` is open and nothing here is downstream of it** — `DS-003` has no session level at all, measured, so nothing can run under `C-2`. **No epic is cut and no story is sliced**, which is the next step and a separate one; `PRD-004`'s precedent sliced on the same day, and here the owner has not asked for it. What a story inherits the moment one exists: `RF-1`'s ordering is the **first** implementation commit and `CA-3` reads it off the history, so the frozen-feature constant cannot be the second thing built |
| 2027-01-01 | **Epic `#198` cut and sliced into nine stories, `#199`–`#207`** | On the owner's ask, the same day it went `ready`. Each requirement is cited **exactly once across the epic** — 21 of 21 — and the ten agent-testable criteria are each in a story; `CA-10` is already ticked and `CA-11` is the owner's at the end. **The order is not a preference.** `#199` carries `RF-1` and must be the **first implementation commit**, because `CA-3` reads the repository's history and fails unless the frozen constant's commit is an ancestor of the commit adding the module that fits a model — the one requirement here that a story order can destroy and no later work can repair. **`RF-1` does not land in one place**: parts 1 and 2 are `#199`, part 3 — the floor's row first in `ops/experiments/` — is `#205`, where the record comes to exist, and that is said in the epic rather than discovered, since a requirement cited once is not always a requirement satisfied once. `#199` guarantees the **commit** order and `#205` the **run** order, which are different properties. `#196` is named in three stories as a collision to expect and **not** to fix in them |
> ***The rows above read oldest first, which they did not until 2027-01-01.*** The first two were written that way and every amendment after them was inserted on top, so the table told the day backwards from its third row on. It is reordered to match `PRD-003` and `PRD-004`, whose histories read oldest first, and no row's text is changed. **The order the five decisions were answered in is `D`, `B`, `C`, `E`, `A`** — `D` first because it had a deadline, `A` last because it needed a reading — and that is now what the table shows.