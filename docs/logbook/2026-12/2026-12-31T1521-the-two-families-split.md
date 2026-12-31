---
date: 2026-12-31
type: decision
refs: ["#182", "#176", "#183", "#188", RF-16, RF-17, Q-012]
---

# Four sites, four stories about a file, and every story guarded somewhere else

`#176` closed on 2026-12-30 with the rule: `RefusalError` means *this input cannot be processed*,
`InvariantError` means *this code contradicts itself*. `#182` left two families out of it —
`MontageError` and `FeatureError` — because each of their four sites could be read both ways, and
the rule's own argument is that a split is never decided in passing.

Read one by one, each of the four had a story about a recording, and **each story turns out to be
closed somewhere else**:

| Site | The story | What closes it |
| --- | --- | --- |
| `region()`, a sixth region | a name from a file | nothing in `src/` hands it a name but `of_region`; `domain/` and `cli.py` call neither |
| `of_channel()`, a channel not held | channel names come from the recording | the names come from the spectrum's **own coverage**; the epoch-against-footing case is refused by `_comparable` first |
| a footing that failed `RF-14` | a fact about the recording *and* about the caller | **since `#188`, three lines away**: `reported_tables` branches, and this has one caller |
| the declaration the checker rejects | `#63`'s half | `labelled_trials=0` is a literal; `_footing` refuses a marker that is not `ADMISSIBLE_MARKER`, and `FIXATION_MARKER == ADMISSIBLE_MARKER` — measured in one process |
| two sides, two grids or two filters | a dataset with two rates | both sides are the same recording's and our code filters both |

**The owner decided option C on 2026-12-31: split them.** Not by taxonomy — by *how* each is
unreachable. `MontageError`'s sites cannot be reached **by the shape of the accessors**;
`FeatureError`'s cannot be reached **because something else checks first**, and a check can be
deleted by somebody who does not know it is load-bearing.

## The class could not be reparented, and finding that out came first

`MontageCoverageError(MontageError, RefusalError)` exists so that no `except MontageError` written
before 2026-12-30 changed behaviour (`#183`). `InvariantError` is an `AssertionError` and
`RefusalError` a `ValueError`, so reparenting `MontageError` would have made the coverage refusal
**both** *this input cannot be processed* and *this code contradicts itself* — in the one class whose
job is telling those apart.

So the two **sites** changed and the class did not, following the precedent already in the same
module at what is now `bands.py:556`. `MontageError` is left with **no raise site at all**, and a
test asserts that: `raise MontageError(` reappearing would be a classification taken by whoever
edited last.

## What makes C coherent rather than a claim

C's argument is *`FeatureError`'s sites are unreachable because something else checks first*. Left
there, that is a property stated without the mechanism that keeps it true — the ninth of the day,
and the one thing this repository has learned not to do.

Every guard was already tested on its own. **The link was missing**: nothing recorded that those
guards are what keeps a site unreachable, so deleting one would turn a traceback into a wrong number
with no test naming it. `GUARDED` pins each site to its guard by name, read structurally the way
`#117` read `WELCH` and `#188` read `reported_tables`.

## Seen to fail

```text
MontageError: region 'occipital-ish': the referent defines five regions ...
MontageError: channel 'Oz' of a spectrum built by hand ...
AssertionError: bands.py raises MontageError again, and #182 decided on 2026-12-31 that its sites
are invariants; a new site is a classification taken by whoever edited last
```

`1,294 passed`. Two tests in `test_bands.py` changed from `MontageError` to `InvariantError` and say
in their docstrings why — what the message says is unchanged; **what changed is who it is for**.

## What is still undecided, and now says so precisely

`FeatureError` stays neither base. `UNDECIDED` is one family rather than two, and its docstring now
states the condition for the rest: *until a site is unreachable by its own shape rather than by a
guard, undecided keeps meaning unchanged*.
