---
date: 2026-12-30
type: decision
refs: ["#176", "#175", "#155", ADR-0006, PRD-004]
---

# `#176` decided: one base for *this input cannot be processed*, and a traceback for everything else

The owner decided both open issues on 2026-12-30. `#175` closed on **option A** — the `KeyError`
stays, because measuring found ten of them in five modules and `brainvision.py`'s two are instances
of a convention rather than a lapse in it. `#176` closed on **the rule**, implemented here.

## What was wrong

`features_command.main` caught **four exception names** and the modules its walk calls raise **ten
more families**. A list of names is always one module behind, and it answers the wrong question:
not *what kind of problem is this?* but *which module happened to raise it?*

## The rule

| Base | Means | What the command does |
| --- | --- | --- |
| `RefusalError(ValueError)` | this **input** cannot be processed | the reason, and exit `2` |
| `InvariantError(AssertionError)` | this **code** contradicts itself | nothing — a traceback |

Both live in `src/neuroprofile/refusal.py`, which **imports nothing but `__future__`** and is
imported by `data/` and `signal/` alike. That is a shared module across two layers that otherwise
meet only in `domain/`, so it is recorded in `docs/architecture/overview.md` as a deliberate
exception rather than left to be discovered. A module that cannot do anything cannot become the
place the layers leak into each other.

## The measurement that changed the answer, and this is the part worth remembering

`#176` was opened on `FilterError` and its comment counted **ten** uncaught families. Reading their
raise sites one by one says something else:

| | Families | What they are |
| --- | --- | --- |
| whole refusals | **3** | `DatasetError`, `SamplesError`, `EventsError` — every site a statement about the file |
| split | **2** | `FilterError` (6 of 9 sites) and `WindowError` (4 of 6) |
| guards, and correctly so | **5** | `RejectionError`, `SpectrumError`, `AttenuationError`, `BandError`, `ProvenanceError` |

The five are not a backlog. `RejectionError` and `SpectrumError` check that a segment is
two-dimensional and holds a channel and a sample; `BandError` refuses a band that is not one of
`RF-2`'s five; `ProvenanceError` catches an epoch whose length `PRD-002` guarantees. **No file can
arrange any of them**, and the command tracebacking on them is right. Counting the families said
ten doors to close; reading them said three and two halves, and five that should stay open.

So the honest summary of this change is **narrower than the issue promised and more correct**: the
`ProvenanceError` traceback demonstrated at 16:38 is **not fixed**, because it should not be.

## The two splits

**`FilterError`.** Three of `_check_parameters`' four problems are about `FilterParameters` alone —
an order below 1, a high-pass at or above its low-pass, a high-pass at or below zero — and
`DS003_FILTER` is frozen while `reported_tables` passes no parameters, so they can only fail if the
repository contradicts itself. They raise `FilterDeclarationError(InvariantError)` now. The fourth,
the Nyquist check, **stays a refusal**: it compares a frozen constant against *this recording's*
sampling rate, so the recording is what makes it fail. That is `#176`'s six-three split, and it is
the thing the issue said must not be decided in passing.

**`WindowError`.** Two of its six sites are invariants — dropout annotations paired with another
recording's trials, and a trial count that does not match the epochs emitted. Both objects are read
by the layer above and handed in together, so a mismatch is this code pairing them wrongly. They
raise `InvariantError`.

## What the rule bought immediately, with no clause added

An events table that contradicts its own declared shape — six task bands where `DS003_DIFFICULTY`
declares seven — now **ends in a sentence and exit `2`** instead of a traceback. Nobody edited the
command to get that: `EventsError` became a `RefusalError` and the `except` that `#155` put there
for unreadable samples caught it. That is the whole argument for a base over a list, and it has a
test built on the fixture of 16:38, which is what made testing it possible at all.

## Seen to fail

- `EventsError` reparented back to `ValueError`: **2 failed** — the behavioural test through the
  command, and `test_a_refusal_is_catchable_as_one[EventsError]`.
- The three declaration problems of the filter now assert they are **not** refusals, so making one
  into a refusal fails too. That half of the rule is asserted as firmly as the other, because
  turning a guard into a refusal is a one-word edit that no test would otherwise notice.

## What did not change

No requirement, no criterion, **no metric, no split, no model, no result**. `RefusalError` is a
`ValueError`, which every family inheriting it already was, so no existing caller changed behaviour.
The suite goes from 1,251 to **1,266**.
