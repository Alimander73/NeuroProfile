---
id: PRD-004
status: done
priority: high
depends_on: [PRD-001, PRD-002, PRD-003]
epic: 138
---

# PRD-004 — The reporting command: the first table a person can open

## 1. Problem

**Nothing in this repository reports anything.** `PRD-003` closed on 2026-12-28 with every
requirement implemented and both owner criteria ticked, and the figures it computes are real: over
the real copy of `DS-003`, **149,640 band-power features** across **1,247 surviving epochs**, each
one carrying `RF-11`'s 13 provenance fields and `RF-13`'s 8 caveats.

Every one of those figures lives in a Python object that exists only while a program is running.
There is **no command that writes them down**. To see a single number today a person has to write a
program, and the only people who have done so are the owner and the agents, each with a throwaway
script quoted in a logbook entry.

This has three consequences worth naming separately, because they have different costs:

- **The provenance discipline is untested where it matters.** `RF-11` and `RF-13` were built so that
  a figure can say where it came from and a table can say what it may not claim. Both are asserted
  over objects in memory. **No file has ever carried them**, and a file is where a figure goes when
  it leaves this repository and stops being able to answer questions about itself.
- **Reproducing a number means re-deriving it.** The commands in `docs/logbook/` are quoted whole and
  they do run — that is the house rule working — but each is a program a reader must paste, not a
  command they invoke. The byte-identical second run that several entries record was arranged by
  hand each time.
- **The next layer has nothing to stand on.** Anything that splits, models or measures needs a table
  as its input. Today it would have to re-run the whole pipeline in its own process, and the
  boundary between *what was computed* and *what was concluded from it* would be an internal
  variable rather than a file.

**For whom.** The owner first: the only person who may accept a result, and who today cannot look at
one without running a program. Then whoever opens `PRD-005`. Then anybody reproducing the work from
the outside, which `ADR-0003` point 3 is written for.

## 2. Outcome

A person with this repository, the manifest and the data on disk can type **one command** and get a
table of every reported feature, with its provenance, beside a document of what it may not claim.
Run it twice and the bytes are identical.

The owner can tell whether this happened by running it and opening the file.

**What it is not**: not a result. Nothing this PRD produces is a split, a model, a metric or an
interval, and the table it writes is the **input** to that work and never its output. The caveats
travelling with the table say so in their own words.

## 3. Out of scope

Stated so nobody builds it by inference:

- **Any model, split, metric or interval.** ***Closed 2026-12-29, after this was written:*** *both
  questions below now have their answer, and the exclusion stands unchanged — this PRD concludes
  nothing either way.* `Q-004` (the baseline a result must beat) and `Q-005`
  (the metric and how uncertainty is reported) are open, and nothing in this PRD depends on them
  **because nothing in it concludes anything**.
- **A web interface.** `web/` stays empty. This is a command.
- **A second dataset.** `DS-003` alone, as `PRD-001` and `PRD-003` have it. `DS-004` gates COG-BCI
  and belongs to whichever PRD takes it.
- **Reading ECG or pupillometry.** Downloaded on purpose and read by nothing, and that stays true.
- **Versioning the output.** The table is a derived artifact and `ADR-0003` line 93 says derived
  artifacts are not versioned today. Changing that is a superseding ADR and the owner's.
- **A configuration file or a plugin system.** Arguments on the command line, and the manifest that
  `PRD-001` already defines.
- **Changing anything in `signal/`.** This PRD consumes that layer. If it turns out to need a change
  there, that is a finding to report, not a change to make.

## 4. Functional requirements

### The command itself

- **RF-1 — There is a command named `neuroprofile`.** A `[project.scripts]` entry point, so that
  `uv run neuroprofile` works. It carries subcommands, and `neuroprofile --help` names each one.
- **RF-2 — The two commands that already exist keep working as documented.** `acquire` and
  `checksums` are reachable as subcommands, **and** their existing `python -m
  neuroprofile.data.acquire` form keeps working unchanged, because
  `data/manifests/_template.yaml`'s `integrity.tool` field names it and logbook entries quote it.
  A documented invocation is a contract with everything already written down.
- **RF-3 — A subcommand `features` takes a manifest and the directory the data is in**, and writes
  the table. Those two arguments and no more are required; anything else has a default stated in
  `--help`.

### What it writes

