---
date: 2027-01-01
type: decision
refs: [ADR-0005, ADR-0004, "factory/budgets.yaml", "#91"]
---

# The declared host was never this machine's name, it was the network's

The factory refused to launch tonight, and its reason named the machine:

```
machine: MBPdeVincenzo2.station
gates:   refused: this is 'MBPdeVincenzo2.station' and the factory launches only from
         'MacBook-Pro-de-Vincenzo-2.local' (ADR-0005, point 1)
```

**The machine had not changed.** The owner travels with this laptop and the routers change under
it — different country, different DHCP server, different domain. That is the whole cause:

| measured the evening it refused | |
|---|---|
| `scutil --get HostName` | **`HostName: not set`** |
| `scutil --get LocalHostName` | `MacBook-Pro-de-Vincenzo-2` |
| `ipconfig getpacket en0` | `domain_name (string): station` |
| `platform.node()` | `MBPdeVincenzo2.station` |

macOS leaves `HostName` unset by default and then **takes the host name from the network**, so
`platform.node()` is whatever the current router says. Not even the first half was the machine's:
`LocalHostName` carries hyphens and the name the gate saw does not, so the router supplied the
whole string. And `MacBook-Pro-de-Vincenzo-2.local`, declared on 2026-12-13 with the measurement
that produced it, was **the name one particular network was handing out that day** — correctly
measured, and never a property of the machine.

## What was done

Fixed at the source rather than chased from the repository, by the owner on his own machine:

```
sudo scutil --set HostName neuroprofile-launcher
```

`HostName` is now pinned, so no network can supply it again. `launch_host` carries what
`platform.node()` printed **after** that command — measured, not predicted, which is why the
declaration waited for the command instead of anticipating it. The gate then refused on the hour
alone, which is the gate working:

```
machine: neuroprofile-launcher
gates:   refused: 20:39 is outside global.allowed_hours '21:00-07:00' in Europe/Madrid
```

The name says what the machine is **for** rather than which laptop it is, so it survives the
launcher becoming another machine. It is deliberately not a `.local` name: that domain is Bonjour's.

## The alternatives, while they were still live

- **Declare `MBPdeVincenzo2.station`.** Rejected: it would have worked tonight and broken at the
  next border. The previous value failed for exactly this reason, so repeating the shape would be
  repeating the defect with a fresher string.
- **Compare `LocalHostName` instead, which no network supplies.** This addresses the cause at the
  deepest point and was **not** taken tonight: `ADR-0005` point 1 names `platform.node()` in its
  own words, so changing what is compared is amending an accepted decision. That belongs to the
  owner and to an ADR, not to an evening's fix.

## What this leaves open, stated rather than closed

**`ADR-0005`'s consequences do not list this case.** They name *"a renamed machine, a new VM, a
reinstall"* — all three about the machine — and conclude that the factory *"refuses to run until
the declaration is updated"*. Tonight the declaration was stale while the machine was unchanged,
and the refusal read as though the laptop were the wrong one. Pinning `HostName` makes that
unreachable **on this machine**; it does not correct the ADR's reasoning, and the next person to
read that refusal has nothing in the ADR telling them to look at the router. Whether the ADR says
so is the owner's.

The factory has still run **three times in total**, all in December, and `ops/runs/` holds **no
rows this month**.
