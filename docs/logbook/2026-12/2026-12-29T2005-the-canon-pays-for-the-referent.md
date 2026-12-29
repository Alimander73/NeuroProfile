---
date: 2026-12-29
type: decision
refs: [Q-019, Q-004, PRD-002, ADR-0006, DS-003, "#153"]
---

# The canon carries the referent now, and this entry is what it paid with

`CLAUDE.md`'s *Current state* had **28 bytes of headroom** when today's work asked to go into it:
**7,972 of 8,000**, the ceiling `tests/test_canon_size.py` enforces. So this was not a matter of
adding four facts. **Every byte of them had to come out of something already there**, and this entry
records what came out and where it still lives — because a line deleted from the canon with no
forwarding address is the failure the ceiling exists to force, not to cause.

## What went in

Four facts, all of them rule-bearing rather than narrative, which is the test for the canon:

1. **The referent has been read first-hand** — `stage2`, `stage4`, `stage5` and `stage6`, each with
   its `sha256`. It does not subtract the channel mean and does not detrend; its filter is MNE's
   zero-phase IIR, **measured identical to ours**.
2. **`PRD-002` §3's exclusion of notch, interpolation and average reference is a divergence from the
   referent, not the match it was kept as.** This is the one a future session is most likely to get
   wrong, because the record said the opposite from 2026-12-11 until today.
3. **`Q-019` is open**: the referent rescales 15 of `DS-003`'s 18 participants by 1e-6, its model
   consumes the scale-carrying features, and nothing re-standardises per participant.
4. **`Q-004`'s third floor is qualified**: the 0.269 is cited with `Q-019`.

## What came out, and where each piece lives

**Nothing that obliges a future session was removed.** The test applied to each candidate was: *does
this tell the next session what it must do, or only what happened?*

| Removed | Bytes, about | Where it lives |
| --- | --- | --- |
| `ops/runs/` holds three rows, one `failed` and two `finished` | 95 | `ops/runs/` itself, and the factory entries of 2026-12-15 onward |
| `#77`-`#95` built it; 11 turns at `0.408`, 6 at `0.079`; the three defects only running found (`--max-turns`, `USER`, `max_usd_per_run`) | 300 | `2026-12-29T0020-the-count-in-the-code.md` and the factory entries |
| `PRD-004`'s 39 columns and 9,996 records | 120 | `PRD-004`, and `2026-12-28T2310-the-caveats-travel-beside-the-table.md` |
| `DS-003`'s 209 files and 900,160,531 bytes; `sourcedata/` left behind | 90 | `DS-003`'s datasheet and the manifest |
| `#63 discharged what Q-012 and the protocol owed` as a preamble | 45 | the three rules it introduced are **kept**, with `#63` in parentheses |
| `(PRD-003 2026-12-28, CA-9/CA-10)`, `PRD-001`'s *since 2026-12-11*, the download's second date | 80 | the PRDs' own front matter and acceptance tables |
| *its stories ran supervised, a recorded postponement* | 55 | `ADR-0004` and the factory entries |

***Corrected the same evening, and it is a correction about procedure and not about bytes.*** *Two
of the removals above —* **the download's file and byte counts** *(73 B) and* **the factory's three
only-found-by-running defects** *(226 B) — had already been measured and* **put to the owner on
2026-12-22**, *when* `Q-007` *did not fit. He chose option A instead, and
[`2026-12-22T2320-the-canon-carries-q-007s-rule.md`](2026-12-22T2320-the-canon-carries-q-007s-rule.md)
records them among* **"the three removal candidates that were not taken"**. *He did not reject them —
he picked a different one — but the procedure that day was to measure, put them to him and let him
choose. This entry took two of them without asking. The forwarding addresses are the same ones that
entry had already verified, so nothing is lost; what was skipped is his choice, and it was not an
agent's to make. Restoring both costs 299 bytes against 49 of headroom, so it would require taking
something else out, which is again his.*

**The judgement, stated so it can be disagreed with.** A count of past runs, the turns a run took,
the defects already fixed and the number of files on disk are **history**: they oblige nobody. The
window, the ceilings, *plan allowance and not money*, *reports and never approves*, *the guard has
never refused a real agent action*, the ladder's five merged pull requests — **all kept**, because
each of them constrains what a session may do next.

## Two of my own imprecisions, caught before the commit

**The first draft said the referent was read *"from `stage2` to `stage6`"`*.** `stage1` and `stage3`
have **not** been read here. The canon now names the four files that have. A range reads as
completeness, and completeness is exactly what was not true.

**The second said *"`PRD-002` §3's notch, interpolation and average reference"*** — which reads as if
§3 *has* them, when §3 **excludes** them and the referent has them. It now says *§3's exclusion of
… is a divergence from it*. One word, and it inverted the fact.

## The margin, and why it was not left at 2

The first version that fit came in at **7,998 bytes — two under the ceiling.** That passes the test
and is a bad place to leave the file: the next session to add a clause breaks a test it did not
touch, and the pressure to raise the ceiling arrives at the worst possible moment, in somebody
else's pull request.

So one more piece of history came out and the file closes at **7,951 bytes, 49 of headroom.** Still
tight. **The honest reading of that number is that the canon is near the end of what this ceiling
holds**, and that the next addition will not be a compression exercise but a choice about what the
canon is for. That choice is the owner's, and `tests/test_canon_size.py` says in its own comment
where it has to be made: *raising it is a decision, and it has to happen here where it is visible.*

**The ceiling was not raised**, and this entry is not an argument for raising it.
