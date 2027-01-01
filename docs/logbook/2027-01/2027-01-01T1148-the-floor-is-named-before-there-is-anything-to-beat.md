---
date: 2027-01-01
type: decision
refs: [PRD-005, Q-004, Q-014, Q-017, C-1, DS-003, PRD-002, PRD-003, "#195"]
---

# The floor is named, and it was named while there was nothing for it to be chosen against

`PRD-005` §8 `D` is answered. **Option D1, taken by the owner on 2027-01-01**, hours after the
question was written and on the agent's recommendation, from three labelled options:

> **Floor 2 is `theta` at `Fz`, as `RF-17`'s `log10(power / footing)`** against that participant's
> own 60 s fixation window — one of the 95 per-channel figures `PRD-003`'s `RF-16` already emits,
> fitted and evaluated under the same eighteen leave-one-participant-out folds as the result it is
> a floor for.

`Q-004` is not edited and not reopened. Its closure of 2026-12-29 says that *which band-power
feature floor 2 uses is named in the PRD that computes it*, and this is that naming.

## Why the date is the part worth recording

This is the only decision in this repository's history whose **value depends on when it was taken**
rather than only on what was chosen. `Q-004` requires floor 2 to be *named and frozen before any
score is read*, because a floor chosen afterwards is a floor chosen knowing what it competes
against — `C-1`'s own definition of leakage, applied to the one number whose job is to make the
result interpretable. And nothing in the artefact distinguishes the two cases: a floor of 0.18 looks
identical whether it was named in advance or picked from three candidates once the model had scored
0.24.

It was answered **on the day it was asked**, with **no model module in the repository, nothing in
`src/` computing a metric, and no score ever produced by anything here**. That is the strongest
state this condition can be satisfied in, and it is not recoverable: every later day this question
stayed open would have been a day closer to the first score existing.

`PRD-005`'s `RF-1` carries the mechanism that makes the ordering checkable rather than merely
claimed, and `CA-10` now records the answer at the criterion as well as at the question, because a
criterion that read as wholly unmet would have lost exactly the fact that matters about `D`.

## Why D1 and not the other two, with what each had going for it

**The decisive reason is not the attenuation figures.** It is that the **referent singles out `Fz`
theta by name** — `PRD-003`'s `RF-16` records that it names two per-channel features, this and the
F4−F3 alpha asymmetry, while emitting no per-channel band power at all. So the choice is **inherited
from outside this repository** rather than made blind inside it, which is the strongest available
form of *frozen before any score is read*: it was fixed by somebody who had never seen our numbers
because our numbers did not exist. Frontal-midline theta is also the most-cited single spectral
correlate of task demand, which is **literature and not a measurement taken here**, and is the
weaker of the two arguments.

**D2 — `alpha` at `Pz` — was live, and on one measured point its argument was better than D1's.**
`alpha` is **the only band clean at both of its edges**, measured by story `#61` on 2026-12-27 after
three band edges that had been missing were added; `theta`'s lower edge is `delta`'s upper and
carries **1.21 %** attenuation at 4 Hz. It lost because **nothing outside this repository points at
`alpha` at `Pz`**: the referent names an alpha *asymmetry*, F4−F3, and `Q-004` asks for **one**
feature, which an asymmetry is not. So D2 would have been a defensible choice made here, and D1 is a
choice made elsewhere — and for a floor, where the worry is our own hindsight, that difference is
the whole point.

**D3 — `theta` over the `frontal` region — was discarded on `PRD-002` §3.** It had the best
comparability argument of the three, since the referent models per ROI and emits nothing per
channel, so a region floor is the object closest to the 0.269. Against it: the `frontal` region is
the mean of seven channels including **`Fp1` and `Fp2`**, and `PRD-002` §3 excludes ICA,
interpolation and re-referencing. There is nothing in this pipeline that cleans the two channels a
blink reaches first, so D3 would have put them inside the floor.

**The log-ratio and not the absolute power**, in all three options: the floor is then computed on
**the same object the model sees**, and a difference between them is the model rather than the
units.

## What travels with the floor, and what this does not decide

- **The 1.21 %.** `validation-protocol.md` requires a reported band-power figure to carry the
  measured attenuation of its own band under the filter that produced it. Whatever the floor scores,
  it is reported with `theta`'s measured edges. `Q-014`'s closure permits no claim about `delta` or
  `highbeta` on this signal, which is why neither was an option at all.
- **The estimator is still open.** The floor's *value* also depends on §8 `B`, since it is fitted
  with the same estimator on one feature instead of many. `RF-5` already requires both to be
  constants fixed before the first fit; `D` names the feature and answers nothing else.
- **The constant is not written.** The value is named in the PRD; putting it in `src/` is code and
  therefore a story — `workflow.md`: *the decision commit precedes the implementation commit*. This
  is the decision commit, and `RF-1`'s history check is written so that the implementation commit
  must come after it.

## What is left

`A` (seven classes or a reduced problem), `B` (the model), `C` (per channel, per region or both) and
`E` (where this PRD stops) are **open**, `CA-10` is **not met**, and `PRD-005` stays **`draft`**.
Moving it to `ready` is `workflow.md` step 3 and the owner's.

**Nothing was measured for this entry.** Every figure in it is quoted from the document that owns
it: the attenuations from story `#61`'s measurement of 2026-12-27, the feature counts from
`PRD-003`'s `RF-16`, the referent's two named channels from the same requirement, and the exclusions
from `PRD-002` §3. No command was run against `DS-003`, and no score exists.
