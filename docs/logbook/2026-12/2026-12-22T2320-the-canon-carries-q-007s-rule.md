---
date: 2026-12-22
type: decision
refs: [Q-007, CLAUDE.md, PRD-001, PRD-002]
---

# The canon carries `Q-007`'s rule, and the story numbers come out to pay for it

## What the owner decided

`Q-007` closed this morning and the canon could say only **that** it had closed, not **what it
decided**: the shortest honest form of its two thresholds measured **21 bytes over the 8,000-byte
ceiling** `tests/test_canon_size.py` asserts, with nothing to borrow. What comes out of `CLAUDE.md`
is the owner's and not an agent's, so five candidates were measured and put to him with what each
one loses and where that information survives.

**He took option A**, with the full form of the sentence:

> **`Q-007`'s rule**: above **35 dropped samples** or **100 µV RMS** an epoch is rejected, and the
> proportion rejected is reported per band.

## What came out

The **story-by-story enumeration** of `src/neuroprofile/data/`: `#27`-`#33`, `#50` and `#58`-`#62`,
each with what it built. What stays is what an agent has to act on — both PRDs `done`, `signal/`
exists, the real copy gives **1,260 epochs of 1,500 samples**, *rows are not samples* with its three
counts, and what is still absent.

Two clauses were **kept out of the trim deliberately**, because they are rules wearing a story
number: that the **acquisition command is the only module that may reach the network**, which is
`ADR-0003`'s boundary and a thing an agent could violate by accident, and the epoch and annotation
counts, which are the figures every later claim is measured against.

| | Bytes |
| --- | --- |
| The paragraph before | 1,000 |
| The paragraph after | 444 |
| Freed | **556** |
| `Q-007`'s rule, full form | +140 |
| **`CLAUDE.md`** | **7,992 → 7,576**, against a ceiling of 8,000 |

**424 bytes of margin**, where there were 8 this morning. That is the part that matters more than
the sentence: the next decision does not have to be paid for by this conversation again.

## The reason, which is the test's own

`tests/test_canon_size.py` says it in its docstring: *rules and history have opposite life cycles,
so the file that is always loaded carries only the rules*, and the ceiling is *"the only thing that
stops it drifting into a history book"*. Issue numbers of closed stories are the purest history in
the file — they tell an agent what happened, never what to do — so they are what the test was
written to push out. **The ceiling was not raised**, which is the third time this month it has
caught an edit and the second time it has forced a choice rather than a trim.

## The cost, stated rather than implied

An agent that reads only the canon loses the map of which module does what, and
**`docs/README.md` does not fully cover the hole**: measured, `#28`-`#32` are named by number in the
logbook alone — four to fifteen entries each — and `analysis_included`, the registry's *"not present"
against *"not verified"* and the checksum verification appear in `PRD-001`, not in the map. The
canon's own reading order sends every agent to `docs/README.md` first and to `PRD-001` by name, so
nothing is unreachable; it is one hop further away than it was.

The three removal candidates that were **not** taken, recorded because the measurement cost
something and the next person should not repeat it: the download's file and byte counts (73 B, and
they survive in `DS-003` and in the manifest, which is the source), the factory's three
only-found-by-running defects (226 B, in the first run's entry and `factory/README.md`), and the
`Bootstrap.` paragraph (202 B, and *"Bootstrap"* already sits oddly beside two `done` PRDs). The
agent advised against the fourth, the zero-phase and 19-channel sentence (125 B): it is the detail
that makes `RF-7`'s four values a different filter, and it is what somebody needs **before** they
touch `signal/`.

## What did not change

Nothing but `CLAUDE.md` and this entry. 812 tests pass, `ruff` and `mypy` are clean, and no
behaviour, requirement or criterion moved.
