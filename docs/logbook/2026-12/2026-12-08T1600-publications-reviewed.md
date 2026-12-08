---
date: 2026-12-08
type: decision
refs: [Q-001, Q-002, Q-004, DS-001, DS-002, DS-003]
---

# The three publications, read before the verdicts — and every sheet was wrong about something

## Why this was done

The owner was asked whether to give the three dataset verdicts now, with the specification's §6
requirement to review the publications declared as a waived gap, or to close that gap first. The
answer was **read first**.

That was the right call, and not marginally. Each of the three sheets contained at least one claim
the publication contradicts, and one of them was a claim of absence that turned out to be a failure
of searching.

## What each publication is

| Dataset | Publication | How much was read |
| --- | --- | --- |
| `DS-001` | Kotyusov, Kasanov, Zaitseva, Kotchoubey, Pavlov (2026), *One digit too many: brain rhythms and autonomic responses at the limits of working memory capacity*, bioRxiv, CC-BY | **Abstract only** |
| `DS-002` | Hinss *et al.* (2023), *Open multi-session and multi-task EEG cognitive dataset for passive BCI applications*, Scientific Data 10:85 | **Full text** |
| `DS-003` | Booth, Mehmood, Zeinali (2026), *Benchmarking Multimodal Workload Classification: Effects of Modality, Validation Protocol, and Segmentation Contrast on an Open Graded-Arithmetic Dataset*, Bioengineering 13(7):820 | **Full text** |

### How they were obtained, since two of three blocked the direct route

| Route | Result |
| --- | --- |
| `nature.com` for `DS-002` | HTTP 303 to an identity-provider login page |
| `doi.org` → `biorxiv.org` for `DS-001` | HTTP 403; Cloudflare challenge on the article page, the JATS source **and** a real browser |
| Europe PMC REST | 503, then available; indexes the preprint as `PPR1358845` with `inEPMC: N`, `hasPDF: N` |
| **PubMed Central via NCBI eutils** | **Worked for both peer-reviewed papers**: `PMC9918545`, `PMC13405904` |
| **`api.biorxiv.org/details/biorxiv/<doi>`** | **Worked for the preprint's metadata and abstract** |

Worth keeping: *when a publisher blocks automated access, the open-access deposit usually does not.*
Scientific Data and Bioengineering are both open access, and both were readable in PMC. The one
that stayed shut is the preprint, which is the only one not in PMC.

## The corrections, in order of how much they change

### 1. `DS-003` has a publication. The sheet said it had none.

The sheet read: *"It is the only candidate of the three with no dataset publication identified."*
One web search on the two authors' names and the accession number found Booth, Mehmood and Zeinali
(2026) — **by Liam Booth, one of the dataset's own two authors.**

It is not a dataset descriptor, so the gap was real in kind: nothing independently describes the
acquisition protocol. But the sentence as written was **a fact about the search, reported as a fact
about the world**, and that is the worst of the four corrections here.

And it is the most useful of the three papers. It evaluates three generalisation targets and keeps
them apart:

| Protocol | Mean best-balanced accuracy | Our equivalent |
| --- | --- | --- |
| Within-participant | 0.382 | no claim licenses it |
| Pooled-stratified | 0.321 | **the split C-1 forbids** |
| Group-holdout (leave-2-out × 5) | **0.269** | **C-1** |

Its authors include the middle row deliberately: *"explicitly included here as a controlled
illustration of how ignoring the participant grouping when splitting samples inflates apparent
performance"*, and *"group-holdout … are the only protocol whose scores can be cited as evidence of
subject-independent generalisation."*

So on a dataset in this portfolio, the leakage C-1 prevents is worth **about 5 points of balanced
accuracy**, and a within-participant protocol about **11**. That is the justification for
`validation-protocol.md`, measured and published, and it was behind a search not run the first time.

It also **preprocesses inside the fold** — median imputation, quantile clipping, robust scaling and
zero-variance filtering, all within each fold. A worked example of the one control this repository
has as a rule and not as an assertion.

### 2. `DS-002`'s demographic contradiction is resolved, and no number was wrong

The sheet recorded `female=11, male=18` against 15 subjects, and concluded *"one of those three
numbers is wrong and this review cannot say which."*

None is wrong. The study retained **29** participants of 35 recruited; 11 + 18 = 29. The MOABB
derivative exposes 15 of them and **carried its parent's demographics**.

That is a better finding than an arithmetic error, and a more dangerous failure mode: a derivative
inheriting a field that no longer describes it, where every individual number is plausible. It also
means the demographics of the 15 actually exposed are **unknown**.

### 3. `DS-002`'s three difficulty levels are three different tasks

Easy is system monitoring + tracking. Medium adds resource management. Difficult adds
communications **and** makes tracking harder. So a classifier separating the three may be detecting
which subtasks are present — different motor demands, and an auditory channel in the hardest
condition only.

