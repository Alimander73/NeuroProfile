---
date: 2026-12-24
type: decision
refs: [PRD-003, Q-012, Q-002, Q-014, DS-003]
---

# `PRD-003` §8 C answered: a feature is a base-10 logarithmic ratio against its footing

The owner answered the third of §8's four questions on 2026-12-24, which is **`Q-012`'s unfinished
half**: that closure decided *what* the footing is — the protocol's 60 s fixation — and left *what is
done with it* open. **Option C3**: the feature is `log10(power / footing)`. `RF-17` and `CA-14` carry
it, `RF-9` and `RF-11` are amended. **D stays open**, `CA-10` stays unmet and the PRD stays `draft`.

## The decision, and the three reasons in the order they weigh

1. **The construct's.** `Q-002` chose cognitive load **relative to the individual's own capacity**. A
   difference of absolute powers keeps that individual's scale inside the number — twice the
   amplitude, twice the difference — and that is precisely the part claim `C-1`, an unseen
   participant, has to survive.
2. **The filter's.** The footing passes through the same filter and the same grid as the epoch
   (`RF-15`), so a **ratio cancels the band's attenuation** where a **difference is multiplied by
   it**. This bites hardest in the two bands `Q-014` flagged.
3. **The scale's.** Band power behaves multiplicatively; a logarithm is the scale on which doubling
   and halving sit the same distance from rest, which is what anything downstream will assume of a
   feature centred on zero.

**What was live and what discarded.** **C1**, the referent's own `cur - base`, for reasons 1 and 2.
**A plain ratio**, for being asymmetric: 2 and 0.5 are not the same distance from 1. **A z-score over
the footing's own 59 Welch segments** — which is *not* the z-score `Q-012` deferred, since it touches
no label — because it folds estimator variance and physiological variability into one number and has
no referent behind it.

**Nothing is lost, and no third object is emitted.** `RF-11` already carried the footing with every
feature; it is amended to carry **its value in that band**, so the referent's subtraction is
**reconstructible exactly** from the pair. Any figure compared with the published 0.269 is that
reconstruction, and a table making the comparison says so.

## What was verified for this answer

The cancellation claim is algebra, not a measurement, and it is stated with its limit. **No data was
read: `data/raw/` is not in this worktree.** What follows is the identity on a toy six-bin band with
a rising gain profile — the shape of `delta` under `RF-7`, not its measured values:

```bash
uv run python -c "
g = [0.0002, 0.05, 0.25, 0.70, 0.95, 0.9879]   # a gain profile rising across six bins
b = [4.0, 4.0, 4.0, 4.0, 4.0, 4.0]             # footing spectrum, flat
same  = [2.5*x for x in b]                      # epoch: same shape, 2.5x scale
tilt  = [2.5*b[i]*(0.5 + i*0.2) for i in range(6)]  # epoch: different shape, same mean factor
def bp(s, gain=None):
    return sum(s[i]*(gain[i] if gain else 1.0) for i in range(6))
print('unfiltered  ratio, same shape:', round(bp(same)/bp(b), 6))
print('filtered    ratio, same shape:', round(bp(same, g)/bp(b, g), 6))
print('unfiltered  diff,  same shape:', round(bp(same)-bp(b), 6))
print('filtered    diff,  same shape:', round(bp(same, g)-bp(b, g), 6))
print('filtered    ratio, tilted:    ', round(bp(tilt, g)/bp(b, g), 6), 'vs unfiltered', round(bp(tilt)/bp(b), 6))"
```

```text
unfiltered  ratio, same shape: 2.5
filtered    ratio, same shape: 2.5
unfiltered  diff,  same shape: 36.0
filtered    diff,  same shape: 17.6286
filtered    ratio, tilted:     3.188242 vs unfiltered 2.5
```

Read as it is: with the **same within-band shape** on both sides the ratio is **invariant** — 2.5
filtered and unfiltered — while the difference loses **51 %** of its size to the filter, 36.0 against
17.63. With a **tilted** shape the ratio is **not** invariant: 3.19 against 2.5, a **28 %** error.
So the sentence `RF-17` carries is the limited one — *exact only if the spectral shape within the
band is the same on both sides, a gain-weighted ratio otherwise* — and **not** "a ratio is
attenuation-free". `RF-3`'s caveat still travels with every figure: a ratio of two mislabelled band
powers is still mislabelled.

## What this answer does not fix, written where it will be read

The two sides of the ratio are **not equally well estimated**. Under `RF-15` the epoch averages **5**
Welch segments and the 60 s footing **59**, so the numerator is far the noisier, and a logarithm of a
ratio of two noisy estimates is **biased, not merely noisy**. The logarithm does not repair it and
this closure does not claim it does; `RF-17` carries the caveat into every table and `CA-14` fails a
reported figure that drops it.

## What this entry does not claim

It decides **C and nothing else**. §8 **D** — MNE, `scipy` or neither — stays open and stays the
owner's. No code was written: `RF-17` and `CA-14` are requirements, and the first story stays uncut
while `CA-10` is unmet. And `Q-012`'s own boundary is untouched: a result under this normalisation is
still a result about **nominal item difficulty**, not about the construct, which is `Q-008`'s subject
and waits for a dataset that carries a label of the construct's kind.
