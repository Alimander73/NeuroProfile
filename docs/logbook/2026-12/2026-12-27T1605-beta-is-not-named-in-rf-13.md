---
date: 2026-12-27
type: decision
refs: [PRD-003, RF-13, RF-3, RF-4, Q-014, Q-013, Q-005, DS-003]
---

# `beta` is not named in `RF-13`'s sentence: the owner's option A, hours after the measurement raised it

Story `#120` extended `MEASURED_RESPONSE` by measurement and one of the three new frequencies came
back where nobody expected it: **30 Hz survives at 81.72 % zero-phase**, not clean. That contradicted
a sentence standing in `docs/science/validation-protocol.md` since 2026-12-22 — *"`theta`, `alpha`
and `beta` are clean"* — which had been written against the seven frequencies measured then. The
question it raised is whether `beta` joins `delta` and `highbeta` in `RF-13`'s *no result on this
band is evidence about the brain on this signal*.

**The story refused to answer it in code**, which is the point worth recording. Widening that
sentence is a decision about what a table may claim, `Q-014`'s closure names two bands and says
nothing about a third, and `CLAUDE.md` reserves the scope and the scientific reading to the owner. So
the measurement went into `Q-014` and the protocol as a dated note saying in terms that the reading
was not taken, and the question went to the owner on
[pull request `#129`](https://github.com/Alimander73/NeuroProfile/pull/129#issuecomment-8123276951)
with three labelled options, their trade-offs and a recommendation.

## The decision

**Option A, taken by the owner on 2026-12-27**, the same day, on the agent's recommendation:

> **`RF-13`'s sentence stays as it is.** It names `delta` and `highbeta`; `beta` is not named in it,
> and the attenuation of `beta`'s own edges travels with every `beta` figure as it does for every
> other band.

Nothing in the repository changes because of this but the notes that said the question was open.
`RF-13` is untouched, `validation-protocol.md`'s rule is untouched, and `Q-014`'s closure is
untouched.

## Why, and what was measured to decide it

**The figures already carry it**, which is why this could be closed rather than held. Since `#120`
every `beta` figure states 18.28 % at 30 Hz whatever any sentence says, so an omitted caveat is still
detectable — which is the whole of `Q-014`'s option D over its option C. The sentence is a second
layer of caveat, not the only one.

**`beta` is different in kind from the two named bands, not merely smaller.** The decision was taken
on numbers rather than on an impression, and those numbers were measured for the question with story
`#61`'s own command — the one in `#120`'s logbook entry, run over eleven frequencies:

```
 13.0 Hz  zero-phase 0.999973  ( 0.00 % attenuated)
 16.0 Hz  zero-phase 0.999393  ( 0.06 % attenuated)
 20.0 Hz  zero-phase 0.993333  ( 0.67 % attenuated)
 22.0 Hz  zero-phase 0.984029  ( 1.60 % attenuated)
 24.0 Hz  zero-phase 0.966381  ( 3.36 % attenuated)
 26.0 Hz  zero-phase 0.935946  ( 6.41 % attenuated)
 28.0 Hz  zero-phase 0.887682  (11.23 % attenuated)
 29.5 Hz  zero-phase 0.837061  (16.29 % attenuated)
 30.0 Hz  zero-phase 0.817196  (18.28 % attenuated)
 35.0 Hz  zero-phase 0.545635  (45.44 % attenuated)
 40.0 Hz  zero-phase 0.250000  (75.00 % attenuated)
```

**None of these is in `MEASURED_RESPONSE` and none was added to it.** The table holds band edges, and
`RF-4` adds a frequency in the change that first needs it; 29.5 Hz is not a band edge. They are
reported here and in the pull request comment with the command that produced them, which is what
`CLAUDE.md`'s *nothing is invented* asks of a number used to decide something.

Counted in bins on the 0.5 Hz grid `RF-15` fixes:

| Band | Bins | What the rolloff does to them |
| --- | --- | --- |
| `delta` | 6 | **three** at or below the filter's own 2 Hz corner — 0.02 % at 1 Hz, 25.00 % at 2 Hz |
| `beta` | 34 | **17 of them under 1 %**; past 6 % from 26 Hz; **16.29 % on its highest bin, 29.5 Hz** |
| `highbeta` | 20 | **every** bin, 18.28 % to about 73 %, ending on a -6 dB edge |

**One detail that sharpened the question and belongs in the record**: `RF-2`'s interval is half open,
`[13, 30)`, so **`beta` does not integrate the 30 Hz bin at all** — it is `highbeta`'s first bin. The
figure `RF-3` asks a `beta` figure to carry at its upper edge is therefore at a frequency the band
does not include, which is exactly what that requirement asks for and what `Q-014`'s own closure does
when it states `delta` as *0.02 % at 1 Hz and 98.79 % at 4 Hz*, 4.0 Hz being `theta`'s bin. That is
why 29.5 Hz was measured: without it the question could not be asked about `beta`'s **own** bins.

**Third reason**: the published 0.269 was obtained over this same band under this same filter, so a
sentence equating `beta` with `delta` would cost comparability **in the reading** what it does not
cost in the numbers.

## The alternatives, and why they were discarded

- **B — name `beta` with its own wording**, its highest bins attenuated, worst 16.29 %. Live, and
  honest about the table above. Discarded for putting `beta` in a sentence written for two bands that
  are *in part a measure of the filter*, while 17 of its 34 bins are under 1 % — it over-states the
  defect in the one direction this project cannot afford, since `beta` is where a workload effect is
  most often looked for, and a caveat that over-states is a caveat readers learn to discount.
- **C — reopen `Q-014`** and decide the whole caveat list at once, `delta`'s and `highbeta`'s wording
  included. Live, and the correct process had the answer not been clear. Discarded for costing a
  question where the figures already answer it.

## What would reopen it, named rather than left implicit

If `beta`'s top bins turn out to carry whatever effect `Q-005` ends up measuring, the 16.29 % stops
being a footnote and this becomes a real question again. **Nothing has measured that**: `#120`
measures how much power the filter takes at a frequency and nothing whatever about where an effect
is. Until then, a result over a restricted `beta` is a **sensitivity experiment reported beside a
result**, which is where this question's own option B and `Q-013`'s both went, and never the rule.
