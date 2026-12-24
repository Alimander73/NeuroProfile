---
date: 2026-12-24
type: note
refs: [PRD-003]
---

# Four entries of this evening were named ahead of the clock, and are renamed to their own commits

The logbook's filenames carry a timestamp, and `YYYY-MM-DDTHHMM` is the only ordering a reader of
`docs/logbook/` gets. Four entries written this evening carry times **40 to 60 minutes ahead of the
clock that produced them**: the agent read the clock once, for the first entry, and then estimated
the rest instead of reading it again. The content of all four is unaffected — every figure in them
was measured or verified where it says it was — but the names were invented, and an invented number
is an invented number whatever it labels.

**The authority they are renamed against is each one's own commit**, which is recorded by Git and not
by anybody's estimate:

```bash
git log --format='%cI' -1 --diff-filter=A -- docs/logbook/2026-12/<entry>.md
```

| Was | Its commit | Is now |
| --- | --- | --- |
| `2026-12-24T2110-prd-003-question-b-answered` | 20:30:51 +01:00 | `…T2030-…` |
| `2026-12-24T2155-prd-003-question-c-answered` | 20:40:36 +01:00 | `…T2040-…` |
| `2026-12-24T2240-prd-003-question-d-answered` | 20:44:27 +01:00 | `…T2044-…` |
| `2026-12-24T2320-two-sentences-the-branch-made-false` | 20:52:26 +01:00 | `…T2052-…` |

`2026-12-24T2023-prd-003-question-a-answered` keeps its name: the clock was read for that one, and
20:23 against a 20:26 commit is the gap between writing a file and committing it.

**Why it was worth a commit rather than a shrug.** With the invented names, `…T2058-prd-003-is-ready`
— the entry for a step the owner took **after** all four — sorted *before* them, so the logbook
would have read as though the PRD was marked `ready` and the questions answered afterwards. The
ordering is the one thing these filenames are for. No entry is referenced by name anywhere else in
the repository, which is what made the rename cheap today and would not have made it cheap later.
