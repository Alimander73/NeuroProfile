---
date: 2026-12-24
type: decision
refs: [PRD-003, DS-003, Q-014]
---

# `PRD-003` §8 B answered: per channel, with the region derived by a mean

The owner answered the second of §8's four questions on 2026-12-24, hours after A. **Option B3**:
the band power is computed **per channel** and the referent's five regions are **derived from it**.
`RF-16` and `CA-13` carry it. **C and D stay open**, `CA-10` stays unmet and the PRD stays `draft`.

## The decision

The primary object is per channel — 19 channels × `RF-2`'s five bands = **95 absolute figures per
epoch** — and the five regions are each the **mean of their own channels' band powers**, **25 more**.
Both are emitted, both carry `RF-3`'s attenuation pair and `RF-11`'s provenance.

**Why B3 and not the other two, stated as the owner's reason rather than as a preference.** The
comparability is **free and reversible here**, which is not true in general and is true because of
what the reading found: the referent estimates its PSD **per channel** (line 370) and averages into
a region with `np.nanmean` (line 386). So a region figure derived from our per-channel figures **is**
the referent's figure, not a second route to something near it — one object and its summary, never
two measurements that can disagree.

- **B1**, regions only, was live. Discarded because it makes the topographic claim **in the layer
  that measures**, where nothing downstream can undo it. An ROI map is a claim about where the signal
  is; derived, it is a summary that can be ignored, and primary, it is a premise.
- **B2**, channels only, was live. Discarded because it drops the comparison with the published
  0.269 and leaves the aggregation step unwritten — the cost arrives later, at the moment somebody
  wants the comparison and has to invent the step under deadline.

**Two conditions came with the answer** and are in the requirement rather than in prose: the map is
`ROI_CHANNELS` **verbatim** through the referent's own alias table, never re-derived; and a region is
the **mean of powers**, never the power of a mean — the channels' samples are not averaged and then
transformed.

## What was verified for this answer

The map's coverage was **not taken on the reading's word**. `DS-003`'s 19 channel names come from its
own dataset card (line 64), the map and the alias table from the reading's literal extractions
(`2026-12-23T1012-stage4-read-first-hand.md`, lines 28-35 and 262-276 of the referent's file):

```bash
uv run python -c "
ds003 = ['Fp1','Fp2','F7','F3','Fz','F4','F8','T3','C3','Cz','C4','T4','T5','P3','Pz','P4','T6','O1','O2']
alias = {'T3':'T7','T4':'T8','T5':'P7','T6':'P8'}
roi = {'frontal':['Fp1','Fp2','F3','F4','F7','F8','Fz'],'central':['C3','C4','Cz'],'parietal':['P3','P4','Pz'],'temporal':['T7','T8','P7','P8'],'occipital':['O1','O2']}
m = [alias.get(c,c) for c in ds003]
assigned = {r:[c for c in m if c in chs] for r,chs in roi.items()}
print({r:len(v) for r,v in assigned.items()}, 'total', sum(len(v) for v in assigned.values()), 'of', len(m))
print('unassigned:', [c for c in m if not any(c in chs for chs in roi.values())])
print('declared but absent:', sorted({c for chs in roi.values() for c in chs} - set(m)))"
```

```text
{'frontal': 7, 'central': 3, 'parietal': 3, 'temporal': 4, 'occipital': 2} total 19 of 19
unassigned: []
declared but absent: []
```

**19 of 19 assigned, nothing left over, nothing declared and missing.** The map was written for this
montage, which is what makes adopting it a reading rather than a guess — and `CA-13` turns that into
a test, so a dataset the map was *not* written for cannot pass through it in silence.

## What this entry does not claim

It decides **B and nothing else**. The **relative** features and the three ratios per region that the
referent also emits are **not** in scope — §2 puts absolute band power in scope and nothing else —
and their ratio-of-means denominator spans 1-40 Hz, which is a question for whatever asks for them
rather than a thing settled here. The two per-channel features the referent singles out by name, the
F4−F3 alpha asymmetry and Fz theta, become **derivable** under `RF-16` without a special case, which
is not the same as being adopted; neither is adopted. **No code was written**: `RF-16` and `CA-13`
are requirements, and the first story stays uncut while `CA-10` is unmet.
