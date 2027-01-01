---
date: 2027-01-01
type: note
refs: [ADR-0005, "#221", "#222"]
---

# A changed name is not a changed machine, and `ADR-0005` assumes it is

Recorded at the owner's request after `#221`, which pinned `HostName` and declared the measured
value. **This note decides nothing** and `ADR-0005` stands as accepted.

`ADR-0005`'s *Bad, or to watch* says `platform.node()` can change and names three causes — *"a
renamed machine, a new VM, a reinstall"* — **all three about the machine**. On 2027-01-01 the name
changed and the machine did not: macOS leaves `HostName` unset and then takes the host name from
DHCP, and the owner travels, so a different router answered. The refusal named the machine, and
the machine was right.

The form is the one this repository keeps finding: **the ADR's reasoning was sound about the cause
it had imagined and silent about the one that happened.** `#221` removes the symptom here; it does
not teach the next reader of that refusal to look at the router.

## Where it is written, and why in two places

- **The ADR's own consequences**, as a dated note beside the bullet it qualifies, following
  `ADR-0004`'s 2026-12-11 form — *a postponement and its trigger, not a plan*. An accepted ADR is
  not edited (`workflow.md`), so the existing prose is untouched and the note sits under it.
- **`#222`**, because an open point that has to be *evaluated and closed* needs something that can
  close, and that is an issue. It carries the three ways it could settle, including **accepting it
  as it stands**, and the cost of the one that looks cleanest: `LocalHostName` is stable against
  travel but **not unique** — the `-2` in `MacBook-Pro-de-Vincenzo-2` is a Bonjour collision that
  already happened on this network, which `factory/budgets.yaml` records.

It blocks nothing. The factory launches from the declared machine again; the only gate still
refusing is the hour window, working as declared.
