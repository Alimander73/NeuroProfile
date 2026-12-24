---
date: 2026-12-24
type: milestone
refs: [PRD-003, ADR-0006, ADR-0002, Q-014]
---

# `PRD-003` §8 D answered: `scipy` computes the spectrum, and `ADR-0006` is not amended

The owner answered the last of §8's four questions on 2026-12-24. **Option D2**: `scipy.signal.welch`
computes the PSD, declared by the story that first needs it and called from one named place.
`RF-18` and `CA-15` carry it. **All four questions are now answered and `CA-10` is met.**

## The decision

**`scipy`**, declared as `scipy>=1.18` — the version `RF-15`'s eight parameters were resolved against,
not the referent's unpinned `>=1.10` — with every one of those parameters passed explicitly, and the
call made from **one module**, asserted in a test the way `MNE_ALLOWED` asserts MNE's two call sites.

**D1 was declined on a fact, not on a preference.** It was right *if and only if* the referent
computed its PSD through MNE. It does not: over its 1,236 lines `grep -n "mne\."` returns **one
line**, 680, which reads a `.fif`, while the spectrum is `scipy`'s at line 370 and its epochs never
pass through MNE at all. So the argument that decided `ADR-0006` itself — match the **application**
and not only the parameters — points at `scipy` here exactly as it pointed at MNE for the filter.
**`ADR-0006` is not amended, two call sites still means two**, and the ADR carries a dated note
saying the decision it reserved has been taken and left it unchanged.

**D3 was live.** Discarded because it proves nothing about equivalence with the referent while
turning `RF-15`'s eight parameters into a specification somebody must re-implement and verify — and
the periodic Hann window's own normalisation under `scaling="density"` is where such a
re-implementation drifts by a percent that no test would be looking for.

## The fact that made D2 cheap, verified here

```bash
uv pip show scipy | head -6
```

```text
Name: scipy
Version: 1.18.1
Location: .../.venv/lib/python3.13/site-packages
Requires: numpy
Required-by: mne
```

`scipy` is **not a new install; it is an undeclared one** — present only as MNE's transitive
dependency, named in no `pyproject.toml`. That is exactly the shape `ADR-0002` point 6 exists to
prevent and the one issue `#78` found in `tzdata`, where the factory's portability rested on a
package nobody had declared. `CA-15` therefore fails `scipy` used while absent from the runtime
dependencies: the `tzdata` failure caught **before** it happens rather than after.

**Nothing was added to `pyproject.toml` today**, and that is the rule rather than an omission:
`ADR-0002` point 6 says a dependency is declared **by the piece that first needs it**, and no piece
computes a spectrum yet. The declaration belongs in the story that does.

## Where this leaves the PRD

Four decisions, four requirements, four criteria, and **none of them a default**:

| §8 | Answered | Carried by |
| --- | --- | --- |
| **A** — the estimator and its parameters | Welch, the referent's, **written out** rather than inherited | `RF-15`, `CA-12` |
| **B** — per channel or per region | **Per channel**, the five regions derived by a mean | `RF-16`, `CA-13` |
| **C** — the operator against the footing | **`log10(power / footing)`**, the pair carried so the referent's subtraction is reconstructible | `RF-17`, `CA-14`, and `RF-9`/`RF-11` amended |
| **D** — MNE, `scipy` or neither | **`scipy`**, declared and called from one place; `ADR-0006` unchanged | `RF-18`, `CA-15` |

**`CA-10` is met** and no longer holds this PRD in `draft`. What holds it there is
[`workflow.md`](../../process/workflow.md) **step 3**, which is the owner's and is not a criterion:
moving a PRD to `ready` was his on 2026-12-10 for `PRD-001` and on 2026-12-11 for `PRD-002`, and the
first story stays uncut until he takes it.

**No code was written on any of the four.** Every one of them is a requirement with a test described
and not yet written, which is the order `CLAUDE.md` asks for: the documentation is the contract, and
the code comes second.
