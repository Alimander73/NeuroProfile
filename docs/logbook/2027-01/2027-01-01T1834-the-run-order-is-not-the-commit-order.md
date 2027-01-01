---
date: 2027-01-01
type: decision
refs: [PRD-005, RF-1, RF-12, RF-18, CA-8, ADR-0002, "#198", "#199", "#205"]
---

# The run order is not the commit order, and `RF-1` is whole

Story `#205`. `ops/experiments/` exists. `architecture/overview.md` said the directory *"is
created by the task that runs the first experiment"*, and this was that task.

## What `#199` could not close

`RF-1` has three parts and `#199` discharged two. The third could not be written then **because
the record did not exist**, and today it closes with a refusal that is not a warning: a `model`
run that would be the **first row** for a dataset and claim is rejected.

**The two orders are different properties and the gap between them is the whole story.** `#199`
reads git and guarantees that the frozen constant's **commit** precedes the estimator's. That
leaves a real hole: the constant can be committed first and a model still be **the first thing
ever recorded**. Nothing in a commit graph says which was run. The floor's row being row one is
what makes the record say, **without anyone's word for it**, that the floor existed before the
result.

The ordering is per **dataset and claim**, not global, or one floor on one dataset would license
every result on every other.

## `runtime_seconds`, and a contradiction named rather than fudged

`RF-12` requires the **runtime** in the row. `CA-8` requires **byte-identical** outputs from two
runs. A clock makes those two literally incompatible, and the honest move is to say which one
gives and by how much.

The distinction drawn: *the result* is byte-identical, and *the ledger row* carries **one** field
that is a fact about the machine rather than about the result. `DETERMINISTIC` is `COLUMNS` less
that one name, a test asserts the difference is **exactly** `{"runtime_seconds"}`, and another
asserts two ledgers differing only in runtime do **not** have equal bytes - because if they did,
the runtime would not be in the row and `RF-12` would be unmet.

An exclusion that is one named field with a test around it is a decision. An exclusion that is a
tolerance is a waiver.

## `lineterminator="\n"`

`csv` defaults to `\r\n`, so the two platforms would write different bytes and `CA-8` could not
hold across them. `ADR-0002` point 2 already decided that the bytes are the repository's and not
each machine's; this is the same decision reaching a file the repository writes at runtime rather
than one git checks out. A test reads the bytes.

## Where the module lives, and why it runs `git`

In `data/`, because it is the only layer that may touch the filesystem. It reads `HEAD` with
`subprocess` rather than taking a commit from its caller: `RF-12` requires the row to name the
commit, and a commit that is passed in is a commit that can be wrong without anything noticing.

## What is still not true

**The directory is empty.** Nothing has been run on `DS-003`, no row exists, and no figure from
this repository may be reported. And this command **writes no caveats** - what the features
carried and what the result may not claim are `#206`, so until that lands what this writes is a
result `RF-13` would refuse to deliver.

`uv run pytest`: 1519 passed, 5 skipped. `ruff check`, `ruff format --check` and `mypy` clean.
