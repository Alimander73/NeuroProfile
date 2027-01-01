---
date: 2027-01-01
type: milestone
refs: [PRD-005, Q-011, Q-004, Q-002, Q-005, RF-6, CA-10, "#195"]
---

# The label keeps its seven bands, and `PRD-005`'s five decisions are all answered

**The owner answered §8 `A` with option A1** — `DS-003`'s seven Q-value bands, as `Q-011` left them.
It is the fifth and last of the five, and `RF-6` stops being an inheritance and becomes a decision.

## It is not the recommendation the section carried

§8 `A`'s recommendation said *the reason is floor 3 and nothing else*, and rested on the 0.269 being
a seven-class figure. **Floor 3 turned out to be no reason at all, in either direction**: the 0.269
is a mean across five class scenarios and four modalities, and **no scenario matches seven Q-value
bands without a baseline class**, so no cardinality makes the comparison like-for-like. The answer
had to be made on something else.

## What it was made on instead, which is measured

*(Arithmetic over the referent's own five 6 s figures and the chance level of each label space. Not a
measurement of anything in this repository, and the protocol of those five figures is not established
by what was read.)*

| Label space | Classes | Chance | Figure | ÷ chance |
| --- | --- | --- | --- | --- |
| `all_bins` | 8 | 0.1250 | 0.230 | **1.84×** |
| `omit_easiest` | 7 | 0.1429 | 0.238 | **1.67×** |
| `omit_hardest` | 7 | 0.1429 | 0.247 | **1.73×** |
| `4class_omit_hardest` | 4 | 0.2500 | 0.399 | **1.60×** |
| `low_high_omit_hardest` | 3 | 0.3333 | 0.505 | **1.52×** |

**Collapsing the label space roughly doubles the headline figure and leaves the distance above chance
no better.** A reduction buys appearance and not discrimination — and **`Q-004`'s floor 1 is the
floor that exposes it**, chance moving from 14.29 % to 33 % with the cut. This is the first concrete
instance this repository has of what the floors are for.

**Both alternatives were live.** Eight classes were measured out by `Q-011` in all 18 events files.
A reduction had, by the time he answered, **a published boundary** — `low (Q1–Q3) / high (Q4–Q6)`,
from the same Table 3 — so A2 was answerable and not blocked on a missing fact. It was not taken.

## A1's cost, written into `RF-6` and not into a paragraph nobody re-reads

`B` and `C` made it exact. Seven classes over 95 per-channel features is **7 × 95 + 7 = 672
parameters** fitted on **~1,178** training rows per fold — the 1,247 survivors less one participant's
share; *per-participant counts are not uniform and were not read* — which is **0.57 parameters per
row**, against 288 and 0.24 at three classes. `RF-19`'s `C=1.0` is frozen blind and `RF-20` states
that nothing may be tuned to compensate. On the test side each participant contributes about **ten
epochs per class**, so each of the seven recalls rests on roughly a decade of epochs.

**If the first result lands near chance, `RF-6` is why**, and that is accepted as the price of a
first figure that is honest rather than good.

## Where `PRD-005` stands

**All five answered, each before any module fits a model and before anything here computed a score** —
D1 (the frozen floor), B1 (the estimator), C1 (the feature set), E3 (the shape of selection) and A1
(the label). Twenty-one requirements, seven non-functional, twelve criteria.

**`CA-10`'s condition is satisfied and `CA-10` is not ticked.** It is owner-only, and
`definition-of-done.md` records an owner's tick as **a comment from him on the pull request**: a chat
is not the repository. **Moving the PRD out of `draft` is `workflow.md` step 3 and his.** It stays
`draft`, and nothing is merged.

One thing is still outstanding outside this PRD: **`#196`**, the caveats in `features.py` and
`provenance.py` that name the superseded 0.269 on every reported row. Until it lands, the figure a
reader meets is not the figure in force.
