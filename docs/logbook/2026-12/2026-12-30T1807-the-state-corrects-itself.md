---
date: 2026-12-30
type: note
refs: [current-state.md, "#182", "#176"]
---

# The state corrects a sentence it was given 27 minutes earlier

`docs/current-state.md` said, written at 17:40, that `FeatureError` and `MontageError` are
**undecided**. At 18:05 that became half false: `#182` closed on option C, two of their sites are
refusals and four are still open.

One sentence, and the smallest possible entry. It is written down because **this is the third time
today the same shape of mistake was found**, and the first two had the excuse of distance:

| Found | The claim | What it rested on |
| --- | --- | --- |
| 16:21 | the command's second refusal *must* be pinned over the source | true until a fixture existed, 14 minutes later |
| 18:01 | `features.py:564` is a clear invariant | a `# pragma: no cover` that covers one of its two sources |
| 18:07 | these two families are undecided | true for 27 minutes |

The file is built for exactly this: **a correction replaces the claim it corrects** instead of
sitting beside it dated, which is the opposite of `science/open-questions.md`, where what was
believed when is the point. The correction was made in place and nothing was deleted to pay for it.

## What this is not

It is not a sign the file is updated too eagerly. The alternative to a 27-minute-old sentence being
corrected is a 27-minute-old sentence **not** being corrected, and by the end of a week nobody can
tell which of its claims have aged. The cost of a correction this size is one commit; the cost of
the habit of not making it is a document that is read as current and is not.

Nothing in `src/` changed. **No result, no metric, no split, no model.**