- **RF-4 — One row per reported feature, with a column for each of `RF-11`'s 13 provenance fields.**
  The row is `ReportedFeature.declared()`, written without reinterpretation: the table's columns are
  that mapping's keys, in its order.

  **Amended 2026-12-28, the owner's, after story `#140` wrote the table and measured it.** A
  declared key whose value belongs to the **table** rather than to the row is written **once, in the
  file `RF-6` puts beside it**, and not on every row. Two kinds, each measured and not assumed:

  - the **caveats**, which are one object per epoch and the same on all 120 of its rows;
  - the keys whose value is **identical on every row** — 24 of the 59 columns on the real copy,
    2,565 characters repeated 149,640 times, `attenuation_source` at 536 and `filter_source` at 535
    among them.

  **Nothing is lost by the move**: every declared key is in exactly one of the two files, the 13
  provenance fields are columns whatever else is true of them, and a key is written once only if
  **every row states it and states the same value** — the command refuses rather than writing a
  single value the rows disagree about. The one key that is *dropped* rather than moved is
  `trials_source`, by the owner's decision of the same day: it spells an absolute path carrying the
  username of whoever ran the command, none of `RF_11_FIELDS` is lost with it, and rewriting the
  value would be the reinterpretation this requirement forbids.

  ***Amended 2026-12-31 by the owner, closing `#189`.*** The second kind above - *the keys identical
  on every row* - was a declared set, and `#185`'s floor is the first case where a row legitimately
  cannot state one of them. **Ten of the twenty are the operator's** - `base`, `cancellation`,
  `decibels`, `epoch_segments`, `expression`, `feature_unit`, `label`, `operator`, `symmetry`,
  `zero_means` - and on `RF-10`'s floor there is no operator, so a floor row states none of them and
  states the other ten exactly as any row does (measured, not assumed).

  Those ten are **the first kind and not the second**: they belong to the epoch's table, and they are
  written **once per epoch** rather than once per dataset, always, whether or not a dataset has a
  floor participant. They only looked like constants of the dataset while every table was of one
  kind.

  **Measured, and the alternative is recorded**: one record per epoch costs 12,470 records against
  the 10 a dataset-scope set costs, and against the 1,496,400 values that keeping them on the rows
  would cost. Measuring the set from every row instead - the literal reading - was rejected because
  the rows **stream**: a row is stripped before it is written, and which keys agree is not knowable
  until the last row has been read, so that reading needs either the whole table in memory or a
  second eleven-minute pass over the dataset.

  **What does not change**: a key written once is still written once only if every row states it and
  states the same value, and the command still refuses rather than writing a single value the rows
  disagree about. This narrows which keys are candidates; it does not let a disagreement through.
- **RF-5 — A row that cannot declare a provenance field is not written.** The command fails, names
  the row and writes nothing. This is `PRD-003`'s `RF-11` carried to a file: *a row that cannot say
  one of those fields is not delivered*.
- **RF-6 — `RF-13`'s caveats travel with the table, in a file beside it.** The two are written
  together or neither is written. A table on disk without its caveats is exactly the thing `RF-13`
  exists to prevent, and a reader who finds one file without the other has been given a figure that
  cannot say what it may not claim. **Amended 2026-12-28 with `RF-4`**: that same file carries
  everything else `RF-4` moves off the rows, because two files beside the table would double the
  together-or-neither surface and buy nothing. Each record says what it applies to — the whole table
  or one epoch — so the caveats of an epoch are still that epoch's and not the dataset's.
- **RF-7 — Every file written is accompanied by its `sha256`**, in the same shape the manifest uses
  for the data it describes. A number that is reported with the command that produced it should also
  be reportable with the digest of the file it was written to.
- **RF-8 — The command reports what it wrote**, on standard output: how many rows, how many epochs
  were rejected and by which of `Q-007`'s two thresholds, and the proportion rejected per band as
  `Q-007`'s rule requires. This is the walk the owner has been running by hand, made invocable.
- **RF-9 — The output goes under `data/processed/`**, which `.gitignore` already holds. The path is
  derivable from the manifest, and `--output` overrides it.

### What it refuses

- **RF-10 — Checksums are verified before anything is read.** `ADR-0003` point 4: *a pipeline
  refuses to run on a file whose checksum does not match its manifest; a mismatch is an error, never
  a warning.* The existing `checksums` module does this and is reused, not reimplemented.
- **RF-11 — Rejected epochs do not reach the table.** The 13 epochs `Q-007` rejects on the real copy
  are absent from the rows and present in the report, and the path that produces a reportable row
  takes a `Survivor`, which is what makes offering a rejected epoch a refusable error rather than an
  unnoticed one.
- **RF-12 — The command does not reach the network.** `NETWORK_ALLOWED` in
  `tests/test_layer_boundaries.py` keeps naming the acquisition command alone, and this command's
  module is not added to it.
- **RF-13 — The same inputs produce byte-identical outputs.** Two runs over the same manifest and
  the same bytes give files that compare equal, digests included. Any ordering the command chooses
  is stated, not incidental.

## 5. Non-functional requirements

- **RNF-1 — Windows and macOS.** No shell, no `os.sep` assumptions, no path built by string
  concatenation. `pathlib` throughout, as the rest of the package does.
