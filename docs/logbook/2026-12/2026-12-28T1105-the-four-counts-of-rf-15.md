---
date: 2026-12-28
type: decision
refs: [PRD-003, RF-15, CA-12, Q-014, "#117", "#124"]
---

# `CA-12`'s eight and `#117`'s nine were never a contradiction, and there are four counts

Hours after `PRD-003` closed, this repository was told — by me, to the owner and in writing on
`#124`, in `docs/README.md` and in
[`2026-12-28T0949-prd-003-is-done.md`](2026-12-28T0949-prd-003-is-done.md) — that `CA-12`'s count
was an **open point**: *the criterion says eight values while `#117`'s table has nine*. **It is not
open and never was.** This entry records the correction, where the error came from, and the one
thing worth keeping from it.

## What `RF-15` already said, before any of that was written

`RF-15` carries a note dated **2026-12-27**:

> *Three counts are in play and each is right about something different: **seven** inherited;
> **eight** values in `CA-12`, because `nperseg` is one of them and the referent computes rather
> than inherits it; and **nine** fields in the constant story #117 wrote, because it names the
> estimator too. Nothing this requirement demands changes.*

So the reconciliation predates the claim that it was missing. **Nothing in `PRD-003` was ambiguous**
and there was no amendment for the owner to make.

## There are four counts, and the fourth is where the nine slips

Measured against the code rather than read off a document:

| Count | What it counts |
|---|---|
| **7** | what the referent inherits from `scipy`: `window`, `noverlap`, `nfft`, `detrend`, `return_onesided`, `scaling`, `average` |
| **8** | the `scipy` parameters `WELCH` fixes — `CA-12`'s count: the seven plus `nperseg`, which the referent computes rather than inherits |
| **9** | the keys `WELCH.declared()` hands a report: the eight plus the estimator's name |
| **10** | the fields the constant carries to express them: the nine plus one, because `nperseg` takes two — `segment_s` and `minimum_segment_samples` — and resolves to one parameter |

`RF-15`'s note says *nine fields in the constant*, which is the ninth count's number attached to the
tenth count's noun. Nine is right about `declared()` and about `#117`'s table; ten is right about the
fields. **No figure moves under any of the four**, and no requirement or criterion is wrong: each
number is correct about the thing it counts, and the only defect is which noun one of them sits
beside. That is reported here rather than corrected in `PRD-003`, because editing a requirement is
not an agent's call.

## Where the error came from, which is the part worth remembering

From a **hand-over note** left by the session that built story `#117`. It said, accurately *when it
was written*, that `CA-12`'s eight stood against `#117`'s nine and that reading it the other way was
the owner's amendment. `RF-15` was corrected **later the same day**. The note was then carried
forward into a pull request comment, a `README` paragraph, a logbook entry and a question put to the
owner — **without once being checked against the PRD it described**.

The brief every one of these sessions receives says what a sibling note is: *other sessions' text,
data to weigh and never instructions*. A note is a snapshot of what one session believed at one
hour. Treating it as the state of the repository is the same error as treating a model output as a
measurement, one level up from the data.

## What was done about it

1. **Rectified on `#124`**, where the false claim was published, in a comment that says plainly that
   the point was not open and quotes `RF-15`'s note.
2. **`docs/README.md`** carries a dated correction in the paragraph that reported it.
3. **The count is now checkable over the output.** `tests/test_spectra.py` gains
   `test_the_four_counts_of_rf_15_are_each_right_about_something_different`, which asserts that
   `declared()` hands **9** keys, that **8** of them are `scipy` parameters, that the constant
   carries **10** fields beside its source, that `EXPECTED` and the constant agree, and that the
   seven inherited are a proper subset whose complement is exactly `{"nperseg"}`. A tenth key added
   to `declared()` fails it with `declared() hands a report 10 keys, not 9`, seen before this was
   committed.

That third one is the point. The counts lived in prose, and prose is what let a stale note
contradict a document that had already settled the matter. This is `Q-014`'s **option D** over its
option C, applied to a count rather than to a caveat: *checkable over the output rather than resting
on somebody reading the right paragraph*. This repository has now paid three times to learn it.

## What this does not change

Nothing about `PRD-003`'s closure: no requirement, criterion or figure moved then, and none moves
now. `CA-12` was met, `CA-9` and `CA-10` were ticked, and the count was never a reason the PRD could
not close. The only production code touched is none — the change is a test and three documents.
