# Logbook

What was done and, above all, **why**. The conversation is not the record: if a decision only
exists in a chat, it does not exist.

## How it is written

**One file per entry**, in `docs/logbook/YYYY-MM/`, named `YYYY-MM-DDTHHMM-<slug>.md`. One file
per entry so that two pull requests opened in parallel never touch the same path — a shared
monthly file is the single most reliable way to make every parallel branch conflict.

Entries are append-only. An entry that turns out to be wrong gets a later entry correcting it,
with a reference; it is not edited.

## Frontmatter

```yaml
---
date: 2026-12-07
type: decision        # decision | milestone | note
refs: [ADR-0001]      # ADRs, PRDs, issues, pull requests, Q- identifiers
---
```

- **`decision`** — there is a reason worth remembering and alternatives that were discarded. If
  the decision is architectural it belongs in an ADR, and the entry points at it.
- **`milestone`** — something is finished and verified.
- **`note`** — everything else worth knowing later.

## What an entry must contain

- What changed.
- Why, with the alternatives that were live at the time.
- What was measured, and with which command.
- What was **not** done, or could not be verified, and why.
- What it leaves pending, and who has to decide it.

The last two are the ones that make the logbook worth reading six months later.
