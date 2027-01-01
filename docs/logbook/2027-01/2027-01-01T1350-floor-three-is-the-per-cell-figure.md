---
date: 2027-01-01
type: decision
refs: [Q-004, Q-011, Q-019, C-1, PRD-005, PRD-003, DS-003, "#195"]
---

# Floor 3 is the per-cell 0.201, and the figure it replaces was in force in seven places

**The owner amended `Q-004`'s third floor on 2027-01-01**, from three candidates put to him after
the publication's scenario table was read first-hand that day
(`2027-01-01T1342-the-scenario-table-read-first-hand.md`):

> **Floor 3 for `DS-003` is `0.201` balanced accuracy, EEG alone, group-holdout** —
> leave-two-participants-out × 5, a **seven-class** scenario that includes a `baseline` class with
> one difficulty band dropped, the **best of eleven models** with per-fold inner 3-fold selection,
> **13 of the 18** participants, **153** features, 6 s windows — cited with that protocol and with
> `Q-019`.

The candidates were the **0.269** as it stood, the EEG-only scenario mean **0.277**, and this. The
figure is read from two cells that agree: `omit_easiest` (logistic regression) and `omit_hardest`
(random forest), both **0.201**. At eight classes the same column gives **0.170**.

## Why the per-cell figure

A floor that averages in **pupillometry and ECG** is not a floor for a pipeline that reads neither —
and the 0.269 is exactly that: *(arithmetic)* Fused 0.309, EEG 0.277, pupil 0.267, ECG 0.222 →
**0.26875**. A floor that averages a 3-class scenario into a 7-class one is not a floor for either.
Each cell inside it is also a maximum over eleven models.

**What the choice costs is written into the requirement rather than left out of it.** `0.201` is
still a **maximum over eleven models** where this project will fit **one**, frozen; and **no
scenario matches seven Q-value bands without a baseline class**, which is what `Q-011` leaves this
pipeline with. It is the nearest honest number and not an equivalent one, and a result that clears it
has not matched the referent.

## Where it had to be carried, and why that is the interesting part

The figure was **in force in seven documents**. A number that is the contract in seven places is
wrong in seven places at once, so all seven moved in one pull request:

| Document | What it said | What it says now |
| --- | --- | --- |
| `Q-004` | floor 3 is 0.269 | amended, with the decomposition and the three candidates; the rule itself is not edited |
| `validation-protocol.md`, `C-1` *Reporting* | 0.269 with its protocol | 0.201 with the full protocol sentence, `Q-019` unchanged |
| `definition-of-done.md` | *"— **0.269** for `DS-003`"* | 0.201 with its clauses, and *not* the 0.269 |
| `current-state.md` | the published 0.269 | replaced, per that file's own rule that a correction replaces the claim |
| `CLAUDE.md` | the published **0.269** | the published **0.201** (EEG, per cell); canon now 4,698 B of 5,000 |
| `DS-003`'s datasheet | figure to beat 0.269 | the three tables decomposed, condition of use 2 amended |
| `docs/README.md` | 0.269 in the `Q-004` narrative | the amendment appended to it |

**`Q-019` travels unchanged.** The amendment changes which cell of that run is cited, not the run:
it is the same pipeline on the same `ds007262` v1.0.6, whose EEG the dataset's own `CHANGES` records
as scaled by 10⁶.

**What is not edited, on purpose**: the rule inside `Q-004` (amendments sit beside closures here,
they do not replace them), `Q-011`'s closure, and every PRD history row and logbook entry that names
the 0.269 — those are records of what was true when they were written, which is what
`logbook/README.md` says they are.

## The consequence that is code, reported and not fixed

`src/neuroprofile/signal/features.py` and `src/neuroprofile/signal/provenance.py` carry caveat
sentences naming the **0.269**, and `tests/test_provenance.py` and `tests/test_features.py` assert
that string. Those sentences reach a reader on **every reported row**.

**They are not wrong about what they say.** They concern `RF-17`'s reconstruction of the referent's
`cur - base` operator — *a result compared with the published figure has to be computed on that
reconstruction* — and not the floor. What is now stale is the **number they name**, which is no
longer the number floor 3 cites.

Fixing it is a **story**: `PRD-005` §3 consumes that layer rather than modifying it, and the brief
this PRD was written under implements nothing. It is reported here in the shape `PRD-004` reported
`#155` — named, with what it is and what it is not, and left for an issue.

> ***Addendum, same day, after the owner read this***: opened as
> [`#196`](https://github.com/Alimander73/NeuroProfile/issues/196), labelled `bug` and
> `documentation`. The issue carries the sites, the two tests that pin the string, what the fix must
> keep intact, and one thing it asks be **checked rather than assumed** — `features.py` says the
> published figure was *obtained from the referent's own feature*, which with **153 features** and
> **the best of eleven models** is looser than this repository's standard. **Until it lands, the
> figure a reader meets on a reported row is not the figure in force**, and that is said in
> `current-state.md` rather than left to whoever next reads the caveat.

## What is still open

**`PRD-005` §8 `A`** — seven classes or a reduced problem — **is still open.** This decision settled
how the floor is cited, not whether the label keeps its seven bands, and the reading took `A`'s
original argument away without supplying the answer: there is no scenario matching this pipeline's
label, so no cardinality makes the comparison like-for-like. `E` is open too. `CA-10` is not met and
`PRD-005` stays `draft`.

**Nothing was measured or fetched for this entry.** Every figure is from the reading recorded at
`2027-01-01T1342` with its digest, or is arithmetic over it and labelled as arithmetic.
