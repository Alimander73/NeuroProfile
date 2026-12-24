---
date: 2026-12-24
type: note
refs: [PRD-003, Q-014, Q-017]
---

# Two sentences in the documentation map that this branch itself made false

`docs/README.md` is the first document the reading order sends anybody to, and this branch adds
`PRD-003` to its index while two of its paragraphs still described a repository in which that PRD did
not exist. Merged unchanged, `main` would have said the PRD is not written on the same page that
lists it. Both are corrected **in place with a dated note** rather than deleted, because what they
said and when is the useful part.

1. **`Q-014`'s paragraph said *"Nothing is implemented and `PRD-003` is not written"***. True when it
   was written on 2026-12-22, false the next day. The correction keeps **"nothing is implemented"**,
   which is still exactly true — this PRD holds requirements and no code — and names where the
   obligation now lives: `RF-2` to `RF-5`.
2. **`Q-017`'s paragraph said *"`PRD-003` applies the superseded option **A** and must be brought
   into line before it merges"***. That was the state on 2026-12-23 morning and was discharged the
   same day in commit `82b76c8`, which added `RF-14` and `CA-11`. The correction records that it was
   drafted on the superseded reading, **said so**, and was brought into line **before** merging, and
   keeps the part that is still true: the rule is **applied nowhere**, which is now a statement about
   code rather than about this PRD.

**Nothing else changed**, and no requirement, criterion or figure was touched. The two corrections
are the same discipline applied to this document twice before this week: a stale number is corrected
with its date beside it, not quietly replaced.
