---
date: 2026-12-23
type: decision
refs: [PRD-003, Q-017, Q-007, Q-012, RF-6, RF-10, RF-14, CA-11]
---

# `PRD-003` is brought into line with `Q-017`, which closed against the reading it applied

`PRD-003` was drafted this morning applying `Q-007`'s rule **per epoch** and saying so in `RF-6`,
with the consequence written down rather than left to be found: **the reference window — the divisor
of every per-participant feature — is judged by nothing.** §8 recommended giving that reading a
number instead of deciding it inside a PRD, on `Q-016`'s precedent.

It got one, was measured, and **closed against the reading, the same day**. `Q-017` is closed with
option **D** and option **B**'s consequence, and its own closure says what this entry discharges:
*"`PRD-003` must be brought into line before it merges… merging it unchanged would put a
contradiction into `main`."*

## What changed in the document

Requirements are never renumbered, so nothing above moves:

| Change | What it carries |
| --- | --- |
| **`RF-14`**, new | The reference window fails above **100 µV RMS** or above **350 of its 15,000 samples**, and a participant whose footing fails falls back to `RF-10`'s floor, **named per participant**, and is **not excluded** |
| **`CA-11`**, new | The divisor is judged, and judged **in its own unit** — including the test that fails if `Q-007`'s 35 is carried onto the 15,000-sample window |
| **`RF-6`**, amended with a dated note | It governs **epochs**, and is no longer the whole of the rule. Its thresholds, its counting and the 13 of 1,260 are untouched |
| **`RF-10`**, amended | The floor has a **second caller**, and that one is not a choice anybody makes |
| §2, §3, §7's `Q-017` row, §8 | The row says `closed`; §8 keeps the superseded reading **as a record of why it was applied** rather than deleting it |

## The part worth remembering, because it is a unit error and not a judgement call

`Q-007` wrote its two thresholds in one sentence because in a 1,500-sample epoch they fit in one.
They are **not the same kind of quantity**, and a window ten times longer is where that stops being
invisible:

- **100 µV RMS is a mean of squares.** It does not grow with the window, so it **transfers
  unchanged**.
- **35 dropped samples is a sum.** It does grow, so it **must be rescaled** — the same **2.3 %**,
  which is 350 of 15,000.

So `Q-017` **does not contradict `Q-007`; it translates it.** Carrying 35 onto the reference window
is not the same criterion applied faithfully, it is a criterion **ten times stricter** applied by
accident — and that is the whole of what the measurement's *"14 of 18 footings clear 35"* meant,
since every one of the eighteen sits below **1.1 %** of its own length. `CA-11` is written so that
this specific mistake fails a test, with its cost beside it: the error fails 14 of 18 footings, the
rule fails none.

## One reading applied and marked as one, in `RF-14`

The threshold is written as the **absolute 350** the owner wrote. `PRD-002`'s `RF-10` truncates
`sub-003`'s reference to **14,999 samples**, where the same 2.3 % is **349.98**. The two readings
differ by **at most one sample**, every footing sits below half the limit on either, and this PRD
applies the absolute figure **and says so** rather than quietly rescaling per window behind the
owner's sentence. The same treatment `RF-6` already gives to the RMS being one figure over the
nineteen channels rather than one per channel.

## What this does not claim

Carried from the closure rather than softened: **zero of eighteen over a threshold is not a quality
certificate.** An RMS is one number for a whole 60 s window and for all 19 channels at once, so it
cannot see a brief artefact or one bad channel diluted by eighteen good ones — which is exactly how
a **1,390.9 µV** epoch lives inside a recording whose footing reads **50.57 µV**. `RF-14` carries
that sentence into every table instead of leaving it in a document.

And `D` costing nothing is **a fact about `DS-003`**. The next dataset decides for itself.

## Housekeeping in the same change

`main` was merged into this pull request's branch — never rebased — so #110 stops being behind:
#108, #111, #113 and #114 all landed while it was open. `PRD-003` stays **`draft`**, `epic: null`,
no story cut, and §8's four questions for the owner are untouched: this change answers none of them.
