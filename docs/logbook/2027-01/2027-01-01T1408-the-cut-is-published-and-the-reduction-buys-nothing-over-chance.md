---
date: 2027-01-01
type: note
refs: [PRD-005, Q-004, Q-011, DS-003, "#195"]
---

# `A2`'s cut is published after all, and the reduction buys nothing above chance

Preparing `PRD-005` §8 `A` for the second time sent me back to the **same fetched file** — no new
fetch, same `sha256 ba279a144a8a766b53b13d4f88451f67861ba98714f79b66efeef2fbb06275d2` — for the one
thing the first reading did not record: **Table 3's mapping column**.

## The correction

§8 `A` said `A2`'s cut *"has no published basis unless the scenario table supplies one"*. **It
supplies two.** The sentence was written as a condition and the condition is now resolved, so the
answer is yes and the PRD carries the table.

| Scenario | Classes | Mapping |
| --- | --- | --- |
| `all_bins` | 8 | baseline; Q1…Q7 |
| `omit_easiest` | 7 | baseline; Q2…Q7 (Q1 dropped) |
| `omit_hardest` | 7 | baseline; Q1…Q6 (Q7 dropped) |
| `4class_omit_hardest` | 4 | baseline; **low (Q1–Q2); medium (Q3–Q4); high (Q5–Q6)**; Q7 dropped |
| `low_high_omit_hardest` | 3 | baseline; **low (Q1–Q3); high (Q4–Q6)**; Q7 dropped |

Band intervals: Q2 = 1.5–2.4, Q3 = 2.4–3.3, Q4 = 3.3–4.2, Q5 = 4.2–5.1, Q6 = 5.1–6.0, Q7 = 6.0–6.9.

**Neither cut is adoptable whole.** Both keep `baseline` as a class, which `Q-011` measured out of
this project's label space, and both **drop Q7**, a band this project holds. The *boundary* is
adoptable; Q7's placement stays ours and stays unpublished.

## The thing that is bigger than the cut

The same passage gives the referent's **five 6 s figures, one per scenario**: **0.230, 0.238, 0.247,
0.399, 0.505**, as the label space goes 8, 7, 7, 4, 3 — *"performance improved as the label space was
simplified"*, in its own words. **Which protocol those five are under is not established by what was
read**, so they are not floors and are not cited as any.

***(Arithmetic over those figures and each scenario's own chance level, not a measurement.)***

| Scenario | Classes | Chance | Figure | Figure ÷ chance |
| --- | --- | --- | --- | --- |
| `all_bins` | 8 | 0.1250 | 0.230 | **1.84×** |
| `omit_easiest` | 7 | 0.1429 | 0.238 | **1.67×** |
| `omit_hardest` | 7 | 0.1429 | 0.247 | **1.73×** |
| `4class_omit_hardest` | 4 | 0.2500 | 0.399 | **1.60×** |
| `low_high_omit_hardest` | 3 | 0.3333 | 0.505 | **1.52×** |

**The reduction roughly doubles the headline figure and leaves the distance above chance no better —
slightly worse.** On the referent's own numbers, collapsing the label space buys appearance and not
discrimination.

**This is why `Q-004` has a floor 1 at all.** Chance moves from 14.29 % to 33 % with the cut, so a
reduced result that reads far better is a result whose own first floor moved under it. A reduction
reported with its three floors cannot hide this; a reduction reported as a bare figure is exactly the
failure floor 1 exists to catch. **What the floors buy, this repository had not previously had an
instance of.**

## What this does not settle

**Nothing about `A`.** It removes one argument against `A2` (the unchosen cut) and supplies one that
is much heavier (the chance ratio), and both are the owner's to weigh. The figures are the
referent's, under a protocol this reading did not establish, and **nothing here was measured on
`DS-003`**: no network, no command against the dataset, no score anywhere in this repository.

**Nor does it touch `Q-011`.** The rest block is still not a class: that stands on the measurement in
all 18 events files.
