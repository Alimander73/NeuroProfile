---
date: 2026-12-28
type: decision
refs: [Q-018, Q-017, Q-013, Q-007, RF-7, DS-003, "#109"]
---

# `Q-018` is closed on option A, and it is the first question here to close changing nothing

The owner took **option A** on 2026-12-28, on the agent's recommendation, hours after the agent ran
the measurement that option **B** asked for. `Q-018` is the **thirteenth** question in
[`open-questions.md`](../../science/open-questions.md) to close, and the **second** — after `Q-017`
— to be raised, measured and decided on the same day.

## What was decided

*The margin is sufficient, and this closes.* But the margin is not what makes it defensible. **Under
`Phase.ZERO_PHASE` there is no transient to have a margin against** — measured at
**0.0 µV at every sample of every channel of all 18 participants**, at tolerances of 100, 10, 1 and
0.1 µV alike, and recorded with its program and unedited output in
[`2026-12-28T1701-the-transient-under-zero-phase-is-zero.md`](2026-12-28T1701-the-transient-under-zero-phase-is-zero.md).

The 12.3 s margin measured earlier the same day in
[`2026-12-28T1407-the-dc-offset-and-where-the-first-window-starts.md`](2026-12-28T1407-the-dc-offset-and-where-the-first-window-starts.md)
turns out to protect nothing. It would be as safe at 0 s.

## Why A, and why not keep B standing

Once **B** had run, the only real alternative was to keep the question open as a standing obligation
to re-measure. It was declined for a reason worth writing down: **B's answer does not depend on
anything that changes.** Not on the data, not on a threshold, not on a participant — it depends on
the **phase**, and `RF-7`'s *declared equals applied* makes the phase travel with every figure. A
question kept open against a change that cannot happen silently is a question kept open against
nothing.

**C** — subtract the channel mean before filtering — would remove a cause that does not exist here,
and **D** — trim a lead-in — would discard real signal to avoid nothing. Both were declined on the
measurement rather than on preference, and C carried the unverified comparability risk with the
referent's `stage2_preprocess.py` on top of that.

## What stays on the record rather than closing with it

**`Phase.SINGLE_PASS` is still representable.** `FilterParameters` accepts it, `PASSES` maps it, and
under it the same 1.46 V offset produces a transient of **2.712 s** reaching **1,276,379 µV**. That
figure belongs to this closure and is kept beside it, so that whoever first declares that phase finds
it here rather than discovering it. It is **not a new question**: nothing selects it today, and
nothing can select it without declaring it.

**The referent's `stage2_preprocess.py` is still unread.** It mattered only because option C would
have diverged from it. With A taken, nothing changes, so the comparability question does not arise —
it is **not answered, only no longer in the way**.

## What closing it changed

**Nothing.** No requirement, no criterion, no figure, no line of `signal/`, and `PRD-003` stays
`done`. `Q-018` is the first question in this file to close without moving anything at all, and that
is the point rather than an oddity: **it closes because something was measured, not because it was
waved away.**

The documents that had to follow it: `open-questions.md` carries the closure and the verdict against
each of the four options, and `docs/README.md`'s count moves from *twelve of seventeen* to
**thirteen of eighteen** in a dated correction, with the five that remain unchanged — `Q-004`,
`Q-005`, `Q-006`, `Q-008` and `Q-016`.

## What the whole thread cost, and what it bought

Issue `#109` arrived as promotion wrapped around two signal-processing observations. The first was
already discharged and more strongly than it asked. The second was never looked at here, and it would
have been easy to discard with the envelope.

It took two programs and an afternoon. What it bought is not *nothing happens*: it is **why nothing
happens, and exactly when it would.** The issue reported the phase doubling the effective order and
the startup transient as two separate points. They are one: **the phase that doubles the order is the
phase that removes the transient.** Connecting them is what the measurement did and what the issue did
not.
