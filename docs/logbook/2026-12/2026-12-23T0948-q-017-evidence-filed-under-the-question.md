---
date: 2026-12-23
type: note
refs: [Q-017, Q-007, Q-015, PRD-002, RF-6, RF-7, RF-10, '#108', '#111']
---

# The eighteen footings, filed under the question they belong to

The measurement of `Q-017`'s option **E** was taken and recorded this morning in
[`2026-12-23T0929-q-017-the-eighteen-footings-measured.md`](2026-12-23T0929-q-017-the-eighteen-footings-measured.md).
It was kept in the logbook and **not** written into `Q-017` at the time, for a stated reason:
`Q-017` was not on `main`. It lived on pull request `#108`, and writing a second copy of the
question into `main` in order to attach evidence to it would have let a merge decide a scientific
record.

This entry is the other half of that: the figures moved under `Q-017`'s own section, now that there
is one place to put them. The owner asked for it directly.

## What changed

One file, `docs/science/open-questions.md`, **115 lines added and none removed** — `git diff
--numstat` says exactly that, and it is the check that matters here. `Q-017`'s **status is
untouched** (still open), its **five options are untouched**, and its existing prose is untouched.

Two additions:

- A section, `### The measurement E asked for, taken 2026-12-23`, at the end of the question: the
  per-participant table, the three arithmetic counts, the inferences marked as inferences, and what
  the measurement does not license. It points at the logbook entry for the **full command and its
  raw output**, which stay there — *a number is reported with the command that produced it*, and the
  command is not duplicated into two files that can drift apart.
- A dated blockquote after *"No option is recommended, and that is deliberate"*, the convention this
  file already uses for a later annotation. It says `E` has been taken and that **no option is
  recommended still**. That paragraph's reason for recommending nothing was that *"the central
  number does not exist"*; the number exists now, so leaving the sentence unannotated would have
  left a false statement in the scientific record. The sentence itself was not rewritten.

## The merge order, which a test decided rather than a preference

The evidence section links to the logbook entry that holds the command. On the branch as first
written that link pointed nowhere, because the entry is on `#111` and the question is on `#108`, and
`tests/test_docs_contract.py::test_every_internal_link_resolves` **failed on exactly that**:

```text
AssertionError: links that point nowhere:
  docs/science/open-questions.md -> ../logbook/2026-12/2026-12-23T0929-q-017-the-eighteen-footings-measured.md
1 failed, 811 passed, 3 skipped
```

So this change cannot enter `main` before **both** `#108` (which carries `Q-017`) and `#111` (which
carries the command and its output). That is not a judgement call anybody has to remember — the
suite refuses it. The branch was therefore written and pushed and **no pull request was opened for
it** until both are in.

## What is not done, and what it waits on

The pull request for this change. It waits on `#108` and `#111` merging, and the owner merges.

And the thing none of this touches: **`Q-017` is still open and still unanswered.** The decision
among its options A–E is the owner's, the measurement `E` asked for is now in hand, and no number
in the repository depends on the answer yet — `PRD-003` applies **A** and says so.
