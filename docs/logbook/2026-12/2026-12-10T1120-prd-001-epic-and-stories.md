---
date: 2026-12-10
type: milestone
refs: [PRD-001, ADR-0001, ADR-0003, ADR-0004, Q-002, Q-007, DS-003]
---

# The epic exists, and with it the first real task the factory has ever had

## What happened

`workflow.md` steps 4 and 5, on the owner's instruction: **epic `#26`**, linked in `PRD-001`'s
`epic` frontmatter field, sliced into **seven stories, `#27`–`#33`**. The repository had **zero
issues** before today.

| # | Story | Covers | Depends on |
| --- | --- | --- | --- |
| 1 | `#27` — a dataset can be declared, and a declaration that lies is rejected | `RF-1` `RF-2` `RF-3` `RNF-1` · criteria `CA-5` `CA-6` | — |
| 2 | `#28` — the bytes can be proven to be the bytes | `RF-5` `RNF-5` `RNF-6` · criteria `CA-1` `CA-2` | `#27` |
| 3 | `#29` — a researcher can ask who is in the dataset, and gets 18 and not 20 | `RF-6` (part) `RF-7` · criterion `CA-3` | `#27` |
| 4 | `#30` — a researcher can ask what was recorded, and how | `RF-6` `RF-11` (part) | `#29` |
| 5 | `#31` — a researcher can ask what the participant was doing, and what the label may not claim | `RF-8` `RF-9` `RF-10` · criterion `CA-4` | `#30` |
| 6 | `#32` — "which bytes produced this number?" becomes answerable | `RF-11` | `#28` `#30` |
| 7 | `#33` — the approved dataset can be fetched, and an unapproved one cannot | `RF-4` `RF-1` (completed) · criterion `CA-7` | `#27` `#28` · **blocked** |

**Six of the seven need no decision from anybody.** Only `#33` waits, and it waits on an approval
rather than on code — which is the shape the slicing was chosen to produce.

## The slicing rule that did the work

`workflow.md` step 5 gives two constraints: a story fits in one pull request, and it is **named by
what becomes possible, not by the layer it touches.** The second one is the one that changed the
result.

Named by layer, this epic slices into *"manifest module"*, *"reader module"*, *"CLI"* — three
stories, each a box, none of them finishable in a way anybody could check. Named by what becomes
possible, the same work slices into seven, and each title is a sentence that is either true or
false after the pull request:

> *A researcher can ask who is in the dataset, **and gets 18 and not 20**.*

That title carries the dataset's own trap in it: `sub-002` and `sub-017` were excluded by the
providers and **remain in `participants.tsv`** with `analysis_included=false`. A story called
*"participants reader"* would have been closed by code that returns twenty.

## Where the stories came from, which is not the requirement list

Three of the seven exist because of something a document already found, not because a requirement
needed splitting:

- **`#29`** exists for the `analysis_included` trap above — `DS-003`'s datasheet, *Risks*, item 2.
- **`#31`** exists for three separate refusals the datasheet and `Q-002` established: seven bands
  read as eight (*the project's own specification says eight*), training on annotated dropouts, and
  a proxy label presented as a measurement. Its title says *"what the label may **not** claim"* for
  that reason.
- **`#30`** carries the channel-count conflict that was resolved by **reading the names** rather
  than trusting either count. Its acceptance says a reader that reports a count without being able
  to list the names has resolved nothing.

So the stories are where the review work of 2026-12-08 gets cashed in. Had they been written from
the `RF` list alone, all three traps would have been rediscovered in code.

## The decision inside `#33`, stated so it cannot be inferred away

`#33` is labelled `blocked` and says why in its first line:

> `ADR-0003` §5 — *"Downloading data is a decision for the owner, not a routine agent task."*

What it adds is that **the refusal path is testable and must be tested**: a manifest with an empty
`selection.approved` makes the command exit non-zero **before any network call is attempted**, and
a test asserts no request is made. That keeps `RNF-2` intact — the suite cannot reach the network as
a property of the build, not as a mock — and it means six of `#33`'s own work can land before the
approval arrives. What cannot be tested without it is the fetch itself, and the issue says so
plainly instead of simulating it.

## What this triggers in the factory, and it is the real milestone

`ADR-0004` point 12: an agent is created when its first real task arrives, and not before. For
three days that sentence has been a reason not to build anything. **It stopped being one today.**
`#27` is a real task, and `docs/process/agents.md` still marks all seven roles `planned`.

So the epic says it where whoever picks up `#27` will read it: creating the first agent is part of
that story's work, under the budget declaration and the `PreToolUse` guard that already exist in
`factory/`. It is not a separate project, and it is not a reason to defer `#27`.

## Four labels created, because "an issue of type Epic" has no mechanism here

`workflow.md` step 4 says *"an issue of type Epic"*. GitHub's issue **types** are an organisation
feature and this repository belongs to a user account, so the type is expressed as a label:
`epic`, `story`, `blocked`, `PRD-001`. Recorded because it is an adaptation of the referent's
practice to the plan this project is on, not a preference — the same shape as every other
adaptation in `ADR-0004`.

## What was measured

| Claim | Command |
| --- | --- |
| The repository had no issues before this | `gh issue list --state all` → empty |
| Eight issues open, one `epic` and seven `story`, one of them `blocked` | `gh issue list --state open --limit 10` |
| GitHub issue types unavailable: the owner is a user, not an organisation | `gh api /repos/Alimander73/NeuroProfile --jq '.owner.type'` → `User` |
| Suite and contract pass | `uv run --frozen pytest -q` → **119 passed** |
| Lint, format, types clean | `uv run --frozen ruff check .`, `ruff format --check .`, `mypy` |
| Canon within its ceiling | `wc -c CLAUDE.md` → **5244** of 8000 |
| This entry's timestamp | `date "+%Y-%m-%dT%H%M %Z"` → `2026-12-10T1120 CET` — read, not estimated |

## What could not be verified, and will be wrong until a merge

> **Corrected 2026-12-10T1125. The observation below was right; its explanation and its remedy were
> both wrong.** The links were indeed broken, but **not** because the pull request was unmerged, and
> merging `#25` fixed nothing. GitHub rewrites a relative link to the default branch only inside a
> **markdown file in the repository** — never inside an **issue body**, where the href is served
> verbatim and the browser resolves it against `/issues/`. So the eight issues' links were
> permanently broken, not temporarily. Measured with a positive control, and fixed by rewriting the
> ten links as absolute `blob/main` URLs: see `2026-12-10T1125-issue-links-never-resolved.md`.

**The relative links in the eight issues point nowhere yet.** GitHub resolves a relative path in an
issue body against the **default branch**, and `PRD-001` is still on `docs/prd-001-dataset-ingestion`
in an open pull request. Every link to
`docs/product/prd/PRD-001-dataset-ingestion.md` in `#26`–`#33` is a 404 **until that pull request
merges**, at which point all of them resolve with no edit.

Said rather than fixed, because the two available fixes are worse: absolute `blob/<branch>` URLs
would rot when the branch is deleted, and opening the epic after the merge would have meant not
doing what was asked. The condition is written here so that a 404 found tomorrow is recognised as
this, and not as a broken path.

`tests/test_docs_contract.py`'s link checker does **not** cover it — it reads markdown files in the
repository, and an issue body is not one. That is a real gap in coverage and not an oversight of
this entry: nothing in the repository can assert the contents of GitHub issues, and a check that
needed the network would violate `RNF-2`.

## What was deliberately not done

- **No agent was created.** `ADR-0004` point 12 ties it to the task being **picked up**, not to the
  task existing. Creating seven roles against seven unstarted stories is the pattern the ADR exists
  to refuse.
- **No story was started.** Step 6 runs on `story/<issue>-<slug>` per `ADR-0001`, and no branch was
  cut.
- **No milestone or project board.** The epic's own table is the ordering, and a second place to
  record the same order is the drift defect this logbook has recorded nine times.
- **`architecture/overview.md` is still `planned` at step 1.** Correct: issues are not code.
- **The manifest was still not written.** `#27` builds its loader; `#33` produces the file. The
  reason is unchanged from 08:31 — its mandatory fields cannot be known before a download nobody
  has approved.

## Pending

| Pending | Owner |
| --- | --- |
| Merging `#25`, which makes every issue link resolve | the owner |
| `ADR-0003` approval to download `DS-003`, with the two modality choices — unblocks `#33` | the owner |
| `#27`, and with it the first agent | whoever starts it |
| `DS-004`, still owed before any COG-BCI ingestion | whoever writes it |