- **RNF-2 — No new dependency.** CSV is in the standard library. A columnar format would mean
  `pyarrow`, and adding a dependency to write a table nobody has read yet is a cost taken before its
  benefit is known. §8 records this as the owner's to revisit, with what would change it.
- **RNF-3 — `signal/` is consumed, not modified.** No requirement here is satisfied by editing that
  layer. If one appears to need it, `workflow.md` says to report it in the pull request.
- **RNF-4 — `ADR-0006`'s boundary holds.** MNE is called from the two sites that ADR names and from
  nowhere else, no MNE object crosses into `signal/`, and `MNE_ALLOWED` lists exactly the sites in
  force. **A third call site is an amendment to `ADR-0006` and the owner's.**
- **RNF-5 — The suite is synthetic.** `PRD-003`'s `RNF-5` carried forward: no test depends on
  `DS-003` being on disk, and the figures from the real copy live in logbook entries with the
  command that produced them.
- **RNF-6 — Nothing written is presented as a measurement of a mental state.** The caveats say what
  the label is — `DS-003`'s `difficulty_range`, nominal item difficulty, never experienced load —
  and the command adds no sentence of its own beyond them.
- **RNF-7 — The run is allowed to be slow.** Reading, filtering and epoching 18 participants takes
  minutes, and nothing here is interactive. No requirement trades a guarantee for speed.

## 6. Acceptance criteria

The last two are the owner's and cannot be satisfied by an agent.

- **CA-1** — `uv run neuroprofile --help` lists the subcommands, and `uv run python -m
  neuroprofile.data.checksums <manifest>` still behaves exactly as `PRD-001` documented.
- **CA-2** — Running `features` over the real copy writes a table whose row count equals the number
  of reported features the same pipeline computes in memory, derived in the run and not hard-coded.
  On 2026-12-28 that number was **149,640**; the criterion is the agreement, not the constant.
- **CA-3** — Every row carries all 13 provenance fields, checked over the written file and not over
  the objects that produced it.
- **CA-4** — The caveats file is present and carries all 8 sentences, and a test demonstrates that
  removing either file makes the command refuse to have written anything.
- **CA-5** — Two runs produce byte-identical files, digests included.
- **CA-6** — The 13 rejected epochs are absent from the table and named in the report, and offering a
  rejected epoch to the reporting path is refused with its reason.
- **CA-7 — The owner runs the command and opens the table.** Nobody else can tick this: it is the
  first time a figure from this repository is read by a person from a file rather than from a
  program's output.

  > **Ticked by the owner 2026-12-28**, and how it was met is written down rather than smoothed
  > over: **he did not type the command himself**. He instructed the agent to run it and report,
  > which it did from `main` against the real copy — 54 s, 209 files and 900,160,531 bytes verified
  > before anything was read, three files written, the two `sha256` recomputed with `shasum`
  > **outside the tool that wrote them** and agreeing. He then read the account, a 40-row extract of
  > the table and 28 records of the file beside it, and ticked. What the criterion reserves to him
  > is the **verdict**, and the verdict is his; what it describes — a person reading a figure from a
  > file — he did on an extract rather than on the 344 MB original. That distinction is recorded
  > here because this criterion exists to be the one check no agent performs on its own say-so.

- **CA-8 — The owner accepts the output format**, CSV and the caveats file beside it, or says what
  it should be instead. `RNF-2` explains the default and §8 says what would change it.

  > **Ticked by the owner 2026-12-28.** The format stands as built: `DS-003-features.csv`,
  > 149,640 rows in 39 columns; `DS-003-features-caveats.csv` beside it with
  > `scope,participant,trial,key,value`, 20 dataset-scope records and 8 per epoch; and
  > `DS-003-features-digests.yaml`, 323 bytes, in the shape the manifest uses. No change was asked
  > for, so §8's Parquet question stays where it is: unopened, and a later PRD's if it ever matters.
  > Measured while he looked, because a format is also what it costs to open: the widest row is
  > **2,320 characters** and the longest single cell **398**.

## 7. Scientific dependencies

**No open question blocks this PRD**, and that is worth stating positively rather than as an absence,
because it is unusual here:

- **`Q-004`** (the baseline a result must beat) and **`Q-005`** (the metric and how uncertainty is
  reported) are about **results**. This PRD produces none. It writes the figures that a later PRD
  would have to split, model and measure, and the caveats travelling with the table say in their own
  words that nothing in it is a result. ***Both closed 2026-12-29***, *on the owner's option A in
  each, which changes nothing here for the same reason: this command still produces no result.*
- **`Q-006`** (transfer across devices and montages) is about generalisation, which needs a model.
- **`Q-008`** is about COG-BCI's `RSME`, and COG-BCI is out of scope.
- **`Q-016`** asks whether the strict reading of `Q-012` reaches `C-2` and `C-3`. It is about what
  may be **fitted**, and this PRD fits nothing.

