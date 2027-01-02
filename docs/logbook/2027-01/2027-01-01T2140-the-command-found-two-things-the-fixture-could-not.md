---
date: 2027-01-01
type: note
refs: [PRD-005, RF-11, CA-7, "#218", "#220", "#225"]
---

# The command found two things one participant could not show

Story `#225` is **not finished** and its branch is
`claude/prd-005-story-225-one-command`, with no pull request. Writing the entry point found two
things in merged code, and neither is the command's to paper over.

## One: `claims.py` refuses `DS-003`

`inherited_from` refuses more than one rejection caveat, saying *"Q-007's rule is over the whole
dataset, so two of them mean two datasets were read"*, and `#218` shipped a test asserting that
sentence by name. **The premise is false.** Measured against a table written for two
participants:

```
18 rejection rows; scopes=['epoch']
--- sentence 1: participants=['sub-001']
--- sentence 2: participants=['sub-002']
```

The caveat is **epoch-scoped and carries each participant's own per-band counts**. Two sentences
mean two *participants*. On `DS-003` there would be **eighteen**, and this code refuses at two, so
`neuroprofile baseline` cannot run on the dataset this PRD is about.

It is the same defect as the one `#218` **did** fix three lines earlier. That story corrected the
`label` caveat to carry every distinct sentence, for exactly this reason - a caveat that differs
per epoch, kept as one, asserts of all of them something true of one - and then left the rejection
caveat refusing on the same evidence. **The fixture had one participant, so both readings looked
identical.** `#220`'s shape, and this is its seventh instance: the first the repository has where
the fixture hid a rule that is wrong rather than a test that is empty.

The fix is not large and it is not this story's: carry every sentence keyed by its participant,
and have `covers` judge the union of their bands. It changes a shape and about six tests in
`tests/test_what_the_result_carries.py`, one of which is named for the wrong premise.

## Two: `domain/` may not touch the filesystem at all

`test_no_module_outside_the_data_layer_touches_the_filesystem` refuses `domain/baseline_command.py`
for `.resolve()` and for **importing `pathlib`**, not only for opening files. The writing and the
caveats reader were moved behind `data/baseline_output.py` and `feature_table.read_beside`, which
is right and which the guard is owed for finding; the path handling has not been, so the command
still fails that test.

This is the boundary working. `features_command` keeps its arguments as strings and lets `data/`
make every `Path`, and this command has to do the same.

## What is on the branch

`data/baseline_output.py`, `feature_table.read_beside`, `experiments.first_commit_adding`,
`estimator.version`, the `baseline` entry in `cli.COMMANDS`, a `two_readable_participants`
fixture - `C-1` cannot be claimed from one participant, which is why no previous story ran the
pipeline end to end - and `tests/test_one_command.py`, whose **five refusal tests pass**: a
missing table, a tampered table, missing caveats, a table with no figures, and the reason being
printed. `RF-16`'s exit `2` has run for the first time since `#200` wrote it.

The happy path does not run, for the reason above. Nothing is merged and `main` is untouched.
