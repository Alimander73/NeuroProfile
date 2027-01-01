---
date: 2027-01-01
type: note
refs: [PRD-005, PRD-003, CA-12, RF-1, RF-20, "#195"]
---

# Seven amendments in one day, then the first end-to-end read: seven defects, none in a figure

The owner asked for `PRD-005` to be read whole. It had been amended **seven times in one day** — five
decisions, two corrections — each amendment written and checked against the paragraph it touched and
never against the document. **A document amended in layers is not a document anybody has read**, and
this is what one read found.

**Not one of the seven was a figure, a requirement or a decision.** Every one was a reference, an
ordering, or a sentence left standing past the fact that made it true. That is worth writing down as
plainly as the defects themselves: the amendments were individually sound and collectively left the
document inconsistent with itself.

## What was wrong

1. **§1 pointed at `RF-6` where it meant `RF-1`.** After quoting `Q-004`'s sentence about the floor
   being named before any score is read, it said *"`RF-6` below is this document's reason for
   existing"*. `RF-6` is the label; `RF-1` is the ordering requirement this PRD exists to carry. **The
   error was in the original draft**, survived seven amendments, and sent a first reader from the
   first page to the wrong requirement.
2. **`RF-n` collides between this PRD and `PRD-003`, on four numbers.** Here `RF-16` is *what it
   refuses*, `RF-2` *the split*, `RF-17` *no network* and `RF-15` *the digest*; there they are the 95
   figures, the five frequency bands, the log-ratio and the spectrum parameters. `RF-1` and `RF-20`
   cited the feature layer **bare**, so the references resolved to the wrong requirement of this very
   document — in the one document that opens with a section on keeping colliding words apart. §4 and
   §1 are now spelled out and **§1 carries the resolution rule** (*a bare `RF-n` is this document's*),
   which covers the bare references that remain in §8's record of how each question was asked.
3. **§1 still listed the 0.269** among the figures that are *"arithmetic over seven"*. It is
   arithmetic over five label spaces and four modalities, which the qualification directly below it
   had established hours earlier. Struck; chance and the majority class are unaffected.
4. **`CA-12` had landed between `CA-10` and `CA-11`**, which falsified §6's own opening sentence that
   *the last two are the owner's*. The owner-only pair is last again, and the out-of-order number is
   **explained rather than renumbered**, because a criterion's number is cited from outside this
   document.
5. **§8's amendment ran on into a stale clause** — *"which of them is still a question is said here
   and at each one"* — written when two were open. The three paragraphs of the original framing are
   kept as the questions were asked, with a sentence saying so and giving the order they were
   actually answered in: `D`, `B`, `C`, `E`, `A`.
6. **The history table read the day backwards from its third row on.** Its first two rows were
   written oldest-first and every amendment was then inserted on top, so it disagreed with itself and
   with `PRD-003` and `PRD-004`, whose histories read oldest-first. Reordered, no row's text changed.
7. **A claim of mine about the `RF-n` fix was too broad before it was scoped.** The first correction
   said *every* such reference was now spelled out; the references in §8 were not. Narrowed to what
   was done, with the rule stated in §1 to cover the rest — rather than left as a sentence that was
   true of two requirements and read as true of the document.

## What this says about the method

**Each amendment was checked; the document was not.** Every one of the seven ran the four commands
and the docs-contract suite, and all of them passed throughout — `test_docs_contract.py` checks that
links resolve, that frontmatter is complete and that filenames are well formed. **None of the seven
defects is of a kind it can see.** A reference to `RF-6` resolves fine as a string; a history table in
the wrong order is well-formed markdown; a stale clause is grammatical.

What caught them was reading the document from the top with nothing else open. **There is no
mechanism proposed here**, and that is the honest report rather than a gap left implicit: a test that
knew `RF-6` was the wrong requirement would have to know what the paragraph meant.

One thing looked cheap and is **not**: I wrote that the `RF-n` collision was mechanical — that a
document could be checked for bare `RF-n` references that also exist in a PRD it depends on.

> ***Corrected the same day, measured before the check was written, and the claim does not survive.***
> Every PRD numbers from `RF-1`, so every number shared with a dependency is ambiguous to a machine:
> such a check would flag **208 existing references** across `PRD-002`–`PRD-005` (40, 64, 18, 86),
> almost all correct. And the clean narrow variant — *a bare `RF-n` this document does not define* —
> **would have passed on all four of defect 2's references**, since `RF-16`, `RF-17`, `RF-2` and
> `RF-15` all exist in `PRD-005`. There is no check between *flags 208 correct references* and *flags
> nothing*: what made those four wrong was what the sentence meant, which is the same wall the other
> six hit. **So all seven are reading and none is mechanical.** The id collision is structural —
> fixing it means qualified or global requirement ids across five PRDs — and that is the owner's, open
> as [`#197`](https://github.com/Alimander73/NeuroProfile/issues/197) with the measurement in it.

## Unchanged

No figure, requirement, acceptance criterion or decision moved. `PRD-005` still has 21 requirements,
7 non-functional, 12 criteria, all five decisions answered, `CA-10`'s condition satisfied and
**`CA-10` not ticked** — the tick is a comment from the owner on the pull request. It stays `draft`;
moving it is `workflow.md` step 3 and his.
