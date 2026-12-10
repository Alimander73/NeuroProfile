---
date: 2026-12-10
type: milestone
refs: [PRD-001, ADR-0002, ADR-0003, ADR-0004, Q-007, DS-003]
---

# The first code of the pipeline, and the first agent did not arrive with it

## What landed

Story `#27`. `src/neuroprofile/data/` exists: **a manifest loader that refuses a manifest which does
not say what `ADR-0003` requires it to say**, plus the two test files that assert the architecture's
layer rules over the source. **185 tests, up from 119.**

| File | What it is |
| --- | --- |
| `src/neuroprofile/data/__init__.py` | the layer that touches the filesystem, and the only one |
| `src/neuroprofile/data/manifests.py` | parse, validate, refuse. Requirements `RF-1`, `RF-2`, `RF-3` |
| `tests/test_manifests.py` | 38 tests: one valid case, and a named refusal for every rule |
| `tests/test_layer_boundaries.py` | 28 tests: criteria `CA-5`, `CA-6`, requirements `RNF-1`, `RNF-6` |

## The correction that came first, because the epic was wrong about it

`#26` said *"whoever picks up story 1 creates the first agent as part of that work."* **That was
mine, written yesterday evening without checking what creating an agent requires, and it is wrong.**

`docs/process/agents.md` is explicit: an agent is `active` only with *"a definition file **the
orchestrator can launch**, declared write paths and a budget."* There is no orchestrator, and
`factory/README.md` says why that is deliberate: *"an orchestrator with nothing to launch is the
same guess in a different file."*

So an agent definition written today is a file nothing can start and a budget nothing reads —
**inert**, which is the exact defect recorded on 2026-12-08T2155 about `ADR-0004` point 4: an
artefact that looks complete. And an orchestrator is architecture, which `CLAUDE.md` reserves for
the owner.

What survives of `ADR-0004` point 12 is its trigger. The first real task **has** arrived, and what
that buys is a role specified against a task instead of guessed: the **EEG Data Engineer**, whose
column in `agents.md` is already `data/manifests/`, `src/neuroprofile/data/`,
`src/neuroprofile/signal/` — which is stories `#27` to `#33` exactly. The epic now carries a dated
correction saying so, and the stories are done in a human-supervised session under the guard that is
already wired.

**This is the tenth instance in twelve days of the same shape, and the first where the drifting
summary was written by this session rather than inherited.** The rule from 2026-12-09T2245 held
anyway: *a statement with a condition in it is summarised with the condition intact, or not
summarised at all.* The condition here was the one in `agents.md` — *the orchestrator can launch
it* — and the epic dropped it.

## The three decisions inside the loader

**1. Every problem, never the first.** The manifest for `DS-003` will carry a few hundred file
entries. A loader that stops at the first defect turns fixing it into a guessing loop, so
`ManifestError` carries `problems` and one run reports all of them. One test asserts that three
independent defects produce at least three problems.

**2. An unknown key is a defect, not noise.** `license` for `licence`, `sha_256` for `sha256`,
`uri` for `url`. A loader that ignores what it does not recognise **loses a licence silently and
verifies nothing while appearing to**. This is `ADR-0004`'s stance on write paths applied to a
document: whatever is not declared is denied. Two tests cover it, and the first also asserts the
*consequence* — `licence: the section is missing` — because the typo produces two problems and
reporting only the unknown key would leave the reader hunting.

**3. `safe_load`, never `full_load`.** A manifest is data. The loader must not become a way to
execute something by committing a YAML file.

## The two checks that are not in any requirement, and are worth more than some that are

**`integrity.total_bytes` must equal the sum of the file list.** One number stated twice in one
document. A disagreement means a file was added or removed by hand after the digests were computed,
which is exactly the drift `ADR-0003` says the checksum check exists to detect — detected here for
the price of a sum instead of a read of every byte. `ADR-0003`'s own *"to watch"* list names this
case: *"a manifest can drift from what is on disk if someone edits files by hand."*

**`"all"`, a count, and an empty list are three refusals, not one.** `ADR-0003` point 3 forbids
`"all"`. It does not mention `18`, and `18` is the same error with better manners: eighteen
participants is not a statement about *which* eighteen, and `DS-003` keeps `sub-002` and `sub-017`
in its own `participants.tsv` with `analysis_included=false`. Any manifest that answers "all" or
"18" silently includes two participants the providers rejected.

## The layer rules are asserted now, and could not have been before

`architecture/overview.md` said the two layer rules *"each becomes a test in the task that creates
the thing it protects (not before: a rule asserted over code that does not exist is not asserted)"*.
This is that task for the filesystem rule, and the overview now says so with the date.

`tests/test_layer_boundaries.py` reads the source with `ast` and runs nothing, so it costs
microseconds, cannot be satisfied by a mock, and holds for code paths no test exercises. Three
rules, each with a positive **and** a negative control:

