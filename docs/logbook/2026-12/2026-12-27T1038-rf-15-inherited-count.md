---
date: 2026-12-27
type: note
refs: [PRD-003, RF-15, CA-12]
---

# `RF-15` said eight inherited defaults, and seven are

Story #117's pull request raised two things rather than resolving them, and one of them was a
miscount of mine in the contract. `RF-15`'s explanatory paragraph read *«the referent passes four
arguments and inherits eight»*. It inherits **seven**. Counted against the signature rather than
recalled:

```text
$ uv run python -c "import inspect; from scipy import signal as sp; ..."
welch parameters: ['x', 'fs', 'window', 'nperseg', 'noverlap', 'nfft', 'detrend',
                   'return_onesided', 'scaling', 'axis', 'average']
the referent passes: ['axis', 'fs', 'nperseg', 'x'] -> 4
it inherits: ['window', 'noverlap', 'nfft', 'detrend', 'return_onesided', 'scaling',
              'average'] -> 7
```

## Three counts, each right about something different

The story reported the gap as *«`CA-12` says eight values while issue #117's table has nine rows»*
and left it for the owner. Reconciled, there is no disagreement and one error:

| Count | What it counts | Standing |
| --- | --- | --- |
| **seven** | what the referent leaves to `scipy` | `RF-15` said eight. **Corrected here** |
| **eight** | those seven **plus `nperseg`**, which the referent computes rather than inherits | `CA-12` is right and unchanged |
| **nine** | those eight **plus the estimator**, which `RF-15` and `RF-18` chose | the constant in `signal/spectra.py` is right and unchanged |

Nothing the requirement demands moves: every one of them is written, and none is an argument a
caller passes. What was wrong was a sentence explaining *why*, and the correction stays in place with
its date rather than being deleted, so the next reader sees what it said.

## What this does not fix

`CA-12`'s other two clauses — a band power over a **closed** interval rather than `[fmin, fmax)`,
and the per-band bin counts at 250 Hz — **cannot be satisfied by story #117**, which names no band.
That is a fault in how I cut the stories, not in the criterion: `CA-12` sits on #117 alone, and half
of it needs #119. Noted on both issues; the slicing is left as it is, because moving a criterion
between stories after one of them is implemented buys nothing that a note does not.

Found while verifying #124 rather than by reading the PRD again, which is the argument for the rule
that a figure travels with the command that produced it.
