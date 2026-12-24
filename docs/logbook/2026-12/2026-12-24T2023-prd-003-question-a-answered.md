---
date: 2026-12-24
type: decision
refs: [PRD-003, Q-014, Q-013, ADR-0006, ADR-0002, DS-003]
---

# `PRD-003` §8 A answered: Welch with the referent's parameters, written out rather than inherited

The owner answered the first of §8's four questions on 2026-12-24. **A1 with the parameters stated**
— a variant proposed with the answer, beside the two the document carried. `RF-15` and `CA-12` carry
it. **B, C and D stay open**, `CA-10` stays unmet and the PRD stays `draft` with `epic: null`.

## The decision

The estimator is the referent's **Welch**, with its own segment expression
`min(n_samples, max(int(round(sfreq * 2.0)), 64))` — **500 samples, 2.0 s** at `DS-003`'s 250 Hz —
and a band power is the trapezoidal integral of the density over `[fmin, fmax)`. What the answer adds
to A1 as it was written: **the seven parameters the referent leaves to `scipy`'s defaults are named
in our code** — `noverlap = nperseg // 2`, periodic Hann, `nfft = nperseg`, `detrend="constant"`,
`scaling="density"`, one-sided, segments averaged by the mean.

**Why.** The referent passes four arguments and inherits eight. Its `requirements.txt` says
`scipy>=1.10`, **unpinned**, and the eight defaults were resolved against this repository's
`scipy` 1.18.1 with no verification that any of them has been stable since 1.10. Inherited, a
dependency upgrade moves a published number and nothing fails; written, a test fails. The precedent
is `RF-7` — the filter's parameters are not an argument any caller passes — and `Q-014`'s option D
over option C, where the owner chose the version that is checkable over the output.

**What was live.** **A1 literal**, the same call with its defaults inherited, which is the most
faithful reading of the file and carries the silent-upgrade failure mode. **A2**, our own estimator
documented, discarded for `Q-014` option B's reason: it weakens the 0.269 comparison *less visibly*
than changing the filter would. Both are recorded in §8 A rather than deleted.

**What it does not decide.** The library. §8 D stays open: the reading showed the referent computes
no spectrum through MNE, so **D1's condition fails**, and `scipy` turns out to be installed here only
as MNE's transitive dependency, declared in no `pyproject.toml` — `ADR-0002` point 6's own shape.
If D lands on D3, `RF-15`'s eight values are the specification our implementation must meet.

## What was verified for this answer, and how

The reading of the referent's `stage4` was done on 2026-12-23 and is recorded with its `sha256` in
`2026-12-23T1012-stage4-read-first-hand.md`. **It was not re-fetched here and its checksum was not
re-verified**; what this entry adds is the arithmetic that reading implies, checked rather than
restated:

```bash
uv run python -c "
fs, nperseg = 250.0, 500
res = fs/nperseg
bins = [i*res for i in range(nperseg//2+1)]
for b,(lo,hi) in {'delta':(1,4),'theta':(4,8),'alpha':(8,13),'beta':(13,30),'highbeta':(30,40)}.items():
    inb = [f for f in bins if lo <= f < hi]
    print(b, len(inb), inb[0], inb[-1])
for n in (1500, 15000, 14999):
    print(n, 1 + (n - nperseg)//(nperseg//2))
print([f for f in bins if 1 <= f <= 2.0])"
```

```text
delta 6 1.0 3.5
theta 8 4.0 7.5
alpha 10 8.0 12.5
beta 34 13.0 29.5
highbeta 20 30.0 39.5
1500 5
15000 59
14999 58
[1.0, 1.5, 2.0]
```

Three things this fixes, all of them consequences of the answer rather than new decisions:

1. **The grid is 0.5 Hz**, 251 bins to Nyquist, and the bands hold 6, 8, 10, 34 and 20 bins. §8 A's
   own worked example — *"at 1 Hz resolution a `delta` band of 1-4 Hz contains three usable bins"* —
   was the arithmetic of a resolution the referent does not use, and is corrected in place.
2. **`Q-014`'s caveat is now a count.** Three of `delta`'s six bins sit at or below the filter's 2 Hz
   corner — 1.0, 1.5 and 2.0 Hz — where `MEASURED_RESPONSE` gives **0.02 %** surviving at 1 Hz and
   **25.00 %** at 2 Hz. The other three lie between 2 and 4 Hz and are **unmeasured**: `RF-4` forbids
   reading them off the curve, so no figure is claimed for them here.
3. **An epoch and its footing share a grid but not a variance.** The same `nperseg` of 500 serves
   both, so the frequency bins coincide exactly and a difference between them is well defined — but
   the epoch averages **5** segments and the 60 s footing **59** (**58** for `sub-003`'s truncated
   14,999). Whatever §8 C decides inherits that asymmetry; this entry does not decide C.

Also verified here, because D will need it and because it is a fact about this repository rather
than about the referent:

```bash
uv pip show scipy | head -6
```

`scipy 1.18.1`, **`Required-by: mne`** — installed, used by the reading's own measurements, and
declared in no `pyproject.toml`. That is the `tzdata` shape of issue `#78`: a dependency the project
rests on that nobody declared.

## What this entry does not claim

It is an answer to one question of four. It says nothing about **where** the signal is (§8 B), about
**which operator** expresses a feature against its footing (§8 C), or about **which library**
computes the spectrum (§8 D). No code was written: `RF-15` and `CA-12` are requirements, and the
first story under this PRD is still uncut because `CA-10` is unmet. And `RF-15`'s own sentence is the
honest one: these are the referent's parameters **as they resolve with `scipy` 1.18.1**, not "the
referent's parameters" without qualification.