| Rule | Where it comes from |
| --- | --- |
| No module outside `data/` touches the filesystem | criterion `CA-5`, `definition-of-done.md` |
| No module asks which operating system it is on | `definition-of-done.md`, which asks for exactly this test |
| No module reaches the network | requirement `RNF-6`, with an **empty** allowlist that story `#33` adds one name to |

The third is the useful shape: the one module permitted to reach the network will have to be written
into a test file a reviewer reads, rather than acquiring the permission by existing.

**What they cannot see is written in the file's own docstring**: a filesystem access through
`importlib`, a C extension, or a `Path` handed in and used through a method not in the list. They
are a tripwire on the obvious ways to break the rule, not a sandbox. The guard in `.claude/hooks/`
is the enforcement; this is the regression test.

## Seen to fail, by mutation

The repository's rule is that *a test that has never been seen to fail is a line that executes*. The
positive controls cover the three checkers. For the loader, three rules were removed one at a time
and the suite re-run:

| Mutation | Result |
| --- | --- |
| The `"all"` rejection returns `(value,)` instead of a problem | `test_participants_as_all_is_refused` **failed** |
| `_total_bytes_agrees` is not called | `test_total_bytes_must_agree_with_the_file_list` **failed** |
| `from pathlib import Path` added to `validation.py` | `test_no_module_outside_the_data_layer_touches_the_filesystem[src/neuroprofile/validation.py]` **failed**, and its sibling passed |

All three restored and the tree verified clean before committing.

## The dependency, with its reason

`pyyaml` moves from `[dependency-groups] dev` to `[project] dependencies`. `ADR-0002` point 6:
a dependency is declared by the task that first needs it, with the reason in its pull request. It
was already present for `tests/test_docs_contract.py`; it becomes a runtime dependency because
runtime code now reads YAML. `types-pyyaml` stays where it is. **It is the project's first runtime
dependency.**

## What this story found and did not resolve

**Requirement `RF-1` names a `DatasetDOI`. `data/manifests/_template.yaml` has no field for it.**

Not invented here. The template is the fixed shape `ADR-0003` point 1 refers to, so adding a key
changes the shape every future manifest must have — and the loader refuses unknown keys, so the two
documents would be in conflict the moment one of them moved. `DS-003`'s DOI,
`doi:10.18112/openneuro.ds007262.v1.1.0`, is how its datasheet established the version `v1.1.0`
that `source.version` already carries.

Two answers are available and the choice is the owner's: a `source.doi` key added to the template
and to the loader, or `RF-1` read as satisfied by `source.provider` + `source.url` +
`source.version` together. **Story `#33` cannot write the real manifest without one of them.**

## What was measured

| Claim | Command |
| --- | --- |
| Suite and contract, **185 passed** (119 before) | `uv run --frozen pytest -q` |
| Lint, format, types clean | `uv run --frozen ruff check .`, `ruff format --check .`, `mypy` → no issues in 14 source files |
| The three mutations above each failed the test that covers them | `uv run --frozen pytest -q -k …` per mutation, tree restored and `git status` verified |
| Canon within its ceiling | `wc -c CLAUDE.md` → **5330** of 8000 |
| `pyyaml` resolves as a runtime dependency | `uv sync --all-groups`, then `uv run --frozen python -c "import yaml"` → 6.0.4 |
| This entry's timestamp | `date "+%Y-%m-%dT%H%M %Z"` → `2026-12-10T1139 CET` — read, not estimated |

## What was deliberately not done

- **No agent, and no orchestrator.** The reason is the first section.
- **The real manifest for `DS-003` was not written.** Its file list, sizes and digests cannot be
  known before a download nobody has approved, and the `DatasetDOI` question above is now a second
  reason. It is story `#33`'s deliverable.
- **`data/manifests/_template.yaml` was not touched**, including not to make it pass the loader. It
  is a shape with `YYYY-MM-DD` placeholders, and a test asserts it is **refused** — which is the
  positive control the thirty-odd "is refused" tests need, since a loader that accepted the template
  would be refusing nothing.
- **No checksum code.** That is story `#28`, and the loader deliberately knows nothing about
  computing a digest — only about what a manifest must say about one.
- **The `api/` layer rule was not asserted.** `api/` does not exist, and the overview's own
  parenthesis forbids asserting it now.
- **`agents.md` was not edited.** It is accurate: no agent exists, and all seven roles are
  `planned`.

## Pending

| Pending | Owner |
| --- | --- |
| `DatasetDOI`: a `source.doi` field in the template, or `RF-1` read as already satisfied | the owner, before story `#33` |
| Whether the factory gets an orchestrator, which is what would make an agent possible | the owner |
| `ADR-0003` approval to download `DS-003`, with the two modality choices | the owner |
| Stories `#28` to `#32`, none of which is blocked | whoever starts them |
| `DS-004`, still owed before any COG-BCI ingestion | whoever writes it |