The authors raise it themselves, explaining why MATB-II outscored the N-back: *"may be the result of
an increased activity of the sensory-motor areas depending on task difficulty. In the N-back task,
it is expected, that all conditions result in the same amount of motor activity."*

No sheet had recorded this. It does not disqualify the dataset; it disqualifies the unqualified
sentence "the model detects workload" on it.

### 4. `DS-001`'s adaptive design was mischaracterised — by me, in the other direction

The sheet called it *"the main risk"*, *"confounded with ability by construction"*, and said the
design *"makes the most interesting label the least interpretable."*

The contrast is **span versus span+1**, where span is the length at ~70% correct full-sequence
recall. Both levels are defined against that person's own capacity, so "overload" means *one item
past your own limit* for everyone. The individual normalisation is not a confound that survived the
design — it **is** the design, and it is the quantity this project exists to study: load relative to
the individual's capacity.

What is genuinely unavailable is any claim about *absolute* demand. And the residual risk is a
**feature** decision, not a split decision: absolute sequence length as a feature would let a model
learn the participant instead of the state.

That judgement is withdrawn in the sheet rather than quietly softened, because it was the single
strongest argument it offered against the largest candidate.

### 5. Both readable studies collected a subjective measure. `Q-002` said none did.

`Q-002` read: *"Not one of the three has a self-report label … not as a weak result, as no result."*

`DS-002` administered the **Rating Scale Mental Effort after every task in every session**, plus the
Karolinska Sleepiness Scale three times a session — in the **original Zenodo release**, not the
derivative. `DS-001`'s abstract reports that *"subjective mental demand increased"*.

The error was the same shape as `DS-003`'s: a statement about *the files reviewed* written as a
statement about *the studies*. The corrected version is more useful, because it turns a dead end
into a decision about **which release to take**.

And the RSME carries a measured argument for C-2: it *"decreased"* across sessions while rising with
difficulty. The same nominal difficulty does not feel the same in week three as in week one.

### 6. The published figure everyone would cite for `DS-002` is not a baseline for us

**69.40% ± 12.50%** on MATB-II 3-class, Riemannian MDM. The split: *"divided into training and
testing sets using a 5-fold cross-validation procedure"*, with no participant grouping, analysed
per participant. **Within-participant** — the split C-1 forbids.

Cited without its protocol it would make any cross-participant result of ours look like a
regression. `Q-004` now carries every published figure with the protocol that produced it, which is
what that question asked for in the first place.

## What was not done

- **`DS-001`'s Methods were not read**, and cannot be by any route available: bioRxiv blocks
  automated access and the preprint is not in PMC. Its staircase rule, condition order, subjective
  instrument and exclusion criteria rest on an abstract, and every statement drawn from it is marked
  as unverified. This is the one remaining §6 gap, and it is much narrower than the original.
- **No verdict was filled in.** All three `Decision` sections still read *pending the owner*.
- The trivial baselines (majority class, single band-power feature) are still uncomputed — the half
  of `Q-004` that no publication can supply.

## What was measured

| Claim | Command |
| --- | --- |
| Contract and suite pass, 116 tests | `uv run --frozen pytest -q` |
| Lint clean | `uv run --frozen ruff check .` |
| The preprint's identity, twice, independently | `api.biorxiv.org/details/biorxiv/10.64898/2026.11.01.763481`; Europe PMC `TITLE:"One digit too many"` |
| Both peer-reviewed papers' full text | `eutils.ncbi.nlm.nih.gov/.../efetch.fcgi?db=pmc&id=9918545`, `id=13405904` |

## The pattern, now five times in eleven days

A claim of absence (`DS-003` has no publication), a claim about files presented as a claim about the
world (`Q-002`'s self-report), and a judgement stated more confidently than its evidence
(`DS-001`'s adaptive design). The link checker that could not fail, the guard whose wiring nothing
asserted, the stacked pull request that would have reported success, the fact settled in one place
and stale in four — and now this.

The common element is not carelessness. It is that **the artefact looked complete**. A datasheet
with every field filled in reads as reviewed. The specification's §6 requirement existed precisely
to catch this, it was recorded as a declared gap rather than closed, and the owner closing it caught
four errors in three documents.

**Working rule, recorded:** a sheet may say *"not found"* only with the search that failed written
beside it. *"No publication is named by the dataset"* is a fact. *"There is no publication"* is a
claim about the world, and it needs more than one `dataset_description.json`.

## Pending, and who decides

| Pending | Owner |
| --- | --- |
| The three verdicts, which is all `Q-001` waits on — now with the publications read | the owner |
| Whether `DS-002` is taken as the **MOABB derivative** or the **original COG-BCI release on Zenodo**: the release has 29 participants, 3 sessions, 4 tasks and the RSME label; the derivative has 15, 2, 1 and none | the owner — this is a change of dataset, not a change of version |
| Whether to pursue `DS-001`'s Methods through a route this project does not have | the owner |
| `mypy`, branch protection, the preprocessing-leakage control | unchanged from `2026-12-08T1500` |
