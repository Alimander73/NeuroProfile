---
date: 2026-12-24
type: milestone
refs: [PRD-003, Q-007, Q-012, Q-014, Q-017]
---

# `PRD-003`'s epic is open and its six stories are cut

`workflow.md` **steps 4 and 5**, taken on the owner's instruction hours after he took step 3. The
epic is [#116](https://github.com/Alimander73/NeuroProfile/issues/116), linked in the PRD's `epic`
field, and the stories are **#117 to #122**.

## The slicing, and the rule it follows

A story is *named by what becomes possible, not by the layer it touches*, and must fit in one pull
request. Cut in dependency order:

| # | Story | Requirements | Criteria |
| --- | --- | --- | --- |
| #117 | A spectrum can be estimated, and it names every parameter it used | `RF-1`, `RF-15`, `RF-18` | `CA-12`, `CA-15` |
| #118 | A bad epoch never becomes a feature, and the count is reported per band | `RF-6`, `RF-7`, `RF-8`, `RF-14` | `CA-4`, `CA-5`, `CA-7`, `CA-11` |
| #119 | A band power exists, over five bands and no others, per channel and per region | `RF-2`, `RF-16` | `CA-3`, `CA-13` |
| #120 | Every band-power figure carries its band's measured attenuation | `RF-3`, `RF-4`, `RF-5` | `CA-1`, `CA-2` |
| #121 | A feature stands against the participant's own rest | `RF-9`, `RF-10`, `RF-17` | `CA-6`, `CA-14` |
| #122 | A figure says where it came from, and a table says what it may not claim | `RF-11`, `RF-12`, `RF-13` | `CA-8`, `RNF-7` |

**#117 and #118 depend on nothing** and can run in parallel — rejection gates the pipeline and needs
no spectrum. **#119** needs #117. **#120 and #121** need #119. **#122** needs all of them, which is
why it is last: it is about everything the others produce.

## The one check this list can pass on its own

Coverage, counted rather than asserted: **all eighteen requirements are cited exactly once**, `RF-1`
through `RF-18`. Of the fifteen criteria, thirteen are cited once and the two that are not are
**`CA-9` and `CA-10`, the owner's own**: `CA-10` was met on 2026-12-24 by his four answers, and
`CA-9` — the run against the real copy that reads 1,260 in, 13 rejected, 1,247 out, five bands and 18
footings — sits on the epic as the last thing to be ticked. `RNF-7` is cited by #122 because
`ADR-0006`'s boundary is a thing a story can break.

## What each story was given rather than left to find

The bodies carry the numbers rather than pointing at them, because a story that has to go looking is
a story that guesses: #117 carries all eight Welch parameters and which are `scipy` defaults written
out; #118 carries both thresholds, both windows, and **why 35 rescales to 350 while 100 µV does
not**; #119 carries the five bands with their bin counts at 0.5 Hz, the region map and its alias
table with **19 of 19**; #120 carries the three frequencies still unmeasured — **8, 13 and 30 Hz**,
six of the ten edges — and whose command measures them; #121 carries the operator with its limit,
including the demonstration that the cancellation is exact only where the within-band shape matches;
#122 carries the provenance list and the four caveats.

Each also carries **what it must not do**, which is where this project loses numbers: #117 computes
no band power, #119 adopts neither the relative features nor the two named per-channel ones, #120
does not drop `delta`, #121 does not repair the 5-against-59 asymmetry it inherits, and #122
interprets nothing.

## What is not done

**No code.** A story is an issue until a branch and a pull request answer it, and the first of those
is somebody's next task rather than this entry's.
