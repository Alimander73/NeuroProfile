---
date: 2026-12-28
type: milestone
refs: [PRD-004, "#138", "#139", "#140", "#141", "#142", "#143", "#144"]
---

# `PRD-004` is `ready` and sliced: six stories for the command that writes the table down

Drafted, reviewed, moved to `ready` and cut into stories **on the same day it was conceived** —
2026-12-28, the same day `PRD-003` closed and `Q-018` was raised, measured and closed. Epic
[`#138`](https://github.com/Alimander73/NeuroProfile/issues/138), stories `#139` to `#144`.

## What the owner decided, and when

Two decisions, both his, both taken today:

**The scope**, asked before a line was written: three readings of *"let's do the CLI"* were put with
their costs, and he chose **report the table, with the entry point alongside** over *only unify what
exists* and *the table plus a readable summary*.

**`workflow.md` step 3**, moving the PRD from `draft` to `ready`. The step says *the owner decides
this, not an agent*, and he decided it by authorising the epic — a PRD cannot be sliced into stories
before it is `ready`, so the authorisation is the decision. It is recorded in §9 with its date rather
than inferred from the epic's existence.

## The six stories, and why they are cut this way

Dependency order, each fitting one pull request, each named by what becomes possible:

| | Story | Covers | Criterion |
| --- | --- | --- | --- |
| `#139` | The command exists, and everything already written down still works | `RF-1`, `RF-2`, `RF-12` | `CA-1` |
| `#140` | A figure reaches a file, still able to say where it came from | `RF-3`–`RF-5`, `RF-9` | `CA-2`, `CA-3` |
| `#141` | No table leaves without what it may not claim | `RF-6` | `CA-4` |
| `#142` | What was written can be checked, and twice gives the same bytes | `RF-7`, `RF-13` | `CA-5` |
| `#143` | Nothing is read unverified, and no rejected epoch reaches the table | `RF-10`, `RF-11` | `CA-6` |
| `#144` | The walk becomes a command | `RF-8` | none of its own |

`#139` depends on nothing and everything depends on it. `#140` needs `#139`. The last four each need
`#140` and can run in parallel with one another.

**Every one of the thirteen requirements is cited exactly once**, and every criterion but the owner's
two is cited exactly once. That is the only check this list can pass on its own, and it is the same
check the previous epic's list passed.

**`#144` carries no criterion on purpose.** `RF-8`'s check **is** `CA-7`, which only the owner can
tick: what that story does is make `CA-7` possible, because he cannot read what the command did until
the command says what it did. Recording that as deliberate matters — a story with no criterion looks
like an oversight, and the next reader would try to fix it.

## Why the cut puts the caveats in their own story

`#140` writes the table and `#141` makes it undeliverable without its caveats. Splitting them was not
obvious: `RF-6` could have ridden along with `RF-4`.

Keeping them apart is deliberate. **`#140` alone writes something `RF-6` would refuse to deliver**,
and saying so in `#140`'s own text is more honest than a story that claims to deliver a table and
quietly also writes a second file. The two together are what makes a table deliverable, and `#141` is
what turns *writing* into *delivering*. Anybody reviewing `#140` on its own needs to know that.

`#141` also carries forward what story `#122` of the previous epic learned the hard way: a
completeness check over the caveats **survives a requirement list that shrinks along with the
caveat**, so a test naming the sentences and a test counting them are not the same test. Its own text
says so, because that lesson cost a mutation test to find.

## What `ready` does not mean

Not that anything works. **No code exists.** `PRD-004` has thirteen requirements with no
implementation, and the next thing to happen is story `#139`.

Not that the format is settled: CSV by `RNF-2`, and **`CA-8` is the owner's** — cheap to change while
nothing reads the file, expensive once something does.

Not that the written table is versioned: `ADR-0003` line 93 anticipates a superseding ADR for derived
data worth sharing, this PRD produces exactly that for the first time, and **it does not propose the
ADR**. The output stays under an already-ignored path.

And not that anything here is a result. No split, no model, no metric, no interval — the table is the
**input** to that work, and the caveats travelling with it say so in their own words.
