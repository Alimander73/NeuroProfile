---
date: 2027-01-02
type: decision
refs: [PRD-005, RF-1, RF-11, RF-16, RF-17, CA-7, CA-8, "#198", "#218", "#220", "#225"]
---

# One command, and a rule that was per participant all along

Story `#225`, the tenth of epic `#198` and the one the slice left out. Nine stories built modules;
none built the entry point the epic's own first sentence promises - *"a person ... writes **one
command**"* - although `RF-16` (*"the command ... rejects, with the reason"*), `RF-17` (*"the
command does not reach the network"*) and `CA-11` (the owner running it) all presuppose it. Not a
change of scope: the wiring that was left out, by a slice that made sure every requirement was
cited once without asking whether anything executed them.

## The decision: carry the rejection caveat per participant

`#206` wrote, and `#218` merged, this:

```python
if len(stated) != 1:
    raise ClaimError("... Q-007's rule is over the whole dataset, so two of them mean two
                      datasets were read.")
```

**The premise is false, and the sentence it guards says so in its own words.** Measured on a table
written for two participants:

```
18 rejection rows; scopes=['epoch']
--- sentence 1: participants=['sub-001']
--- sentence 2: participants=['sub-002']
```

The two differ in exactly one place:

```
- ... Over 9 epochs of sub-001, tutorial items included ...
+ ... Over 9 epochs of sub-002, tutorial items included ...
```

`Q-007`'s rule is computed over **one participant's** epochs, and the caveat **names the
participant it is about**. Two sentences mean two participants. `DS-003` has eighteen, so it would
write eighteen, and this refused at the second - the dataset this PRD exists for could not pass
the module meant to carry its caveats.

### What replaces it

`Inherited.rejection` is now a `ParticipantRejection` per participant, each holding that
participant's bands. Three alternatives were weighed:

- **Sum the bands across participants.** Rejected: *"4 of 8"* is a figure no caveat states and
  nobody agreed to, and it would make the caveats coarser than the scores they travel with, which
  `RF-10` keeps per participant.
- **Keep one sentence and drop the rest.** Rejected for the reason `#218` itself gave about the
  `label` caveat: keeping one asserts of every participant something true of one.
- **Refuse nothing at all.** Rejected: there is a real invariant left. **One participant has one
  sentence**, so two sentences about the *same* participant mean that participant was read twice,
  and that is what the refusal now says.

`covers` is unchanged and is now given every participant's bands together, because a participant
who never saw a band has nothing to report for it while the label space is the dataset's. **What
it still does not check** is each participant against their own bands - the stricter question,
needing each participant's own label space, which `inherited_from` is not given.

### Why it survived review

The fixture had **one participant**, and with one participant a rule per participant and a rule
per dataset produce the same single sentence. This is `#220`'s shape for the seventh time, and the
first where the fixture hid **a rule that is wrong** rather than a test that is empty. Three of the
new tests were seen to fail against the old rule; one of them,
`test_the_one_participant_fixture_could_not_have_shown_this`, exists so that the day that fixture
gains a participant the reasoning above fails out loud instead of quietly ceasing to be true.

A second fixture limit is recorded rather than papered over: both synthetic participants reject
**nothing**, so their band figures are identical and the real table cannot show that differing
figures are kept apart. That is asserted on a hand-built pair instead, with the reason stated - the
point is a shape, not a number.

## The second finding: `domain/` may not touch the filesystem

`test_no_module_outside_the_data_layer_touches_the_filesystem` refuses `.resolve()` and **importing
`pathlib`**, not only opening a file. The command was written with its own `open()` calls and the
guard caught it. Moved into `data/`: `baseline_output.py` (the three files, `lineterminator="\n"`
so the two platforms agree, which `CA-8` needs), `feature_table.read_beside` (the caveats, named
after the table rather than passed in, so they cannot describe other figures), and
`experiments.repository_root`, `commit_that_added` and `default_ledger`. The command now holds
strings and decides **what** a result says; `data/` decides where it lands and in what bytes.

`features_command` already worked this way. The boundary did its job.

## What the command does, and what it still does not

`neuroprofile baseline <table>`: verify the table against every digest its manifest names, build
the eighteen folds, **record the floor run before the model run** (`append` refuses the inverse),
score, assemble the three floors, carry the caveats, write the scores per participant, the caveats
and the result.

**`RF-16`'s exit `2` has now executed**, for the first time since `#200` wrote it: five refusals -
a missing table, a tampered one, missing caveats, a table with no figures, and the reason printed.
`CA-8` runs the command **twice** and compares, rather than simulating a second run.

**Nothing has been run on `DS-003`.** `ops/experiments/` is empty, no result exists, and no figure
from this repository may be reported. `CA-11` is the owner's and needs a first run.
