---
date: 2026-12-27
type: decision
refs: [ADR-0002, ADR-0003]
---

# The dependabot alert, assessed and left open

Since 2026-12-22 every push has printed *«GitHub found 1 vulnerability on
Alimander73/NeuroProfile's default branch (1 moderate)»*. It is real, it is not actionable, and it
is **not dismissed**. What it is, read from the API rather than from the banner:

```text
$ gh api repos/Alimander73/NeuroProfile/dependabot/alerts --jq '...'
pkg:       pillow            scope:     runtime        manifest: uv.lock
severity:  medium            ghsa:      GHSA-rr9w-vmjp-9cg9
cve:       CVE-2026-137940   created:   2026-12-22
summary:   Pillow: ImageMath integer division and modulo can trigger a hardware exception
vulnerable: <= 13.0.0        first_patched_version: null
```

## Two facts settle what can be done, and what is at risk

**There is nothing to upgrade to.** `first_patched_version` is `null` and the vulnerable range is
`<= 13.0.0`, which is the current release. No version bump, no pin and no lock refresh changes this
today.

**Nothing here reaches the code.** Pillow is three levels down a chain nobody chose directly, and no
file in the repository imports it or the package that pulls it:

```text
$ uv tree
neuroprofile v0.0.0
└── mne v1.13.2
    └── matplotlib v3.11.2
        └── pillow v13.0.0

$ uv pip show pillow | grep -i 'version\|required-by'
Version: 13.0.0
Required-by: matplotlib

$ grep -rn "PIL\|ImageMath\|matplotlib" src tests factory .claude --include=*.py
(no match)
```

The advisory is about `ImageMath`, which evaluates expressions. Nothing in this repository calls
Pillow at all, let alone with an expression from outside, and `ADR-0003` keeps the only external
input - the recordings - out of Git and out of any image path.

## Why it is left open rather than dismissed

Dismissing it would hide an **unpatched** vulnerability that is genuinely present in the lock file,
and a dismissal is not revisited. Open, it is accurate: the package is there, the fix does not exist
yet, and the moment a patched Pillow is published `uv lock --upgrade-package pillow` closes it. The
cost of leaving it is a banner on every push, which is a true statement rather than noise.

What this entry buys is that nobody has to assess it twice: the next reader sees that the exposure
was measured, not assumed, and sees the command that would close it.
