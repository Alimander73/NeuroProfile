---
date: 2026-12-29
type: decision
refs: [CLAUDE.md, ADR-0003, ADR-0004, Q-007, Q-009]
---

# The two candidates go back into the canon, and three other things come out

## What the owner decided

**Put back the two removals that had been put to him on 2026-12-22 and not chosen**, and choose what
comes out to pay for them. He delegated the second half explicitly — *"and tell me what you take
out"* — which is why an agent picked the removals this time and why each one is named here with its
reason rather than summarised.

## First, a number that was wrong, and it was mine

The restoration was described to him, here and in chat, as **299 bytes**. **Measured today on the
actual strings, it is 196.** The 299 came from the 2026-12-22 entry's own figures — 73 B for the
download's file and byte counts, 226 B for the factory's three defects — which were quoted and not
re-measured. Those were presumably net figures including the rewrapping each removal allowed. The
strings themselves are **34 B** and **162 B**.

**A number carried across three documents without being re-measured is exactly what this repository
says it does not do**, and it travelled from a logbook entry into a pull request body and into a
chat message before anybody checked it.

## What went back, literally

Both were recovered from `git show 0f14d29:CLAUDE.md` rather than retyped, so they are the same bytes
that were there this morning:

| Restored | B |
| --- | --- |
| `DS-003`'s **209 files, 900,160,531 bytes** in the `ADR-0003` download sentence | 34 |
| The factory's **three defects only running found** — `--max-turns` is not a flag, `USER` missing from the child environment, `max_usd_per_run: 0.5` below the floor | 162 |
| | **196** |

**Not restored, and said rather than left to be noticed:** *`sourcedata/` left behind on purpose* was
also in this evening's cut. It is **not** one of the two candidates the owner was offered, he has not
asked for it, and it is in `DS-003`'s datasheet. It stays out.

## What came out, each with its reason

| Removed | B | Why it is not a rule |
| --- | --- | --- |
| The **`Bootstrap.`** paragraph | 164 | See below — it is the one that needs an argument |
| **70 primary, 63 beside it** (`Q-009`-`Q-012`) | 26 | The rule is that **tutorial items are in**. The counts are in the question's closure |
| **(11 dropped, 2 RMS)** | 20 | The breakdown of one run's 13 rejections. `Q-007`'s thresholds — 35 dropped samples, 100 µV RMS — are stated separately in the same file and are untouched |
| | **210** | |

### The `Bootstrap.` paragraph, which was also a candidate he did not take

It is the **third** of the three candidates the 2026-12-22 entry recorded as *"not taken"*. Taking it
now, the evening after being corrected for taking the other two, needs saying out loud rather than
slipping through.

**The reason it goes now is dated and did not exist then.** That entry's argument was that
*"Bootstrap already sits oddly beside two `done` PRDs"*. Since then `PRD-003` and `PRD-004` closed,
so **four** PRDs are `done`, 1,247 epochs and 149,640 features sit on disk, and the first word of
*Current state* says the repository is in bootstrap. It is no longer an odd fit; **it is false**.

The second reason is new too: the paragraph hard-codes **ADR-0001 to ADR-0006**, and `CLAUDE.md` is
the **only** file in the repository that states that range — checked. There are six ADRs today, so the
line is correct today and goes stale the day a seventh is accepted, in the one file every session
loads. The canon's own reading order already sends every agent to `docs/architecture/adr/`, which
cannot go stale because it is the directory.

**What is lost:** the sentence that the repository holds the canon, the vision, the process and the
suite asserting it. Every one of those is in `docs/README.md`'s map and in the canon's own *Read this
before working*, two items above where the paragraph stood.

## The arithmetic, and a deliberate overshoot

| | B |
| --- | --- |
| `CLAUDE.md` before | 7,951 |
| Restored | **+196** |
| Removed | **−210** |
| `CLAUDE.md` after | **7,937** |
| Headroom against the 8,000 ceiling | **63** |

**14 bytes more came out than went in, on purpose.** The minimum that would have fitted was 147 B,
which would have left the file at **17 bytes of headroom** — tighter than the 49 it had this morning
and tighter than the 2-byte margin that was explicitly rejected earlier today as a bad place to leave
it. The file ends the day slightly healthier than it started rather than slightly worse.

**63 bytes is still not room.** The measurement that matters is the one taken when the owner asked
why the ceiling exists: **rules 3,147 B, *Current state* 4,804 B**. The canon is not filling up with
rules, and no trim changes that. **The ceiling was not raised**, and this entry is not an argument for
raising it either.

## What did not change

No code, no requirement, no criterion. `Q-007`'s thresholds, `Q-009`-`Q-012`'s cue and window, the
`ADR-0003` boundary, the factory's window and ceilings, *reports and never approves*, the guard's
record and the ladder's five merged pull requests are all exactly as they were.
