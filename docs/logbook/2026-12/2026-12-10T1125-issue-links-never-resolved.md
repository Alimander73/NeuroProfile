---
date: 2026-12-10
type: decision
refs: [PRD-001, ADR-0001]
---

# A relative link in an issue body never resolves, and the 11:20 entry explained it away

## The defect

Ten relative links across the eight issues opened at 11:20 — `#26` to `#33` — pointed nowhere, and
**they were never going to.** Rewritten as absolute `blob/main` URLs and verified.

This is a defect escaped from pull request `#25`, which is why this entry's commit title starts with
`fix` and cites it (`definition-of-done.md`, last item of *Always*).

## What was wrong, and the part worth keeping

The 11:20 entry **saw** the broken links. It has a whole section on them, headed *"What could not be
verified, and will be wrong until a merge"*, and it reasoned:

> *"GitHub resolves a relative path in an issue body against the **default branch**, and `PRD-001`
> is still on a branch in an open pull request … every link is a 404 **until that pull request
> merges**, at which point all of them resolve with no edit."*

Every clause of that is wrong except the 404.

| Claim | Truth |
| --- | --- |
| GitHub resolves a relative issue link against the default branch | **No.** It does that inside a **markdown file in the repository**. In an **issue body** the href is served **verbatim** |
| The links break because `#25` is unmerged | No. They break because the browser resolves `docs/…` against the issue's own URL, `/issues/` |
| Merging `#25` makes them resolve with no edit | No. `#25` merged at 10:23 and changed nothing |
| Absolute `blob/<branch>` URLs *"would rot when the branch is deleted"* | True of a feature branch, **irrelevant** to `blob/main`, which was the available correct answer and was not considered |

So the entry did the hard half — it noticed, and it wrote down what it had not verified — and then
**spent its honesty on an explanation it had invented.** A section titled *"what could not be
verified"* that contains a confident mechanism is worse than one that says *"these links are 404 and
I do not know why"*, because the next reader stops looking.

## The measurement, with its positive control

The explanation survived because nothing was run. What settles it is four requests:

| Probe | Result |
| --- | --- |
| The href GitHub renders in issue `#26`'s body | `href="docs/product/prd/PRD-001-dataset-ingestion.md"` — **verbatim, not rewritten** |
| What a browser resolves that to, from `/issues/26` | `…/issues/docs/product/prd/PRD-001-dataset-ingestion.md` → **404** |
| **Positive control:** the href GitHub renders for the *same* relative link inside `docs/README.md` | `href="/Alimander73/NeuroProfile/blob/main/docs/product/prd/PRD-001-dataset-ingestion.md"` — **rewritten** |
| The absolute form | `…/blob/main/docs/product/prd/PRD-001-dataset-ingestion.md` → **200** |

The third row is the one that makes the first two mean something. Without it, "the href is not
rewritten" could be a property of this repository, of a private page, or of the API rather than of
issue bodies. With it, two renderings of one identical link differ, and the only variable is where
the markdown lives. *A rule asserted without its control is not asserted* — the repository's own
test file says it, and this entry needed reminding by a 404.

## Why no check catches it, stated narrowly

`tests/test_docs_contract.py` walks markdown **files** and asserts every relative link resolves on
disk. An issue body is not a file in the repository, so the checker is not weak here — it is
**out of scope**, and extending it would need the network, which `RNF-2` forbids as a property of
the build.

The honest conclusion is therefore a convention and not a test, and it is narrow enough to follow:

> **A link written into a GitHub issue, pull request or comment is absolute.** Relative paths are
> for markdown files in the repository, where GitHub rewrites them and the link checker covers them.

That now has a measured reason behind it, which is the only form in which a convention survives in
this repository.

## Alternatives discarded

- **Leave them.** Eight issues opened minutes earlier, each pointing at the document that defines
  the work, every link dead. The cost of a dead link in the one place a story is read is the story
  being worked from memory.
- **Edit the 11:20 entry's wrong paragraph away.** Rejected. A logbook entry is a record of what was
  believed; what is useful here is precisely that a careful-sounding paragraph was wrong. It gets a
  dated correction note in place, which is the convention `ADR-0004` and the datasheets already use.
- **Point the links at `blob/<the feature branch>`.** This is what the 11:20 entry rejected, for a
  reason that was correct about that target and never applied to `main`.
- **Relative paths plus a note in each issue saying they only work from the repository.** A
  workaround for a thing with a correct answer.

## What was measured

| Claim | Command |
| --- | --- |
| Ten relative `docs/` links across the eight issue bodies, before the fix | `gh issue view … --json body -q .body` on `#26`–`#33`, then `grep -o '](docs/...)' \| sort \| uniq -c` → 8 + 1 + 1 |
| None survives after the fix | same pipeline → **0** |
| Issue `#26` now renders the absolute URL | `curl -sSL …/issues/26 \| grep -o 'href="[^"]*PRD-001[^"]*"'` |
| The four probes above | `curl -sS -o /dev/null -w "%{http_code}"` on each URL |
| `#25` merged at 10:23 as a **merge commit**, two parents | `gh pr view 25 --json mergedAt,mergeCommit`; `git rev-list --parents -n 1 HEAD` |
| Suite, lint, format, types on `main` after the merge | `uv run --frozen pytest -q` → **119 passed**; `ruff check .`; `mypy` |
| This entry's timestamp | `date "+%Y-%m-%dT%H%M %Z"` → `2026-12-10T1125 CET` — read, not estimated, and corrected once in this file's own first draft, which had guessed `1145` |

## What was deliberately not done

- **No test was added.** The reason is in its own section above, and it is narrower than *"add a
  check"*.
- **The 24 merged branches on the remote were not deleted.** `delete_branch_on_merge` is `false` and
  every branch since 2026-12-07 is still there, including `docs/prd-001-dataset-ingestion`. Noticed
  while verifying the merge; it is the owner's setting and not this fix's business. Recorded so it
  is not rediscovered as a surprise.
- **The issue bodies were not otherwise touched**, beyond the ten URLs and one cross-reference
  corrected at 11:20 (`#30` pointed at `#31` for the registry, which is `#32`).

## Pending

| Pending | Owner |
| --- | --- |
| `ADR-0003` approval to download `DS-003`, with the two modality choices — unblocks `#33` | the owner |
| `#27`, and with it the first agent | whoever starts it |
| Whether merged branches are deleted from the remote | the owner |
| `DS-004`, still owed before any COG-BCI ingestion | whoever writes it |
