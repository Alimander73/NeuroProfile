---
date: 2026-12-08
type: decision
refs: [Q-002, Q-003, Q-005, ADR-0002, ADR-0004]
---

# The split policy, and the first product code in the repository

## What was written

- `docs/science/validation-protocol.md`, status **`proposed`** — one rule per claim, C-1 unseen
  participant, C-2 unseen session, C-3 unseen device.
- `src/neuroprofile/validation.py` — the rules that execute. **The first module of the product.**
- `tests/test_validation.py` — 21 assertions, which is the part `Q-003` says makes the policy real.
- `Q-003` moved from open to answered-pending-acceptance; the documentation map gained the protocol.

The protocol is `proposed` and not accepted because `CLAUDE.md` reserves the validation
methodology, the splits and the leakage rules to the owner. The question closes when the owner
accepts it, not when the file exists.

## Why one rule per claim, and not one rule

The owner asked, earlier in the day, what a "claim" was — which exposed that this had been
presented as a choice between splits. It is not a choice. The specification's section 7 requires
leakage prevention *"especialmente entre sesiones y participantes"* **and** generalisation *"entre
personas y dispositivos"*, so all three claims are in scope by the owner's own statement and each
needs its own split and its own number.

Alternatives that were live:

- **One strict rule — split by participant, always.** Rejected. It is the floor, not the policy: it
  cannot express the session claim at all, and the product's own promise, a profile that evolves
  over time, *is* a session claim rather than a participant one.
- **Let each experiment choose its split and record it.** Rejected. That is what produces a
  repository of numbers nobody can compare, and it puts the decision in the place with the least
  incentive to be strict.
- **Use `scikit-learn`'s `GroupKFold` and skip the module.** Rejected for now, and the reason is
  ADR-0002 point 6: dependencies are declared when first needed. What is needed here is not a
  splitter — `GroupKFold` is fine — it is the **checker**, which has no equivalent in that library:
  nothing there reads a split somebody else made and refuses it for a named claim. The splitters in
  this module exist to be crossed against the checker in the tests and are thirty lines; when real
  modelling arrives, the splitters may well be replaced by `scikit-learn` and the checker kept.

## The design decision worth remembering

**The checker and the splitters are independent, and the tests cross them.** `violations` reads a
split and reports what is wrong with it for a named claim; it never builds one.
`leave_one_group_out` and `grouped_k_fold` build splits; they never judge one. Every fold a splitter
produces is handed to the checker in the tests, so a bug would have to exist identically in both
halves to pass.

The second decision: **the claim is the key.** For C-2 the unit that may not cross the split is the
session *within* the participant, and the participant appearing on both sides is the design. A
checker that flagged it would be technically stricter and practically worse, because a checker that
refuses legitimate work is the one people switch off. There is a test asserting exactly that
permissiveness.

## What was measured

| Check | Command | Result |
|---|---|---|
| Suite | `uv run --frozen pytest -q` | **43 passed**, up from 22 |
| Lint and format | `uv run --frozen ruff check .`, `ruff format --check .` | clean, 34 files |

### Two deliberate breaks

A test suite that has never failed on purpose is a suite nobody has checked.

| Break | Result |
|---|---|
| `violations` made to return `[]` always — the checker goes blind | **6 failed, 15 passed** |
| `grouped_k_fold` made to put every unit on both sides — the splitter leaks | **5 failed, 16 passed** |
| Restored | 21 passed |

Both were caught, and by different tests: the first by the positive controls on the checker, the
second by the "every fold is clean" tests that cross the splitter against it. That is the structure
doing what it was built for rather than the tests agreeing with the code.

The sharpest single assertion is `test_a_random_split_over_epochs_is_refused`: it interleaves epochs
the way anyone reaches for first, and requires all six participants to be named in the refusal. That
split is the one that produces a publishable-looking number and licenses nothing.

## What the protocol refuses to report, and why that is the point

- **A random split over epochs.** It licenses only "works on more data from the same people, the
  same day, the same cap". The number is not wrong; the sentence people read into it is.
- **A single dataset.** Section 7 of the specification: one dataset is a result, not a validation.
- **A mean without its dispersion** (`Q-005`). With `DS-002`'s fifteen participants, which five land
  in the test set moves the score more than the model does.

## What this does not cover, stated so nobody reads C-1 as a guarantee

- `DS-003` **cannot** support C-2: one session per participant. The claim is unavailable there and
  its absence is stated rather than approximated by a within-session split.
- C-3 is **weak by construction**. A failure can be hardware, montage, reference, population, task
  or label definition. It answers "did it transfer", never "why not".
- `DS-001`'s adaptive difficulty is confounded with ability. **No split repairs it**, because it is
  not leakage — it is a limit on what the label means.
- Epochs adjacent in time remain correlated *inside* the training side. That inflates confidence in
  a score rather than the score, so it belongs with `Q-005`.
- Preprocessing leakage is stated as a rule in C-1 — fitting a scaler or an ICA on all the data
  leaks without a single epoch crossing over — but **nothing asserts it yet**, because there is no
  preprocessing code to assert it against. It is a rule with no control, and that is the one gap in
  this work that matters.

## Now due, because the first typed module exists

`ADR-0002` deferred `mypy` to "the first typed module". This is it. Adding it changes what every
check runs and therefore the CI, so it is not done here on an agent's initiative; it is listed
below.

## Pending, and who decides

| Pending | Who decides |
|---|---|
| Accepting the protocol, which is what closes `Q-003` | Owner |
| `mypy`, now that a typed module exists | Owner |
| A control for the preprocessing-leakage rule, once there is preprocessing | Agent, when the code exists |
| Counting `DS-002`'s sessions in the files, which decides whether C-2 is usable at all | Agent |
| The verdicts on DS-001 to DS-003, which `Q-001` waits on | Owner |
| `Q-004` the baseline, `Q-005` the metric and uncertainty, `Q-007` rejection | Owner approves |
