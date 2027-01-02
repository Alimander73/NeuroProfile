---
date: 2027-01-02
type: decision
refs: ["#226", "#231", RF-10, CA-11, CA-13, Q-005]
---

# The margin travels in the sentence

`CA-11` was accepted on 2027-01-02: the first run is a result. The acceptance rests on the
**process** holding - eighteen folds, all seven classes in every one, the leakage check on each,
three floors with their protocols, nothing chosen by looking at a score, and two runs byte-identical
with the result JSON differing in no key - and not on the figure being good, which is what `CA-11`
asks and all it asks.

## The decision

**A reported median also carries its distance from `RF-1`'s floor, in epochs.** `RF-10` extended,
`CA-13` added.

The reason is what the figure turned out to be. The median clears chance by three epochs' worth and
the frozen single-feature floor by **exactly half of one epoch**, ten of eighteen participants above
it. Reported as *"median 0.186, IQR [0.161, 0.212], above chance"* the sentence is **true and reads
as a model that beats one frozen feature**. It does not, distinguishably. `CLAUDE.md` calls that
presenting an inference as a measurement, so the margin goes in the sentence rather than being left
for a reader to derive.

Floor 2 and not the other two: floor 2 is the one that asks whether `RF-20`'s ninety-five figures
beat the one figure frozen before any score was read. Chance is three epochs away and floor 3 is
under another protocol.

## The unit is measured, not written down

Balanced accuracy is the mean of `K` per-class recalls, so one epoch changing class in a held-out
class of `n` moves it by `1 / (K * n)`; with the held-out classes even that is `1 / epochs`, and the
finest step across the folds belongs to the participant who held out the most. On `DS-003` that is
**`1/70 = 0.014286`**, and **fifteen of the eighteen scores fall exactly on that grid** - the three
that do not are the folds whose classes are uneven. That is how the unit was verified rather than
assumed.

A literal `1/70` was discarded: right here, silently wrong on the next dataset. `CA-13` asserts the
unit **moves with the folds**, and reverting to the literal fails two of its tests.

## A number of mine, corrected

The margin was first reported here and in chat as **0.47 of one epoch**. It is **0.50**, exactly.
The 0.47 came from dividing by the floor as the line *prints* it, `0.179`, where the stored figure
is `0.178571` - itself a median of eighteen grid values and so half a step off the grid. The
measured figure is what the PRD now carries, with the discrepancy named beside it, because a
rounded input producing a plausible output is the quietest way for a number to be wrong.

It also makes the point stronger rather than weaker: **exactly half an epoch**, not a bit under.
