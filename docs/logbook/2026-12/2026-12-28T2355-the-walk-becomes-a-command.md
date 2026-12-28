---
date: 2026-12-28
type: milestone
refs: ["#144", "#138", PRD-004, RF-8, RNF-6, CA-7, Q-007, PRD-003]
---

# Story `#144`: the walk becomes a command

For four days the way to check this pipeline was to paste a program out of a logbook entry and read
what it printed. That walk is how `PRD-003`'s `CA-9` and `CA-10` were ticked and how the 13
rejections were first reproduced independently. It worked — it is the house rule working — but it
was a program a reader pastes, not a command they invoke.

```text
$ uv run neuroprofile features data/manifests/DS-003-arithmetic-8-level.yaml <path to data/raw/DS-003>
DS-003 v1.1.0: 18 participant(s), 209 file(s) and 900,160,531 byte(s) verified against the manifest before anything was read (ADR-0003 point 4)
1,260 epochs considered, 13 rejected (1.03%), 1,247 kept
  11 by dropped samples (more than 35 of 1500 samples) and 2 by RMS (above 100 uV, for both windows) - two thresholds that do not come from the same place, and the caveats beside the table carry both
rejected per difficulty band, which Q-007 requires and a total cannot replace:
  band 0.6-1.5: 3 of 180 rejected (1.67%), 3 by dropped samples and 0 by RMS
  band 1.5-2.4: 2 of 180 rejected (1.11%), 2 by dropped samples and 0 by RMS
  band 2.4-3.3: 2 of 180 rejected (1.11%), 2 by dropped samples and 0 by RMS
  band 3.3-4.2: 2 of 180 rejected (1.11%), 1 by dropped samples and 1 by RMS
  band 4.2-5.1: 2 of 180 rejected (1.11%), 1 by dropped samples and 1 by RMS
  band 5.1-6.0: 2 of 180 rejected (1.11%), 2 by dropped samples and 0 by RMS
  band 6.0-6.9: 0 of 180 rejected (0.00%), 0 by dropped samples and 0 by RMS
149,640 rows written over 1,247 surviving epochs
9,996 records beside them, carrying what these figures may not claim
wrote 149,640 rows to data/processed/DS-003-features.csv
and 9,996 records beside it in data/processed/DS-003-features-caveats.csv
0091e90def0536e9117b529edc90387165b2eec4c37d2c45d9ecf83856630234  DS-003-features.csv  (344,544,370 bytes)
a8af08bf5ba9da9ef7417786d69d9b19a8400301b3c036caff6d01f1bc9dc288  DS-003-features-caveats.csv  (6,903,116 bytes)
digests in data/processed/DS-003-features-digests.yaml

real	1m39.584s
```

**One figure in there has never been written down before**: the 13 rejections are **11 by dropped
samples and 2 by RMS**. The total has been in the canon since 2026-12-22; the split has not, and
`Q-007`'s rule asks for the criteria to be counted apart precisely because they do not come from
the same place — the dropped-sample threshold is the referent's own, the RMS one is not.

The seven bands are `Q-002`'s seven Q-value bands, which the dataset's *8-level* name was
reconciled with in `open-questions.md` long before this printed them.

## The report is filled from the objects the rows came from

`Walk` keeps each participant's `RejectionReport` as its rows stream past, and every figure it
prints is read off those: nothing is counted a second time. **A report whose numbers are computed
another way is a report that can disagree with the table beside it**, and the owner would have no
way to tell which of the two was wrong.

The mutation that proves it is the one worth recording, because the first test written for it was
**not good enough**. The obvious test asserts that the report's row count equals `kept × 120` — and
the mutation *"compute the row count as `kept × 120` instead of taking what the writer returned"*
**passed it**, because on a healthy run the two agree. That is the defect the story's own issue
warned about, found by mutating rather than by reading. The test that catches it hands the report a
row count the writer could not have produced and asserts the report says **the writer's number**.

## What it does not print, and why

The two provenance paragraphs behind `Q-007`'s thresholds are **400 characters each**. The first
version printed them and the result was unreadable in a terminal. The report now prints the count,
the limit — *more than 35 of 1500 samples*, *above 100 uV* — and says the caveats beside the table
carry the rest, which they do, in the `rejection` caveat of all 1,247 epochs.

And it prints **no sentence of its own about what the figures mean** (`RNF-6`). That is asserted as
a property of the output: a list of words about mental states — *workload*, *effort*, *attention*,
*fatigue*, *engagement*, *felt* — none of which may appear in it. The mutation *"the report
explains what the figures mean"*, one line saying higher band power means more workload, fails that
test.

## The mutations, and which test each broke

| Mutation | What failed |
| --- | --- |
| The report counts the rows a second way instead of taking the writer's number | `test_the_report_says_what_the_writer_wrote_and_not_what_it_expected` — **and nothing else**, which is why that test exists |
| Only the total is reported, not the bands | 2, including the zero band |
| A band that lost nothing is left out | 3, among them the agreement between the total and the sum of the bands |
| The two thresholds become one number | `test_the_report_names_both_of_q_007s_thresholds_with_their_limits` |
| The bands come out in insertion order | `test_the_bands_are_in_a_stated_order` |
| The report explains what the figures mean | `test_the_report_says_nothing_about_a_mental_state` |

## This story has no criterion of its own, deliberately

Every criterion of `PRD-004` is cited exactly once across the six stories, and `RF-8`'s check is
**`CA-7`, which is the owner's**: *he runs the command and opens the table*. What this story does is
make that possible — he could not read what the command did until the command said what it did.

**`CA-7` and `CA-8` are now the only two things between this epic and `status: done`.** The PRD
stays `in progress` until he ticks them, exactly as `PRD-003` did until `CA-9` and `CA-10` were
ticked on its pull request.
