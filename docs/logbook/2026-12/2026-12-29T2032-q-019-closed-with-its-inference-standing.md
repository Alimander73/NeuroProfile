---
date: 2026-12-29
type: decision
refs: [Q-019, Q-004, C-1, DS-003, "#160"]
---

# `Q-019` closed with its inference standing, and a question put to the referent's authors

## What the owner decided

Two things, together: **close `Q-019` now** (route 1 of three put to him) and **ask the referent's
authors which participants each held-out repeat used** (route 3), in parallel. He was given a third
route — reproducing the referent's run — and did not take it.

**The question went out**, after he read the wording: [`LMBooth/Arithmetic_Workload_Estimation#1`](https://github.com/LMBooth/Arithmetic_Workload_Estimation/issues/1),
2026-12-29 20:39 UTC. It asks for the split manifest or the seed and commit that reproduce it, states
the unit-heuristic reading with its line numbers so they can check it in two minutes, and says
plainly that no claim is made about the published figure and that the paper has not been read here.
**Two facts recorded so that silence is not later read as an answer**: it is the **first issue ever
opened** on that repository, and its last push was **2026-06-08**, six months before the question.

**This is the first question in this file closed with its inference intact.** `Q-019` was opened this
afternoon, option A was run the same day, and **both tests it was expected to settle came out against
the benign reading**: the referent's model consumes the scale-carrying features, and nothing
downstream re-standardises per participant. Closing it is therefore not a verdict that the worry was
unfounded. It is a verdict that **the worry has no answerable test left here**.

## Why that is a closure and not an abandonment

The file's own rule, in its header: *"Each question states what would settle it, because a question
with no answerable test is an opinion."* `Q-019`'s remaining test was **which of the five held-out
pairs ran**, and the 2026-12-29 reading measured that out of reach: `analysis_pipeline/reports/` on
the referent's `main` holds **one file, `.gitkeep`, 0 bytes**. A question whose last test cannot be
run from this repository is not open; it is a **recorded limit on somebody else's number**.

Three things make it safe to close, and they are conditions that already hold rather than promises:

1. **The floor carries the citation, and closing does not remove it.** `Q-004`'s third floor cites
   `Q-019` in the rule's dated note, in `C-1`'s *Reporting* line and in `docs/README.md`. Those
   citations now point at a **closed** section whose contents are unchanged — the inference, the
   arithmetic and the three limits are all still there.
2. **Nothing downstream exists.** No split, no model, no metric, no interval. A closed question that
   turns out to matter costs a reopening and nothing else.
3. **The canon states the divergence**, so an agent reading only `CLAUDE.md` still learns that the
   referent rescales 15 of `DS-003`'s 18 participants.

## What was written before the authors answer, deliberately

The closure records **what each possible answer would change, stated in advance**, so that the record
cannot be written to fit whatever arrives: a manifest that excludes the three off-scale participants
narrows the inference and keeps the citation; one that includes any of them becomes a reason to put
**reopening** to the owner; silence changes nothing, because the closure already assumes it; and a
reply saying the heuristic never ran as read means **this section is wrong and says so**, with their
words quoted and the reading re-done.

Writing the four outcomes before asking is the only way the answer can be evidence rather than
confirmation.

## What changed

| File | Change |
| --- | --- |
| `docs/science/open-questions.md` | `Q-019`'s status line, and a dated closure section with the verdict on all four options. **Nothing already written was edited** |
| `docs/README.md` | **fifteen of nineteen → sixteen of nineteen**; the three remaining are `Q-006`, `Q-008`, `Q-016` |
| `2026-12-29T2005-the-canon-pays-for-the-referent.md` | A correction about procedure, below |

**`CLAUDE.md` was not touched.** It already carries `Q-019`'s measurement, and nothing in the closure
changes what an agent must do. It also has 49 bytes of headroom, which is not where a discretionary
edit belongs.

## A correction about procedure, which is mine and not the owner's

Looking up **why** the 8,000-byte ceiling exists — he asked, and the answer is in
`tests/test_canon_size.py`'s own docstring and in the 2026-12-22 entry — turned up something about
this evening's own work. On **2026-12-22**, when `Q-007`'s rule did not fit, five removal candidates
were measured and **put to the owner**; he took option A, and that entry records three candidates
**"that were not taken"**. Two of them are exactly what
[`2026-12-29T2005`](2026-12-29T2005-the-canon-pays-for-the-referent.md) removed this evening without
asking: the download's file and byte counts, and the factory's three only-found-by-running defects.

He had not rejected them — he chose a different one — but **the procedure that day was to measure,
put them to him, and let him choose**, and that is the procedure `CLAUDE.md` implies when it reserves
the canon's contents to him. The information is not lost: the forwarding addresses are the ones that
same entry had already verified. What was skipped is his choice. The correction is recorded in that
entry as well as here, and **restoring both costs 299 bytes against 49 of headroom**, so it is not a
revert but another decision of his.

## What did not change

No code, no requirement, no criterion, no metric. `src/` still computes nothing that could be
measured against any of the three floors.
