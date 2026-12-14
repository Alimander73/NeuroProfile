---
date: 2026-12-14
type: decision
refs: [ADR-0004, ADR-0005, issue-91, issue-87]
---

# The window admits the evening, because the first run is attended and 01:00 is not

`ADR-0004` point 3 says every number in `factory/budgets.yaml` *"carries an inline comment with the
date it changed and the measurement that justified the change … it makes a budget a measured
quantity with a history instead of a guess that nobody dares touch."* **This is the first time that
rule has been used.** The owner decided the change on 2026-12-14; no agent moves a ceiling.

## What was refused, and why waiting would not have helped

With the CLI installed and logged in, the factory's first run was stopped by gate 4:

```
gates:    refused: 22:07 is outside global.allowed_hours '01:00-07:00' in Europe/Madrid
```

The declared reason for that window was *"outside the hours the owner works interactively"*. **That
reason is sound for an unattended run, and the factory has none.** At rung 0 a person reads every
run and `auto_merge: false` makes that the whole bargain. So the night window, which exists to keep
unattended runs out of working hours, was about to postpone the one run that most wants somebody
watching: the run that first answers whether `total_cost_usd` comes back with a figure or a zero,
whether the worktree opens and closes clean, whether the guard refuses something outside a test, and
whether a ledger row carries its ten keys.

Waiting for 01:00 buys that run no supervision. It buys a later start with nobody there.

`21:00-07:00` keeps the working day out, stays a window rather than an always, and puts `gates.py`'s
midnight crossing against the real declaration, where it had only ever been seen to work against
fixtures.

## The alternative that was discarded, and it is the interesting one

The tempting fix was **an attended exception**: a flag, or a `--now` that says a person is watching,
letting the gate stand aside when someone is at the keyboard.

It was refused, and not for effort. A gate with an exemption is two rules, and the second one is
always the one nobody tests. `ADR-0004`'s whole shape is that a budget is *a declaration you can
read*; "01:00-07:00 unless someone says otherwise" is not readable, and an agent that could plead
attendance would be an agent arguing with its own ceiling. **Moving the ceiling in the open, with
its date and its reason, is the mechanism this repository already chose.** The gate stays one rule
with one reading.

That also keeps the change honest about what it costs: the factory may now start at 21:00 whether or
not anybody is in fact watching. That is a real widening, written down as one, and not disguised as
a safety feature.

## The test, and why it does not pin the string

Seen to fail first, which for factory work is the point and not a formality:

```
E       AssertionError: the evening is when a person is there to read the run
E       assert False
E        +  where False = _window_admits(datetime.datetime(2026, 12, 14, 21, 7, tzinfo=ZoneInfo(key='Europe/Madrid')))
FAILED tests/test_budgets.py::test_the_declared_window_admits_the_evening_and_still_refuses_the_working_day
1 failed, 10 passed
```

The other two assertions of the same test passed against the unchanged value - 03:00 is in, 12:00 is
out - so what failed is exactly the evening, and nothing else moved.

`test_the_declared_window_admits_the_evening_and_still_refuses_the_working_day` asks the **gate**
about the **real declaration**, with every other argument made harmless so that hours are the only
thing left that can refuse. It asserts the property the owner decided and not the string he decided
it as: a test holding `"21:00-07:00"` would only restate the file. This one survives the hours being
tuned again and still refuses the one thing the change must not become - **a factory open all day**.

## What this unblocked

```
agent:    qa-validation-engineer
gates:    allowed
```

**The first `allowed` the gates have ever said outside a test.** `ops/runs/` is still empty: the
launch itself is the owner's to authorise, since it is the first run that spends money.

Its subject is ready too. Pull request `#90` - `gh` joining the guard's network gate - is open and
green on four jobs, and reviewing an open pull request is the `QA & Validation Engineer`'s only job.
The factory's first run would be the factory reading the change that closes the hole in its own
guard.
