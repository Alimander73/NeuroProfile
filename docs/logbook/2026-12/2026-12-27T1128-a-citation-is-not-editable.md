---
date: 2026-12-27
type: decision
refs: [ADR-0002]
---

# A quotation of someone else's code is not editable by a style tool

`docs/**/*.md` leaves the formatter, by the owner's decision on 2026-12-27. The lint is untouched;
so is every other path.

## What was happening

```text
$ find docs -type f | sed 's/.*\.//' | sort | uniq -c
 132 md
$ uv run ruff format --check docs        # before
132 files already formatted
```

All 132 files under `docs/` are Markdown and none is Python, and the formatter was reading every one
of them, because `ruff format` rewrites Python fenced blocks inside Markdown and `src = ["src",
"tests"]` governs module resolution rather than what is formatted. Measured on a probe rather than
recalled:

```text
$ printf '# t\n\n```python\nx = { 1:2 }\nif a: b=1\n```\n' > probe.md
$ uv run ruff format --check probe.md
unformatted: File would be reformatted
3 | ```python
  - x = { 1:2 }
  - if a: b=1
4 + x = {1: 2}
5 + if a:
6 +     b = 1
```

A ` ```text ` fence is left alone; a ` ```python ` fence is rewritten.

## Why it matters, and it is not hypothetical

On 2026-12-24 this rewrote a block in a logbook entry that was **quoting the referent's source**, and
the formatter's complaint about a single invented space is what exposed the real fault: the
quotation was a condensation, with a line dropped, alignment invented and an `if/else` turned into a
ternary, inside an entry whose whole value is that it carries a `sha256`. Had the formatter simply
been run, the one signal there was would have been erased.

## Why nothing is lost

```text
$ uv run ruff check probe.md
warning: No Python files found under the given path(s)
All checks passed!
```

**The lint never looked at Markdown at all.** These blocks were not checked and then formatted; they
were only formatted. The whole of the cost is that examples we write ourselves stop being formatted
for us, and the rule for a quotation of external code is unchanged: it goes in a ` ```text ` fence,
which the formatter leaves alone whatever this setting says.

## What was considered and refused

Keeping the convention alone, with no mechanism. `CLAUDE.md` says of the secrets rule that since
2026-12-08 push protection gives it *«a mechanism and not only discipline behind it»*. A convention
that a tool can silently violate is the state that sentence describes as insufficient.

## Scope

```text
$ uv run ruff format --check .           # after
57 files already formatted               # 48 .py + 9 .md outside docs/
```

`README.md`, `CLAUDE.md` and the seven other Markdown files outside `docs/` **are still formatted**.
They hold our own text rather than quotations, so the narrower exclusion is the one taken; widening
it to `**/*.md` stays available and is not done here.