**Datasets assumed**: `DS-003` alone, already on disk, 209 files and 900,160,531 bytes with every
checksum verified, 18 participants and no session level.

**Decisions this PRD stands on, all closed**: `Q-007` (what rejects an epoch), `Q-009`–`Q-015` (the
cue, the windows, the filter, the bands, the reference), and `Q-018` (closed 2026-12-28; under
`Phase.ZERO_PHASE` there is no startup transient).

## 8. Open questions

**None blocking.** Three decisions are the owner's and are recorded here rather than taken:

**The output format.** CSV by `RNF-2`, to add no dependency. What would change it: a reader that
needs types rather than text, a table large enough that text is the bottleneck, or a consumer that
reads Parquet natively. None of those exists yet. **`CA-8` is where the owner answers this**, and the
answer is cheap to change while nothing reads the file and expensive once something does.

**Whether the written table is versioned.** `ADR-0003` line 93 says derived artifacts are not
versioned today and anticipates *"a superseding ADR when the project produces derived data worth
sharing"*. This PRD produces exactly that, for the first time. It does not propose the ADR, and
`RF-9` keeps the output under an ignored path until one exists.

**Whether `neuroprofile` becomes the only documented way to invoke the existing commands.** `RF-2`
keeps both forms working because the documentation names the `python -m` one. Retiring that form
would mean editing `PRD-001`'s text and the logbook entries that quote it, and a logbook entry is a
record of what was true when it was written.

### Recorded as not open, because each was asked and answered while writing this

- **Does this need a new ADR for the CLI itself?** No. `ADR-0004` already names the Claude Code CLI
  in a different context, and nothing here changes a structural decision: a `[project.scripts]` entry
  point over modules that already exist is packaging, not architecture. **If review disagrees, that
  is the owner's call and this PRD waits.**
- **Does `RF-13`'s determinism require a seed?** Not today. `PRD-003`'s `RNF-6` already says an
  estimator with a random component would carry its seed into `RF-11`'s provenance, and no estimator
  in force has one. The determinism `RF-13` asks for is about ordering and formatting.
- **Should the report of `RF-8` be machine-readable?** Not in this PRD. It is for a person reading a
  terminal; a consumer reads the table. Making it both is scope nobody has asked for.

## 9. History

| Date | Change | Reason |
|---|---|---|
| 2026-12-28 | Created, `status: draft` | `PRD-003` closed the same day with 149,640 features and no command to report them. Scope chosen by the owner: report the table, with the entry point alongside. Step 3 of `workflow.md` — moving this to `ready` — is the owner's |
| 2026-12-28 | `status: ready`, epic `#138` | `workflow.md` step 3, the owner's: no blocking question remains, which §7 states positively so review can check it. Sliced the same day into six stories, `#139` to `#144`, each requirement cited exactly once |
| 2026-12-28 | `RF-4` and `RF-6` amended: what belongs to the table is written once, beside it | Story `#140` wrote the table and measured what it cost: **24 of 59 columns identical on every row**, 2,565 characters repeated 149,640 times, and `declared()` merges the caveats into every row so the literal reading would write eight sentences 149,640 times. The owner's decision, taken in `#140` and discharged in `#141`: one file beside the table carries both. A requirement is amended before the code and not after it (`workflow.md`) |
| 2026-12-28 | **`status: done`**, `CA-7` and `CA-8` ticked, epic `#138` closed | All six stories merged the same day: #145, #147, #148, #149, #150, #151. Every one of the thirteen requirements is implemented and every criterion is covered by a test **seen to fail** against a mutation, except the two the owner holds. On `main`: **1,229 passed, 4 skipped**, `ruff` and `mypy` clean. The command verifies 209 files and 900,160,531 bytes before reading one, writes **three files or none**, gives the same two digests on a fifth independent run, refuses an unverified input with exit code 2 without creating its output directory, and reports its own walk: 1,260 epochs considered, **13 rejected — 11 by dropped samples and 2 by RMS**, a split never written down before — the proportion per difficulty band including the band that lost nothing, and 149,640 rows over 1,247 survivors. **Nothing here is a result**: no split, no model, no metric, no interval. One gap reported and deliberately not fixed: a recording that verifies and is still unreadable leaves a traceback rather than a refusal, which is outside every requirement of this PRD and §3's rule for a consumed layer |
| 2026-12-30 | The gap this PRD reported and left open is closed, outside its scope | Issue `#155`, raised by story `#143` on 2026-12-28: a recording that matches its digest and is still unreadable ended the run in a traceback. `SamplesError` is now caught in **both** places samples are read — the first participant at `next(walking)` and every later one inside `write_both` — and exits `2`, unusable input, with the file and the problem named and nothing written. No requirement and no criterion of this PRD changed; the `KeyError` for an undeclared channel stays the owner's decision |
