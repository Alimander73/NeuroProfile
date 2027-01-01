---
date: 2027-01-01
type: note
refs: [PRD-005, Q-004, Q-011, Q-019, C-1, DS-003, "#195"]
---

# The scenario table read first-hand: the 0.269 is four modalities and five label spaces, and none of the five is our problem

`2027-01-01T1335` held `PRD-005` §8 `A` because two documents in force described the 0.269
differently and **what the five class scenarios are was recorded nowhere here**. The owner
authorised the reading. It has run, and it settles more than the question it was run for.

## What was fetched

```bash
curl -sS -A "neuroprofile-doc-reader/1.0" \
  -o fulltext.xml \
  "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13405904/fullTextXML"
```

| | |
| --- | --- |
| Source | Booth, Mehmood and Zeinali (2026), *Bioengineering* **13**(7), 820 |
| Route | Europe PMC REST, open-access full text, `PMC13405904` |
| Bytes | **257,896** |
| `sha256` | `ba279a144a8a766b53b13d4f88451f67861ba98714f79b66efeef2fbb06275d2` |
| Licence | **CC BY**, © 2026 the authors, Licensee MDPI |
| Fetched | 2027-01-01, into the session scratchpad, **never into this repository** |

Into a scratchpad directory of its own and read with `python3 -I`. **What is recorded below is the
tables' data and the facts of the protocol, not the paper's prose**: the licence permits
reproduction with attribution, and recording figures rather than sentences is the narrower thing
that serves the purpose.

## Table 3 — the five class scenarios, which nothing here had

| Scenario | Classes | Label space |
| --- | --- | --- |
| `all_bins` | **8** | baseline + Q1…Q7 |
| `omit_easiest` | **7** | baseline + Q2…Q7 (Q1 dropped) |
| `omit_hardest` | **7** | baseline + Q1…Q6 (Q7 dropped) |
| `4class_omit_hardest` | **4** | baseline + low (Q1–Q2) + medium (Q3–Q4) + high (Q5–Q6); Q7 dropped |
| `low_high_omit_hardest` | **3** | baseline + low (Q1–Q3) + high (Q4–Q6); Q7 dropped |

**Every one of the five includes `baseline` as a class.** Four of the five discard at least one
difficulty band.

## What the 0.269 is, decomposed

Table 4 gives best-balanced accuracy by modality and protocol, each cell a mean across the five
class scenarios. The group-holdout column:

| Modality | Group-holdout |
| --- | --- |
| Fused | **0.309** |
| EEG | **0.277** |
| Pupillometry | **0.267** |
| ECG | **0.222** |

*Arithmetic, not measurement:* `(0.309 + 0.277 + 0.267 + 0.222) / 4 = ` **0.26875**, which is the
**0.269** this repository has carried as floor 3 since `Q-004` closed. So the figure is a mean
across **four modalities and five label spaces**, two of the modalities being ones this project
does not read at all and one of them — ECG — being the paper's own weakest throughout.

And each cell inside that mean is **the best of eleven candidate models**, with per-fold selection by
inner 3-fold stratified cross-validation over up to six sampled configurations. *"Mean best balanced
accuracy"* is best-of-eleven first, averaged after.

## The per-cell EEG numbers, which are the comparable ones

Table A5, EEG × group-holdout, as far as the fetched full text carries it:

| Scenario | Classes | Best model | Balanced accuracy |
| --- | --- | --- | --- |
| `all_bins` | 8 | random forest | **0.170** |
| `omit_easiest` | 7 | **logistic regression** | **0.201** |
| `omit_hardest` | 7 | random forest | **0.201** |

**Not obtained:** the `4class_omit_hardest` and `low_high_omit_hardest` rows. The fetched XML's
Table A5 carries **36 of the 60 cells** — three scenarios × four datasets × three protocols — and
the main text states the table holds all sixty. That gap is recorded rather than filled by
inference. From the main text, the strongest group-holdout cell of the whole run is **fused +
support vector machine, `low_high_omit_hardest`, 0.500**.

## What this settles, and what it overturns

1. **`Q-011`'s *"0.269 … is a seven-class figure"* is wrong.** It is a mean across five label spaces
   of 8, 7, 7, 4 and 3 classes and across four modalities.
2. **`Q-011`'s *"the reference pipeline does not create such a class either"* is also wrong**, and
   the half of it that was measured is right: no **events file** carries `baseline` in
   `difficulty_range` — that stands, measured over all 18 — but the **analysis pipeline constructs
   the class**, in all five scenarios. The repository inferred from the absence in the files to an
   absence in the pipeline, and the pipeline is where it lives.
3. **No scenario matches `PRD-005`'s label.** Ours is the seven Q-value bands **without** baseline;
   theirs are baseline + 7, baseline + 6 twice, baseline + 3 groups and baseline + 2 groups. So
   there is **no single-cardinality external figure for our problem**, under `A1` or `A2`.
4. **The honest comparable is far below 0.269.** EEG-only group-holdout at the cardinalities nearest
   ours is **0.201**, and **0.170** at eight classes. The 0.269 is lifted by the 3- and 4-class
   scenarios and by three modalities, one of which beats EEG (fused) and two of which do not.
5. **An asymmetry nothing here had recorded.** Floor 3 is a **best-of-eleven with inner-fold
   selection**; `PRD-005` `RF-5` and §8 `E` fit **one model with every value frozen and no selection
   at all**. The referent's EEG set is **13 participants** — 16 of 18 survive its QC gate, `sub-006`
   and `sub-008` rejected outright, then `sub-011`, `sub-013` and `sub-020` excluded for EEG — against
   our **18**, and **153 EEG features** against our 95.

## What it does not touch

- **Seven classes stands.** `Q-011` decided the label on the measurement in point 2's first half,
  not on the 0.269. `PRD-005` is unaffected on this point and §1 says so.
- **The floor is not withdrawn and `Q-004` is not reopened.** A result that fails 0.269 still fails
  it. What this reading changes is **what the number is**, not whether it is cited.
- **`D`, `B` and `C` are unaffected.** None rests on the figure's cardinality. One incidental
  agreement is worth noting and claims nothing: the referent's own best EEG group-holdout model at
  seven classes was **logistic regression**, which `B1` chose for reasons that had nothing to do
  with it.

## What is now the owner's, and it is more than `A`

**How floor 3 is cited** — as 0.269, or as EEG-only 0.277, or as the per-cell 0.201 at the nearest
cardinality, each with its own protocol — is a change to `Q-004`'s third floor and therefore his.
It is put to him with `A` rather than decided here. The candidates and what each costs are in
`PRD-005` §8 `A`.

**Not carried anywhere yet, deliberately**: `DS-003`'s datasheet and `Q-004` still describe the
figure as this repository has described it since 2026-12-08. They are not edited here, because
editing a closed question's figure is not an agent's to do and the datasheet's own caption was
already right. What they need is the owner's decision on the point above, and then one pull request
that carries it to both.
